# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/clean_build.sh](scripts/clean_build.sh)
- [src/reverse_api/__init__.py](src/reverse_api/__init__.py)

</details>



## Purpose and Scope

Reverse API Engineer is a CLI-based tool that captures browser traffic and automatically generates production-ready API client code using AI-powered analysis. The system combines browser automation (via Playwright), HTTP traffic capture (HAR format), and large language model analysis (Claude/OpenCode SDKs) to reverse engineer web APIs without manual inspection.

This page provides a high-level overview of the system architecture, entry points, operational modes, and core components. For detailed usage instructions, see [Usage Guide](#3). For architecture deep-dives, see [Architecture Overview](#4). For specific subsystems, consult sections 5-8.

**Sources:** [README.md:1-52](), [pyproject.toml:1-23]()

---

## System Entry Points

The tool provides three entry points for user interaction:

| Entry Point | Implementation | Status | Description |
|-------------|----------------|--------|-------------|
| CLI | [src/reverse_api/cli.py]() | Stable | Primary interface with REPL loop and mode cycling |
| Chrome Extension | [chrome-extension/]() | WIP/Beta | Browser-native HAR capture with side panel UI |
| Claude Code Plugin | [plugins/reverse-api-engineer/]() | Stable | Integration via `/agent`, `/engineer`, `/manual` commands |

The CLI is the canonical entry point, invoked via the `reverse-api-engineer` command which maps to [cli.py:main()]() in [pyproject.toml:58](). The Chrome extension provides an alternative capture mechanism using Chrome's Debugger API rather than Playwright. The Claude Code plugin wraps CLI functionality for seamless integration with Claude Code workflows.

**Sources:** [README.md:107-110](), [README.md:351-419](), [pyproject.toml:57-58]()

---

## Operational Modes

The system supports five distinct operational modes, each with different workflows and use cases:

```mermaid
graph TB
    CLI["CLI Entry Point<br/>(cli.py)"]
    
    Manual["Manual Mode<br/>User-driven browser<br/>+ HAR recording"]
    Agent["Agent Mode<br/>AI-driven browser<br/>+ autonomous interaction"]
    Engineer["Engineer Mode<br/>Reprocess existing<br/>HAR files"]
    Collector["Collector Mode<br/>Web data extraction<br/>+ structured export"]
    Auto["Auto Mode<br/>LLM + MCP browser<br/>+ real-time RE"]
    
    ManualBrowser["ManualBrowser class<br/>(manual_browser.py)"]
    AgentBrowser["AgentBrowser class<br/>(agent_browser.py)"]
    ClaudeEng["ClaudeEngineer<br/>(engineer.py)"]
    OpenCodeEng["OpenCodeEngineer<br/>(opencode_engineer.py)"]
    ClaudeAuto["ClaudeAutoEngineer<br/>(auto_engineer.py)"]
    OpenCodeAuto["OpenCodeAutoEngineer<br/>(auto_engineer.py)"]
    CollectorEng["Collector class<br/>(collector.py)"]
    
    HAR["recording.har<br/>(HTTP Archive)"]
    Scripts["API client code<br/>(Python/JS/TS)"]
    Docs["OpenAPI specs<br/>(JSON/YAML)"]
    Data["Structured data<br/>(JSON/CSV)"]
    
    CLI --> Manual
    CLI --> Agent
    CLI --> Engineer
    CLI --> Collector
    CLI --> Auto
    
    Manual --> ManualBrowser
    Agent --> AgentBrowser
    Engineer --> ClaudeEng
    Engineer --> OpenCodeEng
    Auto --> ClaudeAuto
    Auto --> OpenCodeAuto
    Collector --> CollectorEng
    
    ManualBrowser --> HAR
    AgentBrowser --> HAR
    
    HAR --> ClaudeEng
    HAR --> OpenCodeEng
    
    ClaudeEng --> Scripts
    ClaudeEng --> Docs
    OpenCodeEng --> Scripts
    OpenCodeEng --> Docs
    ClaudeAuto --> Scripts
    OpenCodeAuto --> Scripts
    CollectorEng --> Data
```

### Mode Characteristics

| Mode | Trigger | Browser Control | Analysis Timing | Primary Use Case |
|------|---------|-----------------|-----------------|------------------|
| **Manual** | User prompt in REPL | `ManualBrowser` (human) | After close | Interactive exploration |
| **Agent** | User prompt + agent provider | `AgentBrowser` (AI) | After task | Automated testing/scraping |
| **Engineer** | `@id <run_id>` tag | None | Immediate | Iterative refinement |
| **Collector** | Collector mode prompt | None (WebFetch/WebSearch) | Real-time | Data extraction |
| **Auto** | Auto mode prompt | MCP server | Integrated | End-to-end automation |

**Sources:** [README.md:111-203](), Diagram 1 from system architecture

---

## Core System Layers

The system architecture consists of distinct layers, each with specific responsibilities:

### Layer Diagram: Code to Output

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigJSON["config.json<br/>(user settings)"]
        HistoryJSON["history.json<br/>(session records)"]
        ConfigMgr["ConfigManager class<br/>(config_manager.py)"]
        SessionMgr["SessionManager class<br/>(session_manager.py)"]
    end
    
    subgraph "Browser Automation Layer"
        ManualBrowser["ManualBrowser<br/>(manual_browser.py)"]
        AgentBrowser["AgentBrowser<br/>(agent_browser.py)"]
        MCPServer["rae-playwright-mcp<br/>(MCP server)"]
        Stealth["STEALTH_JS injection<br/>(manual_browser.py:19-96)"]
    end
    
    subgraph "Capture Layer"
        HARCapture["HAR recording<br/>(Playwright API)"]
        ActionRecorder["ActionRecorder class<br/>(action_recorder.py)"]
        HARManager["HarCaptureManager<br/>(Chrome extension)"]
    end
    
    subgraph "Analysis Layer"
        BaseEngineer["BaseEngineer<br/>(base_engineer.py)"]
        ClaudeEng["ClaudeEngineer<br/>(engineer.py)"]
        OpenCodeEng["OpenCodeEngineer<br/>(opencode_engineer.py)"]
        ClaudeAutoEng["ClaudeAutoEngineer<br/>(auto_engineer.py)"]
        OpenCodeAutoEng["OpenCodeAutoEngineer<br/>(auto_engineer.py)"]
    end
    
    subgraph "SDK Integration Layer"
        ClaudeSDK["claude_agent_sdk<br/>(claude-agent-sdk)"]
        OpenCodeAPI["OpenCode Server<br/>(HTTP/SSE client)"]
        MCPProtocol["MCP tools<br/>(browser automation)"]
    end
    
    subgraph "Support Systems"
        Pricing["Pricing module<br/>(pricing.py)"]
        Sync["FileSyncWatcher<br/>(sync.py)"]
        UI["ClaudeUI/OpenCodeUI<br/>(ui.py)"]
    end
    
    subgraph "Output Layer"
        APIClients["api_client.py<br/>(generated)"]
        OpenAPISpec["openapi.yaml<br/>(generated)"]
        PlaywrightScript["automation.py<br/>(generated)"]
        DataExports["items.json/csv<br/>(generated)"]
    end
    
    ConfigJSON --> ConfigMgr
    HistoryJSON --> SessionMgr
    
    ManualBrowser --> Stealth
    ManualBrowser --> HARCapture
    ManualBrowser --> ActionRecorder
    AgentBrowser --> HARCapture
    MCPServer --> HARCapture
    
    HARCapture -.-> BaseEngineer
    
    BaseEngineer --> ClaudeEng
    BaseEngineer --> OpenCodeEng
    BaseEngineer --> ClaudeAutoEng
    BaseEngineer --> OpenCodeAutoEng
    
    ClaudeEng --> ClaudeSDK
    OpenCodeEng --> OpenCodeAPI
    ClaudeAutoEng --> ClaudeSDK
    ClaudeAutoEng --> MCPProtocol
    OpenCodeAutoEng --> OpenCodeAPI
    OpenCodeAutoEng --> MCPProtocol
    
    Pricing -.-> ClaudeEng
    Pricing -.-> OpenCodeEng
    Sync -.-> ClaudeEng
    Sync -.-> OpenCodeEng
    UI -.-> ClaudeEng
    UI -.-> OpenCodeEng
    
    ClaudeSDK --> APIClients
    ClaudeSDK --> OpenAPISpec
    OpenCodeAPI --> APIClients
    ActionRecorder --> PlaywrightScript
    ClaudeSDK --> DataExports
```

**Sources:** Diagram 2 and Diagram 5 from system architecture, [pyproject.toml:23-50]()

---

## Core Components

### Browser Automation

The system provides three browser automation strategies:

| Component | File | Purpose | Stealth Features |
|-----------|------|---------|------------------|
| `ManualBrowser` | [src/reverse_api/browser/manual_browser.py]() | User-driven interaction | STEALTH_JS injection, user agent rotation, real Chrome profile |
| `AgentBrowser` | [src/reverse_api/browser/agent_browser.py]() | AI-driven automation | Delegates to browser-use or stagehand with built-in evasion |
| MCP Server | External (`rae-playwright-mcp`) | LLM-controlled browsing | Standard Playwright stealth via MCP tools |

The `ManualBrowser` class supports two launch modes controlled by `use_real_chrome` parameter:
- **Real Chrome mode** (`use_real_chrome=True`): Connects to user's actual Chrome profile at [manual_browser.py:146-159]()
- **Stealth Chromium mode** (`use_real_chrome=False`): Uses Playwright's Chromium with stealth injection at [manual_browser.py:98-144]()

**Sources:** [README.md:42](), [src/reverse_api/browser/manual_browser.py:1-200](), [src/reverse_api/browser/agent_browser.py:1-150]()

### Reverse Engineering Engines

The analysis layer uses a three-tier inheritance hierarchy:

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>(base_engineer.py)<br/>- File sync<br/>- Pricing calculation<br/>- Prompt building<br/>- Output formatting"]
    
    ClaudeBase["ClaudeEngineer<br/>(engineer.py)<br/>- Claude SDK integration<br/>- UI/MessageStore<br/>- Tool execution"]
    
    OpenCodeBase["OpenCodeEngineer<br/>(opencode_engineer.py)<br/>- HTTP/SSE client<br/>- Event streaming<br/>- Session management"]
    
    ClaudeAuto["ClaudeAutoEngineer<br/>(auto_engineer.py)<br/>- MCP via SDK options<br/>- Browser control<br/>- 4-phase workflow"]
    
    OpenCodeAuto["OpenCodeAutoEngineer<br/>(auto_engineer.py)<br/>- MCP via HTTP POST<br/>- Dynamic registration<br/>- Manual cleanup"]
    
    BaseEngineer --> ClaudeBase
    BaseEngineer --> OpenCodeBase
    ClaudeBase --> ClaudeAuto
    OpenCodeBase --> OpenCodeAuto
```

The `BaseEngineer` class at [src/reverse_api/engineer/base_engineer.py]() provides:
- `start_sync()` / `stop_sync()`: Real-time file mirroring via `FileSyncWatcher`
- `calculate_cost()`: Token usage and cost estimation via `Pricing` module
- `_build_analysis_prompt()`: HAR-to-prompt conversion
- `get_scripts_dir()` / `get_har_path()`: Path management for run artifacts

**Sources:** [src/reverse_api/engineer/base_engineer.py:1-300](), [src/reverse_api/engineer/engineer.py:1-400](), [src/reverse_api/engineer/opencode_engineer.py:1-400]()

### HAR Capture Mechanisms

HAR (HTTP Archive) files are the central artifact for all reverse engineering workflows:

| Capture Method | Implementation | Context | Format |
|----------------|----------------|---------|--------|
| Playwright HAR API | `browser_context.tracing.start()` | ManualBrowser, AgentBrowser | Standard HAR 1.2 |
| MCP Network Monitor | `rae-playwright-mcp` server | Auto mode | Standard HAR 1.2 |
| Chrome Debugger API | Chrome extension | Browser extension | Custom HAR variant |

HAR files are stored at `~/.reverse-api/runs/scripts/{run_id}/recording.har` and contain complete HTTP request/response data including headers, cookies, timing, and body content.

**Sources:** [README.md:44](), Diagram 3 from system architecture

### Support Infrastructure

| Component | File | Purpose |
|-----------|------|---------|
| `ConfigManager` | [src/reverse_api/config/config_manager.py]() | Load/save user settings from `config.json` |
| `SessionManager` | [src/reverse_api/session/session_manager.py]() | Track run history in `history.json` |
| `Pricing` | [src/reverse_api/pricing/pricing.py]() | 3-tier cost calculation (local → LiteLLM → default) |
| `FileSyncWatcher` | [src/reverse_api/sync/sync.py]() | Real-time file mirroring with debouncing |
| `ClaudeUI` / `OpenCodeUI` | [src/reverse_api/ui/ui.py]() | Terminal feedback during analysis |
| `ActionRecorder` | [src/reverse_api/action_recorder/action_recorder.py]() | Browser action capture for Playwright script generation |

**Sources:** [README.md:49-52](), [README.md:327-340](), [README.md:86-103]()

---

## Technology Stack

### Core Dependencies

```mermaid
graph LR
    subgraph "Browser Layer"
        Playwright["playwright>=1.40.0"]
        PlaywrightStealth["playwright-stealth>=1.0.0"]
    end
    
    subgraph "CLI Layer"
        Click["click>=8.1.0"]
        Rich["rich>=13.0.0"]
        Questionary["questionary>=2.0.0"]
    end
    
    subgraph "SDK Layer"
        ClaudeSDK["claude-agent-sdk>=0.1.0"]
        Anthropic["anthropic>=0.40.0"]
    end
    
    subgraph "Optional Extras"
        BrowserUse["browser-use (git)"]
        Stagehand["stagehand"]
        LiteLLM["litellm>=1.0.0"]
        Markdownify["markdownify>=0.12.0"]
    end
    
    Playwright --> PlaywrightStealth
    ClaudeSDK --> Anthropic
```

Dependencies are managed via [pyproject.toml:23-50]() with optional extras:
- **`[agent]`**: Adds `stagehand` and requires manual git install of `browser-use`
- **`[pricing]`**: Adds `litellm` for extended model pricing (100+ models)
- **`[collector]`**: Adds `markdownify` and `beautifulsoup4` for HTML parsing

**Sources:** [pyproject.toml:23-50](), [README.md:59-103]()

---

## Output Artifacts

The system generates multiple artifact types based on mode and tags:

| Artifact Type | Generator | Trigger | Location |
|---------------|-----------|---------|----------|
| Python API Client | `ClaudeEngineer` / `OpenCodeEngineer` | Manual/Agent/Engineer mode | `./scripts/{name}/api_client.py` |
| JavaScript/TypeScript Client | Same as above | `output_language` config | `./scripts/{name}/api_client.js|ts` |
| OpenAPI Specification | `ClaudeEngineer` / `OpenCodeEngineer` | `@docs` tag | `./scripts/{name}/openapi.yaml` |
| Playwright Script | `ActionRecorder` + codegen | `@codegen` tag | `./scripts/{name}/automation.py` |
| Structured Data (JSON/CSV) | `Collector` | Collector mode | `./collected/{name}/items.json|csv` |
| README Documentation | All engineers | Automatic | `./scripts/{name}/README.md` |

All artifacts are stored in two locations:
1. **Permanent storage**: `~/.reverse-api/runs/scripts/{run_id}/`
2. **Local copy**: `./scripts/{descriptive_name}/` (for API clients) or `./collected/{name}/` (for data)

**Sources:** [README.md:143-146](), [README.md:184-192](), [README.md:206-239]()

---

## Run Lifecycle

Each execution follows a consistent lifecycle pattern:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Browser
    participant HAR
    participant Engineer
    participant LLM
    participant Output
    
    User->>CLI: Enter prompt
    CLI->>CLI: generate_run_id()<br/>(utils.py)
    
    alt Manual/Agent Mode
        CLI->>Browser: Launch session
        Browser->>HAR: Record traffic
        Browser->>User: Close when done
        HAR->>CLI: Return HAR path
    else Engineer Mode
        User->>CLI: Provide @id tag
        CLI->>HAR: Load existing HAR
    else Auto Mode
        CLI->>Engineer: Dispatch to auto engineer
        Engineer->>Browser: Control via MCP
        Browser->>HAR: Record + analyze
    end
    
    CLI->>Engineer: Dispatch with HAR
    Engineer->>LLM: Send analysis prompt
    
    loop Tool Execution
        LLM->>Engineer: Execute tool
        Engineer->>Output: Write file
        Engineer->>Output: Sync to local dir
        LLM->>LLM: Continue analysis
    end
    
    LLM->>Engineer: Final output
    Engineer->>CLI: Return result dict
    CLI->>SessionManager: Store metadata
    CLI->>User: Display success
```

The `run_id` (generated by [src/reverse_api/utils/utils.py:generate_run_id()]()) serves as the primary key linking:
- Browser session metadata
- HAR file location
- Output directory path
- Session history entry
- Message logs (for `/messages` command)

**Sources:** Diagram 4 from system architecture, [src/reverse_api/utils/utils.py:1-100]()

---

## Configuration System

The system uses a multi-file configuration approach:

| File | Purpose | Manager Class | Example Path |
|------|---------|---------------|--------------|
| `config.json` | User settings (models, SDK, agent provider) | `ConfigManager` | `~/.reverse-api/config.json` |
| `history.json` | Run records with cost tracking | `SessionManager` | `~/.reverse-api/history.json` |
| `pyproject.toml` | Package metadata and dependencies | N/A (build system) | `pyproject.toml` |
| `uv.lock` | Exact dependency versions with SHA256 hashes | N/A (uv tool) | `uv.lock` |

Configuration can be modified via:
- `/settings` command in CLI REPL
- Direct editing of `~/.reverse-api/config.json`
- CLI flags: `--model`, `--sdk`, etc.

**Sources:** [README.md:241-312](), [src/reverse_api/config/config_manager.py:1-200](), [src/reverse_api/session/session_manager.py:1-200]()

---

## Tag System

Special `@`-prefixed tags enable workflow customization within prompts:

| Tag | Mode Availability | Effect |
|-----|-------------------|--------|
| `@record-only` | Manual, Agent | Skip reverse engineering, only capture HAR |
| `@codegen` | Manual, Agent | Generate Playwright automation script from actions |
| `@docs` | Engineer | Generate OpenAPI specification instead of client code |
| `@id <run_id>` | Engineer | Switch context to specific previous run |
| `@id <run_id> --fresh` | Engineer | Ignore existing scripts, start fresh analysis |

Tags are parsed in [src/reverse_api/cli.py]() and modify the dispatch logic for each mode.

**Sources:** [README.md:205-239](), [CHANGELOG.md:46-62]()

---

## Version Management

The project uses a single-source-of-truth versioning system:

- Version defined in [pyproject.toml:3]()
- [src/reverse_api/__init__.py:6]() reads version dynamically via `importlib.metadata.version()`
- CLI displays version with `--version` flag
- Release process documented in [RELEASING.md:1-50]()

Current version: **0.3.2**

**Sources:** [pyproject.toml:3](), [src/reverse_api/__init__.py:1-10](), [RELEASING.md:1-50]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/clean_build.sh](scripts/clean_build.sh)
- [src/reverse_api/__init__.py](src/reverse_api/__init__.py)
- [uv.lock](uv.lock)

</details>



This page covers the installation of `reverse-api-engineer`, dependency management, post-installation configuration, and environment setup. For information about actually using the tool once installed, see [Usage Guide](#3). For contributing to the project as a developer, see [Development Guide](#9).

---

## Prerequisites

Before installing `reverse-api-engineer`, ensure your system meets the following requirements:

| Requirement | Minimum Version | Notes |
|-------------|----------------|-------|
| Python | 3.11+ | Python 3.11, 3.12, or 3.13 supported |
| Package Manager | uv or pip | uv recommended for faster installs |
| Operating System | Linux, macOS, Windows | Playwright browsers support all platforms |

**Python Version Enforcement**: The package strictly requires Python 3.11 or higher, as specified in [pyproject.toml:6]().

Sources: [pyproject.toml:6](), [README.md:488]()

---

## Installation Methods

The tool can be installed as a standard Python package using either `uv` (recommended) or `pip`. The installation comes in multiple variants depending on which features you need.

### Installation Decision Flow

```mermaid
flowchart TB
    Start["Installation Decision"]
    
    UseUV{"Use uv?"}
    NeedAgent{"Need Agent Mode?"}
    NeedPricing{"Need Extended Pricing?"}
    NeedCollector{"Need Collector Mode?"}
    
    BasicUV["uv tool install reverse-api-engineer"]
    AgentUV["uv tool install 'reverse-api-engineer[agent]'<br/>+ browser-use from git"]
    PricingUV["uv tool install 'reverse-api-engineer[pricing]'"]
    CollectorUV["uv tool install 'reverse-api-engineer[collector]'"]
    
    BasicPip["pip install reverse-api-engineer"]
    AgentPip["pip install 'reverse-api-engineer[agent]'<br/>+ browser-use from git"]
    PricingPip["pip install 'reverse-api-engineer[pricing]'"]
    CollectorPip["pip install 'reverse-api-engineer[collector]'"]
    
    PlaywrightInstall["playwright install chromium"]
    
    Start --> UseUV
    
    UseUV -->|Yes| NeedAgent
    UseUV -->|No| NeedAgent
    
    NeedAgent -->|Yes, with uv| AgentUV
    NeedAgent -->|Yes, with pip| AgentPip
    NeedAgent -->|No, with uv| BasicUV
    NeedAgent -->|No, with pip| BasicPip
    
    BasicUV --> NeedPricing
    BasicPip --> NeedPricing
    AgentUV --> NeedPricing
    AgentPip --> NeedPricing
    
    NeedPricing -->|Yes| PricingUV
    NeedPricing -->|Yes| PricingPip
    NeedPricing -->|No| NeedCollector
    
    PricingUV --> NeedCollector
    PricingPip --> NeedCollector
    
    NeedCollector -->|Yes| CollectorUV
    NeedCollector -->|Yes| CollectorPip
    NeedCollector -->|No| PlaywrightInstall
    
    CollectorUV --> PlaywrightInstall
    CollectorPip --> PlaywrightInstall
```

Sources: [README.md:59-103]()

### Using uv (Recommended)

The `uv` package manager provides faster installation and better dependency resolution. The package is installed as a standalone tool that can be invoked via `reverse-api-engineer`.

**Basic Installation:**
```bash
uv tool install reverse-api-engineer
```

**With Agent Mode Support:**
```bash
uv tool install 'reverse-api-engineer[agent]' \
  --with 'browser-use @ git+https://github.com/browser-use/browser-use.git@49a345fb19e9f12befc5cc1658e0033873892455'
```

**With Extended Pricing Support:**
```bash
uv tool install 'reverse-api-engineer[pricing]'
```

**With Collector Mode Support:**
```bash
uv tool install 'reverse-api-engineer[collector]'
```

The `agent` extra includes the `stagehand` library but requires `browser-use` to be installed separately from the specific git commit, as PyPI does not allow git dependencies in package metadata.

Sources: [README.md:61-68](), [README.md:86-96](), [pyproject.toml:38-50]()

### Using pip

Standard `pip` installation is also supported for environments without `uv`.

**Basic Installation:**
```bash
pip install reverse-api-engineer
```

**With Agent Mode Support:**
```bash
pip install 'reverse-api-engineer[agent]'
pip install git+https://github.com/browser-use/browser-use.git@49a345fb19e9f12befc5cc1658e0033873892455
```

**With Extended Pricing Support:**
```bash
pip install 'reverse-api-engineer[pricing]'
```

**With Collector Mode Support:**
```bash
pip install 'reverse-api-engineer[collector]'
```

Sources: [README.md:70-78]()

### Optional Extras Explained

The package defines three optional dependency groups in [pyproject.toml:38-50]():

| Extra | Purpose | Key Dependencies |
|-------|---------|------------------|
| `agent` | Enables Agent Mode with AI-driven browser automation | `stagehand` (browser-use must be installed separately) |
| `pricing` | Extends cost tracking to 100+ models via LiteLLM | `litellm>=1.0.0` |
| `collector` | Enables Collector Mode for web data extraction | `markdownify>=0.12.0`, `beautifulsoup4>=4.12.0` |

**Why browser-use is separate**: PyPI package metadata does not support git dependencies, so `browser-use` must be installed as a separate command referencing the specific commit hash that includes HAR recording support.

Sources: [pyproject.toml:38-50](), [README.md:86-103]()

---

## Post-Installation Steps

### Browser Installation

After installing the Python package, Playwright browsers must be installed separately. This is a required step for all modes that involve browser automation (Manual, Agent, Auto).

```bash
playwright install chromium
```

This command downloads the Chromium browser binary that Playwright uses. The `chromium` browser is sufficient for all use cases. The tool uses Playwright version `>=1.40.0` as specified in [pyproject.toml:24]().

**Why is this separate?** Playwright requires platform-specific browser binaries that cannot be bundled in a Python wheel. The `playwright install` command downloads the correct binary for your OS.

Sources: [README.md:81-84](), [pyproject.toml:24]()

### Verifying Installation

After installation, verify that the tool is correctly installed by checking the version:

```bash
reverse-api-engineer --version
```

This should display the current version. The CLI entry point is defined in [pyproject.toml:57-58]() as `reverse_api.cli:main`.

The version is read dynamically from package metadata in [src/reverse_api/__init__.py:3-9]() using `importlib.metadata.version()`, ensuring a single source of truth in `pyproject.toml`.

Sources: [pyproject.toml:57-58](), [src/reverse_api/__init__.py:3-9]()

---

## Configuration System

### Directory Structure

Upon first run, the tool creates a configuration directory at `~/.reverse-api/` with the following structure:

```mermaid
graph TB
    HomeDir["~/.reverse-api/<br/>(Configuration Root)"]
    
    ConfigFile["config.json<br/>(Runtime Settings)"]
    HistoryFile["history.json<br/>(Session Records)"]
    
    RunsDir["runs/<br/>(Capture Sessions)"]
    CollectedDir["collected/<br/>(Collector Output)"]
    
    ScriptsDir["runs/scripts/<br/>(HAR + Generated Code)"]
    MessagesDir["runs/messages/<br/>(LLM Conversation Logs)"]
    
    RunFolder["runs/scripts/{run_id}/<br/>(Individual Session)"]
    HARFile["recording.har<br/>(Network Traffic)"]
    ActionsFile["actions.json<br/>(Browser Actions)"]
    MetadataFile["metadata.json<br/>(Session Info)"]
    OutputScripts["*.py / *.js / *.ts<br/>(Generated API Clients)"]
    
    HomeDir --> ConfigFile
    HomeDir --> HistoryFile
    HomeDir --> RunsDir
    HomeDir --> CollectedDir
    
    RunsDir --> ScriptsDir
    RunsDir --> MessagesDir
    
    ScriptsDir --> RunFolder
    RunFolder --> HARFile
    RunFolder --> ActionsFile
    RunFolder --> MetadataFile
    RunFolder --> OutputScripts
```

**Local Mirroring**: When real-time sync is enabled, generated scripts are also mirrored to `./scripts/{descriptive_name}/` in the current working directory for easy access. See [File Synchronization](#7.4) for details.

Sources: [README.md:143-146](), [README.md:184-187]()

### Configuration File Structure

The primary configuration file is `~/.reverse-api/config.json`, which controls runtime behavior across all modes. Here is the complete structure with default values:

```json
{
  "agent_provider": "auto",
  "browser_use_model": "bu-llm",
  "claude_code_model": "claude-sonnet-4-5",
  "collector_model": "claude-sonnet-4-5",
  "opencode_model": "claude-sonnet-4-5",
  "opencode_provider": "anthropic",
  "output_dir": null,
  "output_language": "python",
  "real_time_sync": true,
  "sdk": "claude",
  "stagehand_model": "openai/computer-use-preview-2025-03-11"
}
```

**Configuration Fields:**

| Field | Type | Purpose | Default Value |
|-------|------|---------|---------------|
| `agent_provider` | string | Agent framework for Agent Mode | `"auto"` |
| `browser_use_model` | string | Model for browser-use provider | `"bu-llm"` |
| `claude_code_model` | string | Model for Claude SDK | `"claude-sonnet-4-5"` |
| `collector_model` | string | Model for Collector Mode | `"claude-sonnet-4-5"` |
| `opencode_model` | string | Model for OpenCode SDK | `"claude-sonnet-4-5"` |
| `opencode_provider` | string | Provider for OpenCode | `"anthropic"` |
| `output_dir` | string or null | Custom output directory | `null` (uses ~/.reverse-api/runs) |
| `output_language` | string | Generated code language | `"python"` |
| `real_time_sync` | boolean | Enable real-time file mirroring | `true` |
| `sdk` | string | SDK backend (claude or opencode) | `"claude"` |
| `stagehand_model` | string | Model for Stagehand provider | `"openai/computer-use-preview-2025-03-11"` |

**Editing Configuration**: The configuration can be modified in three ways:
1. Directly editing `~/.reverse-api/config.json`
2. Using the `/settings` command in the CLI
3. Passing command-line arguments (e.g., `--model`)

Configuration management is handled by the `ConfigManager` class. For details, see [Configuration Management](#7.1).

Sources: [README.md:243-258]()

### Session History

Session metadata is stored in `~/.reverse-api/history.json`. This file tracks all runs with the following information:

- `run_id`: Unique identifier generated by `generate_run_id()`
- `mode`: Operation mode (manual, agent, engineer, collector, auto)
- `timestamp`: ISO 8601 timestamp
- `prompt`: User's natural language prompt
- `cost`: Calculated token cost
- `usage`: Token usage statistics (input/output/cache tokens)
- `output_dir`: Path to generated files
- `tag`: Optional descriptive tag for the run

This history enables the `/history` and `/messages` commands for reviewing past sessions. For details, see [Session Management](#7.2).

Sources: [README.md:343-349]()

---

## Environment Variables

Several operational modes require API keys to be set as environment variables. The tool checks for these keys at runtime based on the selected mode and configuration.

### API Key Requirements by Mode

```mermaid
graph TB
    subgraph "Core SDK Keys"
        AnthropicKey["ANTHROPIC_API_KEY<br/>(Required for Claude SDK)"]
    end
    
    subgraph "Agent Mode Keys"
        BrowserUseKey["BROWSER_USE_API_KEY<br/>(For bu-llm model)"]
        OpenAIKey["OPENAI_API_KEY<br/>(For OpenAI models)"]
        GoogleKey["GOOGLE_API_KEY<br/>(For Google models)"]
    end
    
    subgraph "OpenCode SDK"
        OpenCodeService["OpenCode Server<br/>(localhost:4096)<br/>Provides own API key management"]
    end
    
    ManualMode["Manual Mode"]
    AgentMode["Agent Mode"]
    EngineerMode["Engineer Mode"]
    CollectorMode["Collector Mode"]
    AutoMode["Auto Mode"]
    
    ManualMode -->|Uses| AnthropicKey
    ManualMode -->|Or uses| OpenCodeService
    
    AgentMode -->|auto provider| AnthropicKey
    AgentMode -->|auto provider| OpenCodeService
    AgentMode -->|browser-use| BrowserUseKey
    AgentMode -->|browser-use| OpenAIKey
    AgentMode -->|browser-use| GoogleKey
    AgentMode -->|stagehand| OpenAIKey
    AgentMode -->|stagehand| AnthropicKey
    
    EngineerMode -->|Uses| AnthropicKey
    EngineerMode -->|Or uses| OpenCodeService
    
    CollectorMode -->|Uses| AnthropicKey
    
    AutoMode -->|Uses| AnthropicKey
    AutoMode -->|Or uses| OpenCodeService
```

**Setting API Keys:**

```bash
# For Claude SDK (most modes)
export ANTHROPIC_API_KEY="your-api-key"

# For Agent Mode with browser-use
export BROWSER_USE_API_KEY="your-api-key"  # For bu-llm model
export OPENAI_API_KEY="your-api-key"       # For OpenAI models
export GOOGLE_API_KEY="your-api-key"       # For Google models

# OpenCode SDK uses its own API key management
# Configure keys via OpenCode interface, not environment variables
```

**Auto Provider**: The `auto` agent provider (default) uses MCP-based browser automation and works with either Claude SDK (requires `ANTHROPIC_API_KEY`) or OpenCode SDK (manages keys internally). No additional agent-specific keys are needed.

Sources: [README.md:296-304]()

### Key Management Best Practices

- **Never commit keys to version control**: Add `.env` files to `.gitignore`
- **Use environment files**: Create a `.env` file and source it: `source .env`
- **Validate keys on startup**: The tool will fail fast with clear error messages if required keys are missing
- **OpenCode alternative**: If you prefer not to manage Anthropic keys directly, use the OpenCode SDK backend which handles authentication separately

Sources: [README.md:296-304]()

---

## Dependency Management

The project uses `uv` for reproducible dependency management with exact version pinning.

### Core Dependency Structure

```mermaid
graph TB
    subgraph "Core Dependencies"
        Playwright["playwright >= 1.40.0<br/>(Browser Automation)"]
        PlaywrightStealth["playwright-stealth >= 1.0.0<br/>(Bot Detection Evasion)"]
        ClaudeSDK["claude-agent-sdk >= 0.1.0<br/>(AI Agent Framework)"]
        Anthropic["anthropic >= 0.40.0<br/>(Claude API Client)"]
        Click["click >= 8.1.0<br/>(CLI Framework)"]
        Rich["rich >= 13.0.0<br/>(Terminal UI)"]
        Questionary["questionary >= 2.0.0<br/>(Interactive Prompts)"]
        Requests["requests >= 2.32.5<br/>(HTTP Client)"]
        Aiohttp["aiohttp >= 3.12.15<br/>(Async HTTP)"]
        Brotli["brotli >= 1.2.0<br/>(Compression)"]
        Watchdog["watchdog >= 3.0.0<br/>(File System Monitoring)"]
        Setproctitle["setproctitle >= 1.3.0<br/>(Process Naming)"]
    end
    
    subgraph "Optional: agent Extra"
        Stagehand["stagehand<br/>(Computer Use Agent)"]
        BrowserUse["browser-use<br/>(Must install from git)"]
    end
    
    subgraph "Optional: pricing Extra"
        LiteLLM["litellm >= 1.0.0<br/>(100+ Model Pricing)"]
    end
    
    subgraph "Optional: collector Extra"
        Markdownify["markdownify >= 0.12.0<br/>(HTML to Markdown)"]
        BeautifulSoup["beautifulsoup4 >= 4.12.0<br/>(HTML Parsing)"]
    end
    
    Package["reverse-api-engineer<br/>pyproject.toml"]
    
    Package --> Playwright
    Package --> PlaywrightStealth
    Package --> ClaudeSDK
    Package --> Anthropic
    Package --> Click
    Package --> Rich
    Package --> Questionary
    Package --> Requests
    Package --> Aiohttp
    Package --> Brotli
    Package --> Watchdog
    Package --> Setproctitle
    
    Package -.->|Optional| Stagehand
    Package -.->|Optional| BrowserUse
    Package -.->|Optional| LiteLLM
    Package -.->|Optional| Markdownify
    Package -.->|Optional| BeautifulSoup
```

Sources: [pyproject.toml:23-50]()

### Lock File and Reproducibility

The project uses `uv.lock` for exact dependency resolution. This file contains:
- Exact package versions
- SHA256 hashes for all packages
- Complete transitive dependency tree
- Platform-specific builds

**Why this matters**: The lock file ensures that installations on different machines produce identical environments, preventing "works on my machine" issues.

**Example from uv.lock:**
```
[[package]]
name = "aiohttp"
version = "3.12.15"
...
sdist = { url = "...", hash = "sha256:...", size = 7823716 }
```

The lock file tracks all 500+ transitive dependencies with complete hash verification.

Sources: [uv.lock:1-16](), [CHANGELOG.md:136-141]()

### Build System

The project uses the `hatchling` build backend as specified in [pyproject.toml:60-62]():

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

This enables:
- Modern PEP 517/518 compliant builds
- Support for direct git references (for browser-use)
- Clean separation of build and runtime dependencies

Sources: [pyproject.toml:60-68]()

---

## Development Setup

For contributors or those who want to run the tool from source, follow these additional steps.

### Cloning and Environment Setup

```bash
# Clone the repository
git clone https://github.com/kalil0321/reverse-api-engineer.git
cd reverse-api-engineer

# Install all dependencies (including dev dependencies)
uv sync

# Install Playwright browsers
playwright install chromium
```

The `uv sync` command:
- Creates a virtual environment (if not already present)
- Installs all dependencies from `uv.lock`
- Installs dev dependencies from [pyproject.toml:70-74]() (mypy, ruff)

Sources: [README.md:467-474](), [CONTRIBUTING.md:7-17]()

### Running from Source

```bash
# Run the CLI directly
uv run reverse-api-engineer

# Or activate the virtual environment first
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows
reverse-api-engineer
```

Sources: [README.md:476-479](), [CONTRIBUTING.md:19-22]()

### Clean Build Process

Before publishing or testing builds, use the clean build script to remove stale artifacts:

```bash
./scripts/clean_build.sh
```

This script [scripts/clean_build.sh:1-32]():
1. Removes all `__pycache__` directories
2. Deletes compiled `.pyc` and `.pyo` files
3. Cleans `dist/`, `build/`, and `.egg-info` directories
4. Runs `uv build` to create fresh wheel and source distributions

**Why is this important?** Python bytecode caching can cause stale version numbers or outdated code to persist in builds. This script ensures clean builds every time.

Sources: [scripts/clean_build.sh:1-32](), [CHANGELOG.md:156-164]()

### Version Management

The project uses a single source of truth for versioning:

1. **Version defined in**: [pyproject.toml:3]()
2. **Version read by**: [src/reverse_api/__init__.py:3-9]() via `importlib.metadata.version()`

**During development** (before package installation), the version shows as `"0.0.0.dev"` as a fallback. After installation, it correctly reads the version from package metadata.

For release procedures, see [RELEASING.md:1-50]().

Sources: [pyproject.toml:3](), [src/reverse_api/__init__.py:3-9](), [RELEASING.md:1-50]()

---

## Verification Checklist

After completing installation and setup, verify your environment with this checklist:

| Step | Command | Expected Result |
|------|---------|----------------|
| **1. Check version** | `reverse-api-engineer --version` | Displays current version (e.g., 0.3.2) |
| **2. Verify Playwright** | `playwright --version` | Displays Playwright version |
| **3. Check browsers** | `playwright show-browsers` | Lists installed browsers (should include chromium) |
| **4. Test CLI** | `reverse-api-engineer` | Opens interactive REPL with mode selection |
| **5. Verify config** | `cat ~/.reverse-api/config.json` | Shows configuration JSON |
| **6. Check API key** | `echo $ANTHROPIC_API_KEY` | (If using Claude SDK) Shows your API key |

If any step fails, review the relevant section above or see [Contributing](#9.3) for troubleshooting.

Sources: [README.md:105-129]()

---

## Next Steps

After successful installation:
- **Learn the basics**: See [Usage Guide](#3) for an overview of operational modes
- **Try Manual Mode**: See [Manual Mode](#3.1) for a guided walkthrough
- **Configure settings**: See [Configuration Management](#7.1) for detailed settings
- **Understand pricing**: See [Pricing System](#7.3) for cost tracking setup

Sources: [README.md:105-129]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/utils.py](src/reverse_api/utils.py)

</details>



This page provides an overview of how to use reverse-api-engineer, including the CLI entry point, operational modes, tag system, and common workflows. For detailed information about specific modes, see the dedicated pages: [Manual Mode](#3.1), [Agent Mode](#3.2), [Engineer Mode](#3.3), [Collector Mode](#3.4), and [Auto Mode](#3.5). For tag and command reference, see [Tags and Commands](#3.6).

## CLI Entry Point and REPL System

The tool is launched via the `reverse-api-engineer` command, which invokes [cli.py:344-351](). The CLI operates in two modes:

1. **Interactive REPL Mode** (default): Launches an interactive loop where users cycle through operational modes and enter prompts
2. **Direct Command Mode**: Executes specific commands like `reverse-api-engineer manual` or `reverse-api-engineer engineer <run_id>`

The interactive REPL is implemented in [cli.py:354-526]() and provides:

- **Mode Cycling**: Press `Shift+Tab` to cycle through modes: `manual → engineer → agent → collector` (loops back to manual)
- **Autocomplete**: Tab completion for slash commands, run IDs, and tags
- **History**: Arrow key navigation through previous inputs
- **Dynamic Prompt**: Shows current mode with color coding

```mermaid
graph LR
    User["User"] -->|"reverse-api-engineer"| MainCmd["main()"]
    MainCmd -->|"no subcommand"| REPL["repl_loop()"]
    MainCmd -->|"manual/engineer"| DirectCmd["Direct Command"]
    
    REPL --> PromptSession["PromptSession<br/>cli.py:232-241"]
    PromptSession -->|"Shift+Tab"| ModeCycle["Mode Cycling<br/>manual/engineer/agent/collector"]
    PromptSession -->|"input"| ParseInput["Parse Input"]
    
    ParseInput -->|"starts with /"| SlashCmd["Slash Command<br/>/settings, /history, etc"]
    ParseInput -->|"mode: manual"| ManualFlow["run_manual_capture()"]
    ParseInput -->|"mode: agent"| AgentFlow["run_agent_capture()"]
    ParseInput -->|"mode: engineer"| EngineerFlow["run_engineer()"]
    ParseInput -->|"mode: collector"| CollectorFlow["run_collector()"]
    
    SlashCmd -->|"loop back"| REPL
    ManualFlow -->|"loop back"| REPL
    AgentFlow -->|"loop back"| REPL
    EngineerFlow -->|"loop back"| REPL
    CollectorFlow -->|"loop back"| REPL
```

**Sources**: [cli.py:344-526](), [README.md:105-128]()

## Operational Modes

The system supports five operational modes, defined in [cli.py:53-60]():

| Mode | Description | Function | Purpose |
|------|-------------|----------|---------|
| **manual** | Full pipeline | `run_manual_capture()` | User-driven browser interaction + HAR recording + optional reverse engineering |
| **engineer** | Reverse engineer only | `run_engineer()` | Reprocess existing HAR files with AI to generate/refine API clients |
| **agent** | Autonomous agent + capture | `run_agent_capture()` | AI-driven browser automation using browser-use, Stagehand, or auto mode |
| **collector** | AI-powered data collection | `run_collector()` | Extract structured data from web using Claude Agent SDK |
| **auto** | LLM + browser + RE (via agent) | `run_auto_capture()` | Integrated browser control and real-time reverse engineering via MCP |

```mermaid
graph TB
    subgraph "Mode Selection Flow"
        REPL["REPL Loop<br/>cli.py:354"] -->|"mode_state"| CurrentMode["Current Mode<br/>cli.py:188"]
        CurrentMode -->|"Shift+Tab"| CycleMode["cycle_mode()<br/>cli.py:193-199"]
        CycleMode --> UpdateMode["mode_state['mode']<br/>MODES[index]"]
    end
    
    subgraph "Mode Dispatch"
        UpdateMode --> CheckMode{"Mode Type"}
        CheckMode -->|"manual"| ManualHandler["run_manual_capture()<br/>cli.py:1157"]
        CheckMode -->|"engineer"| EngineerHandler["run_engineer()<br/>cli.py:1562"]
        CheckMode -->|"agent"| AgentHandler["run_agent_capture()<br/>cli.py:1229"]
        CheckMode -->|"collector"| CollectorHandler["run_collector()<br/>cli.py:1368"]
        
        AgentHandler -->|"agent_provider='auto'"| AutoRoute["run_auto_capture()<br/>cli.py:1417"]
    end
    
    subgraph "Mode Execution"
        ManualHandler --> ManualBrowser["ManualBrowser.start()"]
        ManualHandler --> OptionalEngineer["Optional: run_reverse_engineering()"]
        
        AgentHandler --> RunAgentBrowser["run_agent_browser()"]
        AgentHandler --> OptionalEngineer2["Optional: run_reverse_engineering()"]
        
        EngineerHandler --> DirectEngineer["run_reverse_engineering()"]
        
        CollectorHandler --> CollectorClass["Collector.run()"]
        
        AutoRoute --> AutoEngineer["ClaudeAutoEngineer or<br/>OpenCodeAutoEngineer"]
    end
```

**Sources**: [cli.py:53-60](), [cli.py:354-526](), [cli.py:1157-1227](), [cli.py:1229-1366](), [cli.py:1417-1506](), [cli.py:1562-1677](), [cli.py:1368-1414]()

### Mode Characteristics

Each mode has distinct characteristics:

**Manual Mode**:
- Launches Playwright browser via [browser.py:ManualBrowser]()
- User interacts manually with the website
- HAR traffic automatically recorded
- Optional reverse engineering after browser closes
- Optional action recording with `@codegen` tag

**Engineer Mode**:
- No browser interaction
- Operates on existing HAR files from previous runs
- Uses run_id to locate HAR files via [utils.py:get_har_dir()]()
- Supports iterative refinement with `@id` tag
- Can generate API clients or OpenAPI docs

**Agent Mode**:
- Autonomous browser control via AI agents
- Three providers: `browser-use`, `stagehand`, or `auto` (default)
- Agent configured via [config.json:agent_provider]()
- HAR captured automatically
- Optional reverse engineering after task completion

**Collector Mode**:
- No browser automation
- Uses Claude Agent SDK with WebFetch/WebSearch tools
- Outputs structured JSON/CSV data
- Incremental streaming to [items.jsonl]()
- Configured via [config.json:collector_model]()

**Auto Mode**:
- Integrated browser control + reverse engineering
- Uses MCP (Model Context Protocol) server [rae-playwright-mcp]()
- LLM controls browser and analyzes traffic in real-time
- Four-phase workflow: Browse → Capture → Reverse Engineer → Test
- Supports both Claude SDK and OpenCode SDK

**Sources**: [cli.py:1157-1227](), [cli.py:1229-1366](), [cli.py:1417-1506](), [cli.py:1562-1677](), [cli.py:1368-1414](), [README.md:130-203]()

## Tag System

Tags provide fine-grained control over mode behavior. They are parsed before mode execution:

### Manual/Agent Mode Tags

| Tag | Parser | Effect | Example |
|-----|--------|--------|---------|
| `@record-only` | [utils.py:parse_record_only_tag()]() | Skip reverse engineering, only record HAR | `@record-only navigate checkout` |
| `@codegen` | [utils.py:parse_codegen_tag()]() | Record actions, generate Playwright script | `@codegen login flow` |
| `@help` | [cli.py:253-254]() | Show mode-specific help | `@help` |

### Engineer Mode Tags

| Tag | Parser | Effect | Example |
|-----|--------|--------|---------|
| `@id <run_id>` | [utils.py:parse_engineer_prompt()]() | Switch context to specific run | `@id abc123` |
| `@id <run_id> <prompt>` | [utils.py:parse_engineer_prompt()]() | Re-engineer with new instructions | `@id abc123 add error handling` |
| `@id <run_id> --fresh` | [utils.py:parse_engineer_prompt()]() | Ignore previous scripts, start fresh | `@id abc123 --fresh restart` |
| `@docs` | [utils.py:parse_engineer_prompt()]() | Generate OpenAPI spec for latest run | `@docs` |
| `@id <run_id> @docs` | [utils.py:parse_engineer_prompt()]() | Generate OpenAPI spec for specific run | `@id abc123 @docs` |

```mermaid
graph TB
    subgraph "Tag Parsing Flow"
        UserInput["User Input"] --> CheckSlash{"Starts with /<br/>or @help?"}
        CheckSlash -->|"Yes"| SlashHandler["Handle Slash Command<br/>cli.py:381-414"]
        CheckSlash -->|"No"| CheckMode{"Current Mode"}
        
        CheckMode -->|"manual/agent"| ParseManualTags["Parse Tags"]
        ParseManualTags --> ParseRecordOnly["parse_record_only_tag()<br/>utils.py:342"]
        ParseManualTags --> ParseCodegen["parse_codegen_tag()<br/>utils.py:364"]
        
        CheckMode -->|"engineer"| ParseEngineerTags["parse_engineer_prompt()<br/>utils.py:252"]
        ParseEngineerTags --> ExtractRunId["Extract run_id, fresh,<br/>docs, prompt"]
        
        CheckMode -->|"collector"| NoTags["No Tag Parsing"]
    end
    
    subgraph "Tag Effects"
        ParseRecordOnly -->|"is_record_only=True"| DisableRE["reverse_engineer = False<br/>cli.py:1179-1180"]
        ParseCodegen -->|"is_codegen=True"| EnableActions["enable_action_recording=True<br/>cli.py:1181-1182, 1200"]
        
        ExtractRunId --> UseRunId["Load HAR from run_id<br/>get_har_dir(run_id)<br/>cli.py:1590"]
    end
```

**Sources**: [utils.py:252-380](), [cli.py:1176-1182](), [cli.py:419-492](), [README.md:205-239]()

## Slash Commands

Slash commands provide access to configuration and history management:

| Command | Handler | Purpose |
|---------|---------|---------|
| `/settings` | [cli.py:handle_settings()]() | Configure models, SDK, agent provider, sync |
| `/history` | [cli.py:handle_history()]() | View past runs with costs |
| `/messages <run_id>` | [cli.py:handle_messages()]() | View detailed message logs from a run |
| `/help` | [cli.py:handle_help()]() | Show available commands |
| `/exit`, `/quit` | [cli.py:387-388]() | Exit the CLI |

Commands are detected via [cli.py:250]() when input starts with `/`.

**Sources**: [cli.py:381-414](), [cli.py:528-833](), [cli.py:835-901](), [cli.py:1025-1074](), [cli.py:1077-1133](), [README.md:342-349]()

## Common Workflows

### Workflow 1: Quick API Client Generation (Manual Mode)

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as REPL Loop
    participant MB as ManualBrowser
    participant HAR as recording.har
    participant Eng as run_reverse_engineering()
    participant Out as Output Files
    
    U->>CLI: reverse-api-engineer
    CLI->>U: [manual] > prompt
    U->>CLI: fetch apple jobs
    CLI->>U: url? (optional)
    U->>CLI: [Enter]
    
    CLI->>MB: start(url=None)
    MB->>U: Browser opens
    U->>MB: Navigate, interact, capture traffic
    U->>MB: Close browser
    MB->>HAR: Save HAR file
    MB->>CLI: return har_path
    
    CLI->>Eng: run_reverse_engineering(har_path)
    Eng->>Eng: Analyze HAR with LLM
    Eng->>Out: api_client.py, README.md
    Eng->>CLI: result dict
    
    CLI->>U: decoding complete<br/>./scripts/apple_jobs_api/
```

**Sources**: [cli.py:1157-1227](), [browser.py:ManualBrowser.start()](), [cli.py:1562-1677]()

### Workflow 2: Iterative Refinement (Engineer Mode)

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as REPL Loop
    participant Parser as parse_engineer_prompt()
    participant SM as SessionManager
    participant Eng as run_reverse_engineering()
    
    U->>CLI: [manual mode] Complete initial capture
    Note over CLI: run_id: abc123 saved
    
    U->>CLI: Shift+Tab to engineer mode
    U->>CLI: abc123
    CLI->>Parser: parse_engineer_prompt("abc123")
    Parser->>SM: Check if run exists
    SM->>Parser: Found run
    Parser->>CLI: {run_id: abc123, is_tag_command: False}
    CLI->>Eng: run_engineer(run_id="abc123")
    Eng->>U: Previous scripts loaded, iterative refinement
    
    U->>CLI: add error handling
    CLI->>Parser: parse_engineer_prompt("add error handling")
    Parser->>SM: get_history(limit=1)
    SM->>Parser: Latest run_id: abc123
    Parser->>CLI: {run_id: abc123, prompt: "add error handling"}
    CLI->>Eng: run_engineer(additional_instructions="add error handling")
    Eng->>U: Enhanced scripts with error handling
```

**Sources**: [cli.py:419-492](), [utils.py:252-339](), [cli.py:1562-1677]()

### Workflow 3: Agent-Driven Capture (Agent Mode)

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as REPL Loop
    participant AB as run_agent_browser()
    participant Agent as browser-use/stagehand
    participant HAR as recording.har
    participant Eng as run_reverse_engineering()
    
    U->>CLI: reverse-api-engineer
    U->>CLI: Shift+Tab to agent mode
    CLI->>U: [agent] > prompt
    U->>CLI: click first job listing
    CLI->>U: url? (optional)
    U->>CLI: https://jobs.apple.com
    
    CLI->>AB: run_agent_browser(prompt, url)
    AB->>Agent: Initialize with agent_provider config
    Agent->>Agent: Autonomous navigation and interaction
    Agent->>HAR: Save HAR file
    AB->>CLI: return har_path
    
    CLI->>U: new prompt for engineer?
    U->>CLI: n
    CLI->>Eng: run_reverse_engineering(har_path, prompt)
    Eng->>U: API client generated
```

**Sources**: [cli.py:1229-1366](), [browser.py:run_agent_browser()](), [config.py:ConfigManager]()

### Workflow 4: Documentation Generation (Engineer Mode + @docs)

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as REPL Loop
    participant Parser as parse_engineer_prompt()
    participant SM as SessionManager
    participant Eng as run_reverse_engineering()
    participant Out as openapi.json
    
    U->>CLI: [engineer mode]
    U->>CLI: @docs
    CLI->>Parser: parse_engineer_prompt("@docs")
    Parser->>SM: get_history(limit=1)
    SM->>Parser: Latest run_id: abc123
    Parser->>CLI: {run_id: abc123, docs: True}
    
    CLI->>Eng: run_engineer(run_id, output_mode="docs")
    Eng->>Eng: Build prompt for OpenAPI generation
    Eng->>Out: openapi.json, openapi.yaml
    Eng->>CLI: result dict
    CLI->>U: documentation complete<br/>./docs/api_docs/
```

**Sources**: [cli.py:419-492](), [utils.py:279-298](), [cli.py:1562-1677]()

### Workflow 5: Record-Only for Later Analysis

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as REPL Loop
    participant Parse as parse_record_only_tag()
    participant MB as ManualBrowser
    participant HAR as recording.har
    
    U->>CLI: [manual mode]
    U->>CLI: @record-only test checkout flow
    CLI->>Parse: parse_record_only_tag("@record-only test checkout flow")
    Parse->>CLI: ("test checkout flow", is_record_only=True)
    CLI->>CLI: reverse_engineer = False
    
    CLI->>MB: start(url)
    MB->>U: Browser opens
    U->>MB: Navigate checkout flow
    U->>MB: Close browser
    MB->>HAR: Save HAR file
    MB->>CLI: return har_path
    
    CLI->>U: recording complete<br/>run_id: xyz789<br/>use @id xyz789 <prompt> to engineer later
```

**Sources**: [cli.py:1176-1182](), [utils.py:342-361](), [cli.py:1222-1226]()

## Run ID and Session Management

Every operation generates a unique `run_id` via [utils.py:generate_run_id()](), which uses a 12-character UUID hex. This identifier coordinates:

- **HAR storage**: [utils.py:get_har_dir(run_id)]() → `~/.reverse-api/runs/har/{run_id}/recording.har`
- **Scripts storage**: [utils.py:get_scripts_dir(run_id)]() → `~/.reverse-api/runs/scripts/{run_id}/`
- **Session history**: [session.py:SessionManager]() → `~/.reverse-api/history.json`
- **Message logs**: [utils.py:get_messages_path(run_id)]() → `~/.reverse-api/runs/messages/{run_id}.jsonl`

The session manager [session.py:SessionManager]() tracks:
- Run metadata (timestamp, prompt, mode, model)
- Usage statistics (input/output tokens, cost)
- File paths (HAR, scripts, output)

This enables the `/history` command to list past runs and the engineer mode to load previous captures.

**Sources**: [utils.py:382-384](), [utils.py:416-457](), [utils.py:466-507](), [utils.py:554-559](), [session.py:SessionManager](), [cli.py:835-901]()

## Configuration System

User preferences are stored in `~/.reverse-api/config.json` and managed by [config.py:ConfigManager](). Key settings:

| Setting | Default | Purpose |
|---------|---------|---------|
| `sdk` | `"claude"` | SDK backend (claude or opencode) |
| `claude_code_model` | `"claude-sonnet-4-5"` | Model for Claude SDK |
| `opencode_model` | `"claude-opus-4-5"` | Model for OpenCode SDK |
| `agent_provider` | `"auto"` | Agent framework (auto, browser-use, stagehand) |
| `output_language` | `"python"` | Output language (python, javascript, typescript) |
| `real_time_sync` | `true` | Enable live file sync during generation |
| `output_dir` | `null` | Custom output directory (null = default) |

Configuration is accessed via [cli.py:528-833]() using the `/settings` command.

**Sources**: [config.py:ConfigManager](), [cli.py:528-833](), [README.md:242-340]()

---

# Page: Manual Mode

# Manual Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/reverse_api/action_recorder.py](src/reverse_api/action_recorder.py)
- [src/reverse_api/browser.py](src/reverse_api/browser.py)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/collector.py](src/reverse_api/collector.py)
- [src/reverse_api/collector_ui.py](src/reverse_api/collector_ui.py)
- [src/reverse_api/playwright_codegen.py](src/reverse_api/playwright_codegen.py)

</details>



## Purpose and Scope

This document describes Manual Mode, a user-driven workflow for capturing browser traffic and generating API client code. Manual Mode provides full control over browser interaction while automatically recording network traffic for subsequent analysis.

Manual Mode covers:
- Interactive browser sessions with HAR (HTTP Archive) recording
- Optional action recording for Playwright script generation
- Browser stealth mechanisms and launch configurations
- Tag-based workflow variations (`@record-only`, `@codegen`)

For AI-driven autonomous browsing, see [Agent Mode](#3.2). For reprocessing existing HAR files without a browser session, see [Engineer Mode](#3.3). For integrated browser automation with real-time reverse engineering, see [Auto Mode](#3.5).

---

## Workflow Overview

Manual Mode follows a sequential pipeline: user initiates a session, manually interacts with websites in a browser, closes the browser to finalize capture, and the system automatically reverse engineers the captured traffic into API client code.

**Manual Mode Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI<br/>(cli.py)"
    participant MB as "ManualBrowser<br/>(browser.py)"
    participant Browser as "Playwright<br/>Browser"
    participant HAR as "recording.har"
    participant Actions as "actions.json<br/>(optional)"
    participant Engineer as "Engineer<br/>(engineer.py)"
    participant Output as "API Client<br/>Code"
    
    User->>CLI: "Enter prompt"
    CLI->>CLI: "generate_run_id()"
    CLI->>User: "Enter URL (optional)"
    
    alt Tag: @record-only
        CLI->>MB: "create ManualBrowser"
        Note over CLI,MB: "reverse_engineer=False"
    else Tag: @codegen
        CLI->>MB: "create ManualBrowser"
        Note over CLI,MB: "enable_action_recording=True"
    else Standard mode
        CLI->>MB: "create ManualBrowser"
        Note over CLI,MB: "reverse_engineer=True"
    end
    
    MB->>Browser: "launch with HAR recording"
    Browser-->>User: "Display browser window"
    
    User->>Browser: "Navigate & interact"
    Browser->>HAR: "Record network traffic"
    
    opt Action recording enabled
        Browser->>Actions: "Log click/fill/navigate"
    end
    
    User->>Browser: "Close browser"
    Browser->>HAR: "Finalize HAR file"
    MB->>MB: "_save_metadata()"
    
    opt Action recording enabled
        MB->>Actions: "ActionRecorder.save()"
    end
    
    MB-->>CLI: "Return HAR path"
    
    alt @codegen tag
        CLI->>Output: "Generate Playwright script"
    else @record-only tag
        CLI-->>User: "Display run_id tip"
    else Standard mode
        CLI->>Engineer: "run_reverse_engineering()"
        Engineer->>HAR: "Read & analyze"
        Engineer->>Output: "Generate API client"
        Engineer-->>CLI: "Return result"
    end
    
    CLI-->>User: "Display completion"
```

Sources: [src/reverse_api/cli.py:1005-1056](), [src/reverse_api/browser.py:192-677]()

---

## Browser Launch Modes

`ManualBrowser` supports two distinct browser launch strategies, each with different stealth characteristics and use cases. The mode is selected via the `use_real_chrome` parameter.

**Browser Launch Mode Selection**

```mermaid
graph TB
    Start["ManualBrowser.start()"]
    CheckMode{"use_real_chrome<br/>flag?"}
    RealChrome["_start_with_real_chrome()"]
    StealthChromium["_start_with_stealth_chromium()"]
    CheckProfile{"Chrome profile<br/>exists?"}
    Fallback["Fallback to<br/>stealth mode"]
    LaunchPersistent["launch_persistent_context()<br/>channel='chrome'"]
    LaunchBrowser["chromium.launch()<br/>with stealth args"]
    CreateContext["new_context()<br/>with HAR recording"]
    OpenPage["Open initial page"]
    WaitClose["Wait for user<br/>to close browser"]
    Close["close()<br/>Finalize HAR"]
    
    Start-->CheckMode
    CheckMode-->|"True"| RealChrome
    CheckMode-->|"False"| StealthChromium
    
    RealChrome-->CheckProfile
    CheckProfile-->|"Found"| LaunchPersistent
    CheckProfile-->|"Not found"| Fallback
    Fallback-->StealthChromium
    
    LaunchPersistent-->OpenPage
    
    StealthChromium-->LaunchBrowser
    LaunchBrowser-->CreateContext
    CreateContext-->OpenPage
    
    OpenPage-->WaitClose
    WaitClose-->Close
```

Sources: [src/reverse_api/browser.py:590-613](), [src/reverse_api/browser.py:433-499](), [src/reverse_api/browser.py:501-588]()

### Real Chrome Mode

Real Chrome mode uses the system's installed Chrome browser with a temporary copy of the user's profile, providing maximum stealth by using authentic browser characteristics.

**Implementation**: [src/reverse_api/browser.py:433-499]()

**Key characteristics**:
- Uses `launch_persistent_context()` with `channel="chrome"`
- Copies user's Chrome profile to temporary directory
- Preserves cookies, extensions, and browsing history
- Best for bypassing bot detection on sensitive sites

**Profile location**: [src/reverse_api/browser.py:182-189]()
```python
CHROME_USER_DATA_DIR = Path.home() / "Library/Application Support/Google/Chrome"
```

**Limitations**:
- Only first tab is reliably recorded (warning displayed at [src/reverse_api/browser.py:447-448]())
- Requires Chrome to be installed on the system
- Falls back to Stealth Chromium if profile not found

### Stealth Chromium Mode

Stealth Chromium mode uses Playwright's bundled Chromium with extensive anti-detection patches and realistic browser fingerprinting.

**Implementation**: [src/reverse_api/browser.py:501-588]()

**Stealth mechanisms applied**:

| Mechanism | Implementation | Purpose |
|-----------|---------------|---------|
| User agent rotation | Random selection from `USER_AGENTS` ([browser.py:45-50]()) | Realistic Chrome UA strings |
| JavaScript injection | `STEALTH_JS` ([browser.py:53-178]()) | Override `navigator.webdriver` and automation properties |
| playwright-stealth | `Stealth().apply_stealth_sync()` ([browser.py:563-564]()) | Apply evasions from playwright-stealth library |
| Chrome arguments | 30+ flags ([browser.py:504-534]()) | Disable automation signals |
| Context settings | Locale, timezone, screen size ([browser.py:547-560]()) | Realistic browser environment |

**Chrome arguments** (partial list from [src/reverse_api/browser.py:504-534]()):
```python
chrome_args = [
    "--disable-blink-features=AutomationControlled",
    "--disable-features=IsolateOrigins,site-per-process",
    "--disable-infobars",
    "--no-first-run",
    "--no-default-browser-check",
    # ... 25+ more flags
]
```

**Stealth JavaScript highlights** ([src/reverse_api/browser.py:53-178]()):
- Override `navigator.webdriver` to return `undefined`
- Mock `navigator.plugins` with realistic Chrome plugins
- Spoof WebGL vendor/renderer strings
- Remove automation-related window properties (`cdc_*`)
- Override Permissions API to avoid detection

Sources: [src/reverse_api/browser.py:501-588](), [src/reverse_api/browser.py:53-178]()

---

## HAR Recording System

All network traffic during a Manual Mode session is captured in HTTP Archive (HAR) format via Playwright's built-in recording capability.

**HAR Recording Infrastructure**

```mermaid
graph LR
    subgraph "ManualBrowser Initialization"
        Init["__init__()"]
        SetPaths["Set har_dir and har_path"]
        GenRunId["run_id = generate_run_id()"]
    end
    
    subgraph "Browser Context Creation"
        Context["BrowserContext"]
        HARConfig["record_har_path=har_path<br/>record_har_content='embed'"]
    end
    
    subgraph "Session Lifecycle"
        Navigate["User navigates"]
        API["API calls made"]
        Assets["Assets loaded"]
        Record["Continuous recording"]
    end
    
    subgraph "Finalization"
        CloseBrowser["Browser closed"]
        FlushTraffic["Wait 1s for flush"]
        ContextClose["context.close()"]
        SaveMetadata["_save_metadata()"]
    end
    
    subgraph "Output Files"
        HARFile["recording.har"]
        MetadataFile["metadata.json"]
    end
    
    Init-->SetPaths
    SetPaths-->GenRunId
    GenRunId-->Context
    Context-->HARConfig
    HARConfig-->Navigate
    Navigate-->API
    API-->Assets
    Assets-->Record
    Record-->CloseBrowser
    CloseBrowser-->FlushTraffic
    FlushTraffic-->ContextClose
    ContextClose-->SaveMetadata
    SaveMetadata-->HARFile
    SaveMetadata-->MetadataFile
```

Sources: [src/reverse_api/browser.py:200-225](), [src/reverse_api/browser.py:543-560](), [src/reverse_api/browser.py:615-677]()

### HAR File Configuration

HAR recording is configured at the browser context level with two key parameters:

**For Real Chrome** ([src/reverse_api/browser.py:453-458]()):
```python
self._context = self._playwright.chromium.launch_persistent_context(
    user_data_dir=str(temp_profile_dir),
    channel="chrome",
    record_har_path=str(self.har_path),
    record_har_content="embed",  # Embed response bodies
    # ...
)
```

**For Stealth Chromium** ([src/reverse_api/browser.py:543-560]()):
```python
self._context = self._browser.new_context(
    record_har_path=str(self.har_path),
    record_har_content="embed",
    no_viewport=True,
    user_agent=self._user_agent,
    # ...
)
```

**Content embedding**: The `record_har_content="embed"` setting includes full response bodies in the HAR file as base64-encoded data, enabling complete traffic analysis without requiring external resources.

### HAR Output Structure

HAR files are stored in a run-specific directory hierarchy:

**Directory structure**:
```
~/.reverse-api/runs/scripts/{run_id}/
├── recording.har          # HTTP Archive file
├── metadata.json         # Session metadata
└── actions.json          # Optional action recording
```

**Path generation** ([src/reverse_api/utils.py]()):
- `get_har_dir(run_id, output_dir)` returns the HAR storage directory
- Defaults to `~/.reverse-api/runs/scripts/{run_id}/`
- Configurable via `output_dir` parameter

**Metadata file** ([src/reverse_api/browser.py:411-421]()):
```python
metadata = {
    "run_id": self.run_id,
    "prompt": self.prompt,
    "start_time": self._start_time,
    "end_time": end_time,
    "har_file": str(self.har_path),
}
```

Sources: [src/reverse_api/browser.py:214-216](), [src/reverse_api/browser.py:411-421]()

---

## Action Recording System

Action recording is an optional feature that captures user interactions (clicks, fills, navigations) for generating Playwright automation scripts. It is enabled with the `@codegen` tag.

**Action Recording Architecture**

```mermaid
graph TB
    subgraph "ManualBrowser Setup"
        CheckEnabled{"enable_action_recording<br/>flag?"}
        CreateRecorder["ActionRecorder()"]
        InjectScript["_inject_action_recorder(page)"]
    end
    
    subgraph "Browser Context"
        JSInjection["JavaScript injection<br/>(add_init_script)"]
        EventListeners["DOM event listeners<br/>click, input, keydown"]
        ConsoleLog["console.log('__ACTION__' + JSON)"]
    end
    
    subgraph "Python Side"
        ConsoleHandler["page.on('console')"]
        ParseJSON["Parse action JSON"]
        FilterDuplicates["Filter duplicate navigations"]
        AddToRecorder["ActionRecorder.add_action()"]
    end
    
    subgraph "Action Storage"
        ActionsArray["List[RecordedAction]"]
        SaveJSON["actions.json"]
    end
    
    subgraph "Code Generation"
        PlaywrightGen["PlaywrightCodeGenerator"]
        CleanActions["_clean_actions()"]
        GenerateScript["generate() -> Python script"]
    end
    
    CheckEnabled-->|"True"| CreateRecorder
    CreateRecorder-->InjectScript
    InjectScript-->JSInjection
    JSInjection-->EventListeners
    EventListeners-->ConsoleLog
    ConsoleLog-->ConsoleHandler
    ConsoleHandler-->ParseJSON
    ParseJSON-->FilterDuplicates
    FilterDuplicates-->AddToRecorder
    AddToRecorder-->ActionsArray
    ActionsArray-->SaveJSON
    SaveJSON-->PlaywrightGen
    PlaywrightGen-->CleanActions
    CleanActions-->GenerateScript
```

Sources: [src/reverse_api/browser.py:225-409](), [src/reverse_api/action_recorder.py:21-51](), [src/reverse_api/playwright_codegen.py:9-131]()

### Action Capture Mechanism

Actions are captured using a console.log interception pattern that works reliably across frames and doesn't interfere with page functionality.

**JavaScript injection** ([src/reverse_api/browser.py:237-381]()):

The injected JavaScript establishes DOM event listeners for:
- **Click events**: Captures element selector with priority-based selection strategy
- **Input events**: Records form fills on `<input>` and `<textarea>` elements
- **Keydown events**: Captures Enter key presses
- **Navigation events**: Logs top-level page navigations (excluding iframes)

**Selector priority algorithm** ([src/reverse_api/browser.py:244-316]()):

| Priority | Selector Type | Example | Rationale |
|----------|--------------|---------|-----------|
| 1 | `data-testid` | `[data-testid="submit-btn"]` | Semantic and stable |
| 2 | Element ID | `#login-form` | Unique and short IDs only (< 20 chars) |
| 3 | Parent ID + path | `#container > button.primary` | Structural stability |
| 4 | Name attribute | `[name="username"]` | Form field semantics |
| 5 | aria-label | `[aria-label="Search"]` | Accessibility markers |
| 6 | Role + text | `button:has-text("Submit")` | User-visible text |
| 7 | Link text | `a:has-text("Learn More")` | Navigation semantics |
| 8 | Tag + class | `button.submit-btn` | CSS selectors |

**Console interception** ([src/reverse_api/browser.py:387-409]()):
```python
def on_console(msg):
    text = msg.text
    if text.startswith('__ACTION__'):
        action_json = text[10:]  # Remove prefix
        action_data = json.loads(action_json)
        if self.action_recorder:
            self.action_recorder.add_action(RecordedAction(**action_data))

page.on("console", on_console)
```

**Filtering duplicate navigations** ([src/reverse_api/browser.py:394-399]()): A mutable list tracks the last URL to prevent logging the same navigation multiple times from different events.

Sources: [src/reverse_api/browser.py:227-409]()

### RecordedAction Data Model

Actions are represented as dataclasses with type-specific fields.

**RecordedAction definition** ([src/reverse_api/action_recorder.py:9-18]()):
```python
@dataclass
class RecordedAction:
    type: str  # "click", "fill", "navigate", "press"
    selector: Optional[str] = None
    value: Optional[str] = None
    url: Optional[str] = None
    timestamp: float = 0.0
    metadata: Optional[dict] = None
```

**Action types**:
- **click**: `selector` identifies the clicked element
- **fill**: `selector` + `value` for input fields
- **press**: `selector` + `value` (e.g., "Enter") for key presses
- **navigate**: `url` for page navigations

**ActionRecorder storage** ([src/reverse_api/action_recorder.py:21-40]()):
- Maintains `List[RecordedAction]` in memory
- `save(path)` serializes to JSON using `dataclasses.asdict()`
- `load(path)` reconstructs from JSON

Sources: [src/reverse_api/action_recorder.py:9-51]()

### Playwright Script Generation

Recorded actions are transformed into executable Playwright automation scripts by `PlaywrightCodeGenerator`.

**Generation process** ([src/reverse_api/playwright_codegen.py:48-130]()):

1. **Action cleaning** ([playwright_codegen.py:16-38]()): Deduplicate consecutive `fill` actions on the same selector, keeping only the last value
2. **Script scaffolding**: Generate browser launch code with stealth arguments
3. **Action translation**: Convert each `RecordedAction` to Playwright API calls
4. **Navigation deduplication**: Skip redundant navigations to similar URLs (same base path)
5. **Timing injection**: Add `wait_for_timeout(1000)` between actions

**Generated script structure**:
```python
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False, args=STEALTH_ARGS)
    context = browser.new_context(user_agent="...")
    page = context.new_page()
    
    page.goto("https://example.com")
    page.click("#search-button")
    page.fill("[name='query']", "search term")
    page.press("[name='query']", "Enter")
    page.wait_for_timeout(1000)
    
    context.close()
    browser.close()
```

**Action-to-Playwright mapping** ([src/reverse_api/playwright_codegen.py:94-114]()):
- `click` → `page.click(selector)`
- `fill` → `page.fill(selector, value)`
- `press` → `page.press(selector, key)`
- `navigate` → `page.goto(url)` (with deduplication)

Sources: [src/reverse_api/playwright_codegen.py:9-131]()

---

## Tag-Based Workflow Variations

Manual Mode supports special tags that modify the default workflow behavior. Tags are prefixed with `@` and parsed by the CLI.

**Tag Processing Flow**

```mermaid
graph TB
    UserInput["User enters prompt"]
    CheckTags{"Prompt contains<br/>@tag?"}
    ParseRecordOnly["parse_record_only_tag()"]
    ParseCodegen["parse_codegen_tag()"]
    StandardFlow["Standard workflow"]
    
    RecordOnlyFlow["HAR recording only<br/>Skip reverse engineering"]
    CodegenFlow["HAR + action recording<br/>Generate Playwright script"]
    
    SetFlag["Set reverse_engineer=False"]
    EnableActions["Set enable_action_recording=True"]
    
    LaunchBrowser["ManualBrowser.start()"]
    GenerateClient["Run reverse engineering"]
    GenerateScript["PlaywrightCodeGenerator.generate()"]
    DisplayTip["Display run_id tip for later"]
    
    UserInput-->CheckTags
    CheckTags-->|"@record-only"| ParseRecordOnly
    CheckTags-->|"@codegen"| ParseCodegen
    CheckTags-->|"None"| StandardFlow
    
    ParseRecordOnly-->SetFlag
    SetFlag-->RecordOnlyFlow
    RecordOnlyFlow-->LaunchBrowser
    LaunchBrowser-->DisplayTip
    
    ParseCodegen-->EnableActions
    EnableActions-->CodegenFlow
    CodegenFlow-->LaunchBrowser
    LaunchBrowser-->GenerateScript
    
    StandardFlow-->LaunchBrowser
    LaunchBrowser-->GenerateClient
```

Sources: [src/reverse_api/cli.py:1005-1056](), [src/reverse_api/utils.py]()

### @record-only Tag

The `@record-only` tag captures browser traffic without triggering reverse engineering, useful for building a library of HAR files for later analysis.

**Usage**: `@record-only navigate checkout flow`

**Behavior** ([src/reverse_api/cli.py:1017-1019]()):
```python
if parsed_record_only["is_record_only"]:
    reverse_engineer = False
    prompt = parsed_record_only["prompt"]
```

**Output** ([src/reverse_api/cli.py:1041-1045]()):
- HAR file saved to `~/.reverse-api/runs/scripts/{run_id}/recording.har`
- Displays run_id for later use with Engineer Mode
- No API client code generated

**Use cases**:
- Collecting multiple HAR files from different user flows
- Capturing traffic when reverse engineering will be done later
- Building a corpus for testing engineer prompts

### @codegen Tag

The `@codegen` tag enables action recording to generate reusable Playwright automation scripts.

**Usage**: `@codegen navigate to google`

**Behavior** ([src/reverse_api/cli.py:1021-1024]()):
```python
if parsed_codegen["is_codegen"]:
    enable_action_recording = True
    prompt = parsed_codegen["prompt"]
```

**Output generation** ([src/reverse_api/cli.py:1047-1056]()):
```python
if enable_action_recording and actions_path.exists():
    recorder = ActionRecorder.load(actions_path)
    generator = PlaywrightCodeGenerator(
        actions=recorder.get_actions(),
        start_url=url
    )
    script_content = generator.generate()
    # Save to automation.py
```

**Output files**:
- `actions.json`: Raw recorded actions
- `automation.py`: Generated Playwright script

**Script characteristics**:
- Includes stealth Chrome arguments
- Adds 1-second delays between actions
- Deduplicates redundant navigations
- Preserves only the last `fill` for each field

Sources: [src/reverse_api/cli.py:1005-1056](), [src/reverse_api/utils.py]()

---

## CLI Integration

Manual Mode is invoked through the REPL-style CLI with mode cycling and autocomplete support.

**CLI Entry Point and Mode Selection**

```mermaid
graph TB
    REPLLoop["repl_loop()<br/>(cli.py:354)"]
    PromptOptions["prompt_interactive_options()<br/>(cli.py:63)"]
    ModeState["mode_state = {'mode': 'manual'}"]
    
    subgraph "User Input Handling"
        PromptSession["PromptSession with<br/>EnhancedCompleter"]
        ShiftTab["Shift+Tab key binding"]
        CycleMode["Cycle through MODES array"]
        RenderPrompt["get_prompt() with<br/>mode color"]
    end
    
    subgraph "Tag Parsing"
        CheckRecordOnly{"Contains<br/>@record-only?"}
        CheckCodegen{"Contains<br/>@codegen?"}
        ParseTags["Parse and extract<br/>clean prompt"]
    end
    
    subgraph "URL Prompt"
        AskURL["questionary.text()<br/>'> url'"]
        OptionalURL["(Enter for none)"]
    end
    
    subgraph "Browser Launch"
        CreateManual["ManualBrowser(<br/>run_id, prompt,<br/>enable_action_recording)"]
        StartBrowser["manual.start(url)"]
        WaitClose["User interacts<br/>& closes browser"]
    end
    
    subgraph "Post-Session Processing"
        CheckRE{"reverse_engineer<br/>flag?"}
        DispatchEngineer["run_reverse_engineering()"]
        CheckCodegen2{"enable_action_recording<br/>flag?"}
        GeneratePlaywright["PlaywrightCodeGenerator"]
        DisplayRunId["Display run_id tip"]
    end
    
    REPLLoop-->PromptOptions
    PromptOptions-->ModeState
    ModeState-->PromptSession
    PromptSession-->ShiftTab
    ShiftTab-->CycleMode
    CycleMode-->RenderPrompt
    RenderPrompt-->CheckRecordOnly
    CheckRecordOnly-->CheckCodegen
    CheckCodegen-->ParseTags
    ParseTags-->AskURL
    AskURL-->OptionalURL
    OptionalURL-->CreateManual
    CreateManual-->StartBrowser
    StartBrowser-->WaitClose
    WaitClose-->CheckRE
    CheckRE-->|"True"| DispatchEngineer
    CheckRE-->|"False"| CheckCodegen2
    CheckCodegen2-->|"True"| GeneratePlaywright
    CheckCodegen2-->|"False"| DisplayRunId
```

Sources: [src/reverse_api/cli.py:354-526](), [src/reverse_api/cli.py:63-341](), [src/reverse_api/cli.py:1005-1056]()

### Interactive Prompt System

The CLI uses `prompt_toolkit` for rich terminal interaction with autocomplete and mode cycling.

**Prompt components** ([src/reverse_api/cli.py:217-242]()):
- **Dynamic mode indicator**: Shows current mode with color coding
- **Command completer**: Autocompletes `/settings`, `/history`, `/messages`
- **Tag completer**: Suggests `@record-only`, `@codegen` in manual mode
- **History suggestions**: Arrow-key navigation through previous prompts

**Mode cycling** ([src/reverse_api/cli.py:191-199]()):
```python
@kb.add("s-tab")  # Shift+Tab
def cycle_mode(event):
    mode_state["mode_index"] = (mode_state["mode_index"] + 1) % len(MODES)
    mode_state["mode"] = MODES[mode_state["mode_index"]]
    event.app.invalidate()
```

**Mode order**: manual → engineer → agent → collector (cycles with Shift+Tab)

### run_manual_capture Function

The `run_manual_capture` function orchestrates the complete Manual Mode workflow.

**Function signature** ([src/reverse_api/cli.py:1005-1007]()):
```python
def run_manual_capture(
    prompt: str,
    url: str | None = None,
    reverse_engineer: bool = True,
    model: str | None = None,
) -> None
```

**Execution steps**:

1. **Tag parsing** ([cli.py:1014-1024]()): Extract `@record-only` and `@codegen` tags
2. **Run ID generation** ([cli.py:1026]()): Create unique session identifier
3. **Browser launch** ([cli.py:1028-1031]()): Initialize `ManualBrowser` with flags
4. **HAR capture** ([cli.py:1033]()): Block until browser closed
5. **Conditional processing**:
   - If `@record-only`: Display run_id tip ([cli.py:1041-1045]())
   - If `@codegen`: Generate Playwright script ([cli.py:1047-1056]())
   - If `reverse_engineer=True`: Call `run_reverse_engineering()` ([cli.py:1038]())

**Session history** ([src/reverse_api/cli.py:1058-1069]()):
- Save run metadata to `history.json` via `SessionManager`
- Store run_id, prompt, timestamp, paths, mode, model

Sources: [src/reverse_api/cli.py:1005-1069]()

---

## Output Structure

Manual Mode produces a structured output directory containing captured traffic, metadata, and optionally generated code.

**Output Directory Hierarchy**

```mermaid
graph TB
    subgraph "Permanent Storage"
        RunsDir["~/.reverse-api/runs/scripts/{run_id}/"]
        HARFile["recording.har"]
        MetadataFile["metadata.json"]
        ActionsFile["actions.json (if @codegen)"]
        ScriptsSubdir["Generated scripts<br/>(if reverse_engineer=True)"]
    end
    
    subgraph "Local Copy (Symlink/Copy)"
        LocalDir["./scripts/{descriptive_name}/"]
        LocalHAR["recording.har"]
        LocalScripts["API client files"]
    end
    
    subgraph "Files in Generated Scripts"
        APIClient["api_client.py/js/ts"]
        README["README.md"]
        Examples["example_usage.py/js/ts"]
        Requirements["requirements.txt (Python only)"]
    end
    
    RunsDir-->HARFile
    RunsDir-->MetadataFile
    RunsDir-->ActionsFile
    RunsDir-->ScriptsSubdir
    
    ScriptsSubdir-->APIClient
    ScriptsSubdir-->README
    ScriptsSubdir-->Examples
    ScriptsSubdir-->Requirements
    
    RunsDir-.->|"Copy/symlink"| LocalDir
    LocalDir-->LocalHAR
    LocalDir-->LocalScripts
```

Sources: [src/reverse_api/cli.py:1005-1069](), [src/reverse_api/browser.py:411-421](), [src/reverse_api/browser.py:669-676]()

### File Descriptions

| File | Purpose | When Created |
|------|---------|--------------|
| `recording.har` | HTTP Archive with all network traffic | Every session |
| `metadata.json` | Session metadata (run_id, prompt, timestamps) | Every session |
| `actions.json` | Recorded user actions | When `@codegen` used |
| `automation.py` | Generated Playwright script | When `@codegen` used |
| `api_client.{py,js,ts}` | Generated API client code | When `reverse_engineer=True` |
| `README.md` | Documentation for generated API client | When `reverse_engineer=True` |
| `example_usage.{py,js,ts}` | Usage examples | When `reverse_engineer=True` |

### Output Locations

**Permanent storage** ([src/reverse_api/cli.py:1065-1069]()):
- Always: `~/.reverse-api/runs/scripts/{run_id}/`
- Configured via `config.json` → `output_dir` setting

**Local copy** ([src/reverse_api/engineer.py]()):
- Created by engineer classes during reverse engineering
- Path: `./scripts/{descriptive_name}/`
- Name generated from prompt via `generate_folder_name()`

**run_id format**: 8-character alphanumeric (e.g., `a3k9m2x7`)
**Generation**: [src/reverse_api/utils.py]() `generate_run_id()` uses `secrets.token_hex(4)`

Sources: [src/reverse_api/cli.py:1058-1069](), [src/reverse_api/utils.py]()

---

## Implementation Reference

### ManualBrowser Class Hierarchy

```mermaid
classDiagram
    class ManualBrowser {
        +str run_id
        +str prompt
        +str|None output_dir
        +bool use_real_chrome
        +bool enable_action_recording
        +Path har_dir
        +Path har_path
        +Path metadata_path
        +ActionRecorder|None action_recorder
        -Playwright _playwright
        -Browser|None _browser
        -BrowserContext|None _context
        -str _user_agent
        -bool _using_persistent
        
        +start(start_url) Path
        +close() Path
        -_start_with_real_chrome(start_url) Path
        -_start_with_stealth_chromium(start_url) Path
        -_inject_stealth(page) None
        -_inject_action_recorder(page) None
        -_save_metadata(end_time) None
        -_handle_signal(signum, frame) None
    }
    
    class ActionRecorder {
        +List~RecordedAction~ actions
        +add_action(action) None
        +get_actions() List~RecordedAction~
        +save(path) None
        +load(path) ActionRecorder
    }
    
    class RecordedAction {
        +str type
        +str|None selector
        +str|None value
        +str|None url
        +float timestamp
        +dict|None metadata
    }
    
    class PlaywrightCodeGenerator {
        +List~RecordedAction~ actions
        +str|None start_url
        -_clean_actions(actions) List~RecordedAction~
        -_get_base_url(url) str|None
        +generate() str
    }
    
    ManualBrowser --> ActionRecorder : "creates (optional)"
    ActionRecorder --> RecordedAction : "stores list of"
    PlaywrightCodeGenerator --> RecordedAction : "reads list from"
```

Sources: [src/reverse_api/browser.py:192-677](), [src/reverse_api/action_recorder.py:9-51](), [src/reverse_api/playwright_codegen.py:9-131]()

### Key Method Call Sequences

**Standard Manual Mode**:
1. `cli.py:run_manual_capture()` → `ManualBrowser(reverse_engineer=True)`
2. `ManualBrowser.start()` → `_start_with_real_chrome()` or `_start_with_stealth_chromium()`
3. User interaction (browser blocks)
4. User closes browser
5. `ManualBrowser.close()` → Save HAR + metadata
6. `cli.py:run_reverse_engineering()` → Engineer mode

**@record-only Mode**:
1. `cli.py:run_manual_capture()` → `ManualBrowser(reverse_engineer=False)`
2. `ManualBrowser.start()` → Browser session
3. `ManualBrowser.close()` → Save HAR + metadata only
4. Display run_id tip (no engineer call)

**@codegen Mode**:
1. `cli.py:run_manual_capture()` → `ManualBrowser(enable_action_recording=True)`
2. `ManualBrowser._inject_action_recorder()` → Set up console listeners
3. Browser session with action logging
4. `ManualBrowser.close()` → Save HAR + `actions.json`
5. `PlaywrightCodeGenerator.generate()` → Create `automation.py`

Sources: [src/reverse_api/cli.py:1005-1069](), [src/reverse_api/browser.py:192-677]()

---

## Configuration and Customization

Manual Mode behavior is controlled through `config.json` settings and command-line options.

### Configuration Settings

**Relevant config.json fields**:
```json
{
  "output_dir": null,
  "output_language": "python",
  "claude_code_model": "claude-sonnet-4-5",
  "opencode_model": "claude-sonnet-4-5",
  "sdk": "claude"
}
```

**Setting descriptions**:

| Setting | Effect on Manual Mode | Default |
|---------|----------------------|---------|
| `output_dir` | Override default HAR storage location | `null` (uses `~/.reverse-api/runs`) |
| `output_language` | Language for generated API client | `"python"` |
| `claude_code_model` / `opencode_model` | Model used for reverse engineering | `"claude-sonnet-4-5"` |
| `sdk` | SDK for reverse engineering (claude/opencode) | `"claude"` |

**Accessing settings**: [src/reverse_api/config.py]() `ConfigManager` class manages `~/.reverse-api/config.json`

### Command-Line Options

Manual Mode can be invoked directly with options (bypassing REPL):

```bash
reverse-api-engineer manual --model claude-opus-4-5
```

**Available options** (from Click command definitions in [src/reverse_api/cli.py]()):
- `--model`: Override model selection
- `--url`: Provide starting URL directly
- `--no-reverse-engineer`: Equivalent to `@record-only` tag

### Runtime Behavior Flags

**ManualBrowser initialization parameters** ([src/reverse_api/browser.py:200-212]()):
```python
def __init__(
    self,
    run_id: str,
    prompt: str,
    output_dir: str | None = None,
    use_real_chrome: bool = True,
    enable_action_recording: bool = False,
):
```

**Flag effects**:
- `use_real_chrome=True`: Attempt Real Chrome mode (fallback to Stealth)
- `use_real_chrome=False`: Force Stealth Chromium mode
- `enable_action_recording=True`: Enable action recording for Playwright codegen

Sources: [src/reverse_api/config.py](), [src/reverse_api/cli.py:1005-1056](), [src/reverse_api/browser.py:200-212]()

---

# Page: Agent Mode

# Agent Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/reverse_api/browser.py](src/reverse_api/browser.py)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)

</details>



## Purpose and Scope

Agent Mode provides AI-driven autonomous browser automation for capturing network traffic. Unlike Manual Mode (see [3.1](#3.1)), which requires human interaction, Agent Mode delegates browser control to AI agents that execute tasks based on natural language instructions. This mode is distinct from Auto Mode (see [3.5](#3.5)), which combines browser automation with real-time reverse engineering in a single unified workflow.

Agent Mode supports three provider configurations:
- **browser-use**: Third-party library for AI browser automation
- **stagehand**: Third-party library optimized for Computer Use models
- **auto**: Routes to Auto Mode for MCP-based automation (see [3.5](#3.5))

Sources: [README.md:156-174](), [cli.py:494-502]()

---

## System Overview

Agent Mode operates as a wrapper around external AI browser automation libraries. When invoked, it creates an autonomous agent that interprets task instructions, navigates websites, interacts with elements, and captures HTTP Archive (HAR) files containing all network traffic. The system validates API keys, manages browser lifecycle, and optionally triggers reverse engineering on captured traffic.

The default configuration uses `agent_provider: "auto"`, which redirects to Auto Mode's MCP-based implementation rather than using the `AgentBrowser` class.

**Key Components:**
- `AgentBrowser` class: Manages browser-use and stagehand provider sessions
- `run_agent_capture()`: CLI entry point for agent mode execution
- `parse_agent_model()`: Validates and parses model configuration strings
- HAR capture: Integrated into each provider's browser session

Sources: [browser.py:792-798](), [cli.py:1229-1236]()

---

## Agent Providers

### Provider Selection

The active agent provider is controlled by the `agent_provider` configuration setting, which accepts three values:

| Provider | Implementation | Default Model | Installation |
|----------|---------------|---------------|--------------|
| `browser-use` | browser-use library | `bu-llm` | `pip install 'reverse-api-engineer[agent]'` + git commit |
| `stagehand` | Stagehand library | `openai/computer-use-preview-2025-03-11` | `pip install 'reverse-api-engineer[agent]'` |
| `auto` | MCP-based (Auto Mode) | SDK-dependent | Base package only |

Sources: [README.md:167-174](), [browser.py:808-809]()

---

### Browser-Use Provider

The `browser-use` provider wraps the browser-use library, which offers built-in HAR recording and supports multiple LLM providers. It is designed for general-purpose browser automation tasks.

**Supported Models:**

| Model String | Provider | Required API Key | Notes |
|--------------|----------|------------------|-------|
| `bu-llm` | Browser-Use | `BROWSER_USE_API_KEY` | Default, proprietary model |
| `openai/gpt-4` | OpenAI | `OPENAI_API_KEY` | GPT-4 series |
| `openai/gpt-3.5-turbo` | OpenAI | `OPENAI_API_KEY` | GPT-3.5 series |
| `google/gemini-pro` | Google | `GOOGLE_API_KEY` | Gemini Pro |
| `google/gemini-1.5-pro` | Google | `GOOGLE_API_KEY` | Gemini 1.5 Pro |

**HAR Capture Mechanism:**

The browser-use provider uses the library's built-in HAR recording via the `Browser()` constructor:

```python
browser = Browser(
    record_har_path=str(self.har_path),
    record_har_mode="full",
    record_har_content="embed",
)
```

Network traffic is automatically captured from browser initialization through closure. The HAR file is finalized when `browser.stop()` is called.

**Execution Flow:**

```mermaid
graph TB
    Start["run_agent_capture()"]
    Parse["parse_agent_model()<br/>Validate model format"]
    Validate["validate_api_key()<br/>Check API key exists"]
    CreateLLM["Create LLM instance<br/>ChatBrowserUse / ChatOpenAI / ChatGoogle"]
    CreateBrowser["Browser(record_har_path=...)"]
    StartBrowser["browser.start()"]
    CreateAgent["Agent(task, llm, browser)"]
    Execute["agent.run()"]
    Stop["browser.stop()"]
    SaveHAR["HAR file finalized"]
    
    Start --> Parse
    Parse --> Validate
    Validate --> CreateLLM
    CreateLLM --> CreateBrowser
    CreateBrowser --> StartBrowser
    StartBrowser --> CreateAgent
    CreateAgent --> Execute
    Execute --> Stop
    Stop --> SaveHAR
```

Sources: [browser.py:858-1000](), [browser.py:922-948]()

---

### Stagehand Provider

The `stagehand` provider wraps the Stagehand library, which specializes in Computer Use API models from OpenAI and Anthropic. It uses Playwright's `route_from_har()` method with the `update=True` flag to record network traffic.

**Supported Models:**

| Model String | Provider | Required API Key | Computer Use |
|--------------|----------|------------------|--------------|
| `openai/computer-use-preview-2025-03-11` | OpenAI | `OPENAI_API_KEY` | Yes |
| `anthropic/claude-sonnet-4-5-20250929` | Anthropic | `ANTHROPIC_API_KEY` | Yes |
| `anthropic/claude-haiku-4-5-20251001` | Anthropic | `ANTHROPIC_API_KEY` | Yes |
| `anthropic/claude-opus-4-5-20251101` | Anthropic | `ANTHROPIC_API_KEY` | Yes |

**HAR Capture Mechanism:**

Stagehand does not provide built-in HAR recording. The implementation creates an empty HAR structure and uses Playwright's `route_from_har()` with `update=True` to record traffic:

```python
# Create empty HAR file
empty_har = {
    "log": {
        "version": "1.2",
        "creator": {"name": "reverse-api-engineer", "version": __version__},
        "pages": [],
        "entries": [],
    }
}

# Enable HAR recording
await stagehand.context.route_from_har(
    str(self.har_path),
    update=True,  # Records new HAR file
    not_found="abort",
)
```

This approach leverages Playwright's native HAR recording capabilities through the Stagehand context.

**Execution Flow:**

```mermaid
graph TB
    Start["run_agent_capture()"]
    Parse["parse_agent_model()<br/>Validate Computer Use model"]
    Validate["validate_api_key()<br/>Check OPENAI_API_KEY or ANTHROPIC_API_KEY"]
    CreateStagehand["Stagehand(env='LOCAL', verbose=0)"]
    Init["stagehand.init()"]
    SetupHAR["Create empty HAR<br/>context.route_from_har(update=True)"]
    CreateAgent["stagehand.agent(provider, model, options)"]
    Execute["agent.execute({instruction, maxSteps})"]
    Close["stagehand.close()"]
    SaveHAR["HAR file finalized"]
    
    Start --> Parse
    Parse --> Validate
    Validate --> CreateStagehand
    CreateStagehand --> Init
    Init --> SetupHAR
    SetupHAR --> CreateAgent
    CreateAgent --> Execute
    Execute --> Close
    Close --> SaveHAR
```

Sources: [browser.py:1002-1183](), [browser.py:1045-1073]()

---

### Auto Provider

When `agent_provider` is set to `"auto"`, the system routes to Auto Mode instead of using the `AgentBrowser` class. This is the default configuration.

Auto Mode combines MCP-based browser automation with real-time reverse engineering in a single workflow. For details, see [Auto Mode](#3.5).

Sources: [cli.py:1267-1273](), [README.md:169-170]()

---

## Configuration Management

### Settings File

Agent mode configuration is stored in `~/.reverse-api/config.json`:

```json
{
  "agent_provider": "auto",
  "browser_use_model": "bu-llm",
  "stagehand_model": "openai/computer-use-preview-2025-03-11"
}
```

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `agent_provider` | string | `"auto"` | Active provider: `"browser-use"`, `"stagehand"`, or `"auto"` |
| `browser_use_model` | string | `"bu-llm"` | Model for browser-use provider |
| `stagehand_model` | string | `"openai/computer-use-preview-2025-03-11"` | Model for stagehand provider |

Sources: [README.md:243-257](), [cli.py:648-669]()

---

### Interactive Configuration

Use the `/settings` command in the CLI to modify agent configuration:

```
[manual] > /settings

Settings [Current Configuration]
  Agent Provider         auto
  Browser-Use Model      bu-llm
  Stagehand Model        openai/computer-use-preview-2025-03-11

> Agent Provider
> Browser-Use Model
> Stagehand Model
> Back
```

Model validation occurs when changing settings. Invalid formats trigger error messages with supported options.

Sources: [cli.py:528-833](), [cli.py:648-790]()

---

### API Key Requirements

Each provider requires specific environment variables:

**Browser-Use Provider:**
```bash
export BROWSER_USE_API_KEY="your-key"  # For bu-llm
export OPENAI_API_KEY="your-key"       # For OpenAI models
export GOOGLE_API_KEY="your-key"       # For Google models
```

**Stagehand Provider:**
```bash
export OPENAI_API_KEY="your-key"       # For OpenAI models
export ANTHROPIC_API_KEY="your-key"    # For Anthropic models
```

The system validates API keys before agent execution using `validate_api_key()`:

Sources: [README.md:296-302](), [browser.py:767-790]()

---

## Workflow and Execution

### CLI Invocation

Agent mode is accessed by switching to agent mode in the REPL (use `Shift+Tab` to cycle modes):

```
$ reverse-api-engineer

[agent] > Go to google.com and search for 'OpenAI'
 > url (Enter for none): 

 agent mode starting...
 ━ abc123def
 task  Go to google.com and search for 'OpenAI'

 starting browser with har...
 browser started
 agent task completed
 result:
  Search results for 'OpenAI' displayed

 har saved: 45231 bytes
 metadata synced
```

Sources: [cli.py:374-414](), [cli.py:494-502]()

---

### Tags and Modifiers

Agent mode supports the `@record-only` tag to skip reverse engineering:

```
[agent] > @record-only navigate checkout flow
 > url: https://example.com/shop

 agent mode starting...
 ...
 recording complete
 run_id: abc123def
 use @id abc123def <prompt> to engineer later
```

The `@codegen` tag is not supported in agent mode (it is specific to Manual Mode).

Sources: [cli.py:1248-1255](), [README.md:211-213]()

---

### Execution Pipeline

The complete execution flow from CLI input to saved artifacts:

```mermaid
sequenceDiagram
    participant User
    participant CLI["cli.py<br/>run_agent_capture()"]
    participant AgentBrowser["browser.py<br/>AgentBrowser"]
    participant Provider["Agent Library<br/>browser-use/stagehand"]
    participant HAR["HAR File<br/>recording.har"]
    participant Session["session.py<br/>SessionManager"]
    
    User->>CLI: Enter task in agent mode
    CLI->>CLI: generate_run_id()
    CLI->>CLI: parse_record_only_tag()
    CLI->>Session: add_run(run_id, prompt, mode='agent')
    
    alt agent_provider == "auto"
        CLI->>CLI: run_auto_capture()
        Note over CLI: See Auto Mode docs
    else browser-use or stagehand
        CLI->>AgentBrowser: AgentBrowser(run_id, prompt)
        AgentBrowser->>AgentBrowser: validate API key
        AgentBrowser->>Provider: Initialize browser with HAR
        Provider->>HAR: Start recording
        AgentBrowser->>Provider: agent.run() / agent.execute()
        Provider->>Provider: Navigate and interact
        Provider->>HAR: Record network traffic
        Provider->>AgentBrowser: Task complete
        AgentBrowser->>Provider: browser.stop() / stagehand.close()
        Provider->>HAR: Finalize HAR file
        AgentBrowser->>AgentBrowser: _save_metadata()
        AgentBrowser-->>CLI: har_path
        
        alt reverse_engineer == True
            CLI->>User: Prompt for new engineer prompt (optional)
            CLI->>CLI: run_engineer(run_id, har_path)
            CLI->>Session: update_run(usage, script_path)
        else @record-only
            CLI->>User: Display run_id tip
        end
    end
```

Sources: [cli.py:1229-1366](), [browser.py:1185-1218]()

---

### Result Extraction

Both providers extract task results differently:

**Browser-Use:**
```python
if agent_result and hasattr(agent_result, "final_result"):
    final_result_attr = agent_result.final_result
    final_message = final_result_attr() if callable(final_result_attr) else final_result_attr
```

**Stagehand:**
```python
if isinstance(agent_result, dict):
    task_success = agent_result.get("success", False)
    final_message = agent_result.get("message") or agent_result.get("result")
elif hasattr(agent_result, "success"):
    task_success = agent_result.success
    final_message = str(agent_result.message) if hasattr(agent_result, "message") else "Task completed"
```

Sources: [browser.py:975-983](), [browser.py:1120-1160]()

---

## Implementation Architecture

### Class Structure

```mermaid
classDiagram
    class AgentBrowser {
        +str run_id
        +str prompt
        +str agent_provider
        +str browser_use_model
        +str stagehand_model
        +Path har_path
        +start() Path
        -_run_with_har_capture() dict
        -_run_with_browser_use() dict
        -_run_with_stagehand() dict
        -_save_metadata() None
    }
    
    class ConfigManager {
        +get(key, default)
        +set(key, value)
    }
    
    class SessionManager {
        +add_run(run_id, prompt, mode)
        +update_run(run_id, usage, paths)
        +get_run(run_id)
    }
    
    AgentBrowser --> ConfigManager: "reads agent_provider,\nbrowser_use_model,\nstagehand_model"
    AgentBrowser --> SessionManager: "stores run metadata"
    
    note for AgentBrowser "Manages browser-use\nand stagehand sessions"
```

Sources: [browser.py:792-826](), [cli.py:1276-1285]()

---

### File Organization

Agent mode implementation spans multiple files:

| File | Lines | Purpose |
|------|-------|---------|
| `browser.py` | 792-1243 | `AgentBrowser` class, provider implementations, model parsing |
| `cli.py` | 1229-1366 | `run_agent_capture()` CLI entry point, session management |
| `cli.py` | 648-790 | Settings UI for agent configuration |
| `browser.py` | 680-790 | Model validation and API key checking utilities |

Sources: [browser.py:1-1243](), [cli.py:1-1720]()

---

### Model Parsing Flow

The `parse_agent_model()` function validates model strings and enforces provider-specific constraints:

```mermaid
graph TB
    Input["Model String<br/>e.g. 'openai/gpt-4'"]
    CheckBU["Check if 'bu-llm'"]
    SplitSlash["Split on '/'"]
    ValidateBrowserUse["Validate browser-use models<br/>Allow: bu-llm, openai/*, google/*"]
    ValidateStagehand["Validate stagehand models<br/>Require: Computer Use models only"]
    Return["Return (provider, model_name)"]
    Error["Raise ValueError"]
    
    Input --> CheckBU
    CheckBU -->|Yes| Return
    CheckBU -->|No| SplitSlash
    SplitSlash -->|agent_provider=browser-use| ValidateBrowserUse
    SplitSlash -->|agent_provider=stagehand| ValidateStagehand
    ValidateBrowserUse -->|Valid| Return
    ValidateBrowserUse -->|Invalid| Error
    ValidateStagehand -->|Valid| Return
    ValidateStagehand -->|Invalid| Error
```

Sources: [browser.py:680-731]()

---

### HAR Capture Comparison

The two providers use different mechanisms for HAR recording:

| Aspect | Browser-Use | Stagehand |
|--------|-------------|-----------|
| **Method** | Native library support | Playwright `route_from_har()` |
| **Setup** | `Browser(record_har_path=...)` | `context.route_from_har(path, update=True)` |
| **Timing** | Initialized at browser creation | Initialized after stagehand.init() |
| **Content** | Full HAR with embedded content | Full HAR with embedded content |
| **Finalization** | Automatic on `browser.stop()` | Automatic on `stagehand.close()` |

Both methods produce standard HAR 1.2 format files compatible with the reverse engineering pipeline.

Sources: [browser.py:952-957](), [browser.py:1045-1073]()

---

## Output Artifacts

### HAR File Structure

All agent providers write HAR files to `~/.reverse-api/runs/har/{run_id}/recording.har`:

```
~/.reverse-api/runs/har/abc123def/
├── recording.har      # Network traffic capture
└── metadata.json      # Session metadata
```

The metadata file contains execution details:

```json
{
  "run_id": "abc123def",
  "prompt": "Go to google.com and search for 'OpenAI'",
  "mode": "agent",
  "agent_provider": "browser-use",
  "agent_model": "bu-llm",
  "start_time": "2024-01-15T10:30:00",
  "end_time": "2024-01-15T10:31:45",
  "har_file": "/path/to/recording.har",
  "start_url": null,
  "result": {
    "success": true,
    "message": "Search results displayed"
  }
}
```

Sources: [browser.py:829-849](), [cli.py:1276-1285]()

---

### Session History

Agent mode runs are tracked in `~/.reverse-api/history.json` with mode-specific metadata:

```json
{
  "runs": [
    {
      "run_id": "abc123def",
      "prompt": "Go to google.com and search for 'OpenAI'",
      "mode": "agent",
      "timestamp": "2024-01-15T10:30:00",
      "model": "claude-sonnet-4-5",
      "sdk": "claude",
      "paths": {
        "har_dir": "/path/to/har/abc123def",
        "script_path": "/path/to/scripts/abc123def"
      },
      "usage": {
        "input_tokens": 1200,
        "output_tokens": 800,
        "estimated_cost_usd": 0.015
      }
    }
  ]
}
```

This enables the `/history` command to display past agent runs with cost tracking.

Sources: [cli.py:1276-1285](), [cli.py:835-902]()

---

## Error Handling

### Common Error Scenarios

**Missing API Key:**
```
[agent] > navigate to example.com
 error: Missing OpenAI API key. Please set the OPENAI_API_KEY environment variable.
```

**Invalid Model Format:**
```
[agent] > /settings
> Stagehand Model
> anthropic/gpt-4

 error: Stagehand only supports OpenAI and Anthropic Computer Use models.
        Got: anthropic/gpt-4. Expected format: 'openai/{model}' or 'anthropic/{model}'
```

**Missing Agent Library:**
```
[agent] > navigate to example.com
 error: browser-use is required for agent mode. Install it with: 
        pip install git+https://github.com/browser-use/browser-use.git@49a345fb...
```

Sources: [browser.py:767-790](), [browser.py:680-731](), [browser.py:888-895]()

---

### Graceful Degradation

When agent execution fails, the system still attempts to save the HAR file if any traffic was captured:

```python
finally:
    if browser:
        try:
            await browser.stop()
            if self.har_path.exists():
                har_size = self.har_path.stat().st_size
                console.print(f" [dim]har saved: {har_size} bytes[/dim]")
        except Exception as e:
            console.print(f" [dim]browser stop error: {e}[/dim]")
```

This ensures partial captures are not lost even when agent tasks fail.

Sources: [browser.py:988-998](), [browser.py:1165-1172]()

---

## Integration with Reverse Engineering

After agent execution, the user can optionally trigger reverse engineering on the captured HAR file. The CLI prompts for this choice:

```python
wants_new_prompt = questionary.confirm(
    " > new prompt for engineer?",
    default=False,
).ask()

if wants_new_prompt:
    new_prompt = questionary.text(
        " > engineer prompt",
        instruction="(Enter to use original)",
        default="",
    ).ask()
    if new_prompt and new_prompt.strip():
        engineer_prompt = new_prompt.strip()

result = run_engineer(
    run_id=run_id,
    har_path=har_path,
    prompt=engineer_prompt,
    model=model,
    output_dir=output_dir,
)
```

This allows reusing the agent's task description or specifying a different goal for API client generation.

Sources: [cli.py:1302-1354]()

---

## Comparison with Other Modes

| Aspect | Agent Mode | Manual Mode | Auto Mode |
|--------|------------|-------------|-----------|
| **Browser Control** | AI agent | Human user | LLM via MCP |
| **HAR Capture** | Agent library | Playwright | MCP server |
| **Reverse Engineering** | Optional post-capture | Optional post-capture | Integrated real-time |
| **Use Case** | Autonomous tasks | Complex flows | Full pipeline |
| **Default Provider** | `auto` (routes to Auto Mode) | N/A | MCP-based |

For human-driven sessions, see [Manual Mode](#3.1). For integrated LLM-driven workflows, see [Auto Mode](#3.5).

Sources: [README.md:130-204]()

---

# Page: Engineer Mode

# Engineer Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/engineer.py](src/reverse_api/engineer.py)
- [src/reverse_api/opencode_engineer.py](src/reverse_api/opencode_engineer.py)
- [src/reverse_api/utils.py](src/reverse_api/utils.py)

</details>



## Purpose and Scope

Engineer Mode reprocesses existing HAR files captured from previous browser sessions to generate or refine API client code. Unlike Manual Mode (see [3.1](#3.1)) or Agent Mode (see [3.2](#3.2)) which include browser capture, Engineer Mode operates solely on already-recorded network traffic. For information about the base engineer implementation shared across SDKs, see [BaseEngineer](#5.1). For SDK-specific implementations, see [ClaudeEngineer](#5.2) and [OpenCodeEngineer](#5.3).

## Overview

Engineer Mode enables iterative refinement of reverse-engineered API clients without re-capturing browser traffic. Given a `run_id` from a previous session, it loads the associated HAR file and re-analyzes it with new instructions, different models, or alternative output formats.

**Key Capabilities:**
- Re-analyze existing HAR files with refined instructions
- Generate API clients in multiple languages (Python, JavaScript, TypeScript)
- Produce OpenAPI specifications instead of client code
- Start fresh or build incrementally on previous implementations
- Switch between Claude and OpenCode SDKs for different analysis approaches

**Sources:** [README.md:148-154](), [cli.py:419-492]()

## Input Syntax and Tag System

### Command Formats

Engineer Mode accepts several input patterns, each triggering different behaviors:

| Input Format | Behavior | Example |
|--------------|----------|---------|
| `@id <run_id>` | Switch context to specified run | `@id abc123` |
| `@id <run_id> <prompt>` | Re-analyze with additional instructions | `@id abc123 add retry logic` |
| `@id <run_id> --fresh <prompt>` | Start from scratch, ignore existing code | `@id abc123 --fresh use requests library` |
| `@docs` | Generate OpenAPI spec for latest run | `@docs` |
| `@id <run_id> @docs` | Generate OpenAPI spec for specific run | `@id abc123 @docs` |
| `<run_id>` | Quick context switch (if run exists) | `abc123` |
| `<prompt>` | Run on current context/latest run | `improve error handling` |

**Sources:** [README.md:219-239](), [cli.py:421-443](), [utils.py:252-340]()

### Tag Parsing Flow

```mermaid
flowchart TD
    Input["User Input"]
    Parse["parse_engineer_prompt()"]
    CheckDocs{"Input == '@docs'?"}
    ResolveLatest["Resolve latest run_id<br/>from session_manager"]
    CheckIdTag{"Matches '@id' pattern?"}
    ExtractId["Extract run_id, fresh flag,<br/>docs flag, prompt"]
    CheckRunExists{"run_id exists<br/>in history?"}
    ContextSwitch["Mode: Context Switch<br/>No new instructions"]
    ImplicitMode["Mode: Implicit<br/>Use latest run"]
    ExplicitMode["Mode: Explicit Tag<br/>Use specified run"]
    
    Input --> Parse
    Parse --> CheckDocs
    CheckDocs -->|Yes| ResolveLatest
    CheckDocs -->|No| CheckIdTag
    CheckIdTag -->|Yes| ExtractId
    CheckIdTag -->|No| CheckRunExists
    CheckRunExists -->|Yes| ContextSwitch
    CheckRunExists -->|No| ImplicitMode
    ExtractId --> ExplicitMode
    ResolveLatest --> ExplicitMode
    
    ExplicitMode --> Return["Return: run_id, fresh,<br/>docs, prompt, is_tag_command=True"]
    ContextSwitch --> Return2["Return: run_id,<br/>prompt='', is_tag_command=False"]
    ImplicitMode --> Return3["Return: latest_run_id,<br/>prompt=input, is_tag_command=False"]
```

**Diagram: Engineer Mode Input Parsing Logic**

The `parse_engineer_prompt()` function [utils.py:252-340]() implements a three-tier resolution strategy:

1. **Explicit tag commands** (`@id`, `@docs`) - Highest priority, explicit control
2. **Context switch detection** - If input exactly matches a run_id in history
3. **Implicit mode** - Treat input as instructions, apply to latest run

**Sources:** [utils.py:252-340](), [cli.py:421-443]()

## SDK Architecture and Dispatch

Engineer Mode supports two SDK backends with distinct communication patterns and feature sets.

```mermaid
flowchart TB
    subgraph CLI["CLI Layer"]
        PromptParse["prompt_interactive_options()<br/>cli.py:63-342"]
        RunEngineer["run_engineer()<br/>cli.py:1129-1213"]
        DispatchFn["run_reverse_engineering()<br/>engineer.py:276-348"]
    end
    
    subgraph BaseLayer["Base Implementation"]
        BaseEngineer["BaseEngineer<br/>base_engineer.py<br/>- _build_analysis_prompt()<br/>- start_sync() / stop_sync()<br/>- _get_client_filename()"]
    end
    
    subgraph ClaudeImpl["Claude SDK Implementation"]
        ClaudeEng["ClaudeEngineer<br/>engineer.py:28-270<br/>- analyze_and_generate()<br/>- _handle_ask_user_question()"]
        ClaudeSDK["ClaudeSDKClient<br/>claude_agent_sdk<br/>- query()<br/>- receive_response()"]
        ClaudeTools["Tool Handlers<br/>- Read, Write, Bash<br/>- Glob, Grep<br/>- WebSearch, WebFetch<br/>- AskUserQuestion"]
    end
    
    subgraph OpenCodeImpl["OpenCode SDK Implementation"]
        OpenCodeEng["OpenCodeEngineer<br/>opencode_engineer.py:99-570<br/>- analyze_and_generate()<br/>- _stream_events()"]
        HTTPClient["httpx.AsyncClient<br/>BASE_URL: localhost:4096"]
        EventStream["SSE Event Stream<br/>- message.part.updated<br/>- session.idle<br/>- permission.updated<br/>- tool events"]
    end
    
    PromptParse --> RunEngineer
    RunEngineer --> DispatchFn
    
    DispatchFn -->|"sdk='claude'"| ClaudeEng
    DispatchFn -->|"sdk='opencode'"| OpenCodeEng
    
    BaseEngineer -.->|extends| ClaudeEng
    BaseEngineer -.->|extends| OpenCodeEng
    
    ClaudeEng --> ClaudeSDK
    ClaudeSDK --> ClaudeTools
    
    OpenCodeEng --> HTTPClient
    HTTPClient --> EventStream
```

**Diagram: Engineer Mode SDK Architecture**

**Sources:** [cli.py:1129-1213](), [engineer.py:276-348](), [engineer.py:28-270](), [opencode_engineer.py:99-570]()

### SDK Comparison Table

| Feature | Claude SDK | OpenCode SDK |
|---------|-----------|--------------|
| **Communication** | Subprocess + stdio | HTTP/SSE |
| **Entry Point** | `ClaudeSDKClient` [engineer.py:180]() | `httpx.AsyncClient` [opencode_engineer.py:145]() |
| **Authentication** | API key via SDK | HTTP Basic Auth [opencode_engineer.py:129-133]() |
| **Streaming** | Async iterator over messages | SSE `/event` endpoint [opencode_engineer.py:281-460]() |
| **Permission Handling** | Interactive `can_use_tool` callback [engineer.py:174]() | Auto-approve via POST [opencode_engineer.py:386-394]() |
| **Tool Execution** | SDK-managed | Server-managed |
| **Message Format** | `AssistantMessage`, `ToolUseBlock`, `ResultMessage` | Event types: `message.part.updated`, `session.idle` |
| **Cost Calculation** | Local via usage metadata [engineer.py:227-242]() | Local fallback if API cost is 0 [opencode_engineer.py:522-534]() |

**Sources:** [engineer.py:156-270](), [opencode_engineer.py:99-570]()

## Analysis and Generation Workflow

### Claude SDK Workflow

```mermaid
sequenceDiagram
    participant CLI as run_engineer()
    participant Eng as ClaudeEngineer
    participant Sync as FileSyncWatcher
    participant SDK as ClaudeSDKClient
    participant UI as ClaudeUI
    
    CLI->>Eng: Initialize with run_id, model
    Eng->>Eng: _build_analysis_prompt()
    Eng->>Sync: start_sync() if enabled
    Sync-->>UI: Real-time file updates
    
    Eng->>UI: header(run_id, prompt, model)
    Eng->>SDK: query(prompt)
    
    loop receive_response()
        SDK->>Eng: AssistantMessage
        
        alt ToolUseBlock
            Eng->>UI: tool_start(name, input)
            Eng->>SDK: Execute tool
            SDK->>Eng: ToolResultBlock
            Eng->>UI: tool_result(name, is_error, output)
        else TextBlock
            Eng->>UI: thinking(text)
        else AskUserQuestion
            Eng->>CLI: Prompt user interactively
            CLI-->>Eng: User answers
            Eng->>SDK: Continue with answers
        end
        
        SDK->>Eng: ResultMessage
        alt Success
            Eng->>Eng: Calculate cost from usage
            Eng->>UI: success(script_path, cost)
        else Error
            Eng->>UI: error(message)
        end
    end
    
    Eng->>Sync: stop_sync()
    Eng-->>CLI: Return result dict
```

**Diagram: Claude SDK Engineer Workflow**

**Sources:** [engineer.py:156-270](), [base_engineer.py]() (inferred from usage)

### OpenCode SDK Workflow

```mermaid
sequenceDiagram
    participant CLI as run_engineer()
    participant Eng as OpenCodeEngineer
    participant HTTP as httpx.AsyncClient
    participant Events as SSE /event
    participant UI as OpenCodeUI
    
    CLI->>Eng: Initialize with run_id, provider, model
    Eng->>HTTP: GET /global/health
    HTTP-->>Eng: Server status
    
    Eng->>HTTP: POST /session
    HTTP-->>Eng: session_id
    
    Eng->>Events: Start _stream_events() task
    Eng->>HTTP: POST /session/{id}/message<br/>{model, parts}
    
    par Event Streaming
        loop SSE Events
            Events->>Eng: message.part.updated
            alt part.type == "text"
                Eng->>UI: update_text(text, delta)
            else part.type == "tool"
                alt status == "running"
                    Eng->>UI: tool_start(name, input)
                else status == "completed"
                    Eng->>UI: tool_result(name, false, output)
                else status == "error"
                    Eng->>UI: tool_result(name, true, error)
                end
            else part.type == "step-finish"
                Eng->>Eng: Accumulate usage tokens
                Eng->>Eng: calculate_cost() if needed
            end
            
            Events->>Eng: permission.updated
            Eng->>UI: permission_requested(type, title)
            Eng->>HTTP: POST /session/{id}/permissions/{perm_id}<br/>{response: "always"}
            Eng->>UI: permission_approved(type)
            
            Events->>Eng: session.idle
            Note over Eng,Events: Exit stream loop
        end
    end
    
    Eng->>HTTP: GET /session/{id}/message
    HTTP-->>Eng: Full message history
    Eng->>UI: session_summary(usage)
    Eng->>UI: success(script_path, cost)
    Eng-->>CLI: Return result dict
```

**Diagram: OpenCode SDK Engineer Workflow**

**Sources:** [opencode_engineer.py:135-280](), [opencode_engineer.py:281-460]()

## Path Resolution and File Structure

Engineer Mode operates on a well-defined directory structure under `~/.reverse-api/runs/`:

```mermaid
flowchart LR
    subgraph Inputs["Input Paths"]
        RunID["run_id<br/>(e.g., 'abc123')"]
        HARDir["get_har_dir(run_id)<br/>~/.reverse-api/runs/har/{run_id}/"]
        HARFile["recording.har"]
        PrevScripts["Previous scripts_dir<br/>(if not fresh)"]
    end
    
    subgraph Processing["Processing Paths"]
        ScriptsDir["get_scripts_dir(run_id)<br/>~/.reverse-api/runs/scripts/{run_id}/"]
        DocsDir["get_docs_dir(run_id)<br/>~/.reverse-api/runs/docs/{run_id}/"]
        MessagesFile["get_messages_path(run_id)<br/>~/.reverse-api/runs/messages/{run_id}.jsonl"]
    end
    
    subgraph Outputs["Output Paths"]
        ClientFile["api_client.py<br/>or api_client.js/ts"]
        OpenAPIFile["openapi.json<br/>(if output_mode='docs')"]
        LocalSync["Local copy:<br/>./scripts/{folder_name}/"]
    end
    
    RunID --> HARDir
    HARDir --> HARFile
    RunID --> ScriptsDir
    RunID --> DocsDir
    
    ScriptsDir -->|"output_mode='client'"| ClientFile
    DocsDir -->|"output_mode='docs'"| OpenAPIFile
    
    ScriptsDir -.->|"FileSyncWatcher"| LocalSync
    
    ClientFile --> MessagesFile
    OpenAPIFile --> MessagesFile
```

**Diagram: Engineer Mode Path Resolution**

**Key Path Functions:**
- `get_har_dir(run_id)` [utils.py:416-457]() - Resolves HAR directory with validation
- `get_scripts_dir(run_id)` [utils.py:466-507]() - Resolves scripts output directory
- `get_docs_dir(run_id)` [utils.py:510-551]() - Resolves OpenAPI docs directory
- `get_messages_path(run_id)` [utils.py:554-559]() - Resolves message log file

All path functions include security validation to prevent path traversal attacks [utils.py:428-454]().

**Sources:** [utils.py:416-579](), [base_engineer.py]() (inferred from usage)

## Output Modes

Engineer Mode supports two distinct output modes controlled by the `output_mode` parameter:

### Client Mode (Default)

Generates executable API client code in the specified `output_language`:

**Output Files:**
- **Python:** `api_client.py` with type hints and docstrings
- **JavaScript:** `api_client.js` with JSDoc comments
- **TypeScript:** `api_client.ts` with full type definitions

The output language is configured via `config.json` [cli.py:559-646]() or the `/settings` command.

**Sources:** [engineer.py:289-290](), [cli.py:559-646]()

### Docs Mode

Generates OpenAPI 3.0 specifications instead of client code. Triggered by the `@docs` tag [utils.py:280-298]().

**Workflow Differences:**
1. **Prompt modification** - System prompt instructs generation of OpenAPI spec
2. **Output directory** - Uses `get_docs_dir(run_id)` instead of `get_scripts_dir(run_id)`
3. **File naming** - Outputs `openapi.json` or `openapi.yaml`
4. **Validation requirement** - HAR file must exist [cli.py:451-462]()

**Sources:** [cli.py:451-462](), [utils.py:280-298]()

## Session Context and Iteration

Engineer Mode maintains session state to enable iterative refinement:

### Run Context Tracking

```mermaid
flowchart TD
    SessionMgr["SessionManager<br/>history.json"]
    GetRun["get_run(run_id)"]
    RunData["Run Data:<br/>- run_id<br/>- timestamp<br/>- prompt<br/>- model<br/>- paths<br/>- usage"]
    
    EngineerMode["Engineer Mode"]
    LoadContext["Load HAR path<br/>Load previous scripts"]
    BuildPrompt["_build_analysis_prompt()"]
    
    SessionMgr --> GetRun
    GetRun --> RunData
    
    EngineerMode --> GetRun
    RunData --> LoadContext
    LoadContext --> BuildPrompt
    
    BuildPrompt -->|"is_fresh=False"| IncludeContext["Include existing scripts<br/>in prompt context"]
    BuildPrompt -->|"is_fresh=True"| IgnoreContext["Start from HAR only"]
```

**Diagram: Session Context Loading**

**Fresh vs Iterative Mode:**

| Mode | Behavior | Use Case |
|------|----------|----------|
| **Iterative** (default) | Includes existing scripts in context | Refine implementation, add features |
| **Fresh** (`--fresh` flag) | Ignores previous scripts | Complete rewrite, different approach |

**Sources:** [cli.py:469-473](), [cli.py:484-491]()

### Message Store Integration

All engineer sessions persist their execution history to `~/.reverse-api/runs/messages/{run_id}.jsonl` for debugging and cost tracking:

**Message Types:**
- `prompt` - Initial analysis prompt [engineer.py:160]()
- `tool_start` - Tool invocation [engineer.py:195]()
- `tool_result` - Tool completion [engineer.py:210]()
- `thinking` - LLM reasoning [engineer.py:213]()
- `error` - Error events [engineer.py:218]()
- `result` - Final output [engineer.py:260]()

Access via `/messages <run_id>` command [cli.py:1077-1131]().

**Sources:** [engineer.py:160-260](), [cli.py:1077-1131]()

## CLI Integration

Engineer Mode is invoked from the REPL loop in several ways:

```mermaid
flowchart TD
    REPL["repl_loop()<br/>cli.py:354-526"]
    PromptOptions["prompt_interactive_options()<br/>mode='engineer'"]
    ParseInput["parse_engineer_prompt()"]
    
    ValidateHAR{"HAR file<br/>exists?"}
    RunEng["run_engineer()<br/>cli.py:1129-1213"]
    
    DispatchSDK["run_reverse_engineering()<br/>engineer.py:276-348"]
    
    ClaudeEng["ClaudeEngineer"]
    OpenCodeEng["OpenCodeEngineer"]
    
    UpdateSession["SessionManager.update_run()"]
    DisplayResult["Display paths and costs"]
    
    REPL --> PromptOptions
    PromptOptions --> ParseInput
    ParseInput --> ValidateHAR
    ValidateHAR -->|No| ErrorMsg["Display error:<br/>'run has no HAR file'"]
    ValidateHAR -->|Yes| RunEng
    
    RunEng --> DispatchSDK
    DispatchSDK -->|"sdk='claude'"| ClaudeEng
    DispatchSDK -->|"sdk='opencode'"| OpenCodeEng
    
    ClaudeEng --> UpdateSession
    OpenCodeEng --> UpdateSession
    UpdateSession --> DisplayResult
```

**Diagram: Engineer Mode CLI Integration**

**Mode Selection:**
Users cycle to engineer mode with `Shift+Tab` [cli.py:194-199](), then the prompt completer provides autocomplete for run IDs [cli.py:136-163]().

**Sources:** [cli.py:354-526](), [cli.py:1129-1213](), [cli.py:419-492]()

## Real-Time File Synchronization

When `real_time_sync` is enabled [cli.py:792-814](), Engineer Mode mirrors generated files to a local directory:

**Sync Mechanism:**
1. `BaseEngineer.start_sync()` initializes `FileSyncWatcher` [base_engineer.py]() (inferred)
2. Watcher monitors `scripts_dir` for file changes
3. Changes are debounced and mirrored to `./scripts/{folder_name}/`
4. `BaseEngineer.stop_sync()` ensures final flush

**Local Directory Naming:**
Generated by `generate_folder_name(prompt, sdk, session_id)` [utils.py:34-241]() using:
- Claude SDK: Quick prompt via `claude-haiku-4-5` [utils.py:77-118]()
- OpenCode SDK: HTTP POST to `/session/{id}/message` [utils.py:121-240]()
- Fallback: Simple slugification [utils.py:243-249]()

**Sources:** [utils.py:34-241](), [cli.py:792-814](), [engineer.py:339-346]()

## Cost Tracking and Usage Metadata

Engineer Mode calculates API costs using a three-tier pricing system (see [7.3](#7.3)):

**Cost Calculation Flow:**

```mermaid
flowchart TD
    Usage["Usage Metadata:<br/>- input_tokens<br/>- output_tokens<br/>- cache_creation_tokens<br/>- cache_read_tokens<br/>- reasoning_tokens"]
    
    CalcCost["calculate_cost(model_id, tokens)<br/>pricing.py"]
    
    Tier1{"Local pricing<br/>database?"}
    Tier2{"LiteLLM<br/>installed?"}
    Tier3["Default pricing<br/>(Claude Sonnet 4.5 rates)"]
    
    FinalCost["estimated_cost_usd"]
    Display["Display in UI"]
    SaveSession["Save to history.json"]
    
    Usage --> CalcCost
    CalcCost --> Tier1
    Tier1 -->|Found| FinalCost
    Tier1 -->|Not Found| Tier2
    Tier2 -->|Available| FinalCost
    Tier2 -->|Not Available| Tier3
    Tier3 --> FinalCost
    
    FinalCost --> Display
    FinalCost --> SaveSession
```

**Diagram: Cost Calculation Workflow**

**Claude SDK:**
- Metadata extracted from `message.usage` [engineer.py:186-187]()
- Cost calculated locally using token counts [engineer.py:233-241]()
- Display shows breakdown: input, cache creation, cache read, output [engineer.py:245-254]()

**OpenCode SDK:**
- Usage extracted from `step-finish` events [opencode_engineer.py:509-544]()
- Falls back to local calculation if `part.cost` is 0 [opencode_engineer.py:522-534]()
- Accumulated across multiple steps

**Sources:** [engineer.py:227-254](), [opencode_engineer.py:509-544]()

## Error Handling and Diagnostics

### Claude SDK Error Handling

**Exception Types:**
- `Exception` (generic) - Likely SDK installation issue [engineer.py:263-266]()
- Displays help: "Make sure Claude Code CLI is installed"

**Sources:** [engineer.py:263-267]()

### OpenCode SDK Error Handling

More granular error handling with formatted output [opencode_engineer.py:30-96]():

**HTTP Status Errors:**
- 401 Unauthorized - Authentication failure [opencode_engineer.py:152-159](), [opencode_engineer.py:251-256]()
- Other status codes - Displays status + response body [opencode_engineer.py:46-70]()

**Connection Errors:**
- `httpx.ConnectError` - Server not running [opencode_engineer.py:265-272]()
- Displays: "Please run: opencode serve"

**Session Errors:**
- Event type `session.error` [opencode_engineer.py:422-453]()
- Parsed by error name: `ProviderAuthError`, `APIError`, `MessageAbortedError`

**Debug Mode:**
Environment variable `OPENCODE_DEBUG=1` enables detailed logging [opencode_engineer.py:20-27]():
- Timestamped debug messages
- Full exception tracebacks
- Event type logging

**Sources:** [opencode_engineer.py:30-96](), [opencode_engineer.py:135-280](), [opencode_engineer.py:422-453]()

## Advanced Features

### Prompt Building

The `_build_analysis_prompt()` method (implemented in `BaseEngineer`) constructs the LLM prompt by:

1. **HAR File Context** - Loads and includes network traffic
2. **Output Language** - Specifies target language (Python/JS/TS)
3. **Output Mode** - Client code vs OpenAPI spec
4. **Previous Implementation** - Includes existing scripts (unless `is_fresh=True`)
5. **Additional Instructions** - User-provided refinements

**Sources:** [engineer.py:181](), [opencode_engineer.py:141]() (inferred method calls)

### Permission Handling

**Claude SDK:**
Interactive user prompts via `can_use_tool` callback [engineer.py:174]():
- `AskUserQuestion` tool displays questionary prompts [engineer.py:31-154]()
- Supports single-select, multi-select, and text input
- Returns user answers to LLM

**OpenCode SDK:**
Auto-approval via POST requests [opencode_engineer.py:370-394]():
- Event: `permission.updated` with permission ID
- POST `/session/{id}/permissions/{perm_id}` with `{response: "always"}`
- No user interaction required

**Sources:** [engineer.py:31-154](), [opencode_engineer.py:370-394]()

### Model Configuration

**Claude SDK Models:**
Configured via `claude_code_model` setting [cli.py:584-601]():
- `claude-sonnet-4-5` (default) - Balanced
- `claude-opus-4-5` - Maximum capability
- `claude-haiku-4-5` - Fastest/economical

**OpenCode SDK Models:**
Configured via `opencode_provider` and `opencode_model` [cli.py:671-713]():
- Provider: `anthropic`, `openai`, `google`, etc.
- Model: Provider-specific model IDs
- Short names mapped to full IDs [opencode_engineer.py:105-109]()

**Sources:** [cli.py:584-713](), [opencode_engineer.py:105-109]()

---

# Page: Collector Mode

# Collector Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/reverse_api/action_recorder.py](src/reverse_api/action_recorder.py)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/collector.py](src/reverse_api/collector.py)
- [src/reverse_api/collector_ui.py](src/reverse_api/collector_ui.py)
- [src/reverse_api/playwright_codegen.py](src/reverse_api/playwright_codegen.py)

</details>



## Purpose and Scope

Collector Mode is a specialized operational mode for AI-powered web data extraction and structured data collection. Unlike Manual Mode ([3.1](#3.1)) which focuses on reverse engineering browser traffic, Collector Mode uses Claude's built-in web tools to autonomously search, fetch, and extract structured data from the web, exporting results in JSON and CSV formats.

For information about other operational modes, see [Manual Mode](#3.1), [Agent Mode](#3.2), [Engineer Mode](#3.3), and [Auto Mode](#3.5).

---

## Overview

Collector Mode leverages the Claude Agent SDK's `WebFetch` and `WebSearch` tools to collect structured data based on natural language prompts. The agent autonomously plans its data collection strategy, fetches sources, extracts information, and writes items incrementally to a JSONL file. Upon completion, the system post-processes the data into JSON and CSV formats with accompanying metadata.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Input** | Natural language prompt describing data to collect |
| **Execution** | Autonomous agent using WebFetch, WebSearch, Read, Write, Bash tools |
| **Output** | JSON, CSV, README.md with collected items and metadata |
| **Storage** | `~/.reverse-api/runs/collected/{folder_name}/` and `./collected/{folder_name}/` |
| **SDK Support** | Claude Agent SDK only (OpenCode not supported) |
| **Incremental Writes** | Items saved progressively to `items.jsonl` during collection |

Sources: [README.md:175-203](), [src/reverse_api/collector.py:28-319]()

---

## Architecture

### Component Overview

```mermaid
graph TB
    CLI["CLI<br/>(cli.py)"]
    Collector["Collector<br/>(collector.py)"]
    CollectorUI["CollectorUI<br/>(collector_ui.py)"]
    ClaudeSDK["ClaudeSDKClient<br/>(claude_agent_sdk)"]
    MessageStore["MessageStore<br/>(messages.py)"]
    
    subgraph "Output Files"
        ItemsJSONL["items.jsonl<br/>(incremental)"]
        DataJSON["data.json<br/>(final)"]
        DataCSV["data.csv<br/>(final)"]
        ReadmeMD["README.md<br/>(metadata)"]
    end
    
    CLI -->|"run_collector()"| Collector
    Collector -->|"display progress"| CollectorUI
    Collector -->|"query()"| ClaudeSDK
    Collector -->|"save messages"| MessageStore
    
    ClaudeSDK -->|"Write tool"| ItemsJSONL
    Collector -->|"_finalize_collection()"| DataJSON
    Collector -->|"_export_csv()"| DataCSV
    Collector -->|"_export_readme()"| ReadmeMD
    
    ClaudeSDK -.->|"WebFetch"| Web["Web Sources"]
    ClaudeSDK -.->|"WebSearch"| Web
```

**Collector Architecture**: The Collector class orchestrates data collection through ClaudeSDKClient, which uses web tools to gather data incrementally into items.jsonl, then post-processes into JSON/CSV formats.

Sources: [src/reverse_api/collector.py:28-85](), [src/reverse_api/collector_ui.py:10-107]()

---

## Entry Points and CLI Integration

### CLI Invocation

Collector Mode can be activated through the interactive REPL by cycling modes with `Shift+Tab` or by entering a prompt in collector mode.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI.repl_loop()"
    participant Prompt as "prompt_interactive_options()"
    participant RunCollector as "run_collector()"
    participant Collector as "Collector.run()"
    
    User->>CLI: Start CLI
    CLI->>Prompt: current_mode="collector"
    Prompt->>User: Display "[collector] >"
    User->>Prompt: Enter task description
    Prompt-->>CLI: {mode:"collector", prompt, model}
    CLI->>RunCollector: Run async collector
    RunCollector->>Collector: Initialize and run()
    Collector-->>RunCollector: Result dict
    RunCollector->>CLI: Display results
    CLI->>User: Show output path
```

**CLI Flow for Collector Mode**: User input in collector mode triggers async execution of the Collector class, which returns results displayed to the user.

Sources: [src/reverse_api/cli.py:298-307](), [src/reverse_api/cli.py:504-510](), [src/reverse_api/cli.py:1134-1182]()

### Code Implementation

The CLI dispatches to collector mode when `options["mode"] == "collector"`:

[src/reverse_api/cli.py:504-510]()

The `run_collector()` function creates and executes the `Collector` instance:

[src/reverse_api/cli.py:1134-1182]()

Sources: [src/reverse_api/cli.py:504-510](), [src/reverse_api/cli.py:1134-1182]()

---

## Collector Class Implementation

### Class Structure

```mermaid
classDiagram
    class Collector {
        +str run_id
        +str prompt
        +str model
        +str output_dir
        +CollectorUI ui
        +MessageStore message_store
        +dict usage_metadata
        +run() dict
        -_build_collector_prompt() str
        -_agent_loop() dict
        -_finalize_collection() dict
        -_export_csv(path, items) None
        -_export_readme(path, items, sources) None
    }
    
    class CollectorUI {
        +Console console
        +bool verbose
        +int _items_collected
        +header(run_id, prompt, model)
        +start_collecting()
        +item_saved(preview)
        +thinking(text)
        +tool_start(tool_name, input)
        +tool_result(tool_name, is_error)
        +collection_complete(total, path)
        +error(message)
        +usage_summary(usage)
    }
    
    class MessageStore {
        +save_prompt(prompt)
        +save_tool_start(name, input)
        +save_tool_result(name, is_error)
        +save_thinking(text)
        +save_error(error)
        +save_result(result)
    }
    
    Collector --> CollectorUI : displays progress
    Collector --> MessageStore : logs messages
```

**Collector Class Hierarchy**: The Collector class coordinates data collection using CollectorUI for terminal feedback and MessageStore for session persistence.

Sources: [src/reverse_api/collector.py:28-85](), [src/reverse_api/collector_ui.py:10-17]()

---

## Data Collection Workflow

### Execution Phases

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> BuildPrompt: create run_id, folder_name
    BuildPrompt --> AgentLoop: send system prompt
    AgentLoop --> PlanStrategy: agent analyzes mission
    PlanStrategy --> SearchWeb: WebSearch or WebFetch
    SearchWeb --> ExtractData: parse HTML, extract fields
    ExtractData --> WriteItem: Write to items.jsonl
    WriteItem --> SearchWeb: continue collecting
    SearchWeb --> Finalize: agent completes task
    Finalize --> ParseJSONL: read items.jsonl
    ParseJSONL --> ExportJSON: write data.json
    ExportJSON --> ExportCSV: write data.csv
    ExportCSV --> GenerateReadme: write README.md
    GenerateReadme --> CalculateCost: pricing calculation
    CalculateCost --> [*]
```

**Collection Workflow State Machine**: Collector Mode follows a multi-phase process from prompt construction through agent execution to post-processing.

Sources: [src/reverse_api/collector.py:63-84](), [src/reverse_api/collector.py:117-186](), [src/reverse_api/collector.py:188-265]()

### Detailed Step-by-Step Process

#### Phase 1: Initialization

The `Collector.run()` method initializes the session:

[src/reverse_api/collector.py:63-76]()

Key initialization steps:
1. Display header with `run_id`, prompt, and model via `CollectorUI.header()`
2. Generate folder name from prompt using `generate_folder_name()`
3. Set `items_path` to `{collected_dir}/items.jsonl`
4. Save system prompt to `MessageStore`

Sources: [src/reverse_api/collector.py:63-76]()

#### Phase 2: System Prompt Construction

The `_build_collector_prompt()` method constructs the agent's instructions:

[src/reverse_api/collector.py:86-115]()

The prompt includes:
- Mission statement with user's task description
- Output file path (`items.jsonl`)
- Format specification (JSONL, append mode)
- Guidelines for data extraction
- Example JSON format

Sources: [src/reverse_api/collector.py:86-115]()

#### Phase 3: Agent Loop Execution

The `_agent_loop()` method runs the Claude Agent SDK loop:

[src/reverse_api/collector.py:117-186]()

**Agent Configuration:**
```
ClaudeAgentOptions:
  - permission_mode: "bypassPermissions"
  - allowed_tools: ["Read", "Write", "Bash", "WebFetch", "WebSearch"]
  - cwd: {collected_dir}
  - model: {collector_model}
```

**Message Handling:**

```mermaid
graph LR
    AssistantMessage["AssistantMessage"] --> ToolUseBlock["ToolUseBlock"]
    AssistantMessage --> ToolResultBlock["ToolResultBlock"]
    AssistantMessage --> TextBlock["TextBlock"]
    ResultMessage["ResultMessage"] --> Success["success: true"]
    ResultMessage --> Error["error: message"]
    
    ToolUseBlock --> UIToolStart["ui.tool_start()"]
    ToolUseBlock --> StoreToolStart["message_store.save_tool_start()"]
    ToolResultBlock --> UIToolResult["ui.tool_result()"]
    TextBlock --> UIThinking["ui.thinking()"]
    TextBlock --> StoreThinking["message_store.save_thinking()"]
```

**Message Processing Flow**: The agent loop processes different message types, displaying progress and logging to MessageStore.

Sources: [src/reverse_api/collector.py:117-186]()

**Special Handling for Write Tool:**

When the agent writes to `items.jsonl`, the UI displays item preview:

[src/reverse_api/collector.py:156-161]()

Sources: [src/reverse_api/collector.py:156-161]()

#### Phase 4: Post-Processing and Export

The `_finalize_collection()` method transforms raw data into final outputs:

[src/reverse_api/collector.py:188-265]()

**Processing Pipeline:**

```mermaid
graph TB
    ReadJSONL["Read items.jsonl"] --> ParseLines["Parse each line as JSON"]
    ParseLines --> ValidateItems["Validate dict structure"]
    ValidateItems --> TrackSources["Extract source_url/url"]
    TrackSources --> ExportJSON["Export data.json<br/>(json.dump with indent)"]
    ExportJSON --> ExportCSV["Export data.csv<br/>(_export_csv)"]
    ExportCSV --> GenerateReadme["Generate README.md<br/>(_export_readme)"]
    GenerateReadme --> CalculateCost["Calculate cost<br/>(calculate_cost)"]
    CalculateCost --> DisplayResults["ui.collection_complete()"]
```

**Post-Processing Pipeline**: Items are validated, deduplicated, and exported to multiple formats with cost calculation.

Sources: [src/reverse_api/collector.py:188-265]()

---

## Output Structure

### Directory Layout

```
~/.reverse-api/runs/collected/{folder_name}/
├── items.jsonl          # Incremental write (raw agent output)
├── data.json            # Final JSON export (pretty-printed)
├── data.csv             # CSV export (auto-flattened schema)
└── README.md            # Collection metadata

./collected/{folder_name}/  # Symlinked copy for easy access
```

Sources: [src/reverse_api/collector.py:188-231]()

### File Formats

#### items.jsonl (Incremental)

One JSON object per line, written by agent during collection:

```jsonl
{"name": "React", "website": "https://react.dev", "description": "JavaScript library", "source_url": "..."}
{"name": "Vue", "website": "https://vuejs.org", "description": "Progressive framework", "source_url": "..."}
```

Sources: [src/reverse_api/collector.py:86-115]()

#### data.json (Final)

Array of collected items with pretty-printing:

[src/reverse_api/collector.py:221-223]()

#### data.csv (Final)

Auto-flattened CSV with all unique keys as columns:

[src/reverse_api/collector.py:267-286]()

The `_export_csv()` method:
1. Collects all unique keys from all items
2. Sorts keys for consistent column order
3. Uses `csv.DictWriter` with auto-flattened fieldnames
4. Converts non-string values to strings

Sources: [src/reverse_api/collector.py:267-286]()

#### README.md (Metadata)

Generated documentation with collection metadata:

[src/reverse_api/collector.py:288-318]()

README includes:
- Query/prompt
- Run ID and metadata
- Item count and source count
- Timestamp
- File descriptions
- Inferred schema (all unique field names)

Sources: [src/reverse_api/collector.py:288-318]()

---

## Configuration

### Model Selection

Collector Mode uses the `collector_model` configuration setting, defaulting to `claude-sonnet-4-5`:

[src/reverse_api/cli.py:299-301]()

**Configuration Path:** `~/.reverse-api/config.json`

```json
{
  "collector_model": "claude-sonnet-4-5"
}
```

Sources: [README.md:194](), [src/reverse_api/cli.py:299-301]()

### Allowed Tools

The Collector restricts tool access to prevent unintended file system operations:

[src/reverse_api/collector.py:121-127]()

| Tool | Purpose |
|------|---------|
| `Read` | Read files (for context) |
| `Write` | Write collected items to JSONL |
| `Bash` | Execute shell commands if needed |
| `WebFetch` | Fetch web pages |
| `WebSearch` | Search the web |

Sources: [src/reverse_api/collector.py:121-127]()

---

## User Interface

### Terminal Output

The `CollectorUI` class provides real-time feedback during collection:

```mermaid
graph LR
    Header["header()"] --> StartMessage["start_collecting()"]
    StartMessage --> ToolMessages["tool_start()/tool_result()"]
    ToolMessages --> ItemSaved["item_saved()"]
    ItemSaved --> Thinking["thinking()"]
    Thinking --> Complete["collection_complete()"]
    Complete --> UsageSummary["usage_summary()"]
```

**UI Event Flow**: CollectorUI displays progress through a series of terminal updates.

Sources: [src/reverse_api/collector_ui.py:18-107]()

### Display Examples

**Header Display:**

[src/reverse_api/collector_ui.py:18-27]()

Example output:
```
 reverse-api v0.3.2
 ━ abc123def456
 collector | model claude-sonnet-4-5
 task      Find 3 JavaScript frameworks

 planning collection strategy...
```

**Tool Execution Display:**

[src/reverse_api/collector_ui.py:51-62]()

Tool icons:
- `wr` = Write
- `rd` = Read
- `wf` = WebFetch
- `ws` = WebSearch
- `sh` = Bash

Example output:
```
  > wf WebFetch      https://react.dev...
  > wr Write         items.jsonl
  ++ item_saved   {"name": "React", "website": "https://rea...
```

Sources: [src/reverse_api/collector_ui.py:18-62]()

---

## Usage Examples

### Basic Collection

```bash
$ reverse-api-engineer
[manual] > 

# Press Shift+Tab to cycle to collector mode
[collector] > Find 3 popular JavaScript frameworks

# Agent autonomously searches and collects data
# Output: ./collected/javascript_frameworks/
```

Sources: [README.md:197-203]()

### Collected Data Example

**Prompt:** "Find 3 popular JavaScript frameworks"

**Output: data.json**
```json
[
  {
    "name": "React",
    "website": "https://react.dev",
    "description": "A JavaScript library for building user interfaces",
    "source_url": "https://react.dev"
  },
  {
    "name": "Vue.js",
    "website": "https://vuejs.org",
    "description": "The Progressive JavaScript Framework",
    "source_url": "https://vuejs.org"
  },
  {
    "name": "Angular",
    "website": "https://angular.io",
    "description": "The modern web developer's platform",
    "source_url": "https://angular.io"
  }
]
```

Sources: [README.md:197-203]()

---

## Technical Implementation Details

### Cost Tracking

Collector Mode integrates with the pricing system to calculate costs:

[src/reverse_api/collector.py:234-247]()

**Cost Calculation Inputs:**
- `input_tokens`: Standard input tokens
- `output_tokens`: Generated tokens
- `cache_creation_input_tokens`: Tokens for cache creation
- `cache_read_input_tokens`: Cache hits

The `calculate_cost()` function uses the 3-tier pricing fallback system. See [Pricing System](#7.3) for details.

Sources: [src/reverse_api/collector.py:234-247]()

### Message Persistence

All agent interactions are logged to `MessageStore`:

[src/reverse_api/collector.py:77-78](), [src/reverse_api/collector.py:152-170]()

Logged events:
- Initial system prompt
- Tool starts (name + input)
- Tool results (name + error status)
- Thinking blocks (agent reasoning text)
- Errors
- Final result

The message log enables the `/messages <run_id>` command for debugging. See [Session Management](#7.2) for details.

Sources: [src/reverse_api/collector.py:152-170]()

### Error Handling

The collector handles errors at multiple levels:

**Agent Loop Errors:**

[src/reverse_api/collector.py:180-184]()

**Result Message Errors:**

[src/reverse_api/collector.py:172-176]()

**Empty Collection Handling:**

[src/reverse_api/collector.py:216-218]()

Sources: [src/reverse_api/collector.py:172-218]()

---

## Limitations and Considerations

### SDK Restrictions

Collector Mode **only supports Claude Agent SDK**. OpenCode SDK integration is not available because:
1. Collector relies on Claude's native `WebFetch` and `WebSearch` tools
2. The implementation uses `ClaudeSDKClient` directly without abstraction

Sources: [src/reverse_api/collector.py:8-16](), [src/reverse_api/collector.py:117-134]()

### Data Quality

The quality of collected data depends on:
- Agent's ability to parse web content
- Consistency of source websites
- Clarity of the collection prompt
- Model's reasoning capability

**Best Practices:**
- Provide specific field requirements in the prompt
- Specify desired item count
- Include example format if needed
- Use descriptive field names

Sources: [src/reverse_api/collector.py:86-115]()

### Performance Characteristics

| Aspect | Behavior |
|--------|----------|
| **Write Pattern** | Incremental (append to JSONL) |
| **Network Calls** | Sequential (no parallel fetching) |
| **Memory Usage** | Low (streaming writes) |
| **Token Efficiency** | Moderate (depends on web content) |

Sources: [src/reverse_api/collector.py:156-161]()

---

## Integration with Other Systems

### Session Management

Collector runs are stored in session history:

[src/reverse_api/cli.py:1170-1181]()

The session record includes:
- `run_id`
- `prompt`
- `model`
- `mode: "collector"`
- `usage` (tokens and cost)
- `timestamp`
- `paths` (output directory)

This enables the `/history` command to display collector runs alongside other modes. See [Session Management](#7.2) for details.

Sources: [src/reverse_api/cli.py:1170-1181]()

### File Synchronization

Unlike Engineer Mode, Collector Mode does **not** use `FileSyncWatcher` because:
1. Files are written incrementally by the agent, not the engineer
2. The output directory is self-contained
3. No real-time mirroring is needed

Sources: [src/reverse_api/collector.py:63-84]()

---

## Comparison with Other Modes

| Feature | Collector Mode | Manual Mode | Agent Mode | Engineer Mode |
|---------|---------------|-------------|------------|---------------|
| **Input** | Natural language task | Natural language task | Natural language task | HAR file + run_id |
| **Browser** | No | Yes (user-driven) | Yes (AI-driven) | No |
| **HAR Capture** | No | Yes | Yes | Reprocesses existing |
| **Output** | JSON/CSV data | Python/JS/TS client | Python/JS/TS client | Python/JS/TS client |
| **Use Case** | Data collection | API reverse engineering | API reverse engineering | Code refinement |
| **SDK Support** | Claude only | Both | Both | Both |

Sources: [README.md:130-203]()

---

## Code Reference Summary

### Primary Implementation Files

| File | Purpose | Key Classes/Functions |
|------|---------|----------------------|
| `collector.py` | Core collector logic | `Collector`, `run()`, `_agent_loop()`, `_finalize_collection()` |
| `collector_ui.py` | Terminal UI | `CollectorUI`, `header()`, `tool_start()`, `collection_complete()` |
| `cli.py` | CLI integration | `run_collector()`, mode dispatch in `repl_loop()` |
| `messages.py` | Message logging | `MessageStore` (inherited from other modes) |
| `pricing.py` | Cost calculation | `calculate_cost()` (inherited from other modes) |
| `utils.py` | Utilities | `generate_folder_name()`, `get_collected_dir()` |

Sources: [src/reverse_api/collector.py:1-319](), [src/reverse_api/collector_ui.py:1-107](), [src/reverse_api/cli.py:1134-1182]()

---

# Page: Auto Mode

# Auto Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chrome-extension/src/shared/capture.ts](chrome-extension/src/shared/capture.ts)
- [src/reverse_api/auto_engineer.py](src/reverse_api/auto_engineer.py)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)

</details>



**Purpose:** This page documents Auto Mode, which provides fully integrated LLM-driven browser automation with real-time reverse engineering. Unlike Manual Mode ([3.1](#3.1)) where browsing and analysis are sequential, or Agent Mode ([3.2](#3.2)) where AI agents drive the browser but engineering is optional, Auto Mode combines browser control and API reverse engineering in a single unified workflow controlled by the LLM through MCP tools.

## Overview

Auto Mode enables an LLM to autonomously browse websites while simultaneously monitoring network traffic and generating production-ready API clients. The system uses the Model Context Protocol (MCP) to provide the LLM with direct browser control capabilities, allowing it to navigate, interact with pages, observe network requests, and analyze captured traffic—all within a single prompt execution.

### Architecture Position

Auto Mode is available as the default agent provider when using Agent Mode in the CLI. It represents a distinct operational paradigm from other modes:

| Mode | Browser Control | Reverse Engineering | Integration |
|------|----------------|-------------------|-------------|
| Manual ([3.1](#3.1)) | User-driven | Separate step | Sequential |
| Agent ([3.2](#3.2)) | AI (browser-use/Stagehand) | Optional separate step | Sequential |
| Engineer ([3.3](#3.3)) | None | Only | N/A |
| **Auto** | LLM via MCP | Real-time | Integrated |

The key architectural difference is that Auto Mode gives the LLM direct control over the browser and immediate access to captured network data, enabling a continuous feedback loop where the LLM can browse, inspect traffic, and refine its understanding in real-time.

```mermaid
graph TB
    User["User"]
    CLI["CLI<br/>cli.py"]
    AutoEngineer["Auto Engineer<br/>ClaudeAutoEngineer or<br/>OpenCodeAutoEngineer"]
    LLM["LLM<br/>Claude/OpenCode"]
    MCPServer["MCP Server<br/>rae-playwright-mcp"]
    Browser["Browser<br/>Chromium"]
    HAR["HAR File<br/>recording.har"]
    Scripts["API Client<br/>api_client.py/js/ts"]
    
    User -->|"prompt + url"| CLI
    CLI -->|"initialize with run_id"| AutoEngineer
    AutoEngineer -->|"start MCP server"| MCPServer
    AutoEngineer -->|"send mission prompt"| LLM
    
    LLM -->|"browser_navigate()<br/>browser_click()<br/>browser_type()"| MCPServer
    MCPServer -->|"control"| Browser
    Browser -->|"network traffic"| MCPServer
    LLM -->|"browser_network_requests()"| MCPServer
    MCPServer -->|"real-time traffic data"| LLM
    
    LLM -->|"browser_close()"| MCPServer
    MCPServer -->|"save"| HAR
    
    LLM -->|"Read(har_path)"| HAR
    LLM -->|"Write(client_path)"| Scripts
    
    AutoEngineer -->|"collect usage + paths"| CLI
    CLI -->|"display results"| User
    
    style AutoEngineer fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LLM fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MCPServer fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [cli.py:1417-1505](), [auto_engineer.py:1-580](), [README.md:169-173]()

### When to Use Auto Mode

Auto Mode is optimal when:

- You want a fully autonomous workflow without manual browser interaction
- The target website requires navigation through multiple pages or forms
- You need the LLM to make decisions based on observed network traffic
- You want to minimize context switching between browsing and engineering
- The task benefits from real-time traffic analysis during browsing

Auto Mode is configured as the default agent provider and requires no additional installation beyond the base package.

**Sources:** [README.md:169-173](), [cli.py:1266-1273]()

## Workflow Phases

Auto Mode follows a 4-phase workflow where the LLM orchestrates all activities through MCP tools. This workflow is encoded in the mission prompt sent to the LLM.

### Phase 1: BROWSE

The LLM uses browser MCP tools to accomplish the mission goal. Available tools include:

- `browser_navigate` - Navigate to a URL
- `browser_click` - Click an element
- `browser_type` - Type text into inputs
- `browser_scroll` - Scroll the page
- `browser_evaluate` - Execute JavaScript
- `browser_press_key` - Press keyboard keys
- `browser_wait_for` - Wait for conditions
- `browser_snapshot` - Get accessibility tree
- `browser_take_screenshot` - Capture visual context (element-specific preferred due to 1MB limit)
- `browser_run_code` - Execute Playwright code directly

The LLM autonomously decides which tools to use and when, based on the mission prompt and page state.

**Sources:** [auto_engineer.py:165-189]()

### Phase 2: MONITOR

While browsing, the LLM periodically calls `browser_network_requests()` to inspect network traffic in real-time. This allows the LLM to:

- Analyze request/response patterns as they occur
- Identify authentication mechanisms (cookies, tokens, headers)
- Note API endpoints, methods, and parameters
- Track response structures
- Decide if more browsing is needed or if sufficient data has been captured

This real-time monitoring enables the LLM to make informed decisions about when to stop browsing and proceed to code generation.

**Sources:** [auto_engineer.py:187-193]()

### Phase 3: CAPTURE

When the LLM determines it has gathered sufficient data, it calls `browser_close()` to finalize the HAR file. The MCP server saves all captured network traffic to the expected HAR path, which was pre-determined during engineer initialization.

The `browser_close()` call returns:
```json
{
  "har_path": "path/to/recording.har",
  "resources": { "..." }
}
```

**Sources:** [auto_engineer.py:195-199](), [auto_engineer.py:43-44]()

### Phase 4: REVERSE ENGINEER

With the HAR file saved, the LLM transitions to code generation:

1. **Read and parse** the HAR file from the known path
2. **Extract** API calls, authentication patterns, endpoints
3. **Generate** production-ready API client code in the configured output language
4. **Create documentation** (README.md) with usage examples
5. **Test implementation** by executing the generated code (up to 5 attempts)
6. **Iterate** if tests fail, analyzing errors and refining the implementation

The prompt explicitly instructs the LLM to test the generated code and fix any issues, creating a self-contained workflow from browsing to working code.

**Sources:** [auto_engineer.py:200-227]()

### Workflow Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Engineer as ClaudeAutoEngineer<br/>or OpenCodeAutoEngineer
    participant LLM
    participant MCP as MCP Server<br/>rae-playwright-mcp
    participant Browser
    participant HAR as recording.har
    participant Output as api_client.py
    
    User->>CLI: run_auto_capture(prompt, url)
    CLI->>CLI: generate_run_id()
    CLI->>Engineer: initialize(run_id, prompt, model)
    Note over Engineer: Calculate expected HAR path<br/>~/.reverse-api/runs/{run_id}/har/
    
    Engineer->>MCP: Start MCP server with --run-id
    activate MCP
    
    Engineer->>LLM: Send mission prompt with 4 phases
    activate LLM
    
    rect rgb(240, 245, 255)
        Note over LLM,Browser: PHASE 1 & 2: BROWSE + MONITOR
        
        loop Autonomous Navigation
            LLM->>MCP: browser_navigate(url)
            MCP->>Browser: Navigate
            Browser-->>MCP: Page loaded
            MCP-->>LLM: Success
            
            LLM->>MCP: browser_click(selector)
            MCP->>Browser: Click element
            Browser-->>MCP: Action complete
            MCP-->>LLM: Success
            
            LLM->>MCP: browser_network_requests()
            MCP-->>LLM: Current traffic data
            Note over LLM: Analyze traffic<br/>Decide if more browsing needed
        end
    end
    
    rect rgb(255, 245, 240)
        Note over LLM,HAR: PHASE 3: CAPTURE
        LLM->>MCP: browser_close()
        MCP->>Browser: Close and save HAR
        deactivate Browser
        Browser->>HAR: Write traffic
        MCP-->>LLM: {har_path, resources}
        deactivate MCP
    end
    
    rect rgb(240, 255, 245)
        Note over LLM,Output: PHASE 4: REVERSE ENGINEER
        LLM->>HAR: Read(har_path)
        HAR-->>LLM: HAR content
        
        Note over LLM: Parse APIs<br/>Extract patterns<br/>Generate code
        
        LLM->>Output: Write(api_client_path, code)
        LLM->>Output: Write(README_path, docs)
        
        loop Test & Fix (up to 5 attempts)
            LLM->>Output: Bash(run command)
            Output-->>LLM: Execution result
            alt Tests Pass
                Note over LLM: Success!
            else Tests Fail
                Note over LLM: Analyze errors<br/>Refine code
                LLM->>Output: Write(api_client_path, fixed_code)
            end
        end
    end
    
    deactivate LLM
    Engineer-->>CLI: {script_path, usage}
    CLI-->>User: Display results + costs
```

**Sources:** [auto_engineer.py:57-227](), [auto_engineer.py:229-365]()

## MCP Integration

Auto Mode leverages the Model Context Protocol (MCP) to provide the LLM with browser control capabilities. MCP is a standardized protocol for connecting AI models to external tools and data sources.

### MCP Server: rae-playwright-mcp

The `rae-playwright-mcp` package is an MCP server that exposes Playwright browser automation as MCP tools. When the Auto Engineer starts, it launches this MCP server as a subprocess with the `--run-id` flag, which tells the server where to save the HAR file when the browser closes.

**Claude SDK Configuration:**
```python
mcp_config = {
    "type": "stdio",
    "command": "npx",
    "args": [
        "rae-playwright-mcp@latest",
        "run-mcp-server",
        "--run-id",
        self.mcp_run_id,
    ],
}

options = ClaudeAgentOptions(
    mcp_servers={"playwright": mcp_config},
    permission_mode="bypassPermissions",
    allowed_tools=["Read", "Write", "Bash", "Glob", "Grep", "WebSearch", "WebFetch"],
    cwd=str(self.scripts_dir.parent.parent),
    model=self.model,
)
```

**OpenCode SDK Configuration:**
```python
mcp_config = {
    "name": self.mcp_name,
    "config": {
        "type": "local",
        "command": [
            "npx",
            "-y",
            "rae-playwright-mcp@latest",
            "run-mcp-server",
            "--run-id",
            self.mcp_run_id,
        ],
        "enabled": True,
        "timeout": 30000,
    },
}
```

The `--run-id` flag is critical: it ensures the MCP server saves the HAR file to the expected location (`~/.reverse-api/runs/{run_id}/har/recording.har`) that the engineer already knows about.

**Sources:** [auto_engineer.py:235-260](), [auto_engineer.py:430-446]()

### Browser Tools Available to LLM

The MCP server exposes numerous browser control tools. The LLM discovers these tools automatically through the MCP protocol and can use them as needed. Key tools include:

| Tool Category | Examples | Purpose |
|--------------|----------|---------|
| Navigation | `browser_navigate`, `browser_go_back`, `browser_go_forward` | Page traversal |
| Interaction | `browser_click`, `browser_type`, `browser_press_key` | User actions |
| Observation | `browser_snapshot`, `browser_take_screenshot`, `browser_network_requests` | State inspection |
| Waiting | `browser_wait_for`, `browser_wait_for_selector` | Timing control |
| Code Execution | `browser_evaluate`, `browser_run_code` | Custom logic |
| Lifecycle | `browser_close` | Session termination |

The LLM receives tool descriptions and schemas through MCP, enabling it to use these tools without hard-coded knowledge.

**Sources:** [auto_engineer.py:165-179]()

### Screenshot Size Limits

The prompt explicitly warns the LLM about a 1MB size limit for screenshots and recommends:

- Prefer element-specific screenshots over full-page screenshots
- Use `browser_snapshot()` for page structure information when visual details aren't needed
- Take multiple smaller screenshots of key areas instead of one large screenshot

This guidance prevents buffer size errors that would terminate the session.

**Sources:** [auto_engineer.py:181-186](), [auto_engineer.py:352-357]()

## Implementation Details

Auto Mode is implemented through two engineer classes that extend their respective SDK base classes:

### ClaudeAutoEngineer

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>base_engineer.py"]
    ClaudeEngineer["ClaudeEngineer<br/>engineer.py"]
    ClaudeAutoEngineer["ClaudeAutoEngineer<br/>auto_engineer.py:30-366"]
    
    BaseEngineer -->|"extends"| ClaudeEngineer
    ClaudeEngineer -->|"extends"| ClaudeAutoEngineer
    
    ClaudeAutoEngineer -.->|"uses"| ClaudeSDKClient["ClaudeSDKClient<br/>claude_agent_sdk"]
    ClaudeAutoEngineer -.->|"configures"| MCPOptions["ClaudeAgentOptions<br/>mcp_servers config"]
    
    style ClaudeAutoEngineer fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Initialization:**
The `ClaudeAutoEngineer.__init__()` method calculates the expected HAR path and passes it to the parent `ClaudeEngineer` constructor. This path doesn't exist yet—it will be created by the MCP server when `browser_close()` is called.

```python
# Calculate expected HAR path - MCP will create it during execution
har_dir = get_har_dir(run_id, output_dir)
har_path = har_dir / "recording.har"

# Initialize with expected HAR path (created by MCP via --run-id flag)
super().__init__(
    run_id=run_id,
    har_path=har_path,
    prompt=prompt,
    model=model,
    output_dir=output_dir,
    **kwargs,
)
self.mcp_run_id = run_id
```

**MCP Configuration:**
Claude SDK accepts MCP server configuration declaratively through `ClaudeAgentOptions`:

```python
options = ClaudeAgentOptions(
    mcp_servers={"playwright": mcp_config},
    permission_mode="bypassPermissions",  # Auto-accept browser tool usage
    allowed_tools=[
        "Read", "Write", "Bash", "Glob", "Grep", "WebSearch", "WebFetch"
    ],
    cwd=str(self.scripts_dir.parent.parent),
    model=self.model,
)
```

The `permission_mode="bypassPermissions"` setting auto-approves browser tool usage, enabling fully autonomous operation.

**Execution Flow:**

1. Start MCP server via SDK options
2. Send mission prompt to Claude via `client.query()`
3. Stream response events through `client.receive_response()`
4. Process `AssistantMessage` blocks (ToolUseBlock, TextBlock)
5. Display progress through ClaudeUI
6. Collect usage metadata from message objects
7. Calculate estimated cost using pricing module
8. Return result dictionary with script path and usage

**Sources:** [auto_engineer.py:30-366](), [auto_engineer.py:235-365]()

### OpenCodeAutoEngineer

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>base_engineer.py"]
    OpenCodeEngineer["OpenCodeEngineer<br/>opencode_engineer.py"]
    OpenCodeAutoEngineer["OpenCodeAutoEngineer<br/>auto_engineer.py:368-580"]
    
    BaseEngineer -->|"extends"| OpenCodeEngineer
    OpenCodeEngineer -->|"extends"| OpenCodeAutoEngineer
    
    OpenCodeAutoEngineer -.->|"HTTP POST"| OpenCodeAPI["/mcp endpoint<br/>OpenCode Server"]
    OpenCodeAutoEngineer -.->|"SSE stream"| EventStream["/session/{id}/events<br/>Server-Sent Events"]
    OpenCodeAutoEngineer -.->|"HTTP DELETE"| MCPCleanup["/mcp/{name}<br/>Deregister"]
    
    style OpenCodeAutoEngineer fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Initialization:**
Similar to Claude implementation, calculates expected HAR path:

```python
# Calculate expected HAR path - MCP will create it during execution
har_dir = get_har_dir(run_id, output_dir)
har_path = har_dir / "recording.har"

super().__init__(
    run_id=run_id,
    har_path=har_path,
    prompt=prompt,
    output_dir=output_dir,
    **kwargs,
)
self.mcp_run_id = run_id
self.mcp_name = None  # Will be set to unique name per session
```

**MCP Registration:**
OpenCode requires imperative MCP server registration via HTTP API:

```python
# Register MCP server with unique name
self.mcp_name = f"playwright-{self._session_id}"
mcp_config = {
    "name": self.mcp_name,
    "config": {
        "type": "local",
        "command": [
            "npx", "-y", "rae-playwright-mcp@latest",
            "run-mcp-server", "--run-id", self.mcp_run_id,
        ],
        "enabled": True,
        "timeout": 30000,
    },
}

mcp_r = await client.post("/mcp", json=mcp_config)
```

**Execution Flow:**

1. Health check OpenCode server
2. Create session (`POST /session`)
3. Register MCP server (`POST /mcp`)
4. Start event stream task (`/session/{id}/events`)
5. Send mission prompt (`POST /session/{id}/message`)
6. Stream events through `_stream_events()` (inherited from OpenCodeEngineer)
7. Wait for completion or timeout (10 minutes)
8. Deregister MCP server (`DELETE /mcp/{name}`)
9. Fetch final usage from session messages
10. Return result dictionary

**Manual Cleanup:**
Unlike Claude SDK which handles MCP lifecycle automatically, OpenCode requires explicit deregistration:

```python
# Deregister MCP server
try:
    if self.mcp_name:
        await client.delete(f"/mcp/{self.mcp_name}")
except Exception as e:
    debug_log(f"Failed to deregister MCP server: {e}")
```

This happens in both the main execution path and in a `finally` block for best-effort cleanup.

**Sources:** [auto_engineer.py:368-580](), [auto_engineer.py:486-494](), [auto_engineer.py:570-579]()

### Comparison Table

| Aspect | ClaudeAutoEngineer | OpenCodeAutoEngineer |
|--------|-------------------|---------------------|
| Base Class | `ClaudeEngineer` | `OpenCodeEngineer` |
| MCP Config | Declarative (SDK options) | Imperative (HTTP POST) |
| Server Lifecycle | Automatic | Manual registration + cleanup |
| Communication | Claude Agent SDK | HTTP/SSE |
| Permission Handling | `bypassPermissions` | Auto-approve via OpenCode config |
| Event Streaming | SDK `receive_response()` | SSE `_stream_events()` |
| Cleanup | Automatic | Manual deregistration required |

**Sources:** [auto_engineer.py:30-366](), [auto_engineer.py:368-580]()

## Entry Points and Configuration

### CLI Entry Point

Auto Mode is triggered when the agent provider is set to "auto". The CLI routing logic:

```python
# In cli.py, agent mode handler
agent_provider = config_manager.get("agent_provider", "browser-use")

# Route to auto mode if configured
if agent_provider == "auto":
    return run_auto_capture(
        prompt=prompt,
        url=url,
        model=model,
        output_dir=output_dir,
    )
```

The `run_auto_capture()` function [cli.py:1417-1505]():

1. Generates unique `run_id`
2. Records session with `mode="auto"`
3. Gets SDK configuration (`"claude"` or `"opencode"`)
4. Instantiates appropriate engineer class
5. Starts file sync
6. Runs `asyncio.run(engineer.analyze_and_generate())`
7. Stops file sync
8. Updates session with usage and paths
9. Returns result

**Sources:** [cli.py:1266-1273](), [cli.py:1417-1505]()

### Configuration Settings

Auto Mode respects several configuration settings from `~/.reverse-api/config.json`:

| Setting | Purpose | Default |
|---------|---------|---------|
| `agent_provider` | Must be `"auto"` to trigger Auto Mode | `"auto"` |
| `sdk` | Choose `"claude"` or `"opencode"` | `"claude"` |
| `claude_code_model` | Model for ClaudeAutoEngineer | `"claude-sonnet-4-5"` |
| `opencode_model` | Model for OpenCodeAutoEngineer | `"claude-opus-4-5"` |
| `opencode_provider` | Provider for OpenCode (e.g., `"anthropic"`) | `"anthropic"` |
| `output_language` | Language for generated client (`"python"`, `"javascript"`, `"typescript"`) | `"python"` |
| `real_time_sync` | Enable live file syncing during generation | `true` |

Change settings via `/settings` command in CLI or by editing the config file directly.

**Sources:** [cli.py:1449-1478](), [README.md:244-258]()

### Command Syntax

From the CLI REPL:

1. **Switch to agent mode:** Press `Shift+Tab` until `[agent]` mode is active
2. **Enter prompt:** Type your mission description (e.g., `"Go to example.com and extract product data"`)
3. **Optional URL:** Provide starting URL when prompted (or press Enter for none)
4. **Execution:** Auto Mode runs automatically if `agent_provider` is set to `"auto"`

Example session:
```
[agent] > Go to jobs.apple.com and capture the job listing API
 > url: https://jobs.apple.com
 
 [starting auto mode with claude-sonnet-4-5]
 [MCP server starting...]
 [browsing...]
 [closing browser and saving HAR...]
 [generating Python client...]
 [testing implementation...]
 
 > success: ~/.reverse-api/runs/scripts/abc12345/api_client.py
 > copied to: ./scripts/apple_jobs_api/api_client.py
```

**Sources:** [cli.py:494-502](), [README.md:158-174]()

## Output Generation

Auto Mode generates the same outputs as Engineer Mode but with the addition of the captured HAR file from the browsing session.

### File Structure

```
~/.reverse-api/runs/
├── har/
│   └── {run_id}/
│       └── recording.har          # Captured network traffic
└── scripts/
    └── {run_id}/
        ├── api_client.{ext}       # Generated API client
        ├── README.md              # Documentation
        └── package.json           # (JS/TS only) Dependencies
```

Local copy (with readable name):
```
./scripts/{descriptive_name}/
├── api_client.{ext}
├── README.md
└── package.json (if applicable)
```

**Sources:** [auto_engineer.py:66-95](), [cli.py:1489-1494]()

### Language-Specific Output

The generated client format depends on the `output_language` setting:

**Python:**
- `api_client.py` - Uses `requests` library (or Playwright if bot detection needed)
- Includes type hints, docstrings, error handling
- Main section with example usage
- Test command: `python api_client.py`

**JavaScript:**
- `api_client.js` - Modern ES2022+ with ESM modules
- Uses native `fetch` (Node.js 18+) or `axios` if needed
- JSDoc comments for type documentation
- `package.json` only if external dependencies required
- Test command: `node api_client.js`

**TypeScript:**
- `api_client.ts` - Strict typing enabled
- TypeScript interfaces for all types
- Uses native `fetch` or `axios`
- `package.json` with `tsx`, `typescript`, `@types/node`
- Test command: `npx tsx api_client.ts`

**Sources:** [auto_engineer.py:66-148]()

### Testing and Iteration

The mission prompt explicitly instructs the LLM to test the generated code:

```
4. **Test your implementation**:
   - After generating the code, test it to ensure it works
   - Run with: {run_command}
   - You have up to 5 attempts to fix any issues
   - If initial implementation fails, analyze errors and iterate
```

This self-testing loop is a key feature of Auto Mode—the LLM executes the generated code using the `Bash` tool, observes any errors, and iteratively refines the implementation until tests pass or the attempt limit is reached.

**Sources:** [auto_engineer.py:142-146]()

## Troubleshooting

### MCP Server Not Found

**Error:** `npx: command not found` or `MCP server error`

**Solution:** Install Node.js and ensure `npx` is available:
```bash
# Check Node.js installation
node --version

# Install rae-playwright-mcp globally
npm install -g rae-playwright-mcp
```

**Sources:** [auto_engineer.py:359-362]()

### Authentication Failed (OpenCode)

**Error:** `Authentication failed. OpenCode server requires a password.`

**Solution:** Set the OpenCode server password environment variable:
```bash
export OPENCODE_SERVER_PASSWORD="your-password"
```

If using a non-default username, also ensure it matches:
```bash
export OPENCODE_USERNAME="your-username"  # Default: "opencode"
```

**Sources:** [auto_engineer.py:407-413](), [auto_engineer.py:536-541]()

### OpenCode Server Not Running

**Error:** `OpenCode server not responding. Is it running on http://localhost:4096?`

**Solution:** Start the OpenCode server:
```bash
opencode serve
```

Verify it's accessible:
```bash
curl http://localhost:4096/global/health
```

**Sources:** [auto_engineer.py:416-419]()

### Screenshot Buffer Size Error

**Error:** `buffer size exceeded` or `exceeded maximum buffer 1048576`

**Cause:** Full-page screenshots exceed the 1MB MCP protocol limit.

**Solution:** The LLM should have been instructed to use element-specific screenshots, but if this error occurs:

1. The mission prompt already includes guidance about screenshot size limits
2. The error handler provides a helpful message
3. Consider refining the mission prompt to be more explicit about avoiding full-page screenshots

The system automatically displays this guidance when the error occurs:
```
⚠ Screenshot too large (exceeds 1MB limit)
Tip: The AI should take element-specific screenshots instead of full-page screenshots.
Consider using browser_snapshot() for accessibility tree information when screenshots aren't needed.
```

**Sources:** [auto_engineer.py:352-357](), [auto_engineer.py:560-566]()

### Session Timeout

**Error:** `Session timed out (10 min)`

**Cause:** The workflow took longer than 10 minutes to complete (OpenCode only).

**Solution:** 
- Simplify the mission prompt to reduce browsing complexity
- Break the task into smaller subtasks
- Increase timeout in [auto_engineer.py:478]() if necessary

**Sources:** [auto_engineer.py:478-481]()

### HAR File Not Found

**Issue:** Generated code can't find the HAR file for analysis.

**Cause:** MCP server failed to save the HAR file with the correct run_id.

**Debugging:**
1. Verify MCP server received `--run-id` flag
2. Check if HAR file exists at expected path: `~/.reverse-api/runs/har/{run_id}/recording.har`
3. Review MCP server logs for errors

**Sources:** [auto_engineer.py:43-44](), [auto_engineer.py:195-199]()

### File Sync Not Working

**Issue:** Generated files don't appear in local `./scripts/` directory.

**Cause:** Real-time sync is disabled or failed.

**Solution:**
1. Check `real_time_sync` setting: `/settings` → "Real-time Sync"
2. Verify output directory permissions
3. Files are still saved to `~/.reverse-api/runs/scripts/{run_id}/` even if local sync fails

**Sources:** [cli.py:1481-1487]()

---

**Page Sources:** [cli.py:1417-1505](), [auto_engineer.py:1-580](), [README.md:169-173](), [README.md:244-258]()

---

# Page: Tags and Commands

# Tags and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/utils.py](src/reverse_api/utils.py)

</details>



This page documents the tag system and slash commands that enable fine-grained control over workflow behavior in reverse-api-engineer. Tags (prefixed with `@`) modify the behavior of operational modes inline, while slash commands (prefixed with `/`) provide system-level operations like configuration and history management.

For information about the operational modes themselves (Manual, Agent, Engineer, Collector, Auto), see [Usage Guide](#3). For configuration management details, see [Configuration Management](#7.1). For session history and run tracking, see [Session Management](#7.2).

---

## Tag System Overview

Tags are special `@`-prefixed keywords that can be embedded in user prompts to modify workflow behavior without changing modes. The tag system operates in two contexts: Manual/Agent modes (controlling capture behavior) and Engineer mode (controlling re-analysis behavior).

### Tag Recognition Architecture

```mermaid
graph TB
    UserInput["User Input<br/>(prompt string)"]
    
    subgraph "Mode Detection"
        ModeState["mode_state dict<br/>current_mode field"]
        PromptSession["PromptSession<br/>prompt_toolkit"]
    end
    
    subgraph "Tag Parsing"
        RecordOnlyParser["parse_record_only_tag()<br/>utils.py:342-362"]
        CodegenParser["parse_codegen_tag()<br/>utils.py:364-379"]
        EngineerParser["parse_engineer_prompt()<br/>utils.py:252-339"]
    end
    
    subgraph "Tag Effects"
        ReverseEngineerFlag["reverse_engineer<br/>boolean flag"]
        EnableActionRecording["enable_action_recording<br/>ManualBrowser param"]
        RunIDSwitch["run_id context<br/>switch"]
        FreshFlag["is_fresh<br/>ignore previous"]
        DocsMode["output_mode<br/>'docs' vs 'client'"]
    end
    
    UserInput --> PromptSession
    PromptSession --> ModeState
    
    ModeState --> RecordOnlyParser
    ModeState --> CodegenParser
    ModeState --> EngineerParser
    
    RecordOnlyParser --> ReverseEngineerFlag
    CodegenParser --> ReverseEngineerFlag
    CodegenParser --> EnableActionRecording
    
    EngineerParser --> RunIDSwitch
    EngineerParser --> FreshFlag
    EngineerParser --> DocsMode
    
    style UserInput fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ModeState fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EngineerParser fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/reverse_api/cli.py:53-341](), [src/reverse_api/utils.py:252-379]()

### Tag Parsing Implementation

The system uses three dedicated parser functions that employ regex-based pattern matching with different strategies:

| Parser Function | Pattern Type | Returns | Validation |
|----------------|--------------|---------|------------|
| `parse_record_only_tag()` | Simple presence check | `(cleaned_prompt, is_record_only)` | Case-insensitive match |
| `parse_codegen_tag()` | Simple presence check | `(cleaned_prompt, is_codegen)` | Case-insensitive match |
| `parse_engineer_prompt()` | Complex structured parsing | dict with 6 fields | Multi-group regex with validation |

**Sources:** [src/reverse_api/utils.py:342-379]()

---

## Manual and Agent Mode Tags

These tags control capture behavior during browser sessions. Both Manual mode (user-driven) and Agent mode (AI-driven) support the same tag set.

### @record-only

**Purpose:** Record HAR file only, skip reverse engineering.

**Syntax:**
```
@record-only [optional prompt text]
```

**Implementation:**
- Parsed by `parse_record_only_tag()` at [src/reverse_api/utils.py:342-362]()
- Regex pattern: `r"@record-only\s*"` with case-insensitive flag
- Sets `reverse_engineer = False` at [src/reverse_api/cli.py:1176-1180]() and [src/reverse_api/cli.py:1248-1250]()
- Results in HAR capture without subsequent `run_engineer()` call

**Use Cases:**
- Capturing traffic for later analysis
- Building a HAR library for batch processing
- Testing stealth mechanisms without consuming API credits

**Example Workflow:**
```
[manual] > @record-only navigate to checkout
# Browser opens, user navigates
# Browser closes, HAR saved
# Shows: "run_id: abc123" and tip to use "@id abc123 <prompt>" later
```

**Output Message:**
The CLI displays a helpful tip showing the run_id for future reference at [src/reverse_api/cli.py:1223-1226]() and [src/reverse_api/cli.py:1356-1359]().

**Sources:** [src/reverse_api/cli.py:1176-1227](), [src/reverse_api/cli.py:1248-1359](), [src/reverse_api/utils.py:342-362]()

### @codegen

**Purpose:** Record browser actions and generate Playwright automation script instead of API client.

**Syntax:**
```
@codegen [optional prompt text]
```

**Implementation:**
- Parsed by `parse_codegen_tag()` at [src/reverse_api/utils.py:364-379]()
- Regex pattern: `r"@codegen\s*"` with case-insensitive flag
- Sets `is_codegen = True` and `reverse_engineer = False` at [src/reverse_api/cli.py:1177-1182]()
- Enables action recording via `enable_action_recording=True` parameter to `ManualBrowser` at [src/reverse_api/cli.py:1200]()
- Triggers `run_playwright_codegen()` after browser session at [src/reverse_api/cli.py:1221]()

**Action Recording System:**
The system intercepts browser actions using console.log injection and captures:
- Click events with intelligent selector generation
- Fill/type events with input values
- Navigate events with URLs
- Stored in `actions.json` via `ActionRecorder` class

**Playwright Script Generation:**
The `PlaywrightCodeGenerator` class at [src/reverse_api/playwright_codegen.py]() converts actions to production-ready script with:
- Async/await pattern
- Context manager for browser lifecycle
- Selector priority: data-testid > element.id > aria-label > role+text
- Error handling and type hints

**Output:**
- `automation.py` - Generated Playwright script
- `requirements.txt` - Contains `playwright` dependency
- Saved to `~/.reverse-api/runs/scripts/{run_id}/`

**Sources:** [src/reverse_api/cli.py:1177-1182](), [src/reverse_api/cli.py:1200](), [src/reverse_api/cli.py:1508-1546](), [src/reverse_api/utils.py:364-379]()

---

## Engineer Mode Tags

Engineer mode uses a more sophisticated tag system to enable contextual re-analysis of previously captured HAR files.

### Tag Syntax Diagram

```mermaid
graph LR
    subgraph "Explicit Tags"
        IDTag["@id &lt;run_id&gt;"]
        IDPrompt["@id &lt;run_id&gt; &lt;prompt&gt;"]
        IDFresh["@id &lt;run_id&gt; --fresh &lt;prompt&gt;"]
        IDDocs["@id &lt;run_id&gt; @docs"]
        StandaloneDocs["@docs"]
    end
    
    subgraph "Implicit Mode"
        JustRunID["&lt;run_id&gt;<br/>(context switch)"]
        JustPrompt["&lt;prompt&gt;<br/>(acts on latest run)"]
    end
    
    subgraph "Parser Output"
        OutputDict["ParseResult dict:<br/>- run_id<br/>- fresh<br/>- docs<br/>- prompt<br/>- is_tag_command<br/>- error"]
    end
    
    IDTag --> OutputDict
    IDPrompt --> OutputDict
    IDFresh --> OutputDict
    IDDocs --> OutputDict
    StandaloneDocs --> OutputDict
    JustRunID --> OutputDict
    JustPrompt --> OutputDict
    
    style OutputDict fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/reverse_api/utils.py:252-339]()

### @id &lt;run_id&gt;

**Purpose:** Switch context to a specific run ID.

**Syntax:**
```
@id <run_id>
```

**Implementation:**
- Parsed by enhanced regex at [src/reverse_api/utils.py:305-320]()
- Pattern: `r"@id\s+([a-zA-Z0-9-_]+)(?:\s+(--fresh))?(?:\s+(@docs))?(?:\s+(.*))?"` 
- Sets target `run_id` without additional instructions
- Loads HAR path from session history or filesystem at [src/reverse_api/cli.py:1575-1591]()

**Example:**
```
[engineer] > @id abc123
# Context switches to run abc123
# No immediate action - ready for next command on this context
```

**Sources:** [src/reverse_api/cli.py:421-491](), [src/reverse_api/utils.py:252-339]()

### @id &lt;run_id&gt; &lt;prompt&gt;

**Purpose:** Run engineer on specific run with new instructions.

**Syntax:**
```
@id <run_id> <prompt>
```

**Implementation:**
- Combines context switch with immediate action
- The `<prompt>` becomes additive instructions if not using `--fresh` flag
- Example at [src/reverse_api/cli.py:470-472](): non-fresh mode uses prompt as `additional_instructions`

**Behavior:**
- Loads existing scripts from `~/.reverse-api/runs/scripts/{run_id}/`
- Passes existing code to LLM as context
- Appends new instructions as refinement request
- Maintains iterative development across multiple engineering sessions

**Example:**
```
[engineer] > @id abc123 add rate limiting
# Re-engineers with context: existing code + "add rate limiting"
```

**Sources:** [src/reverse_api/cli.py:468-491](), [src/reverse_api/utils.py:252-339]()

### @id &lt;run_id&gt; --fresh &lt;prompt&gt;

**Purpose:** Start fresh analysis, ignoring previous scripts.

**Syntax:**
```
@id <run_id> --fresh <prompt>
```

**Implementation:**
- `--fresh` flag detected by regex group 2 at [src/reverse_api/utils.py:310]()
- Sets `is_fresh = True` at [src/reverse_api/cli.py:489]()
- Passed to `run_engineer()` which propagates to engineer classes
- Engineer classes check `is_fresh` and skip reading existing scripts from disk

**Difference from Non-Fresh:**
- Non-fresh: Reads existing scripts, includes in prompt as context
- Fresh: Ignores existing scripts, starts from HAR alone
- Both modes still access the same HAR file

**Use Case:** When existing implementation has diverged too far or when starting completely new approach.

**Example:**
```
[engineer] > @id abc123 --fresh implement using httpx instead
# Analyzes HAR with new instructions, ignores previous requests-based code
```

**Sources:** [src/reverse_api/cli.py:469-489](), [src/reverse_api/utils.py:310]()

### @docs

**Purpose:** Generate OpenAPI documentation for latest run.

**Syntax:**
```
@docs
```

**Implementation:**
- Standalone syntax triggers special case at [src/reverse_api/utils.py:280-298]()
- Resolves latest run from session history via `session_manager.get_history(limit=1)`
- Validates HAR file exists at [src/reverse_api/cli.py:450-462]()
- Sets `output_mode = 'docs'` at [src/reverse_api/cli.py:490]()

**OpenAPI Generation:**
- Uses same LLM analysis pipeline as client generation
- Different system prompt requesting OpenAPI 3.0 specification
- Outputs to `~/.reverse-api/runs/docs/{run_id}/` directory
- Copied to `./docs/{descriptive_name}/` with real-time sync if enabled

**Output Files:**
- `openapi.yaml` or `openapi.json` - OpenAPI 3.0 specification
- `README.md` - Documentation metadata

**Validation Error:**
If latest run has no HAR file, shows error at [src/reverse_api/cli.py:460-462]():
```
error: run abc123 has no HAR file
tip: use @id <run_id> @docs to specify a run with captured traffic
```

**Sources:** [src/reverse_api/cli.py:447-462](), [src/reverse_api/cli.py:1562-1677](), [src/reverse_api/utils.py:280-298]()

### @id &lt;run_id&gt; @docs

**Purpose:** Generate OpenAPI documentation for specific run.

**Syntax:**
```
@id <run_id> @docs [optional prompt]
```

**Implementation:**
- Combines explicit run selection with docs generation
- Regex group 3 detects `@docs` flag at [src/reverse_api/utils.py:311]()
- Can include optional additional prompt after `@docs`
- Validates HAR existence before proceeding

**Example:**
```
[engineer] > @id abc123 @docs
# Generates OpenAPI spec for run abc123
```

**Sources:** [src/reverse_api/cli.py:447-491](), [src/reverse_api/utils.py:305-320]()

### Implicit Mode Syntax

Engineer mode also supports implicit syntax without explicit tags:

**Just Run ID:**
```
[engineer] > abc123
```
- Interpreted as context switch if `abc123` exists in session history
- Checked at [src/reverse_api/cli.py:477-479]()
- No immediate action taken

**Just Prompt:**
```
[engineer] > improve error handling
```
- Acts on latest run from history
- Resolved by `parse_engineer_prompt()` at [src/reverse_api/utils.py:322-338]()
- Uses `session_manager.get_history(limit=1)` to find latest run_id
- Treated as additive instructions to existing context

**Sources:** [src/reverse_api/cli.py:475-483](), [src/reverse_api/utils.py:322-338]()

---

## Slash Commands System

Slash commands provide system-level operations that work across all modes. They are handled separately from prompts in the REPL loop.

### Command Recognition Flow

```mermaid
graph TB
    UserInput["User Input"]
    
    subgraph "REPL Loop cli.py:354-526"
        PromptFunc["prompt_interactive_options()<br/>cli.py:63-341"]
        CommandCheck{"Starts with '/'?"}
        CommandDispatch["Command Dispatch<br/>cli.py:381-414"]
    end
    
    subgraph "Command Handlers"
        Settings["handle_settings()<br/>cli.py:528-833"]
        History["handle_history()<br/>cli.py:835-901"]
        Messages["handle_messages()<br/>cli.py:1077-1133"]
        Help["handle_help()<br/>cli.py:1025-1074"]
        Exit["Exit REPL"]
    end
    
    subgraph "Support Systems"
        ConfigMgr["ConfigManager<br/>config.py"]
        SessionMgr["SessionManager<br/>session.py"]
        MessageStore["MessageStore<br/>messages.py"]
        Questionary["questionary<br/>Interactive prompts"]
    end
    
    UserInput --> PromptFunc
    PromptFunc --> CommandCheck
    
    CommandCheck -->|Yes| CommandDispatch
    CommandCheck -->|No| ModeLogic["Mode-specific logic"]
    
    CommandDispatch --> Settings
    CommandDispatch --> History
    CommandDispatch --> Messages
    CommandDispatch --> Help
    CommandDispatch --> Exit
    
    Settings --> ConfigMgr
    Settings --> Questionary
    
    History --> SessionMgr
    History --> Questionary
    
    Messages --> MessageStore
    
    style PromptFunc fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CommandDispatch fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/reverse_api/cli.py:354-526]()

### Command Reference Table

| Command | Purpose | Arguments | Handler Function | Key Dependencies |
|---------|---------|-----------|------------------|------------------|
| `/settings` | Configure system | None (interactive) | `handle_settings()` | `ConfigManager`, `questionary` |
| `/history` | View run history | None | `handle_history()` | `SessionManager` |
| `/messages` | View message logs | `<run_id>` | `handle_messages()` | `MessageStore` |
| `/help` or `/commands` | Show help | None | `handle_help()` | None |
| `/exit` or `/quit` | Exit REPL | None | Direct return | None |

**Sources:** [src/reverse_api/cli.py:381-414]()

### /settings

**Purpose:** Interactive configuration of all system settings.

**Implementation:**
- Menu-driven interface using `questionary.select()` at [src/reverse_api/cli.py:566-579]()
- Displays current configuration in table format at [src/reverse_api/cli.py:532-549]()
- Persists changes to `~/.reverse-api/config.json` via `ConfigManager.set()`

**Configurable Settings:**

```mermaid
graph LR
    subgraph "SDK Selection"
        ClaudeSDK["Claude SDK<br/>claude_code_model"]
        OpenCodeSDK["OpenCode SDK<br/>opencode_model<br/>opencode_provider"]
    end
    
    subgraph "Agent Configuration"
        AgentProvider["agent_provider<br/>auto/browser-use/stagehand"]
        BrowserUseModel["browser_use_model"]
        StagehandModel["stagehand_model"]
    end
    
    subgraph "Output Configuration"
        OutputLanguage["output_language<br/>python/javascript/typescript"]
        OutputDir["output_dir<br/>custom path or default"]
        RealTimeSync["real_time_sync<br/>true/false"]
    end
    
    SettingsMenu["handle_settings()"] --> ClaudeSDK
    SettingsMenu --> OpenCodeSDK
    SettingsMenu --> AgentProvider
    SettingsMenu --> BrowserUseModel
    SettingsMenu --> StagehandModel
    SettingsMenu --> OutputLanguage
    SettingsMenu --> OutputDir
    SettingsMenu --> RealTimeSync
    
    style SettingsMenu fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Setting Details:**

1. **SDK** (`sdk`): Choose between `"claude"` or `"opencode"` at [src/reverse_api/cli.py:603-623]()
2. **Claude Code Model** (`claude_code_model`): Select from predefined choices at [src/reverse_api/cli.py:584-601]()
3. **OpenCode Model** (`opencode_model`): Free-form text input at [src/reverse_api/cli.py:693-713]()
4. **OpenCode Provider** (`opencode_provider`): Free-form text input at [src/reverse_api/cli.py:671-691]()
5. **Agent Provider** (`agent_provider`): Choose from `auto`, `browser-use`, `stagehand` at [src/reverse_api/cli.py:648-669]()
6. **Browser-Use Model** (`browser_use_model`): Format validated at [src/reverse_api/cli.py:715-750]()
7. **Stagehand Model** (`stagehand_model`): Format validated at [src/reverse_api/cli.py:752-790]()
8. **Output Language** (`output_language`): Choose from `python`, `javascript`, `typescript` at [src/reverse_api/cli.py:625-646]()
9. **Real-time Sync** (`real_time_sync`): Boolean toggle at [src/reverse_api/cli.py:792-814]()
10. **Output Directory** (`output_dir`): Custom path or null for default at [src/reverse_api/cli.py:816-832]()

**Sources:** [src/reverse_api/cli.py:528-833]()

### /history

**Purpose:** Display paginated run history with cost tracking.

**Implementation:**
- Fetches last 15 runs from `SessionManager.get_history(limit=15)` at [src/reverse_api/cli.py:837]()
- Displays in interactive menu format at [src/reverse_api/cli.py:842-863]()
- Shows: run_id, prompt (truncated to 40 chars), estimated cost
- Selecting a run shows detailed view and offers to recode at [src/reverse_api/cli.py:868-901]()

**Display Format:**
```
abc123def456  fetch all apple jobs from their careers  $0.234
xyz789abc012  navigate to google                        $0.012
...
```

**Detailed View Fields:**
- Run ID
- Timestamp
- Prompt (full)
- Model
- Mode
- Cost (4 decimal places)
- Token counts (input/output)

**Recode Option:**
After viewing details, user can choose to re-run engineering on that session at [src/reverse_api/cli.py:897-899]().

**Sources:** [src/reverse_api/cli.py:835-901]()

### /messages &lt;run_id&gt;

**Purpose:** Display detailed message log from a previous run.

**Syntax:**
```
/messages <run_id>
```

**Implementation:**
- Loads messages from `MessageStore(run_id).load()` at [src/reverse_api/cli.py:1081-1082]()
- Messages stored in JSONL format at `~/.reverse-api/runs/messages/{run_id}.jsonl`
- Displays chronologically with timestamps at [src/reverse_api/cli.py:1099-1132]()

**Message Types Displayed:**

| Type | Display Format | Content Shown |
|------|---------------|---------------|
| `prompt` | `[timestamp] prompt` | First 200 chars of prompt |
| `tool_start` | `[timestamp] {tool_name}` | Tool invocation |
| `tool_result` | `[timestamp]   ok/error` | Tool execution status |
| `thinking` | `[timestamp]  .. {text}` | First 100 chars of reasoning |
| `error` | `[timestamp] error: {text}` | Error message |
| `result` | `[timestamp] complete` | Completion with script path |

**Example Output:**
```
Run ID: abc123def456
Total Messages: 47

2024-01-15 10:23:45 prompt
   Reverse engineer captured APIs
2024-01-15 10:23:50 read_file
2024-01-15 10:23:51   ok
2024-01-15 10:24:12 write_file
2024-01-15 10:24:13   ok
2024-01-15 10:24:30 complete
   /home/user/.reverse-api/runs/scripts/abc123def456/api_client.py
```

**Sources:** [src/reverse_api/cli.py:1077-1133]()

### /help and /commands

**Purpose:** Display available commands and modes.

**Implementation:**
- Shows two tables: commands and modes at [src/reverse_api/cli.py:1025-1074]()
- Commands table includes usage examples
- Modes table shows descriptions

**Output Structure:**
1. **Available Commands** - All slash commands with descriptions and usage
2. **Modes** - Brief description of each operational mode with Shift+Tab reminder

**Sources:** [src/reverse_api/cli.py:1025-1074]()

### /exit and /quit

**Purpose:** Exit the REPL loop and return control to shell.

**Implementation:**
- Simple return statement at [src/reverse_api/cli.py:388]()
- Exits the `while True` loop in `repl_loop()` at [src/reverse_api/cli.py:374]()
- No cleanup needed as each session manages its own resources

**Sources:** [src/reverse_api/cli.py:388]()

---

## Autocomplete System

The CLI provides intelligent autocomplete for both tags and slash commands using `prompt_toolkit`.

### Autocomplete Architecture

```mermaid
graph TB
    subgraph "Autocomplete Components"
        EnhancedCompleter["EnhancedCompleter<br/>cli.py:86-183"]
        SessionObj["PromptSession<br/>prompt_toolkit"]
        KeyBindings["KeyBindings<br/>Right arrow accept"]
    end
    
    subgraph "Completion Contexts"
        SlashCommands["Slash Commands<br/>Static list"]
        RunIDs["Run IDs<br/>From SessionManager"]
        Tags["Tags<br/>Mode-specific"]
    end
    
    subgraph "Context Detection"
        TextAnalysis["document.text_before_cursor"]
        StartsWithSlash{"Starts with '/'?"}
        StartsWithAt{"Starts with '@'?"}
        AfterMessagesCmd{"After '/messages '?"}
        InEngineerMode{"In engineer mode?"}
        AfterIDTag{"After '@id '?"}
    end
    
    SessionObj --> EnhancedCompleter
    SessionObj --> KeyBindings
    
    EnhancedCompleter --> TextAnalysis
    
    TextAnalysis --> StartsWithSlash
    TextAnalysis --> StartsWithAt
    TextAnalysis --> AfterMessagesCmd
    TextAnalysis --> InEngineerMode
    TextAnalysis --> AfterIDTag
    
    StartsWithSlash --> SlashCommands
    AfterMessagesCmd --> RunIDs
    StartsWithAt --> Tags
    InEngineerMode --> Tags
    InEngineerMode --> RunIDs
    AfterIDTag --> RunIDs
    
    style EnhancedCompleter fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/reverse_api/cli.py:86-239]()

### Completion Rules

**Slash Command Completion:**
- Triggered when text starts with `/` and contains no space yet
- Matches against static list: `/settings`, `/history`, `/messages`, `/help`, `/exit`, `/quit`, `/commands`
- Implemented at [src/reverse_api/cli.py:93-109]()

**Run ID Completion After /messages:**
- Triggered when text starts with `/messages ` (note the space)
- Extracts everything after `/messages ` as prefix at [src/reverse_api/cli.py:96]()
- Fetches run IDs from `SessionManager.get_history(limit=50)` at [src/reverse_api/cli.py:168]()
- Shows metadata: `[timestamp] prompt_snippet` at [src/reverse_api/cli.py:173-182]()
- Implemented at [src/reverse_api/cli.py:94-104]()

**Tag Completion in Manual/Agent Modes:**
- Triggered when text starts with `@` in manual or agent mode
- Available tags with descriptions at [src/reverse_api/cli.py:113-124]():
  - `@record-only` - "record HAR only, skip reverse engineering"
  - `@codegen` - "record actions and generate Playwright script"
  - `@help` - "show mode-specific help"

**Tag Completion in Engineer Mode:**
- More complex due to structured tag syntax
- Basic tag completion when text starts with `@` at [src/reverse_api/cli.py:128-154]():
  - `@id` - "switch context to run ID"
  - `@docs` - "generate API documentation"
  - `@help` - "show engineer mode help"
- Run ID completion after `@id ` detected by regex `r"@id\s+(.*)"` at [src/reverse_api/cli.py:136-145]()
- Implicit run ID completion when not using tags at [src/reverse_api/cli.py:156-163]()

**Right Arrow Key Binding:**
Custom key binding at [src/reverse_api/cli.py:201-215]() allows accepting suggestions with right arrow instead of only Tab, improving UX for partial completion acceptance.

**Sources:** [src/reverse_api/cli.py:86-239]()

### Autocomplete Data Flow

```mermaid
sequenceDiagram
    participant User
    participant PromptSession
    participant EnhancedCompleter
    participant SessionManager
    participant Completions
    
    User->>PromptSession: Types "/"
    PromptSession->>EnhancedCompleter: get_completions()
    EnhancedCompleter->>EnhancedCompleter: Check text_before_cursor
    EnhancedCompleter->>Completions: Yield slash commands
    Completions->>User: Show "/settings", "/history", etc.
    
    User->>PromptSession: Types "/messages a"
    PromptSession->>EnhancedCompleter: get_completions()
    EnhancedCompleter->>SessionManager: _get_run_ids()
    SessionManager->>EnhancedCompleter: Return run IDs list
    EnhancedCompleter->>SessionManager: _get_run_meta(run_id)
    SessionManager->>EnhancedCompleter: Return timestamp + prompt
    EnhancedCompleter->>Completions: Yield matching IDs with metadata
    Completions->>User: Show "abc123 [2024-01-15 10:23] fetch all..."
    
    User->>PromptSession: Press Right Arrow
    PromptSession->>EnhancedCompleter: apply_completion()
    EnhancedCompleter->>User: Insert completion text
```

**Sources:** [src/reverse_api/cli.py:86-215]()

---

## Tag and Command Interaction Patterns

### Mode-Specific Tag Availability

| Mode | Available Tags | Purpose |
|------|---------------|---------|
| Manual | `@record-only`, `@codegen`, `@help` | Control capture behavior |
| Agent | `@record-only`, `@help` | Control capture behavior (no @codegen) |
| Engineer | `@id`, `@docs`, `@help` | Control re-analysis behavior |
| Collector | `@help` | Show help only |
| Auto | None | Fully integrated workflow |

Note: Agent mode doesn't support `@codegen` because action recording requires manual interaction, which agent mode doesn't provide. This validation isn't explicitly enforced but is a natural consequence of the implementation.

**Sources:** [src/reverse_api/cli.py:111-124](), [src/reverse_api/cli.py:126-154]()

### Command Availability Across Modes

All slash commands are available in all modes - they operate at the system level rather than mode level. The REPL loop checks for commands before mode-specific logic at [src/reverse_api/cli.py:381-414]().

**Sources:** [src/reverse_api/cli.py:374-526]()

### Tag Precedence and Conflicts

When multiple tags are present, certain precedence rules apply:

1. **@record-only takes precedence over reverse engineering:** If `@record-only` is present, `reverse_engineer` flag is set to False regardless of other settings at [src/reverse_api/cli.py:1179-1180]()

2. **@codegen takes precedence over reverse engineering:** If `@codegen` is present, `reverse_engineer` is set to False and action recording is enabled at [src/reverse_api/cli.py:1181-1182]()

3. **@docs in engineer mode:** The `@docs` flag sets `output_mode='docs'` which changes the entire output generation strategy at [src/reverse_api/cli.py:490]()

4. **--fresh flag in engineer mode:** Only applies when combined with `@id`, ignored in implicit mode at [src/reverse_api/cli.py:469]()

**Note:** The system does not explicitly handle conflicting tags (e.g., `@record-only @codegen`). In practice, both would parse successfully and the last one to set the flags would win. This edge case is not documented in user-facing help.

**Sources:** [src/reverse_api/cli.py:1176-1182](), [src/reverse_api/cli.py:469-490]()

---

## Error Handling and Validation

### Tag Validation

**Engineer Mode Tag Validation:**
The `parse_engineer_prompt()` function includes comprehensive error handling at [src/reverse_api/utils.py:252-339]():

1. **Empty Input:** Returns dict with all None/False values and `error=None`
2. **Missing Run History:** When implicit mode requires latest run but history is empty, sets `error="no runs found in history"` at [src/reverse_api/utils.py:328-329]()
3. **Invalid Run ID:** Validation happens in `get_run()` check at [src/reverse_api/cli.py:477]()
4. **Missing HAR File:** Special validation for `@docs` mode at [src/reverse_api/cli.py:450-462]() ensures HAR exists before proceeding

**Model Format Validation:**
When setting agent models via `/settings`, the system validates format:
- Browser-use: Must be `bu-llm` or `provider/model` at [src/reverse_api/cli.py:739-750]()
- Stagehand: Must be `openai/model` or `anthropic/model` at [src/reverse_api/cli.py:777-790]()

**Run ID Path Traversal Prevention:**
The `get_har_dir()` and `get_scripts_dir()` functions include comprehensive validation at [src/reverse_api/utils.py:416-507]():
- Regex validation: `r"^[a-zA-Z0-9_-]+$"`
- Length limit: 64 characters maximum
- Path resolution check: Ensures resolved path stays within base directory
- Prevents: `../`, null bytes, special characters

**Sources:** [src/reverse_api/utils.py:252-339](), [src/reverse_api/utils.py:416-507](), [src/reverse_api/cli.py:739-790]()

### Command Error Messages

**Invalid Command:**
When user enters unknown command, displays at [src/reverse_api/cli.py:412-413]():
```
Unknown command: /foo
Available commands: /settings, /history, /messages, /help, /exit
```

**/messages Without Run ID:**
When `/messages` is used without argument at [src/reverse_api/cli.py:409]():
```
usage: /messages <run_id>
```

**Engineer Mode Usage Help:**
When engineer mode receives empty input, displays usage guide at [src/reverse_api/cli.py:425-429]():
```
Usage: @id <run_id> [instructions]
       @docs (generate docs for latest run)
       @id <run_id> @docs [prompt]
       <run_id> (to switch context)
```

**Sources:** [src/reverse_api/cli.py:409-429]()

---

## Implementation Notes

### Stateful Mode Tracking

The mode state is tracked in a mutable container `mode_state` dict at [src/reverse_api/cli.py:188]() to enable closure-based updates from key bindings. The `Shift+Tab` key binding modifies this dict at [src/reverse_api/cli.py:194-199]().

**Sources:** [src/reverse_api/cli.py:188-199]()

### Dynamic Prompt Generation

The prompt indicator dynamically updates based on current mode using `get_prompt()` function at [src/reverse_api/cli.py:217-222](). The function is passed as a callable to `PromptSession` to enable live updates when mode changes.

**Sources:** [src/reverse_api/cli.py:217-239]()

### Session Manager Integration

The autocomplete system tightly integrates with `SessionManager` to provide:
- Recent run IDs (last 50) at [src/reverse_api/cli.py:168]()
- Run metadata (timestamp + prompt) at [src/reverse_api/cli.py:173-182]()
- Exception safety with empty list fallback at [src/reverse_api/cli.py:170-171]()

**Sources:** [src/reverse_api/cli.py:165-183]()

### Tag Parser Consistency

All tag parsers follow consistent patterns:
1. Return early for empty/None input
2. Use case-insensitive regex matching
3. Strip whitespace from cleaned prompt
4. Return tuple or dict with clear semantics

This consistency enables reliable composition in the CLI logic.

**Sources:** [src/reverse_api/utils.py:342-379]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/clean_build.sh](scripts/clean_build.sh)
- [src/reverse_api/__init__.py](src/reverse_api/__init__.py)
- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/browser.py](src/reverse_api/browser.py)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of the `reverse-api-engineer` system, describing its major components, how they interact, and the design patterns that enable its functionality. This page focuses on system-level organization and component relationships.

For detailed information on specific subsystems, see:
- [CLI System](#4.1) - command-line interface, REPL, and mode dispatch
- [Browser Automation Layer](#4.2) - browser session management and traffic capture
- [Reverse Engineering Pipeline](#4.3) - HAR analysis and code generation
- [Engineering System](#5) - engineer class hierarchy and implementations

**Sources:** [pyproject.toml:1-116](), [src/reverse_api/__init__.py:1-10](), [CHANGELOG.md:1-228]()

## System Overview

`reverse-api-engineer` is a tool for capturing browser traffic and generating API client code through AI-powered analysis. The system operates in five primary modes, each optimized for different workflows, and supports two SDK backends (Claude Agent SDK and OpenCode) for maximum flexibility.

The architecture follows a layered design:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Entry Layer** | User interaction and command dispatch | `cli.py`, Chrome Extension (beta), Claude Code Plugin |
| **Mode Layer** | Operational workflow coordination | Manual, Agent, Engineer, Collector, Auto modes |
| **Capture Layer** | Browser automation and traffic recording | `ManualBrowser`, `AgentBrowser`, MCP integration |
| **Analysis Layer** | HAR processing and code generation | `BaseEngineer`, `ClaudeEngineer`, `OpenCodeEngineer` |
| **Support Layer** | Configuration, pricing, sync, sessions | `ConfigManager`, `SessionManager`, `FileSyncWatcher` |

The system's modular design enables independent evolution of browser automation strategies, AI backends, and output formats while maintaining consistent user experience across all operational modes.

**Sources:** [src/reverse_api/cli.py:1-62](), [pyproject.toml:23-50]()

## Entry Points and Operational Flow

### CLI Entry Point and Mode Dispatch

```mermaid
graph TB
    EntryPoint["main()<br/>cli.py:344-351"]
    REPLLoop["repl_loop()<br/>cli.py:354-526"]
    PromptInteractive["prompt_interactive_options()<br/>cli.py:63-342"]
    
    ManualCapture["run_manual_capture()<br/>cli.py:1032-1110"]
    AgentCapture["run_agent_capture()<br/>cli.py:1113-1197"]
    EngineerRun["run_engineer()<br/>cli.py:1200-1372"]
    CollectorRun["run_collector()<br/>cli.py:1375-1452"]
    
    ManualBrowser["ManualBrowser<br/>browser.py:192-678"]
    AgentBrowser["AgentBrowser<br/>browser.py:792-1235"]
    
    ClaudeEng["ClaudeEngineer<br/>engineer.py"]
    OpenCodeEng["OpenCodeEngineer<br/>opencode_engineer.py"]
    ClaudeAutoEng["ClaudeAutoEngineer<br/>auto_engineer.py"]
    OpenCodeAutoEng["OpenCodeAutoEngineer<br/>auto_engineer.py"]
    
    CollectorAgent["CollectorAgent<br/>collector.py"]
    
    EntryPoint --> REPLLoop
    REPLLoop --> PromptInteractive
    
    PromptInteractive -->|"mode='manual'"| ManualCapture
    PromptInteractive -->|"mode='agent'"| AgentCapture
    PromptInteractive -->|"mode='engineer'"| EngineerRun
    PromptInteractive -->|"mode='collector'"| CollectorRun
    
    ManualCapture --> ManualBrowser
    AgentCapture --> AgentBrowser
    
    EngineerRun -->|"sdk='claude'"| ClaudeEng
    EngineerRun -->|"sdk='opencode'"| OpenCodeEng
    EngineerRun -->|"agent_provider='auto'"| ClaudeAutoEng
    EngineerRun -->|"sdk='opencode', agent='auto'"| OpenCodeAutoEng
    
    CollectorRun --> CollectorAgent
    
    ManualBrowser -->|"HAR path"| EngineerRun
    AgentBrowser -->|"HAR path"| EngineerRun
```

**Entry Point Flow**

The system's entry point is the `main()` function decorated with `@click.group` that invokes `repl_loop()` when no subcommand is provided. The REPL implements a persistent interactive session with mode cycling via Shift+Tab, command autocompletion, and history.

Mode selection occurs in `prompt_interactive_options()`, which returns a dictionary specifying the operational mode and required parameters. The REPL dispatches to mode-specific handlers:

| Mode | Handler Function | Primary Action |
|------|-----------------|----------------|
| `manual` | `run_manual_capture()` | Launch `ManualBrowser`, optionally run engineer |
| `agent` | `run_agent_capture()` | Launch `AgentBrowser`, capture HAR |
| `engineer` | `run_engineer()` | Dispatch to SDK-specific engineer class |
| `collector` | `run_collector()` | Launch `CollectorAgent` for data extraction |

**Sources:** [src/reverse_api/cli.py:344-526](), [src/reverse_api/browser.py:192-1235]()

## Core Component Architecture

### Component Interaction Map

```mermaid
graph TB
    subgraph "CLI Layer"
        CLI["cli.py<br/>main(), repl_loop()"]
        ConfigMgr["ConfigManager<br/>config.py:14-123"]
        SessionMgr["SessionManager<br/>session.py:8-147"]
    end
    
    subgraph "Browser Layer"
        ManualBrowser["ManualBrowser<br/>browser.py:192-678"]
        AgentBrowser["AgentBrowser<br/>browser.py:792-1235"]
        ActionRecorder["ActionRecorder<br/>action_recorder.py:8-60"]
    end
    
    subgraph "Engineer Hierarchy"
        BaseEng["BaseEngineer<br/>base_engineer.py:13-429"]
        ClaudeEng["ClaudeEngineer<br/>engineer.py"]
        OpenCodeEng["OpenCodeEngineer<br/>opencode_engineer.py"]
        ClaudeAutoEng["ClaudeAutoEngineer<br/>auto_engineer.py"]
        OpenCodeAutoEng["OpenCodeAutoEngineer<br/>auto_engineer.py"]
    end
    
    subgraph "Support Systems"
        FileSyncWatcher["FileSyncWatcher<br/>sync.py:150-254"]
        PricingCalc["calculate_cost()<br/>pricing.py:203-244"]
        MessageStore["MessageStore<br/>messages.py:8-116"]
        ClaudeUI["ClaudeUI<br/>tui.py"]
    end
    
    subgraph "External Services"
        Playwright["Playwright API"]
        ClaudeSDK["Claude Agent SDK"]
        OpenCodeAPI["OpenCode Server<br/>localhost:4096"]
        MCPServer["MCP Server<br/>rae-playwright-mcp"]
    end
    
    CLI --> ConfigMgr
    CLI --> SessionMgr
    CLI --> ManualBrowser
    CLI --> AgentBrowser
    CLI --> BaseEng
    
    ManualBrowser --> ActionRecorder
    ManualBrowser --> Playwright
    AgentBrowser --> Playwright
    
    BaseEng --> ClaudeEng
    BaseEng --> OpenCodeEng
    BaseEng --> ClaudeAutoEng
    BaseEng --> OpenCodeAutoEng
    
    BaseEng --> FileSyncWatcher
    BaseEng --> MessageStore
    BaseEng --> ClaudeUI
    
    ClaudeEng --> ClaudeSDK
    ClaudeEng --> PricingCalc
    OpenCodeEng --> OpenCodeAPI
    OpenCodeEng --> PricingCalc
    
    ClaudeAutoEng --> MCPServer
    OpenCodeAutoEng --> MCPServer
    
    FileSyncWatcher --> ConfigMgr
    SessionMgr --> PricingCalc
```

**Sources:** [src/reverse_api/cli.py:1-62](), [src/reverse_api/browser.py:192-1235](), [src/reverse_api/base_engineer.py:13-429]()

## Operational Modes

The system implements five operational modes, each with distinct workflows and output types:

### Mode Comparison Table

| Mode | Browser Automation | AI Analysis | Primary Output | Use Case |
|------|-------------------|-------------|----------------|----------|
| **Manual** | User-driven Playwright session | Optional post-capture | HAR + API client | Explore complex flows manually |
| **Agent** | AI-driven (browser-use/Stagehand) | Optional post-capture | HAR + API client | Automate simple navigation |
| **Engineer** | None (uses existing HAR) | Required | API client or OpenAPI spec | Refine existing captures |
| **Collector** | None (uses WebFetch/WebSearch) | Required | Structured data (JSON/CSV) | Extract website data |
| **Auto** | AI-driven via MCP | Real-time integrated | API client with tests | One-shot automation + RE |

### Manual Mode Workflow

Manual mode provides maximum control through a Playwright-automated browser session that the user directly interacts with. The system supports two browser launch strategies:

1. **Real Chrome Mode** (`use_real_chrome=True`): Launches user's actual Chrome browser with temporary profile copy for maximum stealth
2. **Stealth Chromium Mode** (`use_real_chrome=False`): Launches Playwright's Chromium with extensive bot detection evasions

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant ManualBrowser
    participant Playwright
    participant HARFile["recording.har"]
    
    User->>CLI: Prompt + URL
    CLI->>ManualBrowser: new(run_id, prompt)
    ManualBrowser->>Playwright: launch(headless=False)
    ManualBrowser->>Playwright: new_context(record_har_path)
    
    Note over User,Playwright: User interacts with browser
    
    Playwright->>HARFile: Record all network traffic
    
    User->>Playwright: Close browser window
    Playwright->>HARFile: Finalize HAR
    ManualBrowser->>CLI: Return HAR path
    
    alt reverse_engineer=True
        CLI->>Engineer: analyze_and_generate(HAR)
        Engineer->>User: API client code
    else @record-only tag
        CLI->>User: Display run_id
    end
```

The browser session records all network traffic to a HAR file at `~/.reverse-api/runs/{run_id}/har/recording.har`. Optional action recording captures user interactions (clicks, fills, keypresses) for Playwright script generation via the `@codegen` tag.

**Sources:** [src/reverse_api/cli.py:1032-1110](), [src/reverse_api/browser.py:192-678]()

### Agent Mode Workflow

Agent mode delegates browser control to autonomous AI agents. The system supports three agent providers:

| Provider | Configuration | Model Support | HAR Capture Method |
|----------|--------------|---------------|-------------------|
| **browser-use** | `agent_provider: "browser-use"` | bu-llm, OpenAI, Google | Built-in via `BrowserUse.result()` |
| **Stagehand** | `agent_provider: "stagehand"` | OpenAI CUA, Anthropic CUA | `route_from_har()` API |
| **Auto** | `agent_provider: "auto"` | Claude, OpenCode models | MCP server HAR finalization |

**Sources:** [src/reverse_api/cli.py:1113-1197](), [src/reverse_api/browser.py:792-1235]()

### Engineer Mode Workflow

Engineer mode reprocesses existing HAR files without browser automation. It supports two output modes:

- **Client Mode** (default): Generate API client code in Python/JavaScript/TypeScript
- **Docs Mode** (`@docs` tag): Generate OpenAPI 3.0 specification

The mode uses a tag-based context system:

```
@id <run_id>                    # Switch to run context, additive instructions
@id <run_id> <prompt>          # Fresh session with new prompt
@docs                          # Generate docs for latest run
@id <run_id> @docs            # Generate docs for specific run
```

**Sources:** [src/reverse_api/cli.py:419-492](), [src/reverse_api/base_engineer.py:304-424]()

### Auto Mode Workflow

Auto mode integrates browser automation and reverse engineering into a single AI-driven session using the Model Context Protocol (MCP). The workflow consists of four phases:

1. **Browse Phase**: AI controls browser via MCP tools (`navigate()`, `click()`, `fill()`)
2. **Monitor Phase**: AI checks network activity via `check_network_logs()` tool
3. **Capture Phase**: AI closes browser, triggering HAR finalization
4. **Reverse Engineer Phase**: AI reads HAR and generates API client with tests

This mode requires the `rae-playwright-mcp` server running and configured in the engineer's MCP settings.

**Sources:** [src/reverse_api/auto_engineer.py:1-300]() (referenced in diagram)

## Engineer Class Hierarchy

### Inheritance Structure

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>base_engineer.py:13-429"]
    
    ClaudeBase["ClaudeEngineer<br/>SDK: Claude Agent SDK<br/>Tools: Read, Write, Bash, AskUserQuestion"]
    OpenCodeBase["OpenCodeEngineer<br/>SDK: OpenCode HTTP/SSE<br/>Auto-permission approval"]
    
    ClaudeStd["ClaudeEngineer<br/>Standard mode<br/>File operations + testing"]
    OpenCodeStd["OpenCodeEngineer<br/>Standard mode<br/>Event streaming"]
    
    ClaudeAuto["ClaudeAutoEngineer<br/>Auto mode<br/>MCP via SDK options"]
    OpenCodeAuto["OpenCodeAutoEngineer<br/>Auto mode<br/>MCP via HTTP registration"]
    
    BaseEngineer --> ClaudeBase
    BaseEngineer --> OpenCodeBase
    
    ClaudeBase --> ClaudeStd
    ClaudeBase --> ClaudeAuto
    
    OpenCodeBase --> OpenCodeStd
    OpenCodeBase --> OpenCodeAuto
```

**BaseEngineer Responsibilities** ([base_engineer.py:13-429]()):

- File path management: `scripts_dir`, `har_path`, `local_scripts_dir`
- Real-time file sync: `start_sync()`, `stop_sync()`, `FileSyncWatcher` integration
- Message persistence: `MessageStore` for conversation history
- Prompt construction: `_build_analysis_prompt()` with mode-specific instructions
- Output formatting: language-specific templates for Python/JS/TS clients
- UI abstraction: `ClaudeUI` for terminal feedback

**SDK-Specific Bases**:

- **ClaudeEngineer Base**: Integrates with Claude Agent SDK, implements file tools (Read, Write, Bash) and custom `AskUserQuestion` tool
- **OpenCodeEngineer Base**: HTTP client for OpenCode server at `localhost:4096`, handles SSE event streaming and permission auto-approval

**Mode-Specific Implementations**:

- **Standard Mode** (`ClaudeEngineer`, `OpenCodeEngineer`): Analyze HAR, generate code, test up to 5 iterations
- **Auto Mode** (`ClaudeAutoEngineer`, `OpenCodeAutoEngineer`): Coordinate with MCP server for integrated browser control + RE

**Sources:** [src/reverse_api/base_engineer.py:13-429]()

## Support Infrastructure

### Configuration Management

The system uses layered configuration with runtime and static components:

| File | Purpose | Managed By |
|------|---------|-----------|
| `pyproject.toml` | Package metadata, dependencies, build config | Static (version control) |
| `config.json` | User preferences (models, SDK, output language) | `ConfigManager` |
| `history.json` | Session records, cost tracking | `SessionManager` |
| `uv.lock` | Exact dependency versions with SHA256 hashes | `uv` package manager |

**Configuration Keys** ([config.py:14-123]()):

```python
{
    "sdk": "claude" | "opencode",
    "claude_code_model": "claude-sonnet-4-5",
    "opencode_provider": "anthropic",
    "opencode_model": "claude-opus-4-5",
    "agent_provider": "browser-use" | "stagehand" | "auto",
    "browser_use_model": "bu-llm",
    "stagehand_model": "openai/computer-use-preview-2025-03-11",
    "output_language": "python" | "javascript" | "typescript",
    "output_dir": str | None,
    "real_time_sync": bool
}
```

**Sources:** [src/reverse_api/config.py:14-123](), [pyproject.toml:1-116]()

### Pricing System

The pricing module implements a 3-tier fallback for cost calculation ([pricing.py:1-245]()):

1. **Local `MODEL_PRICING` dictionary**: Hardcoded rates for common models (Claude, Gemini series)
2. **LiteLLM integration**: Optional fallback covering 100+ models via `litellm` package
3. **Default fallback**: Claude Sonnet 4.5 pricing if model not found

Cost calculation accounts for:
- Input tokens (`input`)
- Output tokens (`output`)
- Cache creation tokens (`cache_creation`)
- Cache read tokens (`cache_read`)
- Reasoning tokens (`reasoning`) for extended thinking models

**Pricing Structure**:

```python
# Prices in USD per million tokens
{
    "claude-sonnet-4-5": {
        "input": 3.00,
        "output": 15.00,
        "cache_creation": 3.75,
        "cache_read": 0.30,
        "reasoning": 15.00
    }
}
```

**Sources:** [src/reverse_api/pricing.py:1-245]()

### File Synchronization

`FileSyncWatcher` ([sync.py:150-254]()) provides real-time mirroring of engineer output to a local directory. Key features:

- **Debouncing**: 500ms default delay to batch rapid file changes
- **Temporary file filtering**: Ignores `.tmp`, `__pycache__`, `.swp` files
- **Non-destructive sync**: Uses `get_available_directory()` to append timestamps rather than overwriting existing directories
- **Final sync guarantee**: Performs comprehensive sync on `stop()` to catch any missed events

The sync system runs in a background thread and provides status reporting:

```python
{
    "active": bool,
    "last_sync": "Xs ago" | "never",
    "file_count": int
}
```

**Sources:** [src/reverse_api/sync.py:1-279](), [src/reverse_api/base_engineer.py:54-104]()

### Session Management

`SessionManager` ([session.py:8-147]()) persists run metadata to `~/.reverse-api/history.json`:

```python
{
    "run_id": str,
    "timestamp": str,
    "prompt": str,
    "mode": "manual" | "agent" | "engineer" | "collector",
    "model": str,
    "sdk": str,
    "paths": {
        "har_dir": str,
        "scripts_dir": str
    },
    "usage": {
        "input_tokens": int,
        "output_tokens": int,
        "cache_creation_tokens": int,
        "cache_read_tokens": int,
        "reasoning_tokens": int,
        "estimated_cost_usd": float
    }
}
```

The `/history` command displays recent runs with cost summaries, and `/messages <run_id>` shows conversation history for iterative engineering sessions.

**Sources:** [src/reverse_api/session.py:8-147](), [src/reverse_api/cli.py:835-902]()

## Data Flow Patterns

### HAR-Centric Architecture

All operational modes converge on the HAR (HTTP Archive) format as the canonical representation of captured traffic. This design enables clean separation between capture and analysis:

```mermaid
graph LR
    subgraph "Capture Sources"
        ManualBrowser["ManualBrowser<br/>Playwright context HAR"]
        AgentBrowser["AgentBrowser<br/>Provider-specific capture"]
        ChromeExt["Chrome Extension<br/>HarCaptureManager (beta)"]
        MCPServer["MCP Server<br/>HAR on browser close"]
    end
    
    HARFile["recording.har<br/>~/.reverse-api/runs/{run_id}/har/"]
    
    subgraph "Analysis Consumers"
        ClaudeEng["ClaudeEngineer<br/>Read HAR + generate code"]
        OpenCodeEng["OpenCodeEngineer<br/>Read HAR + generate code"]
        ClaudeAuto["ClaudeAutoEngineer<br/>Integrated capture + analysis"]
        OpenCodeAuto["OpenCodeAutoEngineer<br/>Integrated capture + analysis"]
    end
    
    ManualBrowser --> HARFile
    AgentBrowser --> HARFile
    ChromeExt --> HARFile
    MCPServer --> HARFile
    
    HARFile --> ClaudeEng
    HARFile --> OpenCodeEng
    HARFile --> ClaudeAuto
    HARFile --> OpenCodeAuto
```

**HAR File Location Pattern**:
- Base: `~/.reverse-api/runs/{run_id}/har/`
- HAR: `recording.har`
- Metadata: `metadata.json`
- Actions (if enabled): `actions.json`

**Sources:** [src/reverse_api/browser.py:192-678](), [src/reverse_api/utils.py:1-400]()

### Output Generation Patterns

The system produces multiple output types based on mode and tags:

| Output Type | Location | Trigger | Generator |
|------------|----------|---------|-----------|
| API Client | `scripts/{run_id}/api_client.{py,js,ts}` | Default RE mode | Engineer classes |
| README | `scripts/{run_id}/README.md` | Default RE mode | Engineer classes |
| OpenAPI Spec | `docs/{run_id}/openapi.json` | `@docs` tag | Engineer classes |
| Playwright Script | `scripts/{run_id}/automation.py` | `@codegen` tag | `PlaywrightCodeGenerator` |
| Collected Data | `scripts/{run_id}/items.jsonl` | Collector mode | `CollectorAgent` |
| CSV Export | `scripts/{run_id}/items.csv` | Collector mode | `CollectorAgent` |

All outputs are mirrored to the current working directory via `FileSyncWatcher` if `real_time_sync` is enabled.

**Sources:** [src/reverse_api/base_engineer.py:106-127](), [src/reverse_api/playwright_codegen.py:1-200]()

## Extensibility Points

### Adding New Operational Modes

New modes can be added by:

1. Define mode in `MODES` list ([cli.py:54]())
2. Add mode description to `MODE_DESCRIPTIONS` ([cli.py:55-60]())
3. Implement mode handler function (e.g., `run_new_mode()`)
4. Add mode detection in `prompt_interactive_options()` ([cli.py:63-342]())
5. Add dispatch case in `repl_loop()` ([cli.py:374-526]())

### Adding New SDK Backends

New SDKs can be integrated by:

1. Create SDK-specific engineer subclass extending `BaseEngineer`
2. Implement `analyze_and_generate()` method
3. Add SDK choice in settings menu ([cli.py:604-624]())
4. Update engineer dispatch in `run_engineer()` ([cli.py:1200-1372]())

### Adding New Agent Providers

New agent providers require:

1. Integration in `AgentBrowser` class ([browser.py:792-1235]())
2. Model parsing logic in `parse_agent_model()` ([browser.py:680-732]())
3. API key validation in `validate_api_key()` ([browser.py:767-790]())
4. HAR extraction from provider-specific result format

**Sources:** [src/reverse_api/cli.py:54-526](), [src/reverse_api/browser.py:680-1235]()

## Dependency Management

The project uses `uv` for dependency management with optional extras for modular feature installation:

```toml
dependencies = [
    "playwright>=1.40.0",
    "claude-agent-sdk>=0.1.0",
    "click>=8.1.0",
    "rich>=13.0.0",
    # ... core dependencies
]

[project.optional-dependencies]
agent = ["stagehand"]  # browser-use installed from git
pricing = ["litellm>=1.0.0"]
collector = ["markdownify>=0.12.0", "beautifulsoup4>=4.12.0"]
```

The lock file ([uv.lock]()) ensures reproducible builds with SHA256 verification of all transitive dependencies.

**Sources:** [pyproject.toml:23-50](), [RELEASING.md:1-50]()

---

# Page: CLI System

# CLI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/utils.py](src/reverse_api/utils.py)

</details>



## Purpose and Scope

The CLI System is the primary user interface for `reverse-api-engineer`, providing an interactive REPL-based command line interface for all operational modes. This document covers the CLI architecture, REPL loop mechanics, mode selection, command dispatch, and tag parsing logic. For information about the individual operational modes that the CLI dispatches to (Manual, Agent, Engineer, Collector, Auto), see sections [3.1](#3.1) through [3.5](#3.5). For browser automation details, see [4.2](#4.2). For reverse engineering pipeline details, see [4.3](#4.3).

**Sources:** [src/reverse_api/cli.py:1-1721]()

---

## Architecture Overview

The CLI system follows a dispatcher pattern where user input is parsed, classified, and routed to appropriate handlers. The system maintains a single REPL loop that cycles between operational modes and processes both natural language prompts and special commands.

### CLI Component Hierarchy

```mermaid
graph TB
    Entry["main()<br/>cli.py:344-351"]
    REPL["repl_loop()<br/>cli.py:354-526"]
    Prompt["prompt_interactive_options()<br/>cli.py:63-341"]
    
    subgraph "Command Handlers"
        Settings["handle_settings()<br/>cli.py:528-833"]
        History["handle_history()<br/>cli.py:835-902"]
        Messages["handle_messages()<br/>cli.py:1077-1134"]
        Help["handle_help()<br/>cli.py:1025-1075"]
    end
    
    subgraph "Mode Dispatchers"
        ManualRun["run_manual_capture()<br/>cli.py:1157-1227"]
        AgentRun["run_agent_capture()<br/>cli.py:1229-1366"]
        EngineerRun["run_engineer()<br/>cli.py:1562-1678"]
        CollectorRun["run_collector()<br/>cli.py:1368-1415"]
        AutoRun["run_auto_capture()<br/>cli.py:1417-1506"]
    end
    
    subgraph "External Integrations"
        ConfigMgr["ConfigManager<br/>config_manager"]
        SessionMgr["SessionManager<br/>session_manager"]
        Browser["ManualBrowser<br/>AgentBrowser"]
        Engineer["run_reverse_engineering()"]
        Collector["Collector class"]
    end
    
    Entry --> REPL
    REPL --> Prompt
    Prompt --> REPL
    
    REPL --> Settings
    REPL --> History
    REPL --> Messages
    REPL --> Help
    
    REPL --> ManualRun
    REPL --> AgentRun
    REPL --> EngineerRun
    REPL --> CollectorRun
    REPL --> AutoRun
    
    ManualRun --> Browser
    ManualRun --> Engineer
    AgentRun --> Browser
    AgentRun --> Engineer
    EngineerRun --> Engineer
    CollectorRun --> Collector
    AutoRun --> Engineer
    
    Settings --> ConfigMgr
    History --> SessionMgr
    Messages --> SessionMgr
    ManualRun --> SessionMgr
    AgentRun --> SessionMgr
    EngineerRun --> SessionMgr
    CollectorRun --> SessionMgr
    AutoRun --> SessionMgr
```

The CLI initializes two global manager instances at module level: `config_manager` and `session_manager` ([cli.py:50-51]()). These provide persistent state across REPL iterations.

**Sources:** [src/reverse_api/cli.py:1-52](), [src/reverse_api/cli.py:344-526]()

---

## Entry Point and Initialization

The CLI uses Click's group command pattern with `invoke_without_command` to support both interactive and command-line modes.

### Main Entry Point

The `main()` function is the Click entry point decorated with `@click.group(invoke_without_command=True)`:

```mermaid
graph LR
    CLI["$ reverse-api-engineer"]
    Main["main()<br/>cli.py:344-351"]
    SetProc["setproctitle.setproctitle()"]
    REPL["repl_loop()"]
    
    CLI --> Main
    Main --> SetProc
    Main --> REPL
```

**Key initialization steps:**

1. **Process title:** Sets the process title to `"reverse-api-engineer"` using `setproctitle` ([cli.py:349]())
2. **Subcommand check:** If no subcommand is invoked (`ctx.invoked_subcommand is None`), enters interactive mode ([cli.py:350-351]())
3. **REPL entry:** Calls `repl_loop()` to start the interactive session

### Banner and Initial Display

The REPL loop displays a banner with current SDK and model configuration:

| Display Element | Code Location | Purpose |
|----------------|---------------|---------|
| Banner | [cli.py:363]() | Shows app title and version |
| SDK/Model Info | [cli.py:357-361]() | Displays active SDK (claude/opencode) and model |
| Mode Instructions | [cli.py:364]() | Explains Shift+Tab for mode cycling |
| Footer | [cli.py:365]() | Shows available commands |
| Update Check | [cli.py:368-370]() | Checks PyPI for newer versions |

**Sources:** [src/reverse_api/cli.py:344-371](), [src/reverse_api/utils.py:14-31]()

---

## REPL Loop Mechanics

The `repl_loop()` function implements an infinite loop that processes user input until exit. The loop maintains state between iterations through the `current_mode` variable.

### REPL Loop Flow

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> DisplayBanner
    DisplayBanner --> CheckUpdates
    CheckUpdates --> PromptUser
    
    PromptUser --> ParseInput
    ParseInput --> IsCommand{Command?}
    
    IsCommand --> SlashCommand: Yes (/)
    IsCommand --> ModeDispatch: No
    
    SlashCommand --> HandleSettings: /settings
    SlashCommand --> HandleHistory: /history
    SlashCommand --> HandleMessages: /messages
    SlashCommand --> HandleHelp: /help
    SlashCommand --> Exit: /exit
    SlashCommand --> PromptUser: continue
    
    HandleSettings --> PromptUser
    HandleHistory --> PromptUser
    HandleMessages --> PromptUser
    HandleHelp --> PromptUser
    
    ModeDispatch --> RunManual: manual
    ModeDispatch --> RunEngineer: engineer
    ModeDispatch --> RunAgent: agent
    ModeDispatch --> RunCollector: collector
    
    RunManual --> UpdateSession
    RunEngineer --> UpdateSession
    RunAgent --> UpdateSession
    RunCollector --> UpdateSession
    
    UpdateSession --> PromptUser
    Exit --> [*]
```

### Core Loop Implementation

The REPL loop structure at [cli.py:374-526]():

```python
# Simplified structure from cli.py:374-526
while True:
    try:
        # 1. Get user input and parse mode/command
        options = prompt_interactive_options(current_mode=current_mode)
        current_mode = options.get("mode", "manual")
        
        # 2. Handle slash commands
        if "command" in options:
            if cmd == "/exit" or cmd == "/quit":
                return
            elif cmd == "/settings":
                handle_settings(mode_color)
            # ... other commands
            continue
        
        # 3. Dispatch to mode handler
        mode = options.get("mode", "manual")
        if mode == "engineer":
            run_engineer(...)
        elif mode == "agent":
            run_agent_capture(...)
        elif mode == "collector":
            run_collector(...)
        else:  # manual
            run_manual_capture(...)
            
    except (click.Abort, KeyboardInterrupt):
        console.print("\n [dim]terminated[/dim]")
        return
```

**Sources:** [src/reverse_api/cli.py:354-526]()

---

## Interactive Input System

The `prompt_interactive_options()` function is the heart of the CLI's input handling, providing autocompletion, mode cycling, and tag parsing.

### Prompt Session Architecture

```mermaid
graph TB
    PromptFunc["prompt_interactive_options()<br/>cli.py:63-341"]
    
    subgraph "Prompt Toolkit Components"
        Session["PromptSession<br/>cli.py:232-239"]
        Completer["EnhancedCompleter<br/>cli.py:86-183"]
        KeyBindings["KeyBindings<br/>cli.py:191-215"]
        Style["PtStyle<br/>cli.py:225-229"]
    end
    
    subgraph "Completion Logic"
        SlashCmd["Slash Commands<br/>cli.py:93-109"]
        RunID["Run ID Completion<br/>cli.py:96-104"]
        TagComp["Tag Completion<br/>cli.py:111-154"]
    end
    
    subgraph "Key Handlers"
        ShiftTab["Shift+Tab: cycle_mode()<br/>cli.py:193-199"]
        RightArrow["Right Arrow: accept_completion()<br/>cli.py:201-215"]
    end
    
    PromptFunc --> Session
    Session --> Completer
    Session --> KeyBindings
    Session --> Style
    
    Completer --> SlashCmd
    Completer --> RunID
    Completer --> TagComp
    
    KeyBindings --> ShiftTab
    KeyBindings --> RightArrow
```

### Mode State Management

The function uses a mutable dictionary `mode_state` to track the current mode across key binding handlers:

```python
# From cli.py:188
mode_state = {"mode": current_mode, "mode_index": MODES.index(current_mode)}
```

**Mode definitions** ([cli.py:54-60]()):

| Mode | Index | Description |
|------|-------|-------------|
| `manual` | 0 | Full pipeline: browser + RE |
| `engineer` | 1 | Reverse engineer only |
| `agent` | 2 | Autonomous agent + capture |
| `collector` | 3 | AI-powered data collection |

### Enhanced Completer

The `EnhancedCompleter` class ([cli.py:86-183]()) provides context-aware autocompletion:

**Completion categories:**

1. **Slash commands** ([cli.py:93-109]()): `/settings`, `/history`, `/messages`, `/help`, `/exit`
2. **Run ID completion** ([cli.py:96-104](), [cli.py:137-145]()): Autocompletes from session history
3. **Tag completion** ([cli.py:111-154]()): Mode-specific tags like `@record-only`, `@codegen`, `@id`, `@docs`

**Run ID metadata** ([cli.py:173-183]()): Shows timestamp and prompt snippet alongside run IDs

### Key Bindings

| Key | Handler | Action |
|-----|---------|--------|
| `Shift+Tab` | `cycle_mode()` [cli.py:193-199]() | Cycles to next mode, invalidates prompt |
| `Right Arrow` | `accept_completion()` [cli.py:201-215]() | Accepts current autocomplete suggestion |

**Sources:** [src/reverse_api/cli.py:63-341](), [src/reverse_api/cli.py:86-183]()

---

## Mode-Specific Input Processing

After the prompt session returns, `prompt_interactive_options()` processes input based on the current mode.

### Input Processing Flow

```mermaid
graph TB
    Input["User Input"]
    
    CheckEmpty{Empty?}
    CheckSlash{Starts with /?}
    CheckHelp{@help?}
    
    ReturnCmd["Return {command: cmd}"]
    
    Engineer{Mode:<br/>engineer?}
    Agent{Mode:<br/>agent?}
    Collector{Mode:<br/>collector?}
    Manual["Mode:<br/>manual"]
    
    EngDict["Return {mode, run_id, model}"]
    AgentDict["Prompt for URL<br/>Return {mode, prompt, url, model}"]
    CollDict["Return {mode, prompt, model}"]
    ManDict["Prompt for URL<br/>Return {mode, prompt, url,<br/>reverse_engineer, model}"]
    
    Input --> CheckEmpty
    CheckEmpty -->|Yes| ReturnCmd
    CheckEmpty -->|No| CheckSlash
    
    CheckSlash -->|Yes| ReturnCmd
    CheckSlash -->|No| CheckHelp
    
    CheckHelp -->|Yes| ReturnCmd
    CheckHelp -->|No| Engineer
    
    Engineer -->|Yes| EngDict
    Engineer -->|No| Agent
    Agent -->|Yes| AgentDict
    Agent -->|No| Collector
    Collector -->|Yes| CollDict
    Collector -->|No| Manual
    Manual --> ManDict
```

### Engineer Mode Processing

For engineer mode, the input is treated as a run ID ([cli.py:260-265]()):

```python
# Engineer mode: prompt is the run_id
if result_mode == "engineer":
    return {
        "mode": result_mode,
        "run_id": prompt,  # The input IS the run_id
        "model": model or config_manager.get("claude_code_model", "claude-sonnet-4-5"),
    }
```

### Agent Mode Processing

Agent mode prompts for a URL and disables automatic reverse engineering ([cli.py:268-296]()):

- Uses `questionary.text()` to prompt for URL
- Sets `reverse_engineer: False` (agent mode doesn't auto-RE)
- Model defaults to `claude_code_model` from config

### Collector Mode Processing

Collector mode only needs prompt and model ([cli.py:299-307]()):

- No URL needed
- Model defaults to `collector_model` from config
- Returns simple dictionary with mode, prompt, and model

### Manual Mode Processing

Manual mode is the default path, prompting for URL and setting defaults ([cli.py:310-341]()):

- Prompts for optional URL
- `reverse_engineer` defaults to `True`
- Model defaults to `claude_code_model` from config

**Sources:** [src/reverse_api/cli.py:243-341]()

---

## Tag Parsing System

The CLI implements a tag-based syntax for modifying command behavior. Tags are parsed from user input before mode dispatch.

### Tag Types and Functions

```mermaid
graph LR
    subgraph "Manual/Agent Mode Tags"
        RecordOnly["@record-only<br/>parse_record_only_tag()"]
        Codegen["@codegen<br/>parse_codegen_tag()"]
    end
    
    subgraph "Engineer Mode Tags"
        IdTag["@id &lt;run_id&gt;<br/>parse_engineer_prompt()"]
        Fresh["@id &lt;run_id&gt; --fresh<br/>parse_engineer_prompt()"]
        Docs["@docs<br/>parse_engineer_prompt()"]
        IdDocs["@id &lt;run_id&gt; @docs<br/>parse_engineer_prompt()"]
    end
    
    subgraph "Tag Effects"
        SkipRE["Skip reverse engineering"]
        GenPW["Generate Playwright script"]
        SwitchCtx["Switch context to run_id"]
        FreshStart["Ignore previous scripts"]
        DocsMode["Generate OpenAPI docs"]
    end
    
    RecordOnly --> SkipRE
    Codegen --> GenPW
    IdTag --> SwitchCtx
    Fresh --> FreshStart
    Docs --> DocsMode
    IdDocs --> SwitchCtx
    IdDocs --> DocsMode
```

### @record-only Tag

**Implementation:** [utils.py:342-361]()

```python
# Pattern matching from utils.py:357-360
pattern = r"@record-only\s*"
if re.search(pattern, prompt, re.IGNORECASE):
    cleaned = re.sub(pattern, "", prompt, flags=re.IGNORECASE).strip()
    return cleaned, True
```

**Usage in CLI:** [cli.py:1176-1182]()

When detected, sets `reverse_engineer = False` to skip the engineering phase.

### @codegen Tag

**Implementation:** [utils.py:364-379]()

Similar to `@record-only`, but triggers Playwright script generation instead.

**Usage in CLI:** [cli.py:1177-1182](), [cli.py:1219-1222]()

Calls `run_playwright_codegen()` to generate automation scripts from recorded actions.

### @id Tag (Engineer Mode)

**Implementation:** [utils.py:252-339]()

The engineer mode tag parser handles complex syntax:

**Supported patterns:**

| Syntax | Example | Effect |
|--------|---------|--------|
| `@id <run_id>` | `@id abc123` | Switch to run context |
| `@id <run_id> <prompt>` | `@id abc123 improve error handling` | Run engineer with instructions |
| `@id <run_id> --fresh <prompt>` | `@id abc123 --fresh restart analysis` | Start fresh, ignore previous scripts |
| `@docs` | `@docs` | Generate docs for latest run |
| `@id <run_id> @docs` | `@id abc123 @docs` | Generate docs for specific run |

**Parser regex:** [utils.py:305]()

```python
pattern = r"@id\s+([a-zA-Z0-9-_]+)(?:\s+(--fresh))?(?:\s+(@docs))?(?:\s+(.*))?"
```

**Return structure:** [utils.py:309-320]()

```python
return {
    "run_id": run_id,
    "fresh": bool(match.group(2)),
    "docs": bool(match.group(3)),
    "prompt": remaining_prompt,
    "is_tag_command": True,
    "error": None,
}
```

### Tag Processing in REPL

The REPL handles engineer mode tag parsing at [cli.py:419-491]():

1. Call `parse_engineer_prompt(raw_input, session_manager)` to parse tags
2. Extract `target_run_id`, `is_fresh`, `is_docs`, `user_text`
3. Validate HAR file existence for docs mode
4. Construct `main_prompt` or `add_instr` based on fresh flag
5. Call `run_engineer()` with parsed parameters

**Sources:** [src/reverse_api/utils.py:252-379](), [src/reverse_api/cli.py:419-491](), [src/reverse_api/cli.py:1176-1227]()

---

## Slash Command System

Slash commands provide utility functions accessible from any mode. Commands are processed before mode dispatch in the REPL loop.

### Command Dispatch Table

```mermaid
graph LR
    Input["/command"]
    
    Check{Command Type}
    
    Settings["/settings<br/>handle_settings()"]
    History["/history<br/>handle_history()"]
    Messages["/messages &lt;run_id&gt;<br/>handle_messages()"]
    Help["/help<br/>handle_help()"]
    Exit["/exit or /quit<br/>return"]
    Empty["/empty<br/>continue"]
    Unknown["Unknown<br/>Show error"]
    
    Input --> Check
    Check --> Settings
    Check --> History
    Check --> Messages
    Check --> Help
    Check --> Exit
    Check --> Empty
    Check --> Unknown
```

**Command dispatch logic:** [cli.py:381-414]()

### /settings Command

**Handler:** `handle_settings()` [cli.py:528-833]()

Displays current configuration and provides interactive menu for updates:

**Configuration table display:**

- Reads all config values from `config_manager.config`
- Sorts alphabetically and displays in Rich table
- Shows `"default"` for `None` values

**Settings menu:**

| Setting | Config Key | Type | Handler Location |
|---------|-----------|------|------------------|
| Agent Provider | `agent_provider` | Select | [cli.py:648-669]() |
| Browser-Use Model | `browser_use_model` | Text | [cli.py:715-750]() |
| Claude Code Model | `claude_code_model` | Select | [cli.py:584-601]() |
| OpenCode Model | `opencode_model` | Text | [cli.py:693-713]() |
| OpenCode Provider | `opencode_provider` | Text | [cli.py:671-691]() |
| Output Directory | `output_dir` | Text | [cli.py:816-832]() |
| Output Language | `output_language` | Select | [cli.py:625-646]() |
| Real-time Sync | `real_time_sync` | Boolean | [cli.py:792-814]() |
| SDK | `sdk` | Select | [cli.py:603-623]() |
| Stagehand Model | `stagehand_model` | Text | [cli.py:752-790]() |

**Model validation:**

For `browser_use_model` and `stagehand_model`, the CLI validates input using `parse_agent_model()` ([cli.py:739-750](), [cli.py:777-790]()).

### /history Command

**Handler:** `handle_history()` [cli.py:835-902]()

Displays recent runs with interactive selection:

1. **Fetch history:** `session_manager.get_history(limit=15)` ([cli.py:837]())
2. **Format choices:** Show run_id, prompt snippet, and cost ([cli.py:843-847]())
3. **On selection:** Display detailed run information in table format
4. **Re-engineer option:** Prompt to re-run engineering on selected run ([cli.py:897-899]())

**Run details displayed:**

- Run ID, timestamp, prompt, model, mode
- Cost (formatted as `$X.XXXX`)
- Token counts (input/output)

### /messages Command

**Handler:** `handle_messages()` [cli.py:1077-1134]()

Displays message logs from a specific run using `MessageStore`:

**Message types displayed:**

| Type | Display Format | Location |
|------|----------------|----------|
| `prompt` | Timestamp + first 200 chars | [cli.py:1104-1110]() |
| `tool_start` | Timestamp + tool name | [cli.py:1111-1113]() |
| `tool_result` | Status (ok/error) | [cli.py:1114-1118]() |
| `thinking` | Dimmed first 100 chars | [cli.py:1119-1123]() |
| `error` | Red error message | [cli.py:1124-1125]() |
| `result` | Complete + script path | [cli.py:1126-1131]() |

**Usage:** `/messages <run_id>` with autocomplete from history

### /help Command

**Handler:** `handle_help()` [cli.py:1025-1075]()

Displays command reference and mode descriptions in Rich tables.

**Mode-specific help:**

- `@help` in manual mode → `handle_manual_help()` [cli.py:904-930]()
- `@help` in agent mode → `handle_agent_help()` [cli.py:932-955]()
- `@help` in engineer mode → `handle_engineer_help()` [cli.py:984-1023]()
- `@help` in collector mode → `handle_collector_help()` [cli.py:957-982]()

**Sources:** [src/reverse_api/cli.py:381-414](), [src/reverse_api/cli.py:528-1134]()

---

## Mode Dispatch Functions

Once input is parsed and classified, the REPL dispatches to mode-specific handler functions. Each handler follows a similar pattern but interfaces with different subsystems.

### Dispatch Mapping

```mermaid
graph TB
    REPL["REPL Loop<br/>cli.py:374-526"]
    
    subgraph "Entry Point Functions"
        Manual["run_manual_capture()<br/>cli.py:1157-1227"]
        Agent["run_agent_capture()<br/>cli.py:1229-1366"]
        Engineer["run_engineer()<br/>cli.py:1562-1678"]
        Collector["run_collector()<br/>cli.py:1368-1415"]
        Auto["run_auto_capture()<br/>cli.py:1417-1506"]
    end
    
    subgraph "Subsystem Interfaces"
        ManualBrowser["ManualBrowser.start()<br/>browser.py"]
        AgentBrowser["run_agent_browser()<br/>browser.py"]
        ReverseEng["run_reverse_engineering()<br/>engineer.py"]
        CollectorClass["Collector.run()<br/>collector.py"]
        AutoEng["ClaudeAutoEngineer<br/>OpenCodeAutoEngineer"]
    end
    
    REPL -->|mode=manual| Manual
    REPL -->|mode=agent| Agent
    REPL -->|mode=engineer| Engineer
    REPL -->|mode=collector| Collector
    REPL -->|agent_provider=auto| Auto
    
    Manual --> ManualBrowser
    Manual --> ReverseEng
    Agent --> AgentBrowser
    Agent --> ReverseEng
    Engineer --> ReverseEng
    Collector --> CollectorClass
    Auto --> AutoEng
```

### Common Handler Pattern

All mode handlers follow this structure:

1. **Generate run_id:** `run_id = generate_run_id()` ([utils.py:382-384]())
2. **Record session:** `session_manager.add_run()` with initial metadata
3. **Execute operation:** Call mode-specific subsystem
4. **Update session:** `session_manager.update_run()` with results

### run_manual_capture()

**Location:** [cli.py:1157-1227]()

**Flow:**

1. Parse tags: `@record-only`, `@codegen` ([cli.py:1176-1182]())
2. Generate run_id and record session ([cli.py:1184-1198]())
3. Create `ManualBrowser` instance with action recording if codegen ([cli.py:1200]())
4. Call `browser.start(start_url=url)` ([cli.py:1201]())
5. **Conditional paths:**
   - If `reverse_engineer`: Call `run_engineer()` ([cli.py:1203-1218]())
   - If `is_codegen`: Call `run_playwright_codegen()` ([cli.py:1219-1222]())
   - If `is_record_only`: Display helpful message with run_id ([cli.py:1223-1226]())

### run_agent_capture()

**Location:** [cli.py:1229-1366]()

**Flow:**

1. Parse `@record-only` tag ([cli.py:1248-1255]())
2. Get agent configuration from ConfigManager ([cli.py:1262-1264]())
3. **Route to auto mode:** If `agent_provider == "auto"`, call `run_auto_capture()` ([cli.py:1267-1273]())
4. Generate run_id and record session ([cli.py:1257-1285]())
5. Call `run_agent_browser()` with provider config ([cli.py:1289-1297]())
6. **Optional RE:** Prompt user for new engineer prompt, then call `run_engineer()` ([cli.py:1300-1354]())

**Note:** Agent mode prompts whether to use a new prompt for engineering ([cli.py:1303-1338]()), allowing task description and API extraction to differ.

### run_engineer()

**Location:** [cli.py:1562-1678]()

**Flow:**

1. **Load run data:** From session history or fallback to file search ([cli.py:1573-1591]())
2. **Get configuration:** SDK, sync enabled, output language ([cli.py:1593-1595]())
3. **SDK dispatch:**
   - If `sdk == "opencode"`: Call with OpenCode config ([cli.py:1597-1612]())
   - Else: Call with Claude config ([cli.py:1613-1626]())
4. **Handle results:**
   - If sync disabled: Copy files to local `./scripts/` or `./docs/` directory ([cli.py:1630-1661]())
   - Update session with usage and paths ([cli.py:1670-1676]())

**Output directory logic:**

Uses `generate_folder_name()` to create readable directory names ([cli.py:1633]()). The `get_available_directory()` function ensures no overwrites ([cli.py:1642]()).

### run_collector()

**Location:** [cli.py:1368-1415]()

**Flow:**

1. Generate run_id and get model from config ([cli.py:1375-1380]())
2. Initialize session ([cli.py:1383-1388]())
3. Create `Collector` instance and run async ([cli.py:1392-1399]())
4. Update session with usage and output path ([cli.py:1402-1408]())

**Note:** Uses `asyncio.run()` to execute async collector ([cli.py:1399]()).

### run_auto_capture()

**Location:** [cli.py:1417-1506]()

**Flow:**

1. Generate run_id and record session with `mode="auto"` ([cli.py:1434-1446]())
2. **SDK selection:**
   - If `sdk == "opencode"`: Create `OpenCodeAutoEngineer` ([cli.py:1454-1466]())
   - Else: Create `ClaudeAutoEngineer` ([cli.py:1468-1478]())
3. **Execute with sync:**
   - Start sync: `engineer.start_sync()` ([cli.py:1481]())
   - Run analysis: `asyncio.run(engineer.analyze_and_generate())` ([cli.py:1484]())
   - Stop sync: `engineer.stop_sync()` ([cli.py:1487]())
4. Update session with results ([cli.py:1490-1495]())

**Key difference from other modes:** Auto mode uses async engineers that integrate browser control via MCP with real-time reverse engineering.

**Sources:** [src/reverse_api/cli.py:1157-1678](), [src/reverse_api/utils.py:382-384]()

---

## Codegen Subsystem

The `run_playwright_codegen()` function generates Playwright automation scripts from recorded actions.

### Codegen Flow

```mermaid
sequenceDiagram
    participant CLI as run_playwright_codegen()
    participant Actions as ActionRecorder
    participant Generator as PlaywrightCodeGenerator
    participant FS as File System
    
    CLI->>FS: Check actions.json exists
    CLI->>Actions: ActionRecorder.load(actions_path)
    CLI->>Actions: actions.get_actions()
    Actions-->>CLI: action_list
    
    CLI->>CLI: Extract start_url from first action
    CLI->>Generator: PlaywrightCodeGenerator(action_list, start_url)
    CLI->>Generator: generator.generate()
    Generator-->>CLI: script (Python code)
    
    CLI->>FS: Handle duplicate filenames
    CLI->>FS: Write automation.py (or automation_N.py)
    CLI->>FS: Write requirements.txt
    CLI->>CLI: Print completion message
```

**Implementation:** [cli.py:1508-1546]()

**Key steps:**

1. **Load actions:** Read `actions.json` from HAR directory ([cli.py:1510-1512]())
2. **Extract actions:** Get list via `actions.get_actions()` ([cli.py:1518]())
3. **Determine start URL:** Use explicit URL or extract from first navigate action ([cli.py:1521-1523]())
4. **Generate script:** Create `PlaywrightCodeGenerator` and call `generate()` ([cli.py:1525-1526]())
5. **Handle duplicates:** Append `_N` suffix if file exists ([cli.py:1532-1536]())
6. **Write files:** Save script and `requirements.txt` ([cli.py:1538-1541]())

**Output location:** `~/.reverse-api/runs/scripts/<run_id>/automation.py`

**Sources:** [src/reverse_api/cli.py:1508-1546]()

---

## Click Command Decorators

The CLI also exposes non-interactive command-line interfaces using Click decorators.

### Command Table

| Command | Decorator | Function | Location |
|---------|-----------|----------|----------|
| `manual` | `@main.command()` | `manual()` | [cli.py:1136-1154]() |
| `engineer` | `@main.command()` | `engineer()` | [cli.py:1548-1559]() |
| `install-host` | `@main.command("install-host")` | `install_host()` | [cli.py:1680-1696]() |
| `uninstall-host` | `@main.command("uninstall-host")` | `uninstall_host()` | [cli.py:1698-1708]() |
| `run-host` | `@main.command("run-host")` | `run_host_cmd()` | [cli.py:1711-1716]() |

### Manual Command

**Usage:** `reverse-api-engineer manual [OPTIONS]`

**Options:**

- `--prompt, -p`: Capture description
- `--url, -u`: Starting URL
- `--reverse-engineer/--no-engineer`: Auto-run Claude (default: True)
- `--model, -m`: Model choice (sonnet-4-5, opus-4-5, haiku-4-5)
- `--output-dir, -o`: Custom output directory

**Implementation:** [cli.py:1136-1154]()

Calls `run_manual_capture()` with parsed options.

### Engineer Command

**Usage:** `reverse-api-engineer engineer <run_id> [OPTIONS]`

**Options:**

- `--model, -m`: Model choice
- `--output-dir, -o`: Custom output directory

**Implementation:** [cli.py:1548-1559]()

Directly calls `run_engineer()` with provided run_id.

### Native Host Commands

These commands support Chrome extension integration via native messaging:

| Command | Purpose | Handler Module |
|---------|---------|----------------|
| `install-host` | Install native messaging manifest | `native_host.install_native_host()` |
| `uninstall-host` | Remove native messaging manifest | `native_host.uninstall_native_host()` |
| `run-host` | Execute host (called by extension) | `native_host.run_host()` |

**Implementation:** [cli.py:1680-1717]()

**Sources:** [src/reverse_api/cli.py:1136-1717]()

---

## Integration with Supporting Systems

The CLI integrates with several supporting systems through global manager instances and utility modules.

### System Integration Map

```mermaid
graph TB
    CLI["CLI System<br/>cli.py"]
    
    subgraph "Global Managers"
        ConfigMgr["ConfigManager<br/>config_manager<br/>cli.py:50"]
        SessionMgr["SessionManager<br/>session_manager<br/>cli.py:51"]
    end
    
    subgraph "Utility Modules"
        Utils["utils.py<br/>Path management<br/>Run ID generation<br/>Tag parsing"]
        TUI["tui.py<br/>Banner display<br/>Footer display<br/>Model choices"]
        Messages["messages.py<br/>MessageStore<br/>Message logging"]
    end
    
    subgraph "Configuration"
        ConfigJSON["config.json<br/>~/.reverse-api/"]
        DefaultConfig["Default settings<br/>config.py:21-32"]
    end
    
    subgraph "Session State"
        HistoryJSON["history.json<br/>~/.reverse-api/"]
        MessagesJSONL["messages/<run_id>.jsonl<br/>~/.reverse-api/runs/"]
    end
    
    CLI --> ConfigMgr
    CLI --> SessionMgr
    CLI --> Utils
    CLI --> TUI
    CLI --> Messages
    
    ConfigMgr --> ConfigJSON
    ConfigMgr --> DefaultConfig
    SessionMgr --> HistoryJSON
    Messages --> MessagesJSONL
```

### ConfigManager Integration

**Instance creation:** [cli.py:50]()

```python
config_manager = ConfigManager(get_config_path())
```

**Usage patterns:**

| Purpose | Method | CLI Location |
|---------|--------|--------------|
| Get setting | `config_manager.get(key, default)` | Throughout CLI |
| Update setting | `config_manager.set(key, value)` | `handle_settings()` |
| Access all | `config_manager.config` | [cli.py:540]() |

**Default values:**

| Setting | Default | Source |
|---------|---------|--------|
| `claude_code_model` | `"claude-sonnet-4-5"` | [config.py:25]() |
| `sdk` | `"claude"` | [config.py:32]() |
| `real_time_sync` | `True` | [config.py:31]() |
| `output_language` | `"python"` | [config.py:30]() |
| `agent_provider` | `"auto"` | [config.py:22]() |

### SessionManager Integration

**Instance creation:** [cli.py:51]()

```python
session_manager = SessionManager(get_history_path())
```

**Usage patterns:**

| Purpose | Method | CLI Location |
|---------|--------|--------------|
| Add run | `add_run(run_id, prompt, ...)` | All mode dispatchers |
| Update run | `update_run(run_id, usage, paths)` | After RE completion |
| Get history | `get_history(limit)` | `/history` command |
| Get run | `get_run(run_id)` | Engineer mode, `/history` |

**Session metadata:**

```python
# From cli.py:1189-1198
session_manager.add_run(
    run_id=run_id,
    prompt=prompt,
    timestamp=timestamp,
    url=url,
    model=model,
    mode="manual",  # Tracks operational mode
    sdk=sdk,
    paths={"har_dir": str(get_har_dir(run_id, output_dir))},
)
```

### Utility Function Integration

**Key utilities used by CLI:**

| Function | Purpose | Usage in CLI |
|----------|---------|--------------|
| `generate_run_id()` | Create unique 12-char ID | All mode dispatchers |
| `generate_folder_name()` | Create readable dir names | After RE completion |
| `get_timestamp()` | ISO timestamp | Session recording |
| `parse_engineer_prompt()` | Parse engineer tags | Engineer mode |
| `parse_record_only_tag()` | Parse @record-only | Manual/Agent modes |
| `parse_codegen_tag()` | Parse @codegen | Manual mode |
| `get_har_dir()` | HAR directory path | Session recording |
| `get_scripts_dir()` | Scripts directory path | Codegen |
| `check_for_updates()` | PyPI version check | REPL initialization |

### TUI Integration

**Banner and footer display:** [cli.py:363-365]()

```python
display_banner(console, sdk=sdk, model=model)
console.print("  [dim]shift+tab to cycle modes: manual | engineer | agent | collector[/dim]")
display_footer(console)
```

**Model choices:** Used in settings menu ([cli.py:585]())

```python
model_choices = [Choice(title=c["name"].lower(), value=c["value"]) for c in get_model_choices()]
```

### MessageStore Integration

**Usage in `/messages` command:** [cli.py:1081-1082]()

```python
store = MessageStore(run_id)
messages = store.load()
```

Displays detailed execution logs for debugging and analysis.

**Sources:** [src/reverse_api/cli.py:50-51](), [src/reverse_api/config.py:1-52](), [src/reverse_api/session.py:1-145](), [src/reverse_api/utils.py:1-579](), [src/reverse_api/tui.py:1-250](), [src/reverse_api/messages.py:1-94]()

---

## Error Handling

The CLI implements error handling at multiple levels to provide graceful degradation and helpful error messages.

### Error Handling Levels

```mermaid
graph TB
    subgraph "REPL Level"
        REPLTry["try-except in repl_loop()<br/>cli.py:520-526"]
        Abort["click.Abort<br/>KeyboardInterrupt"]
        Generic["Exception"]
    end
    
    subgraph "Mode Dispatcher Level"
        AgentTry["try-except in run_agent_capture()<br/>cli.py:1360-1365"]
        CollectorTry["try-except in run_collector()<br/>cli.py:1409-1414"]
        AutoTry["try-except in run_auto_capture()<br/>cli.py:1499-1505"]
    end
    
    subgraph "Prompt Level"
        PromptAbort["Handle None return<br/>cli.py:243-244"]
        KeyboardInt["KeyboardInterrupt<br/>cli.py:284, 324"]
    end
    
    subgraph "Error Display"
        Terminated["Print 'terminated'<br/>Return from REPL"]
        ErrorMsg["Print error message<br/>Show CTA"]
        Traceback["Print traceback<br/>in mode dispatchers"]
    end
    
    Abort --> Terminated
    KeyboardInt --> Terminated
    Generic --> ErrorMsg
    
    REPLTry --> Abort
    REPLTry --> Generic
    PromptAbort --> Abort
    
    AgentTry --> ErrorMsg
    AgentTry --> Traceback
    CollectorTry --> ErrorMsg
    CollectorTry --> Traceback
    AutoTry --> ErrorMsg
    AutoTry --> Traceback
```

### REPL Level Error Handling

**Location:** [cli.py:520-526]()

```python
except (click.Abort, KeyboardInterrupt):
    console.print("\n [dim]terminated[/dim]")
    return
except Exception as e:
    console.print(f" [red]error:[/red] {e}")
    console.print(f" [dim]{ERROR_CTA}[/dim]")
```

**Error CTA constant:** Defined in `tui.py`, provides help text directing users to report issues.

### Prompt Interrupt Handling

The prompt session can be interrupted with `Ctrl+C` or `Ctrl+D`:

**Handling in questionary calls:**

```python
# From cli.py:270-285
try:
    url = questionary.text(...).ask()
    if url is None:  # questionary returns None on Ctrl+C
        raise click.Abort()
except KeyboardInterrupt:
    raise click.Abort()
```

**Pattern:** Convert `None` returns and `KeyboardInterrupt` to `click.Abort` for consistent handling.

### Mode Dispatcher Error Handling

Each mode dispatcher wraps execution in try-except:

**Agent mode example:** [cli.py:1360-1365]()

```python
except Exception as e:
    console.print(f" [red]agent mode error: {e}[/red]")
    console.print(f" [dim]{ERROR_CTA}[/dim]")
    import traceback
    traceback.print_exc()
```

**Purpose:** Prevents single mode failure from crashing entire REPL, allows continuation.

### Validation Errors

Tag parsing includes validation with error messages:

**Engineer mode validation:** [cli.py:434-462]()

- Checks for parsing errors from `parse_engineer_prompt()`
- Validates HAR file existence for docs mode
- Shows helpful tips for correct syntax

**Agent model validation:** [cli.py:739-750](), [cli.py:777-790]()

- Validates model format using `parse_agent_model()`
- Shows valid format examples on error

**Sources:** [src/reverse_api/cli.py:520-526](), [src/reverse_api/cli.py:1360-1365](), [src/reverse_api/cli.py:1409-1414](), [src/reverse_api/cli.py:1499-1505]()

---

## Summary

The CLI System provides a comprehensive command-line interface with the following key capabilities:

**Core Components:**

- **REPL Loop:** Infinite loop processing user input until exit
- **Prompt Session:** Sophisticated input handling with autocompletion and key bindings
- **Mode System:** Four operational modes (manual, engineer, agent, collector) accessible via Shift+Tab
- **Tag Parser:** Special @ syntax for modifying command behavior
- **Slash Commands:** Utility commands (/settings, /history, /messages, /help, /exit)
- **Mode Dispatchers:** Functions that route to appropriate subsystems based on mode
- **Global Managers:** ConfigManager and SessionManager for persistent state

**Key Design Patterns:**

- **Dispatcher Pattern:** Central REPL dispatches to mode-specific handlers
- **Mutable State Container:** Mode cycling uses dictionary for closure
- **Tag-Based Syntax:** @ prefix for special commands and modifiers
- **Global Manager Instances:** Single instances shared across all operations
- **Graceful Degradation:** Multi-level error handling prevents REPL crashes

**Integration Points:**

- ConfigManager for user settings
- SessionManager for run history
- Utility functions for path management and ID generation
- TUI components for formatted display
- MessageStore for detailed logging
- Browser automation layer for Manual/Agent modes
- Engineering system for reverse engineering and code generation
- Collector system for data extraction

The CLI serves as the central orchestration point for all `reverse-api-engineer` functionality, providing both interactive and command-line interfaces while maintaining clean separation of concerns through well-defined integration points.

**Sources:** [src/reverse_api/cli.py:1-1721](), [src/reverse_api/utils.py:1-579](), [src/reverse_api/config.py:1-52](), [src/reverse_api/session.py:1-145]()

---

# Page: Browser Automation Layer

# Browser Automation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chrome-extension/src/shared/capture.ts](chrome-extension/src/shared/capture.ts)
- [src/reverse_api/auto_engineer.py](src/reverse_api/auto_engineer.py)
- [src/reverse_api/browser.py](src/reverse_api/browser.py)

</details>



## Purpose and Scope

The Browser Automation Layer provides three distinct approaches to browser control and network traffic capture. This layer is responsible for launching browser sessions, controlling browser interactions (either manually, via AI agents, or via LLM+MCP), and recording HTTP traffic to HAR (HTTP Archive) files.

This document covers the browser automation mechanics and traffic capture systems. For information about how HAR files are analyzed and transformed into API clients, see [Reverse Engineering Pipeline](#4.3). For details on the specific engineer implementations that orchestrate Auto mode, see [Auto Mode Engineers](#5.4).

## Overview of Automation Approaches

The system supports three distinct browser control paradigms, each optimized for different use cases:

```mermaid
graph TB
    subgraph "Browser Automation Layer"
        ManualBrowser["ManualBrowser<br/>src/reverse_api/browser.py:192-678"]
        AgentBrowser["AgentBrowser<br/>src/reverse_api/browser.py:792-1243"]
        MCPIntegration["MCP Integration<br/>via rae-playwright-mcp"]
    end
    
    subgraph "Control Mechanisms"
        HumanControl["Human User<br/>Direct interaction"]
        AIAgent["AI Agent<br/>browser-use or Stagehand"]
        LLMControl["LLM via MCP Tools<br/>Claude/OpenCode SDK"]
    end
    
    subgraph "Launch Modes"
        RealChrome["Real Chrome<br/>launch_persistent_context<br/>channel='chrome'"]
        StealthChromium["Stealth Chromium<br/>chromium.launch<br/>+ playwright-stealth"]
    end
    
    subgraph "Capture Outputs"
        HARFile["recording.har<br/>Playwright HAR recording"]
        ActionFile["actions.json<br/>ActionRecorder"]
        MetadataFile["metadata.json<br/>Session metadata"]
    end
    
    HumanControl --> ManualBrowser
    AIAgent --> AgentBrowser
    LLMControl --> MCPIntegration
    
    ManualBrowser --> RealChrome
    ManualBrowser --> StealthChromium
    AgentBrowser --> StealthChromium
    
    ManualBrowser --> HARFile
    ManualBrowser --> ActionFile
    ManualBrowser --> MetadataFile
    
    AgentBrowser --> HARFile
    AgentBrowser --> MetadataFile
    
    MCPIntegration --> HARFile
```

**Sources:** [src/reverse_api/browser.py:192-678](), [src/reverse_api/browser.py:792-1243]()

| Approach | Control | Entry Point | Use Case | HAR Capture | Action Recording |
|----------|---------|-------------|----------|-------------|------------------|
| **Manual** | Human | `ManualBrowser` | User explores site | ✓ Playwright | ✓ Optional |
| **Agent** | AI | `AgentBrowser` | Autonomous task completion | ✓ Built-in | ✗ |
| **MCP** | LLM Tools | `rae-playwright-mcp` | Real-time browsing + RE | ✓ MCP server | ✗ |

The key architectural distinction is the level of abstraction:
- **ManualBrowser**: Direct Playwright API usage, maximum control
- **AgentBrowser**: Delegated to external agent frameworks
- **MCP**: Browser as a tool server, controlled via MCP protocol

**Sources:** High-level architecture diagrams

## ManualBrowser Class

The `ManualBrowser` class provides human-driven browser automation with sophisticated stealth capabilities and optional action recording.

### Initialization and Configuration

```mermaid
graph LR
    Init["ManualBrowser.__init__<br/>browser.py:200-225"]
    Paths["Path Setup<br/>har_dir, har_path<br/>metadata_path"]
    Options["Configuration<br/>use_real_chrome<br/>enable_action_recording"]
    Recorder["ActionRecorder<br/>browser.py:225"]
    
    Init --> Paths
    Init --> Options
    Options --> Recorder
```

**Sources:** [src/reverse_api/browser.py:200-225]()

The constructor accepts:
- `run_id`: Unique session identifier
- `prompt`: User's goal description (stored in metadata)
- `output_dir`: Optional custom output directory
- `use_real_chrome`: Boolean flag to use real Chrome vs stealth Chromium (default: `True`)
- `enable_action_recording`: Boolean flag to record user actions (default: `False`)

**Sources:** [src/reverse_api/browser.py:200-213]()

### Launch Mode Selection

The `start()` method routes to one of two launch implementations:

```mermaid
graph TB
    Start["ManualBrowser.start<br/>browser.py:590-613"]
    CheckFlag{"use_real_chrome?"}
    RealChromeMethod["_start_with_real_chrome<br/>browser.py:433-499"]
    StealthMethod["_start_with_stealth_chromium<br/>browser.py:501-588"]
    
    Start --> CheckFlag
    CheckFlag -->|True| RealChromeMethod
    CheckFlag -->|False| StealthMethod
```

**Sources:** [src/reverse_api/browser.py:590-613]()

#### Real Chrome Mode

Real Chrome mode provides maximum stealth by using the user's actual Chrome installation and profile:

```mermaid
graph TB
    Check["get_chrome_profile_dir<br/>browser.py:185-189"]
    CheckResult{"Profile exists?"}
    CreateTemp["Create temp profile<br/>tempfile.mkdtemp"]
    LaunchPersistent["chromium.launch_persistent_context<br/>channel='chrome'<br/>browser.py:453-465"]
    Fallback["Fallback to stealth Chromium"]
    
    Check --> CheckResult
    CheckResult -->|Yes| CreateTemp
    CheckResult -->|No| Fallback
    CreateTemp --> LaunchPersistent
```

**Sources:** [src/reverse_api/browser.py:433-499](), [src/reverse_api/browser.py:185-189]()

Key implementation details:
- Copies user profile to temporary directory to avoid session conflicts
- Uses `channel="chrome"` to launch real Chrome binary (not Playwright's Chromium)
- Disables automation flags via `args` and `ignore_default_args`
- Warns user to browse only in first tab (HAR recording limitation)
- Cleans up temporary profile on exit

**Sources:** [src/reverse_api/browser.py:446-499]()

#### Stealth Chromium Mode

When real Chrome is unavailable or disabled, the system falls back to Playwright's Chromium with extensive stealth patches:

```mermaid
graph TB
    Args["Build Chrome Args<br/>browser.py:504-534"]
    Launch["chromium.launch<br/>browser.py:536-540"]
    Context["new_context<br/>+ HAR recording<br/>browser.py:543-560"]
    StealthLib["playwright-stealth<br/>Stealth.apply_stealth_sync<br/>browser.py:563-564"]
    CustomJS["Custom STEALTH_JS<br/>browser.py:567"]
    
    Args --> Launch
    Launch --> Context
    Context --> StealthLib
    StealthLib --> CustomJS
```

**Sources:** [src/reverse_api/browser.py:501-588]()

Chrome launch arguments (34 flags total) include:

| Category | Arguments | Purpose |
|----------|-----------|---------|
| Core stealth | `--disable-blink-features=AutomationControlled` | Hide automation signals |
| Isolation | `--disable-features=IsolateOrigins,site-per-process` | Reduce fingerprinting |
| Background | `--disable-background-networking`, `--disable-sync` | Prevent profile sync |
| Performance | `--disable-dev-shm-usage`, `--disable-ipc-flooding-protection` | Stability |
| Detection | `--password-store=basic`, `--use-mock-keychain` | Avoid OS integration |

**Sources:** [src/reverse_api/browser.py:504-534]()

Context configuration includes realistic browser properties:

```python
# Realistic timezone and locale
timezone_id="America/New_York"
locale="en-US"

# Hardware simulation
screen={"width": 1920, "height": 1080}
color_scheme="light"

# Modern Chrome headers
extra_http_headers={
    "sec-ch-ua": '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
    "sec-ch-ua-platform": '"macOS"'
}
```

**Sources:** [src/reverse_api/browser.py:543-560]()

### Stealth JavaScript Injection

The `STEALTH_JS` constant (125 lines) contains extensive JavaScript that patches detection vectors:

```mermaid
graph TB
    StealthJS["STEALTH_JS<br/>browser.py:53-178"]
    
    subgraph "Detection Vectors Patched"
        Webdriver["navigator.webdriver → undefined"]
        Plugins["navigator.plugins → fake Chrome plugins"]
        Languages["navigator.languages → ['en-US', 'en']"]
        Permissions["navigator.permissions.query → mocked"]
        CDCProps["window.cdc_* → deleted"]
        Chrome["window.chrome.runtime → realistic"]
        WebGL["WebGL vendor/renderer → spoofed"]
        Hardware["hardwareConcurrency → 8<br/>deviceMemory → 8"]
    end
    
    StealthJS --> Webdriver
    StealthJS --> Plugins
    StealthJS --> Languages
    StealthJS --> Permissions
    StealthJS --> CDCProps
    StealthJS --> Chrome
    StealthJS --> WebGL
    StealthJS --> Hardware
```

**Sources:** [src/reverse_api/browser.py:53-178]()

The injection happens via `page.add_init_script()` which runs before any page scripts:

```python
def _inject_stealth(self, page: Page) -> None:
    """Inject stealth scripts into page before any other scripts run."""
    page.add_init_script(STEALTH_JS)
```

**Sources:** [src/reverse_api/browser.py:429-431]()

### User Agent Rotation

The system maintains a list of realistic Chrome user agents for randomization:

```python
USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
]
```

**Sources:** [src/reverse_api/browser.py:45-50]()

A random user agent is selected during initialization:

```python
self._user_agent = random.choice(USER_AGENTS)
```

**Sources:** [src/reverse_api/browser.py:222]()

### Action Recording System

When `enable_action_recording=True`, the system records user interactions for Playwright script generation:

```mermaid
graph TB
    Inject["_inject_action_recorder<br/>browser.py:227-409"]
    RecorderJS["JavaScript Event Listeners<br/>browser.py:237-381"]
    ConsoleHook["Console.log Interception<br/>__ACTION__ prefix"]
    ParseAction["on_console handler<br/>browser.py:387-404"]
    RecorderClass["ActionRecorder.add_action<br/>action_recorder.py"]
    
    Inject --> RecorderJS
    RecorderJS --> ConsoleHook
    ConsoleHook --> ParseAction
    ParseAction --> RecorderClass
```

**Sources:** [src/reverse_api/browser.py:227-409]()

The action recorder uses a novel console.log-based approach that works reliably across frames:

1. **JavaScript side**: Event listeners log actions to console with `__ACTION__` prefix
2. **Python side**: `page.on("console")` handler intercepts and parses these logs
3. **Persistence**: Actions are accumulated in `ActionRecorder` and saved to `actions.json`

**Sources:** [src/reverse_api/browser.py:236-409]()

#### Selector Priority Algorithm

The JavaScript selector builder uses an 8-tier priority system:

| Priority | Selector Type | Example | Condition |
|----------|--------------|---------|-----------|
| 1 | `data-testid` | `[data-testid="submit-btn"]` | Within 3 ancestors |
| 2 | Element ID | `#login-form` | ID length < 20 |
| 3 | Parent ID + path | `#header > nav > a` | Unique, depth < 5 |
| 4 | Name attribute | `[name="email"]` | - |
| 5 | ARIA label | `[aria-label="Close"]` | - |
| 6 | Role + text | `button:has-text("Submit")` | Text < 30 chars |
| 7 | Link text | `a:has-text("Learn More")` | Text < 30 chars |
| 8 | Tag + class | `button.primary` | Unique or nth-child |

**Sources:** [src/reverse_api/browser.py:245-317]()

#### Recorded Action Types

The system captures three action types:

```mermaid
graph TB
    subgraph "Event Listeners"
        Click["click event<br/>browser.py:241-336"]
        Input["input event<br/>browser.py:338-351"]
        Keydown["keydown event<br/>browser.py:353-365"]
    end
    
    subgraph "Action Types"
        ClickAction["type: 'click'<br/>selector: string<br/>timestamp: number"]
        FillAction["type: 'fill'<br/>selector: string<br/>value: string<br/>timestamp: number"]
        PressAction["type: 'press'<br/>selector: string<br/>value: 'Enter'<br/>timestamp: number"]
        NavigateAction["type: 'navigate'<br/>url: string<br/>timestamp: number"]
    end
    
    Click --> ClickAction
    Input --> FillAction
    Keydown --> PressAction
    Click -.filtered.-> NavigateAction
```

**Sources:** [src/reverse_api/browser.py:241-380]()

Navigation events are automatically detected but filtered to avoid duplicates and noise:

```javascript
// Only log navigation for top-level main frame, not iframes
if (window === window.top) {
    const url = window.location.href;
    // Skip about:blank, blob:, data:, service workers, embeds
    if (url && !url.startsWith('about:') && !url.startsWith('blob:') && 
        !url.startsWith('data:') && !url.includes('/embed') && 
        !url.includes('service_worker') && !url.includes('googletagmanager')) {
        // Only log if URL changed
        if (url !== window.__lastUrl) {
            window.__lastUrl = url;
            console.log('__ACTION__' + JSON.stringify({type: 'navigate', url: url, timestamp: Date.now()}));
        }
    }
}
```

**Sources:** [src/reverse_api/browser.py:368-380]()

### HAR Recording and Session Close

HAR recording is configured at the browser context level:

```python
# For real Chrome persistent context
self._context = self._playwright.chromium.launch_persistent_context(
    user_data_dir=str(temp_profile_dir),
    channel="chrome",
    record_har_path=str(self.har_path),
    record_har_content="embed",  # Include response bodies
    # ...
)

# For stealth Chromium context
self._context = self._browser.new_context(
    record_har_path=str(self.har_path),
    record_har_content="embed",
    # ...
)
```

**Sources:** [src/reverse_api/browser.py:453-465](), [src/reverse_api/browser.py:543-560]()

The `close()` method handles HAR finalization with careful error handling:

```mermaid
sequenceDiagram
    participant User
    participant ManualBrowser
    participant Context
    participant HARFile
    participant ActionRecorder
    
    User->>ManualBrowser: close() or Ctrl+C
    ManualBrowser->>ManualBrowser: Sleep 1s (flush network)
    ManualBrowser->>Context: context.close()
    Context->>HARFile: Write HAR file
    ManualBrowser->>HARFile: Verify file exists
    ManualBrowser->>ManualBrowser: _save_metadata()
    ManualBrowser->>ActionRecorder: save(actions.json)
    ManualBrowser-->>User: Return har_path
```

**Sources:** [src/reverse_api/browser.py:615-677]()

The 1-second sleep before closing is critical for HAR flushing:

```python
status.update(" [dim]flushing network traffic...[/dim]")
import time
time.sleep(1)
```

**Sources:** [src/reverse_api/browser.py:630-631]()

## AgentBrowser Class

The `AgentBrowser` class delegates browser control to AI agent frameworks, supporting both `browser-use` and `stagehand` providers.

### Agent Provider Architecture

```mermaid
graph TB
    AgentBrowser["AgentBrowser<br/>browser.py:792-1243"]
    
    subgraph "Agent Providers"
        BrowserUse["browser-use<br/>_run_with_browser_use<br/>browser.py:858-1000"]
        Stagehand["stagehand<br/>_run_with_stagehand<br/>browser.py:1002-1183"]
    end
    
    subgraph "Model Support"
        BuLLM["bu-llm<br/>Browser-Use API"]
        OpenAI["OpenAI<br/>GPT-4, etc."]
        Google["Google<br/>Gemini models"]
        AnthropicCUA["Anthropic<br/>Claude Computer Use"]
        OpenAICUA["OpenAI<br/>Computer Use Preview"]
    end
    
    AgentBrowser --> BrowserUse
    AgentBrowser --> Stagehand
    
    BrowserUse --> BuLLM
    BrowserUse --> OpenAI
    BrowserUse --> Google
    
    Stagehand --> AnthropicCUA
    Stagehand --> OpenAICUA
```

**Sources:** [src/reverse_api/browser.py:792-1243]()

### Model String Parsing

The `parse_agent_model()` function handles both simple and provider/model formats:

```python
def parse_agent_model(agent_model: str, agent_provider: str = "browser-use") -> tuple[str, str | None]:
    """Parse agent_model string into provider and model name.
    
    Examples:
        "bu-llm" -> ("bu-llm", None)
        "openai/gpt-4" -> ("openai", "gpt-4")
        "google/gemini-pro" -> ("google", "gemini-pro")
    """
```

**Sources:** [src/reverse_api/browser.py:680-731]()

For Stagehand, model validation is enforced:

```python
if agent_provider == "stagehand":
    openai_cua_models = [
        "computer-use-preview-2025-03-11",
    ]
    
    anthropic_cua_models = [
        "claude-sonnet-4-5-20250929",
        "claude-haiku-4-5-20251001",
        "claude-opus-4-5-20251101",
    ]
    
    if provider == "openai":
        if model_name not in openai_cua_models:
            raise ValueError(f"Unsupported OpenAI model: {model_name}. ...")
```

**Sources:** [src/reverse_api/browser.py:704-727]()

### API Key Validation

Before launching agents, the system validates required API keys:

```mermaid
graph LR
    Parse["parse_agent_model<br/>browser.py:680-731"]
    GetKey["get_required_api_key<br/>browser.py:734-764"]
    Validate["validate_api_key<br/>browser.py:767-789"]
    EnvCheck["os.getenv(env_var)"]
    
    Parse --> GetKey
    GetKey --> Validate
    Validate --> EnvCheck
```

**Sources:** [src/reverse_api/browser.py:767-789]()

The provider-to-env-var mapping:

| Provider | Environment Variable | Display Name |
|----------|---------------------|--------------|
| `bu-llm` | `BROWSER_USE_API_KEY` | Browser-Use API key |
| `openai` | `OPENAI_API_KEY` | OpenAI API key |
| `google` | `GOOGLE_API_KEY` | Google API key |
| `anthropic` | `ANTHROPIC_API_KEY` | Anthropic API key |

**Sources:** [src/reverse_api/browser.py:753-758]()

### browser-use Integration

The `_run_with_browser_use()` method provides built-in HAR capture via browser-use's native support:

```mermaid
sequenceDiagram
    participant AgentBrowser
    participant BrowserUseLib as browser_use.Browser
    participant Agent as browser_use.Agent
    participant Playwright
    participant HARFile
    
    AgentBrowser->>BrowserUseLib: Browser(record_har_path=...)
    BrowserUseLib->>Playwright: Configure HAR recording
    AgentBrowser->>BrowserUseLib: browser.start()
    AgentBrowser->>Agent: Agent(task=prompt, llm=..., browser=...)
    AgentBrowser->>Agent: agent.run()
    Agent->>Playwright: Browser actions
    Playwright->>HARFile: Record traffic
    AgentBrowser->>BrowserUseLib: browser.stop()
    BrowserUseLib->>HARFile: Finalize HAR
```

**Sources:** [src/reverse_api/browser.py:858-1000]()

Key implementation details:

```python
# Suppress verbose browser-use logs
os.environ["BROWSER_USE_LOGGING_LEVEL"] = "WARNING"

# Create browser with HAR recording
browser = Browser(
    record_har_path=str(self.har_path),
    record_har_mode="full",
    record_har_content="embed",
)

# Create LLM instance based on provider
if provider == "bu-llm":
    llm = ChatBrowserUse(api_key=api_key)
elif provider == "openai":
    llm = ChatOpenAI(model=model_name, api_key=api_key)
elif provider == "google":
    llm = ChatGoogle(model=model_name, api_key=api_key)

# Run agent
agent = Agent(task=task, llm=llm, browser=browser)
agent_result = await agent.run()
```

**Sources:** [src/reverse_api/browser.py:864-973]()

### Stagehand Integration

The `_run_with_stagehand()` method uses Playwright's `route_from_har()` with `update=True` for HAR recording:

```mermaid
sequenceDiagram
    participant AgentBrowser
    participant Stagehand
    participant PlaywrightContext
    participant HARFile
    
    AgentBrowser->>Stagehand: Stagehand(env='LOCAL', verbose=0)
    AgentBrowser->>Stagehand: stagehand.init()
    AgentBrowser->>HARFile: Create empty HAR structure
    AgentBrowser->>PlaywrightContext: context.route_from_har(update=True)
    Note over PlaywrightContext,HARFile: Intercepts all requests/responses
    AgentBrowser->>Stagehand: stagehand.agent(provider, model)
    AgentBrowser->>Stagehand: agent.execute({instruction: ...})
    Stagehand->>PlaywrightContext: Browser actions
    PlaywrightContext->>HARFile: Update HAR file
    AgentBrowser->>Stagehand: stagehand.close()
```

**Sources:** [src/reverse_api/browser.py:1002-1183]()

The HAR setup requires creating an empty HAR file first:

```python
# Create empty HAR file first
empty_har = {
    "log": {
        "version": "1.2",
        "creator": {
            "name": "reverse-api-engineer",
            "version": __version__,
        },
        "pages": [],
        "entries": [],
    }
}

with open(self.har_path, "w") as f:
    json.dump(empty_har, f)

# Use route_from_har with update=True to record all network traffic
await stagehand.context.route_from_har(
    str(self.har_path),
    update=True,  # Records new HAR file
    not_found="abort",  # Abort requests not in HAR (but we have empty HAR)
)
```

**Sources:** [src/reverse_api/browser.py:1050-1073]()

Stagehand agent creation varies by provider:

```python
if provider == "anthropic":
    agent = stagehand.agent(
        provider="anthropic",
        model=model_name,
        options=agent_options,
    )
else:
    # OpenAI (default for stagehand)
    agent = stagehand.agent(
        provider="openai",
        model=model_name,
        options=agent_options,
    )
```

**Sources:** [src/reverse_api/browser.py:1080-1092]()

### Log Suppression

Both agent providers are notoriously verbose. The system aggressively suppresses their logs:

```python
# For browser-use
os.environ["BROWSER_USE_LOGGING_LEVEL"] = "WARNING"

def suppress_browser_use_logs():
    for logger_name in [
        "browser_use",
        "Agent",
        "BrowserSession",
        "service",
        "tools",
    ]:
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.CRITICAL)
        logger.handlers.clear()
        logger.addHandler(logging.NullHandler())
        logger.propagate = False
```

**Sources:** [src/reverse_api/browser.py:864-884]()

```python
# For Stagehand
def _suppress_stagehand_logs():
    """Suppress all Stagehand-related logs. Call before importing stagehand."""
    for name in ["stagehand", "agent", "browserbase"]:
        logger = logging.getLogger(name)
        logger.setLevel(logging.CRITICAL + 100)
        logger.propagate = False
        logger.handlers = [logging.NullHandler()]

def _null_logger(message: dict) -> None:
    """Null logger that discards all messages."""
    pass

# Usage
_suppress_stagehand_logs()
stagehand = Stagehand(env="LOCAL", verbose=0, logger=_null_logger)
```

**Sources:** [src/reverse_api/browser.py:30-41](), [src/reverse_api/browser.py:1040]()

## MCP-Based Browser Automation

Auto mode uses the Model Context Protocol (MCP) to expose browser control as tools to the LLM. The browser runs as an MCP server (`rae-playwright-mcp`), and the engineer classes coordinate with it.

### MCP Server Configuration

The MCP server is registered differently depending on the SDK:

#### Claude SDK Configuration

`ClaudeAutoEngineer` uses declarative MCP configuration via SDK options:

```python
mcp_config = {
    "type": "stdio",
    "command": "npx",
    "args": [
        "rae-playwright-mcp@latest",
        "run-mcp-server",
        "--run-id",
        self.mcp_run_id,
    ],
}

options = ClaudeAgentOptions(
    mcp_servers={"playwright": mcp_config},
    permission_mode="bypassPermissions",  # Auto-accept browser tool usage
    allowed_tools=[
        "Read",
        "Write",
        "Bash",
        "Glob",
        "Grep",
        "WebSearch",
        "WebFetch",
    ],
    cwd=str(self.scripts_dir.parent.parent),  # Project root
    model=self.model,
)
```

**Sources:** [src/reverse_api/auto_engineer.py:235-260]()

#### OpenCode HTTP Configuration

`OpenCodeAutoEngineer` registers the MCP server dynamically via HTTP POST:

```python
# Create session first
session_r = await client.post("/session", json={})
session_data = session_r.json()
self._session_id = session_data["id"]

# Register MCP server with unique name
self.mcp_name = f"playwright-{self._session_id}"
mcp_config = {
    "name": self.mcp_name,
    "config": {
        "type": "local",
        "command": [
            "npx",
            "-y",
            "rae-playwright-mcp@latest",
            "run-mcp-server",
            "--run-id",
            self.mcp_run_id,
        ],
        "enabled": True,
        "timeout": 30000,  # 30 seconds for MCP to start
    },
}

mcp_r = await client.post("/mcp", json=mcp_config)
```

**Sources:** [src/reverse_api/auto_engineer.py:422-455]()

### Run ID Coordination

The critical architectural detail is that the `--run-id` flag tells the MCP server where to save the HAR file:

```mermaid
graph LR
    Engineer["AutoEngineer<br/>run_id = 'xyz'"]
    MCPServer["rae-playwright-mcp<br/>--run-id xyz"]
    HARPath["output/xyz/recording.har"]
    
    Engineer -->|"Expects HAR at"| HARPath
    MCPServer -->|"Writes HAR to"| HARPath
```

**Sources:** [src/reverse_api/auto_engineer.py:30-55](), [src/reverse_api/auto_engineer.py:368-385]()

The engineer classes initialize with the expected HAR path:

```python
class ClaudeAutoEngineer(ClaudeEngineer):
    def __init__(self, run_id: str, prompt: str, model: str, output_dir: str | None = None, **kwargs):
        # Calculate expected HAR path - MCP will create it during execution
        har_dir = get_har_dir(run_id, output_dir)
        har_path = har_dir / "recording.har"
        
        # Initialize with expected HAR path (created by MCP via --run-id flag)
        super().__init__(
            run_id=run_id,
            har_path=har_path,
            prompt=prompt,
            model=model,
            output_dir=output_dir,
            **kwargs,
        )
        self.mcp_run_id = run_id
```

**Sources:** [src/reverse_api/auto_engineer.py:33-55]()

### MCP Tool Availability

The MCP server exposes browser control as tools. The prompt documents common tools:

```
### Phase 1: BROWSE
Use browser MCP tools to accomplish the mission goal, here are some of the tools you can use:
- `browser_navigate` - Navigate to a URL
- `browser_click` - Click an element
- `browser_scroll` - Scroll the page
- `browser_close` - Close the browser
- `browser_evaluate` - Evaluate JavaScript code
- `browser_press_key` - Press a key
- `browser_run_code` - Run Playwright code
- `browser_type` - Type text into input
- `browser_wait_for` - Wait for text to appear or disappear or a specified time to pass
- `browser_snapshot` - Get accessibility tree
- `browser_take_screenshot` - Take screenshot for context
```

**Sources:** [src/reverse_api/auto_engineer.py:165-180]()

### Four-Phase Workflow

The auto mode prompt enforces a structured workflow:

```mermaid
graph TB
    Browse["Phase 1: BROWSE<br/>Use browser MCP tools<br/>Navigate, click, type, etc."]
    Monitor["Phase 2: MONITOR<br/>Call browser_network_requests()<br/>Track API patterns in real-time"]
    Capture["Phase 3: CAPTURE<br/>Call browser_close()<br/>Saves recording.har"]
    Engineer["Phase 4: REVERSE ENGINEER<br/>Read HAR file<br/>Generate API client<br/>Test implementation"]
    
    Browse --> Monitor
    Monitor --> Capture
    Capture --> Engineer
```

**Sources:** [src/reverse_api/auto_engineer.py:161-207]()

The prompt explicitly instructs the LLM to:
1. **Browse**: Use browser tools to accomplish mission
2. **Monitor**: Call `browser_network_requests()` periodically to see live traffic
3. **Capture**: Call `browser_close()` when sufficient data collected
4. **Engineer**: Read the saved HAR file, generate client code, test it

**Sources:** [src/reverse_api/auto_engineer.py:165-207]()

### Screenshot Size Limits

The MCP server enforces a 1MB limit on screenshots. The prompt warns about this:

```
**Screenshot Guidelines:**
- Screenshots have a 1MB size limit - avoid full-page screenshots when possible
- Prefer taking element-specific screenshots using CSS selectors
- If you need context, take multiple smaller screenshots of key areas
- Use `browser_snapshot()` when you need page structure information without visual details
```

**Sources:** [src/reverse_api/auto_engineer.py:181-186]()

If this limit is exceeded, both engineer classes provide helpful error messages:

```python
# Handle screenshot buffer size errors specifically
if "buffer size" in error_msg.lower() or "1048576" in error_msg or "exceeded maximum buffer" in error_msg.lower():
    self.ui.console.print("\n[yellow]⚠ Screenshot too large (exceeds 1MB limit)[/yellow]")
    self.ui.console.print("[dim]Tip: The AI should take element-specific screenshots instead of full-page screenshots.[/dim]")
    self.ui.console.print(
        "[dim]Consider using browser_snapshot() for accessibility tree information when screenshots aren't needed.[/dim]"
    )
```

**Sources:** [src/reverse_api/auto_engineer.py:351-357](), [src/reverse_api/auto_engineer.py:560-566]()

## Chrome Extension HAR Capture

The Chrome extension provides an alternative HAR capture mechanism using the Chrome Debugger API. This is a work-in-progress feature that runs independently from the main CLI.

### HarCaptureManager Class

```mermaid
graph TB
    HCM["HarCaptureManager<br/>chrome-extension/src/shared/capture.ts:94-444"]
    
    subgraph "Capture Control"
        Start["start(tabId, settings)<br/>capture.ts:105-132"]
        Stop["stop() → HarData<br/>capture.ts:134-150"]
    end
    
    subgraph "Debugger Events"
        RequestSent["handleRequestWillBeSent<br/>capture.ts:176-213"]
        ResponseRecv["handleResponseReceived<br/>capture.ts:215-266"]
        LoadFinished["handleLoadingFinished<br/>capture.ts:268-291"]
        LoadFailed["handleLoadingFailed<br/>capture.ts:293-318"]
    end
    
    subgraph "Output"
        BuildHAR["buildHar() → HarData<br/>capture.ts:359-382"]
        Entries["entries: HarEntry[]"]
    end
    
    HCM --> Start
    HCM --> Stop
    
    Start --> RequestSent
    Start --> ResponseRecv
    Start --> LoadFinished
    Start --> LoadFailed
    
    Stop --> BuildHAR
    BuildHAR --> Entries
```

**Sources:** [chrome-extension/src/shared/capture.ts:94-444]()

### Chrome Debugger API Integration

The extension uses `chrome.debugger` API with Network domain events:

```typescript
async start(tabId: number, settings: Partial<CaptureSettings> = {}): Promise<void> {
    // Attach debugger to tab
    await chrome.debugger.attach({ tabId }, '1.3')
    
    // Enable network monitoring with large buffers
    await chrome.debugger.sendCommand({ tabId }, 'Network.enable', {
        maxTotalBufferSize: 100000000,      // 100 MB
        maxResourceBufferSize: 50000000     // 50 MB
    })
    
    // Listen for network events
    chrome.debugger.onEvent.addListener(this.handleDebuggerEvent)
}
```

**Sources:** [chrome-extension/src/shared/capture.ts:105-132]()

### Event Processing Pipeline

Each network request goes through multiple events:

```mermaid
sequenceDiagram
    participant Chrome
    participant Debugger as chrome.debugger
    participant HCM as HarCaptureManager
    participant Entries as entries[]
    
    Chrome->>Debugger: Network.requestWillBeSent
    Debugger->>HCM: handleRequestWillBeSent(params)
    HCM->>HCM: Create HarEntry (request only)
    HCM->>HCM: Store in requests Map
    
    Chrome->>Debugger: Network.responseReceived
    Debugger->>HCM: handleResponseReceived(params)
    HCM->>HCM: Update HarEntry (add response)
    
    Chrome->>Debugger: Network.loadingFinished
    Debugger->>HCM: handleLoadingFinished(params)
    HCM->>HCM: Get response body via Network.getResponseBody
    HCM->>Entries: Move from requests Map to entries[]
    
    Note over Chrome,Entries: Or on failure...
    Chrome->>Debugger: Network.loadingFailed
    Debugger->>HCM: handleLoadingFailed(params)
    HCM->>HCM: Mark entry with error
    HCM->>Entries: Move to entries[]
```

**Sources:** [chrome-extension/src/shared/capture.ts:152-318]()

### HAR Structure Generation

The `buildHar()` method constructs a standard HAR 1.2 format:

```typescript
private buildHar(): HarData {
    return {
        log: {
            version: '1.2',
            creator: { 
                name: 'Reverse API Engineer', 
                version: '0.1.0' 
            },
            browser: { 
                name: 'Chrome', 
                version: navigator.userAgent.match(/Chrome\/([0-9.]+)/)?.[1] || 'unknown' 
            },
            pages: [
                {
                    startedDateTime: this.startTime?.toISOString() || new Date().toISOString(),
                    id: 'page_1',
                    title: 'Captured Traffic',
                    pageTimings: { onContentLoad: -1, onLoad: -1 }
                }
            ],
            entries: this.entries.map((entry) => ({ ...entry, pageref: 'page_1' }))
        }
    }
}
```

**Sources:** [chrome-extension/src/shared/capture.ts:359-382]()

### Resource Type Filtering

The extension supports selective capture based on resource types:

```typescript
private settings: CaptureSettings = {
    captureTypes: ['xhr', 'fetch', 'websocket']
}

private shouldCapture(type: string): boolean {
    const typeMap: Record<string, string> = {
        XHR: 'xhr',
        Fetch: 'fetch',
        WebSocket: 'websocket',
        Document: 'document'
    }
    const mappedType = typeMap[type] || 'other'
    
    if (mappedType === 'xhr' || mappedType === 'fetch') {
        return this.settings.captureTypes.includes('xhr') || this.settings.captureTypes.includes('fetch')
    }
    return this.settings.captureTypes.includes(mappedType)
}
```

**Sources:** [chrome-extension/src/shared/capture.ts:101-103](), [chrome-extension/src/shared/capture.ts:320-332]()

### Run ID Generation

The extension generates run IDs with a `crx-` prefix to distinguish from CLI sessions:

```typescript
export function generateRunId(): string {
    // Generate short UUID with crx prefix
    // Format: crx-xxxxxxxx (8 hex characters)
    const shortUuid = Math.random().toString(16).substring(2, 10).padEnd(8, '0')
    return `crx-${shortUuid}`
}
```

**Sources:** [chrome-extension/src/shared/capture.ts:5-10]()

## Summary

The Browser Automation Layer provides three control paradigms optimized for different use cases:

| Feature | ManualBrowser | AgentBrowser | MCP Auto Mode |
|---------|--------------|--------------|---------------|
| **Control** | Human user | AI agent | LLM via tools |
| **Stealth** | Maximum (real Chrome) | Moderate (Chromium) | Moderate (MCP server) |
| **HAR Capture** | Playwright built-in | Provider-dependent | MCP server |
| **Action Recording** | ✓ Optional | ✗ | ✗ |
| **Real-time Monitoring** | ✗ | ✗ | ✓ (via network tools) |
| **Agent Providers** | N/A | browser-use, Stagehand | N/A |
| **Model Support** | N/A | 6+ models | Any Claude/OpenCode model |

The architecture prioritizes:
1. **Stealth**: Extensive JavaScript patches and real Chrome support
2. **Flexibility**: Multiple control paradigms for different workflows
3. **Reliability**: Careful HAR finalization and error handling
4. **Observability**: Action recording and real-time network monitoring

**Sources:** [src/reverse_api/browser.py](), [src/reverse_api/auto_engineer.py](), [chrome-extension/src/shared/capture.ts]()

---

# Page: Reverse Engineering Pipeline

# Reverse Engineering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chrome-extension/src/shared/capture.ts](chrome-extension/src/shared/capture.ts)
- [src/reverse_api/auto_engineer.py](src/reverse_api/auto_engineer.py)
- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/engineer.py](src/reverse_api/engineer.py)
- [src/reverse_api/opencode_engineer.py](src/reverse_api/opencode_engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



This document explains how HAR (HTTP Archive) files are analyzed and transformed into API client code or OpenAPI documentation. The pipeline handles the complete flow from HAR file input through LLM-powered analysis to final code generation, testing, and refinement.

For information about the engineer class hierarchy and SDK-specific implementations, see [Engineering System](#5). For details about browser automation and HAR capture mechanisms, see [Browser System](#6).

## Overview of the Pipeline

The reverse engineering pipeline consists of five distinct phases: HAR preparation, prompt construction, LLM analysis, code generation, and iterative testing. The process is coordinated by engineer classes that extend `BaseEngineer` and implement SDK-specific communication protocols.

### Pipeline Architecture

```mermaid
graph TB
    HAR["HAR File<br/>(recording.har)"]
    BaseEngineer["BaseEngineer<br/>_build_analysis_prompt()"]
    Prompt["Analysis Prompt<br/>with instructions"]
    
    subgraph "SDK Implementations"
        ClaudeEng["ClaudeEngineer<br/>analyze_and_generate()"]
        OpenCodeEng["OpenCodeEngineer<br/>analyze_and_generate()"]
    end
    
    subgraph "LLM Analysis Phase"
        Tools["Tool Execution<br/>Read, Write, Bash, Glob"]
        Questions["AskUserQuestion<br/>_handle_ask_user_question()"]
        Thinking["Text Blocks<br/>Reasoning/Planning"]
    end
    
    subgraph "Output Generation"
        Client["API Client Code<br/>api_client.{py,js,ts}"]
        Docs["OpenAPI Spec<br/>openapi.json"]
        README["Documentation<br/>README.md"]
        Test["Testing Loop<br/>up to 5 attempts"]
    end
    
    Pricing["Pricing Calculator<br/>calculate_cost()"]
    Messages["MessageStore<br/>save_prompt/result()"]
    
    HAR --> BaseEngineer
    BaseEngineer --> Prompt
    
    Prompt --> ClaudeEng
    Prompt --> OpenCodeEng
    
    ClaudeEng --> Tools
    OpenCodeEng --> Tools
    
    ClaudeEng --> Questions
    
    Tools --> Thinking
    Questions --> Thinking
    
    Thinking --> Client
    Thinking --> Docs
    Thinking --> README
    
    Client --> Test
    Docs --> README
    
    Test -.-> Tools
    
    ClaudeEng --> Pricing
    OpenCodeEng --> Pricing
    
    ClaudeEng --> Messages
    OpenCodeEng --> Messages
```

**Sources:** [src/reverse_api/base_engineer.py:1-430](), [src/reverse_api/engineer.py:1-348](), [src/reverse_api/opencode_engineer.py:1-570]()

### Pipeline Phases

| Phase | Function | Input | Output | Iterations |
|-------|----------|-------|--------|-----------|
| **Preparation** | Path resolution | `run_id`, `output_dir` | `scripts_dir`, `har_path` | 1 |
| **Prompt Construction** | `_build_analysis_prompt()` | HAR path, user prompt | Structured analysis prompt | 1 |
| **Analysis** | `analyze_and_generate()` | Analysis prompt | Tool execution stream | Variable |
| **Generation** | Tool: Write | Analyzed patterns | Code files | Variable |
| **Testing** | Tool: Bash | Generated code | Test results | Up to 5 |

**Sources:** [src/reverse_api/base_engineer.py:304-424](), [src/reverse_api/engineer.py:156-269]()

## HAR File Structure and Analysis

The pipeline begins by analyzing a HAR (HTTP Archive) file that contains captured network traffic. The HAR format is a JSON structure defined by the W3C specification that includes complete request/response data for HTTP transactions.

### HAR Entry Components

```mermaid
graph LR
    HARFile["HAR File<br/>log.entries[]"]
    
    Request["Request Object<br/>method, url, headers<br/>postData, cookies"]
    Response["Response Object<br/>status, headers<br/>content, cookies"]
    Timings["Timings Object<br/>dns, connect, ssl<br/>send, wait, receive"]
    Meta["Metadata<br/>_resourceType<br/>_initiator"]
    
    HARFile --> Request
    HARFile --> Response
    HARFile --> Timings
    HARFile --> Meta
    
    Request --> Headers["headers[]<br/>name, value pairs"]
    Request --> PostData["postData<br/>mimeType, text"]
    Request --> QueryString["queryString[]<br/>URL parameters"]
    
    Response --> Content["content<br/>text, encoding<br/>mimeType, size"]
    
    Auth["Authentication Patterns<br/>Authorization headers<br/>Cookie values<br/>CSRF tokens"]
    
    Headers --> Auth
    Response --> Auth
```

**Sources:** [chrome-extension/src/shared/capture.ts:16-57](), [src/reverse_api/base_engineer.py:340-359]()

### Extraction Targets

The analysis phase extracts specific patterns from HAR files as documented in the prompt construction logic:

1. **HTTP Methods**: GET, POST, PUT, DELETE, PATCH extracted from `entry.request.method`
2. **Request URLs**: Full endpoint paths from `entry.request.url`
3. **Headers**: All request/response headers, with special attention to authentication headers
4. **Request Bodies**: JSON, form data, or other payload formats from `entry.request.postData`
5. **Response Structures**: JSON schemas inferred from `entry.response.content.text`
6. **Authentication Mechanisms**:
   - Bearer tokens in `Authorization` headers
   - API keys in headers or query parameters
   - Session cookies from `entry.request.cookies`
   - CSRF tokens in headers or form data

**Sources:** [src/reverse_api/base_engineer.py:340-359](), [chrome-extension/src/shared/capture.ts:176-213]()

## Prompt Construction System

The `BaseEngineer` class constructs a structured analysis prompt that guides the LLM through the reverse engineering process. The prompt is built by `_build_analysis_prompt()` and varies based on output mode and language.

### Prompt Construction Flow

```mermaid
graph TD
    BuildPrompt["_build_analysis_prompt()<br/>base_engineer.py:304"]
    
    Mode{"output_mode<br/>check"}
    
    DocsMode["output_mode == 'docs'<br/>OpenAPI generation"]
    ClientMode["output_mode == 'client'<br/>Code generation"]
    
    DocsInstructions["_get_docs_instructions()<br/>base_engineer.py:252"]
    LangInstructions["_get_language_instructions()<br/>base_engineer.py:128"]
    
    LangCheck{"output_language<br/>check"}
    
    Python["Python instructions<br/>requests library<br/>api_client.py"]
    JavaScript["JavaScript instructions<br/>fetch/axios<br/>api_client.js"]
    TypeScript["TypeScript instructions<br/>strict typing<br/>api_client.ts"]
    
    TagContext["Tag-based context<br/>@id, @docs, fresh mode<br/>base_engineer.py:404"]
    
    FinalPrompt["Complete Analysis Prompt<br/>4 phases + instructions"]
    
    BuildPrompt --> Mode
    
    Mode -->|docs| DocsMode
    Mode -->|client| ClientMode
    
    DocsMode --> DocsInstructions
    ClientMode --> LangInstructions
    
    LangInstructions --> LangCheck
    
    LangCheck -->|python| Python
    LangCheck -->|javascript| JavaScript
    LangCheck -->|typescript| TypeScript
    
    DocsInstructions --> TagContext
    Python --> TagContext
    JavaScript --> TagContext
    TypeScript --> TagContext
    
    TagContext --> FinalPrompt
```

**Sources:** [src/reverse_api/base_engineer.py:304-424](), [src/reverse_api/base_engineer.py:128-251](), [src/reverse_api/base_engineer.py:252-303]()

### Prompt Structure Components

The analysis prompt follows a consistent structure across all modes:

```mermaid
graph TB
    Intro["Task Introduction<br/>Goal: analyze HAR + generate output"]
    
    Paths["File Paths<br/>har_path, output_dir<br/>scripts_dir"]
    
    UserPrompt["User Context<br/>Original prompt<br/>with mission details"]
    
    Task["Task Breakdown<br/>1. Read HAR file<br/>2. Identify auth<br/>3. Extract patterns<br/>4. Generate output"]
    
    Tool["Tool Usage Note<br/>AskUserQuestion available<br/>for clarifications"]
    
    Instructions["Mode-Specific Instructions<br/>_get_docs_instructions() OR<br/>_get_language_instructions()"]
    
    Scratchpad["Scratchpad Section<br/>Plan structure<br/>Note patterns<br/>Identify issues"]
    
    AttemptLog["Attempt Log<br/>(client mode only)<br/>Document iterations"]
    
    TagContext["Tag Context<br/>@id run_id info<br/>Fresh vs iterative mode"]
    
    Intro --> Paths
    Paths --> UserPrompt
    UserPrompt --> Task
    Task --> Tool
    Tool --> Instructions
    Instructions --> Scratchpad
    Scratchpad --> AttemptLog
    AttemptLog --> TagContext
```

**Sources:** [src/reverse_api/base_engineer.py:318-424]()

### Language-Specific Instructions

The `_get_language_instructions()` method returns tailored instructions based on `output_language`:

**Python** ([base_engineer.py:214-250]()):
- Default library: `requests`
- Fallback: Playwright for bot detection
- Type hints and docstrings required
- Run command: `python api_client.py`

**JavaScript** ([base_engineer.py:133-170]()):
- Modern ES2022+ with ESM modules
- Native `fetch` API (Node.js 18+)
- Optional `axios` for advanced features
- JSDoc comments for type documentation
- Run command: `node api_client.js`
- Conditional `package.json` generation

**TypeScript** ([base_engineer.py:172-212]()):
- Strict typing enabled
- Interface definitions for all types
- ESM modules with `tsx` runner
- Run command: `npx tsx api_client.ts`
- Required `package.json` with `tsx`, `typescript`, `@types/node`

**Sources:** [src/reverse_api/base_engineer.py:128-251]()

### OpenAPI Documentation Instructions

The `_get_docs_instructions()` method provides specifications for OpenAPI 3.0 generation ([base_engineer.py:252-303]()):

1. **Endpoint Documentation**:
   - HTTP methods from HAR entries
   - Path/query parameters extracted
   - Request/response schemas in JSON Schema format
   - Status code documentation (200, 400, 401, 404, 500)

2. **Schema Organization**:
   - Logical grouping with tags
   - Shared components with `$ref`
   - Security schemes (API keys, Bearer, OAuth)
   - Server array with base URLs

3. **AI Enhancement**:
   - Infer parameter types and constraints
   - Generate human-readable descriptions
   - Document error responses
   - Include example values from HAR

**Sources:** [src/reverse_api/base_engineer.py:252-303]()

### Tag-Based Context

When iteratively refining existing code (via `@id <run_id>` tag), the prompt includes additional context ([base_engineer.py:404-423]()):

```
- Target run: {run_id}
- HAR location: {har_path.parent}
- Existing scripts: {scripts_dir}
- Message history: {messages_path}
- Fresh mode: {is_fresh}
```

If `is_fresh=True`, the prompt instructs the LLM to ignore previous implementation and start from scratch. Otherwise, it treats the task as iterative refinement.

**Sources:** [src/reverse_api/base_engineer.py:404-424]()

## Analysis Execution Flow

Once the prompt is constructed, the engineer dispatches it to the appropriate SDK and processes the response stream. The flow differs between Claude and OpenCode implementations but follows the same conceptual phases.

### Claude SDK Flow

```mermaid
sequenceDiagram
    participant Engineer as ClaudeEngineer
    participant SDK as ClaudeSDKClient
    participant Tools as Tool Handlers
    participant UI as ClaudeUI
    participant Store as MessageStore
    
    Engineer->>SDK: ClaudeAgentOptions<br/>allowed_tools, permission_mode
    Engineer->>SDK: query(prompt)
    
    loop Response Stream
        SDK->>Engineer: AssistantMessage
        
        alt ToolUseBlock
            Engineer->>UI: tool_start(name, input)
            Engineer->>Store: save_tool_start()
            
            opt AskUserQuestion
                Engineer->>Engineer: _handle_ask_user_question()
                Engineer->>UI: questionary prompts
                Note over Engineer: Block for user input
            end
            
            Engineer->>Tools: Execute tool
            Tools-->>Engineer: Result
        end
        
        alt ToolResultBlock
            Engineer->>UI: tool_result(is_error, output)
            Engineer->>Store: save_tool_result()
        end
        
        alt TextBlock
            Engineer->>UI: thinking(text)
            Engineer->>Store: save_thinking()
        end
        
        alt ResultMessage
            alt is_error
                Engineer->>UI: error(message)
                Engineer->>Store: save_error()
            else success
                Engineer->>Engineer: calculate_cost()
                Engineer->>UI: success(path, usage)
                Engineer->>Store: save_result()
            end
        end
    end
```

**Sources:** [src/reverse_api/engineer.py:156-269](), [src/reverse_api/engineer.py:31-154]()

### OpenCode SDK Flow

```mermaid
sequenceDiagram
    participant Engineer as OpenCodeEngineer
    participant Client as httpx.AsyncClient
    participant Events as Event Stream
    participant UI as OpenCodeUI
    participant Store as MessageStore
    
    Engineer->>Client: POST /session
    Client-->>Engineer: session_id
    
    Engineer->>Events: Start _stream_events()
    Note over Events: Async task monitors /event SSE
    
    Engineer->>Client: POST /session/{id}/message<br/>model + prompt
    
    loop Event Stream
        Events->>Events: Parse SSE lines<br/>data: {...}
        
        alt message.part.updated
            Events->>Events: _handle_part_update()
            
            opt type=text
                Events->>UI: update_text(text, delta)
                Events->>Store: save_thinking()
            end
            
            opt type=tool
                alt status=running
                    Events->>UI: tool_start(name, input)
                    Events->>Store: save_tool_start()
                end
                
                alt status=completed
                    Events->>UI: tool_result(name, output)
                    Events->>Store: save_tool_result()
                end
            end
            
            opt type=step-finish
                Events->>Events: Update usage_metadata<br/>input/output/cache tokens
                Events->>Events: calculate_cost()
            end
        end
        
        alt permission.updated
            Events->>Client: POST /session/{id}/permissions/{pid}<br/>response: "always"
            Events->>UI: permission_approved()
        end
        
        alt session.idle
            Events->>UI: session_status("idle")
            Note over Events: Return (complete)
        end
        
        alt session.error
            Events->>UI: error(message)
            Note over Events: Return (error)
        end
    end
    
    Engineer->>Engineer: calculate_cost()
    Engineer->>UI: success(path, usage)
    Engineer->>Store: save_result()
```

**Sources:** [src/reverse_api/opencode_engineer.py:135-279](), [src/reverse_api/opencode_engineer.py:281-544]()

### Tool Execution

Both implementations support the same core tool set, configured via `allowed_tools`:

| Tool | Purpose | Usage Pattern |
|------|---------|---------------|
| **Read** | Read file contents | Read HAR file, existing scripts |
| **Write** | Write file contents | Create `api_client.py`, `README.md` |
| **Bash** | Execute shell commands | `python api_client.py`, `npm install` |
| **Glob** | List files matching pattern | Find existing scripts |
| **Grep** | Search file contents | Find authentication patterns |
| **WebSearch** | Search the web | Look up API documentation |
| **WebFetch** | Fetch web page | Retrieve API docs |
| **AskUserQuestion** | Interactive questions | Clarify requirements (Claude only) |

**Sources:** [src/reverse_api/engineer.py:163-172](), [src/reverse_api/opencode_engineer.py:135-279]()

### AskUserQuestion Handling

The Claude implementation includes an interactive question handler ([engineer.py:31-154]()):

```python
async def _handle_ask_user_question(
    self, tool_name: str, input_params: dict[str, Any]
) -> dict[str, Any]:
    questions = input_params.get("questions", [])
    answers = {}
    
    for q in questions:
        question_text = q.get("question", "")
        options = q.get("options", [])
        multi_select = q.get("multiSelect", False)
        
        # Use questionary for UI
        if multi_select:
            selected = await questionary.checkbox(...).ask_async()
        else:
            answer = await questionary.select(...).ask_async()
        
        answers[question_text] = answer
    
    return {
        "behavior": "allow",
        "updatedInput": {"questions": questions, "answers": answers}
    }
```

This enables the LLM to ask clarifying questions about:
- Authentication method prioritization
- Feature selection when multiple APIs are discovered
- Implementation approach preferences
- Parameter handling strategies

**Sources:** [src/reverse_api/engineer.py:31-154]()

## Output Generation Process

The LLM generates output files by using the `Write` tool during analysis. The files generated depend on the output mode and language configuration.

### Client Mode Output Files

```mermaid
graph TB
    subgraph "Python Output"
        PyClient["api_client.py<br/>requests library<br/>type hints + docstrings"]
        PyReadme["README.md<br/>API documentation<br/>usage examples"]
    end
    
    subgraph "JavaScript Output"
        JsClient["api_client.js<br/>fetch/axios<br/>JSDoc comments"]
        JsReadme["README.md<br/>API documentation<br/>Node.js 18+ requirement"]
        JsPackage["package.json<br/>(conditional)<br/>if axios needed"]
    end
    
    subgraph "TypeScript Output"
        TsClient["api_client.ts<br/>strict typing<br/>interface definitions"]
        TsReadme["README.md<br/>API documentation<br/>tsx requirement"]
        TsPackage["package.json<br/>(required)<br/>tsx + typescript + @types/node"]
    end
    
    ClientFiles["Client Mode Files<br/>_get_client_filename()"]
    
    ClientFiles --> PyClient
    ClientFiles --> JsClient
    ClientFiles --> TsClient
    
    Test["Testing Loop<br/>Bash tool execution<br/>up to 5 attempts"]
    
    PyClient --> Test
    JsClient --> Test
    TsClient --> Test
```

**Sources:** [src/reverse_api/base_engineer.py:114-127](), [src/reverse_api/base_engineer.py:128-251]()

### Docs Mode Output Files

```mermaid
graph TB
    OpenAPI["openapi.json<br/>OpenAPI 3.0 spec<br/>paths + schemas"]
    
    README["README.md<br/>API overview<br/>authentication guide"]
    
    Examples["examples.md<br/>(optional)<br/>curl examples"]
    
    DocsFiles["Docs Mode Files<br/>_get_docs_instructions()"]
    
    DocsFiles --> OpenAPI
    DocsFiles --> README
    DocsFiles --> Examples
    
    subgraph "OpenAPI Structure"
        Servers["servers[]<br/>base URL"]
        Paths["paths<br/>endpoints + methods"]
        Components["components<br/>schemas with $ref"]
        Security["security<br/>auth schemes"]
    end
    
    OpenAPI --> Servers
    OpenAPI --> Paths
    OpenAPI --> Components
    OpenAPI --> Security
```

**Sources:** [src/reverse_api/base_engineer.py:252-303](), [src/reverse_api/base_engineer.py:114-119]()

### File Path Resolution

The output directory is determined by `BaseEngineer.__init__()`:

```python
if output_mode == "docs":
    self.scripts_dir = get_docs_dir(run_id, output_dir)
else:
    self.scripts_dir = get_scripts_dir(run_id, output_dir)
```

Directory structure:
- Client mode: `~/.reverse-api/runs/{run_id}/scripts/`
- Docs mode: `~/.reverse-api/runs/{run_id}/docs/`

**Sources:** [src/reverse_api/base_engineer.py:38-42]()

### Filename Generation

The `_get_client_filename()` method returns the appropriate filename:

```python
def _get_client_filename(self) -> str:
    if self.output_mode == "docs":
        return "openapi.json"
    return f"api_client{self._get_output_extension()}"

def _get_output_extension(self) -> str:
    return {
        "python": ".py",
        "javascript": ".js",
        "typescript": ".ts",
    }.get(self.output_language, ".py")
```

**Sources:** [src/reverse_api/base_engineer.py:106-119]()

## Iterative Testing and Refinement

Client mode includes an iterative testing loop where the LLM attempts to run the generated code and fixes errors. The prompt instructs up to 5 attempts with error analysis.

### Testing Workflow

```mermaid
graph TB
    Generate["Generate Code<br/>Write tool"]
    
    Test["Execute Test<br/>Bash tool<br/>_get_run_command()"]
    
    Result{"Test Result"}
    
    Success["Success<br/>Return result"]
    
    Error["Error Captured<br/>stderr output"]
    
    Analyze["Analyze Error<br/>Text reasoning"]
    
    AttemptCheck{"Attempt < 5?"}
    
    Fix["Fix Code<br/>Write tool (update)"]
    
    GiveUp["Document Failure<br/>Return partial result"]
    
    Generate --> Test
    Test --> Result
    
    Result -->|success| Success
    Result -->|error| Error
    
    Error --> Analyze
    Analyze --> AttemptCheck
    
    AttemptCheck -->|yes| Fix
    AttemptCheck -->|no| GiveUp
    
    Fix --> Test
```

**Sources:** [src/reverse_api/base_engineer.py:234-250](), [src/reverse_api/auto_engineer.py:142-146]()

### Attempt Log Structure

The prompt includes an `<attempt_log>` section for client mode that the LLM populates during iteration:

```
<attempt_log>
For each attempt (up to 5), document:
- Attempt number
- What approach you tried
- What error or issue occurred (if any)
- What you changed for the next attempt
</attempt_log>
```

This structured logging helps the LLM maintain context across iterations and make informed decisions about fixes.

**Sources:** [src/reverse_api/base_engineer.py:383-390]()

### Run Commands

The `_get_run_command()` method provides language-specific test commands:

| Language | Command | Notes |
|----------|---------|-------|
| Python | `python api_client.py` | Direct execution |
| JavaScript | `node api_client.js` | Requires Node.js 18+ |
| TypeScript | `npx tsx api_client.ts` | Auto-downloads tsx |

**Sources:** [src/reverse_api/base_engineer.py:120-127]()

## Usage Tracking and Cost Calculation

The pipeline tracks token usage and calculates costs throughout the analysis process using a 3-tier pricing fallback system.

### Usage Metadata Collection

Both engineer implementations accumulate usage metadata during analysis:

**Claude SDK** ([engineer.py:186-242]()):
```python
if hasattr(message, "usage") and isinstance(message.usage, dict):
    self.usage_metadata.update(message.usage)

# Keys: input_tokens, output_tokens, 
#       cache_creation_input_tokens, cache_read_input_tokens
```

**OpenCode SDK** ([opencode_engineer.py:509-543]()):
```python
# From step-finish part
input_tokens = tokens.get("input", 0)
output_tokens = tokens.get("output", 0)
reasoning_tokens = tokens.get("reasoning", 0)
cache_read = cache.get("read", 0)
cache_write = cache.get("write", 0)

self.usage_metadata["input_tokens"] += input_tokens
self.usage_metadata["output_tokens"] += output_tokens
# ... accumulate all fields
```

**Sources:** [src/reverse_api/engineer.py:186-255](), [src/reverse_api/opencode_engineer.py:509-544]()

### Cost Calculation Flow

```mermaid
graph TB
    Usage["usage_metadata<br/>input/output/cache tokens"]
    
    Calculate["calculate_cost()<br/>pricing.py:203"]
    
    LocalDB["MODEL_PRICING dict<br/>pricing.py:3"]
    
    LiteLLM["LiteLLM package<br/>_get_pricing_from_litellm()"]
    
    Fallback["Claude Sonnet 4.5<br/>default pricing"]
    
    Tier1{"Model in<br/>MODEL_PRICING?"}
    
    Tier2{"LiteLLM<br/>available?"}
    
    Cost["Total Cost USD<br/>per million tokens"]
    
    Usage --> Calculate
    
    Calculate --> Tier1
    
    Tier1 -->|yes| LocalDB
    Tier1 -->|no| Tier2
    
    Tier2 -->|yes| LiteLLM
    Tier2 -->|no| Fallback
    
    LocalDB --> Cost
    LiteLLM --> Cost
    Fallback --> Cost
```

**Sources:** [src/reverse_api/pricing.py:203-244](), [src/reverse_api/pricing.py:3-95](), [src/reverse_api/pricing.py:127-184]()

### Pricing Calculation Formula

The `calculate_cost()` function computes total cost using per-million-token rates:

```python
cost = (
    (input_tokens / 1_000_000 * pricing["input"])
    + (output_tokens / 1_000_000 * pricing["output"])
    + (cache_creation_tokens / 1_000_000 * pricing["cache_creation"])
    + (cache_read_tokens / 1_000_000 * pricing["cache_read"])
    + (reasoning_tokens / 1_000_000 * pricing["reasoning"])
)
```

Token types:
- **input_tokens**: Regular input tokens
- **output_tokens**: Generated output tokens
- **cache_creation_tokens**: Tokens written to prompt cache
- **cache_read_tokens**: Tokens read from prompt cache
- **reasoning_tokens**: Extended thinking tokens (thinking models)

**Sources:** [src/reverse_api/pricing.py:236-243]()

### Model Pricing Database

The local pricing database in `MODEL_PRICING` includes rates ($/million tokens) for:
- Claude models: Sonnet, Opus, Haiku (4.5 series)
- Claude thinking models: Low/Medium/High budget tiers
- Gemini models: Flash, Pro (3.0 series)

Example entry ([pricing.py:4-10]()):
```python
"claude-sonnet-4-5": {
    "input": 3.00,
    "output": 15.00,
    "cache_creation": 3.75,
    "cache_read": 0.30,
    "reasoning": 15.00,
}
```

**Sources:** [src/reverse_api/pricing.py:3-95]()

### 3-Tier Fallback Strategy

The pricing system guarantees cost calculation never fails:

1. **Tier 1 - Local Database**: Check `MODEL_PRICING` dictionary ([pricing.py:229-230]())
2. **Tier 2 - LiteLLM Integration**: Query LiteLLM's `model_cost` database with model name mapping ([pricing.py:231-232]())
3. **Tier 3 - Default Fallback**: Use Claude Sonnet 4.5 pricing ([pricing.py:233-234]())

The LiteLLM integration attempts multiple model name variations using `_LITELLM_MODEL_MAP` to handle different naming conventions (e.g., `claude-sonnet-4-5`, `anthropic.claude-sonnet-4-5`, `claude-3-5-sonnet-20241022`).

**Sources:** [src/reverse_api/pricing.py:203-244](), [src/reverse_api/pricing.py:100-124](), [src/reverse_api/pricing.py:127-184]()

## Message Storage and History

The pipeline persists all interactions for debugging, iteration, and the `/messages` command.

### MessageStore Structure

```mermaid
graph TB
    MessageStore["MessageStore<br/>messages.py"]
    
    MessagesFile["messages/{run_id}.json<br/>timestamped entries"]
    
    Prompt["save_prompt()<br/>analysis prompt text"]
    
    Thinking["save_thinking()<br/>LLM reasoning"]
    
    ToolStart["save_tool_start()<br/>tool name + input"]
    
    ToolResult["save_tool_result()<br/>is_error + output"]
    
    Error["save_error()<br/>error message"]
    
    Result["save_result()<br/>script_path + usage"]
    
    MessageStore --> MessagesFile
    
    Prompt --> MessagesFile
    Thinking --> MessagesFile
    ToolStart --> MessagesFile
    ToolResult --> MessagesFile
    Error --> MessagesFile
    Result --> MessagesFile
```

**Sources:** [src/reverse_api/base_engineer.py:46]()

### Message Entry Format

Each message entry includes:
- **timestamp**: ISO 8601 datetime
- **type**: `prompt`, `thinking`, `tool_start`, `tool_result`, `error`, `result`
- **content**: Type-specific payload

This stored history enables:
1. Debugging failed runs
2. Understanding LLM reasoning
3. Iterative refinement with `@id <run_id>` tag
4. Cost analysis across runs

**Sources:** [src/reverse_api/base_engineer.py:46]()

---

This completes the reverse engineering pipeline documentation, covering the complete flow from HAR file analysis through prompt construction, LLM interaction, code generation, testing, and cost tracking.

---

# Page: Engineering System

# Engineering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chrome-extension/src/shared/capture.ts](chrome-extension/src/shared/capture.ts)
- [src/reverse_api/auto_engineer.py](src/reverse_api/auto_engineer.py)
- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/engineer.py](src/reverse_api/engineer.py)
- [src/reverse_api/opencode_engineer.py](src/reverse_api/opencode_engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



## Purpose and Scope

The Engineering System implements the core reverse engineering logic that transforms HAR files into API client code or OpenAPI specifications. This system provides a multi-tier class hierarchy that enables dual SDK support (Claude and OpenCode) and dual operational modes (standard and auto).

This page covers the overall architecture, class hierarchy, and integration patterns. For detailed documentation of individual engineer implementations, see:
- [BaseEngineer](#5.1) - Abstract base class and common functionality
- [ClaudeEngineer](#5.2) - Claude SDK integration
- [OpenCodeEngineer](#5.3) - OpenCode server integration  
- [Auto Mode Engineers](#5.4) - Browser automation + real-time reverse engineering

For information about browser automation components that work with auto mode engineers, see [Browser System](#6).

## Class Hierarchy and Inheritance Model

The engineering system uses a three-tier inheritance hierarchy that enables progressive specialization:

```mermaid
graph TB
    subgraph "Tier 1: Abstract Base"
        BaseEngineer["BaseEngineer<br/>base_engineer.py"]
    end
    
    subgraph "Tier 2: SDK Integration"
        ClaudeBase["ClaudeEngineer<br/>engineer.py<br/>• Claude Agent SDK<br/>• ClaudeSDKClient<br/>• AssistantMessage/ResultMessage"]
        OpenCodeBase["OpenCodeEngineer<br/>opencode_engineer.py<br/>• httpx AsyncClient<br/>• SSE event streaming<br/>• POST /session/:id/message"]
    end
    
    subgraph "Tier 3: Operational Modes"
        ClaudeStd["ClaudeEngineer<br/>(standard mode)<br/>• Reprocess HAR files<br/>• File operations<br/>• AskUserQuestion tool"]
        OpenCodeStd["OpenCodeEngineer<br/>(standard mode)<br/>• Permission auto-approval<br/>• Event stream parsing<br/>• Tool tracking"]
        ClaudeAuto["ClaudeAutoEngineer<br/>auto_engineer.py<br/>• MCP via SDK options<br/>• npx rae-playwright-mcp<br/>• Browser control"]
        OpenCodeAuto["OpenCodeAutoEngineer<br/>auto_engineer.py<br/>• POST /mcp registration<br/>• DELETE /mcp cleanup<br/>• Dynamic MCP lifecycle"]
    end
    
    BaseEngineer --> ClaudeBase
    BaseEngineer --> OpenCodeBase
    ClaudeBase --> ClaudeStd
    OpenCodeBase --> OpenCodeStd
    ClaudeBase --> ClaudeAuto
    OpenCodeBase --> OpenCodeAuto
```

**Tier 1: Abstract Base** - [`BaseEngineer`](src/reverse_api/base_engineer.py:13-429) defines the interface and common functionality that all engineers must implement. Key responsibilities include file sync management, path resolution, prompt building, and output formatting.

**Tier 2: SDK Integration** - SDK-specific base classes handle communication with AI backends. [`ClaudeEngineer`](src/reverse_api/engineer.py:28-269) uses the Claude Agent SDK with tool execution callbacks, while [`OpenCodeEngineer`](src/reverse_api/opencode_engineer.py:99-544) uses HTTP/SSE for session management and event streaming.

**Tier 3: Operational Modes** - Concrete implementations specialize for either standard mode (reprocessing existing HAR files) or auto mode (browser automation with real-time capture). Auto mode implementations extend their SDK base classes but coordinate with MCP servers for browser control.

Sources: [src/reverse_api/base_engineer.py:1-429](), [src/reverse_api/engineer.py:1-348](), [src/reverse_api/opencode_engineer.py:1-570](), [src/reverse_api/auto_engineer.py:1-580]()

## BaseEngineer Common Functionality

The [`BaseEngineer`](src/reverse_api/base_engineer.py:13-429) abstract class provides SDK-agnostic functionality used by all engineer implementations:

### Initialization and Configuration

```mermaid
graph LR
    Init["__init__<br/>base_engineer.py:16-53"]
    
    Params["Parameters<br/>• run_id<br/>• har_path<br/>• prompt<br/>• model<br/>• output_mode<br/>• output_language<br/>• enable_sync"]
    
    Dirs["Directory Setup<br/>• scripts_dir = get_scripts_dir()<br/>• or docs_dir = get_docs_dir()<br/>• local_scripts_dir (for sync)"]
    
    Components["Component Initialization<br/>• ui = ClaudeUI()<br/>• message_store = MessageStore()<br/>• sync_watcher = FileSyncWatcher()<br/>• usage_metadata = {}"]
    
    Params --> Init
    Init --> Dirs
    Init --> Components
```

The constructor [base_engineer.py:16-53]() accepts parameters that control output generation, sync behavior, and SDK selection. It initializes the appropriate output directory based on `output_mode` (either `scripts_dir` or `docs_dir`), creates UI and message store components, and prepares usage tracking.

Sources: [src/reverse_api/base_engineer.py:16-53]()

### File Synchronization Management

The base class manages optional real-time file synchronization to mirror generated files from the temporary output directory to a local workspace:

| Method | Purpose | Key Actions |
|--------|---------|-------------|
| [`start_sync()`](src/reverse_api/base_engineer.py:54-88) | Initialize and start sync watcher | Generate folder name, get available directory, create `FileSyncWatcher`, register callbacks |
| [`stop_sync()`](src/reverse_api/base_engineer.py:90-98) | Stop sync and cleanup | Call `sync_watcher.stop()`, handle exceptions, reset state |
| [`get_sync_status()`](src/reverse_api/base_engineer.py:100-104) | Query current sync state | Return watcher status dict or None |

The sync mechanism uses [`FileSyncWatcher`](src/reverse_api/sync.py:150-254) from the sync module with debouncing to avoid excessive file operations. Callbacks are registered for sync events and errors, which are displayed via the UI system:

[base_engineer.py:74-78]()
```python
def on_sync(message):
    self.ui.sync_flash(message)

def on_error(message):
    self.ui.sync_error(message)
```

Sources: [src/reverse_api/base_engineer.py:54-104](), [src/reverse_api/sync.py:150-254]()

### Prompt Building System

The [`_build_analysis_prompt()`](src/reverse_api/base_engineer.py:304-424) method constructs comprehensive prompts that guide the LLM through the reverse engineering process:

```mermaid
graph TB
    Build["_build_analysis_prompt()"]
    
    Mode{"output_mode?"}
    
    Docs["_get_docs_instructions()<br/>• OpenAPI 3.0 spec<br/>• Schema inference<br/>• Security schemes<br/>• Tag organization"]
    
    Code["_get_language_instructions()<br/>• Language-specific setup<br/>• Library selection<br/>• Testing requirements<br/>• Error handling"]
    
    Lang{"output_language?"}
    
    Python["Python instructions<br/>• requests library<br/>• Type hints<br/>• Docstrings<br/>• Bot detection handling"]
    
    JS["JavaScript instructions<br/>• ESM modules<br/>• fetch API<br/>• JSDoc comments<br/>• package.json if needed"]
    
    TS["TypeScript instructions<br/>• Strict typing<br/>• Interface definitions<br/>• tsx execution<br/>• package.json required"]
    
    Prompt["Final Prompt<br/>• HAR path<br/>• User prompt<br/>• Output dir<br/>• Tag context<br/>• Iteration hints"]
    
    Build --> Mode
    Mode -->|"docs"| Docs
    Mode -->|"client"| Code
    Code --> Lang
    Lang -->|"python"| Python
    Lang -->|"javascript"| JS
    Lang -->|"typescript"| TS
    Docs --> Prompt
    Python --> Prompt
    JS --> Prompt
    TS --> Prompt
```

The prompt includes:
- **HAR Context**: Path to HAR file and original user prompt [base_engineer.py:318-333]()
- **Mode-Specific Instructions**: Either documentation generation [base_engineer.py:252-302]() or client code generation [base_engineer.py:128-250]()
- **Language-Specific Requirements**: Python uses `requests`, JavaScript uses native `fetch`, TypeScript requires strict typing [base_engineer.py:128-213]()
- **Tag Context**: Information about the run ID, fresh mode, and message history location [base_engineer.py:404-424]()
- **Testing Requirements**: Instructions to test implementation with up to 5 retry attempts [base_engineer.py:234-238]()

Sources: [src/reverse_api/base_engineer.py:106-424]()

### Helper Methods

The base class provides utility methods for output path generation:

| Method | Returns | Purpose |
|--------|---------|---------|
| [`_get_output_extension()`](src/reverse_api/base_engineer.py:106-112) | `".py"`, `".js"`, or `".ts"` | File extension based on `output_language` |
| [`_get_client_filename()`](src/reverse_api/base_engineer.py:114-118) | `"openapi.json"` or `"api_client.{ext}"` | Output filename based on `output_mode` |
| [`_get_run_command()`](src/reverse_api/base_engineer.py:120-126) | `"python api_client.py"`, etc. | Shell command to execute generated client |

Sources: [src/reverse_api/base_engineer.py:106-126]()

## SDK Abstraction: Claude vs OpenCode

The system supports two AI SDK backends with significantly different communication mechanisms:

### Communication Architecture

```mermaid
graph TB
    subgraph "Claude Integration"
        CE["ClaudeEngineer<br/>engineer.py"]
        SDK["ClaudeSDKClient<br/>claude-agent-sdk package"]
        CLI["claude-code CLI<br/>subprocess stdio"]
        
        CE -->|"await client.query()"| SDK
        SDK -->|"stdio transport"| CLI
        CLI -->|"async for message"| SDK
        SDK -->|"AssistantMessage<br/>ResultMessage"| CE
    end
    
    subgraph "OpenCode Integration"
        OE["OpenCodeEngineer<br/>opencode_engineer.py"]
        HTTP["httpx.AsyncClient<br/>base_url: localhost:4096"]
        Server["opencode serve<br/>REST + SSE server"]
        
        OE -->|"POST /session/:id/message"| HTTP
        HTTP -->|"HTTP request"| Server
        Server -->|"SSE: data: {...}"| HTTP
        HTTP -->|"async for line in response.aiter_lines()"| OE
    end
```

**Claude Integration** [engineer.py:156-269]() uses the Claude Agent SDK, which spawns the `claude-code` CLI as a subprocess and communicates via stdio. The SDK handles tool execution, permission management, and message streaming. Engineer receives typed message objects (`AssistantMessage`, `ResultMessage`, `ToolUseBlock`, `ToolResultBlock`).

**OpenCode Integration** [opencode_engineer.py:135-279]() uses direct HTTP calls to a running OpenCode server. The engineer creates sessions via POST requests, sends prompts, and streams events via Server-Sent Events (SSE). Event parsing and tool tracking are implemented manually [opencode_engineer.py:281-544]().

Sources: [src/reverse_api/engineer.py:156-269](), [src/reverse_api/opencode_engineer.py:135-544]()

### Tool Execution Patterns

#### Claude: Declarative Tool Allowlist

[engineer.py:162-177]()
```python
options = ClaudeAgentOptions(
    allowed_tools=[
        "Read", "Write", "Bash", "Glob", "Grep",
        "WebSearch", "WebFetch", "AskUserQuestion",
    ],
    permission_mode="acceptEdits",
    can_use_tool=self._handle_ask_user_question,
    cwd=str(self.scripts_dir.parent.parent),
    model=self.model,
)
```

Claude uses a declarative allowlist with the `can_use_tool` callback for intercepting specific tools like `AskUserQuestion` [engineer.py:31-154](). The callback can modify input parameters or block execution by returning different `behavior` values.

#### OpenCode: Imperative Permission Approval

[opencode_engineer.py:369-394]()
```python
elif event_type == "permission.updated":
    permission_id = properties.get("id")
    # ...
    try:
        perm_response = await client.post(
            f"/session/{self._session_id}/permissions/{permission_id}",
            json={"response": "always"},
        )
```

OpenCode requires explicit approval of permissions via HTTP POST. The engineer auto-approves all permissions by responding with `"always"` to enable autonomous operation [opencode_engineer.py:369-394]().

Sources: [src/reverse_api/engineer.py:31-177](), [src/reverse_api/opencode_engineer.py:369-394]()

### Event Processing Comparison

| Aspect | ClaudeEngineer | OpenCodeEngineer |
|--------|----------------|------------------|
| **Message Loop** | `async for message in client.receive_response()` | `async for line in response.aiter_lines()` |
| **Event Types** | `AssistantMessage`, `ResultMessage`, typed blocks | String events: `"message.part.updated"`, `"session.idle"`, etc. |
| **Tool Detection** | `isinstance(block, ToolUseBlock)` | Parse `event_type == "message.part.updated"` with `part["type"] == "tool"` |
| **Error Handling** | `ResultMessage.is_error` | `event_type == "session.error"` with nested error object |
| **Completion Signal** | `ResultMessage(is_error=False)` | `event_type == "session.idle"` matching session ID |
| **Usage Tracking** | `message.usage` dict | Parse `part["type"] == "step-finish"` for tokens and cost |

Sources: [src/reverse_api/engineer.py:183-268](), [opencode_engineer.py:281-544]()

## Standard Mode vs Auto Mode

The system supports two distinct operational modes that differ in how HAR files are obtained:

### Standard Mode: HAR Reprocessing

```mermaid
sequenceDiagram
    participant CLI
    participant Engineer as "ClaudeEngineer<br/>or OpenCodeEngineer"
    participant HAR as "recording.har<br/>(pre-existing)"
    participant LLM
    participant Output as "api_client.py<br/>or openapi.json"
    
    CLI->>Engineer: run_reverse_engineering(har_path=existing_har)
    Engineer->>Engineer: start_sync() if enabled
    Engineer->>Engineer: _build_analysis_prompt()
    Engineer->>HAR: Read HAR file
    HAR-->>Engineer: Network traffic data
    Engineer->>LLM: Send prompt + HAR analysis request
    
    loop Tool Execution
        LLM->>Engineer: Tool use (Read/Write/Bash)
        Engineer->>Engineer: Execute tool
        Engineer->>Output: Write file
        Engineer->>LLM: Tool result
    end
    
    LLM->>Engineer: Final response
    Engineer->>Engineer: stop_sync()
    Engineer-->>CLI: Result dict with usage
```

In standard mode, the HAR file is provided as input. The engineer's job is purely analysis and code generation. The prompt [base_engineer.py:318-399]() instructs the LLM to:
1. Read and analyze the HAR file
2. Identify authentication patterns
3. Extract request/response patterns
4. Generate client code or documentation
5. Test the implementation (up to 5 attempts)

Sources: [src/reverse_api/engineer.py:276-348](), [src/reverse_api/base_engineer.py:304-424]()

### Auto Mode: Browser + Reverse Engineering

```mermaid
sequenceDiagram
    participant CLI
    participant Engineer as "ClaudeAutoEngineer<br/>or OpenCodeAutoEngineer"
    participant MCP as "rae-playwright-mcp<br/>MCP Server"
    participant Browser as "Playwright Browser"
    participant HAR as "recording.har<br/>(created during run)"
    participant LLM
    participant Output as "api_client.py"
    
    CLI->>Engineer: Create with run_id (no HAR yet)
    Engineer->>Engineer: Calculate expected har_path
    
    alt Claude SDK
        Engineer->>LLM: Query with MCP config in options
        LLM->>MCP: SDK spawns MCP server
    else OpenCode
        Engineer->>MCP: POST /mcp to register server
    end
    
    LLM->>MCP: browser_navigate(url)
    MCP->>Browser: Launch with --run-id flag
    Browser-->>MCP: Network events recorded
    
    loop Browse Phase
        LLM->>MCP: browser_click / browser_type / etc
        MCP->>Browser: Execute action
        LLM->>MCP: browser_network_requests()
        MCP-->>LLM: Current traffic summary
    end
    
    LLM->>MCP: browser_close()
    MCP->>Browser: Close browser
    Browser->>HAR: Save recording.har
    MCP-->>LLM: HAR path returned
    
    LLM->>HAR: Read HAR file
    LLM->>Output: Generate api_client.py
    LLM->>Output: Test implementation
    
    LLM-->>Engineer: Final response
    
    alt OpenCode
        Engineer->>MCP: DELETE /mcp/{name} (cleanup)
    end
    
    Engineer-->>CLI: Result dict with usage
```

Auto mode engineers initialize with a **non-existent HAR path** that will be created by the MCP server [auto_engineer.py:42-55]():

```python
# Calculate expected HAR path - MCP will create it during execution
har_dir = get_har_dir(run_id, output_dir)
har_path = har_dir / "recording.har"
```

The prompt [auto_engineer.py:57-227]() instructs the LLM through a 4-phase workflow:
1. **BROWSE**: Use browser MCP tools to accomplish mission goal
2. **MONITOR**: Periodically call `browser_network_requests()` to observe traffic
3. **CAPTURE**: Call `browser_close()` to save HAR file
4. **REVERSE ENGINEER**: Read HAR and generate production code

Sources: [src/reverse_api/auto_engineer.py:30-366]()

### MCP Integration Differences

#### Claude: Declarative MCP Configuration

[auto_engineer.py:235-260]()
```python
mcp_config = {
    "type": "stdio",
    "command": "npx",
    "args": [
        "rae-playwright-mcp@latest",
        "run-mcp-server",
        "--run-id",
        self.mcp_run_id,
    ],
}

options = ClaudeAgentOptions(
    mcp_servers={"playwright": mcp_config},
    permission_mode="bypassPermissions",
    # ...
)
```

Claude SDK handles MCP server lifecycle automatically. The configuration is passed in `ClaudeAgentOptions`, and the SDK spawns/manages the subprocess.

#### OpenCode: Imperative MCP Lifecycle

[auto_engineer.py:428-455]()
```python
# Manual registration
self.mcp_name = f"playwright-{self._session_id}"
mcp_config = {
    "name": self.mcp_name,
    "config": {
        "type": "local",
        "command": ["npx", "-y", "rae-playwright-mcp@latest", ...],
        "enabled": True,
        "timeout": 30000,
    },
}

mcp_r = await client.post("/mcp", json=mcp_config)
```

OpenCode requires manual registration via `POST /mcp` and cleanup via `DELETE /mcp/{name}` [auto_engineer.py:486-493](). The engineer must track the MCP name and ensure cleanup even if errors occur [auto_engineer.py:570-579]().

Sources: [src/reverse_api/auto_engineer.py:235-260](), [auto_engineer.py:428-493]()

## Integration with Supporting Systems

The engineer classes integrate with several supporting systems to provide complete functionality:

### Pricing Integration

```mermaid
graph LR
    Engineer["ClaudeEngineer<br/>OpenCodeEngineer"]
    
    Usage["usage_metadata<br/>• input_tokens<br/>• output_tokens<br/>• cache_creation_tokens<br/>• cache_read_tokens<br/>• reasoning_tokens"]
    
    Calc["calculate_cost()<br/>pricing.py"]
    
    Fallback["3-Tier Fallback<br/>1. MODEL_PRICING<br/>2. LiteLLM<br/>3. Sonnet 4.5 default"]
    
    Display["UI Display<br/>• Token breakdown<br/>• Cost estimate<br/>• Total USD"]
    
    Engineer --> Usage
    Usage --> Calc
    Calc --> Fallback
    Calc --> Display
```

Both engineers track token usage in the `usage_metadata` dict and calculate costs using [`calculate_cost()`](src/reverse_api/pricing.py:203-244) from the pricing module. The pricing system uses a 3-tier fallback:

1. **Local Pricing DB**: Hardcoded rates for Claude and Gemini models [pricing.py:3-95]()
2. **LiteLLM Integration**: Fallback to LiteLLM's database of 100+ models [pricing.py:127-183]()
3. **Default Rates**: Use Claude Sonnet 4.5 rates if model not found [pricing.py:229-234]()

Claude extracts usage from `message.usage` [engineer.py:186-187](), while OpenCode parses `"step-finish"` events [opencode_engineer.py:509-543]().

Sources: [src/reverse_api/pricing.py:203-244](), [src/reverse_api/engineer.py:225-254](), [src/reverse_api/opencode_engineer.py:509-543]()

### Message Store Integration

All engineers use [`MessageStore`](src/reverse_api/base_engineer.py:46)() to persist conversation history for the `/messages` command:

| Event | Method | Stored Data |
|-------|--------|-------------|
| Prompt sent | `save_prompt(text)` | Full analysis prompt |
| LLM thinking | `save_thinking(text)` | Text blocks from assistant |
| Tool execution | `save_tool_start(name, input)` | Tool name and input parameters |
| Tool result | `save_tool_result(name, is_error, output)` | Execution result or error |
| Final result | `save_result(data)` | Script path, usage metadata |
| Error occurred | `save_error(message)` | Error message |

The message store writes to `{output_dir}/runs/{run_id}/messages.json` and is initialized with the run_id and output_dir [base_engineer.py:46]().

Sources: [src/reverse_api/base_engineer.py:46]()

### UI Integration

Engineers use specialized UI classes for terminal feedback:

- **ClaudeEngineer**: Uses base [`ClaudeUI`](src/reverse_api/base_engineer.py:44)() class
- **OpenCodeEngineer**: Uses specialized [`OpenCodeUI`](src/reverse_api/opencode_engineer.py:119-120)() that extends ClaudeUI with OpenCode-specific displays

Both UI classes provide methods like:
- `header()` - Display run information
- `tool_start()` - Show tool execution
- `tool_result()` - Show tool output
- `thinking()` - Display LLM reasoning (Claude only)
- `update_text()` - Streaming text updates (OpenCode only)
- `success()` - Final success message with paths
- `error()` - Error display

The UI system uses the Rich library for formatted terminal output with colors, spinners, and live displays.

Sources: [src/reverse_api/opencode_engineer.py:119-120]()

## Dispatch Mechanism

The [`run_reverse_engineering()`](src/reverse_api/engineer.py:276-348) function serves as the main entry point that dispatches to the appropriate engineer implementation:

```mermaid
graph TB
    Entry["run_reverse_engineering()<br/>engineer.py:276-348"]
    
    SDK{"sdk parameter?"}
    
    CreateOC["OpenCodeEngineer(<br/>  run_id,<br/>  har_path,<br/>  prompt,<br/>  opencode_provider,<br/>  opencode_model,<br/>  ...)<br/>"]
    
    CreateClaude["ClaudeEngineer(<br/>  run_id,<br/>  har_path,<br/>  prompt,<br/>  model,<br/>  ...)<br/>"]
    
    Sync["engineer.start_sync()<br/>if enable_sync"]
    
    Run["asyncio.run(<br/>  engineer.analyze_and_generate()<br/>)"]
    
    Cleanup["engineer.stop_sync()<br/>(always in finally block)"]
    
    Result["Return result dict<br/>or None"]
    
    Entry --> SDK
    SDK -->|"opencode"| CreateOC
    SDK -->|"claude"| CreateClaude
    CreateOC --> Sync
    CreateClaude --> Sync
    Sync --> Run
    Run --> Cleanup
    Cleanup --> Result
```

The dispatch function:
1. Inspects the `sdk` parameter (`"claude"` or `"opencode"`)
2. Instantiates the appropriate engineer class [engineer.py:303-336]()
3. Starts file sync if enabled [engineer.py:339]()
4. Runs the async `analyze_and_generate()` method [engineer.py:342]()
5. Ensures sync cleanup in finally block [engineer.py:344-345]()

Parameters are passed through to the engineer constructor, including SDK-specific ones like `opencode_provider` and `opencode_model`.

Sources: [src/reverse_api/engineer.py:276-348]()

## Error Handling and Debugging

### OpenCode Error Formatting

OpenCode engineer includes sophisticated error formatting [opencode_engineer.py:30-96]():

```python
def format_error(e: Exception) -> str:
    """Format exception with full details in a pretty, readable format."""
```

The function provides:
- **HTTP Error Context**: Status code, reason phrase, response body (JSON-formatted) [opencode_engineer.py:46-70]()
- **Connection Errors**: Specific messages for connection refused, read errors, timeouts [opencode_engineer.py:72-85]()
- **Debug Mode**: Full traceback when `OPENCODE_DEBUG=1` environment variable is set [opencode_engineer.py:88-94]()

### Debug Logging

OpenCode engineer supports debug logging via environment variable:

[opencode_engineer.py:19-27]()
```python
DEBUG = os.environ.get("OPENCODE_DEBUG", "0") == "1"

def debug_log(msg: str):
    """Print debug message if DEBUG mode is enabled."""
    if DEBUG:
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"[{ts}] [DEBUG] {msg}")
```

Debug logs track:
- Event stream connections [opencode_engineer.py:288-296]()
- Event types received [opencode_engineer.py:338]()
- Session state changes [opencode_engineer.py:346-367]()
- Permission approvals [opencode_engineer.py:384-394]()
- MCP registration/deregistration [opencode_engineer.py:449-491]()

Sources: [src/reverse_api/opencode_engineer.py:19-96]()

### Authentication Handling

OpenCode engineer supports HTTP Basic Auth for protected servers:

[opencode_engineer.py:125-133]()
```python
self.opencode_password = os.environ.get("OPENCODE_SERVER_PASSWORD")
self.opencode_username = os.environ.get("OPENCODE_SERVER_USERNAME", "opencode")

def _get_auth(self) -> httpx.BasicAuth | None:
    if self.opencode_password:
        return httpx.BasicAuth(self.opencode_username, self.opencode_password)
    return None
```

When 401 errors occur, the engineer displays helpful messages directing users to set the environment variable [opencode_engineer.py:152-159]().

Sources: [src/reverse_api/opencode_engineer.py:125-159]()

---

# Page: BaseEngineer

# BaseEngineer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



## Purpose and Scope

`BaseEngineer` is the abstract base class that provides common functionality for all reverse engineering implementations in the system. It handles file synchronization, path management, prompt construction, output formatting, and shared infrastructure for both standard and auto mode operations.

This page documents the base class functionality. For SDK-specific implementations, see [ClaudeEngineer](#5.2) and [OpenCodeEngineer](#5.3). For auto mode extensions, see [Auto Mode Engineers](#5.4).

**Sources:** [src/reverse_api/base_engineer.py:1-430]()

---

## Class Overview

`BaseEngineer` is an abstract class defined in [src/reverse_api/base_engineer.py:13-429]() that establishes the interface and shared functionality for all engineer implementations. It cannot be instantiated directly and requires subclasses to implement the `analyze_and_generate()` method.

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>(Abstract Base Class)"]
    
    subgraph "Managed Components"
        MessageStore["MessageStore<br/>run_id, output_dir"]
        ClaudeUI["ClaudeUI<br/>verbose flag"]
        FileSyncWatcher["FileSyncWatcher<br/>source → dest"]
        UsageMetadata["usage_metadata<br/>dict"]
    end
    
    subgraph "Path Management"
        scripts_dir["scripts_dir<br/>Path"]
        local_scripts_dir["local_scripts_dir<br/>Path | None"]
        har_path["har_path<br/>Path"]
    end
    
    subgraph "Configuration"
        run_id["run_id<br/>str"]
        prompt["prompt<br/>str"]
        model["model<br/>str | None"]
        additional_instructions["additional_instructions<br/>str | None"]
        output_mode["output_mode<br/>str"]
        output_language["output_language<br/>str"]
        enable_sync["enable_sync<br/>bool"]
        sdk["sdk<br/>str"]
        is_fresh["is_fresh<br/>bool"]
    end
    
    BaseEngineer --> MessageStore
    BaseEngineer --> ClaudeUI
    BaseEngineer --> FileSyncWatcher
    BaseEngineer --> UsageMetadata
    BaseEngineer --> scripts_dir
    BaseEngineer --> local_scripts_dir
    BaseEngineer --> har_path
    BaseEngineer --> run_id
    BaseEngineer --> prompt
    BaseEngineer --> model
    BaseEngineer --> additional_instructions
    BaseEngineer --> output_mode
    BaseEngineer --> output_language
    BaseEngineer --> enable_sync
    BaseEngineer --> sdk
    BaseEngineer --> is_fresh
```

**Sources:** [src/reverse_api/base_engineer.py:13-52]()

---

## Initialization and Configuration

### Constructor Parameters

The `__init__` method [src/reverse_api/base_engineer.py:16-52]() accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `run_id` | `str` | *required* | Unique identifier linking browser session, HAR file, and output directory |
| `har_path` | `Path` | *required* | Path to the HAR file to analyze |
| `prompt` | `str` | *required* | User's prompt describing the task |
| `model` | `str \| None` | `None` | LLM model identifier (e.g., "claude-sonnet-4-5") |
| `additional_instructions` | `str \| None` | `None` | Extra instructions appended to the analysis prompt |
| `output_dir` | `str \| None` | `None` | Custom output directory (defaults to system-managed location) |
| `verbose` | `bool` | `True` | Enable detailed UI feedback |
| `enable_sync` | `bool` | `False` | Enable real-time file synchronization to local directory |
| `sdk` | `str` | `"claude"` | SDK backend: "claude" or "opencode" |
| `is_fresh` | `bool` | `False` | If true, ignore previous work and start from scratch |
| `output_language` | `str` | `"python"` | Target language: "python", "javascript", or "typescript" |
| `output_mode` | `str` | `"client"` | Output mode: "client" (API code) or "docs" (OpenAPI spec) |

**Sources:** [src/reverse_api/base_engineer.py:16-30]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant Caller
    participant BaseEngineer
    participant get_scripts_dir
    participant get_docs_dir
    participant MessageStore
    participant ClaudeUI
    
    Caller->>BaseEngineer: __init__(run_id, har_path, ...)
    BaseEngineer->>BaseEngineer: Store parameters
    
    alt output_mode == "docs"
        BaseEngineer->>get_docs_dir: get_docs_dir(run_id, output_dir)
        get_docs_dir-->>BaseEngineer: Path to docs directory
    else output_mode == "client"
        BaseEngineer->>get_scripts_dir: get_scripts_dir(run_id, output_dir)
        get_scripts_dir-->>BaseEngineer: Path to scripts directory
    end
    
    BaseEngineer->>BaseEngineer: scripts_dir = returned path
    BaseEngineer->>ClaudeUI: ClaudeUI(verbose=verbose)
    ClaudeUI-->>BaseEngineer: ui instance
    BaseEngineer->>MessageStore: MessageStore(run_id, output_dir)
    MessageStore-->>BaseEngineer: message_store instance
    BaseEngineer->>BaseEngineer: Initialize sync_watcher = None
    BaseEngineer->>BaseEngineer: Initialize local_scripts_dir = None
    BaseEngineer-->>Caller: Initialized instance
```

**Sources:** [src/reverse_api/base_engineer.py:31-52]()

---

## Path Management System

### Directory Selection Logic

The base class implements output directory selection based on `output_mode` [src/reverse_api/base_engineer.py:38-42]():

- **Client Mode** (`output_mode == "client"`): Uses `get_scripts_dir(run_id, output_dir)` [src/reverse_api/utils.py]()
- **Docs Mode** (`output_mode == "docs"`): Uses `get_docs_dir(run_id, output_dir)` [src/reverse_api/utils.py]()

Both functions create a directory structure that includes the `run_id` for organization.

### Output File Naming

Three helper methods determine output file names based on configuration:

#### `_get_output_extension()`

Returns the file extension for the target language [src/reverse_api/base_engineer.py:106-112]():

```python
{
    "python": ".py",
    "javascript": ".js",
    "typescript": ".ts",
}
```

#### `_get_client_filename()`

Returns the primary output filename [src/reverse_api/base_engineer.py:114-118]():

- **Docs mode**: `"openapi.json"`
- **Client mode**: `f"api_client{extension}"` (e.g., `api_client.py`, `api_client.ts`)

#### `_get_run_command()`

Returns the command to execute the generated client [src/reverse_api/base_engineer.py:120-126]():

| Language | Command |
|----------|---------|
| python | `python api_client.py` |
| javascript | `node api_client.js` |
| typescript | `npx tsx api_client.ts` |

**Sources:** [src/reverse_api/base_engineer.py:106-126]()

---

## File Synchronization

### Real-Time Sync Architecture

The base class provides real-time file synchronization from the system-managed `scripts_dir` to a local working directory using the `FileSyncWatcher` class.

```mermaid
graph LR
    subgraph "Engineer Process"
        scripts_dir["scripts_dir<br/>(System-managed)"]
        BaseEngineer["BaseEngineer"]
        sync_watcher["FileSyncWatcher"]
    end
    
    subgraph "Local Filesystem"
        local_scripts_dir["local_scripts_dir<br/>(User's working dir)"]
    end
    
    subgraph "Watchdog Observer"
        SyncHandler["SyncHandler"]
        ProcessThread["Process Thread<br/>(Debouncing)"]
    end
    
    LLM["LLM"] -->|Writes files| scripts_dir
    scripts_dir -->|Monitors| sync_watcher
    sync_watcher -->|Events| SyncHandler
    SyncHandler -->|Queues| ProcessThread
    ProcessThread -->|Copies| local_scripts_dir
    BaseEngineer -->|Manages| sync_watcher
    sync_watcher -->|Callbacks| ClaudeUI["ClaudeUI<br/>(Feedback)"]
```

**Sources:** [src/reverse_api/base_engineer.py:54-104](), [src/reverse_api/sync.py:150-254]()

### `start_sync()` Method

Initiates real-time synchronization if `enable_sync` is true [src/reverse_api/base_engineer.py:54-88]():

1. **Generate local directory name**: Calls `generate_folder_name(prompt, sdk)` [src/reverse_api/utils.py]() to create a human-readable folder name
2. **Choose base path**: Uses `Path.cwd() / "docs"` for docs mode, `Path.cwd() / "scripts"` for client mode
3. **Get available directory**: Calls `get_available_directory(base_path, base_name)` [src/reverse_api/sync.py:14-30]() to find a non-conflicting path
4. **Create watcher**: Instantiates `FileSyncWatcher` with:
   - `source_dir`: The system-managed `scripts_dir`
   - `dest_dir`: The local directory
   - `on_sync`: Callback to `ui.sync_flash(message)`
   - `on_error`: Callback to `ui.sync_error(message)`
   - `debounce_ms`: 500ms debounce to avoid excessive updates
5. **Start watching**: Calls `sync_watcher.start()` to begin monitoring
6. **Display message**: Shows sync location via `ui.sync_started(str(local_dir))`

**Sources:** [src/reverse_api/base_engineer.py:54-88]()

### `stop_sync()` Method

Gracefully terminates file synchronization [src/reverse_api/base_engineer.py:90-98]():

```mermaid
sequenceDiagram
    participant Engineer as BaseEngineer
    participant Watcher as FileSyncWatcher
    participant Observer as Watchdog Observer
    participant Thread as Process Thread
    
    Engineer->>Watcher: stop()
    Watcher->>Watcher: stop_event.set()
    Watcher->>Watcher: sleep(debounce + 0.1s)
    Watcher->>Watcher: handler.process_pending()
    Watcher->>Observer: stop()
    Observer-->>Watcher: Stopped
    Watcher->>Thread: join(timeout=2)
    Thread-->>Watcher: Joined
    Watcher->>Watcher: _final_sync()
    Note over Watcher: Copy any remaining files
    Watcher-->>Engineer: Stopped
    Engineer->>Engineer: sync_watcher = None
```

The `_final_sync()` operation [src/reverse_api/sync.py:218-237]() ensures all files are copied before termination, comparing modification times to avoid overwriting newer local changes.

**Sources:** [src/reverse_api/base_engineer.py:90-98](), [src/reverse_api/sync.py:194-237]()

### `get_sync_status()` Method

Returns current synchronization state [src/reverse_api/base_engineer.py:100-104]():

```python
{
    "active": True,
    "last_sync": "5s ago",
    "file_count": 3
}
```

Or `None` if sync is not enabled.

**Sources:** [src/reverse_api/base_engineer.py:100-104](), [src/reverse_api/sync.py:239-253]()

---

## Prompt Building

### Language-Specific Instructions

The base class generates detailed, language-specific instructions for API client generation or OpenAPI documentation generation.

```mermaid
graph TB
    _build_analysis_prompt["_build_analysis_prompt()"]
    
    output_mode{"output_mode"}
    output_language{"output_language"}
    
    _get_docs_instructions["_get_docs_instructions()"]
    _get_language_instructions["_get_language_instructions()"]
    
    python_instructions["Python Instructions<br/>- requests library<br/>- Type hints<br/>- Docstrings<br/>- Error handling<br/>- Bot detection handling"]
    
    javascript_instructions["JavaScript Instructions<br/>- ESM modules<br/>- Native fetch / axios<br/>- JSDoc comments<br/>- package.json with type: module"]
    
    typescript_instructions["TypeScript Instructions<br/>- Strict typing<br/>- Interfaces for all types<br/>- tsx for execution<br/>- package.json with dev deps"]
    
    openapi_instructions["OpenAPI Instructions<br/>- OpenAPI 3.0 format<br/>- Endpoint documentation<br/>- Schema definitions<br/>- Authentication schemes<br/>- Example values"]
    
    base_prompt["Base Prompt Assembly<br/>- HAR path<br/>- User prompt<br/>- Output directory<br/>- AskUserQuestion note<br/>- Analysis steps"]
    
    tag_context["Tag Context<br/>- @id run_id<br/>- Fresh mode flag<br/>- Message history location"]
    
    final_prompt["Final Prompt"]
    
    _build_analysis_prompt --> output_mode
    output_mode -->|"docs"| _get_docs_instructions
    output_mode -->|"client"| _get_language_instructions
    
    _get_docs_instructions --> openapi_instructions
    
    _get_language_instructions --> output_language
    output_language -->|"python"| python_instructions
    output_language -->|"javascript"| javascript_instructions
    output_language -->|"typescript"| typescript_instructions
    
    openapi_instructions --> base_prompt
    python_instructions --> base_prompt
    javascript_instructions --> base_prompt
    typescript_instructions --> base_prompt
    
    base_prompt --> tag_context
    tag_context --> final_prompt
```

**Sources:** [src/reverse_api/base_engineer.py:304-424]()

### `_get_language_instructions()` Method

Generates language-specific instructions [src/reverse_api/base_engineer.py:128-250]():

#### Python Instructions

- Use `requests` library as default
- Include type hints and docstrings
- Implement error handling with try-except
- Add logging for debugging
- Test with `python api_client.py`
- Up to 5 fix attempts
- Switch to Playwright with CDP if bot detection is encountered

#### JavaScript Instructions

- Use ES2022+ with ESM modules (import/export)
- Use native `fetch` API (Node.js 18+) or `axios` for advanced features
- JSDoc comments for type documentation
- Generate `package.json` with `"type": "module"`
- Test with `node api_client.js`
- Up to 5 fix attempts

#### TypeScript Instructions

- Strict typing enabled
- Define interfaces for all request/response types
- Use native `fetch` or `axios`
- Generate `package.json` with `tsx`, `typescript`, `@types/node` as devDependencies
- Test with `npx tsx api_client.ts`
- Up to 5 fix attempts

**Sources:** [src/reverse_api/base_engineer.py:128-250]()

### `_get_docs_instructions()` Method

Generates OpenAPI documentation instructions [src/reverse_api/base_engineer.py:252-302]():

Key requirements:
- OpenAPI 3.0.0 format compliance
- All HTTP methods, parameters, and request/response schemas
- JSON Schema format with `$ref` for shared components
- Security schemes for authentication
- Logical endpoint grouping with tags
- AI-inferred descriptions and constraints
- Example values from HAR data
- Supplementary README.md with:
  - Authentication flow
  - Base URL and versioning
  - Common use cases
  - Rate limiting information

Output targets:
- API documentation portals (Swagger UI, Redoc, Stoplight)
- Code generation tools (OpenAPI Generator, swagger-codegen)
- API testing tools (Postman, Insomnia)
- Contract testing and validation

**Sources:** [src/reverse_api/base_engineer.py:252-302]()

### `_build_analysis_prompt()` Method

Assembles the complete analysis prompt [src/reverse_api/base_engineer.py:304-424]():

**Prompt Structure:**

1. **Base Context**
   - HAR file path
   - User's original prompt
   - Output directory location
   - Note about `AskUserQuestion` tool availability

2. **Analysis Tasks**
   - Read and analyze HAR file
   - Identify authentication patterns
   - Extract request/response patterns
   - Ask clarifying questions when needed

3. **Language/Mode-Specific Instructions**
   - Calls `_get_docs_instructions()` or `_get_language_instructions()`

4. **Scratchpad Section**
   - Plan API endpoints
   - Note authentication mechanism
   - Identify patterns
   - Plan structure
   - Consider issues (rate limiting, versioning)
   - Python-specific: Decide if `requests` suffices or Playwright needed

5. **Attempt Log** (client mode only)
   - Document up to 5 attempts
   - Track approach, errors, and changes

6. **Additional Instructions** (if provided)
   - Appended verbatim

7. **Tag Context**
   - `@id <run_id>` with mode indicator
   - HAR and scripts directory locations
   - Message history location
   - Fresh mode flag
   - Note about iterative refinement vs. fresh start

**Sources:** [src/reverse_api/base_engineer.py:304-424]()

---

## Output Formatting

### Output File Configuration

The base class determines output filenames and execution commands based on configuration:

| Configuration | Client Filename | Docs Filename | Run Command |
|---------------|----------------|---------------|-------------|
| `output_language="python"`, `output_mode="client"` | `api_client.py` | N/A | `python api_client.py` |
| `output_language="javascript"`, `output_mode="client"` | `api_client.js` | N/A | `node api_client.js` |
| `output_language="typescript"`, `output_mode="client"` | `api_client.ts` | N/A | `npx tsx api_client.ts` |
| `output_mode="docs"` | N/A | `openapi.json` | N/A |

All modes also generate:
- `README.md` - Documentation explaining the API or client usage
- Additional files as needed (e.g., `package.json` for JS/TS, `examples.md` for OpenAPI)

**Sources:** [src/reverse_api/base_engineer.py:106-126]()

### Usage Metadata

The base class initializes `usage_metadata` as an empty dictionary [src/reverse_api/base_engineer.py:45](). Subclasses populate this with:

- Token counts (input, output, cache creation, cache read, reasoning)
- Cost calculations
- Model information
- Timing data

This metadata is used by the [Pricing System](#7.3) and displayed in the CLI after execution.

**Sources:** [src/reverse_api/base_engineer.py:45]()

---

## Abstract Interface

### `analyze_and_generate()` Method

The only abstract method that subclasses must implement [src/reverse_api/base_engineer.py:426-429]():

```python
@abstractmethod
async def analyze_and_generate(self) -> dict[str, Any] | None:
    """Run the reverse engineering analysis. Must be implemented by subclasses."""
    pass
```

**Return Value:**

Implementations should return a dictionary containing:

| Key | Type | Description |
|-----|------|-------------|
| `success` | `bool` | Whether the operation succeeded |
| `scripts_dir` | `Path` | Location of generated files |
| `local_scripts_dir` | `Path \| None` | Local sync directory (if sync enabled) |
| `usage` | `dict` | Token usage and cost information |
| `message` | `str` | Summary message |
| Any additional SDK-specific fields | | |

Or `None` if the operation failed.

**Subclass Implementations:**

- [ClaudeEngineer](#5.2): Uses Claude Agent SDK with tools and streaming
- [OpenCodeEngineer](#5.3): Uses OpenCode Server REST API with SSE events
- [ClaudeAutoEngineer](#5.4): Adds MCP integration for browser control
- [OpenCodeAutoEngineer](#5.4): Adds MCP via HTTP POST registration

**Sources:** [src/reverse_api/base_engineer.py:426-429]()

---

## Integration with Support Systems

### MessageStore Integration

The base class creates a `MessageStore` instance [src/reverse_api/base_engineer.py:46]() that:

- Stores conversation messages for the run
- Enables the `/messages <run_id>` command [src/reverse_api/cli.py]()
- Provides context for iterative refinement with `@id` tags
- Persists to `{output_dir}/{run_id}/messages.json`

See [Session Management](#7.2) for details.

### ClaudeUI Integration

The base class creates a `ClaudeUI` instance [src/reverse_api/base_engineer.py:44]() for user feedback:

- `ui.sync_flash(message)` - Display file sync notifications
- `ui.sync_error(message)` - Display sync errors
- `ui.sync_started(path)` - Display sync start notification

See [User Interface Components](#7.5) for full UI capabilities.

### Pricing Integration

While `BaseEngineer` doesn't directly use the pricing system, it initializes `usage_metadata` [src/reverse_api/base_engineer.py:45]() which subclasses populate using:

```python
from .pricing import calculate_cost

cost = calculate_cost(
    model_id=self.model,
    input_tokens=usage.input_tokens,
    output_tokens=usage.output_tokens,
    cache_creation_tokens=usage.cache_creation_input_tokens,
    cache_read_tokens=usage.cache_read_input_tokens,
)
```

See [Pricing System](#7.3) for the 3-tier fallback mechanism.

**Sources:** [src/reverse_api/base_engineer.py:44-46](), [src/reverse_api/pricing.py:203-244]()

---

## Summary

`BaseEngineer` provides a robust foundation for reverse engineering implementations by handling:

1. **Configuration Management** - Flexible initialization with support for multiple modes, languages, and SDKs
2. **Path Management** - Automatic directory selection and file naming based on output mode
3. **File Synchronization** - Real-time mirroring to local directories with debouncing and conflict avoidance
4. **Prompt Engineering** - Language-specific and mode-specific instruction generation
5. **Output Formatting** - Consistent file naming and execution command generation
6. **Infrastructure Integration** - Seamless connection to message storage, UI feedback, and pricing systems

The abstract `analyze_and_generate()` method allows subclasses to implement SDK-specific analysis while inheriting all common functionality.

**Sources:** [src/reverse_api/base_engineer.py:1-430]()

---

# Page: ClaudeEngineer

# ClaudeEngineer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/engineer.py](src/reverse_api/engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



## Purpose and Scope

`ClaudeEngineer` is a concrete implementation of the reverse engineering pipeline that uses the Claude Agent SDK for AI-powered analysis of HAR files. It extends [`BaseEngineer`](#5.1) to provide Claude-specific functionality including SDK client management, tool execution handling, interactive user questioning, and streaming message processing.

For the OpenCode-based implementation using HTTP/SSE communication, see [OpenCodeEngineer](#5.3). For auto mode implementations that integrate MCP for browser control, see [Auto Mode Engineers](#5.4).

---

## Class Architecture

`ClaudeEngineer` is defined in [src/reverse_api/engineer.py:28-269]() and inherits from `BaseEngineer`. It implements the abstract `analyze_and_generate()` method using the Claude Agent SDK's async client interface.

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>(base_engineer.py)"]
    ClaudeEngineer["ClaudeEngineer<br/>(engineer.py:28)"]
    ClaudeSDKClient["ClaudeSDKClient<br/>(claude-agent-sdk)"]
    ClaudeAgentOptions["ClaudeAgentOptions<br/>SDK configuration"]
    
    BaseEngineer -->|"extends"| ClaudeEngineer
    ClaudeEngineer -->|"creates"| ClaudeAgentOptions
    ClaudeEngineer -->|"instantiates"| ClaudeSDKClient
    
    subgraph "Inherited from BaseEngineer"
        scripts_dir["scripts_dir: Path"]
        message_store["message_store: MessageStore"]
        ui["ui: ClaudeUI"]
        sync_watcher["sync_watcher: FileSyncWatcher"]
        _build_analysis_prompt["_build_analysis_prompt()"]
        start_sync["start_sync()"]
        stop_sync["stop_sync()"]
    end
    
    subgraph "ClaudeEngineer Specific"
        analyze_and_generate["analyze_and_generate()"]
        _handle_ask_user_question["_handle_ask_user_question()"]
        usage_metadata["usage_metadata: dict"]
    end
    
    ClaudeEngineer -.->|"uses"| scripts_dir
    ClaudeEngineer -.->|"uses"| message_store
    ClaudeEngineer -.->|"uses"| ui
    ClaudeEngineer -.->|"uses"| sync_watcher
    ClaudeEngineer -.->|"calls"| _build_analysis_prompt
    
    ClaudeEngineer -->|"implements"| analyze_and_generate
    ClaudeEngineer -->|"implements"| _handle_ask_user_question
    ClaudeEngineer -->|"tracks"| usage_metadata
```

**Sources:** [src/reverse_api/engineer.py:28-269](), [src/reverse_api/base_engineer.py:13-429]()

---

## Initialization and Configuration

`ClaudeEngineer` initialization is handled by the `run_reverse_engineering()` function, which serves as a factory that dispatches to either `ClaudeEngineer` or `OpenCodeEngineer` based on the `sdk` parameter.

```mermaid
graph LR
    run_reverse_engineering["run_reverse_engineering()<br/>(engineer.py:276)"]
    sdk_check{{"sdk == 'opencode'?"}}
    ClaudeEngineer["ClaudeEngineer()"]
    OpenCodeEngineer["OpenCodeEngineer()"]
    start_sync["engineer.start_sync()"]
    analyze["asyncio.run(analyze_and_generate())"]
    stop_sync["engineer.stop_sync()"]
    
    run_reverse_engineering --> sdk_check
    sdk_check -->|"No"| ClaudeEngineer
    sdk_check -->|"Yes"| OpenCodeEngineer
    ClaudeEngineer --> start_sync
    OpenCodeEngineer --> start_sync
    start_sync --> analyze
    analyze --> stop_sync
```

### Constructor Parameters

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `run_id` | `str` | Unique session identifier | Required |
| `har_path` | `Path` | Path to HAR file for analysis | Required |
| `prompt` | `str` | User's original prompt/task description | Required |
| `model` | `str \| None` | Claude model ID (e.g., "claude-sonnet-4-5") | `None` |
| `additional_instructions` | `str \| None` | Extra instructions appended to prompt | `None` |
| `output_dir` | `str \| None` | Custom output directory | `None` |
| `verbose` | `bool` | Enable verbose console output | `True` |
| `enable_sync` | `bool` | Enable real-time file synchronization | `False` |
| `sdk` | `str` | SDK identifier (always "claude" for this class) | `"claude"` |
| `is_fresh` | `bool` | Ignore previous scripts, start from scratch | `False` |
| `output_language` | `str` | Target language: "python", "javascript", "typescript" | `"python"` |
| `output_mode` | `str` | Output mode: "client" or "docs" | `"client"` |

**Sources:** [src/reverse_api/base_engineer.py:16-52](), [src/reverse_api/engineer.py:276-347]()

---

## SDK Integration and Options

`ClaudeEngineer` configures the Claude Agent SDK via `ClaudeAgentOptions`, which controls tool permissions, working directory, and model selection.

```mermaid
graph TB
    analyze_and_generate["analyze_and_generate()"]
    ClaudeAgentOptions["ClaudeAgentOptions<br/>(engineer.py:162)"]
    ClaudeSDKClient["ClaudeSDKClient<br/>async context manager"]
    client_query["client.query(prompt)"]
    receive_response["client.receive_response()"]
    
    analyze_and_generate --> ClaudeAgentOptions
    
    subgraph "ClaudeAgentOptions Configuration"
        allowed_tools["allowed_tools:<br/>['Read', 'Write', 'Bash', 'Glob',<br/>'Grep', 'WebSearch', 'WebFetch',<br/>'AskUserQuestion']"]
        permission_mode["permission_mode:<br/>'acceptEdits'"]
        can_use_tool["can_use_tool:<br/>_handle_ask_user_question"]
        cwd["cwd:<br/>scripts_dir.parent.parent"]
        model["model:<br/>self.model"]
    end
    
    ClaudeAgentOptions --> allowed_tools
    ClaudeAgentOptions --> permission_mode
    ClaudeAgentOptions --> can_use_tool
    ClaudeAgentOptions --> cwd
    ClaudeAgentOptions --> model
    
    ClaudeAgentOptions -->|"passed to"| ClaudeSDKClient
    ClaudeSDKClient --> client_query
    ClaudeSDKClient --> receive_response
```

### Tool Permissions

The `permission_mode` is set to `"acceptEdits"` at [engineer.py:173](), which means:
- File system operations (`Read`, `Write`) are automatically allowed
- `Bash` commands execute without confirmation
- The `can_use_tool` callback intercepts `AskUserQuestion` for interactive prompts
- All other tools default to "allow" behavior

### Working Directory

The `cwd` is set to `scripts_dir.parent.parent` at [engineer.py:175](), which resolves to the project root. This ensures the agent can access the entire project structure, not just the output directory.

**Sources:** [src/reverse_api/engineer.py:162-177]()

---

## Execution Flow

The `analyze_and_generate()` method orchestrates the complete reverse engineering workflow.

```mermaid
sequenceDiagram
    participant Caller
    participant analyze_and_generate
    participant UI as ClaudeUI
    participant MessageStore
    participant SDK as ClaudeSDKClient
    participant Pricing
    
    Caller->>analyze_and_generate: call
    analyze_and_generate->>UI: header(run_id, prompt, model, sdk)
    analyze_and_generate->>UI: start_analysis()
    analyze_and_generate->>MessageStore: save_prompt()
    
    analyze_and_generate->>SDK: ClaudeSDKClient(options)
    analyze_and_generate->>SDK: query(prompt)
    
    loop Message Streaming
        SDK->>analyze_and_generate: AssistantMessage
        
        alt ToolUseBlock
            analyze_and_generate->>UI: tool_start(name, input)
            analyze_and_generate->>MessageStore: save_tool_start()
        else ToolResultBlock
            analyze_and_generate->>UI: tool_result(name, is_error, output)
            analyze_and_generate->>MessageStore: save_tool_result()
        else TextBlock
            analyze_and_generate->>UI: thinking(text)
            analyze_and_generate->>MessageStore: save_thinking()
        end
        
        alt Usage Metadata Available
            analyze_and_generate->>analyze_and_generate: update usage_metadata
        end
    end
    
    SDK->>analyze_and_generate: ResultMessage
    
    alt Success
        analyze_and_generate->>Pricing: calculate_cost()
        Pricing-->>analyze_and_generate: cost_usd
        analyze_and_generate->>UI: success(script_path, local_path)
        analyze_and_generate->>UI: display usage breakdown
        analyze_and_generate->>MessageStore: save_result()
        analyze_and_generate-->>Caller: result dict
    else Error
        analyze_and_generate->>UI: error(message)
        analyze_and_generate->>MessageStore: save_error()
        analyze_and_generate-->>Caller: None
    end
```

**Sources:** [src/reverse_api/engineer.py:156-269]()

---

## Message Processing

The SDK returns an async stream of messages that `ClaudeEngineer` processes to display progress and store history.

### Message Types

| Message Type | Blocks/Content | Purpose |
|--------------|----------------|---------|
| `AssistantMessage` | `ToolUseBlock`, `ToolResultBlock`, `TextBlock` | Agent's actions and reasoning |
| `ResultMessage` | `result`, `is_error` | Final outcome or error |

### Block Processing

```python
async for message in client.receive_response():
    if hasattr(message, "usage") and isinstance(message.usage, dict):
        self.usage_metadata.update(message.usage)  # Line 187
    
    if isinstance(message, AssistantMessage):
        for block in message.content:
            if isinstance(block, ToolUseBlock):
                self.ui.tool_start(block.name, block.input)
                self.message_store.save_tool_start(block.name, block.input)
            elif isinstance(block, ToolResultBlock):
                # Extract output from block (lines 200-206)
                self.ui.tool_result(tool_name, is_error, output)
                self.message_store.save_tool_result(tool_name, is_error, output)
            elif isinstance(block, TextBlock):
                self.ui.thinking(block.text)
                self.message_store.save_thinking(block.text)
```

**Sources:** [src/reverse_api/engineer.py:184-214]()

---

## Interactive User Questions

The `_handle_ask_user_question()` method enables the agent to ask clarifying questions during analysis using the `AskUserQuestion` tool.

```mermaid
graph TB
    can_use_tool["can_use_tool callback<br/>(engineer.py:174)"]
    _handle_ask_user_question["_handle_ask_user_question()<br/>(engineer.py:31)"]
    tool_check{{"tool_name ==<br/>'AskUserQuestion'?"}}
    default_allow["return {behavior: 'allow'}"]
    
    process_questions["Process questions array"]
    question_type{{"multiSelect?"}}
    
    checkbox["questionary.checkbox()<br/>multi-select UI"]
    select["questionary.select()<br/>single-select UI"]
    text["questionary.text()<br/>text input UI"]
    
    format_answer["Format answer string"]
    return_response["return {behavior: 'allow',<br/>updatedInput: {...}}"]
    
    can_use_tool --> _handle_ask_user_question
    _handle_ask_user_question --> tool_check
    
    tool_check -->|"No"| default_allow
    tool_check -->|"Yes"| process_questions
    
    process_questions --> question_type
    
    question_type -->|"Yes"| checkbox
    question_type -->|"No (single)"| select
    select -->|"no options"| text
    checkbox -->|"no options"| text
    
    checkbox --> format_answer
    select --> format_answer
    text --> format_answer
    
    format_answer --> return_response
```

### Question Structure

Each question in the `questions` array can have:

| Field | Type | Purpose |
|-------|------|---------|
| `question` | `str` | The question text |
| `header` | `str` | Optional context/explanation |
| `options` | `list` | List of choice objects with `label` and `description` |
| `multiSelect` | `bool` | Whether multiple choices are allowed |

### UI Styling

The interaction uses `questionary` with custom styling from [tui.py]() theme constants:
- `THEME_PRIMARY` for highlighted/selected items
- `THEME_SECONDARY` for question text
- Pointer and selection indicators use primary color

**Sources:** [src/reverse_api/engineer.py:31-154](), [src/reverse_api/tui.py]()

---

## Cost Tracking

`ClaudeEngineer` tracks token usage and calculates costs using the shared pricing module.

```mermaid
graph LR
    usage_metadata["usage_metadata: dict<br/>(engineer.py:188)"]
    
    subgraph "Token Types"
        input_tokens["input_tokens"]
        output_tokens["output_tokens"]
        cache_creation["cache_creation_input_tokens"]
        cache_read["cache_read_input_tokens"]
    end
    
    calculate_cost["calculate_cost()<br/>(pricing.py:203)"]
    
    subgraph "3-Tier Pricing Lookup"
        local_db["MODEL_PRICING<br/>local dict"]
        litellm["LiteLLM package<br/>(optional)"]
        fallback["Claude Sonnet 4.5<br/>default"]
    end
    
    display_usage["UI: display usage breakdown<br/>(engineer.py:245-254)"]
    
    usage_metadata --> input_tokens
    usage_metadata --> output_tokens
    usage_metadata --> cache_creation
    usage_metadata --> cache_read
    
    input_tokens --> calculate_cost
    output_tokens --> calculate_cost
    cache_creation --> calculate_cost
    cache_read --> calculate_cost
    
    calculate_cost --> local_db
    local_db -->|"not found"| litellm
    litellm -->|"not found"| fallback
    
    calculate_cost -->|"cost_usd"| display_usage
```

### Usage Display

The cost breakdown is displayed at [engineer.py:245-254]():

```
Usage:
  input: 12,345 tokens
  cache creation: 5,678 tokens
  cache read: 1,234 tokens
  output: 890 tokens
  total cost: $0.0234
```

The `estimated_cost_usd` is added to `usage_metadata` at [engineer.py:242]() and included in the result dictionary returned to the caller.

**Sources:** [src/reverse_api/engineer.py:226-261](), [src/reverse_api/pricing.py:203-244]()

---

## Integration with File Sync

`ClaudeEngineer` inherits sync functionality from `BaseEngineer`, which coordinates with `FileSyncWatcher` for real-time file mirroring.

```mermaid
graph TB
    run_reverse_engineering["run_reverse_engineering()"]
    engineer_start_sync["engineer.start_sync()"]
    BaseEngineer_start_sync["BaseEngineer.start_sync()<br/>(base_engineer.py:54)"]
    
    get_available_directory["get_available_directory()<br/>(sync.py:14)"]
    FileSyncWatcher["FileSyncWatcher<br/>(sync.py:150)"]
    
    analyze_and_generate["analyze_and_generate()"]
    SDK_writes_files["SDK writes files to scripts_dir"]
    
    SyncHandler["SyncHandler<br/>watchdog event handler"]
    local_scripts_dir["local_scripts_dir<br/>./scripts/{folder_name}"]
    
    stop_sync["engineer.stop_sync()"]
    final_sync["_final_sync()<br/>ensure all files copied"]
    
    run_reverse_engineering -->|"if enable_sync"| engineer_start_sync
    engineer_start_sync --> BaseEngineer_start_sync
    BaseEngineer_start_sync --> get_available_directory
    get_available_directory --> FileSyncWatcher
    FileSyncWatcher --> SyncHandler
    
    run_reverse_engineering --> analyze_and_generate
    analyze_and_generate --> SDK_writes_files
    SDK_writes_files -.->|"detects changes"| SyncHandler
    SyncHandler -.->|"mirrors to"| local_scripts_dir
    
    analyze_and_generate -->|"finally"| stop_sync
    stop_sync --> final_sync
    final_sync -->|"ensures complete"| local_scripts_dir
```

### Sync Callbacks

`BaseEngineer` provides callbacks at [base_engineer.py:74-78]():

```python
def on_sync(message):
    self.ui.sync_flash(message)

def on_error(message):
    self.ui.sync_error(message)
```

These callbacks display brief flash messages when files are synced or errors occur, providing live feedback during code generation.

**Sources:** [src/reverse_api/base_engineer.py:54-98](), [src/reverse_api/sync.py:150-253](), [src/reverse_api/engineer.py:338-345]()

---

## Error Handling

`ClaudeEngineer` implements comprehensive error handling at multiple levels:

### SDK Connection Errors

```python
except Exception as e:
    self.ui.error(str(e))
    self.message_store.save_error(str(e))
    self.ui.console.print("\n[dim]Make sure Claude Code CLI is installed: npm install -g @anthropic-ai/claude-code[/dim]")
    return None
```

This catch-all at [engineer.py:263-267]() handles SDK initialization failures and provides installation instructions.

### Tool Execution Errors

Tool errors are detected via `ToolResultBlock.is_error` at [engineer.py:197]() and displayed with error styling through `ui.tool_result()`.

### User Question Cancellation

If the user cancels a question with Ctrl+C, the handler catches `KeyboardInterrupt` at [engineer.py:145]() and returns an empty answer string, allowing the agent to continue.

**Sources:** [src/reverse_api/engineer.py:145-147](), [engineer.py:197-210](), [engineer.py:263-267]()

---

## Output Generation

Based on the `output_mode` parameter, `ClaudeEngineer` generates either API client code or OpenAPI documentation.

### Client Mode (`output_mode="client"`)

Generates executable code in the target language:

| Language | Filename | Run Command |
|----------|----------|-------------|
| Python | `api_client.py` | `python api_client.py` |
| JavaScript | `api_client.js` | `node api_client.js` |
| TypeScript | `api_client.ts` | `npx tsx api_client.ts` |

The agent is instructed to test the code up to 5 times and fix any issues before completing.

### Docs Mode (`output_mode="docs"`)

Generates OpenAPI 3.0 specification:
- **Primary:** `openapi.json` - Complete API specification
- **Supplementary:** `README.md` - Human-readable documentation
- **Optional:** `examples.md` - Curl examples and usage patterns

The prompt instructs the agent to infer meaningful descriptions, organize endpoints into tags, and document authentication schemes.

**Sources:** [src/reverse_api/base_engineer.py:106-127](), [base_engineer.py:128-250](), [base_engineer.py:252-302](), [base_engineer.py:304-424]()

---

## Usage Example

```python
from pathlib import Path
from reverse_api.engineer import run_reverse_engineering

result = run_reverse_engineering(
    run_id="abc123",
    har_path=Path("./output/abc123/recording.har"),
    prompt="Reverse engineer the login and checkout API calls",
    model="claude-sonnet-4-5",
    sdk="claude",
    enable_sync=True,
    output_language="python",
    output_mode="client"
)

if result:
    print(f"Script: {result['script_path']}")
    print(f"Cost: ${result['usage']['estimated_cost_usd']:.4f}")
```

The function handles:
1. Engineer instantiation
2. Sync watcher startup
3. Async execution of `analyze_and_generate()`
4. Sync watcher cleanup (even on error)

**Sources:** [src/reverse_api/engineer.py:276-347]()

---

# Page: OpenCodeEngineer

# OpenCodeEngineer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/opencode_engineer.py](src/reverse_api/opencode_engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



## Overview

`OpenCodeEngineer` is a reverse engineering implementation that communicates with an OpenCode server via HTTP REST API and Server-Sent Events (SSE) for streaming responses. It extends `BaseEngineer` to provide HTTP-based AI agent functionality as an alternative to the Claude SDK-based implementation.

For information about the Claude SDK-based implementation, see [ClaudeEngineer](#5.2). For the base class functionality shared between implementations, see [BaseEngineer](#5.1). For auto mode variants with MCP browser integration, see [Auto Mode Engineers](#5.4).

**Sources:** [src/reverse_api/opencode_engineer.py:1-5](), [src/reverse_api/opencode_engineer.py:99-100]()

---

## Class Hierarchy and Inheritance

`OpenCodeEngineer` extends `BaseEngineer` to implement HTTP-based communication with an OpenCode server. The inheritance provides file synchronization, path management, prompt building, and output formatting, while `OpenCodeEngineer` adds HTTP/SSE client logic, event streaming, and session management.

### Class Structure Diagram

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>(base_engineer.py)"]
    OpenCodeEngineer["OpenCodeEngineer<br/>(opencode_engineer.py)"]
    OpenCodeUI["OpenCodeUI<br/>(opencode_ui.py)"]
    MessageStore["MessageStore<br/>(messages.py)"]
    FileSyncWatcher["FileSyncWatcher<br/>(sync.py)"]
    httpx["httpx.AsyncClient"]
    
    BaseEngineer -->|"extends"| OpenCodeEngineer
    OpenCodeEngineer -->|"uses"| OpenCodeUI
    OpenCodeEngineer -->|"uses"| httpx
    BaseEngineer -->|"uses"| MessageStore
    BaseEngineer -->|"uses"| FileSyncWatcher
    
    BaseEngineer -->|"provides"| Shared["Shared Functionality<br/>- start_sync()<br/>- stop_sync()<br/>- _build_analysis_prompt()<br/>- _get_client_filename()"]
    
    OpenCodeEngineer -->|"implements"| Specific["OpenCode-Specific<br/>- analyze_and_generate()<br/>- _stream_events()<br/>- _handle_part_update()<br/>- _get_auth()"]
```

**Sources:** [src/reverse_api/opencode_engineer.py:99-133](), [src/reverse_api/base_engineer.py:13-53]()

---

## Initialization and Configuration

### Constructor Parameters

The `OpenCodeEngineer` constructor accepts all `BaseEngineer` parameters plus OpenCode-specific configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `opencode_provider` | `str` | `"anthropic"` | LLM provider ID (anthropic, openai, google) |
| `opencode_model` | `str` | `"claude-opus-4-5"` | Model identifier or short name |
| `run_id` | `str` | Required | Unique identifier for the run |
| `har_path` | `Path` | Required | Path to HAR file to analyze |
| `prompt` | `str` | Required | User's reverse engineering prompt |
| `model` | `str \| None` | `None` | Legacy model parameter (unused) |
| `verbose` | `bool` | `True` | Enable UI output |

### Model Name Mapping

The `MODEL_MAP` dictionary provides short aliases for full Anthropic model IDs:

| Short Name | Full Model ID |
|------------|---------------|
| `sonnet` | `claude-sonnet-4-5` |
| `opus` | `claude-opus-4-5` |
| `haiku` | `claude-haiku-4-5` |

**Sources:** [src/reverse_api/opencode_engineer.py:111-128](), [src/reverse_api/opencode_engineer.py:104-109]()

### Authentication Configuration

Authentication is configured via environment variables:

- `OPENCODE_SERVER_PASSWORD`: Password for HTTP Basic Auth (required if server uses auth)
- `OPENCODE_SERVER_USERNAME`: Username for HTTP Basic Auth (defaults to `"opencode"`)

The `_get_auth()` method returns an `httpx.BasicAuth` object if password is configured:

**Sources:** [src/reverse_api/opencode_engineer.py:125-133]()

---

## HTTP Communication Architecture

### Base URL and Endpoints

The OpenCode server runs on `http://127.0.0.1:4096` by default. Key endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/global/health` | GET | Health check and server status |
| `/session` | POST | Create new session |
| `/session/:id/message` | POST | Send prompt to session |
| `/session/:id/message` | GET | Retrieve session messages |
| `/session/:id/permissions/:id` | POST | Respond to permission request |
| `/event` | GET (SSE) | Stream real-time events |

**Sources:** [src/reverse_api/opencode_engineer.py:102](), [src/reverse_api/opencode_engineer.py:148-195]()

### Request/Response Flow Diagram

```mermaid
sequenceDiagram
    participant OE as OpenCodeEngineer
    participant HTTP as httpx.AsyncClient
    participant Server as OpenCode Server
    participant SSE as SSE Event Stream
    
    OE->>HTTP: Create client with auth
    HTTP->>Server: GET /global/health
    Server-->>HTTP: Health status + 200
    HTTP-->>OE: health_check()
    
    OE->>Server: POST /session (empty body)
    Server-->>OE: {"id": "session-123"}
    Note over OE: Store session_id
    
    OE->>OE: Start event stream task
    OE->>SSE: GET /event (streaming)
    
    OE->>Server: POST /session/:id/message<br/>{"model": {...}, "parts": [...]}
    Server-->>OE: 200 OK
    
    loop Event Processing
        SSE-->>OE: data: {"type": "message.part.updated", ...}
        SSE-->>OE: data: {"type": "tool.updated", ...}
        SSE-->>OE: data: {"type": "permission.updated", ...}
        OE->>Server: POST /session/:id/permissions/:id<br/>{"response": "always"}
        SSE-->>OE: data: {"type": "session.idle"}
    end
    
    OE->>Server: GET /session/:id/message
    Server-->>OE: Message history with usage
    
    OE->>OE: Calculate cost + save result
```

**Sources:** [src/reverse_api/opencode_engineer.py:135-248](), [src/reverse_api/opencode_engineer.py:281-453]()

---

## Core Method: analyze_and_generate

The `analyze_and_generate()` method orchestrates the entire reverse engineering workflow:

### Workflow Steps

1. **Display Header**: Show run configuration to user
2. **Save Prompt**: Store initial prompt to message store
3. **Health Check**: Verify OpenCode server is running
4. **Create Session**: Initialize new session on server
5. **Start Event Stream**: Begin listening to SSE events (async task)
6. **Send Prompt**: Post analysis prompt with model configuration
7. **Wait for Completion**: Monitor events until `session.idle` received
8. **Fetch Metadata**: Retrieve final session messages for provider/model info
9. **Display Summary**: Show usage statistics and output paths
10. **Return Result**: Return dictionary with script path, usage, and session ID

### Prompt Body Format

The message endpoint expects this JSON structure:

```json
{
  "model": {
    "providerID": "anthropic",
    "modelID": "claude-opus-4-5"
  },
  "parts": [
    {
      "type": "text",
      "text": "<analysis prompt>"
    }
  ]
}
```

**Sources:** [src/reverse_api/opencode_engineer.py:135-248](), [src/reverse_api/opencode_engineer.py:186-195]()

### Return Value Structure

```python
{
    "script_path": str,        # Path to generated API client
    "usage": dict,             # Token usage and cost metadata
    "session_id": str          # OpenCode session identifier
}
```

**Sources:** [src/reverse_api/opencode_engineer.py:242-248]()

---

## Event Streaming System

### SSE Connection Management

The `_stream_events()` method establishes an SSE connection to `/event` and processes events asynchronously. The stream remains open until a terminal event (`session.idle` or `session.error`) is received.

### Event Type Handling

```mermaid
graph TB
    SSE["SSE Stream<br/>/event endpoint"]
    
    SSE --> PartUpdate["message.part.updated"]
    SSE --> SessionIdle["session.idle"]
    SSE --> SessionStatus["session.status"]
    SSE --> PermissionUpdate["permission.updated"]
    SSE --> TodoUpdate["todo.updated"]
    SSE --> FileEdited["file.edited"]
    SSE --> SessionDiff["session.diff"]
    SSE --> SessionCompacted["session.compacted"]
    SSE --> SessionError["session.error"]
    
    PartUpdate --> TextPart["part.type = 'text'<br/>→ update_text()"]
    PartUpdate --> ToolPart["part.type = 'tool'<br/>→ tool_start/tool_result()"]
    PartUpdate --> StepFinish["part.type = 'step-finish'<br/>→ accumulate usage"]
    
    SessionStatus --> Retry["status.type = 'retry'<br/>→ session_retry()"]
    SessionStatus --> Idle["status.type = 'idle'<br/>→ return (done)"]
    
    PermissionUpdate --> AutoApprove["POST /session/:id/permissions/:id<br/>{'response': 'always'}"]
    
    SessionIdle --> Done["Return from stream"]
    SessionError --> ErrorSet["Set _last_error<br/>Return from stream"]
```

**Sources:** [src/reverse_api/opencode_engineer.py:281-453](), [src/reverse_api/opencode_engineer.py:336-453]()

### Event Type Reference

| Event Type | Properties | Action |
|------------|-----------|--------|
| `message.part.updated` | `part`, `delta` | Update UI with text or tool execution |
| `session.idle` | `sessionID` | Return from stream (completion) |
| `session.status` | `sessionID`, `status` | Update session status display |
| `permission.updated` | `id`, `type`, `title` | Auto-approve with "always" response |
| `todo.updated` | `todos` | Display task list |
| `file.edited` | `file` | Show file edit notification |
| `session.diff` | `diff` | Display file changes |
| `session.compacted` | `sessionID` | Notify context compression |
| `session.error` | `error` | Set error and terminate |

**Sources:** [src/reverse_api/opencode_engineer.py:340-453]()

---

## Part Update Handling

### Message Part Processing

The `_handle_part_update()` method processes incremental updates to message parts. Different part types require different handling:

```mermaid
graph LR
    PartUpdate["message.part.updated event"]
    
    PartUpdate --> CheckSession{"sessionID matches?"}
    CheckSession -->|No| Ignore["Ignore"]
    CheckSession -->|Yes| CheckType{"part.type?"}
    
    CheckType -->|"text"| Text["Update UI with text<br/>Save to message store"]
    CheckType -->|"tool"| Tool["Check state.status"]
    CheckType -->|"step-finish"| StepFinish["Extract usage<br/>Calculate cost"]
    
    Tool --> Running{"status = running?"}
    Tool --> Completed{"status = completed?"}
    Tool --> Error{"status = error?"}
    
    Running -->|Yes| ToolStart["tool_start()<br/>Save tool input"]
    Completed -->|Yes| ToolResult["tool_result()<br/>Save output"]
    Error -->|Yes| ToolError["tool_result(is_error=True)<br/>Save error"]
```

**Sources:** [src/reverse_api/opencode_engineer.py:462-508]()

### Text Part Updates

Text parts support incremental streaming via the `delta` property:

```python
if part_type == "text":
    text = part.get("text", "")
    delta = properties.get("delta")  # Incremental text update
    self.opencode_ui.update_text(text, delta)
    
    # Save significant updates to message store
    if len(text) > 50 and part_id not in seen_parts:
        seen_parts.add(part_id)
        self.message_store.save_thinking(text)
```

**Sources:** [src/reverse_api/opencode_engineer.py:475-484]()

### Tool Part States

Tool parts have a `state.status` field indicating execution progress:

| Status | Meaning | Actions |
|--------|---------|---------|
| `running` | Tool execution started | Display tool name and input, save to message store |
| `completed` | Tool execution succeeded | Display output, save result |
| `error` | Tool execution failed | Display error message, save error |

**Sources:** [src/reverse_api/opencode_engineer.py:486-507]()

### Step Finish and Usage Tracking

The `step-finish` part type signals completion of a generation step and includes token usage:

```python
elif part_type == "step-finish":
    api_cost = part.get("cost", 0)
    tokens = part.get("tokens", {})
    
    input_tokens = tokens.get("input", 0)
    output_tokens = tokens.get("output", 0)
    reasoning_tokens = tokens.get("reasoning", 0)
    cache = tokens.get("cache", {})
    cache_read = cache.get("read", 0)
    cache_write = cache.get("write", 0)
```

If the API-provided cost is zero but tokens were used, the local pricing calculator is invoked as a fallback.

**Sources:** [src/reverse_api/opencode_engineer.py:509-543]()

---

## Permission Auto-Approval

### Permission Request Flow

When the OpenCode server requests permission for file operations or tool execution, `OpenCodeEngineer` automatically approves with "always" response to allow unattended operation:

```mermaid
sequenceDiagram
    participant Server as OpenCode Server
    participant SSE as Event Stream
    participant OE as OpenCodeEngineer
    participant HTTP as httpx.AsyncClient
    
    Server->>SSE: permission.updated event
    SSE->>OE: {"type": "permission.updated",<br/>"properties": {"id": "perm-123", ...}}
    OE->>OE: permission_requested() UI
    OE->>HTTP: POST /session/:id/permissions/perm-123<br/>{"response": "always"}
    HTTP->>Server: Approval submitted
    Server-->>HTTP: 200 OK
    OE->>OE: permission_approved() UI
```

**Sources:** [src/reverse_api/opencode_engineer.py:369-394]()

### Permission Response Values

The OpenCode API accepts three permission response values:

- `"once"`: Approve this single operation
- `"always"`: Approve all future operations of this type
- `"reject"`: Deny this operation

`OpenCodeEngineer` uses `"always"` to minimize interruptions during reverse engineering.

**Sources:** [src/reverse_api/opencode_engineer.py:383-392]()

---

## Error Handling and Debug Mode

### format_error Function

The `format_error()` function provides comprehensive error formatting with context-specific details:

```mermaid
graph TB
    Exception["Exception e"]
    
    Exception --> GetType["Extract error_type<br/>and error_msg"]
    GetType --> Format["Build formatted output"]
    
    Format --> CheckType{"Exception Type?"}
    
    CheckType -->|HTTPStatusError| HTTPDetails["Include:<br/>- status_code<br/>- response body (JSON or text)<br/>- request details"]
    
    CheckType -->|ConnectError| ConnectDetails["Include:<br/>- Connection refused<br/>- Server location"]
    
    CheckType -->|ReadError| ReadDetails["Include:<br/>- Connection interrupted<br/>- Error message"]
    
    CheckType -->|TimeoutException| TimeoutDetails["Include:<br/>- Request timed out<br/>- Error message"]
    
    CheckType -->|Other| GenericDetails["Include:<br/>- Error type<br/>- Error message"]
    
    HTTPDetails --> CheckDebug{"DEBUG mode?"}
    ConnectDetails --> CheckDebug
    ReadDetails --> CheckDebug
    TimeoutDetails --> CheckDebug
    GenericDetails --> CheckDebug
    
    CheckDebug -->|Yes| AddTraceback["Append full traceback"]
    CheckDebug -->|No| Skip["Skip traceback"]
    
    AddTraceback --> Return["Return formatted string"]
    Skip --> Return
```

**Sources:** [src/reverse_api/opencode_engineer.py:30-96]()

### Debug Mode

Debug mode is enabled via the `OPENCODE_DEBUG=1` environment variable:

```python
DEBUG = os.environ.get("OPENCODE_DEBUG", "0") == "1"

def debug_log(msg: str):
    """Print debug message if DEBUG mode is enabled."""
    if DEBUG:
        ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"[{ts}] [DEBUG] {msg}")
```

Debug logs include:
- Event stream connection status
- Each SSE event received
- Permission approval attempts
- Session state transitions
- Full tracebacks on errors

**Sources:** [src/reverse_api/opencode_engineer.py:19-27]()

### HTTP Status Code Handling

Special handling for common HTTP errors:

| Status Code | Error Type | Action |
|-------------|------------|--------|
| 401 | Authentication | Display password requirement message |
| Other 4xx/5xx | HTTP Status | Display status code, reason phrase, and response body |

**Sources:** [src/reverse_api/opencode_engineer.py:152-160](), [src/reverse_api/opencode_engineer.py:250-263]()

---

## Cost Calculation and Usage Tracking

### Usage Metadata Accumulation

Token usage is accumulated across all `step-finish` events during the session:

```python
self.usage_metadata["input_tokens"] = self.usage_metadata.get("input_tokens", 0) + input_tokens
self.usage_metadata["output_tokens"] = self.usage_metadata.get("output_tokens", 0) + output_tokens
self.usage_metadata["reasoning_tokens"] = self.usage_metadata.get("reasoning_tokens", 0) + reasoning_tokens
self.usage_metadata["cache_read_tokens"] = self.usage_metadata.get("cache_read_tokens", 0) + cache_read
self.usage_metadata["cache_creation_tokens"] = self.usage_metadata.get("cache_creation_tokens", 0) + cache_write
self.usage_metadata["cost"] = self.usage_metadata.get("cost", 0) + cost
```

**Sources:** [src/reverse_api/opencode_engineer.py:538-543]()

### 3-Tier Pricing Fallback

When API cost is not provided, `OpenCodeEngineer` uses the pricing module's 3-tier fallback:

1. **Local `MODEL_PRICING` dictionary**: First priority for known models
2. **LiteLLM integration**: Fallback for 100+ models if package installed
3. **Claude Sonnet 4.5 rates**: Ultimate fallback to ensure cost is always calculated

```python
if api_cost == 0 and (input_tokens > 0 or output_tokens > 0):
    from .pricing import calculate_cost
    
    calculated_cost = calculate_cost(
        model_id=self.opencode_model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cache_creation_tokens=cache_write,
        cache_read_tokens=cache_read,
        reasoning_tokens=reasoning_tokens,
    )
    cost = calculated_cost
```

**Sources:** [src/reverse_api/opencode_engineer.py:522-536](), [src/reverse_api/pricing.py:203-244]()

---

## Synchronous Wrapper Function

### run_opencode_engineering

The module provides a synchronous entry point that wraps the async `analyze_and_generate()` method:

```python
def run_opencode_engineering(
    run_id: str,
    har_path: Path,
    prompt: str,
    model: str | None = None,
    additional_instructions: str | None = None,
    output_dir: str | None = None,
    verbose: bool = True,
    opencode_provider: str | None = None,
    opencode_model: str | None = None,
) -> dict[str, Any] | None:
    """Synchronous wrapper for OpenCode reverse engineering."""
    engineer = OpenCodeEngineer(
        run_id=run_id,
        har_path=har_path,
        prompt=prompt,
        model=model,
        additional_instructions=additional_instructions,
        output_dir=output_dir,
        verbose=verbose,
        opencode_provider=opencode_provider,
        opencode_model=opencode_model,
    )
    return asyncio.run(engineer.analyze_and_generate())
```

This function is called by the CLI for engineer mode when SDK is set to `"opencode"`.

**Sources:** [src/reverse_api/opencode_engineer.py:546-569]()

---

## Session Management and Message Retrieval

### Session Creation

Sessions are created by POSTing an empty JSON body to `/session`:

```python
r = await client.post("/session", json={})
r.raise_for_status()
session_data = r.json()
self._session_id = session_data["id"]
```

The session ID is stored for use in subsequent requests and event filtering.

**Sources:** [src/reverse_api/opencode_engineer.py:168-173]()

### Message History Retrieval

After analysis completes, `OpenCodeEngineer` fetches the session message history to extract provider and model metadata:

```python
messages_r = await client.get(f"/session/{self._session_id}/message")
if messages_r.status_code == 200:
    messages = messages_r.json()
    # Find first assistant message with provider/model info
    for msg in messages:
        info = msg.get("info", {})
        if info.get("role") == "assistant":
            provider_id = info.get("providerID")
            model_id = info.get("modelID")
            if provider_id and model_id:
                self.opencode_ui.model_info(provider_id, model_id)
                break
```

This displays the actual model used (which may differ from the requested model if fallback occurred).

**Sources:** [src/reverse_api/opencode_engineer.py:217-235]()

---

## Special Error Cases

### Screenshot Size Limit

OpenCode has a 1MB limit for screenshots. When this limit is exceeded, a JSON decode error occurs with "buffer size" in the message. `OpenCodeEngineer` detects this pattern and provides helpful guidance:

```python
if "buffer size" in error_str.lower() or "1048576" in error_str or "exceeded maximum buffer" in error_str.lower():
    self._last_error = (
        "Screenshot too large (exceeds 1MB limit). Try element-specific screenshots instead of full-page screenshots."
    )
    self.opencode_ui.error(self._last_error)
    self.opencode_ui.console.print(
        "[dim]Tip: Use browser_snapshot() for page structure or take smaller, element-specific screenshots.[/dim]"
    )
    return  # Fatal error, terminate stream
```

**Sources:** [src/reverse_api/opencode_engineer.py:321-330]()

### Provider Authentication Errors

The event stream includes structured error events with type-specific handling:

```python
if error_name == "ProviderAuthError":
    provider = error_data.get("providerID", "unknown")
    msg = error_data.get("message", "Authentication failed")
    self._last_error = f"Auth error ({provider}): {msg}"
elif error_name == "APIError":
    msg = error_data.get("message", "API error")
    status = error_data.get("statusCode", "")
    self._last_error = f"API error{' (' + str(status) + ')' if status else ''}: {msg}"
```

**Sources:** [src/reverse_api/opencode_engineer.py:436-443]()

---

## Integration with Base Class Features

### Inherited Functionality

From `BaseEngineer`, `OpenCodeEngineer` inherits:

| Feature | Method | Description |
|---------|--------|-------------|
| File sync | `start_sync()`, `stop_sync()` | Real-time mirroring to local directory |
| Prompt building | `_build_analysis_prompt()` | Generate analysis prompt with HAR context |
| Output naming | `_get_client_filename()` | Determine output file name based on language/mode |
| Message storage | `message_store` | Save prompts, thinking, tool calls, and results |
| Path management | `scripts_dir`, `local_scripts_dir` | Organize output directories |

**Sources:** [src/reverse_api/base_engineer.py:54-127]()

### UI Replacement

`OpenCodeEngineer` replaces the default `ClaudeUI` with `OpenCodeUI`:

```python
# Override UI with OpenCode-specific version
self.opencode_ui = OpenCodeUI(verbose=kwargs.get("verbose", True))
self.ui = self.opencode_ui  # Ensure base class uses our specialized UI
```

This ensures that UI components like `header()`, `error()`, `tool_start()`, etc. use OpenCode-specific formatting.

**Sources:** [src/reverse_api/opencode_engineer.py:118-120]()

---

## Code Entity Reference

### Key Classes and Functions

| Entity | Location | Purpose |
|--------|----------|---------|
| `OpenCodeEngineer` | [src/reverse_api/opencode_engineer.py:99-543]() | Main implementation class |
| `analyze_and_generate()` | [src/reverse_api/opencode_engineer.py:135-279]() | Orchestrates reverse engineering workflow |
| `_stream_events()` | [src/reverse_api/opencode_engineer.py:281-460]() | Processes SSE event stream |
| `_handle_part_update()` | [src/reverse_api/opencode_engineer.py:462-543]() | Handles message part updates |
| `_get_auth()` | [src/reverse_api/opencode_engineer.py:129-133]() | Returns HTTP Basic Auth object |
| `format_error()` | [src/reverse_api/opencode_engineer.py:30-96]() | Formats exceptions with context |
| `debug_log()` | [src/reverse_api/opencode_engineer.py:23-27]() | Conditional debug logging |
| `run_opencode_engineering()` | [src/reverse_api/opencode_engineer.py:546-569]() | Synchronous wrapper function |

### Key Instance Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `BASE_URL` | `str` | OpenCode server URL (`http://127.0.0.1:4096`) |
| `MODEL_MAP` | `dict` | Maps short names to full model IDs |
| `opencode_provider` | `str` | LLM provider (anthropic/openai/google) |
| `opencode_model` | `str` | Model identifier |
| `_session_id` | `str \| None` | Current OpenCode session ID |
| `_last_error` | `str \| None` | Most recent error message |
| `_last_event_time` | `float` | Timestamp of last received event |

**Sources:** [src/reverse_api/opencode_engineer.py:102-124]()

---

# Page: Auto Mode Engineers

# Auto Mode Engineers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chrome-extension/src/shared/capture.ts](chrome-extension/src/shared/capture.ts)
- [src/reverse_api/auto_engineer.py](src/reverse_api/auto_engineer.py)
- [src/reverse_api/engineer.py](src/reverse_api/engineer.py)
- [src/reverse_api/opencode_engineer.py](src/reverse_api/opencode_engineer.py)

</details>



## Purpose and Scope

Auto Mode Engineers provide fully integrated LLM-driven browser automation with real-time API reverse engineering. Unlike standard Engineer Mode (see [Engineer Mode](#3.3)) which reprocesses existing HAR files, Auto Mode combines autonomous browsing, network monitoring, and code generation in a single continuous session. The LLM controls a browser through MCP (Model Context Protocol) tools, observes network traffic in real-time, captures it to a HAR file, and generates API client code—all without manual intervention.

This page documents the two Auto Mode implementations: `ClaudeAutoEngineer` and `OpenCodeAutoEngineer`, their MCP integration patterns, and the 4-phase autonomous workflow they orchestrate.

For information about:
- Standard reverse engineering of existing HAR files, see [Engineer Mode](#3.3)
- The base engineer functionality shared across all modes, see [BaseEngineer](#5.1)
- MCP server implementation details, see [Browser System](#6)

---

## Architecture Overview

Auto Mode Engineers extend their respective SDK-specific base classes and add MCP coordination capabilities. Both implementations follow the same conceptual workflow but differ in how they integrate with the MCP server.

### Class Hierarchy

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>(base_engineer.py)"]
    
    ClaudeBase["ClaudeEngineer<br/>(engineer.py)"]
    OpenCodeBase["OpenCodeEngineer<br/>(opencode_engineer.py)"]
    
    ClaudeAuto["ClaudeAutoEngineer<br/>(auto_engineer.py)"]
    OpenCodeAuto["OpenCodeAutoEngineer<br/>(auto_engineer.py)"]
    
    ClaudeSDK["ClaudeSDKClient<br/>claude_agent_sdk"]
    OpenCodeAPI["OpenCode REST API<br/>localhost:4096"]
    
    MCPServer["MCP Server<br/>rae-playwright-mcp<br/>run-mcp-server --run-id"]
    
    BaseEngineer --> ClaudeBase
    BaseEngineer --> OpenCodeBase
    
    ClaudeBase --> ClaudeAuto
    OpenCodeBase --> OpenCodeAuto
    
    ClaudeAuto -.->|"ClaudeAgentOptions<br/>mcp_servers"| ClaudeSDK
    ClaudeAuto -.->|"launches via SDK"| MCPServer
    
    OpenCodeAuto -.->|"POST /mcp<br/>register server"| OpenCodeAPI
    OpenCodeAuto -.->|"manual registration"| MCPServer
    
    ClaudeSDK -.->|"stdio transport"| MCPServer
    OpenCodeAPI -.->|"stdio transport"| MCPServer
    
    style ClaudeAuto fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OpenCodeAuto fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MCPServer fill:#fff4e1,stroke:#333,stroke-width:2px
```

**Sources:** [src/reverse_api/auto_engineer.py:1-580]()

Both Auto Mode Engineers inherit all base functionality (file sync, pricing, prompt building, output formatting) from `BaseEngineer`, SDK-specific integration from their respective parent classes, and add MCP orchestration on top.

---

## MCP Integration Patterns

The two implementations use fundamentally different approaches to MCP server registration and lifecycle management.

### ClaudeAutoEngineer: Declarative MCP Configuration

`ClaudeAutoEngineer` uses the Claude Agent SDK's built-in MCP support. The MCP server is configured declaratively through `ClaudeAgentOptions.mcp_servers` and the SDK handles the entire lifecycle automatically.

```mermaid
sequenceDiagram
    participant Engineer as ClaudeAutoEngineer
    participant SDK as ClaudeSDKClient
    participant MCP as MCP Server Process
    
    Note over Engineer: analyze_and_generate()
    Engineer->>Engineer: Build mcp_config dict
    Note over Engineer: type: stdio<br/>command: npx<br/>args: [..., --run-id, run_id]
    
    Engineer->>SDK: ClaudeAgentOptions(mcp_servers={"playwright": mcp_config})
    
    activate SDK
    Note over SDK: SDK spawns MCP process
    SDK->>MCP: Launch via stdio transport
    activate MCP
    
    SDK->>MCP: Initialize MCP protocol
    MCP-->>SDK: Available tools
    
    SDK-->>Engineer: Client ready
    
    Engineer->>SDK: query(prompt)
    
    loop LLM Agent Loop
        SDK->>MCP: browser_navigate, browser_click, etc.
        MCP-->>SDK: Tool results
        MCP->>MCP: Record network traffic
    end
    
    SDK->>MCP: browser_close()
    MCP->>MCP: Write HAR to disk
    MCP-->>SDK: {"har_path": "..."}
    
    Note over SDK: SDK automatically cleans up
    deactivate MCP
    deactivate SDK
    
    Engineer->>Engineer: Return result
```

**Configuration Code:**

[src/reverse_api/auto_engineer.py:235-244]() defines the MCP configuration:

```python
mcp_config = {
    "type": "stdio",
    "command": "npx",
    "args": [
        "rae-playwright-mcp@latest",
        "run-mcp-server",
        "--run-id",
        self.mcp_run_id,
    ],
}
```

[src/reverse_api/auto_engineer.py:246-260]() passes this to the SDK:

```python
options = ClaudeAgentOptions(
    mcp_servers={"playwright": mcp_config},
    permission_mode="bypassPermissions",  # Auto-accept browser tools
    allowed_tools=["Read", "Write", "Bash", ...],
    cwd=str(self.scripts_dir.parent.parent),
    model=self.model,
)
```

**Key Characteristics:**
- **Automatic Lifecycle**: SDK spawns and terminates MCP process
- **No Manual Cleanup**: Process cleanup handled by SDK context manager
- **stdio Transport**: Communication via stdin/stdout pipes
- **Run ID Coordination**: Passed via `--run-id` flag to ensure HAR file is created at expected path

**Sources:** [src/reverse_api/auto_engineer.py:30-366]()

---

### OpenCodeAutoEngineer: Imperative HTTP Registration

`OpenCodeAutoEngineer` must explicitly register the MCP server with the OpenCode backend via HTTP API calls and manually deregister it when done.

```mermaid
sequenceDiagram
    participant Engineer as OpenCodeAutoEngineer
    participant API as OpenCode Server<br/>localhost:4096
    participant MCP as MCP Server Process
    
    Note over Engineer: analyze_and_generate()
    
    Engineer->>API: POST /session
    API-->>Engineer: {"id": "session_abc123"}
    
    Engineer->>Engineer: Generate mcp_name<br/>"playwright-{session_id}"
    
    Engineer->>API: POST /mcp
    Note over API,Engineer: {"name": "playwright-...",<br/>"config": {"type": "local",<br/>"command": ["npx", "-y", "rae-playwright-mcp@latest", ...]}}
    
    API->>MCP: Spawn MCP process
    activate MCP
    API->>MCP: Initialize MCP protocol
    MCP-->>API: Available tools
    
    API-->>Engineer: MCP registered
    
    Engineer->>API: POST /session/{id}/message
    Note over Engineer,API: LLM prompt with mission
    
    loop Event Stream
        API->>MCP: browser_* tools
        MCP-->>API: Tool results
        MCP->>MCP: Record traffic
        API-->>Engineer: SSE events
    end
    
    API->>MCP: browser_close()
    MCP->>MCP: Write HAR to disk
    MCP-->>API: {"har_path": "..."}
    
    Note over Engineer: finally block
    Engineer->>API: DELETE /mcp/{mcp_name}
    API->>MCP: Terminate
    deactivate MCP
    
    Engineer->>Engineer: Return result
```

**Registration Code:**

[src/reverse_api/auto_engineer.py:428-446]() shows the manual registration process:

```python
self.mcp_name = f"playwright-{self._session_id}"
mcp_config = {
    "name": self.mcp_name,
    "config": {
        "type": "local",
        "command": [
            "npx",
            "-y",
            "rae-playwright-mcp@latest",
            "run-mcp-server",
            "--run-id",
            self.mcp_run_id,
        ],
        "enabled": True,
        "timeout": 30000,  # 30 seconds for MCP to start
    },
}
mcp_r = await client.post("/mcp", json=mcp_config)
```

**Cleanup Code:**

[src/reverse_api/auto_engineer.py:486-493]() and [src/reverse_api/auto_engineer.py:570-579]() handle deregistration:

```python
# During normal flow
await client.delete(f"/mcp/{self.mcp_name}")

# In finally block for guaranteed cleanup
finally:
    if self.mcp_name:
        try:
            async with httpx.AsyncClient(...) as client:
                await client.delete(f"/mcp/{self.mcp_name}")
        except Exception:
            pass  # Ignore cleanup errors
```

**Key Characteristics:**
- **Explicit Registration**: Engineer makes HTTP POST to `/mcp` endpoint
- **Session Scoping**: MCP name includes session ID for uniqueness
- **Manual Cleanup**: Must DELETE `/mcp/{name}` in finally block
- **Best Effort Cleanup**: Cleanup errors are ignored to prevent masking original errors

**Sources:** [src/reverse_api/auto_engineer.py:368-580]()

---

## Run ID Coordination

Both implementations use a shared `run_id` to coordinate between the engineer, MCP server, and output directory. This ensures all artifacts (HAR file, generated code, session metadata) are consistently organized.

```mermaid
graph LR
    RunID["run_id<br/>(e.g., 'run-abc123')"]
    
    Engineer["Auto Engineer<br/>self.run_id<br/>self.mcp_run_id"]
    
    HARPath["HAR File<br/>output/{run_id}/har/recording.har"]
    
    ScriptsDir["Output Directory<br/>output/{run_id}/scripts/"]
    
    MCPFlag["MCP Launch Args<br/>--run-id {run_id}"]
    
    SessionHistory["Session History<br/>history.json<br/>{run_id: {...}}"]
    
    RunID --> Engineer
    Engineer --> MCPFlag
    Engineer --> HARPath
    Engineer --> ScriptsDir
    Engineer --> SessionHistory
    
    MCPFlag -.->|"MCP creates HAR at"| HARPath
    
    style RunID fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Initialization Logic:**

[src/reverse_api/auto_engineer.py:42-56]() shows how `ClaudeAutoEngineer` calculates the expected HAR path:

```python
def __init__(self, run_id: str, prompt: str, model: str, ...):
    # Calculate expected HAR path - MCP will create it during execution
    har_dir = get_har_dir(run_id, output_dir)
    har_path = har_dir / "recording.har"
    
    # Initialize with expected HAR path (created by MCP via --run-id flag)
    super().__init__(
        run_id=run_id,
        har_path=har_path,  # File doesn't exist yet
        prompt=prompt,
        model=model,
        output_dir=output_dir,
        **kwargs,
    )
    self.mcp_run_id = run_id
```

The HAR file doesn't exist at initialization time—it will be created by the MCP server when `browser_close()` is called. This differs from standard Engineer Mode where the HAR file must already exist.

**Sources:** [src/reverse_api/auto_engineer.py:30-56](), [src/reverse_api/auto_engineer.py:368-385]()

---

## The 4-Phase Autonomous Workflow

Auto Mode Engineers instruct the LLM to follow a structured 4-phase workflow through the prompt. The same prompt template is used by both implementations.

### Workflow Phases

| Phase | Description | Primary MCP Tools | Outcome |
|-------|-------------|-------------------|---------|
| **BROWSE** | Navigate website, interact with UI | `browser_navigate`, `browser_click`, `browser_type`, `browser_scroll`, `browser_press_key`, `browser_take_screenshot`, `browser_snapshot` | User goals accomplished |
| **MONITOR** | Observe network traffic in real-time | `browser_network_requests` | API patterns identified |
| **CAPTURE** | Close browser and finalize HAR | `browser_close` | HAR file written to disk |
| **REVERSE ENGINEER** | Generate production code from HAR | `Read`, `Write`, `Bash` | API client tested and working |

**Prompt Structure:**

[src/reverse_api/auto_engineer.py:57-227]() defines `_build_auto_prompt()` which creates the mission prompt:

```python
def _build_auto_prompt(self) -> str:
    """Build autonomous browsing + engineering prompt."""
    language_name = {
        "python": "Python",
        "javascript": "JavaScript",
        "typescript": "TypeScript",
    }.get(self.output_language, "Python")
    
    return f"""You are an autonomous AI agent with browser control via MCP tools.
Your mission is to browse, monitor network traffic, and generate production-ready {language_name} API code.

<mission>
{self.prompt}
</mission>

<output_directory>
{self.scripts_dir}
</output_directory>

## WORKFLOW

Follow this workflow step-by-step:

### Phase 1: BROWSE
Use browser MCP tools to accomplish the mission goal...
- `browser_navigate` - Navigate to a URL
- `browser_click` - Click an element
- `browser_type` - Type text into input
- `browser_take_screenshot` - Take screenshot (prefer element-specific)
- `browser_snapshot` - Get accessibility tree
...

### Phase 2: MONITOR
While browsing, periodically call `browser_network_requests()` to monitor API traffic...

### Phase 3: CAPTURE
When you have sufficient data or have accomplished the mission goal, call `browser_close()`...
- This saves all captured network traffic to: {self.har_path}

### Phase 4: REVERSE ENGINEER
Based on the network traffic you observed, generate production-ready {language_name} code:
1. **Analyze the HAR file** you just captured at {self.har_path}
2. **Generate {language_name} API client** at `{self.scripts_dir}/{client_filename}`
3. **Create documentation** at `{self.scripts_dir}/README.md`
4. **Test your implementation**: Run with {run_command}, up to 5 attempts to fix issues
"""
```

**Sources:** [src/reverse_api/auto_engineer.py:57-227]()

### Phase 1: BROWSE - Available MCP Tools

The MCP server exposes browser automation tools that the LLM can use to accomplish the mission. These are standard MCP tools provided by `rae-playwright-mcp`:

| Tool | Purpose | Example Parameters |
|------|---------|-------------------|
| `browser_navigate` | Navigate to URL | `{"url": "https://example.com"}` |
| `browser_click` | Click element by selector | `{"selector": "button.login"}` |
| `browser_type` | Type text into input | `{"selector": "input#email", "text": "user@example.com"}` |
| `browser_scroll` | Scroll page or element | `{"direction": "down", "amount": 500}` |
| `browser_press_key` | Press keyboard key | `{"key": "Enter"}` |
| `browser_evaluate` | Execute JavaScript | `{"script": "return document.title"}` |
| `browser_wait_for` | Wait for condition | `{"text": "Welcome", "state": "visible"}` |
| `browser_snapshot` | Get accessibility tree | `{}` |
| `browser_take_screenshot` | Capture screenshot | `{"selector": "div.results"}` |

**Screenshot Size Limitation:**

[src/reverse_api/auto_engineer.py:181-186]() and [src/reverse_api/auto_engineer.py:352-357]() handle screenshot buffer size errors:

The MCP protocol has a 1MB limit on screenshot data. The prompt warns the LLM:

```
**Screenshot Guidelines:**
- Screenshots have a 1MB size limit - avoid full-page screenshots when possible
- Prefer taking element-specific screenshots using CSS selectors
- If you need context, take multiple smaller screenshots of key areas
- Use `browser_snapshot()` when you need page structure information without visual details
```

If a buffer size error occurs (detected via "buffer size" or "1048576" in error message), the system provides helpful feedback to the user.

**Sources:** [src/reverse_api/auto_engineer.py:166-186](), [src/reverse_api/auto_engineer.py:345-363](), [src/reverse_api/opencode_engineer.py:318-332](), [src/reverse_api/opencode_engineer.py:560-566]()

### Phase 2: MONITOR - Real-time Network Observation

While browsing, the LLM periodically calls `browser_network_requests()` to see captured API traffic without closing the browser. This allows the agent to:

- Identify authentication patterns (cookies, tokens, headers)
- Note API endpoints, methods, and parameters
- Track response structures
- Determine when sufficient data has been collected

The MCP server maintains an in-memory collection of network requests which can be queried at any time during the browsing session.

### Phase 3: CAPTURE - HAR File Creation

When the LLM determines it has sufficient data, it calls `browser_close()`. This triggers the MCP server to:

1. Finalize all pending network requests
2. Serialize the complete network log to HAR format
3. Write HAR file to `{output_dir}/{run_id}/har/recording.har`
4. Return the HAR path to the agent

The HAR file path is determined by the `--run-id` flag passed to the MCP server during launch, ensuring it matches the engineer's expected location.

### Phase 4: REVERSE ENGINEER - Code Generation

After receiving the HAR path from `browser_close()`, the LLM uses standard file tools (`Read`, `Write`, `Bash`) to:

1. Read and parse the HAR file
2. Generate API client code in the target language (Python/JavaScript/TypeScript)
3. Create documentation explaining discovered APIs, authentication, usage
4. Test the implementation by running it
5. Iterate up to 5 times to fix any issues

The generated code follows language-specific conventions:

**Python Output** ([src/reverse_api/auto_engineer.py:126-148]()):
- Uses `requests` library (or Playwright for bot detection)
- Includes type hints, docstrings, error handling
- Example usage in `if __name__ == "__main__"` section
- Files: `client.py`, `README.md`

**JavaScript Output** ([src/reverse_api/auto_engineer.py:69-96]()):
- Modern JavaScript (ES2022+) with ESM modules
- Native `fetch` API or `axios` for advanced features
- JSDoc comments for type documentation
- Files: `client.js`, `README.md`, `package.json` (if needed)

**TypeScript Output** ([src/reverse_api/auto_engineer.py:98-124]()):
- Strict typing with interfaces for all types
- ESM modules, native `fetch` or `axios`
- Class-based API client with proper encapsulation
- Files: `client.ts`, `README.md`, `package.json` (with tsx, typescript, @types/node)

**Sources:** [src/reverse_api/auto_engineer.py:57-227]()

---

## Implementation Differences Summary

| Aspect | ClaudeAutoEngineer | OpenCodeAutoEngineer |
|--------|-------------------|---------------------|
| **Parent Class** | `ClaudeEngineer` | `OpenCodeEngineer` |
| **SDK** | Claude Agent SDK | OpenCode Server API |
| **MCP Registration** | Declarative via `ClaudeAgentOptions.mcp_servers` | Imperative via `POST /mcp` |
| **MCP Lifecycle** | Automatic (SDK-managed) | Manual (explicit registration/deregistration) |
| **MCP Name** | Fixed: `"playwright"` | Dynamic: `f"playwright-{session_id}"` |
| **Permission Mode** | `bypassPermissions` (auto-accept browser tools) | Auto-approval via `POST /session/{id}/permissions/{perm_id}` |
| **Event Streaming** | `client.receive_response()` (SDK iterator) | `GET /event` (SSE stream) |
| **Cleanup** | Automatic (context manager) | Manual (finally block with best-effort delete) |
| **Error Handling** | Generic exception catch with tool suggestions | Detailed HTTP status code handling with formatted errors |
| **Cost Calculation** | Usage metadata from SDK messages | Extracted from `step-finish` events + fallback to pricing module |

**Sources:** [src/reverse_api/auto_engineer.py:30-366](), [src/reverse_api/auto_engineer.py:368-580]()

---

## Error Handling

Both implementations handle common failure scenarios with informative error messages.

### Screenshot Buffer Size Errors

Both classes detect when screenshots exceed the 1MB MCP protocol limit:

[src/reverse_api/auto_engineer.py:352-357]() and [src/reverse_api/auto_engineer.py:561-566]():

```python
if "buffer size" in error_msg.lower() or "1048576" in error_msg:
    self.ui.console.print("\n[yellow]⚠ Screenshot too large (exceeds 1MB limit)[/yellow]")
    self.ui.console.print("[dim]Tip: The AI should take element-specific screenshots instead of full-page screenshots.[/dim]")
    self.ui.console.print("[dim]Consider using browser_snapshot() for accessibility tree information...[/dim]")
```

The OpenCode implementation also proactively detects this during event streaming [src/reverse_api/opencode_engineer.py:318-332]() and sets `_last_error` to provide immediate feedback.

### MCP Server Not Found

If the MCP server package is not installed, helpful installation instructions are provided:

[src/reverse_api/auto_engineer.py:359-362]():

```python
if "MCP server" in error_msg or "npx" in error_msg:
    self.ui.console.print("\n[dim]Make sure rae-playwright-mcp is installed: npm install -g rae-playwright-mcp[/dim]")
```

### OpenCode Server Connection Errors

`OpenCodeAutoEngineer` performs health checks before attempting work [src/reverse_api/auto_engineer.py:401-419]():

```python
health_r = await client.get("/global/health")
health_r.raise_for_status()
health = health_r.json()
self.opencode_ui.health_check(health)
```

If the server is not running, the user sees:

```
OpenCode server not responding. Is it running on http://127.0.0.1:4096?
Please run: opencode serve
```

### Authentication Errors

OpenCode server may require authentication [src/reverse_api/auto_engineer.py:406-413]():

```python
if e.response.status_code == 401:
    self.opencode_ui.error("Authentication failed. OpenCode server requires a password.")
    self.opencode_ui.console.print("\n[dim]Please set OPENCODE_SERVER_PASSWORD environment variable[/dim]")
```

**Sources:** [src/reverse_api/auto_engineer.py:345-363](), [src/reverse_api/auto_engineer.py:535-568](), [src/reverse_api/opencode_engineer.py:318-332]()

---

## Usage Metadata and Cost Tracking

Both implementations track token usage and calculate costs, but obtain the data differently.

### ClaudeAutoEngineer Usage Tracking

Uses the same mechanism as standard `ClaudeEngineer` [src/reverse_api/auto_engineer.py:269-337]():

```python
async for message in client.receive_response():
    if hasattr(message, "usage") and isinstance(message.usage, dict):
        self.usage_metadata.update(message.usage)
```

Cost calculation [src/reverse_api/auto_engineer.py:308-337]():

```python
input_tokens = self.usage_metadata.get("input_tokens", 0)
output_tokens = self.usage_metadata.get("output_tokens", 0)
cache_creation_tokens = self.usage_metadata.get("cache_creation_input_tokens", 0)
cache_read_tokens = self.usage_metadata.get("cache_read_input_tokens", 0)

from .pricing import calculate_cost
cost = calculate_cost(
    model_id=self.model,
    input_tokens=input_tokens,
    output_tokens=output_tokens,
    cache_creation_tokens=cache_creation_tokens,
    cache_read_tokens=cache_read_tokens,
)
self.usage_metadata["estimated_cost_usd"] = cost
```

### OpenCodeAutoEngineer Usage Tracking

Inherits the event streaming mechanism from `OpenCodeEngineer`. Usage is extracted from `step-finish` events [src/reverse_api/opencode_engineer.py:509-543]():

```python
elif part_type == "step-finish":
    api_cost = part.get("cost", 0)
    tokens = part.get("tokens", {})
    
    input_tokens = tokens.get("input", 0)
    output_tokens = tokens.get("output", 0)
    reasoning_tokens = tokens.get("reasoning", 0)
    cache = tokens.get("cache", {})
    cache_read = cache.get("read", 0)
    cache_write = cache.get("write", 0)
    
    if api_cost == 0 and (input_tokens > 0 or output_tokens > 0):
        from .pricing import calculate_cost
        calculated_cost = calculate_cost(
            model_id=self.opencode_model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cache_creation_tokens=cache_write,
            cache_read_tokens=cache_read,
            reasoning_tokens=reasoning_tokens,
        )
        cost = calculated_cost
    else:
        cost = api_cost
    
    self.usage_metadata["input_tokens"] = self.usage_metadata.get("input_tokens", 0) + input_tokens
    self.usage_metadata["output_tokens"] = self.usage_metadata.get("output_tokens", 0) + output_tokens
    # ... accumulate all metrics
```

The OpenCode server may provide cost directly (`api_cost`), but if it returns 0, the pricing module calculates it using the 3-tier fallback system (see [Pricing System](#7.3)).

**Sources:** [src/reverse_api/auto_engineer.py:269-337](), [src/reverse_api/opencode_engineer.py:509-543]()

---

## Entry Points

Auto Mode is invoked through the CLI's mode selection. The CLI dispatches to the appropriate engineer based on the configured SDK.

### CLI Integration

When the user selects Auto Mode, the CLI calls [src/reverse_api/cli.py]() which routes to the appropriate implementation:

```python
if sdk == "opencode":
    from .auto_engineer import OpenCodeAutoEngineer
    engineer = OpenCodeAutoEngineer(
        run_id=run_id,
        prompt=prompt,
        output_dir=output_dir,
        opencode_provider=opencode_provider,
        opencode_model=opencode_model,
        ...
    )
else:  # claude
    from .auto_engineer import ClaudeAutoEngineer
    engineer = ClaudeAutoEngineer(
        run_id=run_id,
        prompt=prompt,
        model=model,
        output_dir=output_dir,
        ...
    )

result = asyncio.run(engineer.analyze_and_generate())
```

### Configuration Requirements

**For ClaudeAutoEngineer:**
- `claude-agent-sdk` must be installed (included in base dependencies)
- `@anthropic-ai/claude-code` CLI must be globally installed: `npm install -g @anthropic-ai/claude-code`
- `rae-playwright-mcp` must be available: `npm install -g rae-playwright-mcp`
- `ANTHROPIC_API_KEY` environment variable must be set

**For OpenCodeAutoEngineer:**
- OpenCode server must be running: `opencode serve` on `localhost:4096`
- Optional: `OPENCODE_SERVER_PASSWORD` and `OPENCODE_SERVER_USERNAME` for authentication
- `rae-playwright-mcp` must be available: `npm install -g rae-playwright-mcp`
- Provider API keys must be configured in OpenCode (e.g., Anthropic, OpenAI)

**Sources:** [src/reverse_api/auto_engineer.py:30-56](), [src/reverse_api/auto_engineer.py:368-385]()

---

## MCP Server Coordination Details

Both implementations coordinate with the same MCP server (`rae-playwright-mcp`) but through different transport mechanisms.

### Shared MCP Server Features

The MCP server (`rae-playwright-mcp`) provides:

1. **Browser Automation Tools**: Standard Playwright operations exposed as MCP tools
2. **Network Traffic Recording**: Captures all HTTP/HTTPS requests in memory
3. **HAR Export**: Writes recording.har when `browser_close()` is called
4. **Run ID Association**: Uses `--run-id` flag to determine output location
5. **Resource Tracking**: Returns summary of captured requests, response sizes, etc.

### stdio Transport Mechanism

Both implementations launch the MCP server as a subprocess with stdio transport:

**Command Structure:**
```bash
npx rae-playwright-mcp@latest run-mcp-server --run-id <run_id>
```

The MCP server:
- Reads MCP protocol messages from stdin
- Writes responses and events to stdout
- Logs debug info to stderr (if enabled)

### HAR File Location Contract

The MCP server writes the HAR file to:
```
{output_dir}/{run_id}/har/recording.har
```

This path is calculated independently by both the engineer and the MCP server using the shared `run_id`. The engineer initializes with this expected path [src/reverse_api/auto_engineer.py:42-44]() before the file exists, knowing the MCP server will create it when `browser_close()` is called.

**Sources:** [src/reverse_api/auto_engineer.py:235-244](), [src/reverse_api/auto_engineer.py:431-446]()

---

## Best Practices and Limitations

### When to Use Auto Mode

Auto Mode is ideal when:
- The API requires interactive user flows (login, OAuth, multi-step processes)
- You need to capture traffic from JavaScript-heavy SPAs where HAR export is difficult
- You want a fully autonomous end-to-end solution from browsing to code generation
- The target API has complex authentication that's easier to observe than reverse engineer

### When to Use Standard Engineer Mode

Standard Engineer Mode ([Engineer Mode](#3.3)) is preferable when:
- You already have a HAR file from browser DevTools, Charles Proxy, or other tools
- You want to iterate on code generation without re-browsing
- The website has aggressive bot detection that makes automated browsing unreliable
- You need precise control over which requests are captured

### Screenshot Size Limitations

The MCP protocol enforces a 1MB limit on tool result payloads, which affects screenshots. The prompt instructs the LLM to:

1. **Prefer element-specific screenshots** over full-page: `browser_take_screenshot(selector="div.content")`
2. **Use accessibility tree** when visual details aren't needed: `browser_snapshot()`
3. **Take multiple smaller screenshots** of key areas rather than one large screenshot

If a screenshot exceeds the limit, the session fails with a detailed error message guiding the user to adjust the prompt or retry.

### Testing and Iteration

Both implementations include automatic testing instructions in the prompt [src/reverse_api/auto_engineer.py:142-146]():

```
4. **Test your implementation**:
   - After generating the code, test it to ensure it works
   - Run with: python client.py (or node client.js)
   - You have up to 5 attempts to fix any issues
   - If initial implementation fails, analyze errors and iterate
```

This allows the LLM to detect runtime errors (missing dependencies, incorrect endpoints, auth failures) and self-correct, increasing the likelihood of a working implementation on the first try.

**Sources:** [src/reverse_api/auto_engineer.py:57-227](), [src/reverse_api/auto_engineer.py:352-357]()

---

## Relationship to Other Components

### Extends Base Engineers

- `ClaudeAutoEngineer` extends `ClaudeEngineer` ([ClaudeEngineer](#5.2))
- `OpenCodeAutoEngineer` extends `OpenCodeEngineer` ([OpenCodeEngineer](#5.3))
- Both inherit from `BaseEngineer` ([BaseEngineer](#5.1))

### Uses Shared Infrastructure

- **File Sync**: Can enable real-time sync via `FileSyncWatcher` ([File Synchronization](#7.4))
- **Pricing**: Uses 3-tier pricing system for cost calculation ([Pricing System](#7.3))
- **Session Management**: Stores run metadata in `history.json` ([Session Management](#7.2))
- **UI Components**: Uses `ClaudeUI` or `OpenCodeUI` for terminal feedback ([User Interface Components](#7.5))

### Coordinates with MCP Server

- MCP server is part of the Browser System ([Browser System](#6))
- HAR files are the central capture artifact ([HAR Capture](#6.4))

**Sources:** [src/reverse_api/auto_engineer.py:1-580](), [src/reverse_api/base_engineer.py]()

---

# Page: Browser System

# Browser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [chrome-extension/src/shared/capture.ts](chrome-extension/src/shared/capture.ts)
- [src/reverse_api/action_recorder.py](src/reverse_api/action_recorder.py)
- [src/reverse_api/auto_engineer.py](src/reverse_api/auto_engineer.py)
- [src/reverse_api/browser.py](src/reverse_api/browser.py)
- [src/reverse_api/collector.py](src/reverse_api/collector.py)
- [src/reverse_api/collector_ui.py](src/reverse_api/collector_ui.py)
- [src/reverse_api/playwright_codegen.py](src/reverse_api/playwright_codegen.py)

</details>



The Browser System provides the browser automation and traffic capture layer for reverse-api-engineer. It supports three distinct control paradigms: user-driven manual browsing, AI-driven agent browsing, and LLM+MCP-driven auto mode. All session types produce HAR files as their primary output, which are then processed by the Engineering System ([#5](#5)).

This page provides a high-level overview of the browser automation architecture, session types, and traffic capture mechanisms. For detailed implementation information, see:
- [ManualBrowser](#6.1) for user-driven sessions
- [AgentBrowser](#6.2) for AI agent sessions  
- [Stealth Mechanisms](#6.3) for bot detection evasion
- [HAR Capture](#6.4) for traffic recording details

## Architecture Overview

The browser system is organized around three primary classes in [src/reverse_api/browser.py]() and integrates with the MCP server for auto mode:

```mermaid
graph TB
    subgraph "Browser Session Classes"
        ManualBrowser["ManualBrowser<br/>(browser.py:192-678)"]
        AgentBrowser["AgentBrowser<br/>(browser.py:792-1260)"]
    end
    
    subgraph "Auto Mode Integration"
        ClaudeAutoEngineer["ClaudeAutoEngineer<br/>(auto_engineer.py:30-366)"]
        OpenCodeAutoEngineer["OpenCodeAutoEngineer<br/>(auto_engineer.py:368-580)"]
        MCPServer["rae-playwright-mcp<br/>(npx package)"]
    end
    
    subgraph "Launch Strategies"
        RealChrome["_start_with_real_chrome()<br/>(browser.py:433-499)"]
        StealthChromium["_start_with_stealth_chromium()<br/>(browser.py:501-588)"]
    end
    
    subgraph "Agent Providers"
        BrowserUse["browser-use<br/>_run_with_browser_use()"]
        Stagehand["Stagehand<br/>_run_with_stagehand()"]
    end
    
    subgraph "Stealth Components"
        StealthJS["STEALTH_JS<br/>(browser.py:53-178)"]
        UserAgents["USER_AGENTS<br/>(browser.py:45-50)"]
        ChromeArgs["chrome_args<br/>(browser.py:504-534)"]
    end
    
    subgraph "Recording Outputs"
        HARFile["recording.har"]
        ActionsJSON["actions.json"]
        MetadataJSON["metadata.json"]
    end
    
    subgraph "Action Recording"
        ActionRecorder["ActionRecorder<br/>(action_recorder.py:21-51)"]
        PlaywrightCodegen["PlaywrightCodeGenerator<br/>(playwright_codegen.py:9-131)"]
    end
    
    ManualBrowser --> RealChrome
    ManualBrowser --> StealthChromium
    ManualBrowser --> ActionRecorder
    
    AgentBrowser --> BrowserUse
    AgentBrowser --> Stagehand
    
    ClaudeAutoEngineer --> MCPServer
    OpenCodeAutoEngineer --> MCPServer
    
    RealChrome --> StealthJS
    RealChrome --> UserAgents
    StealthChromium --> StealthJS
    StealthChromium --> UserAgents
    StealthChromium --> ChromeArgs
    
    ManualBrowser --> HARFile
    ManualBrowser --> ActionsJSON
    ManualBrowser --> MetadataJSON
    
    AgentBrowser --> HARFile
    AgentBrowser --> MetadataJSON
    
    MCPServer --> HARFile
    
    ActionRecorder --> ActionsJSON
    ActionsJSON --> PlaywrightCodegen
```

**Sources:** [src/reverse_api/browser.py](), [src/reverse_api/action_recorder.py](), [src/reverse_api/playwright_codegen.py](), [src/reverse_api/auto_engineer.py]()

## Session Types Comparison

The browser system supports three session types, each with different control models and use cases:

| Feature | Manual Mode | Agent Mode | Auto Mode |
|---------|-------------|------------|-----------|
| **Control** | Human user | AI agent (browser-use/Stagehand) | LLM via MCP |
| **Primary Class** | `ManualBrowser` | `AgentBrowser` | MCP server + Auto Engineers |
| **Launch Method** | `ManualBrowser.start()` | `AgentBrowser.start()` | `browser_navigate()` MCP tool |
| **Interaction** | User clicks/types | Agent executes tasks | LLM sends browser commands |
| **HAR Recording** | Playwright context | Agent provider's capture | MCP server closes browser |
| **Action Recording** | Optional via `ActionRecorder` | Not supported | Not supported |
| **Use Case** | Explore + capture traffic | Autonomous task completion | Integrated browse + reverse engineer |
| **Engine Integration** | Post-capture with Engineer mode | Post-capture with Engineer mode | Real-time during session |

**Sources:** [src/reverse_api/browser.py:192-678](), [src/reverse_api/browser.py:792-1260](), [src/reverse_api/auto_engineer.py:30-580]()

## Browser Launch Modes

Both `ManualBrowser` and agent providers support two browser launch strategies with different stealth characteristics:

### Real Chrome Mode

Uses the actual Chrome browser binary with a temporary copy of the user's profile:

```mermaid
graph LR
    UserProfile["User Chrome Profile<br/>(~/Library/.../Chrome)"]
    TempProfile["Temporary Profile<br/>(tempfile.mkdtemp)"]
    ChromeBinary["Real Chrome Binary<br/>(channel='chrome')"]
    
    UserProfile -->|"copied to"| TempProfile
    TempProfile --> ChromeBinary
    
    ChromeBinary --> PersistentContext["launch_persistent_context()"]
    PersistentContext --> MaxStealth["Maximum Stealth<br/>- Real browser fingerprint<br/>- Existing cookies/sessions<br/>- Genuine user agent"]
```

Configured in [src/reverse_api/browser.py:433-499]() via `_start_with_real_chrome()`:
- Uses `chromium.launch_persistent_context()` with `channel="chrome"`
- Copies user's profile to temp directory for isolation
- Disables automation flags: `--disable-blink-features=AutomationControlled`
- Best for avoiding bot detection on strict sites

**Limitations:**
- Only first tab is recorded (multi-tab HAR capture not supported)
- User profile must exist (macOS: `~/Library/Application Support/Google/Chrome`)
- Falls back to Stealth Chromium if Chrome not found

### Stealth Chromium Mode

Uses Playwright's bundled Chromium with extensive evasions:

```mermaid
graph LR
    PlaywrightChromium["Playwright Chromium<br/>(chromium.launch)"]
    
    PlaywrightChromium --> StealthLayers
    
    subgraph StealthLayers["Stealth Layers"]
        ChromeArgs["Chrome Arguments<br/>(browser.py:504-534)"]
        PlaywrightStealth["playwright-stealth<br/>(Stealth.apply_stealth_sync)"]
        CustomJS["STEALTH_JS Injection<br/>(browser.py:53-178)"]
    end
    
    StealthLayers --> Evasions["Evasions Applied<br/>- navigator.webdriver hidden<br/>- WebGL spoofed<br/>- Plugins realistic<br/>- Chrome runtime added<br/>- User agent rotated"]
```

Configured in [src/reverse_api/browser.py:501-588]() via `_start_with_stealth_chromium()`:
- Launches with 30+ Chrome arguments to disable automation flags
- Applies `playwright-stealth` library evasions
- Injects custom `STEALTH_JS` script (175 lines) on every page load
- Rotates user agents from `USER_AGENTS` list

**Sources:** [src/reverse_api/browser.py:192-199](), [src/reverse_api/browser.py:433-588]()

## Traffic Capture Pipeline

All session types produce HAR files through different capture mechanisms:

```mermaid
sequenceDiagram
    participant User
    participant Session as "Browser Session"
    participant Playwright as "Playwright Context"
    participant HAR as "recording.har"
    participant Engineer as "Engineer Classes"
    
    User->>Session: start()
    Session->>Playwright: record_har_path=har_path
    
    rect rgb(245, 245, 245)
        Note over Session,Playwright: BROWSING PHASE
        loop User/Agent Interactions
            Session->>Playwright: navigate/click/type
            Playwright->>Playwright: Buffer network traffic
        end
    end
    
    rect rgb(245, 245, 245)
        Note over Session,HAR: FINALIZATION PHASE
        Session->>Playwright: context.close()
        Playwright->>HAR: Write buffered entries
        Session->>HAR: Verify file exists
    end
    
    HAR->>Engineer: Read for analysis
```

### Manual Mode Capture

[src/reverse_api/browser.py:590-678]() implements the capture lifecycle:

1. **Initialization** (`start()`): Creates browser context with `record_har_path` parameter
2. **Recording**: Playwright automatically captures all network traffic in background
3. **Finalization** (`close()`): Context closure triggers HAR write with 1-second flush delay
4. **Metadata**: Saves `metadata.json` with run_id, timestamps, prompt

### Agent Mode Capture

Agent providers handle HAR recording differently:

- **browser-use**: Built-in HAR capture via CDP, returns HAR data in `result.model_output`
- **Stagehand**: Uses `route_from_har` to reconstruct traffic from internal logging

Implemented in [src/reverse_api/browser.py:858-1111]() and [src/reverse_api/browser.py:1113-1260]()

### MCP Server Capture

Auto mode uses the `rae-playwright-mcp` server which:
1. Receives `--run-id` flag during MCP server registration
2. Creates browser context with HAR recording enabled
3. Closes browser on `browser_close()` tool call
4. Writes HAR to expected path: `har/<run_id>/recording.har`

Configured in [src/reverse_api/auto_engineer.py:235-244]() (Claude) and [src/reverse_api/auto_engineer.py:430-446]() (OpenCode)

**Sources:** [src/reverse_api/browser.py:590-678](), [src/reverse_api/browser.py:851-1260](), [src/reverse_api/auto_engineer.py:230-366]()

## Action Recording System

`ManualBrowser` supports optional action recording for generating Playwright automation scripts via the `@codegen` tag. This is separate from HAR recording and captures user interactions.

### Recording Architecture

```mermaid
graph TB
    subgraph "Browser Page"
        DOMEvents["DOM Events<br/>(click, input, keydown)"]
        RecorderScript["recorder_js<br/>(browser.py:237-381)"]
        ConsoleAPI["console.log('__ACTION__' + json)"]
    end
    
    subgraph "Python Side"
        ConsoleListener["page.on('console')<br/>(browser.py:406)"]
        ActionRecorder["ActionRecorder<br/>(action_recorder.py:21-40)"]
        ActionsJSON["actions.json"]
    end
    
    subgraph "Code Generation"
        PlaywrightCodeGenerator["PlaywrightCodeGenerator<br/>(playwright_codegen.py:9-131)"]
        AutomationScript["automation.py"]
    end
    
    DOMEvents --> RecorderScript
    RecorderScript --> ConsoleAPI
    ConsoleAPI --> ConsoleListener
    ConsoleListener --> ActionRecorder
    ActionRecorder --> ActionsJSON
    ActionsJSON --> PlaywrightCodeGenerator
    PlaywrightCodeGenerator --> AutomationScript
```

### Selector Priority Strategy

The injected JavaScript builds selectors with the following priority (from [src/reverse_api/browser.py:244-316]()):

1. **data-testid**: Element or ancestor (up to 3 levels) with `data-testid` attribute
2. **element.id**: Short IDs (< 20 characters) directly on element
3. **parent ID + path**: Ancestor ID with descendant path (e.g., `#container > button`)
4. **name attribute**: `[name="fieldname"]` for form inputs
5. **aria-label**: `[aria-label="Submit"]` for accessibility-labeled elements
6. **role + text**: `button:has-text("Login")` for buttons with visible text
7. **link text**: `a:has-text("Learn More")` for hyperlinks
8. **tag + class**: `button.primary-btn` with nth-index if needed
9. **tag name**: Fallback to element tag only

### Action Types

[src/reverse_api/action_recorder.py:9-18]() defines `RecordedAction` dataclass with four action types:

- **click**: `{type: "click", selector: string, timestamp: number}`
- **fill**: `{type: "fill", selector: string, value: string, timestamp: number}`
- **press**: `{type: "press", selector: string, value: "Enter", timestamp: number}`
- **navigate**: `{type: "navigate", url: string, timestamp: number}`

### Code Generation

[src/reverse_api/playwright_codegen.py:48-130]() generates complete Playwright scripts:

- **Deduplication**: Removes redundant fills for same selector ([line 16-38]())
- **Stealth settings**: Includes Chrome arguments and user agent ([line 59-80]())
- **Navigation filtering**: Skips duplicate navigations to same base URL ([line 106-111]())
- **Timing**: Adds 1-second delays between actions for stability ([line 114]())

**Sources:** [src/reverse_api/browser.py:227-409](), [src/reverse_api/action_recorder.py](), [src/reverse_api/playwright_codegen.py]()

## Stealth Mechanisms

The browser system implements three layers of bot detection evasion:

### Layer 1: STEALTH_JS Injection

[src/reverse_api/browser.py:53-178]() defines a 175-line JavaScript payload injected via `page.add_init_script()`:

| Evasion Technique | Code Reference | Purpose |
|-------------------|----------------|---------|
| `navigator.webdriver = undefined` | [line 54-57]() | Hide automation flag |
| Fake plugin list | [line 60-72]() | Mimic real browser plugins |
| `navigator.languages` | [line 75-77]() | Set realistic locale |
| Chrome runtime properties | [line 99-106]() | Add authentic Chrome API objects |
| WebGL vendor/renderer spoofing | [line 118-139]() | Consistent hardware fingerprint |
| Hardware concurrency/memory | [line 154-161]() | Realistic system specs (8 cores, 8GB) |
| Delete CDC properties | [line 89-94]() | Remove Chrome DevTools artifacts |

### Layer 2: Chrome Launch Arguments

[src/reverse_api/browser.py:504-534]() specifies 30+ arguments to disable automation features:

```python
chrome_args = [
    "--disable-blink-features=AutomationControlled",  # Primary automation flag
    "--disable-infobars",                              # "Chrome is being controlled" banner
    "--disable-extensions",                            # Prevent extension conflicts
    "--disable-webrtc-hw-encoding",                    # WebRTC fingerprinting
    "--force-webrtc-ip-handling-policy=disable_non_proxied_udp",
    # ... 25 more flags
]
```

### Layer 3: playwright-stealth Library

[src/reverse_api/browser.py:563-564]() applies the `playwright-stealth` library:

```python
stealth = Stealth()
stealth.apply_stealth_sync(self._context)
```

This library patches additional fingerprinting vectors beyond custom injections.

### User Agent Rotation

[src/reverse_api/browser.py:45-50]() defines realistic user agents:

- Chrome 130 and 131 (latest as of late 2024/2025)
- macOS 10.15.7 and Windows 10 variants
- Randomly selected per session

**Sources:** [src/reverse_api/browser.py:45-178](), [src/reverse_api/browser.py:504-567]()

## Agent Provider Integration

`AgentBrowser` supports two agent providers with different model ecosystems:

### browser-use Provider

[src/reverse_api/browser.py:858-1111]() implements integration with the browser-use library:

**Supported Models** (via [line 680-731]()):
- `bu-llm`: Browser-Use's hosted LLM service (requires `BROWSER_USE_API_KEY`)
- `openai/{model}`: OpenAI models (requires `OPENAI_API_KEY`)
- `google/{model}`: Google models (requires `GOOGLE_API_KEY`)
- `anthropic/{model}`: Anthropic models (requires `ANTHROPIC_API_KEY`)

**Initialization** ([line 918-943]()):
```python
if provider == "bu-llm":
    llm = ChatBrowserUse(api_key=api_key)
elif provider == "openai":
    llm = ChatOpenAI(model=model_name, api_key=api_key)
elif provider == "google":
    llm = ChatGoogle(model=model_name, api_key=api_key)
```

**Task Execution** ([line 980-1021]()):
- Creates `Agent` with task string and LLM
- Runs with timeout (default 300 seconds)
- Returns `AgentResult` with actions taken and HAR data

### Stagehand Provider

[src/reverse_api/browser.py:1113-1260]() implements Stagehand integration:

**Supported Models** (via [line 705-727]()):
- OpenAI Computer Use models: `openai/computer-use-preview-2025-03-11`
- Anthropic Computer Use models: `anthropic/claude-sonnet-4-5-20250929`, `claude-haiku-4-5-20251001`, `claude-opus-4-5-20251101`

**Execution Flow** ([line 1183-1234]()):
1. Launch browser with CDP enabled on port 9222
2. Create `Stagehand` instance with `act()` method
3. Execute task with streaming logger (suppressed via `_null_logger`)
4. Reconstruct HAR from Stagehand's internal request tracking

**Sources:** [src/reverse_api/browser.py:680-731](), [src/reverse_api/browser.py:858-1260]()

## Chrome Extension Integration

The browser system also includes a Chrome extension for HAR capture in regular browser usage (WIP/Beta):

```mermaid
graph LR
    ChromeExtension["Chrome Extension<br/>(chrome-extension/)"]
    DebuggerAPI["Chrome Debugger API<br/>(chrome.debugger)"]
    HarManager["HarCaptureManager<br/>(capture.ts:94-444)"]
    
    ChromeExtension --> HarManager
    HarManager --> DebuggerAPI
    
    DebuggerAPI --> NetworkEvents["Network Events<br/>- requestWillBeSent<br/>- responseReceived<br/>- loadingFinished"]
    
    NetworkEvents --> HARFile["recording.har"]
```

[chrome-extension/src/shared/capture.ts:94-444]() implements `HarCaptureManager`:

- **Debugger Attachment** ([line 105-132]()): Attaches to tab with `chrome.debugger.attach()`
- **Network Monitoring** ([line 152-174]()): Listens to `Network.*` events
- **HAR Building** ([line 359-382]()): Constructs standard HAR 1.2 format
- **Restricted URL Handling** ([line 415-424]()): Blocks capture on `chrome:`, `chrome-extension:`, etc.

**Run ID Generation** ([line 5-10]()): Uses format `crx-{8-hex-chars}` to distinguish extension captures

**Sources:** [chrome-extension/src/shared/capture.ts:1-446]()

## Integration with Engineers

The browser system is the first phase of the reverse engineering pipeline. All session types produce HAR files that feed into the Engineering System:

### Standard Flow (Manual/Agent → Engineer)

1. Browser session captures traffic to `har/<run_id>/recording.har`
2. CLI dispatches to `ClaudeEngineer` or `OpenCodeEngineer` ([#5.2](#5.2), [#5.3](#5.3))
3. Engineer reads HAR and generates API client code
4. Output saved to `scripts/<run_id>/` directory

### Auto Flow (MCP → Integrated)

1. Auto engineer starts MCP server with `--run-id` flag
2. LLM controls browser via MCP tools (`browser_navigate`, `browser_click`, etc.)
3. LLM calls `browser_close()` → HAR saved automatically
4. Same LLM session reads HAR and generates code (no separate engineer dispatch)

**Coordination via run_id**: The `run_id` parameter links all artifacts:
- Browser session: `ManualBrowser(run_id=...)`
- HAR path: `har/{run_id}/recording.har`
- Output directory: `scripts/{run_id}/`
- Session history: `history.json[run_id]`

**Sources:** [src/reverse_api/browser.py:192-825](), [src/reverse_api/auto_engineer.py:30-580]()

---

# Page: ManualBrowser

# ManualBrowser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/reverse_api/action_recorder.py](src/reverse_api/action_recorder.py)
- [src/reverse_api/browser.py](src/reverse_api/browser.py)
- [src/reverse_api/collector.py](src/reverse_api/collector.py)
- [src/reverse_api/collector_ui.py](src/reverse_api/collector_ui.py)
- [src/reverse_api/playwright_codegen.py](src/reverse_api/playwright_codegen.py)

</details>



## Purpose and Scope

The `ManualBrowser` system provides user-driven browser automation with network traffic capture for reverse engineering. It launches a Playwright-controlled browser session, records all HTTP traffic to HAR format, and optionally captures user actions for Playwright script generation. This component is specifically designed for **Manual Mode**, where human users interact with websites while the system captures data in the background.

For AI-driven autonomous browsing, see [AgentBrowser](#6.2). For real-time LLM-controlled browsing via MCP, see [Auto Mode Engineers](#5.4). For HAR capture mechanisms across all modes, see [HAR Capture](#6.4).

---

## Class Architecture

The `ManualBrowser` class is the primary interface for manual browser sessions. It orchestrates Playwright automation, stealth mechanisms, HAR recording, and optional action recording.

```mermaid
classDiagram
    class ManualBrowser {
        +str run_id
        +str prompt
        +str output_dir
        +bool use_real_chrome
        +bool enable_action_recording
        +Path har_dir
        +Path har_path
        +Path metadata_path
        +ActionRecorder action_recorder
        -Browser _browser
        -BrowserContext _context
        -bool _using_persistent
        +start(start_url) Path
        +close() Path
        -_start_with_real_chrome(start_url) Path
        -_start_with_stealth_chromium(start_url) Path
        -_inject_stealth(page) None
        -_inject_action_recorder(page) None
        -_save_metadata(end_time) None
        -_handle_signal(signum, frame) None
    }
    
    class ActionRecorder {
        +List~RecordedAction~ actions
        +add_action(action) None
        +get_actions() List~RecordedAction~
        +save(path) None
        +load(path) ActionRecorder
    }
    
    class RecordedAction {
        +str type
        +str selector
        +str value
        +str url
        +float timestamp
        +dict metadata
    }
    
    ManualBrowser --> ActionRecorder
    ActionRecorder --> RecordedAction
```

**Sources:** [src/reverse_api/browser.py:192-678](), [src/reverse_api/action_recorder.py:1-52]()

---

## Browser Launch Modes

`ManualBrowser` supports two distinct launch modes with different stealth characteristics:

| Mode | Binary | Profile | Stealth Level | Use Case |
|------|--------|---------|---------------|----------|
| **Real Chrome** | System Chrome | Temporary copy of user profile | Maximum | Sites with strong bot detection |
| **Stealth Chromium** | Playwright binary | Fresh profile + patches | High | General purpose |

### Real Chrome Mode

Real Chrome mode (`use_real_chrome=True`) uses the user's actual Chrome installation via Playwright's `channel="chrome"` option. This provides maximum stealth by using authentic browser fingerprints.

```mermaid
flowchart TB
    Start["start(start_url)"]
    CheckProfile["get_chrome_profile_dir()"]
    HasProfile{Profile exists?}
    CreateTemp["Create temp profile dir"]
    LaunchPersistent["launch_persistent_context()<br/>channel='chrome'"]
    CloseExisting["Close existing pages"]
    NewPage["context.new_page()"]
    InjectRecorder["_inject_action_recorder(page)"]
    Navigate["page.goto(start_url)"]
    Wait["Wait for user to close"]
    Cleanup["Clean up temp profile"]
    Fallback["_start_with_stealth_chromium()"]
    
    Start --> CheckProfile
    CheckProfile --> HasProfile
    HasProfile -->|Yes| CreateTemp
    HasProfile -->|No| Fallback
    CreateTemp --> LaunchPersistent
    LaunchPersistent --> CloseExisting
    CloseExisting --> NewPage
    NewPage --> InjectRecorder
    InjectRecorder --> Navigate
    Navigate --> Wait
    Wait --> Cleanup
```

**Key Implementation Details:**

- Uses `launch_persistent_context()` instead of `launch()` + `new_context()` [src/reverse_api/browser.py:453-465]()
- Copies user's Chrome profile to temporary directory to avoid conflicts [src/reverse_api/browser.py:438-444]()
- Sets `_using_persistent = True` to prevent calling `browser.close()` on context [src/reverse_api/browser.py:466]()
- Warns users to only use the first tab as HAR recording may not capture additional tabs [src/reverse_api/browser.py:447-448]()

**Sources:** [src/reverse_api/browser.py:433-500](), [src/reverse_api/browser.py:185-189]()

### Stealth Chromium Mode

Stealth Chromium mode uses Playwright's bundled Chromium with extensive evasion techniques:

```mermaid
flowchart TB
    Start["_start_with_stealth_chromium()"]
    Launch["chromium.launch()<br/>with STEALTH_ARGS"]
    NewContext["browser.new_context()<br/>with HAR recording"]
    ApplyStealth["Stealth().apply_stealth_sync()"]
    InjectJS["context.add_init_script(STEALTH_JS)"]
    NewPage["context.new_page()"]
    InjectRecorder["_inject_action_recorder()"]
    Navigate["page.goto()"]
    Wait["Wait for user to close"]
    
    Start --> Launch
    Launch --> NewContext
    NewContext --> ApplyStealth
    ApplyStealth --> InjectJS
    InjectJS --> NewPage
    NewPage --> InjectRecorder
    InjectRecorder --> Navigate
    Navigate --> Wait
```

**Sources:** [src/reverse_api/browser.py:501-588]()

---

## Stealth Mechanisms

The system employs a multi-layered approach to avoid bot detection:

### Layer 1: Chrome Launch Arguments

Comprehensive command-line arguments disable automation indicators:

```mermaid
graph LR
    subgraph "Automation Flags"
        A1["--disable-blink-features=<br/>AutomationControlled"]
        A2["--disable-infobars"]
    end
    
    subgraph "Background Services"
        B1["--disable-background-networking"]
        B2["--disable-default-apps"]
        B3["--disable-extensions"]
        B4["--disable-sync"]
    end
    
    subgraph "Rendering Optimizations"
        C1["--disable-backgrounding-<br/>occluded-windows"]
        C2["--disable-renderer-<br/>backgrounding"]
        C3["--disable-background-<br/>timer-throttling"]
    end
    
    subgraph "Network Flags"
        D1["--disable-webrtc-hw-encoding"]
        D2["--force-webrtc-ip-handling-<br/>policy=disable_non_proxied_udp"]
    end
```

**Full argument list:** [src/reverse_api/browser.py:504-534]()

### Layer 2: playwright-stealth Library

The `Stealth` class from `playwright-stealth` applies additional JavaScript evasions:

[src/reverse_api/browser.py:562-564]()

### Layer 3: Custom JavaScript Injection

A comprehensive `STEALTH_JS` script overrides detection vectors:

| Override Target | Purpose | Lines |
|----------------|---------|-------|
| `navigator.webdriver` | Set to `undefined` instead of `true` | [src/reverse_api/browser.py:54-57]() |
| `navigator.plugins` | Mock realistic plugin list | [src/reverse_api/browser.py:59-72]() |
| `navigator.languages` | Set realistic language array | [src/reverse_api/browser.py:74-77]() |
| `window.cdc_*` properties | Remove automation markers | [src/reverse_api/browser.py:88-93]() |
| `window.chrome.runtime` | Create authentic Chrome runtime object | [src/reverse_api/browser.py:95-106]() |
| `WebGLRenderingContext.getParameter` | Spoof hardware renderer info | [src/reverse_api/browser.py:118-139]() |
| `navigator.hardwareConcurrency` | Set realistic CPU core count | [src/reverse_api/browser.py:154-156]() |
| `navigator.deviceMemory` | Set realistic memory amount | [src/reverse_api/browser.py:159-161]() |

**Complete stealth script:** [src/reverse_api/browser.py:53-178]()

### Layer 4: Context Configuration

Realistic browser context settings:

[src/reverse_api/browser.py:543-560]()

Key settings include:
- Realistic user agent from `USER_AGENTS` array [src/reverse_api/browser.py:45-50]()
- Locale and timezone configuration
- Screen resolution and color scheme
- HTTP headers including `sec-ch-ua` Chrome hints

**Sources:** [src/reverse_api/browser.py:53-178](), [src/reverse_api/browser.py:504-560]()

---

## Action Recording System

When `enable_action_recording=True`, the system captures user interactions for Playwright script generation.

### Architecture

```mermaid
sequenceDiagram
    participant MB as ManualBrowser
    participant Page as Playwright Page
    participant JS as Injected JavaScript
    participant Console as Browser Console
    participant AR as ActionRecorder
    participant File as actions.json
    
    MB->>Page: add_init_script(recorder_js)
    MB->>Page: on("console", on_console)
    
    User->>Page: Interact (click/fill/navigate)
    Page->>JS: Event fires
    JS->>JS: buildSelector(element)
    JS->>Console: console.log("__ACTION__" + JSON)
    Console->>MB: console message event
    MB->>MB: Parse action JSON
    MB->>AR: add_action(RecordedAction)
    
    Note over MB: Session ends
    MB->>AR: save(actions_path)
    AR->>File: Write JSON array
```

### Selector Building Strategy

The action recorder uses a priority-based selector strategy:

```mermaid
flowchart TB
    Start["buildSelector(element)"]
    P1{Has data-testid<br/>within 3 parents?}
    P2{Element has<br/>short ID?}
    P3{Parent has short ID<br/>within 5 levels?}
    P4{Has name<br/>attribute?}
    P5{Has aria-label?}
    P6{Is button/link<br/>with text?}
    P7{Has stable<br/>class name?}
    
    R1["'[data-testid=\"...\"]'"]
    R2["'#elementId'"]
    R3["'#parentId > path'"]
    R4["'[name=\"...\"]'"]
    R5["'[aria-label=\"...\"]'"]
    R6["'button:has-text(\"...\")'"]
    R7["'tag.class >> nth=N'"]
    R8["'tag'"]
    
    Start --> P1
    P1 -->|Yes| R1
    P1 -->|No| P2
    P2 -->|Yes| R2
    P2 -->|No| P3
    P3 -->|Yes| R3
    P3 -->|No| P4
    P4 -->|Yes| R4
    P4 -->|No| P5
    P5 -->|Yes| R5
    P5 -->|No| P6
    P6 -->|Yes| R6
    P6 -->|No| P7
    P7 -->|Yes| R7
    P7 -->|No| R8
```

**Implementation:** [src/reverse_api/browser.py:245-317]()

This prioritization ensures selectors are:
1. **Stable** - Prefer `data-testid` and element IDs that don't change
2. **Semantic** - Use ARIA labels and role-based selectors when possible
3. **Unique** - Verify selector matches only one element when applicable

### Captured Action Types

| Action Type | Trigger | Recorded Fields |
|------------|---------|-----------------|
| `click` | `document.addEventListener('click')` | `type`, `selector`, `timestamp` |
| `fill` | `document.addEventListener('input')` on INPUT/TEXTAREA | `type`, `selector`, `value`, `timestamp` |
| `press` | `document.addEventListener('keydown')` for Enter key | `type`, `selector`, `value`, `timestamp` |
| `navigate` | Page load in top-level frame | `type`, `url`, `timestamp` |

**Event listener registration:** [src/reverse_api/browser.py:241-380]()

### Console Log Interception

The recorder uses a novel approach that injects JavaScript to log actions with a special prefix, then intercepts console messages:

[src/reverse_api/browser.py:383-409]()

This approach:
- Works reliably across all frames including iframes
- Doesn't require maintaining browser-side state
- Avoids complex CDP (Chrome DevTools Protocol) integration
- Provides simple JSON serialization

**Sources:** [src/reverse_api/browser.py:227-409](), [src/reverse_api/action_recorder.py:1-52]()

---

## HAR Capture Workflow

The system uses Playwright's built-in HAR recording via the `record_har_path` context option.

```mermaid
flowchart TB
    Start["Browser launch"]
    Config["Context created with<br/>record_har_path=har_path"]
    Record["All network traffic<br/>captured automatically"]
    UserInteract["User navigates<br/>and interacts"]
    Close["Browser/context closes"]
    Flush["Wait 1 second for<br/>network flush"]
    ContextClose["context.close()"]
    HARWrite["Playwright writes<br/>recording.har"]
    Verify["Verify HAR file exists<br/>and check size"]
    
    Start --> Config
    Config --> Record
    Record --> UserInteract
    UserInteract --> Close
    Close --> Flush
    Flush --> ContextClose
    ContextClose --> HARWrite
    HARWrite --> Verify
```

**Key implementation details:**

[src/reverse_api/browser.py:544-545]() or [src/reverse_api/browser.py:457-458]()

The `record_har_content="embed"` option includes response bodies in the HAR file, which is essential for reverse engineering API responses.

**HAR finalization:** [src/reverse_api/browser.py:615-646]()

The system:
1. Waits 1 second to ensure all pending network requests complete
2. Closes the context, triggering HAR file write
3. Verifies file existence and reports size
4. Handles errors gracefully, checking if file exists despite exceptions

**Sources:** [src/reverse_api/browser.py:543-560](), [src/reverse_api/browser.py:615-678]()

---

## Session Lifecycle

### Initialization

```mermaid
flowchart LR
    Init["__init__()"]
    SetParams["Set run_id, prompt,<br/>output_dir, flags"]
    CreatePaths["har_dir = get_har_dir()<br/>har_path = har_dir / 'recording.har'"]
    CreateRecorder["action_recorder = ActionRecorder()<br/>if enabled"]
    
    Init --> SetParams
    SetParams --> CreatePaths
    CreatePaths --> CreateRecorder
```

**Constructor:** [src/reverse_api/browser.py:200-226]()

### Execution Flow

```mermaid
sequenceDiagram
    participant CLI as CLI/User
    participant MB as ManualBrowser
    participant PW as Playwright
    participant Browser as Chrome/Chromium
    participant User as Human User
    
    CLI->>MB: start(start_url)
    MB->>MB: Register signal handlers<br/>(SIGINT, SIGTERM)
    MB->>PW: sync_playwright().start()
    
    alt use_real_chrome=True
        MB->>Browser: launch_persistent_context()<br/>channel="chrome"
    else use_real_chrome=False
        MB->>Browser: launch() + new_context()
    end
    
    MB->>Browser: Inject stealth scripts
    MB->>Browser: Enable action recording (if enabled)
    MB->>Browser: Navigate to start_url or google.com
    
    Note over User,Browser: User interacts with browser
    Browser-->>MB: Console events (if recording)
    
    User->>Browser: Close browser window
    Browser-->>MB: Context pages empty
    MB->>MB: close()
    MB->>MB: Save HAR, metadata, actions
    MB-->>CLI: Return har_path
```

**Sources:** [src/reverse_api/browser.py:590-614](), [src/reverse_api/browser.py:615-678]()

### Signal Handling

The system registers handlers for graceful shutdown:

[src/reverse_api/browser.py:423-427](), [src/reverse_api/browser.py:595-596]()

This ensures that if the user presses Ctrl+C:
1. The handler calls `close()` immediately
2. HAR file is saved properly
3. Metadata and actions are written
4. Process exits cleanly

### Metadata Generation

At session end, metadata is written to `metadata.json`:

[src/reverse_api/browser.py:411-421](), [src/reverse_api/browser.py:664]()

Metadata includes:
- `run_id` - Unique session identifier
- `prompt` - User's goal/task description
- `start_time` - ISO timestamp when session started
- `end_time` - ISO timestamp when session ended
- `har_file` - Absolute path to recording.har

**Sources:** [src/reverse_api/browser.py:423-427](), [src/reverse_api/browser.py:590-678]()

---

## Integration with Other Systems

### CLI Integration

The CLI dispatches to `ManualBrowser` when the user selects Manual Mode:

```mermaid
graph LR
    CLI["cli.py<br/>manual_mode()"]
    MB["ManualBrowser"]
    HAR["recording.har"]
    Eng["Engineer<br/>(if not @record-only)"]
    
    CLI -->|run_id, prompt| MB
    MB -->|har_path| CLI
    CLI -->|Check @record-only| Decision{Has tag?}
    Decision -->|Yes| Display["Display run_id<br/>for later use"]
    Decision -->|No| Eng
    HAR --> Eng
```

**Related:** See [CLI System](#4.1) for complete dispatch logic.

### Action to Script Generation

When both action recording is enabled and `@codegen` tag is present:

```mermaid
flowchart LR
    Actions["actions.json"]
    Loader["ActionRecorder.load()"]
    Generator["PlaywrightCodeGenerator"]
    Script["automation.py"]
    
    Actions --> Loader
    Loader --> Generator
    Generator --> Script
```

**Implementation:** [src/reverse_api/playwright_codegen.py:1-131]()

The `PlaywrightCodeGenerator` class:
1. Loads recorded actions from JSON
2. Cleans duplicate fills and redundant events [src/reverse_api/playwright_codegen.py:16-38]()
3. Generates a complete Playwright script with stealth arguments [src/reverse_api/playwright_codegen.py:48-130]()
4. Includes proper selector escaping and timeout management

**Related:** See [Playwright Script Generation](#8.3) for output format details.

### HAR to Engineer Pipeline

The HAR file produced by `ManualBrowser` is consumed by engineer classes:

```mermaid
graph TB
    MB["ManualBrowser"]
    HAR["har_dir/recording.har"]
    Meta["har_dir/metadata.json"]
    
    subgraph "Engineers (if not @record-only)"
        CE["ClaudeEngineer"]
        OE["OpenCodeEngineer"]
    end
    
    Output["scripts_dir/<br/>client code"]
    
    MB --> HAR
    MB --> Meta
    HAR --> CE
    HAR --> OE
    CE --> Output
    OE --> Output
```

**Related:** See [Reverse Engineering Pipeline](#4.3) and [ClaudeEngineer](#5.2)/[OpenCodeEngineer](#5.3) for analysis logic.

**Sources:** [src/reverse_api/browser.py:192-678](), [src/reverse_api/playwright_codegen.py:1-131]()

---

## Configuration Options

The `ManualBrowser` constructor accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `run_id` | `str` | Required | Unique identifier for this session |
| `prompt` | `str` | Required | User's goal/task description |
| `output_dir` | `str \| None` | `None` | Custom output directory (defaults to `~/.reverse-api/`) |
| `use_real_chrome` | `bool` | `True` | Use real Chrome vs stealth Chromium |
| `enable_action_recording` | `bool` | `False` | Capture user interactions for script generation |

**Constructor signature:** [src/reverse_api/browser.py:200-212]()

**Sources:** [src/reverse_api/browser.py:200-226]()

---

## File Outputs

A typical `ManualBrowser` session produces the following files:

```
~/.reverse-api/har/{run_id}/
├── recording.har          # HTTP Archive with all network traffic
├── metadata.json          # Session metadata (timestamps, prompt, etc.)
└── actions.json           # Recorded user actions (if enabled)
```

### recording.har

Standard HAR 1.2 format with embedded content:
- All HTTP requests and responses
- Headers, cookies, timing information
- Response bodies embedded as base64 or text

### metadata.json

[src/reverse_api/browser.py:411-421]()

### actions.json

[src/reverse_api/action_recorder.py:35-39]()

Array of `RecordedAction` objects with fields: `type`, `selector`, `value`, `url`, `timestamp`, `metadata`.

**Sources:** [src/reverse_api/browser.py:411-421](), [src/reverse_api/browser.py:669-675](), [src/reverse_api/action_recorder.py:35-39]()

---

# Page: AgentBrowser

# AgentBrowser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/reverse_api/browser.py](src/reverse_api/browser.py)

</details>



## Purpose and Scope

This document describes the `AgentBrowser` class, which manages autonomous browser sessions driven by AI agents with HAR recording capabilities. The class supports two agent providers: **browser-use** and **Stagehand**, each with different LLM integrations and automation strategies.

For manual browser sessions driven by user interaction, see [ManualBrowser](#6.1). For browser automation via MCP in Auto Mode, see [Auto Mode Engineers](#5.4). For HAR capture mechanisms, see [HAR Capture](#6.4).

**Sources:** [src/reverse_api/browser.py:792-1243]()

---

## Overview

The `AgentBrowser` class provides AI-driven browser automation for Agent Mode operations. It abstracts two distinct agent libraries behind a unified interface, handling provider-specific initialization, API key validation, model selection, and HAR recording configuration.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Multi-provider support** | Supports browser-use and Stagehand agent libraries |
| **LLM flexibility** | browser-use supports OpenAI, Google, and proprietary bu-llm; Stagehand supports OpenAI and Anthropic Computer Use models |
| **HAR recording** | Both providers capture network traffic to HAR files via provider-specific mechanisms |
| **API key validation** | Pre-execution validation prevents runtime failures |
| **Metadata tracking** | Records run details, agent configuration, and execution results |
| **Error recovery** | Graceful error handling with detailed error reporting |

**Sources:** [src/reverse_api/browser.py:792-849]()

---

## Class Structure and Initialization

```mermaid
classDiagram
    class AgentBrowser {
        +str run_id
        +str prompt
        +str|None output_dir
        +int timeout
        +str browser_use_model
        +str stagehand_model
        +str agent_provider
        +str|None start_url
        +Path har_dir
        +Path har_path
        +Path metadata_path
        +str|None _start_time
        +int _cdp_port
        +__init__(run_id, prompt, ...)
        +start() Path
        -_run_with_har_capture(cdp_url) dict
        -_run_with_browser_use() dict
        -_run_with_stagehand() dict
        -_save_metadata(end_time, result) None
    }
    
    class run_agent_browser {
        <<function>>
        +run_agent_browser(run_id, prompt, ...) Path
    }
    
    class parse_agent_model {
        <<function>>
        +parse_agent_model(agent_model, agent_provider) tuple
    }
    
    class validate_api_key {
        <<function>>
        +validate_api_key(provider, agent_provider) tuple
    }
    
    class get_required_api_key {
        <<function>>
        +get_required_api_key(provider, agent_provider) tuple
    }
    
    run_agent_browser --> AgentBrowser : creates
    AgentBrowser --> parse_agent_model : uses
    AgentBrowser --> validate_api_key : uses
    validate_api_key --> get_required_api_key : uses
```

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `run_id` | `str` | Required | Unique identifier linking HAR file to output directory |
| `prompt` | `str` | Required | Natural language task description for the agent |
| `output_dir` | `str \| None` | `None` | Custom output directory (defaults to `har/` subdirectory) |
| `timeout` | `int` | `300` | Maximum execution time in seconds |
| `browser_use_model` | `str` | `"bu-llm"` | Model specification for browser-use provider |
| `stagehand_model` | `str` | `"openai/computer-use-preview-2025-03-11"` | Model specification for Stagehand provider |
| `agent_provider` | `str` | `"browser-use"` | Agent library to use (`"browser-use"` or `"stagehand"`) |
| `start_url` | `str \| None` | `None` | Initial URL to navigate to before executing task |

**Sources:** [src/reverse_api/browser.py:800-827]()

---

## Agent Provider Selection and Model Parsing

### Model Specification Format

The `parse_agent_model` function interprets model strings in two formats:

```mermaid
flowchart TD
    Input["agent_model string"]
    
    IsBuLlm{"Is 'bu-llm'?"}
    HasSlash{"Contains '/'?"}
    Split["Split on '/'"]
    ValidateProvider["Validate provider + model"]
    
    BuLlmResult["Return ('bu-llm', None)"]
    ProviderResult["Return (provider, model_name)"]
    Error["Raise ValueError"]
    
    Input --> IsBuLlm
    IsBuLlm -->|Yes| BuLlmResult
    IsBuLlm -->|No| HasSlash
    HasSlash -->|Yes| Split
    HasSlash -->|No| Error
    Split --> ValidateProvider
    ValidateProvider -->|Valid| ProviderResult
    ValidateProvider -->|Invalid| Error
```

**Supported Formats:**

| Format | Example | Provider | Model |
|--------|---------|----------|-------|
| `bu-llm` | `bu-llm` | `bu-llm` | `None` (uses proprietary Browser-Use LLM) |
| `{provider}/{model}` | `openai/gpt-4` | `openai` | `gpt-4` |
| `{provider}/{model}` | `google/gemini-pro` | `google` | `gemini-pro` |
| `{provider}/{model}` | `anthropic/claude-sonnet-4-5-20250929` | `anthropic` | `claude-sonnet-4-5-20250929` |

### Stagehand Model Validation

When `agent_provider="stagehand"`, the parser enforces Computer Use model restrictions:

**OpenAI Computer Use Models:**
- `computer-use-preview-2025-03-11`

**Anthropic Computer Use Models:**
- `claude-sonnet-4-5-20250929`
- `claude-haiku-4-5-20251001`
- `claude-opus-4-5-20251101`

**Sources:** [src/reverse_api/browser.py:680-732]()

---

## API Key Validation System

```mermaid
flowchart LR
    Provider["Provider string"]
    
    GetEnvVar["get_required_api_key()"]
    CheckEnv{"API key<br/>exists?"}
    
    ValidResult["Return (True, None)"]
    ErrorResult["Return (False, error_msg)"]
    
    Provider --> GetEnvVar
    GetEnvVar --> CheckEnv
    CheckEnv -->|Yes| ValidResult
    CheckEnv -->|No| ErrorResult
```

### Environment Variable Mapping

The `get_required_api_key` function maps providers to environment variables:

| Provider | Environment Variable | Display Name |
|----------|---------------------|--------------|
| `bu-llm` | `BROWSER_USE_API_KEY` | Browser-Use API key |
| `openai` | `OPENAI_API_KEY` | OpenAI API key |
| `google` | `GOOGLE_API_KEY` | Google API key |
| `anthropic` | `ANTHROPIC_API_KEY` | Anthropic API key |

**Stagehand Override:** When `agent_provider="stagehand"`, only `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` are valid, regardless of provider parameter.

**Sources:** [src/reverse_api/browser.py:734-790]()

---

## browser-use Integration

### Execution Flow

```mermaid
sequenceDiagram
    participant AB as AgentBrowser
    participant Env as Environment
    participant BU as browser_use library
    participant Browser as Browser instance
    participant Agent as Agent instance
    participant HAR as HAR file
    
    AB->>Env: Set BROWSER_USE_LOGGING_LEVEL=WARNING
    AB->>BU: Import and suppress logs
    AB->>AB: parse_agent_model()
    AB->>AB: validate_api_key()
    
    alt bu-llm provider
        AB->>BU: ChatBrowserUse(api_key)
    else openai provider
        AB->>BU: ChatOpenAI(model, api_key)
    else google provider
        AB->>BU: ChatGoogle(model, api_key)
    end
    
    AB->>Browser: Browser(record_har_path, record_har_mode, record_har_content)
    AB->>Browser: await start()
    
    AB->>Agent: Agent(task, llm, browser)
    AB->>Agent: await run()
    
    Agent-->>AB: agent_result
    AB->>AB: Extract final_result()
    
    AB->>Browser: await stop()
    Browser->>HAR: Write network traffic
    
    AB-->>AB: Return result dict
```

### browser-use LLM Initialization

The class creates provider-specific LLM instances based on the parsed model:

```python
# Simplified illustration - see actual code
if provider == "bu-llm":
    llm = ChatBrowserUse(api_key=api_key)
elif provider == "openai":
    llm = ChatOpenAI(model=model_name, api_key=api_key)
elif provider == "google":
    llm = ChatGoogle(model=model_name, api_key=api_key)
```

### HAR Recording via browser-use

browser-use provides built-in HAR recording through its `Browser` class:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `record_har_path` | `str(self.har_path)` | Output file path for HAR recording |
| `record_har_mode` | `"full"` | Capture all network traffic |
| `record_har_content` | `"embed"` | Embed response bodies in HAR |

**Sources:** [src/reverse_api/browser.py:858-1000]()

---

## Stagehand Integration

### Execution Flow

```mermaid
sequenceDiagram
    participant AB as AgentBrowser
    participant SH as Stagehand instance
    participant Ctx as stagehand.context
    participant HAR as HAR file
    participant Agent as stagehand.agent()
    
    AB->>AB: _suppress_stagehand_logs()
    AB->>SH: Stagehand(env="LOCAL", verbose=0)
    AB->>SH: await init()
    
    AB->>HAR: Write empty HAR structure
    AB->>Ctx: route_from_har(har_path, update=True)
    
    Note over Ctx,HAR: route_from_har with update=True<br/>records network traffic to HAR
    
    alt anthropic provider
        AB->>SH: agent(provider="anthropic", model, api_key)
    else openai provider
        AB->>SH: agent(provider="openai", model, api_key)
    end
    
    AB->>Agent: await execute({instruction, maxSteps})
    Agent-->>AB: agent_result
    
    AB->>AB: Extract success/message/result
    AB->>SH: await close()
    SH->>HAR: Finalize HAR recording
    
    AB-->>AB: Return result dict
```

### Stagehand HAR Capture Mechanism

Unlike browser-use, Stagehand doesn't have native HAR recording. The implementation uses Playwright's `route_from_har` with `update=True`:

**Initialization Steps:**

1. **Create empty HAR structure** with proper log format [src/reverse_api/browser.py:1050-1063]()
2. **Call `route_from_har`** on Stagehand's context with `update=True` parameter [src/reverse_api/browser.py:1067-1071]()
3. **Set `not_found="abort"`** to prevent replay mode behavior

This technique leverages Playwright's HAR recording capability while using Stagehand's agent framework.

### Agent Options Configuration

```python
agent_options = {
    "api_key": api_key,
}

if provider == "anthropic":
    agent = stagehand.agent(
        provider="anthropic",
        model=model_name,
        options=agent_options,
    )
else:
    agent = stagehand.agent(
        provider="openai",
        model=model_name,
        options=agent_options,
    )
```

### Task Execution Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `instruction` | `str` | Task description, optionally prepended with start URL |
| `maxSteps` | `int` | Calculated as `timeout // 10` to convert timeout seconds to step limit |

**Sources:** [src/reverse_api/browser.py:1002-1183]()

---

## Result Extraction and Metadata Storage

### Result Dictionary Structure

Both providers return a standardized result dictionary:

| Key | Type | Description |
|-----|------|-------------|
| `success` | `bool` | Whether the task completed successfully |
| `message` | `str \| None` | Final result message or task output |
| `error` | `str \| None` | Error description if task failed |

### browser-use Result Extraction

```mermaid
flowchart TD
    AgentResult["agent_result from agent.run()"]
    
    HasFinalResult{"hasattr(agent_result,<br/>'final_result')?"}
    IsCallable{"Is callable?"}
    
    Call["final_result()"]
    Direct["Use final_result directly"]
    Default["Use 'Task completed'"]
    
    SetMessage["Set result['message']"]
    
    AgentResult --> HasFinalResult
    HasFinalResult -->|Yes| IsCallable
    HasFinalResult -->|No| Default
    IsCallable -->|Yes| Call
    IsCallable -->|No| Direct
    Call --> SetMessage
    Direct --> SetMessage
    Default --> SetMessage
```

**Sources:** [src/reverse_api/browser.py:975-983]()

### Stagehand Result Extraction

Stagehand result extraction handles multiple possible response formats:

1. **Dictionary response:** Extract `success`, `message`, `result`, or `text` keys
2. **Object with `success` attribute:** Extract `message`, `result`, or `text` attributes
3. **String response:** Use directly as message, assume success
4. **Object with `message`/`result`/`text`:** Extract and determine success from `success` or `completed` attributes

**Sources:** [src/reverse_api/browser.py:1118-1161]()

### Metadata File Structure

The `_save_metadata` method writes a JSON file containing:

```json
{
  "run_id": "string",
  "prompt": "string",
  "mode": "agent",
  "agent_provider": "browser-use | stagehand",
  "agent_model": "string (selected model)",
  "browser_use_model": "string",
  "stagehand_model": "string",
  "start_time": "ISO timestamp",
  "end_time": "ISO timestamp",
  "har_file": "absolute path",
  "start_url": "string | null",
  "result": {
    "success": "boolean",
    "message": "string | null",
    "error": "string | null"
  }
}
```

**Sources:** [src/reverse_api/browser.py:829-849]()

---

## Public Interface and Entry Point

### `start()` Method

The `start()` method is the primary entry point for agent execution:

```mermaid
flowchart TD
    Start["start()"]
    
    RecordTime["Record start_time"]
    PrintInfo["Print run info to console"]
    RunAgent["asyncio.run(_run_with_har_capture())"]
    
    CheckSuccess{"result['success']?"}
    PrintSuccess["Print success + message"]
    PrintError["Print error"]
    
    SaveMeta["_save_metadata(timestamp, result)"]
    Return["Return har_path"]
    
    Start --> RecordTime
    RecordTime --> PrintInfo
    PrintInfo --> RunAgent
    RunAgent --> CheckSuccess
    CheckSuccess -->|True| PrintSuccess
    CheckSuccess -->|False| PrintError
    PrintSuccess --> SaveMeta
    PrintError --> SaveMeta
    SaveMeta --> Return
```

**Key Operations:**

1. **Record start time** using `get_timestamp()` [src/reverse_api/browser.py:1187]()
2. **Print execution metadata** to console [src/reverse_api/browser.py:1189-1192]()
3. **Execute agent task** via `asyncio.run()` to handle async execution [src/reverse_api/browser.py:1197]()
4. **Display results** with success/error formatting [src/reverse_api/browser.py:1199-1208]()
5. **Save metadata** with execution result [src/reverse_api/browser.py:1215-1216]()
6. **Return HAR path** for downstream processing [src/reverse_api/browser.py:1218]()

**Sources:** [src/reverse_api/browser.py:1185-1218]()

### `run_agent_browser()` Function

The module provides a convenience function for one-shot agent execution:

```python
def run_agent_browser(
    run_id: str,
    prompt: str,
    output_dir: str | None = None,
    timeout: int = 300,
    browser_use_model: str = "bu-llm",
    stagehand_model: str = "openai/computer-use-preview-2025-03-11",
    agent_provider: str = "browser-use",
    start_url: str | None = None,
) -> Path:
    """Run agent browser with HAR recording."""
```

This function instantiates `AgentBrowser` and calls `start()`, providing a single-call interface for agent execution.

**Sources:** [src/reverse_api/browser.py:1221-1242]()

---

## Log Suppression Mechanisms

Both agent providers generate verbose logging output. The class implements provider-specific suppression:

### browser-use Log Suppression

```mermaid
flowchart LR
    SetEnv["Set BROWSER_USE_LOGGING_LEVEL=WARNING"]
    Import["Import browser_use"]
    Suppress["suppress_browser_use_logs()"]
    
    SetEnv --> Import
    Import --> Suppress
    
    Suppress --> L1["browser_use → CRITICAL"]
    Suppress --> L2["Agent → CRITICAL"]
    Suppress --> L3["BrowserSession → CRITICAL"]
    Suppress --> L4["service → CRITICAL"]
    Suppress --> L5["tools → CRITICAL"]
```

**Implementation:** [src/reverse_api/browser.py:860-886]()

### Stagehand Log Suppression

Stagehand suppression uses:

1. **Pre-import suppression** via `_suppress_stagehand_logs()` [src/reverse_api/browser.py:30-36]()
2. **Null logger** passed to Stagehand constructor [src/reverse_api/browser.py:39-41]()
3. **stderr redirection** using `contextlib.redirect_stderr(_null_stderr)` [src/reverse_api/browser.py:1039-1041]()

**Sources:** [src/reverse_api/browser.py:1004, 1039-1041, 1079-1080, 1105-1106, 1168-1169]()

---

## Error Handling and Validation

### Pre-execution Validation

```mermaid
flowchart TD
    Start["Execute agent"]
    
    ParseModel["parse_agent_model()"]
    ParseError{"ValueError?"}
    
    ValidateKey["validate_api_key()"]
    KeyError{"API key missing?"}
    
    CreateLLM["Create LLM instance"]
    ImportError{"Import failed?"}
    
    RunAgent["Run agent task"]
    
    ReturnError["Return error dict"]
    
    Start --> ParseModel
    ParseModel --> ParseError
    ParseError -->|Yes| ReturnError
    ParseError -->|No| ValidateKey
    ValidateKey --> KeyError
    KeyError -->|Yes| ReturnError
    KeyError -->|No| CreateLLM
    CreateLLM --> ImportError
    ImportError -->|Yes| ReturnError
    ImportError -->|No| RunAgent
```

### Error Response Format

All errors return a standardized dictionary:

```python
{
    "success": False,
    "message": None,
    "error": "error description string"
}
```

**Common Error Scenarios:**

| Error Type | Cause | Error Message |
|------------|-------|---------------|
| Missing dependency | browser-use not installed | `"browser-use is required for agent mode..."` |
| Invalid model | Unsupported model format | `"Invalid agent_model format: ..."` |
| Missing API key | Environment variable not set | `"Missing {display_name}. Please set {env_var}..."` |
| Stagehand restriction | Non-CUA model for Stagehand | `"Unsupported {provider} model: ..."` |
| Import failure | LLM class not available | `"Failed to initialize {provider} LLM"` |

**Sources:** [src/reverse_api/browser.py:887-948, 1007-1032]()

---

## Integration with Agent Mode Workflow

### Agent Mode CLI Integration

The CLI dispatches to `AgentBrowser` when Agent Mode is selected:

```mermaid
flowchart LR
    CLI["CLI: agent mode"]
    GenRunId["generate_run_id()"]
    LoadConfig["Load config.json"]
    
    CreateAgent["AgentBrowser(...)"]
    StartAgent["agent.start()"]
    
    HARPath["HAR path returned"]
    DispatchEngineer["Dispatch to engineer"]
    
    CLI --> GenRunId
    GenRunId --> LoadConfig
    LoadConfig --> CreateAgent
    CreateAgent --> StartAgent
    StartAgent --> HARPath
    HARPath --> DispatchEngineer
```

**Configuration Parameters from config.json:**

- `agent_provider`: Determines whether to use browser-use or Stagehand
- `browser_use_model`: Model specification for browser-use
- `stagehand_model`: Model specification for Stagehand
- `output_language`: Used by downstream engineer for code generation

### Output Artifacts

| Artifact | Path | Description |
|----------|------|-------------|
| HAR file | `{output_dir}/{run_id}/recording.har` | Network traffic capture |
| Metadata | `{output_dir}/{run_id}/metadata.json` | Execution metadata and results |

These artifacts are consumed by the reverse engineering pipeline in Engineer Mode.

**Sources:** [src/reverse_api/browser.py:214-216, 822-824]()

---

# Page: Stealth Mechanisms

# Stealth Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/reverse_api/browser.py](src/reverse_api/browser.py)

</details>



This page documents the techniques used to evade bot detection in browser automation sessions. The system implements multiple layers of stealth to make automated browser sessions appear as legitimate user traffic.

For information about how browsers are launched and managed, see [Browser System](#6). For details on HAR traffic capture, see [HAR Capture](#6.4).

## Purpose and Scope

The stealth mechanisms protect against common bot detection methods used by websites, including:
- JavaScript property detection (e.g., `navigator.webdriver`)
- HTTP header fingerprinting
- WebGL renderer fingerprinting
- Browser automation flag detection
- Hardware capability profiling

These techniques are applied across all browser automation modes: Manual Mode ([6.1](#6.1)), Agent Mode ([6.2](#6.2)), and Auto Mode (via MCP). The stealth system balances detection evasion with functional browser automation requirements.

## Stealth Architecture

The stealth system uses a multi-layered approach combining JavaScript injection, Chrome launch arguments, user agent rotation, and profile management:

```mermaid
graph TB
    subgraph "Browser Launch Decision"
        LaunchMode["Browser Launch Mode"]
        RealChrome["Real Chrome Mode<br/>use_real_chrome=true"]
        StealthChromium["Stealth Chromium Mode<br/>use_real_chrome=false"]
    end
    
    subgraph "Real Chrome Stealth"
        UserProfile["User's Chrome Profile<br/>~/.../Google/Chrome"]
        TempProfile["Temporary Profile Copy"]
        ChromeBinary["Real Chrome Binary<br/>channel='chrome'"]
        RealChromeArgs["Chrome Args<br/>--disable-blink-features"]
    end
    
    subgraph "Stealth Chromium Stealth"
        PlaywrightBinary["Playwright Chromium Binary"]
        StealthLib["playwright-stealth Library<br/>Stealth().apply_stealth_sync()"]
        ExtensiveChromeArgs["Extensive Chrome Args<br/>34+ flags"]
        UserAgentRotation["USER_AGENTS List<br/>Chrome 130/131"]
        ContextSettings["Context Settings<br/>locale, timezone, screen"]
    end
    
    subgraph "JavaScript Injection"
        STEALTH_JS["STEALTH_JS Constant"]
        NavigatorOverrides["navigator.webdriver = undefined<br/>navigator.plugins spoofing"]
        WebGLSpoofing["WebGL vendor/renderer spoofing"]
        HardwareSpoofing["hardwareConcurrency, deviceMemory"]
        CDCRemoval["Delete window.cdc_* properties"]
        ChromeRuntime["Fake chrome.runtime object"]
    end
    
    subgraph "Application Points"
        ManualBrowser["ManualBrowser._inject_stealth()"]
        AgentBrowserUse["browser-use Browser"]
        AgentStagehand["Stagehand with env='LOCAL'"]
        MCPServer["rae-playwright-mcp server"]
    end
    
    LaunchMode --> RealChrome
    LaunchMode --> StealthChromium
    
    RealChrome --> UserProfile
    UserProfile --> TempProfile
    TempProfile --> ChromeBinary
    ChromeBinary --> RealChromeArgs
    
    StealthChromium --> PlaywrightBinary
    PlaywrightBinary --> StealthLib
    PlaywrightBinary --> ExtensiveChromeArgs
    PlaywrightBinary --> UserAgentRotation
    PlaywrightBinary --> ContextSettings
    
    STEALTH_JS --> NavigatorOverrides
    STEALTH_JS --> WebGLSpoofing
    STEALTH_JS --> HardwareSpoofing
    STEALTH_JS --> CDCRemoval
    STEALTH_JS --> ChromeRuntime
    
    RealChromeArgs --> STEALTH_JS
    StealthLib --> STEALTH_JS
    ExtensiveChromeArgs --> STEALTH_JS
    
    STEALTH_JS --> ManualBrowser
    StealthLib --> ManualBrowser
    ExtensiveChromeArgs --> ManualBrowser
    UserAgentRotation --> ManualBrowser
    
    STEALTH_JS -.-> AgentBrowserUse
    STEALTH_JS -.-> AgentStagehand
    STEALTH_JS -.-> MCPServer
```

**Sources:** [src/reverse_api/browser.py:192-678]()

## Browser Launch Modes

The system supports two distinct browser launch strategies with different stealth profiles:

### Real Chrome Mode

Uses the actual Chrome browser installed on the user's system with a temporary copy of their profile. This mode provides maximum stealth because:

1. **Authentic Browser Binary**: Uses the real Chrome binary (`channel="chrome"`) instead of Playwright's Chromium
2. **Real User Profile**: Clones the user's actual Chrome profile, preserving cookies, extensions, and settings
3. **Minimal Automation Flags**: Only disables essential automation flags

Implementation in [src/reverse_api/browser.py:433-499]():

| Feature | Configuration |
|---------|---------------|
| Binary | `channel="chrome"` |
| Profile | Temporary copy of `~/Library/Application Support/Google/Chrome` |
| Context Type | `launch_persistent_context()` |
| Headless | `False` (always visible) |
| Key Arguments | `--disable-blink-features=AutomationControlled` |

**Limitations:**
- Only first tab is HAR-recorded (persistent context limitation)
- User must browse in the initial tab
- Requires Chrome to be installed on the system

### Stealth Chromium Mode

Uses Playwright's bundled Chromium with extensive evasion techniques. This is the fallback mode when Real Chrome is unavailable or explicitly disabled.

Implementation in [src/reverse_api/browser.py:501-588]():

**Stealth Layers:**

1. **playwright-stealth Library** - Third-party evasion package applied via `Stealth().apply_stealth_sync(context)` [browser.py:563-564]()
2. **STEALTH_JS Injection** - Custom JavaScript injected via `context.add_init_script()` [browser.py:567]()
3. **Chrome Arguments** - 34 flags to disable automation features [browser.py:504-534]()
4. **User Agent Rotation** - Realistic UA from `USER_AGENTS` list [browser.py:549]()
5. **Context Settings** - Locale, timezone, screen dimensions [browser.py:547-559]()

**Sources:** [src/reverse_api/browser.py:185-190](), [src/reverse_api/browser.py:433-588]()

## JavaScript Injection (STEALTH_JS)

The `STEALTH_JS` constant [browser.py:53-178]() contains a comprehensive script that overrides browser properties commonly used for bot detection. This script runs before any page JavaScript loads via `add_init_script()`.

### Navigator Overrides

```mermaid
graph LR
    subgraph "navigator Object Modifications"
        webdriver["navigator.webdriver<br/>undefined (not true)"]
        plugins["navigator.plugins<br/>Array of 3 realistic plugins"]
        languages["navigator.languages<br/>['en-US', 'en']"]
        permissions["navigator.permissions.query()<br/>Intercepted for notifications"]
    end
    
    DetectionScript["Website Detection Script"]
    
    DetectionScript --> webdriver
    DetectionScript --> plugins
    DetectionScript --> languages
    DetectionScript --> permissions
    
    webdriver -.-> PassesCheck["Appears as normal browser"]
    plugins -.-> PassesCheck
    languages -.-> PassesCheck
    permissions -.-> PassesCheck
```

Key overrides in [browser.py:54-86]():

| Property | Detection Technique | Evasion |
|----------|-------------------|---------|
| `navigator.webdriver` | Most common check | Set to `undefined` instead of `true` |
| `navigator.plugins` | Empty array indicates automation | Return 3 realistic plugins (PDF Plugin, PDF Viewer, Native Client) |
| `navigator.languages` | Single language suspicious | Return `['en-US', 'en']` |
| `navigator.permissions.query()` | Behavior differs in automation | Intercept and return appropriate values |

### Automation Property Removal

Chrome DevTools Protocol (CDP) automation leaves telltale properties on the `window` object [browser.py:88-93]():

```javascript
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Object;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Proxy;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
```

These properties are created by Chrome's automation mode and are deleted before page scripts execute.

### WebGL Fingerprinting Evasion

WebGL renderer and vendor strings can reveal automation [browser.py:117-139]():

```javascript
// Override for WebGLRenderingContext
WebGLRenderingContext.prototype.getParameter = function(parameter) {
    if (parameter === 37445) { // UNMASKED_VENDOR_WEBGL
        return 'Google Inc. (Apple)';
    }
    if (parameter === 37446) { // UNMASKED_RENDERER_WEBGL
        return 'ANGLE (Apple, ANGLE Metal Renderer: Apple M1 Pro, Unspecified Version)';
    }
    return getParameter.call(this, parameter);
};
```

The system spoofs both WebGL 1.0 and WebGL 2.0 contexts to return realistic Apple M1 Pro hardware strings, matching the spoofed macOS user agent.

### Hardware Capability Spoofing

Modern detection scripts profile hardware characteristics [browser.py:154-168]():

| Property | Realistic Value | Detection Bypass |
|----------|----------------|------------------|
| `navigator.hardwareConcurrency` | `8` | Matches M1 Pro (8-core) |
| `navigator.deviceMemory` | `8` | Typical 8GB RAM |
| `navigator.connection.rtt` | `50` | Realistic round-trip time (ms) |

### Chrome Runtime Object

Create an authentic-looking `chrome.runtime` object [browser.py:95-106]():

```javascript
window.chrome.runtime = {
    PlatformOs: { MAC: 'mac', WIN: 'win', ANDROID: 'android', ... },
    PlatformArch: { ARM: 'arm', X86_32: 'x86-32', X86_64: 'x86-64' },
    ...
};
```

This makes the browser appear to have Chrome's extension API available, which is expected in normal Chrome but often missing in automation contexts.

**Sources:** [src/reverse_api/browser.py:53-178]()

## Chrome Launch Arguments

The system uses different argument sets depending on the launch mode:

### Real Chrome Arguments

Minimal set to disable only critical automation flags [browser.py:460-464]():

```python
args=[
    "--start-maximized",
    "--disable-blink-features=AutomationControlled",
],
ignore_default_args=["--enable-automation", "--no-sandbox"]
```

### Stealth Chromium Arguments

Extensive 34-flag set to disable detection vectors [browser.py:504-534]():

```mermaid
graph TB
    subgraph "Automation Control Flags"
        AutoControlled["--disable-blink-features=AutomationControlled"]
        EnableAuto["Ignore: --enable-automation"]
        NoSandbox["Ignore: --no-sandbox"]
    end
    
    subgraph "UI/UX Flags"
        StartMax["--start-maximized"]
        NoFirstRun["--no-first-run"]
        NoDefaultBrowser["--no-default-browser-check"]
        DisableInfobars["--disable-infobars"]
        DisableTranslate["--disable-translate"]
    end
    
    subgraph "Extension/Sync Flags"
        DisableExtensions["--disable-extensions"]
        DisableSync["--disable-sync"]
        DisableDefaultApps["--disable-default-apps"]
        NoServiceAutorun["--no-service-autorun"]
    end
    
    subgraph "Performance Flags"
        DisableBackgroundNet["--disable-background-networking"]
        DisableBackgrounding["--disable-backgrounding-occluded-windows"]
        DisableRendererBg["--disable-renderer-backgrounding"]
        DisableTimerThrottle["--disable-background-timer-throttling"]
        DisableHangMonitor["--disable-hang-monitor"]
    end
    
    subgraph "Network/Privacy Flags"
        DisableWebRTCHWEnc["--disable-webrtc-hw-encoding"]
        DisableWebRTCHWDec["--disable-webrtc-hw-decoding"]
        ForceWebRTCIP["--force-webrtc-ip-handling-policy"]
        DisablePhishing["--disable-client-side-phishing-detection"]
        DisableAutofillServer["--disable-features=AutofillServerCommunication"]
    end
    
    subgraph "Isolation Flags"
        DisableIsolation["--disable-features=IsolateOrigins,site-per-process"]
        DisableDevShm["--disable-dev-shm-usage"]
    end
    
    LaunchChromium["chromium.launch()"]
    
    LaunchChromium --> AutoControlled
    LaunchChromium --> EnableAuto
    LaunchChromium --> NoSandbox
    LaunchChromium --> StartMax
    LaunchChromium --> NoFirstRun
    LaunchChromium --> DisableInfobars
    LaunchChromium --> DisableExtensions
    LaunchChromium --> DisableBackgroundNet
    LaunchChromium --> DisableWebRTCHWEnc
    LaunchChromium --> DisableIsolation
```

Key argument categories:

| Category | Purpose | Example Flags |
|----------|---------|---------------|
| Automation Detection | Hide automation mode | `--disable-blink-features=AutomationControlled` |
| Process Isolation | Disable security features that break automation | `--disable-features=IsolateOrigins,site-per-process` |
| Background Activity | Prevent background tasks | `--disable-background-networking` |
| WebRTC | Disable hardware encoding/decoding | `--disable-webrtc-hw-encoding` |
| Autofill/Extensions | Disable extra features | `--disable-extensions`, `--disable-default-apps` |

**Sources:** [src/reverse_api/browser.py:504-534]()

## User Agent Rotation

The `USER_AGENTS` list [browser.py:45-50]() contains realistic Chrome user agent strings for late 2024/2025:

```python
USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
]
```

A random user agent is selected per browser session [browser.py:222]():

```python
self._user_agent = random.choice(USER_AGENTS)
```

This rotation provides:
- **Version Diversity**: Chrome 130 and 131 (current versions)
- **Platform Diversity**: macOS and Windows
- **Architecture Realism**: Intel x86_64 CPUs (most common)
- **Consistency**: User agent matches other spoofed properties (WebGL, hardware)

The selected user agent is applied to the browser context [browser.py:549]():

```python
user_agent=self._user_agent,
```

**Sources:** [src/reverse_api/browser.py:45-50](), [src/reverse_api/browser.py:222](), [src/reverse_api/browser.py:549]()

## Context Settings

Stealth Chromium mode configures the browser context with realistic settings [browser.py:547-559]():

```python
self._context = self._browser.new_context(
    record_har_path=str(self.har_path),
    record_har_content="embed",
    no_viewport=True,
    locale="en-US",
    timezone_id="America/New_York",
    user_agent=self._user_agent,
    screen={"width": 1920, "height": 1080},
    color_scheme="light",
    reduced_motion="no-preference",
    forced_colors="none",
    extra_http_headers={
        "Accept-Language": "en-US,en;q=0.9",
        "sec-ch-ua": '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"',
    },
)
```

| Setting | Value | Purpose |
|---------|-------|---------|
| `locale` | `"en-US"` | Matches user agent language |
| `timezone_id` | `"America/New_York"` | US timezone (common) |
| `screen` | `1920x1080` | Standard desktop resolution |
| `color_scheme` | `"light"` | Default color preference |
| `sec-ch-ua` headers | Chrome 131 | Client hints matching UA |
| `Accept-Language` | `"en-US,en;q=0.9"` | Language preference |

These settings ensure HTTP headers and JavaScript properties report consistent values.

**Sources:** [src/reverse_api/browser.py:543-560]()

## playwright-stealth Integration

In Stealth Chromium mode, the system applies the third-party `playwright-stealth` library [browser.py:563-564]():

```python
from playwright_stealth import Stealth

stealth = Stealth()
stealth.apply_stealth_sync(self._context)
```

The `playwright-stealth` library provides additional evasions beyond the custom `STEALTH_JS`, including:
- Chrome runtime object enhancements
- More navigator property overrides
- Performance timing manipulation
- Additional WebDriver property hiding

This library is applied **before** the custom `STEALTH_JS` injection, creating two layers of protection.

**Sources:** [src/reverse_api/browser.py:15](), [src/reverse_api/browser.py:563-564]()

## Stealth Injection Flow

The stealth mechanisms are applied at different points in the browser lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant ManualBrowser
    participant Playwright
    participant Browser
    participant Context
    participant Page
    participant Website
    
    User->>ManualBrowser: start(start_url)
    ManualBrowser->>ManualBrowser: Choose launch mode
    
    alt Real Chrome Mode
        ManualBrowser->>Playwright: launch_persistent_context()
        Note over Playwright: channel="chrome"<br/>Minimal args
        Playwright->>Browser: Real Chrome binary
        Browser->>Context: Persistent context
        Context->>Page: new_page()
        ManualBrowser->>Page: No stealth needed<br/>(real browser)
    else Stealth Chromium Mode
        ManualBrowser->>Playwright: chromium.launch()
        Note over Playwright: 34 Chrome args
        Playwright->>Browser: Playwright Chromium
        Browser->>Context: new_context()
        Note over Context: User agent<br/>Locale/timezone<br/>Screen size<br/>Client hints
        ManualBrowser->>Context: Stealth().apply_stealth_sync()
        ManualBrowser->>Context: context.add_init_script(STEALTH_JS)
        Context->>Page: new_page()
        Note over Page: Stealth scripts injected<br/>before page loads
    end
    
    Page->>Website: Navigate to URL
    Website->>Page: Load page content
    Note over Page: All page scripts see<br/>spoofed properties
    Website->>Page: Run detection scripts
    Page->>Website: Appears as normal browser
```

**Injection Sequence for Stealth Chromium:**

1. **Launch Browser** - Chrome args disable automation flags [browser.py:536-540]()
2. **Create Context** - User agent, locale, headers set [browser.py:543-560]()
3. **Apply playwright-stealth** - Third-party evasions [browser.py:563-564]()
4. **Inject STEALTH_JS** - Custom overrides [browser.py:567]()
5. **Create Page** - Init scripts execute before page scripts [browser.py:570]()
6. **Navigate** - Website receives spoofed properties [browser.py:576]()

**Sources:** [src/reverse_api/browser.py:501-588]()

## Agent Mode Stealth

Agent mode sessions use different browser providers but apply similar stealth principles:

### browser-use Stealth

The `browser-use` agent provider creates its own Browser instance with HAR recording [browser.py:953-957]():

```python
browser = Browser(
    record_har_path=str(self.har_path),
    record_har_mode="full",
    record_har_content="embed",
)
```

The `browser-use` library applies its own stealth techniques internally. The system does not inject additional stealth for this provider.

### Stagehand Stealth

Stagehand is initialized with `env="LOCAL"` [browser.py:1040](), which uses a local browser instance:

```python
stagehand = Stagehand(env="LOCAL", verbose=0, logger=_null_logger)
```

Stagehand manages its own Playwright context and applies Computer Use-appropriate stealth mechanisms. The system does not override Stagehand's stealth configuration.

**Sources:** [src/reverse_api/browser.py:858-1000](), [src/reverse_api/browser.py:1002-1183]()

## Stealth Effectiveness

The multi-layered approach provides robust protection against common detection methods:

| Detection Method | Stealth Counter-Measure | Implementation |
|------------------|------------------------|----------------|
| `navigator.webdriver === true` | Set to `undefined` | [browser.py:54-57]() |
| Empty `navigator.plugins` | Return 3 realistic plugins | [browser.py:59-72]() |
| `window.cdc_*` properties | Delete before page load | [browser.py:88-93]() |
| WebGL fingerprinting | Spoof vendor/renderer | [browser.py:118-139]() |
| Chrome args detection | Extensive flag set | [browser.py:504-534]() |
| User agent mismatch | Consistent UA/headers/properties | [browser.py:45-50](), [browser.py:554-559]() |
| Automation binary detection | Real Chrome mode | [browser.py:433-499]() |

**Recommended Mode for Maximum Stealth:**

Use **Real Chrome Mode** (`use_real_chrome=true`) when possible. This provides the highest stealth level by using the actual Chrome binary with the user's profile, avoiding all Playwright-specific fingerprints.

**Sources:** [src/reverse_api/browser.py:53-178](), [src/reverse_api/browser.py:433-678]()

---

# Page: HAR Capture

# HAR Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chrome-extension/src/shared/capture.ts](chrome-extension/src/shared/capture.ts)
- [src/reverse_api/auto_engineer.py](src/reverse_api/auto_engineer.py)
- [src/reverse_api/browser.py](src/reverse_api/browser.py)

</details>



This document describes the HAR (HTTP Archive) recording mechanisms used throughout the system to capture network traffic. HAR files are the central artifact that enables API reverse engineering by preserving complete HTTP request/response data.

For information about the browser automation systems that generate HAR files, see [ManualBrowser](#6.1) and [AgentBrowser](#6.2). For information about how HAR files are analyzed and transformed into code, see [Reverse Engineering Pipeline](#4.3).

---

## Overview

HAR capture is the foundation of the reverse engineering workflow. All operational modes produce HAR files as their primary output, which are then analyzed by engineer classes to generate API clients. The system supports three distinct capture mechanisms:

| Capture Method | Used By | Implementation | Key Feature |
|----------------|---------|----------------|-------------|
| Playwright HAR | Manual, Agent modes | Playwright's `record_har_path` | Native browser integration |
| Chrome Debugger | Chrome Extension | `chrome.debugger` API | Real-time streaming |
| MCP Server | Auto mode | `rae-playwright-mcp` | LLM-controlled capture |

All three methods produce HAR 1.2 format files that are compatible with the reverse engineering pipeline.

Sources: [src/reverse_api/browser.py:1-1243](), [chrome-extension/src/shared/capture.ts:1-445](), [src/reverse_api/auto_engineer.py:1-580]()

---

## HAR File Format

HAR files follow the HTTP Archive 1.2 specification, storing network traffic in a structured JSON format.

### Core Structure

```mermaid
graph TB
    HAR[HAR File<br/>recording.har]
    Log[log object]
    Creator[creator]
    Browser[browser]
    Pages[pages array]
    Entries[entries array]
    
    Entry[HAR Entry]
    Request[request object]
    Response[response object]
    Timings[timings object]
    
    HAR --> Log
    Log --> Creator
    Log --> Browser
    Log --> Pages
    Log --> Entries
    
    Entries --> Entry
    Entry --> Request
    Entry --> Response
    Entry --> Timings
    
    Request --> Method[method: string]
    Request --> URL[url: string]
    Request --> Headers[headers: array]
    Request --> PostData[postData: object]
    
    Response --> Status[status: number]
    Response --> StatusText[statusText: string]
    Response --> RespHeaders[headers: array]
    Response --> Content[content: object]
    
    Timings --> DNS[dns: number]
    Timings --> Connect[connect: number]
    Timings --> Send[send: number]
    Timings --> Wait[wait: number]
    Timings --> Receive[receive: number]
```

### Entry Components

Each HAR entry represents a single HTTP request/response cycle and contains:

| Field | Type | Description |
|-------|------|-------------|
| `startedDateTime` | ISO 8601 string | Request start timestamp |
| `time` | number | Total request time in milliseconds |
| `request` | object | Complete request details (method, URL, headers, body) |
| `response` | object | Complete response details (status, headers, content) |
| `timings` | object | Network timing breakdown (DNS, connect, send, wait, receive) |
| `cache` | object | Cache information |
| `_resourceType` | string | Resource type (XHR, Fetch, WebSocket, Document) |

Sources: [chrome-extension/src/shared/capture.ts:16-92]()

---

## Playwright-based HAR Recording

### ManualBrowser Implementation

The `ManualBrowser` class uses Playwright's native HAR recording feature to capture traffic during user-driven sessions.

```mermaid
graph TB
    Start[Start Browser Session]
    LaunchMode{Launch Mode}
    RealChrome[Real Chrome<br/>launch_persistent_context]
    StealthChromium[Stealth Chromium<br/>launch + new_context]
    
    ConfigHAR[Configure HAR Recording]
    UserInteract[User Interaction]
    CloseContext[Close Context]
    FlushHAR[Flush HAR File]
    SaveMetadata[Save metadata.json]
    
    Start --> LaunchMode
    LaunchMode -->|use_real_chrome=True| RealChrome
    LaunchMode -->|use_real_chrome=False| StealthChromium
    
    RealChrome --> ConfigHAR
    StealthChromium --> ConfigHAR
    
    ConfigHAR --> UserInteract
    UserInteract --> CloseContext
    CloseContext --> FlushHAR
    FlushHAR --> SaveMetadata
    
    ConfigHAR -.record_har_path.-> HARPath["har_dir / recording.har"]
    ConfigHAR -.record_har_content.-> ContentMode["embed"]
```

**Real Chrome Mode HAR Configuration**

[src/reverse_api/browser.py:452-465]() shows the persistent context configuration:

```python
self._context = self._playwright.chromium.launch_persistent_context(
    user_data_dir=str(temp_profile_dir),
    channel="chrome",  # Use real Chrome binary
    headless=False,
    record_har_path=str(self.har_path),
    record_har_content="embed",
    no_viewport=True,
    args=[...],
)
```

**Stealth Chromium Mode HAR Configuration**

[src/reverse_api/browser.py:536-560]() shows the separate browser + context approach:

```python
self._browser = self._playwright.chromium.launch(headless=False, args=chrome_args)
self._context = self._browser.new_context(
    record_har_path=str(self.har_path),
    record_har_content="embed",
    no_viewport=True,
    user_agent=self._user_agent,
    extra_http_headers={...},
)
```

**Key Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `record_har_path` | `Path` to HAR file | Destination for HAR data |
| `record_har_content` | `"embed"` | Include response bodies in HAR |
| `no_viewport` | `True` | Allow window resizing |

**HAR Finalization**

[src/reverse_api/browser.py:615-647]() handles HAR file finalization when the browser closes:

```python
def close(self) -> Path:
    """Close the browser and save HAR file."""
    if self._context:
        time.sleep(1)  # Allow network traffic to flush
        self._context.close()  # Triggers HAR file write
        
        if self.har_path.exists():
            har_size = self.har_path.stat().st_size
            console.print(f"har saved: {har_size:,} bytes")
```

The 1-second sleep is critical to ensure all pending network requests are captured before closing the context.

Sources: [src/reverse_api/browser.py:192-678]()

---

### AgentBrowser Implementation

The `AgentBrowser` class leverages agent-specific HAR capture mechanisms.

#### browser-use HAR Capture

[src/reverse_api/browser.py:858-1000]() shows the browser-use integration:

```python
browser = Browser(
    record_har_path=str(self.har_path),
    record_har_mode="full",
    record_har_content="embed",
)
await browser.start()

agent = Agent(task=task, llm=llm, browser=browser)
agent_result = await agent.run()

await browser.stop()  # Finalizes HAR file
```

The `browser-use` library provides built-in HAR recording that is configured at browser initialization time. The HAR file is automatically written when `browser.stop()` is called.

#### Stagehand HAR Capture

[src/reverse_api/browser.py:1002-1183]() shows the Stagehand integration using Playwright's `route_from_har`:

```python
stagehand = Stagehand(env="LOCAL", verbose=0)
await stagehand.init()

# Create empty HAR file first
empty_har = {
    "log": {
        "version": "1.2",
        "creator": {"name": "reverse-api-engineer", "version": __version__},
        "pages": [],
        "entries": [],
    }
}
with open(self.har_path, "w") as f:
    json.dump(empty_har, f)

# Use route_from_har with update=True to record
await stagehand.context.route_from_har(
    str(self.har_path),
    update=True,  # Records new HAR file
    not_found="abort",
)
```

This approach uses Playwright's HAR routing feature in recording mode (`update=True`) to capture all network traffic during the Stagehand session.

Sources: [src/reverse_api/browser.py:792-1218]()

---

## Chrome Extension HAR Capture

The Chrome extension implements HAR capture using the Chrome Debugger API, providing real-time network monitoring without Playwright.

```mermaid
graph TB
    Extension[Chrome Extension<br/>Background Service Worker]
    Debugger[chrome.debugger API]
    Tab[Active Tab]
    
    Manager[HarCaptureManager]
    
    Events[Network Events]
    ReqSent[requestWillBeSent]
    RespRecv[responseReceived]
    LoadFinish[loadingFinished]
    LoadFail[loadingFailed]
    
    Entries[entries array]
    BuildHAR[buildHar method]
    HARFile[HAR File JSON]
    
    Extension --> Manager
    Manager --> Debugger
    Debugger --> Tab
    
    Debugger --> Events
    Events --> ReqSent
    Events --> RespRecv
    Events --> LoadFinish
    Events --> LoadFail
    
    ReqSent --> Manager
    RespRecv --> Manager
    LoadFinish --> Manager
    LoadFail --> Manager
    
    Manager --> Entries
    Entries --> BuildHAR
    BuildHAR --> HARFile
```

### HarCaptureManager Class

[chrome-extension/src/shared/capture.ts:94-445]() implements the complete HAR capture manager:

**Initialization and State:**

```typescript
class HarCaptureManager {
  private capturing = false
  private tabId: number | null = null
  private requests = new Map<string, HarEntry>()
  private entries: HarEntry[] = []
  private startTime: Date | null = null
  private listeners = new Set<CaptureEventCallback>()
  private settings: CaptureSettings = {
    captureTypes: ['xhr', 'fetch', 'websocket']
  }
}
```

**Starting Capture:**

[chrome-extension/src/shared/capture.ts:105-132]() shows the capture start sequence:

```typescript
async start(tabId: number, settings: Partial<CaptureSettings> = {}): Promise<void> {
  this.tabId = tabId
  this.settings = { ...this.settings, ...settings }
  this.requests.clear()
  this.entries = []
  this.startTime = new Date()

  // Attach debugger with network protocol
  await chrome.debugger.attach({ tabId }, '1.3')
  await chrome.debugger.sendCommand({ tabId }, 'Network.enable', {
    maxTotalBufferSize: 100000000,
    maxResourceBufferSize: 50000000
  })

  chrome.debugger.onEvent.addListener(this.handleDebuggerEvent)
  this.capturing = true
}
```

### Network Event Processing

The manager handles four key Chrome DevTools Protocol events:

#### 1. Request Sent

[chrome-extension/src/shared/capture.ts:176-213]() handles `Network.requestWillBeSent`:

```typescript
private handleRequestWillBeSent(params: Record<string, unknown>): void {
  const { requestId, request, timestamp, type, initiator } = params
  
  const entry: HarEntry = {
    requestId,
    startedDateTime: new Date(timestamp * 1000).toISOString(),
    request: {
      method: request.method,
      url: request.url,
      headers: this.formatHeaders(request.headers),
      queryString: this.parseQueryString(request.url),
      postData: request.postData ? { 
        mimeType: request.headers['Content-Type'] || 'application/octet-stream',
        text: request.postData 
      } : undefined,
    },
    response: null,
    _resourceType: type,
  }
  
  this.requests.set(requestId, entry)
}
```

#### 2. Response Received

[chrome-extension/src/shared/capture.ts:215-266]() handles `Network.responseReceived`:

```typescript
private handleResponseReceived(params: Record<string, unknown>): void {
  const { requestId, response } = params
  const entry = this.requests.get(requestId)
  if (!entry) return
  
  entry.response = {
    status: response.status,
    statusText: response.statusText,
    headers: this.formatHeaders(response.headers),
    content: { 
      size: response.encodedDataLength || 0,
      mimeType: response.mimeType || 'application/octet-stream',
      text: '' 
    },
  }
  
  // Calculate timing breakdown from response.timing
  if (response.timing) {
    entry.timings = {
      dns: response.timing.dnsEnd - response.timing.dnsStart,
      connect: response.timing.connectEnd - response.timing.connectStart,
      ssl: response.timing.sslEnd - response.timing.sslStart,
      send: response.timing.sendEnd - response.timing.sendStart,
      wait: response.timing.receiveHeadersEnd - response.timing.sendEnd,
      receive: 0
    }
  }
}
```

#### 3. Loading Finished

[chrome-extension/src/shared/capture.ts:268-291]() handles `Network.loadingFinished`:

```typescript
private async handleLoadingFinished(params: Record<string, unknown>): Promise<void> {
  const { requestId, timestamp } = params
  const entry = this.requests.get(requestId)
  if (!entry) return
  
  // Calculate total time
  const startTime = new Date(entry.startedDateTime).getTime()
  entry.time = timestamp * 1000 - startTime
  
  // Fetch response body
  try {
    const response = await chrome.debugger.sendCommand(
      { tabId: this.tabId! }, 
      'Network.getResponseBody', 
      { requestId }
    )
    if (entry.response && response) {
      entry.response.content.text = response.body
      entry.response.content.encoding = response.base64Encoded ? 'base64' : undefined
    }
  } catch {
    // Body might not be available
  }
  
  this.entries.push(entry)
  this.requests.delete(requestId)
}
```

#### 4. Loading Failed

[chrome-extension/src/shared/capture.ts:293-318]() handles `Network.loadingFailed`:

```typescript
private handleLoadingFailed(params: Record<string, unknown>): void {
  const { requestId, errorText, canceled } = params
  const entry = this.requests.get(requestId)
  if (!entry) return
  
  entry._error = errorText
  entry._canceled = canceled
  
  if (!entry.response) {
    entry.response = {
      status: 0,
      statusText: errorText,
      // ... minimal response structure
    }
  }
  
  this.entries.push(entry)
  this.requests.delete(requestId)
}
```

### Request Type Filtering

[chrome-extension/src/shared/capture.ts:320-332]() implements selective capture based on resource types:

```typescript
private shouldCapture(type: string): boolean {
  const typeMap: Record<string, string> = {
    XHR: 'xhr',
    Fetch: 'fetch',
    WebSocket: 'websocket',
    Document: 'document'
  }
  const mappedType = typeMap[type] || 'other'
  if (mappedType === 'xhr' || mappedType === 'fetch') {
    return this.settings.captureTypes.includes('xhr') || 
           this.settings.captureTypes.includes('fetch')
  }
  return this.settings.captureTypes.includes(mappedType)
}
```

By default, the extension captures XHR, Fetch, and WebSocket traffic, filtering out static resources like images, CSS, and fonts.

### HAR Construction

[chrome-extension/src/shared/capture.ts:359-382]() builds the final HAR structure:

```typescript
private buildHar(): HarData {
  // Include any remaining WebSocket requests
  this.requests.forEach((entry) => {
    if (entry._resourceType === 'WebSocket') {
      this.entries.push(entry)
    }
  })

  return {
    log: {
      version: '1.2',
      creator: { name: 'Reverse API Engineer', version: '0.1.0' },
      browser: { 
        name: 'Chrome', 
        version: navigator.userAgent.match(/Chrome\/([0-9.]+)/)?.[1] || 'unknown' 
      },
      pages: [{
        startedDateTime: this.startTime?.toISOString() || new Date().toISOString(),
        id: 'page_1',
        title: 'Captured Traffic',
        pageTimings: { onContentLoad: -1, onLoad: -1 }
      }],
      entries: this.entries.map((entry) => ({ ...entry, pageref: 'page_1' }))
    }
  }
}
```

### Restrictions and Limitations

[chrome-extension/src/shared/capture.ts:415-424]() prevents capture on restricted URLs:

```typescript
private isRestrictedUrl(url: string): boolean {
  const restrictedProtocols = [
    'chrome:', 'chrome-extension:', 'edge:', 
    'about:', 'data:', 'file:', 'view-source:'
  ]
  try {
    const urlObj = new URL(url)
    return restrictedProtocols.includes(urlObj.protocol)
  } catch {
    return true
  }
}
```

Chrome security policies prevent debugger attachment to internal Chrome pages, extension pages, and certain system protocols.

Sources: [chrome-extension/src/shared/capture.ts:1-445]()

---

## MCP-based HAR Capture

Auto mode uses the `rae-playwright-mcp` server to handle HAR recording under LLM control. The MCP server manages the browser session and coordinates HAR capture via the `--run-id` flag.

```mermaid
graph TB
    Engineer[Auto Engineer<br/>ClaudeAutoEngineer/<br/>OpenCodeAutoEngineer]
    
    MCPServer[rae-playwright-mcp<br/>MCP Server]
    
    BrowserTools[Browser Tools]
    Navigate[browser_navigate]
    Click[browser_click]
    Network[browser_network_requests]
    Close[browser_close]
    
    RunID[run_id parameter]
    HARDir[har_dir calculation]
    HARPath[recording.har path]
    
    Playwright[Playwright Session]
    Context[Browser Context]
    HARRecord[HAR Recording]
    
    Engineer --> MCPServer
    Engineer --> RunID
    RunID --> HARDir
    HARDir --> HARPath
    
    MCPServer --> BrowserTools
    BrowserTools --> Navigate
    BrowserTools --> Click
    BrowserTools --> Network
    BrowserTools --> Close
    
    MCPServer --> Playwright
    Playwright --> Context
    Context --> HARRecord
    
    Close -.triggers.-> HARRecord
    HARRecord --> HARPath
```

### ClaudeAutoEngineer MCP Configuration

[src/reverse_api/auto_engineer.py:30-56]() shows initialization with expected HAR path:

```python
class ClaudeAutoEngineer(ClaudeEngineer):
    def __init__(self, run_id: str, prompt: str, model: str, 
                 output_dir: str | None = None, **kwargs):
        # Calculate expected HAR path - MCP will create it during execution
        har_dir = get_har_dir(run_id, output_dir)
        har_path = har_dir / "recording.har"
        
        super().__init__(
            run_id=run_id,
            har_path=har_path,  # Expected path, not yet created
            prompt=prompt,
            model=model,
            output_dir=output_dir,
            **kwargs,
        )
        self.mcp_run_id = run_id
```

[src/reverse_api/auto_engineer.py:234-260]() configures the MCP server with the run ID:

```python
mcp_config = {
    "type": "stdio",
    "command": "npx",
    "args": [
        "rae-playwright-mcp@latest",
        "run-mcp-server",
        "--run-id",
        self.mcp_run_id,  # Coordinates HAR capture
    ],
}

options = ClaudeAgentOptions(
    mcp_servers={"playwright": mcp_config},
    permission_mode="bypassPermissions",
    allowed_tools=[...],
    cwd=str(self.scripts_dir.parent.parent),
    model=self.model,
)
```

The `--run-id` flag tells the MCP server where to save the HAR file. When the LLM calls `browser_close()`, the MCP server finalizes the HAR file at the expected path.

### OpenCodeAutoEngineer MCP Registration

[src/reverse_api/auto_engineer.py:368-456]() shows dynamic MCP server registration:

```python
class OpenCodeAutoEngineer(OpenCodeEngineer):
    async def analyze_and_generate(self) -> dict[str, Any] | None:
        # Create OpenCode session first
        session_r = await client.post("/session", json={})
        self._session_id = session_data["id"]
        
        # Register MCP server with unique name
        self.mcp_name = f"playwright-{self._session_id}"
        mcp_config = {
            "name": self.mcp_name,
            "config": {
                "type": "local",
                "command": [
                    "npx", "-y", "rae-playwright-mcp@latest",
                    "run-mcp-server",
                    "--run-id", self.mcp_run_id,
                ],
                "enabled": True,
                "timeout": 30000,
            },
        }
        
        mcp_r = await client.post("/mcp", json=mcp_config)
        mcp_r.raise_for_status()
```

OpenCode requires explicit MCP server registration via HTTP POST to `/mcp` endpoint before the session can use browser tools.

[src/reverse_api/auto_engineer.py:486-493]() handles cleanup:

```python
# Deregister MCP server after session completes
try:
    if self.mcp_name:
        await client.delete(f"/mcp/{self.mcp_name}")
except Exception as e:
    debug_log(f"Failed to deregister MCP server: {e}")
```

### Auto Mode Workflow Phases

[src/reverse_api/auto_engineer.py:161-227]() defines the 4-phase workflow:

**Phase 1: BROWSE** - Use browser MCP tools to accomplish mission goal  
**Phase 2: MONITOR** - Periodically call `browser_network_requests()` to monitor API traffic  
**Phase 3: CAPTURE** - Call `browser_close()` to save HAR file  
**Phase 4: REVERSE ENGINEER** - Analyze HAR file and generate API client code

The MCP server handles HAR capture transparently during phases 1-3, making the HAR file available for phase 4 analysis.

Sources: [src/reverse_api/auto_engineer.py:1-580]()

---

## HAR Storage and Metadata

### Directory Structure

All HAR files are stored in a consistent directory structure determined by the run ID:

```
output_dir/
└── {run_id}/
    ├── recording.har      # Main HAR file
    ├── metadata.json      # Session metadata
    └── actions.json       # Optional action recording (Manual mode only)
```

[src/reverse_api/utils.py]() (referenced via imports) provides `get_har_dir(run_id, output_dir)` to compute the HAR directory path consistently across all modes.

### Metadata File

Each HAR capture includes a companion `metadata.json` file with session information.

**Manual Mode Metadata:**

[src/reverse_api/browser.py:411-421]() shows ManualBrowser metadata:

```python
def _save_metadata(self, end_time: str) -> None:
    metadata = {
        "run_id": self.run_id,
        "prompt": self.prompt,
        "start_time": self._start_time,
        "end_time": end_time,
        "har_file": str(self.har_path),
    }
    with open(self.metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)
```

**Agent Mode Metadata:**

[src/reverse_api/browser.py:829-849]() shows AgentBrowser metadata with additional fields:

```python
def _save_metadata(self, end_time: str, result: dict | None = None) -> None:
    metadata = {
        "run_id": self.run_id,
        "prompt": self.prompt,
        "mode": "agent",
        "agent_provider": self.agent_provider,
        "agent_model": agent_model,
        "browser_use_model": self.browser_use_model,
        "stagehand_model": self.stagehand_model,
        "start_time": self._start_time,
        "end_time": end_time,
        "har_file": str(self.har_path),
        "start_url": self.start_url,
        "result": result,  # Agent execution result
    }
    with open(self.metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)
```

The metadata file serves multiple purposes:
- Session recovery and debugging
- Cost tracking and session history (via [Session Management](#7.2))
- Re-running engineering on existing HAR files (Engineer mode)

### HAR File Size and Content

HAR files can be large depending on the traffic captured:

- **Small session**: 10-100 KB (few API calls)
- **Medium session**: 1-10 MB (typical web app interaction)
- **Large session**: 10-100+ MB (extensive browsing, many resources)

The `record_har_content="embed"` option ensures response bodies are included, which is essential for reverse engineering but increases file size.

[src/reverse_api/browser.py:636-640]() displays the HAR file size after capture:

```python
if self.har_path.exists():
    har_size = self.har_path.stat().st_size
    console.print(f"har saved: {har_size:,} bytes")
else:
    console.print("warning: har file was not created")
```

Sources: [src/reverse_api/browser.py:411-421](), [src/reverse_api/browser.py:829-849](), [src/reverse_api/browser.py:636-640]()

---

## HAR Capture Comparison

| Feature | Playwright | Chrome Extension | MCP Server |
|---------|-----------|------------------|------------|
| **Implementation** | Native Playwright API | Chrome Debugger Protocol | Playwright via MCP |
| **Control** | Synchronous Python | Async event listeners | LLM tool calls |
| **Performance** | Lowest overhead | Moderate overhead | Moderate overhead |
| **Real-time monitoring** | No | Yes (event callbacks) | Yes (`browser_network_requests()`) |
| **Response bodies** | Always embedded | Requires `getResponseBody` call | Always embedded |
| **Browser support** | Chromium, Firefox, WebKit | Chrome/Edge only | Chromium, Firefox, WebKit |
| **Restrictions** | None | Chrome internal pages blocked | None |
| **File format** | HAR 1.2 | HAR 1.2 | HAR 1.2 |
| **Automatic finalization** | On context close | Manual `buildHar()` call | On `browser_close()` tool call |

All three methods produce compatible HAR files that work with the reverse engineering pipeline, allowing flexibility in choosing the capture method based on the operational mode and use case.

Sources: [src/reverse_api/browser.py:1-1243](), [chrome-extension/src/shared/capture.ts:1-445](), [src/reverse_api/auto_engineer.py:1-580]()

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)
- [src/reverse_api/utils.py](src/reverse_api/utils.py)

</details>



This document covers the infrastructure components that enable the core reverse engineering functionality: configuration management, session tracking, cost calculation, file synchronization, and user feedback mechanisms. These systems provide essential services like storing user preferences, maintaining run history, tracking API costs, mirroring generated files, and displaying real-time progress updates.

For information about the core reverse engineering engines that use these systems, see [Engineering System](#5). For browser automation components, see [Browser System](#6). For output file generation, see [Output Generation](#8).

## Purpose and Scope

The supporting systems provide cross-cutting concerns that are used by all operational modes:

- **Configuration Management** ([7.1](#7.1)): Stores and retrieves user preferences from `config.json`
- **Session Management** ([7.2](#7.2)): Tracks run history, metadata, and message logs
- **Pricing System** ([7.3](#7.3)): Calculates API costs using a 3-tier pricing fallback
- **File Synchronization** ([7.4](#7.4)): Mirrors generated code to local directories in real-time
- **User Interface Components** ([7.5](#7.5)): Provides terminal feedback for progress, errors, and sync events

These systems are designed to be SDK-agnostic where possible, enabling them to work with both Claude Agent SDK and OpenCode API backends.

---

## System Architecture Overview

```mermaid
graph TB
    subgraph "Core Systems"
        CLI["cli.py<br/>repl_loop()"]
        Engineers["Engineer Classes<br/>BaseEngineer<br/>ClaudeEngineer<br/>OpenCodeEngineer"]
        Browser["Browser Classes<br/>ManualBrowser<br/>AgentBrowser"]
    end
    
    subgraph "Configuration Layer"
        ConfigMgr["ConfigManager<br/>src/reverse_api/config.py"]
        ConfigFile["~/.reverse-api/config.json<br/>User preferences"]
    end
    
    subgraph "Session Tracking"
        SessionMgr["SessionManager<br/>src/reverse_api/session.py"]
        HistoryFile["~/.reverse-api/history.json<br/>Run metadata"]
        MessageStore["MessageStore<br/>src/reverse_api/messages.py"]
        MessagesDir["~/.reverse-api/runs/messages/<br/>JSONL message logs"]
    end
    
    subgraph "Cost Tracking"
        PricingCalc["calculate_cost()<br/>src/reverse_api/pricing.py"]
        LocalDB["MODEL_PRICING<br/>Local pricing dict"]
        LiteLLM["LiteLLM Package<br/>100+ model pricing"]
        Fallback["Fallback Defaults<br/>Claude Sonnet 4.5"]
    end
    
    subgraph "File Sync"
        SyncWatcher["FileSyncWatcher<br/>src/reverse_api/sync.py"]
        SyncHandler["SyncHandler<br/>Watchdog event handler"]
        SourceDir["Source: ~/.reverse-api/runs/<br/>scripts/run_id/"]
        DestDir["Dest: ./scripts/folder_name/"]
    end
    
    subgraph "User Feedback"
        ClaudeUI["ClaudeUI<br/>src/reverse_api/tui.py"]
        OpenCodeUI["OpenCodeUI<br/>src/reverse_api/tui.py"]
        CollectorUI["CollectorUI<br/>src/reverse_api/tui.py"]
        Console["Rich Console<br/>Terminal output"]
    end
    
    CLI --> ConfigMgr
    CLI --> SessionMgr
    Engineers --> ConfigMgr
    Engineers --> SessionMgr
    Engineers --> PricingCalc
    Engineers --> SyncWatcher
    Engineers --> ClaudeUI
    Browser --> ConfigMgr
    
    ConfigMgr --> ConfigFile
    SessionMgr --> HistoryFile
    MessageStore --> MessagesDir
    
    PricingCalc --> LocalDB
    PricingCalc -.fallback.-> LiteLLM
    LiteLLM -.fallback.-> Fallback
    
    SyncWatcher --> SyncHandler
    SyncHandler --> SourceDir
    SyncHandler --> DestDir
    
    ClaudeUI --> Console
    OpenCodeUI --> Console
    CollectorUI --> Console
    
    Engineers --> MessageStore
```

**Diagram: Supporting Systems Architecture**

This diagram shows how the five supporting systems integrate with core components. `ConfigManager` provides settings to CLI and engineers, `SessionManager` tracks all runs, `calculate_cost()` uses a 3-tier pricing lookup, `FileSyncWatcher` mirrors files from central storage to local directories, and UI classes provide rich terminal feedback.

**Sources:** [src/reverse_api/cli.py:1-1029](), [src/reverse_api/base_engineer.py:1-430](), [src/reverse_api/utils.py:1-579](), [src/reverse_api/sync.py:1-279](), [src/reverse_api/pricing.py:1-245]()

---

## Component Integration Map

```mermaid
graph LR
    subgraph "Data Persistence"
        config_json["~/.reverse-api/<br/>config.json"]
        history_json["~/.reverse-api/<br/>history.json"]
        messages_jsonl["~/.reverse-api/runs/messages/<br/>{run_id}.jsonl"]
    end
    
    subgraph "Manager Classes"
        ConfigManager["ConfigManager<br/>get(key, default)<br/>set(key, value)<br/>save()"]
        SessionManager["SessionManager<br/>add_run(run_data)<br/>get_run(run_id)<br/>get_history(limit)"]
        MessageStore["MessageStore<br/>append(role, content)<br/>get_messages()"]
    end
    
    subgraph "Utility Functions"
        generate_run_id["generate_run_id()<br/>uuid.uuid4().hex[:12]"]
        get_scripts_dir["get_scripts_dir(run_id)<br/>~/.reverse-api/runs/scripts/"]
        get_har_dir["get_har_dir(run_id)<br/>~/.reverse-api/runs/har/"]
        generate_folder_name["generate_folder_name(prompt)<br/>LLM-based naming"]
    end
    
    subgraph "Real-time Services"
        FileSyncWatcher["FileSyncWatcher<br/>start() / stop()<br/>get_status()"]
        SyncHandler["SyncHandler<br/>on_created()<br/>on_modified()<br/>process_pending()"]
    end
    
    subgraph "Pricing Services"
        calculate_cost["calculate_cost(model_id, tokens)<br/>3-tier fallback"]
        get_model_pricing["get_model_pricing(model_id)<br/>Local → LiteLLM → Default"]
    end
    
    ConfigManager --> config_json
    SessionManager --> history_json
    MessageStore --> messages_jsonl
    
    FileSyncWatcher --> SyncHandler
    
    calculate_cost --> get_model_pricing
```

**Diagram: Component Integration Map**

This diagram maps supporting system components to their code entities. Manager classes provide typed interfaces to JSON storage, utility functions handle path management and naming, sync services use watchdog for real-time mirroring, and pricing functions implement fallback logic.

**Sources:** [src/reverse_api/config.py:1-100](), [src/reverse_api/session.py:1-150](), [src/reverse_api/messages.py:1-100](), [src/reverse_api/utils.py:382-579](), [src/reverse_api/sync.py:14-279](), [src/reverse_api/pricing.py:186-245]()

---

## Configuration Management

The configuration system stores user preferences in `~/.reverse-api/config.json` and provides a typed interface via `ConfigManager`. Settings include model selection, SDK choice, output language, agent provider, and sync preferences.

| Setting | Type | Default | Purpose |
|---------|------|---------|---------|
| `sdk` | string | `"claude"` | Backend SDK (`"claude"` or `"opencode"`) |
| `claude_code_model` | string | `"claude-sonnet-4-5"` | Model for Claude SDK operations |
| `opencode_model` | string | `"claude-opus-4-5"` | Model for OpenCode API operations |
| `opencode_provider` | string | `"anthropic"` | Provider for OpenCode (`"anthropic"`, `"openai"`, `"google"`) |
| `output_language` | string | `"python"` | Generated code language (`"python"`, `"javascript"`, `"typescript"`) |
| `agent_provider` | string | `"browser-use"` | Agent mode provider (`"browser-use"`, `"stagehand"`, `"auto"`) |
| `browser_use_model` | string | `"bu-llm"` | Model for browser-use agent |
| `stagehand_model` | string | `"openai/computer-use-preview-2025-03-11"` | Model for Stagehand agent |
| `collector_model` | string | `"claude-sonnet-4-5"` | Model for collector mode |
| `real_time_sync` | boolean | `true` | Enable real-time file mirroring |
| `output_dir` | string | `null` | Custom output directory (defaults to `~/.reverse-api/runs`) |

The CLI exposes these settings via the `/settings` command ([src/reverse_api/cli.py:389-390]()) which provides an interactive menu with validation. For example, model selection offers choices from `get_model_choices()` ([src/reverse_api/tui.py]()), and agent provider validates against supported frameworks.

**Sources:** [src/reverse_api/cli.py:50-51](), [src/reverse_api/cli.py:528-833](), [src/reverse_api/config.py:1-100]()

---

## Session Management

The session system tracks all runs in `~/.reverse-api/history.json` and stores detailed message logs in `~/.reverse-api/runs/messages/{run_id}.jsonl`. This enables the `/history` and `/messages` commands and supports iterative engineering.

### Run Metadata Schema

Each run record in `history.json` contains:

```json
{
  "run_id": "abc123def456",
  "timestamp": "2024-01-15T10:30:45.123456",
  "prompt": "extract jobs from apple.com",
  "model": "claude-sonnet-4-5",
  "mode": "manual",
  "paths": {
    "har_dir": "~/.reverse-api/runs/har/abc123def456",
    "scripts_dir": "~/.reverse-api/runs/scripts/abc123def456"
  },
  "usage": {
    "input_tokens": 12500,
    "output_tokens": 3200,
    "cache_creation_tokens": 8000,
    "cache_read_tokens": 0,
    "reasoning_tokens": 0,
    "estimated_cost_usd": 0.234
  }
}
```

### Session Operations

The `SessionManager` class ([src/reverse_api/session.py]()) provides:

- **`add_run(run_data)`**: Appends a new run record
- **`update_run(run_id, updates)`**: Updates existing run with usage/cost data
- **`get_run(run_id)`**: Retrieves specific run metadata
- **`get_history(limit=50)`**: Returns recent runs, newest first

The `MessageStore` class ([src/reverse_api/messages.py]()) manages conversation logs:

- **`append(role, content)`**: Adds a message to the JSONL file
- **`get_messages()`**: Reads all messages for the run
- Storage format: One JSON object per line for streaming compatibility

### CLI Integration

The `/history` command ([src/reverse_api/cli.py:835-902]()) displays runs in a table with prompt snippets and costs, allowing users to select a run for re-engineering. The `/messages <run_id>` command ([src/reverse_api/cli.py:404-410]()) displays the full conversation log for debugging or context review.

**Sources:** [src/reverse_api/session.py:1-150](), [src/reverse_api/messages.py:1-100](), [src/reverse_api/cli.py:835-902](), [src/reverse_api/utils.py:404-407]()

---

## Pricing System

The pricing system calculates API costs using a 3-tier fallback mechanism to ensure cost tracking never fails, even for unknown models.

### Pricing Tiers

```mermaid
graph LR
    calculate_cost["calculate_cost()<br/>Entry Point"]
    
    tier1["Tier 1: Local Pricing<br/>MODEL_PRICING dict<br/>~20 models"]
    tier2["Tier 2: LiteLLM<br/>litellm.model_cost<br/>100+ models"]
    tier3["Tier 3: Fallback<br/>claude-sonnet-4-5<br/>Default rates"]
    
    result["Cost in USD"]
    
    calculate_cost --> tier1
    tier1 --"found"--> result
    tier1 --"not found"--> tier2
    tier2 --"found"--> result
    tier2 --"not found"--> tier3
    tier3 --> result
```

**Diagram: 3-Tier Pricing Fallback**

The pricing system attempts local lookup first, then LiteLLM if available, and finally uses Claude Sonnet 4.5 rates as a guaranteed fallback.

### Pricing Structure

All prices are stored as **cost per million tokens** in USD:

| Model | Input | Output | Cache Creation | Cache Read | Reasoning |
|-------|--------|--------|----------------|------------|-----------|
| `claude-sonnet-4-5` | $3.00 | $15.00 | $3.75 | $0.30 | $15.00 |
| `claude-opus-4-5` | $15.00 | $25.00 | $6.25 | $0.50 | $25.00 |
| `claude-haiku-4-5` | $1.00 | $5.00 | $1.25 | $0.10 | $5.00 |
| `gemini-3-flash` | $0.50 | $3.00 | $1.00 | $0.05 | $3.00 |
| `gemini-3-pro` | $3.00 | $12.00 | $4.50 | $0.20 | $12.00 |

### Implementation

The `calculate_cost()` function ([src/reverse_api/pricing.py:203-244]()) accepts:

```python
calculate_cost(
    model_id: str | None = None,
    input_tokens: int = 0,
    output_tokens: int = 0,
    cache_creation_tokens: int = 0,
    cache_read_tokens: int = 0,
    reasoning_tokens: int = 0,
) -> float
```

Cost calculation formula:
```
cost = (input_tokens / 1M × input_rate) +
       (output_tokens / 1M × output_rate) +
       (cache_creation_tokens / 1M × cache_creation_rate) +
       (cache_read_tokens / 1M × cache_read_rate) +
       (reasoning_tokens / 1M × reasoning_rate)
```

### LiteLLM Integration

When the `litellm` package is installed (optional dependency via `[pricing]` extra), the system queries `litellm.model_cost` ([src/reverse_api/pricing.py:127-184]()). LiteLLM stores costs per-token (e.g., `3e-06` for $0.000003/token), which are multiplied by 1,000,000 to match the internal format.

Model name mapping handles variations ([src/reverse_api/pricing.py:100-124]()):
- `claude-sonnet-4-5` → `["claude-sonnet-4-5", "anthropic.claude-sonnet-4-5", "claude-3-5-sonnet-20241022"]`
- `gemini-3-flash` → `["gemini-3-flash", "google/gemini-3-flash", "gemini-flash"]`

**Sources:** [src/reverse_api/pricing.py:1-245](), [src/reverse_api/base_engineer.py:1-430]()

---

## File Synchronization

The file synchronization system mirrors generated code from the central run directory (`~/.reverse-api/runs/scripts/{run_id}/`) to local project directories (`./scripts/{folder_name}/`) in real-time, providing immediate feedback during code generation.

### Architecture

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>start_sync() / stop_sync()"]
    
    FileSyncWatcher["FileSyncWatcher<br/>Observer orchestration"]
    SyncHandler["SyncHandler<br/>Event processing"]
    Watchdog["watchdog.observers.Observer<br/>File system monitoring"]
    
    SourceDir["Source Directory<br/>~/.reverse-api/runs/scripts/{run_id}/"]
    DestDir["Destination Directory<br/>./scripts/{folder_name}/"]
    
    Callbacks["UI Callbacks<br/>on_sync(message)<br/>on_error(message)"]
    
    BaseEngineer --> FileSyncWatcher
    FileSyncWatcher --> SyncHandler
    FileSyncWatcher --> Watchdog
    
    Watchdog --"monitors"--> SourceDir
    SyncHandler --"copies to"--> DestDir
    SyncHandler --"triggers"--> Callbacks
    
    Callbacks --> ClaudeUI["ClaudeUI.sync_flash()"]
```

**Diagram: File Synchronization Flow**

The sync system uses watchdog to monitor the source directory and triggers debounced copy operations to the destination. UI callbacks provide real-time terminal feedback.

### Configuration

Sync is controlled by the `real_time_sync` setting ([src/reverse_api/cli.py:792-814]()) and enabled in `BaseEngineer` ([src/reverse_api/base_engineer.py:54-88]()):

```python
def start_sync(self):
    if not self.enable_sync:
        return
    
    base_name = generate_folder_name(self.prompt, sdk=self.sdk)
    local_dir = get_available_directory(base_path, base_name)
    
    self.sync_watcher = FileSyncWatcher(
        source_dir=self.scripts_dir,
        dest_dir=local_dir,
        on_sync=lambda msg: self.ui.sync_flash(msg),
        on_error=lambda msg: self.ui.sync_error(msg),
        debounce_ms=500,
    )
    self.sync_watcher.start()
```

### Debouncing and Event Handling

The `SyncHandler` class ([src/reverse_api/sync.py:33-148]()) implements debouncing to prevent excessive copy operations during rapid file changes:

- Events are queued with timestamps ([src/reverse_api/sync.py:89-94]())
- Every 100ms, events older than 500ms are processed ([src/reverse_api/sync.py:96-114]())
- Temporary files (`.tmp`, `__pycache__`, `.swp`) are ignored ([src/reverse_api/sync.py:53-72]())

### Directory Name Resolution

The `get_available_directory()` function ([src/reverse_api/sync.py:14-30]()) prevents overwriting existing directories:

1. Check if `base_name` directory exists and is empty → use it
2. Otherwise, append timestamp: `{base_name}_YYYYMMDD_HHMMSS`

This ensures each sync session creates a new directory if the base name is already in use.

### Final Sync on Stop

When `stop_sync()` is called ([src/reverse_api/base_engineer.py:90-98]()), the watcher performs a final sync pass ([src/reverse_api/sync.py:218-237]()) to ensure all files are copied, even if they were created/modified during the debounce window.

**Sources:** [src/reverse_api/sync.py:1-279](), [src/reverse_api/base_engineer.py:54-104](), [src/reverse_api/utils.py:34-74]()

---

## User Interface Components

The UI system provides rich terminal feedback for progress tracking, errors, sync events, and SDK-specific message formatting. Three UI classes handle different SDK backends.

### UI Class Hierarchy

| Class | Purpose | SDK |
|-------|---------|-----|
| `ClaudeUI` | Claude Agent SDK feedback | Claude |
| `OpenCodeUI` | OpenCode API feedback | OpenCode |
| `CollectorUI` | Collector mode feedback | Both |

All UI classes use the `rich` library for styled terminal output ([src/reverse_api/tui.py]()).

### Common UI Methods

Every UI class implements:

- **Status updates**: `thinking()`, `running_tool()`, `tool_result()`
- **Sync feedback**: `sync_started()`, `sync_flash()`, `sync_error()`
- **Error handling**: `error()`, `warning()`
- **Cost display**: `usage_summary()` (formats token counts and USD cost)

### SDK-Specific Features

**ClaudeUI** ([src/reverse_api/tui.py]()):
- Displays tool use with parameters (JSON preview)
- Shows thinking blocks with `[scratchpad]` label
- Formats `AskUserQuestion` prompts for interactive clarification

**OpenCodeUI** ([src/reverse_api/tui.py]()):
- Streams SSE events with `[event: {type}]` prefix
- Shows permission requests (auto-approved in most modes)
- Displays OpenCode session lifecycle (created, idle, terminated)

**CollectorUI** ([src/reverse_api/tui.py]()):
- Shows item counts: `[item 5/10 collected]`
- Displays incremental progress during web search
- Formats final export summary (JSON/CSV/README paths)

### Terminal Styling

The system uses consistent color themes ([src/reverse_api/tui.py]()):

- **Primary**: Cyan (`#00d9ff`) for headings and prompts
- **Secondary**: White for body text
- **Dim**: Gray for metadata and timestamps
- **Mode colors**: Different accent colors per mode (manual, engineer, agent, collector)

### Integration Example

Engineers use UI callbacks for real-time feedback ([src/reverse_api/base_engineer.py:73-78]()):

```python
def on_sync(message):
    self.ui.sync_flash(message)

def on_error(message):
    self.ui.sync_error(message)

self.sync_watcher = FileSyncWatcher(
    source_dir=self.scripts_dir,
    dest_dir=local_dir,
    on_sync=on_sync,
    on_error=on_error,
)
```

**Sources:** [src/reverse_api/tui.py:1-500](), [src/reverse_api/base_engineer.py:73-88](), [src/reverse_api/cli.py:24-33]()

---

## Utility Functions

The `utils.py` module ([src/reverse_api/utils.py:1-579]()) provides path management, run ID generation, tag parsing, and update checking.

### Path Management Functions

All path functions use validation to prevent directory traversal attacks ([src/reverse_api/utils.py:428-507]()):

| Function | Returns | Purpose |
|----------|---------|---------|
| `get_app_dir()` | `~/.reverse-api/` | Application data directory |
| `get_config_path()` | `~/.reverse-api/config.json` | Configuration file |
| `get_history_path()` | `~/.reverse-api/history.json` | Session history |
| `get_har_dir(run_id)` | `~/.reverse-api/runs/har/{run_id}/` | HAR files for run |
| `get_scripts_dir(run_id)` | `~/.reverse-api/runs/scripts/{run_id}/` | Generated code |
| `get_docs_dir(run_id)` | `~/.reverse-api/runs/docs/{run_id}/` | OpenAPI specs |
| `get_messages_path(run_id)` | `~/.reverse-api/runs/messages/{run_id}.jsonl` | Message logs |
| `get_collected_dir(name)` | `./collected/{name}/` | Collector output |

### Run ID Generation

The `generate_run_id()` function ([src/reverse_api/utils.py:382-384]()) creates a 12-character hex identifier:

```python
def generate_run_id() -> str:
    return uuid.uuid4().hex[:12]  # e.g., "a1b2c3d4e5f6"
```

### Folder Name Generation

The `generate_folder_name()` function ([src/reverse_api/utils.py:34-74]()) uses LLM APIs to create semantic folder names:

```python
# Input: "extract jobs from apple.com"
# Output: "apple_jobs_api"
```

It supports both Claude Agent SDK and OpenCode API via async helper functions, with simple slugification as fallback ([src/reverse_api/utils.py:243-249]()).

### Tag Parsing

Tag parsing functions extract special commands from prompts:

- **`parse_record_only_tag()`** ([src/reverse_api/utils.py:342-361]()): Detects `@record-only` flag
- **`parse_codegen_tag()`** ([src/reverse_api/utils.py:364-379]()): Detects `@codegen` flag
- **`parse_engineer_prompt()`** ([src/reverse_api/utils.py:252-339]()): Parses `@id <run_id> [--fresh] [@docs] <prompt>` syntax

### Update Checking

The `check_for_updates()` function ([src/reverse_api/utils.py:14-31]()) queries PyPI for newer versions with a 2-second timeout, displaying update prompts in the CLI banner.

**Sources:** [src/reverse_api/utils.py:1-579](), [src/reverse_api/cli.py:368-370]()

---

## Integration Patterns

### Pattern 1: Configuration-Driven Execution

All operational modes read configuration at runtime ([src/reverse_api/cli.py:50-51](), [src/reverse_api/cli.py:356-363]()):

```python
config_manager = ConfigManager(get_config_path())
sdk = config_manager.get("sdk", "claude")
model = config_manager.get("claude_code_model", "claude-sonnet-4-5")
```

This allows users to switch SDKs, models, and settings without code changes.

### Pattern 2: Session Lifecycle

Every run follows this session management flow:

1. Generate `run_id` with `generate_run_id()` ([src/reverse_api/cli.py]())
2. Create output directories with `get_har_dir()`, `get_scripts_dir()` ([src/reverse_api/utils.py:416-507]())
3. Record run start with `session_manager.add_run()` ([src/reverse_api/session.py]())
4. Execute operation (browser, engineer, collector)
5. Update run with usage data: `session_manager.update_run(run_id, usage)` ([src/reverse_api/session.py]())

### Pattern 3: Real-time Feedback Loop

Engineers use sync watchers and UI callbacks for live feedback ([src/reverse_api/base_engineer.py:54-98]()):

1. Call `start_sync()` to begin watching source directory
2. LLM writes files to `~/.reverse-api/runs/scripts/{run_id}/`
3. Watchdog detects changes and triggers `SyncHandler.on_created()` ([src/reverse_api/sync.py:74-77]())
4. After debounce, file is copied to `./scripts/{folder_name}/`
5. UI callback displays: `[sync] Synced api_client.py` ([src/reverse_api/tui.py]())
6. Call `stop_sync()` for final sync pass ([src/reverse_api/base_engineer.py:90-98]())

### Pattern 4: Cost Calculation Chain

After every LLM operation, usage data flows through the pricing system:

1. Extract token counts from SDK response (Claude SDK or OpenCode API)
2. Call `calculate_cost(model_id, tokens)` ([src/reverse_api/pricing.py:203-244]())
3. Pricing system attempts 3-tier lookup: local → LiteLLM → fallback
4. Store result in `usage_metadata` dictionary
5. Display with `ui.usage_summary()` ([src/reverse_api/tui.py]())
6. Persist to `history.json` via `session_manager.update_run()` ([src/reverse_api/session.py]())

**Sources:** [src/reverse_api/cli.py:1-1029](), [src/reverse_api/base_engineer.py:1-430](), [src/reverse_api/session.py:1-150](), [src/reverse_api/pricing.py:1-245](), [src/reverse_api/sync.py:1-279]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/utils.py](src/reverse_api/utils.py)

</details>



## Purpose and Scope

This document describes the configuration management system in reverse-api-engineer, including the `config.json` file structure, the `ConfigManager` class, and how configuration settings control system behavior across operational modes. For information about session tracking and run history, see [Session Management](#7.2). For information about file synchronization settings, see [File Synchronization](#7.4).

## Configuration File Location

The configuration file is stored at `~/.reverse-api/config.json` and is managed through the centralized application directory structure.

**Path Resolution:**

```mermaid
graph LR
    Home["Path.home()"]
    AppDir["~/.reverse-api/"]
    ConfigFile["config.json"]
    HistoryFile["history.json"]
    RunsDir["runs/"]
    
    Home --> AppDir
    AppDir --> ConfigFile
    AppDir --> HistoryFile
    AppDir --> RunsDir
    
    RunsDir --> HARDir["har/<run_id>/"]
    RunsDir --> ScriptsDir["scripts/<run_id>/"]
    RunsDir --> DocsDir["docs/<run_id>/"]
    RunsDir --> MessagesDir["messages/<run_id>.jsonl"]
```

Sources: [src/reverse_api/utils.py:392-406]()

## Configuration Schema

The `config.json` file contains the following settings with their default values:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `sdk` | string | `"claude"` | SDK backend: `"claude"` or `"opencode"` |
| `claude_code_model` | string | `"claude-sonnet-4-5"` | Claude model for standard engineering |
| `opencode_model` | string | `"claude-opus-4-5"` | OpenCode model identifier |
| `opencode_provider` | string | `"anthropic"` | OpenCode provider (e.g., `"anthropic"`, `"openai"`, `"google"`) |
| `collector_model` | string | `"claude-sonnet-4-5"` | Model for collector mode |
| `agent_provider` | string | `"auto"` | Agent provider: `"auto"`, `"browser-use"`, or `"stagehand"` |
| `browser_use_model` | string | `"bu-llm"` | Model for browser-use agent provider |
| `stagehand_model` | string | `"openai/computer-use-preview-2025-03-11"` | Model for stagehand agent provider |
| `output_language` | string | `"python"` | Generated code language: `"python"`, `"javascript"`, or `"typescript"` |
| `output_dir` | string/null | `null` | Custom output directory (null = default `~/.reverse-api/runs`) |
| `real_time_sync` | boolean | `true` | Enable real-time file synchronization during engineering |

**Example `config.json`:**

```json
{
  "agent_provider": "auto",
  "browser_use_model": "bu-llm",
  "claude_code_model": "claude-sonnet-4-5",
  "collector_model": "claude-sonnet-4-5",
  "opencode_model": "claude-sonnet-4-5",
  "opencode_provider": "anthropic",
  "output_dir": null,
  "output_language": "python",
  "real_time_sync": true,
  "sdk": "claude",
  "stagehand_model": "openai/computer-use-preview-2025-03-11"
}
```

Sources: [README.md:242-258]()

## ConfigManager Class

The `ConfigManager` class provides a centralized interface for reading and writing configuration settings. It is instantiated once at CLI startup and shared across the application.

### Initialization and Global Access

```mermaid
graph TB
    CLI["cli.py main()"]
    Utils["utils.get_config_path()"]
    ConfigMgr["ConfigManager instance"]
    ConfigFile["~/.reverse-api/config.json"]
    
    CLI --> Utils
    Utils --> ConfigPath["Path object"]
    ConfigPath --> ConfigMgr
    ConfigMgr --> ConfigFile
    
    ConfigMgr --> GetMethod[".get(key, default)"]
    ConfigMgr --> SetMethod[".set(key, value)"]
    ConfigMgr --> ConfigAttr[".config dict"]
```

The `ConfigManager` is instantiated globally at CLI startup:

```python
# cli.py:50
config_manager = ConfigManager(get_config_path())
```

Sources: [src/reverse_api/cli.py:50-51](), [src/reverse_api/utils.py:399-401]()

### Core Methods

The `ConfigManager` provides three primary interfaces:

**`.get(key, default)` - Read Configuration Value:**

Used throughout the codebase to retrieve settings with fallback defaults:

```python
# Get SDK selection
sdk = config_manager.get("sdk", "claude")

# Get model based on SDK
if sdk == "opencode":
    model = config_manager.get("opencode_model", "claude-opus-4-5")
else:
    model = config_manager.get("claude_code_model", "claude-sonnet-4-5")

# Get feature flags
enable_sync = config_manager.get("real_time_sync", True)
```

**`.set(key, value)` - Update Configuration:**

Used by the settings UI to persist user changes:

```python
# Update model selection
config_manager.set("claude_code_model", "claude-opus-4-5")

# Update agent provider
config_manager.set("agent_provider", "browser-use")

# Toggle sync setting
config_manager.set("real_time_sync", False)
```

**`.config` - Direct Dictionary Access:**

Used for iteration and display:

```python
# Display all settings
for k, v in sorted(config_manager.config.items()):
    display_val = str(v) if v is not None else "default"
    key_display = k.replace("_", " ").title()
    print(f"{key_display}: {display_val}")
```

Sources: [src/reverse_api/cli.py:357-360](), [src/reverse_api/cli.py:540-544](), [src/reverse_api/cli.py:600-601]()

## Configuration Flow Through System

The following diagram shows how configuration flows from `config.json` through the system to affect operational behavior:

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigFile["config.json"]
        ConfigMgr["ConfigManager"]
    end
    
    subgraph "CLI Entry Points"
        REPL["repl_loop()"]
        ManualCmd["manual command"]
        EngineerCmd["engineer command"]
        AgentCmd["agent mode"]
        CollectorCmd["collector mode"]
        AutoCmd["auto mode"]
    end
    
    subgraph "Configuration Consumers"
        BrowserMode["Browser Session<br/>- agent_provider<br/>- browser_use_model<br/>- stagehand_model"]
        
        EngineeringMode["Engineering Session<br/>- sdk<br/>- claude_code_model<br/>- opencode_model<br/>- opencode_provider<br/>- output_language<br/>- real_time_sync"]
        
        CollectorMode["Collector Session<br/>- collector_model"]
        
        OutputMgmt["Output Management<br/>- output_dir"]
    end
    
    ConfigFile --> ConfigMgr
    
    ConfigMgr --> REPL
    ConfigMgr --> ManualCmd
    ConfigMgr --> EngineerCmd
    ConfigMgr --> AgentCmd
    ConfigMgr --> CollectorCmd
    ConfigMgr --> AutoCmd
    
    REPL --> BrowserMode
    REPL --> EngineeringMode
    REPL --> CollectorMode
    REPL --> OutputMgmt
    
    ManualCmd --> BrowserMode
    ManualCmd --> EngineeringMode
    
    AgentCmd --> BrowserMode
    AgentCmd --> EngineeringMode
    
    EngineerCmd --> EngineeringMode
    
    CollectorCmd --> CollectorMode
    
    AutoCmd --> BrowserMode
    AutoCmd --> EngineeringMode
```

Sources: [src/reverse_api/cli.py:354-374](), [src/reverse_api/cli.py:1157-1227]()

## Model Selection

The system supports different models for different operational modes. Model selection is SDK-aware and provides appropriate defaults based on the configured backend.

### Model Selection by SDK

```mermaid
graph TB
    ConfigSDK{"config.sdk"}
    
    ConfigSDK -->|"claude"| ClaudeModels["Claude Models"]
    ConfigSDK -->|"opencode"| OpenCodeModels["OpenCode Models"]
    
    ClaudeModels --> ClaudeSonnet["claude-sonnet-4-5<br/>(default, balanced)"]
    ClaudeModels --> ClaudeOpus["claude-opus-4-5<br/>(max capability)"]
    ClaudeModels --> ClaudeHaiku["claude-haiku-4-5<br/>(fastest, economical)"]
    
    OpenCodeModels --> OCModel["opencode_model<br/>(provider-specific)"]
    OpenCodeModels --> OCProvider["opencode_provider<br/>(anthropic/openai/google)"]
```

### Model Configuration Lookup Pattern

The system uses a consistent pattern for selecting models based on operational context:

```python
# Standard engineering (manual/engineer modes)
if sdk == "opencode":
    model = config_manager.get("opencode_model", "claude-opus-4-5")
else:
    model = config_manager.get("claude_code_model", "claude-sonnet-4-5")

# Collector mode (uses separate model setting)
model = config_manager.get("collector_model", "claude-sonnet-4-5")

# Agent modes (provider-specific)
if agent_provider == "browser-use":
    model = config_manager.get("browser_use_model", "bu-llm")
elif agent_provider == "stagehand":
    model = config_manager.get("stagehand_model", "openai/computer-use-preview-2025-03-11")
```

Sources: [src/reverse_api/cli.py:357-361](), [src/reverse_api/cli.py:1262-1264]()

## Agent Provider Configuration

Agent mode supports three distinct providers, each with different model requirements and capabilities.

### Agent Provider Options

| Provider | Description | Model Format | Use Case |
|----------|-------------|--------------|----------|
| `auto` | MCP-based browser with real-time RE | Uses `claude_code_model` or `opencode_model` | Default, integrated browser + analysis |
| `browser-use` | Browser-use library | `bu-llm` or `provider/model` | Autonomous browser navigation |
| `stagehand` | Stagehand Computer Use | `provider/model` | Computer Use API support |

### Agent Provider Routing

```mermaid
graph TB
    AgentMode["agent mode selected"]
    AgentProvider{"agent_provider config"}
    
    AgentMode --> AgentProvider
    
    AgentProvider -->|"auto"| AutoRoute["run_auto_capture()<br/>MCP-based browser<br/>Real-time reverse engineering"]
    AgentProvider -->|"browser-use"| BURoute["run_agent_browser()<br/>browser-use library<br/>Post-capture engineering"]
    AgentProvider -->|"stagehand"| SHRoute["run_agent_browser()<br/>Stagehand<br/>Post-capture engineering"]
    
    AutoRoute --> MCPServer["rae-playwright-mcp<br/>Browser automation tools"]
    AutoRoute --> AutoEngineer["ClaudeAutoEngineer or<br/>OpenCodeAutoEngineer"]
    
    BURoute --> BUModel["browser_use_model config<br/>bu-llm or openai/gpt-4"]
    SHRoute --> SHModel["stagehand_model config<br/>openai/computer-use-preview<br/>anthropic/claude-*"]
```

The routing logic is implemented in `run_agent_capture`:

```python
# cli.py:1266-1273
agent_provider = config_manager.get("agent_provider", "browser-use")

# Route to auto mode if configured
if agent_provider == "auto":
    return run_auto_capture(
        prompt=prompt,
        url=url,
        model=model,
        output_dir=output_dir,
    )
```

Sources: [src/reverse_api/cli.py:1261-1273](), [src/reverse_api/cli.py:1417-1506]()

### Browser-Use Model Configuration

The `browser_use_model` setting supports two formats:

**Special Value:**
- `bu-llm` - Uses Browser-Use's hosted LLM (requires `BROWSER_USE_API_KEY`)

**Provider/Model Format:**
- `openai/gpt-4` - OpenAI models (requires `OPENAI_API_KEY`)
- `openai/gpt-3.5-turbo`
- `google/gemini-pro` - Google models (requires `GOOGLE_API_KEY`)
- `google/gemini-1.5-pro`

Sources: [src/reverse_api/cli.py:716-750](), [README.md:285-288]()

### Stagehand Model Configuration

The `stagehand_model` setting requires the `provider/model` format for Computer Use models:

**OpenAI Computer Use:**
- `openai/computer-use-preview-2025-03-11` (default)

**Anthropic Computer Use:**
- `anthropic/claude-sonnet-4-5-20250929`
- `anthropic/claude-haiku-4-5-20251001`
- `anthropic/claude-opus-4-5-20251101`

Sources: [src/reverse_api/cli.py:752-790](), [README.md:290-294]()

## Output Configuration

### Output Directory Management

The `output_dir` setting controls where run artifacts are stored. When `null` (default), the system uses `~/.reverse-api/runs/`. Custom directories can be specified for centralized storage or project-specific organization.

**Directory Structure:**

```
<output_dir or ~/.reverse-api/runs>/
├── har/
│   └── <run_id>/
│       ├── recording.har
│       ├── actions.json
│       └── metadata.json
├── scripts/
│   └── <run_id>/
│       ├── api_client.py
│       ├── README.md
│       └── example_usage.py
├── docs/
│   └── <run_id>/
│       └── openapi.json
└── messages/
    └── <run_id>.jsonl
```

Sources: [src/reverse_api/utils.py:409-414]()

### Output Language Selection

The `output_language` setting determines the programming language for generated API clients:

| Language | Value | Generated Files |
|----------|-------|-----------------|
| Python | `"python"` | `.py` files with type hints |
| JavaScript | `"javascript"` | `.js` files with JSDoc |
| TypeScript | `"typescript"` | `.ts` files with type definitions |

This setting is passed to engineers during code generation:

```python
# cli.py:1595-1596
output_language = config_manager.get("output_language", "python")

# Passed to engineer initialization
engineer = ClaudeEngineer(
    run_id=run_id,
    output_language=output_language,
    # ...
)
```

Sources: [src/reverse_api/cli.py:1453-1477](), [src/reverse_api/cli.py:1595-1611]()

## Real-Time Sync Configuration

The `real_time_sync` setting controls whether files are mirrored to the local directory during code generation or only at completion.

**When Enabled (default):**
- Files appear in `./scripts/<folder_name>/` as they are generated
- Enables live progress monitoring
- Implemented via `FileSyncWatcher` (see [File Synchronization](#7.4))

**When Disabled:**
- Files written only after engineering completes
- Final copy operation performed manually
- Lower disk I/O overhead

Configuration usage:

```python
# cli.py:1594
enable_sync = config_manager.get("real_time_sync", True)

# Passed to engineer
result = run_reverse_engineering(
    run_id=run_id,
    enable_sync=enable_sync,
    # ...
)

# Manual copy if sync disabled
if not enable_sync:
    # Copy files from run dir to ./scripts/
    for item in output_dir_path.iterdir():
        if item.is_file():
            shutil.copy2(item, local_dir / item.name)
```

Sources: [src/reverse_api/cli.py:1594-1661]()

## Settings Management UI

The `/settings` command provides an interactive TUI for modifying configuration. Changes are immediately persisted to `config.json`.

### Settings Menu Structure

```mermaid
graph TB
    Settings["/settings command"]
    
    Settings --> DisplayTable["Display current config<br/>alphabetically sorted"]
    DisplayTable --> Menu["Interactive menu<br/>(questionary.select)"]
    
    Menu --> AgentProv["Agent Provider<br/>auto/browser-use/stagehand"]
    Menu --> BUModel["Browser-Use Model<br/>text input with validation"]
    Menu --> SHModel["Stagehand Model<br/>text input with validation"]
    Menu --> ClaudeModel["Claude Code Model<br/>sonnet/opus/haiku"]
    Menu --> OCModel["OpenCode Model<br/>text input"]
    Menu --> OCProvider["OpenCode Provider<br/>text input"]
    Menu --> SDK["SDK<br/>claude/opencode"]
    Menu --> OutLang["Output Language<br/>python/javascript/typescript"]
    Menu --> OutDir["Output Directory<br/>text input"]
    Menu --> Sync["Real-time Sync<br/>enabled/disabled"]
    
    AgentProv --> Save["config_manager.set()"]
    BUModel --> Validate["parse_agent_model()"]
    Validate --> Save
    SHModel --> Validate
    ClaudeModel --> Save
    OCModel --> Save
    OCProvider --> Save
    SDK --> Save
    OutLang --> Save
    OutDir --> Save
    Sync --> Save
    
    Save --> Persist["config.json updated"]
```

### Settings UI Implementation

The settings handler displays current configuration in a table, then presents a menu of editable options:

```python
# cli.py:528-833
def handle_settings(mode_color=THEME_PRIMARY):
    # Display current configuration
    config_table = Table(show_header=False, box=None, padding=(0, 1))
    for k, v in sorted(config_manager.config.items()):
        display_val = str(v) if v is not None else "default"
        key_display = k.replace("_", " ").title()
        config_table.add_row(key_display, display_val)
    
    # Settings menu (sorted alphabetically)
    choices = [
        Choice(title="Agent Provider", value="agent_provider"),
        Choice(title="Browser-Use Model", value="browser_use_model"),
        Choice(title="Claude Code Model", value="claude_code_model"),
        # ... more choices
    ]
    
    action = questionary.select("    ", choices=choices).ask()
    
    # Handle selected setting
    if action == "claude_code_model":
        model_choices = [Choice(title=c["name"].lower(), value=c["value"]) 
                        for c in get_model_choices()]
        model = questionary.select("", choices=model_choices).ask()
        if model and model != "back":
            config_manager.set("claude_code_model", model)
```

Sources: [src/reverse_api/cli.py:528-833]()

## Configuration Precedence and Defaults

The system uses a three-tier precedence model for configuration values:

### Precedence Model

```mermaid
graph TB
    Request["Configuration Value Request"]
    
    Request --> Check1{"Command-line<br/>argument provided?"}
    Check1 -->|Yes| UseCLI["Use CLI argument"]
    Check1 -->|No| Check2{"Config file<br/>has value?"}
    
    Check2 -->|Yes| UseConfig["Use config.json value"]
    Check2 -->|No| UseDefault["Use hardcoded default"]
    
    UseCLI --> Value["Final Value"]
    UseConfig --> Value
    UseDefault --> Value
```

**Precedence Order (Highest to Lowest):**

1. **Command-line Arguments** - Provided via CLI flags (e.g., `--model claude-opus-4-5`)
2. **Configuration File** - Values in `~/.reverse-api/config.json`
3. **Hardcoded Defaults** - Fallback values in `.get()` calls

**Example Precedence Flow:**

```python
# cli.py:1148-1149
@click.option(
    "--model",
    "-m",
    type=click.Choice(["claude-sonnet-4-5", "claude-opus-4-5", "claude-haiku-4-5"]),
    default=None,
)
def manual(prompt, url, reverse_engineer, model, output_dir):
    # Model precedence:
    # 1. Command-line --model flag
    # 2. config.json "claude_code_model" or "opencode_model"
    # 3. Hardcoded default "claude-sonnet-4-5"
    
    if model is None:
        model = config_manager.get("claude_code_model", "claude-sonnet-4-5")
```

### Default Values Reference

| Setting | Hardcoded Default | Rationale |
|---------|-------------------|-----------|
| `sdk` | `"claude"` | Claude Agent SDK is primary backend |
| `claude_code_model` | `"claude-sonnet-4-5"` | Balanced performance/cost |
| `opencode_model` | `"claude-opus-4-5"` | Maximum capability for OpenCode |
| `opencode_provider` | `"anthropic"` | Most common OpenCode provider |
| `collector_model` | `"claude-sonnet-4-5"` | Matches standard engineering |
| `agent_provider` | `"auto"` | Most integrated experience |
| `browser_use_model` | `"bu-llm"` | Simplest browser-use setup |
| `stagehand_model` | `"openai/computer-use-preview-2025-03-11"` | Official OpenAI Computer Use model |
| `output_language` | `"python"` | Most common target language |
| `output_dir` | `null` | Use standard app directory |
| `real_time_sync` | `true` | Better user experience |

Sources: [src/reverse_api/cli.py:264](), [src/reverse_api/cli.py:288](), [src/reverse_api/cli.py:301](), [src/reverse_api/cli.py:333](), [src/reverse_api/cli.py:357-361]()

## Configuration Usage Patterns

### Pattern 1: SDK-Conditional Model Selection

Used when model choice depends on SDK backend:

```python
sdk = config_manager.get("sdk", "claude")
if sdk == "opencode":
    model = config_manager.get("opencode_model", "claude-opus-4-5")
    provider = config_manager.get("opencode_provider", "anthropic")
else:
    model = config_manager.get("claude_code_model", "claude-sonnet-4-5")
```

Sources: [src/reverse_api/cli.py:357-361](), [src/reverse_api/cli.py:1593-1612]()

### Pattern 2: Feature Flag Checks

Used for optional features:

```python
enable_sync = config_manager.get("real_time_sync", True)
if enable_sync:
    engineer.start_sync()
    try:
        result = analyze()
    finally:
        engineer.stop_sync()
```

Sources: [src/reverse_api/cli.py:1594](), [src/reverse_api/cli.py:1481-1487]()

### Pattern 3: Output Path Resolution

Used for determining artifact storage locations:

```python
output_dir = output_dir or config_manager.get("output_dir")
# output_dir is None -> use default ~/.reverse-api/runs
# output_dir is custom path -> use that path
base_dir = get_base_output_dir(output_dir)
```

Sources: [src/reverse_api/cli.py:1159](), [src/reverse_api/utils.py:409-414]()

### Pattern 4: Agent Provider Routing

Used for mode-specific dispatch:

```python
agent_provider = config_manager.get("agent_provider", "auto")
if agent_provider == "auto":
    return run_auto_capture(...)
else:
    return run_agent_browser(
        agent_provider=agent_provider,
        browser_use_model=config_manager.get("browser_use_model", "bu-llm"),
        stagehand_model=config_manager.get("stagehand_model", "..."),
    )
```

Sources: [src/reverse_api/cli.py:1261-1273]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/reverse_api/cli.py](src/reverse_api/cli.py)
- [src/reverse_api/utils.py](src/reverse_api/utils.py)

</details>



## Purpose and Scope

Session Management provides persistent tracking of all browser captures, reverse engineering runs, and LLM interactions in the reverse-api-engineer system. It maintains a centralized history database, generates unique run identifiers, and stores detailed message logs for debugging and replay. This infrastructure enables the `/history` and `/messages` slash commands, supports run ID autocomplete, and allows iterative engineering on previous sessions.

For configuration settings that control SDK and model selection, see [Configuration Management](#7.1). For real-time file synchronization during active runs, see [File Synchronization](#7.4).

---

## Architecture Overview

The session management system consists of three primary components working together to provide complete run tracking and retrieval:

```mermaid
graph TB
    subgraph "CLI Layer"
        REPL["REPL Loop<br/>cli.py:354-526"]
        HistoryCmd["/history Command<br/>cli.py:835-901"]
        MessagesCmd["/messages Command<br/>cli.py:1077-1133"]
    end
    
    subgraph "Session Management Core"
        SessionMgr["SessionManager<br/>session.py<br/>Manages history.json"]
        MsgStore["MessageStore<br/>messages.py<br/>Per-run JSONL logs"]
        RunIDGen["generate_run_id()<br/>utils.py:382-384<br/>UUID-based"]
    end
    
    subgraph "Persistent Storage"
        HistoryJSON["~/.reverse-api/history.json<br/>Centralized run metadata"]
        MessagesJSONL["~/.reverse-api/runs/messages/{run_id}.jsonl<br/>Message-level logs"]
    end
    
    subgraph "Operational Modes"
        Manual["Manual Mode<br/>cli.py:1157-1227"]
        Agent["Agent Mode<br/>cli.py:1229-1365"]
        Engineer["Engineer Mode<br/>cli.py:1562-1677"]
        Collector["Collector Mode<br/>cli.py:1368-1414"]
        Auto["Auto Mode<br/>cli.py:1417-1505"]
    end
    
    REPL --> HistoryCmd
    REPL --> MessagesCmd
    
    HistoryCmd --> SessionMgr
    MessagesCmd --> MsgStore
    
    RunIDGen --> Manual
    RunIDGen --> Agent
    RunIDGen --> Engineer
    RunIDGen --> Collector
    RunIDGen --> Auto
    
    Manual --> SessionMgr
    Agent --> SessionMgr
    Engineer --> SessionMgr
    Collector --> SessionMgr
    Auto --> SessionMgr
    
    SessionMgr --> HistoryJSON
    MsgStore --> MessagesJSONL
    
    SessionMgr -.provides run_id for.-> MsgStore
```

**Sources:** [src/reverse_api/cli.py:1-1720](), [src/reverse_api/utils.py:382-565]()

---

## Run ID System

### Generation and Format

Run IDs are 12-character hexadecimal strings generated from UUIDs to provide unique, collision-resistant identifiers for each session:

```mermaid
graph LR
    UUID["uuid.uuid4()<br/>Python stdlib"]
    Hex["hex[:12]<br/>First 12 chars"]
    RunID["Run ID<br/>e.g., 'a3f7b2c8d1e9'"]
    
    UUID --> Hex --> RunID
    
    Manual["Manual Mode"] --> UUID
    Agent["Agent Mode"] --> UUID
    Engineer["Engineer Mode"] --> UUID
    Auto["Auto Mode"] --> UUID
    Collector["Collector Mode"] --> UUID
```

The generation logic in [utils.py:382-384]() is intentionally simple:

```python
def generate_run_id() -> str:
    """Generate a unique run ID using a short UUID format."""
    return uuid.uuid4().hex[:12]
```

This produces run IDs like `a3f7b2c8d1e9`, which are:
- **Short enough** to type manually for the `@id` tag
- **Unique enough** to avoid collisions across thousands of runs
- **Filesystem-safe** (alphanumeric only)
- **Sortable** when combined with timestamps

**Sources:** [src/reverse_api/utils.py:382-384]()

### Validation and Security

All path-related utilities validate run IDs to prevent directory traversal attacks. The validation logic in [utils.py:429-457]() enforces strict constraints:

| Constraint | Validation | Purpose |
|------------|-----------|---------|
| **Character Set** | `^[a-zA-Z0-9_-]+$` | Alphanumeric, hyphens, underscores only |
| **Max Length** | 64 characters | Prevent path overflow |
| **Non-Empty** | `if not run_id` | Reject empty strings |
| **Path Containment** | `is_relative_to(base_dir)` | Defense against traversal |

The validation is applied in:
- `get_har_dir(run_id)` - [utils.py:416-457]()
- `get_scripts_dir(run_id)` - [utils.py:466-507]()
- `get_docs_dir(run_id)` - [utils.py:510-551]()

**Chrome Extension Integration:** The system also accepts Chrome extension IDs (format: `crx-{uuid}`) which start with `crx-` followed by UUID-style characters.

**Sources:** [src/reverse_api/utils.py:416-551]()

---

## SessionManager and history.json

### Data Structure

The `SessionManager` maintains a centralized history file at `~/.reverse-api/history.json` containing metadata for all runs. The structure is inferred from usage patterns in [cli.py:1189-1218]():

```json
{
  "runs": [
    {
      "run_id": "a3f7b2c8d1e9",
      "prompt": "extract jobs from apple.com",
      "timestamp": "2025-01-15T10:30:45.123456",
      "url": "https://jobs.apple.com",
      "model": "claude-sonnet-4-5",
      "mode": "manual",
      "sdk": "claude",
      "output_mode": "client",
      "paths": {
        "har_dir": "/home/user/.reverse-api/runs/har/a3f7b2c8d1e9",
        "script_path": "/home/user/.reverse-api/runs/scripts/a3f7b2c8d1e9/client.py"
      },
      "usage": {
        "input_tokens": 15234,
        "output_tokens": 3421,
        "estimated_cost_usd": 0.0543
      }
    }
  ]
}
```

**Sources:** [src/reverse_api/cli.py:1189-1198](), [src/reverse_api/cli.py:1213-1218]()

### SessionManager API

Based on usage in [cli.py](), the `SessionManager` provides:

| Method | Signature | Usage | File Reference |
|--------|-----------|-------|----------------|
| `__init__` | `(history_path: Path)` | Initialize with history.json path | [cli.py:51]() |
| `add_run` | `(run_id, prompt, timestamp, url=None, model=None, mode=None, sdk=None, paths={})` | Create new run record | [cli.py:1189-1198]() |
| `update_run` | `(run_id, sdk=None, usage={}, paths={}, output_mode=None)` | Update existing run | [cli.py:1213-1218]() |
| `get_run` | `(run_id: str) -> dict \| None` | Retrieve run by ID | [cli.py:176-180]() |
| `get_history` | `(limit: int = None) -> list[dict]` | Get recent runs (newest first) | [cli.py:168]() |

### Lifecycle Flow

```mermaid
sequenceDiagram
    participant Mode as "Operational Mode"
    participant Utils as "generate_run_id()"
    participant SM as "SessionManager"
    participant HistJSON as "history.json"
    
    Mode->>Utils: Generate ID
    Utils-->>Mode: run_id
    
    Mode->>SM: add_run(run_id, prompt, timestamp, ...)
    SM->>HistJSON: Write initial record
    
    Note over Mode: Browser capture or<br/>reverse engineering
    
    Mode->>SM: update_run(run_id, usage={...}, paths={...})
    SM->>HistJSON: Update record with results
    
    Note over Mode: Later sessions
    
    Mode->>SM: get_run(run_id)
    SM->>HistJSON: Read record
    SM-->>Mode: Run metadata
```

**Sources:** [src/reverse_api/cli.py:1184-1227](), [src/reverse_api/cli.py:1562-1677]()

### History Command Implementation

The `/history` command in [cli.py:835-901]() displays the 15 most recent runs with interactive selection:

```mermaid
graph TB
    Input["/history command"]
    Load["session_manager.get_history(limit=15)"]
    Display["Questionary select menu<br/>run_id | prompt | cost"]
    Select["User selects run"]
    Detail["Display run details table"]
    Confirm["Questionary confirm 'recode?'"]
    Recode["run_engineer(run_id, model)"]
    
    Input --> Load
    Load --> Display
    Display --> Select
    Select --> Detail
    Detail --> Confirm
    Confirm -->|Yes| Recode
    Confirm -->|No| Input
```

The display format is: `{run_id:12}  {prompt[:40]:40}  {cost:>8}` where cost is formatted as `$0.054` or `-` if zero.

**Sources:** [src/reverse_api/cli.py:835-901]()

---

## MessageStore and Message Logs

### Purpose

The `MessageStore` class provides detailed, append-only logging of all LLM interactions for a specific run. This enables:
- **Debugging** - Inspect exact prompts, tool calls, and responses
- **Replay** - Reconstruct conversation flow for analysis
- **Auditing** - Track token usage and error conditions
- **Development** - Understand SDK behavior

### File Format

Messages are stored in JSONL (JSON Lines) format at `~/.reverse-api/runs/messages/{run_id}.jsonl`. Each line is a JSON object representing one message event:

```json
{"type": "prompt", "content": "Analyze this HAR file...", "timestamp": "2025-01-15T10:30:45.123456"}
{"type": "tool_start", "content": {"name": "ReadFile", "input": {"path": "recording.har"}}, "timestamp": "2025-01-15T10:30:46.234567"}
{"type": "tool_result", "content": {"name": "ReadFile", "is_error": false, "output": "..."}, "timestamp": "2025-01-15T10:30:47.345678"}
{"type": "thinking", "content": "I can see several API endpoints...", "timestamp": "2025-01-15T10:30:48.456789"}
{"type": "result", "content": {"script_path": "/path/to/client.py", "usage": {...}}, "timestamp": "2025-01-15T10:30:50.567890"}
{"type": "error", "content": "Tool execution failed: ...", "timestamp": "2025-01-15T10:30:51.678901"}
```

**Message Types:**

| Type | Content | When Logged |
|------|---------|-------------|
| `prompt` | User prompt text | Initial request to LLM |
| `tool_start` | `{name, input}` | Before tool execution |
| `tool_result` | `{name, is_error, output}` | After tool execution |
| `thinking` | Assistant reasoning | Streaming response |
| `result` | Final output dict | Successful completion |
| `error` | Error message | Exception or failure |

**Sources:** [src/reverse_api/cli.py:1099-1132]()

### MessageStore API

Based on usage in [cli.py:1077-1133]():

```python
store = MessageStore(run_id)
messages = store.load()  # Returns list[dict]
```

The `load()` method reads and parses the JSONL file, returning messages in chronological order.

**Sources:** [src/reverse_api/cli.py:1081-1082]()

### Messages Command Implementation

The `/messages <run_id>` command displays a chronological log with type-specific formatting:

```mermaid
graph TB
    Input["/messages abc123"]
    Parse["Extract run_id"]
    Load["MessageStore(run_id).load()"]
    Check{"messages empty?"}
    Error["Print error"]
    Display["For each message:<br/>Format by type"]
    
    Input --> Parse
    Parse --> Load
    Load --> Check
    Check -->|Yes| Error
    Check -->|No| Display
    
    Display --> Prompt["'prompt': Show first 200 chars"]
    Display --> ToolStart["'tool_start': Show tool name"]
    Display --> ToolResult["'tool_result': Show ok/error"]
    Display --> Thinking["'thinking': Show first 100 chars"]
    Display --> Result["'result': Show script path"]
    Display --> ErrorMsg["'error': Show error text"]
```

**Formatting Rules:**
- **Timestamps** - Truncated to `YYYY-MM-DD HH:MM:SS` (first 19 chars)
- **Long content** - Truncated with `...` suffix
- **Tool results** - Color-coded: green for success, red for errors
- **Indentation** - Used to show hierarchy (tool result indented under tool start)

**Sources:** [src/reverse_api/cli.py:1077-1133]()

---

## File System Organization

### Directory Structure

```mermaid
graph TB
    Home["~/.reverse-api/"]
    
    Config["config.json<br/>Settings"]
    History["history.json<br/>Run metadata"]
    
    Runs["runs/"]
    HAR["har/{run_id}/<br/>recording.har<br/>actions.json"]
    Scripts["scripts/{run_id}/<br/>client.py<br/>requirements.txt"]
    Docs["docs/{run_id}/<br/>openapi.yaml"]
    Messages["messages/{run_id}.jsonl<br/>Message logs"]
    
    Home --> Config
    Home --> History
    Home --> Runs
    
    Runs --> HAR
    Runs --> Scripts
    Runs --> Docs
    Runs --> Messages
```

**Path Functions:**

| Utility | Returns | Defined At |
|---------|---------|-----------|
| `get_app_dir()` | `~/.reverse-api/` | [utils.py:392-396]() |
| `get_config_path()` | `~/.reverse-api/config.json` | [utils.py:399-401]() |
| `get_history_path()` | `~/.reverse-api/history.json` | [utils.py:404-406]() |
| `get_har_dir(run_id, output_dir)` | `{base}/runs/har/{run_id}/` | [utils.py:416-457]() |
| `get_scripts_dir(run_id, output_dir)` | `{base}/runs/scripts/{run_id}/` | [utils.py:466-507]() |
| `get_docs_dir(run_id, output_dir)` | `{base}/runs/docs/{run_id}/` | [utils.py:510-551]() |
| `get_messages_path(run_id, output_dir)` | `{base}/runs/messages/{run_id}.jsonl` | [utils.py:554-559]() |

The `{base}` directory is determined by:
1. Custom `output_dir` parameter if provided
2. `config.json` `output_dir` setting if configured
3. Default `~/.reverse-api/runs/` otherwise

**Sources:** [src/reverse_api/utils.py:387-579]()

---

## CLI Integration and Autocomplete

### Run ID Autocomplete

The CLI provides intelligent autocomplete for run IDs in two contexts:

1. **Engineer mode input** - Autocompletes bare run IDs and `@id <run_id>` syntax
2. **`/messages` command** - Autocompletes run IDs after `/messages `

```mermaid
graph TB
    Completer["EnhancedCompleter<br/>cli.py:86-183"]
    GetRunIDs["_get_run_ids()<br/>session_manager.get_history(limit=50)"]
    GetMeta["_get_run_meta(run_id)<br/>Returns timestamp + prompt"]
    
    Input["User types in REPL"]
    
    Input -->|"Starts with /messages "| Completer
    Input -->|"Engineer mode, no @"| Completer
    Input -->|"@id prefix"| Completer
    
    Completer --> GetRunIDs
    Completer --> GetMeta
    
    GetRunIDs --> Display["Show matching run IDs<br/>with metadata"]
    GetMeta --> Display
```

The autocomplete displays metadata in format: `[YYYY-MM-DD HH:MM] prompt_snippet`

**Implementation:**
- [cli.py:86-183]() - `EnhancedCompleter` class
- [cli.py:165-171]() - Fetches run IDs from history
- [cli.py:173-183]() - Formats metadata for display

**Sources:** [src/reverse_api/cli.py:86-183]()

### Context Switching in Engineer Mode

Engineer mode supports multiple syntax patterns for working with runs:

| Input Pattern | Behavior | Parser Logic |
|---------------|----------|--------------|
| `@id abc123` | Switch context to run | [utils.py:305-320]() |
| `@id abc123 improve error handling` | Engineer with instructions | [utils.py:305-320]() |
| `@id abc123 --fresh new analysis` | Start fresh (ignore existing scripts) | [utils.py:305-320]() |
| `@id abc123 @docs` | Generate OpenAPI docs | [utils.py:305-320]() |
| `abc123` | Switch context (bare run ID) | [cli.py:476-482]() |
| `improve error handling` | Engineer on latest run | [utils.py:322-339]() |
| `@docs` | Generate docs for latest run | [utils.py:280-298]() |

The parser in [utils.py:252-339]() (`parse_engineer_prompt()`) resolves:
- Explicit `@id` tags to specified run
- Bare run IDs if they exist in history
- Bare prompts to latest run from `session_manager.get_history(limit=1)`

**Sources:** [src/reverse_api/utils.py:252-339](), [src/reverse_api/cli.py:419-491]()

---

## Data Flow: Complete Run Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Utils
    participant SM as SessionManager
    participant Mode
    participant MS as MessageStore
    participant FS as File System
    
    User->>CLI: Enter prompt
    CLI->>Utils: generate_run_id()
    Utils-->>CLI: run_id
    
    CLI->>Utils: get_timestamp()
    Utils-->>CLI: timestamp
    
    CLI->>SM: add_run(run_id, prompt, timestamp, mode, ...)
    SM->>FS: Write to history.json
    
    CLI->>Mode: Execute (Manual/Agent/Engineer/Auto)
    
    rect rgb(240, 240, 240)
        Note over Mode,MS: During Execution
        Mode->>MS: Log prompt
        Mode->>MS: Log tool_start
        Mode->>MS: Log tool_result
        Mode->>MS: Log thinking
        MS->>FS: Append to {run_id}.jsonl
    end
    
    Mode-->>CLI: result {usage, script_path}
    
    CLI->>SM: update_run(run_id, usage={...}, paths={...})
    SM->>FS: Update history.json
    
    rect rgb(240, 240, 240)
        Note over User,FS: Later Retrieval
        User->>CLI: /history
        CLI->>SM: get_history(limit=15)
        SM->>FS: Read history.json
        SM-->>CLI: Recent runs
        CLI-->>User: Display menu
        
        User->>CLI: /messages abc123
        CLI->>MS: MessageStore(abc123).load()
        MS->>FS: Read abc123.jsonl
        MS-->>CLI: Message list
        CLI-->>User: Formatted log
    end
```

**Sources:** [src/reverse_api/cli.py:354-526](), [src/reverse_api/cli.py:1157-1227](), [src/reverse_api/cli.py:835-901](), [src/reverse_api/cli.py:1077-1133]()

---

## Integration with Other Systems

### Engineer Mode Resume

When re-engineering an existing run, the system retrieves the HAR path and original prompt from history:

```mermaid
graph LR
    Input["@id abc123 new prompt"]
    GetRun["session_manager.get_run('abc123')"]
    Paths["Extract paths.har_dir"]
    HARPath["har_dir / 'recording.har'"]
    Engineer["run_reverse_engineering(...)"]
    
    Input --> GetRun
    GetRun --> Paths
    Paths --> HARPath
    HARPath --> Engineer
```

This is implemented in [cli.py:1573-1591](), which:
1. Calls `session_manager.get_run(run_id)`
2. Extracts `paths.har_dir` from the record
3. Constructs HAR path: `har_dir / "recording.har"`
4. Falls back to `get_har_dir(run_id, output_dir)` if not in history

**Sources:** [src/reverse_api/cli.py:1573-1591]()

### Cost Tracking

Session records include token usage and estimated costs from the pricing system (see [Pricing System](#7.3)). The structure in history.json:

```json
"usage": {
  "input_tokens": 15234,
  "output_tokens": 3421,
  "estimated_cost_usd": 0.0543
}
```

The `/history` command displays costs in a formatted table column: `$0.054` or `-` for zero-cost runs.

**Sources:** [src/reverse_api/cli.py:844-846](), [src/reverse_api/cli.py:885-890]()

### Mode Tracking

The `mode` field in history.json enables filtering and analytics:

- `"manual"` - User-driven browser with optional reverse engineering
- `"agent"` - AI agent browser automation
- `"engineer"` - Reprocessing existing HAR files
- `"collector"` - Web data extraction
- `"auto"` - MCP-based browser + real-time RE

This is set during `add_run()` in each mode's entry point:
- Manual: [cli.py:1195]()
- Agent: [cli.py:1282]()
- Engineer: Not tracked (reuses existing records)
- Collector: [cli.py:1384]()
- Auto: [cli.py:1444]()

**Sources:** [src/reverse_api/cli.py:1189-1446]()

---

## Summary Table: Session Management Components

| Component | File | Purpose | Storage Location |
|-----------|------|---------|------------------|
| **Run ID Generator** | `utils.py:382-384` | Generate unique 12-char hex IDs | N/A (ephemeral) |
| **SessionManager** | `session.py` | CRUD operations on run metadata | `~/.reverse-api/history.json` |
| **MessageStore** | `messages.py` | Per-run message logging | `~/.reverse-api/runs/messages/{run_id}.jsonl` |
| **Path Utilities** | `utils.py:387-579` | Filesystem path resolution | N/A (pure functions) |
| **CLI Commands** | `cli.py:835-901, 1077-1133` | `/history` and `/messages` UI | N/A (reads from storage) |
| **Autocomplete** | `cli.py:86-183` | Run ID suggestions | N/A (reads from SessionManager) |

**Sources:** [src/reverse_api/cli.py:1-1720](), [src/reverse_api/utils.py:1-579]()

---

# Page: Pricing System

# Pricing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



The Pricing System provides cost estimation and token tracking for LLM usage across all operational modes. It implements a 3-tier fallback mechanism to ensure cost calculation always succeeds, even for models not in the built-in database. For information about session history and cost aggregation, see [Session Management](#7.2). For UI components that display cost information, see [User Interface Components](#7.5).

**Sources:** [README.md:86-103](), [src/reverse_api/pricing.py:1-245]()

---

## Architecture Overview

The pricing system uses a prioritized fallback chain to lookup model pricing information:

**3-Tier Fallback System**

```mermaid
graph TB
    Input["calculate_cost()<br/>model_id + token counts"]
    
    Tier1["Tier 1: Local Pricing<br/>MODEL_PRICING dict"]
    Tier2["Tier 2: LiteLLM Pricing<br/>_get_pricing_from_litellm()"]
    Tier3["Tier 3: Default Fallback<br/>claude-sonnet-4-5 pricing"]
    
    Output["Cost in USD<br/>Sum of all token types"]
    
    Input --> Tier1
    Tier1 -->|"Found"| Output
    Tier1 -->|"Not found"| Tier2
    Tier2 -->|"Found"| Output
    Tier2 -->|"Not found or not installed"| Tier3
    Tier3 --> Output
    
    LocalDB[("Local Database<br/>14 models<br/>Claude, Gemini")]
    LiteLLMDB[("LiteLLM Package<br/>100+ models<br/>OpenAI, Mistral, etc.")]
    
    Tier1 -.-> LocalDB
    Tier2 -.-> LiteLLMDB
```

This design guarantees that cost tracking never fails. If a model is unknown and LiteLLM is not installed, the system uses Claude Sonnet 4.5 pricing as a reasonable approximation.

**Sources:** [src/reverse_api/pricing.py:203-244](), [README.md:98-102]()

---

## Token Types and Pricing Structure

Each model has pricing for five token categories, priced per million tokens:

| Token Type | Description | Example Use Case |
|------------|-------------|------------------|
| `input` | Standard input tokens | User prompts, HAR file content |
| `output` | Standard output tokens | Generated code, documentation |
| `cache_creation` | Tokens written to prompt cache | First time sending large HAR file |
| `cache_read` | Tokens read from prompt cache | Subsequent requests with same HAR |
| `reasoning` | Extended thinking tokens | Claude thinking models, chain-of-thought |

**Pricing Structure**

```mermaid
graph LR
    Model["Model ID<br/>e.g., claude-sonnet-4-5"]
    
    Pricing["Pricing Dictionary"]
    
    Input["input: 3.00"]
    Output["output: 15.00"]
    CacheCreate["cache_creation: 3.75"]
    CacheRead["cache_read: 0.30"]
    Reasoning["reasoning: 15.00"]
    
    Model --> Pricing
    Pricing --> Input
    Pricing --> Output
    Pricing --> CacheCreate
    Pricing --> CacheRead
    Pricing --> Reasoning
```

All pricing values are in USD per million tokens. Cache creation costs 25% more than input to incentivize cache reuse, while cache reads are 90% cheaper.

**Sources:** [src/reverse_api/pricing.py:3-95]()

---

## Local Pricing Database

The `MODEL_PRICING` dictionary contains hardcoded pricing for commonly used models:

**Supported Models**

```mermaid
graph TB
    subgraph "Claude Models"
        Sonnet["claude-sonnet-4-5<br/>$3/$15 per M"]
        Opus["claude-opus-4-5<br/>$15/$25 per M"]
        Haiku["claude-haiku-4-5<br/>$1/$5 per M"]
    end
    
    subgraph "Gemini Models"
        Flash["gemini-3-flash<br/>$0.5/$3 per M"]
        Pro["gemini-3-pro<br/>$3/$12 per M"]
        ProLow["gemini-3-pro-low"]
        ProHigh["gemini-3-pro-high"]
    end
    
    subgraph "Thinking Variants"
        SonnetThink["claude-sonnet-4-5-thinking-*<br/>low/medium/high"]
        OpusThink["claude-opus-4-5-thinking-*<br/>low/medium/high"]
    end
    
    Database[("MODEL_PRICING<br/>14 model variants")]
    
    Sonnet --> Database
    Opus --> Database
    Haiku --> Database
    Flash --> Database
    Pro --> Database
    ProLow --> Database
    ProHigh --> Database
    SonnetThink --> Database
    OpusThink --> Database
```

Each entry follows this structure:

```python
"model-id": {
    "input": float,          # USD per million input tokens
    "output": float,         # USD per million output tokens
    "cache_creation": float, # USD per million cache write tokens
    "cache_read": float,     # USD per million cache read tokens
    "reasoning": float,      # USD per million reasoning tokens
}
```

**Sources:** [src/reverse_api/pricing.py:3-95]()

---

## LiteLLM Integration

When the `[pricing]` extra is installed, the system can query LiteLLM's database for 100+ additional models.

**LiteLLM Lookup Flow**

```mermaid
sequenceDiagram
    participant Caller as "calculate_cost()"
    participant Getter as "_get_pricing_from_litellm()"
    participant Import as "litellm.model_cost"
    participant Map as "_LITELLM_MODEL_MAP"
    
    Caller->>Getter: model_id="claude-sonnet-4-5"
    
    Getter->>Import: Import litellm
    
    alt LiteLLM not installed
        Import-->>Getter: ImportError
        Getter-->>Caller: None
    else LiteLLM installed
        Import-->>Getter: Success
        
        Getter->>Map: Get model name variations
        Map-->>Getter: ["claude-sonnet-4-5",<br/>"anthropic.claude-sonnet-4-5",<br/>"claude-3-5-sonnet-20241022"]
        
        loop For each variation
            Getter->>Import: Check model_cost[name]
            
            alt Found in database
                Import-->>Getter: LiteLLM pricing data
                Getter->>Getter: Convert per-token to per-million
                Getter-->>Caller: Pricing dict
            else Not found
                Import-->>Getter: KeyError
            end
        end
        
        alt No variation found
            Getter-->>Caller: None
        end
    end
```

**Model Name Mapping**

The `_LITELLM_MODEL_MAP` dictionary maps internal model IDs to LiteLLM's naming conventions:

```python
{
    "claude-sonnet-4-5": [
        "claude-sonnet-4-5",
        "anthropic.claude-sonnet-4-5",
        "claude-3-5-sonnet-20241022",
    ],
    "gemini-3-flash": [
        "gemini-3-flash",
        "google/gemini-3-flash",
        "gemini-flash",
    ],
}
```

This allows the system to find models even when provider naming differs from internal conventions.

**Sources:** [src/reverse_api/pricing.py:98-183]()

---

## Cost Calculation

The `calculate_cost()` function is the primary API for computing LLM costs.

**Function Signature**

```python
def calculate_cost(
    model_id: str | None = None,
    input_tokens: int = 0,
    output_tokens: int = 0,
    cache_creation_tokens: int = 0,
    cache_read_tokens: int = 0,
    reasoning_tokens: int = 0,
) -> float:
```

**Calculation Formula**

```
total_cost = (input_tokens / 1M × input_price)
           + (output_tokens / 1M × output_price)
           + (cache_creation_tokens / 1M × cache_creation_price)
           + (cache_read_tokens / 1M × cache_read_price)
           + (reasoning_tokens / 1M × reasoning_price)
```

**Example Calculation**

```python
# Model: claude-sonnet-4-5
# Input: 1,000,000 tokens @ $3.00/M = $3.00
# Output: 500,000 tokens @ $15.00/M = $7.50
# Cache read: 2,000,000 tokens @ $0.30/M = $0.60
# Total: $11.10

cost = calculate_cost(
    model_id="claude-sonnet-4-5",
    input_tokens=1_000_000,
    output_tokens=500_000,
    cache_read_tokens=2_000_000,
)
# Returns: 11.10
```

**Sources:** [src/reverse_api/pricing.py:203-244]()

---

## Integration with Engineers

The pricing system is integrated into all engineer classes through the `usage_metadata` field in `BaseEngineer`.

**Engineer Integration Architecture**

```mermaid
graph TB
    subgraph "BaseEngineer"
        UsageMeta["usage_metadata: dict[str, Any]"]
    end
    
    subgraph "Engineer Implementations"
        ClaudeEng["ClaudeEngineer<br/>analyze_and_generate()"]
        OpenCodeEng["OpenCodeEngineer<br/>analyze_and_generate()"]
        ClaudeAuto["ClaudeAutoEngineer<br/>analyze_and_generate()"]
        OpenCodeAuto["OpenCodeAutoEngineer<br/>analyze_and_generate()"]
    end
    
    subgraph "Pricing Module"
        CalcCost["calculate_cost()"]
        GetPricing["get_model_pricing()"]
    end
    
    UsageMeta --> ClaudeEng
    UsageMeta --> OpenCodeEng
    UsageMeta --> ClaudeAuto
    UsageMeta --> OpenCodeAuto
    
    ClaudeEng -.->|"Extract token counts"| CalcCost
    OpenCodeEng -.->|"Extract token counts"| CalcCost
    ClaudeAuto -.->|"Extract token counts"| CalcCost
    OpenCodeAuto -.->|"Extract token counts"| CalcCost
    
    CalcCost -.-> GetPricing
    
    CalcCost -->|"Total USD"| UsageMeta
```

Engineers extract token counts from SDK responses and call `calculate_cost()` to populate `usage_metadata` with cost information. This metadata is then:

1. Displayed in the terminal UI via [ClaudeUI](#7.5)
2. Stored in session history via [SessionManager](#7.2)
3. Aggregated across runs for the `/history` command

**Typical Usage Pattern**

```python
# In engineer implementation
usage = self.usage_metadata

# Extract token counts from SDK response
input_tokens = response.usage.input_tokens
output_tokens = response.usage.output_tokens
cache_creation = response.usage.cache_creation_input_tokens
cache_read = response.usage.cache_read_input_tokens

# Calculate cost
cost = calculate_cost(
    model_id=self.model,
    input_tokens=input_tokens,
    output_tokens=output_tokens,
    cache_creation_tokens=cache_creation,
    cache_read_tokens=cache_read,
)

# Store in metadata
usage["total_cost"] = cost
usage["input_tokens"] = input_tokens
usage["output_tokens"] = output_tokens
```

**Sources:** [src/reverse_api/base_engineer.py:44-46]()

---

## Installation and Configuration

**Basic Installation**

The basic installation includes pricing for common models only:

```bash
uv tool install reverse-api-engineer
```

This provides local pricing for 14 model variants (Claude and Gemini families).

**Extended Pricing Support**

Install with the `[pricing]` extra to enable LiteLLM integration:

```bash
# With uv
uv tool install 'reverse-api-engineer[pricing]'

# With pip
pip install 'reverse-api-engineer[pricing]'
```

This adds the `litellm` package as a dependency, enabling automatic pricing lookup for 100+ additional models including:
- OpenAI GPT models
- Mistral models
- DeepSeek models
- And many others

**Fallback Behavior**

| Scenario | Behavior |
|----------|----------|
| Model in `MODEL_PRICING` | Use local pricing (highest priority) |
| Model not local, LiteLLM installed | Query LiteLLM database |
| Model not local, LiteLLM not installed | Use `claude-sonnet-4-5` pricing |
| Unknown model, LiteLLM installed but not found | Use `claude-sonnet-4-5` pricing |

Cost tracking **always works** regardless of installation method or model availability.

**Sources:** [README.md:86-103](), [src/reverse_api/pricing.py:127-183]()

---

## Pricing Data Structure

**Complete Pricing Dictionary Example**

```python
MODEL_PRICING = {
    "claude-sonnet-4-5": {
        "input": 3.00,           # $3 per million input tokens
        "output": 15.00,         # $15 per million output tokens
        "cache_creation": 3.75,  # $3.75 per million cache writes
        "cache_read": 0.30,      # $0.30 per million cache reads
        "reasoning": 15.00,      # $15 per million reasoning tokens
    },
    # ... more models
}
```

**LiteLLM Conversion**

LiteLLM stores prices as cost-per-token (e.g., `3e-06` for $0.000003). The system converts these to per-million format:

```python
# LiteLLM format
litellm_pricing = {
    "input_cost_per_token": 3e-06,  # $0.000003 per token
}

# Converted to our format
pricing = {
    "input": 3e-06 * 1_000_000,  # = 3.00 (per million)
}
```

This normalization ensures consistent pricing representation regardless of source.

**Sources:** [src/reverse_api/pricing.py:164-176]()

---

## API Reference

### `get_model_pricing(model_id: str) -> dict[str, float] | None`

Lookup pricing dictionary for a model using the 2-tier fallback (local → LiteLLM).

**Parameters:**
- `model_id`: Model identifier (e.g., `"claude-sonnet-4-5"`)

**Returns:**
- Pricing dictionary with keys: `input`, `output`, `cache_creation`, `cache_read`, `reasoning`
- `None` if model not found in either source

**Example:**
```python
pricing = get_model_pricing("claude-sonnet-4-5")
# Returns: {"input": 3.00, "output": 15.00, ...}
```

**Sources:** [src/reverse_api/pricing.py:186-200]()

### `calculate_cost(...) -> float`

Calculate total cost for LLM usage with 3-tier fallback (local → LiteLLM → default).

**Parameters:**
- `model_id`: Model identifier (optional, defaults to `claude-sonnet-4-5`)
- `input_tokens`: Number of input tokens (default: 0)
- `output_tokens`: Number of output tokens (default: 0)
- `cache_creation_tokens`: Cache write tokens (default: 0)
- `cache_read_tokens`: Cache read tokens (default: 0)
- `reasoning_tokens`: Reasoning/thinking tokens (default: 0)

**Returns:**
- Total cost in USD

**Example:**
```python
cost = calculate_cost(
    model_id="claude-opus-4-5",
    input_tokens=100_000,
    output_tokens=50_000,
)
# Returns: 2.75  # (0.1M * $15) + (0.05M * $25)
```

**Sources:** [src/reverse_api/pricing.py:203-244]()

### `_get_pricing_from_litellm(model_id: str) -> dict[str, float] | None`

Internal function to query LiteLLM pricing database. Not intended for direct use.

**Behavior:**
- Returns `None` if LiteLLM not installed (silent failure)
- Tries multiple model name variations from `_LITELLM_MODEL_MAP`
- Converts LiteLLM's per-token pricing to per-million format
- Returns `None` if model not found in any variation

**Sources:** [src/reverse_api/pricing.py:127-183]()

---

# Page: File Synchronization

# File Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



## Purpose and Scope

The file synchronization system provides real-time mirroring of generated code and documentation from the engineer's working directory to a local directory in the user's current working directory. This enables users to see generated files appear and update instantly during AI-powered reverse engineering sessions, rather than waiting until the entire analysis completes.

This page documents the synchronization architecture, the `FileSyncWatcher` and `SyncHandler` classes, debouncing mechanisms, directory management, and integration with the engineer system. For information about how engineers coordinate file operations, see [BaseEngineer](#5.1). For UI feedback during synchronization, see [User Interface Components](#7.5).

## Architecture Overview

The synchronization system uses a watchdog-based observer pattern with debouncing to efficiently mirror file changes:

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>(base_engineer.py)"]
    FileSyncWatcher["FileSyncWatcher<br/>(sync.py:150-254)"]
    Observer["watchdog.Observer<br/>(external library)"]
    SyncHandler["SyncHandler<br/>(sync.py:33-148)"]
    ProcessThread["Background Thread<br/>_process_loop()"]
    
    subgraph "Source Directory"
        ScriptsDir["scripts_dir<br/>(~/.reverse_api/runs/{run_id}/scripts/)"]
        File1["api_client.py"]
        File2["README.md"]
        File3["package.json"]
    end
    
    subgraph "Destination Directory"
        LocalDir["local_scripts_dir<br/>(./scripts/{name}/)"]
        LocalFile1["api_client.py"]
        LocalFile2["README.md"]
        LocalFile3["package.json"]
    end
    
    subgraph "Event Queue"
        PendingEvents["pending_events<br/>{file_path: {time, is_delete}}"]
    end
    
    BaseEngineer -->|"start_sync()"| FileSyncWatcher
    FileSyncWatcher -->|creates| Observer
    FileSyncWatcher -->|creates| SyncHandler
    FileSyncWatcher -->|starts| ProcessThread
    
    Observer -->|watches| ScriptsDir
    Observer -->|"on_created()<br/>on_modified()<br/>on_deleted()"| SyncHandler
    
    SyncHandler -->|"_queue_sync()"| PendingEvents
    ProcessThread -->|"process_pending()<br/>(every 100ms)"| PendingEvents
    PendingEvents -->|"_sync_file()"| SyncHandler
    
    File1 -.->|"shutil.copy2()"| LocalFile1
    File2 -.->|"shutil.copy2()"| LocalFile2
    File3 -.->|"shutil.copy2()"| LocalFile3
    
    SyncHandler -->|"on_sync callback"| BaseEngineer
    SyncHandler -->|"on_error callback"| BaseEngineer
    BaseEngineer -->|"ui.sync_flash()"| ClaudeUI["ClaudeUI<br/>(terminal feedback)"]
```

**Sources:** [src/reverse_api/sync.py:1-279](), [src/reverse_api/base_engineer.py:54-104]()

## Core Components

### FileSyncWatcher Class

The `FileSyncWatcher` class orchestrates the entire synchronization process by managing the observer, handler, and processing thread:

| Component | Type | Purpose |
|-----------|------|---------|
| `source_dir` | Path | Directory to watch (engineer's scripts_dir) |
| `dest_dir` | Path | Local directory to mirror to |
| `observer` | Observer | watchdog.Observer instance |
| `handler` | SyncHandler | Event handler for file operations |
| `process_thread` | Thread | Background thread for debounced processing |
| `stop_event` | Event | Thread-safe stop signal |

**Key Methods:**

- **`start()`** [src/reverse_api/sync.py:182-192]() - Initializes the destination directory, starts the observer, and launches the background processing thread
- **`stop()`** [src/reverse_api/sync.py:194-210]() - Signals stop, processes remaining events, halts observer, and performs final sync
- **`get_status()`** [src/reverse_api/sync.py:239-253]() - Returns current sync state including active status, last sync time, and file count
- **`_process_loop()`** [src/reverse_api/sync.py:212-216]() - Background loop that checks pending events every 100ms
- **`_final_sync()`** [src/reverse_api/sync.py:218-237]() - Ensures all files are synchronized when stopping

**Sources:** [src/reverse_api/sync.py:150-254]()

### SyncHandler Class

The `SyncHandler` implements watchdog's `FileSystemEventHandler` to process file system events with debouncing:

```mermaid
graph LR
    FSEvent["File System Event"]
    OnCreated["on_created()"]
    OnModified["on_modified()"]
    OnDeleted["on_deleted()"]
    TempCheck["_is_temporary_file()"]
    QueueSync["_queue_sync()"]
    PendingEvents["pending_events dict"]
    ProcessPending["process_pending()"]
    SyncFile["_sync_file()"]
    
    FSEvent --> OnCreated
    FSEvent --> OnModified
    FSEvent --> OnDeleted
    
    OnCreated --> TempCheck
    OnModified --> TempCheck
    OnDeleted --> TempCheck
    
    TempCheck -->|not temp| QueueSync
    TempCheck -->|is temp| Skip["Skip (ignored)"]
    
    QueueSync --> PendingEvents
    PendingEvents --> ProcessPending
    ProcessPending -->|"debounce check<br/>(500ms default)"| SyncFile
    
    SyncFile --> Copy["shutil.copy2()"]
    SyncFile --> Delete["Path.unlink()"]
    SyncFile --> Callback["on_sync() / on_error()"]
```

**Event Filtering:**

The handler filters temporary files to avoid unnecessary synchronization [src/reverse_api/sync.py:53-72]():

```python
# Ignored patterns:
# - *.tmp, .tmp.*
# - __pycache__/
# - .*.swp (vim swap files)
# - ~* (editor backups)
```

**Sources:** [src/reverse_api/sync.py:33-148]()

## Debouncing Mechanism

The synchronization system implements event debouncing to handle rapid file changes efficiently. This prevents excessive copying when LLMs make multiple quick edits to the same file.

### Debouncing Flow

```mermaid
sequenceDiagram
    participant FS as File System
    participant Handler as SyncHandler
    participant Queue as pending_events
    participant Thread as Process Thread
    participant Dest as Destination
    
    Note over FS,Dest: File Modified Event
    FS->>Handler: on_modified(api_client.py)
    Handler->>Handler: _is_temporary_file() → False
    Handler->>Queue: _queue_sync(file, time=T0)
    
    Note over FS,Dest: Same File Modified Again (T0 + 100ms)
    FS->>Handler: on_modified(api_client.py)
    Handler->>Queue: _queue_sync(file, time=T1)
    Note over Queue: Overwrites previous entry
    
    Note over Thread: Background loop (100ms intervals)
    Thread->>Queue: process_pending()
    Thread->>Thread: Check if (current_time - T1) >= debounce_ms
    
    alt Debounce period not elapsed
        Thread->>Queue: Skip (wait longer)
    else Debounce period elapsed (500ms)
        Thread->>Handler: _sync_file(api_client.py)
        Handler->>Dest: shutil.copy2()
        Handler->>Handler: on_sync callback
        Thread->>Queue: Remove from pending_events
    end
```

**Configuration:**

The debounce period defaults to 500ms but can be configured via the `debounce_ms` parameter [src/reverse_api/sync.py:159]():

```python
FileSyncWatcher(
    source_dir=source_dir,
    dest_dir=dest_dir,
    debounce_ms=500  # milliseconds
)
```

**Sources:** [src/reverse_api/sync.py:89-114](), [src/reverse_api/sync.py:212-216]()

## Integration with BaseEngineer

The `BaseEngineer` class integrates file synchronization through three primary methods:

### start_sync()

Called at the beginning of the analysis session [src/reverse_api/base_engineer.py:54-88]():

```mermaid
graph TB
    StartSync["start_sync()"]
    CheckEnabled{"enable_sync?"}
    GenerateName["generate_folder_name(prompt, sdk)"]
    ChooseBase{"output_mode?"}
    GetAvailable["get_available_directory()"]
    CreateWatcher["FileSyncWatcher(...)"]
    StartWatcher["sync_watcher.start()"]
    UINotify["ui.sync_started()"]
    
    StartSync --> CheckEnabled
    CheckEnabled -->|false| Return["return early"]
    CheckEnabled -->|true| GenerateName
    GenerateName --> ChooseBase
    ChooseBase -->|"'docs'"| DocsPath["base_path = ./docs"]
    ChooseBase -->|"'client'"| ScriptsPath["base_path = ./scripts"]
    DocsPath --> GetAvailable
    ScriptsPath --> GetAvailable
    GetAvailable --> CreateWatcher
    CreateWatcher --> StartWatcher
    StartWatcher --> UINotify
```

**Callback Setup:**

The engineer provides callbacks for UI feedback [src/reverse_api/base_engineer.py:74-84]():

```python
def on_sync(message):
    self.ui.sync_flash(message)

def on_error(message):
    self.ui.sync_error(message)
```

**Sources:** [src/reverse_api/base_engineer.py:54-88]()

### stop_sync()

Called when analysis completes or fails [src/reverse_api/base_engineer.py:90-98]():

```python
def stop_sync(self):
    """Stop real-time file sync."""
    if self.sync_watcher:
        try:
            self.sync_watcher.stop()
        except Exception as e:
            self.ui.sync_error(f"Failed to stop sync watcher: {e}")
        finally:
            self.sync_watcher = None
```

The `stop()` call ensures:
1. Remaining debounced events are processed [src/reverse_api/sync.py:199-201]()
2. Observer and threads are gracefully shut down [src/reverse_api/sync.py:203-207]()
3. Final sync guarantees all files are copied [src/reverse_api/sync.py:210]()

**Sources:** [src/reverse_api/base_engineer.py:90-98](), [src/reverse_api/sync.py:194-210]()

### get_sync_status()

Provides real-time status information [src/reverse_api/base_engineer.py:100-104]():

```python
def get_sync_status(self) -> dict | None:
    """Get current sync status."""
    if self.sync_watcher:
        return self.sync_watcher.get_status()
    return None
```

**Status Dictionary Format:**

```python
{
    "active": bool,           # Whether observer is running
    "last_sync": str,         # "Xs ago" or "never"
    "file_count": int,        # Number of files synced
    "error": str | None       # Error message if observer stopped
}
```

**Sources:** [src/reverse_api/base_engineer.py:100-104](), [src/reverse_api/sync.py:239-253]()

## Directory Management

### get_available_directory()

This function prevents accidental overwriting of existing work by appending timestamps when necessary [src/reverse_api/sync.py:14-30]():

```mermaid
graph TB
    Start["get_available_directory(base_path, base_name)"]
    TargetDir["target_dir = base_path / base_name"]
    CheckExists{"target_dir.exists()?"}
    CheckEmpty{"is_dir() and empty?"}
    UseTarget["return target_dir"]
    GenTimestamp["timestamp = YYYYmmdd_HHMMSS"]
    AppendTimestamp["folder_name = base_name_timestamp"]
    NewDir["return base_path / folder_name"]
    
    Start --> TargetDir
    TargetDir --> CheckExists
    CheckExists -->|no| UseTarget
    CheckExists -->|yes| CheckEmpty
    CheckEmpty -->|yes| UseTarget
    CheckEmpty -->|no| GenTimestamp
    GenTimestamp --> AppendTimestamp
    AppendTimestamp --> NewDir
```

**Example Behavior:**

| Scenario | Input | Output |
|----------|-------|--------|
| Directory doesn't exist | `./scripts/api_client` | `./scripts/api_client` |
| Directory exists but empty | `./scripts/api_client` | `./scripts/api_client` |
| Directory exists with files | `./scripts/api_client` | `./scripts/api_client_20250115_143022` |
| Multiple runs same prompt | `./scripts/api_client` | `./scripts/api_client_20250115_143045` |

**Sources:** [src/reverse_api/sync.py:14-30]()

### sync_directory_once()

For one-time synchronization without watching [src/reverse_api/sync.py:256-278]():

```python
def sync_directory_once(source_dir: Path, dest_dir: Path):
    """
    Perform a one-time sync of a directory.
    
    If dest_dir already exists and is not empty, finds an available
    directory with _iter{i} suffix instead of overwriting.
    """
    base_path = dest_dir.parent
    base_name = dest_dir.name
    
    final_dest_dir = get_available_directory(base_path, base_name)
    final_dest_dir.mkdir(parents=True, exist_ok=True)
    
    for item in source_dir.rglob("*"):
        if item.is_file():
            relative = item.relative_to(source_dir)
            dest = final_dest_dir / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, dest)
    
    return final_dest_dir
```

**Sources:** [src/reverse_api/sync.py:256-278]()

## Configuration and Usage

### Enabling Synchronization

Synchronization is controlled by the `enable_sync` parameter and the `real_time_sync` configuration setting:

**BaseEngineer Initialization** [src/reverse_api/base_engineer.py:25,47]():

```python
def __init__(
    self,
    # ... other parameters
    enable_sync: bool = False,
    # ...
):
    self.enable_sync = enable_sync
```

**CLI Integration:**

The CLI reads the `real_time_sync` setting from `config.json` and passes it to engineers. Users can enable/disable via the `/settings` command (see [Configuration Management](#7.1)).

### Directory Structure

```
Project Root
├── scripts/                      # Local sync destination (client mode)
│   └── {generated_name}/         # Auto-generated from prompt
│       ├── api_client.py
│       ├── README.md
│       └── package.json
│
├── docs/                         # Local sync destination (docs mode)
│   └── {generated_name}/
│       ├── openapi.json
│       └── README.md
│
└── ~/.reverse_api/runs/{run_id}/
    ├── scripts/                  # Source (client mode)
    │   └── ...
    └── docs/                     # Source (docs mode)
        └── ...
```

**Sources:** [src/reverse_api/base_engineer.py:38-42](), [src/reverse_api/base_engineer.py:59-69]()

## Error Handling

The synchronization system implements defensive error handling at multiple levels:

### File System Errors

Race conditions and file deletions are handled gracefully [src/reverse_api/sync.py:127-139]():

```python
# Check if source file exists before attempting to copy
if not source.exists():
    return

# Copy to destination
try:
    shutil.copy2(source, dest)
except FileNotFoundError:
    # File was deleted between existence check and copy
    return
```

### Observer Failures

Stop operations include timeout handling [src/reverse_api/sync.py:203-207]():

```python
self.observer.stop()
self.observer.join(timeout=2)  # Prevent indefinite blocking

if self.process_thread:
    self.process_thread.join(timeout=2)
```

### Callback Exceptions

Sync errors are caught and reported via the error callback [src/reverse_api/sync.py:110-113]():

```python
for file_path, is_delete in to_sync:
    try:
        self._sync_file(file_path, is_delete)
    except Exception as e:
        if self.on_error:
            self.on_error(f"Error syncing {Path(file_path).name}: {str(e)}")
```

**Sources:** [src/reverse_api/sync.py:108-147](), [src/reverse_api/sync.py:194-210](), [src/reverse_api/base_engineer.py:90-98]()

## Performance Characteristics

### Memory Footprint

The synchronization system maintains minimal memory overhead:

- **`pending_events`**: Dictionary with file paths as keys, typically 1-5 entries during active generation
- **Observer thread**: Single background thread from watchdog library
- **Process thread**: Single daemon thread running 100ms polling loop

### CPU Usage

- **Idle state**: Near-zero CPU (blocking wait on observer)
- **Active sync**: Brief spikes during `shutil.copy2()` operations
- **Debouncing**: Reduces CPU by coalescing rapid changes into single copy operation

### Disk I/O

- **Copy operation**: Uses `shutil.copy2()` which preserves metadata [src/reverse_api/sync.py:134]()
- **Final sync**: Iterates all files in source directory on stop [src/reverse_api/sync.py:223-237]()
- **Deduplication**: Modified time comparison prevents unnecessary copies [src/reverse_api/sync.py:230]()

**Sources:** [src/reverse_api/sync.py:1-279]()

## Thread Safety

The synchronization system uses thread-safe primitives:

| Component | Thread Safety Mechanism |
|-----------|------------------------|
| Observer | watchdog library handles internal synchronization |
| `stop_event` | `threading.Event` (thread-safe signaling) |
| `pending_events` | Modified only from observer thread, read from process thread |
| Callbacks | Executed from process thread, not observer thread |

**Note:** The `pending_events` dictionary is safe because dictionary operations in CPython are atomic for single key assignments [src/reverse_api/sync.py:91-94]().

**Sources:** [src/reverse_api/sync.py:179-192]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/reverse_api/action_recorder.py](src/reverse_api/action_recorder.py)
- [src/reverse_api/collector.py](src/reverse_api/collector.py)
- [src/reverse_api/collector_ui.py](src/reverse_api/collector_ui.py)
- [src/reverse_api/opencode_ui.py](src/reverse_api/opencode_ui.py)
- [src/reverse_api/playwright_codegen.py](src/reverse_api/playwright_codegen.py)
- [src/reverse_api/tui.py](src/reverse_api/tui.py)

</details>



## Purpose and Scope

This document covers the terminal user interface (TUI) components that provide real-time feedback during reverse engineering operations. The system uses Rich library-based UI classes that display tool execution, streaming responses, cost tracking, and session progress across different operational modes and SDK backends.

For information about the engineer classes that use these UI components, see [Engineering System](#5). For configuration of models and settings, see [Configuration Management](#7.1). For session history and run tracking, see [Session Management](#7.2).

---

## UI Component Architecture

The system implements three specialized UI classes, each tailored to a specific operational context. All UI components share a common theme and output formatting strategy but differ in their event handling and display patterns.

**UI Class Hierarchy and Usage Context**

```mermaid
graph TB
    subgraph "Terminal Output Layer"
        RichConsole["rich.console.Console"]
        RichLive["rich.live.Live"]
        RichText["rich.text.Text"]
    end
    
    subgraph "UI Component Classes"
        ClaudeUI["ClaudeUI<br/>tui.py:53-187"]
        OpenCodeUI["OpenCodeUI<br/>opencode_ui.py:18-350"]
        CollectorUI["CollectorUI<br/>collector_ui.py:10-107"]
    end
    
    subgraph "Engineer Implementations"
        ClaudeEngineer["ClaudeEngineer"]
        ClaudeAutoEngineer["ClaudeAutoEngineer"]
        OpenCodeEngineer["OpenCodeEngineer"]
        OpenCodeAutoEngineer["OpenCodeAutoEngineer"]
        Collector["Collector"]
    end
    
    subgraph "Shared Theme Config"
        ThemeConstants["THEME_PRIMARY = #ff5f50<br/>THEME_DIM = #555555<br/>TOOL_ICONS = {...}<br/>TOOL_COLORS = {...}"]
    end
    
    RichConsole --> ClaudeUI
    RichConsole --> OpenCodeUI
    RichConsole --> CollectorUI
    RichLive --> OpenCodeUI
    
    ThemeConstants -.-> ClaudeUI
    ThemeConstants -.-> OpenCodeUI
    ThemeConstants -.-> CollectorUI
    
    ClaudeUI --> ClaudeEngineer
    ClaudeUI --> ClaudeAutoEngineer
    OpenCodeUI --> OpenCodeEngineer
    OpenCodeUI --> OpenCodeAutoEngineer
    CollectorUI --> Collector
```

**Sources:** [src/reverse_api/tui.py:1-225](), [src/reverse_api/opencode_ui.py:1-350](), [src/reverse_api/collector_ui.py:1-107]()

---

## ClaudeUI: Primary Terminal Interface

`ClaudeUI` provides the core terminal interface for Claude SDK-based operations. It displays tool execution, thinking text, and session metadata with a minimalist aesthetic.

### Class Structure and State

```python
class ClaudeUI:
    def __init__(self, verbose: bool = True):
        self.console = Console()
        self.verbose = verbose
        self._tool_count = 0
        self._tools_used: list[str] = []
```

**Key Instance Variables:**
- `console`: Rich Console instance for output
- `verbose`: Controls display of thinking text and bash output
- `_tool_count`: Tracks total tool invocations
- `_tools_used`: List of tool names used during session

**Sources:** [src/reverse_api/tui.py:53-61]()

### Display Methods

The class provides methods for each phase of the reverse engineering workflow:

| Method | Purpose | Typical Usage Context |
|--------|---------|----------------------|
| `header()` | Display session header with run_id, model, prompt | Session initialization |
| `start_analysis()` | Show "decoding starting..." message | Before HAR analysis begins |
| `tool_start()` | Display tool name and input summary | Each tool invocation |
| `tool_result()` | Show completion status, bash output if applicable | After tool execution |
| `thinking()` | Display Claude's reasoning text | During response streaming |
| `success()` | Show completion with file paths | End of successful run |
| `error()` | Display error message with GitHub CTA | On failure |
| `sync_started()`, `sync_flash()`, `sync_error()` | File synchronization feedback | During real-time sync |

**Sources:** [src/reverse_api/tui.py:62-187]()

### Tool Display Strategy

**Tool Icon and Input Summarization**

```mermaid
graph LR
    ToolStart["tool_start(tool_name, tool_input)"]
    IconLookup["TOOL_ICONS[tool_name]<br/>rd/wr/ed/sh/gp/ws/wf"]
    Summarize["_summarize_input()<br/>Extract key params"]
    Format["Compact single-line:<br/>> {icon} {name:8} {summary}"]
    
    ToolStart --> IconLookup
    ToolStart --> Summarize
    IconLookup --> Format
    Summarize --> Format
    Format --> Console["console.print()"]
```

Tool input summarization logic [src/reverse_api/tui.py:144-174]():
- **Read**: Shows truncated file path
- **Write**: Shows `→` arrow with destination path
- **Edit**: Shows file path being modified
- **Bash**: Shows `$` prefix with command (max 60 chars)
- **Grep/Glob**: Shows search pattern in quotes
- **WebSearch**: Shows query (max 50 chars)
- **WebFetch**: Shows URL (max 60 chars)

**Sources:** [src/reverse_api/tui.py:81-108](), [src/reverse_api/tui.py:144-174]()

### Bash Output Handling

When `verbose=True` and a Bash tool completes, ClaudeUI displays command output with truncation:

```python
if tool_name == "Bash" and output and self.verbose:
    output_str = str(output).strip()
    if output_str:
        output_lines = output_str.split("\n")
        max_lines = 30
        for line in output_lines[:max_lines]:
            self.console.print(f"  [dim]│[/dim] [dim]{line}[/dim]")
        if len(output_lines) > max_lines:
            self.console.print(f"  [dim]│[/dim] [dim]... ({len(output_lines) - max_lines} more lines)[/dim]")
```

This provides immediate feedback when running tests or installation commands.

**Sources:** [src/reverse_api/tui.py:98-108]()

---

## OpenCodeUI: Streaming-Aware Interface

`OpenCodeUI` extends the UI pattern with live streaming display and OpenCode-specific event handling. Unlike ClaudeUI, it uses Rich's `Live` display for real-time updates during long-running operations.

### Streaming Display Architecture

**Live Display Update Mechanism**

```mermaid
sequenceDiagram
    participant Engineer as OpenCodeEngineer
    participant UI as OpenCodeUI
    participant Live as rich.live.Live
    participant Console as Console Output
    
    Engineer->>UI: start_streaming()
    UI->>Live: Live.start()
    Note over Live: Begins refresh loop<br/>10Hz update rate
    
    loop Tool Execution
        Engineer->>UI: tool_start(name, input)
        UI->>UI: _current_tool = name
        UI->>UI: _build_display()
        UI->>Live: update()
        Live->>Console: Render transient display
        
        Engineer->>UI: update_text(delta)
        UI->>UI: _current_text += delta
        UI->>Live: update()
    end
    
    Engineer->>UI: stop_streaming()
    UI->>Live: Live.stop()
```

**Sources:** [src/reverse_api/opencode_ui.py:69-106]()

### OpenCode-Specific Events

OpenCodeUI handles events unique to the OpenCode Server API:

| Method | Event Type | Data Displayed |
|--------|-----------|----------------|
| `health_check()` | Server connection | OpenCode version |
| `session_created()` | Session start | Session ID (truncated) |
| `model_info()` | Model selection | Provider/Model combination |
| `step_finish()` | Step completion | Token usage + cost per step |
| `session_summary()` | Session end | Total tokens, cache stats, total cost |
| `permission_requested()` | Permission check | Permission title |
| `permission_approved()` | Auto-approval | Permission type |
| `todo_updated()` | Task list change | Active/pending/done counts |
| `session_diff()` | File changes | Files modified, additions/deletions |
| `session_retry()` | Retry attempt | Attempt number + reason |

**Sources:** [src/reverse_api/opencode_ui.py:56-307]()

### Step-Level Cost Tracking

OpenCodeUI displays cost information after each "step" (request/response cycle):

```python
def step_finish(self, cost: float, tokens: dict[str, Any]) -> None:
    input_tokens = tokens.get("input", 0)
    output_tokens = tokens.get("output", 0)
    reasoning_tokens = tokens.get("reasoning", 0)
    cache_read = cache.get("read", 0)
    cache_write = cache.get("write", 0)
    
    # Format as: 1,234in/567out/890rsn/100cr/50cw
    token_summary = "/".join(token_parts)
    
    if cost > 0.001:
        self.console.print(f"  [dim]step: {token_summary} ${cost:.4f}[/dim]")
```

This provides granular cost visibility during long-running sessions.

**Sources:** [src/reverse_api/opencode_ui.py:135-161]()

---

## CollectorUI: Data Collection Interface

`CollectorUI` is a specialized, simplified UI for the Collector mode. It emphasizes item collection progress over tool execution details.

### Simplified Event Model

CollectorUI tracks:
- Session header with collector-specific branding (gold color `#ffd700`)
- Collection strategy planning phase
- Individual item saves with preview
- Tool execution (simplified, fewer details than ClaudeUI)
- Usage summary (tokens + cost)

**Key Distinguishing Feature:** The `item_saved()` method provides immediate feedback when the agent writes to `items.jsonl`:

```python
def item_saved(self, preview: str) -> None:
    self._items_collected += 1
    display_preview = preview[:50] + "..." if len(preview) > 50 else preview
    self.console.print(f"  [dim]>[/dim] ++ [white]item_saved[/white]   [dim]{display_preview}[/dim]")
```

This is triggered by detecting `Write` tool calls to `items.jsonl` [src/reverse_api/collector.py:156-161]().

**Sources:** [src/reverse_api/collector_ui.py:10-107](), [src/reverse_api/collector.py:156-161]()

---

## Theme System and Visual Design

All UI components share a consistent minimalist theme with coral red as the primary accent color.

### Theme Constants

**Color Palette** [src/reverse_api/tui.py:6-21]():

| Constant | Hex Value | Usage |
|----------|-----------|-------|
| `THEME_PRIMARY` | `#ff5f50` | Headers, key information, branding |
| `THEME_SECONDARY` | `white` | Primary text content |
| `THEME_DIM` | `#555555` | Secondary information, metadata |
| `THEME_SUCCESS` | `#ff5f50` | Success messages (same as primary) |
| `THEME_ERROR` | `bold white on #ff5f50` | Error states |

**Mode-Specific Colors** [src/reverse_api/tui.py:16-21]():
```python
MODE_COLORS = {
    "manual": "#ff5f50",    # Coral Red
    "engineer": "#5f9fff",  # Blue
    "agent": "#50ff9f",     # Green/Cyan
    "collector": "#ffd700", # Gold
}
```

**Tool Icons** [src/reverse_api/tui.py:24-37]():
```python
TOOL_ICONS = {
    "Read": "rd",
    "Write": "wr",
    "Edit": "ed",
    "Bash": "sh",
    "Glob": "ls",
    "Grep": "gp",
    "WebSearch": "ws",
    "WebFetch": "wf",
    "Task": "tk",
    "AskUserQuestion": "??",
    "default": "> ",
}
```

All tool colors use `THEME_DIM` for consistency [src/reverse_api/tui.py:40-50]().

**Sources:** [src/reverse_api/tui.py:6-50]()

### Banner and Footer Utilities

**`display_banner()`** [src/reverse_api/tui.py:198-208]():
```
  reverse-api
  ━━
  sdk <sdk> | model <model>
  
  AI agents for API reverse engineering.
```

**`display_footer()`** [src/reverse_api/tui.py:210-224]():
```
 v0.3.2  14:32  VIA CLI
```

These are displayed by the CLI REPL loop before entering interactive mode.

**Sources:** [src/reverse_api/tui.py:198-224]()

---

## Integration with Engineer Classes

Each engineer class creates its UI instance during initialization and uses it throughout the session lifecycle.

**UI Instantiation and Lifecycle**

```mermaid
graph TB
    subgraph "Engineer Initialization"
        ClaudeEng["ClaudeEngineer.__init__()"]
        OpenCodeEng["OpenCodeEngineer.__init__()"]
        CollectorCls["Collector.__init__()"]
    end
    
    subgraph "UI Creation"
        CreateClaudeUI["self.ui = ClaudeUI(verbose=True)"]
        CreateOpenCodeUI["self.ui = OpenCodeUI(console, verbose)"]
        CreateCollectorUI["self.ui = CollectorUI()"]
    end
    
    subgraph "Session Flow"
        Header["ui.header(run_id, prompt, model)"]
        StartAnalysis["ui.start_analysis()"]
        ToolExecution["ui.tool_start() / tool_result()"]
        Thinking["ui.thinking(text)"]
        Success["ui.success(script_path, local_path)"]
    end
    
    ClaudeEng --> CreateClaudeUI
    OpenCodeEng --> CreateOpenCodeUI
    CollectorCls --> CreateCollectorUI
    
    CreateClaudeUI --> Header
    CreateOpenCodeUI --> Header
    CreateCollectorUI --> Header
    
    Header --> StartAnalysis
    StartAnalysis --> ToolExecution
    ToolExecution --> Thinking
    Thinking --> Success
```

**Sources:** Multiple files referenced below

### ClaudeEngineer UI Integration

ClaudeEngineer uses the UI throughout its message processing loop:

1. **Initialization**: Creates `ClaudeUI` instance
2. **Header**: Displays session info with `ui.header(run_id, prompt, model)`
3. **Analysis**: Calls `ui.start_analysis()` before sending query
4. **Tool Events**: Monitors `ToolUseBlock` and `ToolResultBlock` to call `ui.tool_start()` and `ui.tool_result()`
5. **Thinking**: Displays `TextBlock` content via `ui.thinking()`
6. **Sync**: Calls `ui.sync_started()`, `ui.sync_flash()`, `ui.sync_error()` during file sync
7. **Completion**: Shows `ui.success()` with internal and synced paths

The engineer intercepts the Claude SDK's message stream and translates events into UI calls.

**Sources:** Referenced in engineering system pages [#5.2]()

### OpenCodeEngineer UI Integration

OpenCodeEngineer uses streaming mode and handles more event types:

1. **Initialization**: Creates `OpenCodeUI(console, verbose)`
2. **Health Check**: Displays server info with `ui.health_check()`
3. **Session Creation**: Shows session ID with `ui.session_created()`
4. **Streaming**: Calls `ui.start_streaming()` before event loop
5. **Event Processing**: Maps OpenCode SSE events to UI methods:
   - `text_delta` → `ui.update_text(delta=delta)`
   - `tool_start` → `ui.tool_start(name, input)`
   - `tool_complete` → `ui.tool_result(name, is_error)`
   - `step_finish` → `ui.step_finish(cost, tokens)`
   - `todos_updated` → `ui.todo_updated(todos)`
   - `permission_requested` → `ui.permission_requested()`
6. **Stop Streaming**: Calls `ui.stop_streaming()` after session completes
7. **Summary**: Displays `ui.session_summary()` with total usage

**Sources:** Referenced in engineering system pages [#5.3]()

### Collector UI Integration

Collector uses a simpler UI flow focused on data collection:

1. **Initialization**: Creates `CollectorUI()`
2. **Header**: Displays collector-specific branding
3. **Start**: Calls `ui.start_collecting()`
4. **Tool Monitoring**: Detects `Write` tool calls to `items.jsonl` and calls `ui.item_saved()`
5. **Completion**: Shows `ui.collection_complete()` with item count
6. **Usage**: Displays `ui.usage_summary()` with tokens and cost

**Sources:** [src/reverse_api/collector.py:56-265]()

---

## Error Display and GitHub CTA

All UI classes include an `error()` method that displays errors with a consistent call-to-action:

```python
ERROR_CTA = "If an unexpected error occurred, please create an issue at https://github.com/kalil0321/reverse-api-engineer/issues/new"

def error(self, message: str) -> None:
    self.console.print()
    self.console.print(f" [dim]![/dim] [red]error:[/red] {message}")
    self.console.print(f" [dim]{ERROR_CTA}[/dim]")
```

OpenCodeUI additionally handles Rich-formatted error messages that may already contain markup [src/reverse_api/opencode_ui.py:218-224]().

**Sources:** [src/reverse_api/tui.py:13](), [src/reverse_api/tui.py:138-143](), [src/reverse_api/opencode_ui.py:215-225](), [src/reverse_api/collector_ui.py:86-91]()

---

## Model Selection UI

The `get_model_choices()` function [src/reverse_api/tui.py:189-195]() provides questionary-compatible model options:

```python
def get_model_choices() -> list[dict]:
    return [
        {"name": "Sonnet 4.5 [Balanced]", "value": "claude-sonnet-4-5"},
        {"name": "Opus 4.5 [Power]", "value": "claude-opus-4-5"},
        {"name": "Haiku 4.5 [Speed]", "value": "claude-haiku-4-5"},
    ]
```

This is used by the CLI's model selection prompt when the user hasn't configured a default model.

**Sources:** [src/reverse_api/tui.py:189-195]()

---

## Summary

The UI component system provides:

1. **Three specialized UI classes** for different operational contexts
2. **Consistent theming** with coral red accent and minimalist design
3. **Real-time feedback** via streaming displays and tool execution tracking
4. **Cost transparency** with step-level and session-level token/cost reporting
5. **Integration hooks** for engineer classes to translate SDK/API events into user-facing output

The architecture separates presentation logic from business logic, allowing engineers to focus on SDK interaction while UI components handle terminal rendering. The shared theme constants ensure visual consistency across all modes.

**Sources:** [src/reverse_api/tui.py:1-225](), [src/reverse_api/opencode_ui.py:1-350](), [src/reverse_api/collector_ui.py:1-107]()

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/reverse_api/action_recorder.py](src/reverse_api/action_recorder.py)
- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/collector.py](src/reverse_api/collector.py)
- [src/reverse_api/collector_ui.py](src/reverse_api/collector_ui.py)
- [src/reverse_api/playwright_codegen.py](src/reverse_api/playwright_codegen.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



This document describes the various output types generated by reverse-api-engineer and the mechanisms used to create, organize, and deliver them. The system produces four distinct output categories: API client code, OpenAPI specifications, Playwright automation scripts, and structured data collections. Each output type has specific file formats, directory structures, and generation pipelines.

For detailed information about specific output types, see:
- [API Client Generation](#8.1) - Python, JavaScript, and TypeScript API clients
- [OpenAPI Documentation](#8.2) - OpenAPI 3.0 specification generation
- [Playwright Script Generation](#8.3) - Browser automation script generation
- [Data Collection Output](#8.4) - JSON/CSV data export

---

## Output Types Overview

The system generates four distinct output categories, each with different file structures and use cases:

```mermaid
graph TB
    subgraph "Input Sources"
        HAR["HAR File<br/>recording.har"]
        Actions["Action Log<br/>actions.json"]
        WebData["Web Scraping<br/>WebFetch/WebSearch"]
    end
    
    subgraph "Output Categories"
        APIClient["API Client Code<br/>api_client.{py,js,ts}"]
        OpenAPI["OpenAPI Spec<br/>openapi.json"]
        Playwright["Playwright Script<br/>automation.py"]
        DataExport["Data Collection<br/>data.json + data.csv"]
    end
    
    subgraph "Output Locations"
        PermanentScripts["~/.reverse-api/runs/scripts/{run_id}/"]
        PermanentDocs["~/.reverse-api/runs/docs/{run_id}/"]
        PermanentCollected["~/.reverse-api/runs/collected/{folder_name}/"]
        
        LocalScripts["./scripts/{descriptive_name}/"]
        LocalDocs["./docs/{descriptive_name}/"]
        LocalCollected["./collected/{folder_name}/"]
    end
    
    HAR --> APIClient
    HAR --> OpenAPI
    Actions --> Playwright
    WebData --> DataExport
    
    APIClient --> PermanentScripts
    APIClient --> LocalScripts
    
    OpenAPI --> PermanentDocs
    OpenAPI --> LocalDocs
    
    Playwright --> PermanentScripts
    Playwright --> LocalScripts
    
    DataExport --> PermanentCollected
    DataExport --> LocalCollected
```

**Sources:** [README.md:143-203](), [base_engineer.py:38-43]()

### Output Type Mapping

| Output Type | Trigger | Primary Files | Directory Base |
|------------|---------|---------------|----------------|
| **API Client** | Manual/Agent/Engineer/Auto modes (default) | `api_client.{py,js,ts}`, `README.md` | `scripts/` |
| **OpenAPI Spec** | `@docs` tag in Engineer mode | `openapi.json`, `README.md`, `examples.md` | `docs/` |
| **Playwright Script** | `@codegen` tag in Manual/Agent mode | `automation.py` | `scripts/` |
| **Data Collection** | Collector mode | `data.json`, `data.csv`, `README.md` | `collected/` |

**Sources:** [README.md:206-240](), [base_engineer.py:29]()

---

## Directory Structure and Organization

The system maintains a dual-directory structure: permanent storage in `~/.reverse-api/runs/` and convenient local copies in the current working directory.

### Permanent Storage

All outputs are first written to permanent storage locations identified by `run_id`:

```
~/.reverse-api/
├── runs/
│   ├── scripts/
│   │   └── {run_id}/          # API clients and Playwright scripts
│   │       ├── api_client.py
│   │       ├── README.md
│   │       └── metadata.json
│   ├── docs/
│   │   └── {run_id}/          # OpenAPI documentation
│   │       ├── openapi.json
│   │       ├── README.md
│   │       └── examples.md
│   └── collected/
│       └── {folder_name}/     # Data collections
│           ├── data.json
│           ├── data.csv
│           ├── items.jsonl    # Raw incremental log
│           └── README.md
├── history.json               # Session metadata
└── config.json               # User configuration
```

**Sources:** [base_engineer.py:40-42](), [collector.py:73]()

### Local Copies

For convenience, outputs are also synced to descriptive directories in the current working directory:

```
./
├── scripts/
│   └── {descriptive_name}/    # Auto-generated from prompt
│       └── (same files as permanent storage)
├── docs/
│   └── {descriptive_name}/
│       └── (same files as permanent storage)
└── collected/
    └── {folder_name}/
        └── (same files as permanent storage)
```

The `{descriptive_name}` is generated from the user's prompt using [`generate_folder_name()`](). If a directory already exists and is non-empty, a timestamp suffix is appended to avoid overwriting.

**Sources:** [base_engineer.py:60-69](), [sync.py:14-30]()

---

## Output Mode Selection

The `output_mode` parameter determines which directory structure and file types to use:

### Mode Determination Flow

```mermaid
graph TB
    UserInput["User Input"]
    
    CheckTags{"Contains<br/>@docs tag?"}
    
    SetDocsMode["output_mode = 'docs'<br/>scripts_dir = get_docs_dir()"]
    SetClientMode["output_mode = 'client'<br/>scripts_dir = get_scripts_dir()"]
    
    DocsInstructions["_get_docs_instructions()<br/>OpenAPI spec generation"]
    ClientInstructions["_get_language_instructions()<br/>API client generation"]
    
    DocsOutput["docs/{name}/openapi.json"]
    ClientOutput["scripts/{name}/api_client.{ext}"]
    
    UserInput --> CheckTags
    CheckTags -->|Yes| SetDocsMode
    CheckTags -->|No| SetClientMode
    
    SetDocsMode --> DocsInstructions
    SetClientMode --> ClientInstructions
    
    DocsInstructions --> DocsOutput
    ClientInstructions --> ClientOutput
```

**Sources:** [base_engineer.py:38-42](), [base_engineer.py:304-424]()

### Mode-Specific Behavior

The `output_mode` affects:

1. **Directory Selection** - `docs/` vs `scripts/` base path ([base_engineer.py:38-42]())
2. **Filename Generation** - `openapi.json` vs `api_client.{ext}` ([base_engineer.py:114-118]())
3. **Prompt Instructions** - Documentation vs code generation ([base_engineer.py:252-303](), [base_engineer.py:129-251]())
4. **Validation** - OpenAPI schema validation vs code testing ([base_engineer.py:381-389]())

---

## Language Selection for API Clients

When generating API client code (`output_mode = "client"`), the `output_language` setting determines the programming language:

### Language Configuration

```mermaid
graph LR
    Config["config.json<br/>output_language"]
    
    Python["Python<br/>.py extension<br/>requests library"]
    JavaScript["JavaScript<br/>.js extension<br/>fetch/axios"]
    TypeScript["TypeScript<br/>.ts extension<br/>strict typing"]
    
    Config -->|"python"| Python
    Config -->|"javascript"| JavaScript
    Config -->|"typescript"| TypeScript
    
    Python --> PythonFiles["api_client.py<br/>README.md"]
    JavaScript --> JSFiles["api_client.js<br/>package.json<br/>README.md"]
    TypeScript --> TSFiles["api_client.ts<br/>package.json<br/>README.md"]
```

**Sources:** [base_engineer.py:50](), [base_engineer.py:106-127]()

### Language-Specific Output Components

| Language | File Extension | Dependencies | Runtime Command |
|----------|---------------|--------------|-----------------|
| Python | `.py` | `requests` | `python api_client.py` |
| JavaScript | `.js` | `fetch` (Node 18+) or `axios` | `node api_client.js` |
| TypeScript | `.ts` | `tsx`, `typescript`, `@types/node` | `npx tsx api_client.ts` |

**Sources:** [base_engineer.py:106-127]()

### Language-Specific Generation

The [`_get_language_instructions()`]() method in `BaseEngineer` generates language-specific prompts:

**Python Instructions** ([base_engineer.py:214-251]()):
- Use `requests` library by default
- Include type hints and docstrings
- Handle bot detection with optional Playwright fallback
- 5 test-and-fix attempts

**JavaScript Instructions** ([base_engineer.py:133-170]()):
- Use native `fetch` API (Node 18+)
- ESM modules with `import/export`
- JSDoc comments for type documentation
- Auto-generate `package.json` with `"type": "module"`

**TypeScript Instructions** ([base_engineer.py:172-212]()):
- Strict typing with interfaces
- ESM modules
- Auto-generate `package.json` with `tsx` as devDependency
- Uses `npx tsx` for zero-install execution

---

## File Generation Process

The file generation process varies by output type but follows a common pattern:

### API Client Generation Flow

```mermaid
sequenceDiagram
    participant Engineer as BaseEngineer
    participant LLM as Claude/OpenCode
    participant FS as File System
    participant Sync as FileSyncWatcher
    
    Engineer->>Engineer: start_sync()
    Engineer->>Sync: Start watching scripts_dir
    
    Engineer->>Engineer: _build_analysis_prompt()
    Note over Engineer: Includes language instructions<br/>and output directory
    
    Engineer->>LLM: Send HAR + prompt
    
    loop Tool Execution
        LLM->>Engineer: Write tool (create file)
        Engineer->>FS: Create file in scripts_dir
        FS->>Sync: File created event
        Sync->>FS: Copy to local directory
        Sync-->>Engineer: Sync notification
        Engineer->>LLM: Tool result
    end
    
    LLM->>Engineer: Final response
    Engineer->>Engineer: stop_sync()
    Sync->>FS: Final sync flush
```

**Sources:** [base_engineer.py:54-99](), [base_engineer.py:304-424]()

### Output Filename Determination

The [`_get_client_filename()`]() method determines the output filename:

```python
# From base_engineer.py:114-118
def _get_client_filename(self) -> str:
    """Return the output filename based on mode."""
    if self.output_mode == "docs":
        return "openapi.json"
    return f"api_client{self._get_output_extension()}"
```

Where [`_get_output_extension()`]() maps language to extension:

```python
# From base_engineer.py:106-112
def _get_output_extension(self) -> str:
    """Return file extension based on output language."""
    return {
        "python": ".py",
        "javascript": ".js",
        "typescript": ".ts",
    }.get(self.output_language, ".py")
```

**Sources:** [base_engineer.py:106-118]()

---

## Real-time Synchronization

The `FileSyncWatcher` class provides real-time mirroring of generated files from permanent storage to local directories.

### Synchronization Architecture

```mermaid
graph TB
    subgraph "Permanent Storage"
        SourceDir["~/.reverse-api/runs/scripts/{run_id}/"]
        FileCreated["File Created<br/>api_client.py"]
        FileModified["File Modified<br/>api_client.py"]
    end
    
    subgraph "FileSyncWatcher"
        Observer["watchdog.Observer<br/>Monitors source_dir"]
        Handler["SyncHandler<br/>Processes events"]
        Debounce["Debounce Queue<br/>500ms delay"]
    end
    
    subgraph "Local Directory"
        DestDir["./scripts/{name}/"]
        LocalFile["Synced File<br/>api_client.py"]
    end
    
    FileCreated --> Observer
    FileModified --> Observer
    Observer --> Handler
    Handler --> Debounce
    Debounce --> LocalFile
    LocalFile --> DestDir
```

**Sources:** [sync.py:150-254](), [base_engineer.py:54-88]()

### Synchronization Lifecycle

The synchronization process has three phases:

**1. Start Phase** ([base_engineer.py:54-88]()):
```python
def start_sync(self):
    # Generate descriptive folder name from prompt
    base_name = generate_folder_name(self.prompt, sdk=self.sdk)
    
    # Get available directory (avoids overwriting)
    local_dir = get_available_directory(base_path, base_name)
    
    # Create watcher with callbacks
    self.sync_watcher = FileSyncWatcher(
        source_dir=self.scripts_dir,
        dest_dir=local_dir,
        on_sync=on_sync,    # UI notification
        on_error=on_error,  # Error handling
        debounce_ms=500,
    )
    self.sync_watcher.start()
```

**2. Runtime Phase** ([sync.py:74-148]()):
- Watchdog observer monitors file events
- Events are queued with timestamps
- After 500ms debounce, files are copied
- UI receives `sync_flash()` notifications

**3. Stop Phase** ([sync.py:194-237]()):
- Observer stops watching
- Pending events are flushed
- Final sync ensures all files are copied
- Handles race conditions gracefully

### Synchronization Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Debouncing** | 500ms delay per file | Prevents excessive copying during rapid writes |
| **Temporary File Filtering** | Pattern matching | Ignores `.tmp`, `__pycache__`, `.swp` files |
| **Collision Avoidance** | Timestamp suffix | Prevents overwriting existing directories |
| **Final Sync** | `_final_sync()` method | Ensures no files are missed on shutdown |

**Sources:** [sync.py:33-148]()

### Configuration Control

Real-time sync can be enabled/disabled via the `real_time_sync` config setting:

```json
{
  "real_time_sync": true  // Default: enabled
}
```

When disabled, files are only copied once at the end of the session using [`sync_directory_once()`]().

**Sources:** [base_engineer.py:25](), [sync.py:256-278]()

---

## Playwright Script Generation

Playwright script generation follows a different pipeline that processes recorded browser actions rather than HAR files.

### Action Recording to Script Flow

```mermaid
graph TB
    subgraph "Action Recording"
        Browser["ManualBrowser<br/>User interaction"]
        Console["Console.log Interception<br/>__ACTION__ prefix"]
        Recorder["ActionRecorder<br/>actions.json"]
    end
    
    subgraph "Code Generation"
        Loader["ActionRecorder.load()"]
        Cleaner["_clean_actions()<br/>Deduplicate fills"]
        Generator["PlaywrightCodeGenerator"]
    end
    
    subgraph "Output"
        Script["automation.py<br/>Playwright script"]
    end
    
    Browser --> Console
    Console --> Recorder
    Recorder --> Loader
    Loader --> Cleaner
    Cleaner --> Generator
    Generator --> Script
```

**Sources:** [playwright_codegen.py:9-131](), [action_recorder.py:21-50]()

### Generated Script Structure

The `PlaywrightCodeGenerator` class produces scripts with this structure:

1. **Imports and Constants** ([playwright_codegen.py:50-69]()):
   - Playwright sync API import
   - Stealth Chrome arguments for bot detection avoidance

2. **Browser Launch** ([playwright_codegen.py:71-82]()):
   - Chromium with stealth settings
   - Custom user agent
   - Automation flags disabled

3. **Recorded Actions** ([playwright_codegen.py:93-114]()):
   - Click actions: `page.click(selector)`
   - Fill actions: `page.fill(selector, value)`
   - Press actions: `page.press(selector, key)`
   - Navigate actions: `page.goto(url)`
   - 1-second delays between actions

4. **Cleanup** ([playwright_codegen.py:116-128]()):
   - 2-second final wait
   - Context and browser close

**Sources:** [playwright_codegen.py:48-131]()

### Action Cleaning Logic

The [`_clean_actions()`]() method optimizes the action sequence:

```python
# From playwright_codegen.py:16-38
def _clean_actions(self, actions):
    """Clean up actions (deduplicate fills, remove redundant events)."""
    cleaned = []
    
    for i, action in enumerate(actions):
        # For 'fill' actions on the same selector, only keep the last one
        if action.type == "fill":
            # Look ahead to see if there's another fill for this selector
            is_last_fill = True
            for next_action in actions[i + 1:]:
                if next_action.type == "fill" and next_action.selector == action.selector:
                    is_last_fill = False
                    break
                if next_action.type != "fill":
                    break
            
            if is_last_fill:
                cleaned.append(action)
        else:
            cleaned.append(action)
```

This ensures that if a user types multiple times in the same field, only the final value is recorded.

**Sources:** [playwright_codegen.py:16-38]()

---

## Data Collection Output

Collector mode generates structured data exports with multiple formats:

### Collection Output Pipeline

```mermaid
graph TB
    subgraph "Data Capture"
        Agent["Collector Agent<br/>WebFetch/WebSearch"]
        JSONL["items.jsonl<br/>Incremental append"]
    end
    
    subgraph "Post-Processing"
        Parser["JSON Lines Parser"]
        Deduplicator["Item Validation"]
        SourceTracker["Source URL Extraction"]
    end
    
    subgraph "Export Formats"
        JSON["data.json<br/>Full array"]
        CSV["data.csv<br/>Auto-flattened schema"]
        README["README.md<br/>Metadata + schema"]
    end
    
    Agent --> JSONL
    JSONL --> Parser
    Parser --> Deduplicator
    Deduplicator --> SourceTracker
    
    SourceTracker --> JSON
    SourceTracker --> CSV
    SourceTracker --> README
```

**Sources:** [collector.py:188-265]()

### Incremental JSONL Format

During collection, items are written incrementally to `items.jsonl`:

```jsonl
{"name": "React", "website": "https://react.dev", "description": "...", "source_url": "..."}
{"name": "Vue", "website": "https://vuejs.org", "description": "...", "source_url": "..."}
{"name": "Angular", "website": "https://angular.io", "description": "...", "source_url": "..."}
```

This format allows:
- Real-time monitoring of collection progress ([collector.py:156-161]())
- Crash recovery (partial data preserved)
- Memory efficiency (no accumulation required)

**Sources:** [collector.py:75](), [collector.py:99-115]()

### CSV Export Logic

The [`_export_csv()`]() method auto-generates columns from all unique keys:

```python
# From collector.py:267-286
def _export_csv(self, csv_path: Path, items: list[dict[str, Any]]) -> None:
    """Export items to CSV with auto-flattened columns."""
    if not items:
        return

    # Collect all unique keys
    all_keys: set[str] = set()
    for item in items:
        all_keys.update(item.keys())

    # Sort keys for consistent column order
    fieldnames = sorted(all_keys)

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for item in items:
            # Convert non-string values to strings
            row = {k: str(v) if v is not None else "" for k, v in item.items() if k in fieldnames}
            writer.writerow(row)
```

**Sources:** [collector.py:267-286]()

### README Generation

The [`_export_readme()`]() method generates a metadata file with:

1. **Collection Metadata** ([collector.py:291-300]()):
   - User prompt
   - Run ID
   - Item count
   - Source count
   - Timestamp

2. **Schema Documentation** ([collector.py:307-315]()):
   - All field names extracted from items
   - Sorted alphabetically

**Sources:** [collector.py:288-318]()

---

## Output File Organization Summary

### Complete Output Matrix

| Mode | Language | Primary Files | Secondary Files | Directory |
|------|----------|--------------|----------------|-----------|
| Manual/Agent/Auto (default) | Python | `api_client.py` | `README.md` | `scripts/{name}/` |
| Manual/Agent/Auto (default) | JavaScript | `api_client.js` | `README.md`, `package.json` | `scripts/{name}/` |
| Manual/Agent/Auto (default) | TypeScript | `api_client.ts` | `README.md`, `package.json` | `scripts/{name}/` |
| Engineer `@docs` | N/A | `openapi.json` | `README.md`, `examples.md` | `docs/{name}/` |
| Manual/Agent `@codegen` | Python | `automation.py` | N/A | `scripts/{name}/` |
| Collector | N/A | `data.json`, `data.csv` | `README.md`, `items.jsonl` | `collected/{name}/` |

**Sources:** [base_engineer.py:38-42](), [base_engineer.py:106-118](), [collector.py:73]()

---

**Sources:** [README.md:1-500](), [base_engineer.py:1-430](), [sync.py:1-279](), [playwright_codegen.py:1-131](), [collector.py:1-319](), [pricing.py:1-245](), [action_recorder.py:1-51]()

---

# Page: API Client Generation

# API Client Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/engineer.py](src/reverse_api/engineer.py)
- [src/reverse_api/opencode_engineer.py](src/reverse_api/opencode_engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



This page documents how the reverse engineering system generates production-ready API client code from captured HTTP traffic. The system analyzes HAR files and creates executable code in Python, JavaScript, or TypeScript that replicates the observed API interactions.

For information about generating OpenAPI documentation instead of client code, see [OpenAPI Documentation](#8.2). For details about the engineer classes that perform the generation, see [Engineering System](#5).

## Purpose and Scope

API client generation transforms captured network traffic (HAR files) into working code through AI-powered analysis. The system:

- Extracts API endpoints, authentication patterns, and request/response structures from HAR files
- Generates production-ready client code with proper error handling and documentation
- Supports three target languages: Python, JavaScript, and TypeScript
- Tests generated code iteratively (up to 5 attempts) to ensure functionality
- Creates supplementary documentation explaining API usage

The generation process is controlled by the `output_mode` parameter (set to `"client"` vs `"docs"`) and the `output_language` parameter (`"python"`, `"javascript"`, or `"typescript"`).

Sources: [src/reverse_api/base_engineer.py:1-430](), [src/reverse_api/engineer.py:1-348]()

## Generation Pipeline

The following diagram shows the complete flow from HAR file to tested API client code:

**API Client Generation Pipeline**

```mermaid
flowchart TB
    HAR["HAR File<br/>(recording.har)"]
    Prompt["User Prompt<br/>(task description)"]
    
    BaseEngineer["BaseEngineer<br/>_build_analysis_prompt()"]
    
    PromptComponents["Prompt Components"]
    HARAnalysis["HAR Analysis<br/>Instructions"]
    LangInstructions["Language-Specific<br/>Instructions<br/>_get_language_instructions()"]
    TestInstructions["Testing Requirements<br/>(5 attempts max)"]
    
    SDKDispatch{"SDK Selection"}
    ClaudeEng["ClaudeEngineer<br/>analyze_and_generate()"]
    OpenCodeEng["OpenCodeEngineer<br/>analyze_and_generate()"]
    
    LLMAnalysis["LLM Analysis Phase"]
    ToolExecution["Tool Execution<br/>(Read/Write/Bash)"]
    
    CodeGen["Code Generation"]
    APIClient["api_client.py/js/ts"]
    README["README.md"]
    PackageJSON["package.json<br/>(JS/TS only)"]
    
    TestLoop["Test & Iterate Loop<br/>(max 5 attempts)"]
    TestSuccess{"Tests Pass?"}
    
    FinalOutput["Final Output<br/>(scripts_dir)"]
    
    HAR --> BaseEngineer
    Prompt --> BaseEngineer
    
    BaseEngineer --> PromptComponents
    PromptComponents --> HARAnalysis
    PromptComponents --> LangInstructions
    PromptComponents --> TestInstructions
    
    PromptComponents --> SDKDispatch
    
    SDKDispatch -->|"sdk='claude'"| ClaudeEng
    SDKDispatch -->|"sdk='opencode'"| OpenCodeEng
    
    ClaudeEng --> LLMAnalysis
    OpenCodeEng --> LLMAnalysis
    
    LLMAnalysis --> ToolExecution
    ToolExecution --> CodeGen
    
    CodeGen --> APIClient
    CodeGen --> README
    CodeGen --> PackageJSON
    
    APIClient --> TestLoop
    TestLoop --> TestSuccess
    TestSuccess -->|No| ToolExecution
    TestSuccess -->|Yes| FinalOutput
    
    FinalOutput --> APIClient
    FinalOutput --> README
    FinalOutput --> PackageJSON
```

Sources: [src/reverse_api/base_engineer.py:304-424](), [src/reverse_api/engineer.py:156-269](), [src/reverse_api/opencode_engineer.py:135-279]()

## Language Support

The system supports three target languages with distinct requirements and tooling:

| Language | Extension | Default Library | Run Command | Package Manager |
|----------|-----------|----------------|-------------|-----------------|
| Python | `.py` | `requests` | `python api_client.py` | pip (optional) |
| JavaScript | `.js` | `fetch` / `axios` | `node api_client.js` | npm (required) |
| TypeScript | `.ts` | `fetch` / `axios` | `npx tsx api_client.ts` | npm (required) |

The `output_language` parameter controls language selection and is used throughout the generation process.

Sources: [src/reverse_api/base_engineer.py:106-126]()

### Python Generation

Python clients use the `requests` library by default and include:

- Type hints on all functions and parameters
- Comprehensive docstrings
- Proper session handling for authentication
- Error handling with try-except blocks
- Logging for debugging
- Main section with example usage

If bot detection is encountered during testing, the system automatically considers switching to Playwright with Chrome DevTools Protocol (CDP) to use the real browser context for stealth.

Sources: [src/reverse_api/base_engineer.py:214-250]()

### JavaScript Generation

JavaScript clients use modern ES2022+ syntax with:

- ESM modules (`import`/`export`)
- Native `fetch` API (Node.js 18+ built-in) or `axios` for advanced features
- JSDoc type annotations
- Custom Error classes for API errors
- Async/await patterns
- Console logging for debugging
- Async IIFE or top-level await in main section
- `package.json` with `"type": "module"` for ESM support

Sources: [src/reverse_api/base_engineer.py:134-170]()

### TypeScript Generation

TypeScript clients include:

- Strict typing enabled
- ESM module syntax
- TypeScript interfaces for all request/response types
- Class-based API client with encapsulation
- Native `fetch` or `axios`
- Custom error type classes
- `package.json` with `tsx`, `typescript`, and `@types/node` dev dependencies
- Example usage with proper typing

The `npx tsx` command auto-downloads TypeScript execution if not already installed.

Sources: [src/reverse_api/base_engineer.py:172-212]()

## Prompt Construction

The analysis prompt is built by the `_build_analysis_prompt()` method in `BaseEngineer` and consists of several sections:

**Prompt Structure**

```mermaid
flowchart TB
    BuildPrompt["_build_analysis_prompt()"]
    
    BasePrompt["Base Prompt Template"]
    HARPath["HAR File Path"]
    UserPrompt["User's Task Description"]
    OutputDir["Output Directory<br/>(scripts_dir)"]
    
    AskUserTool["AskUserQuestion Tool<br/>Notification"]
    
    HARAnalysisSteps["HAR Analysis Steps<br/>(7 numbered steps)"]
    AuthPatterns["Authentication Patterns"]
    RequestResponse["Request/Response Extraction"]
    
    LanguageSpecific{"output_mode?"}
    ClientInstructions["_get_language_instructions()<br/>Python/JS/TS"]
    DocsInstructions["_get_docs_instructions()<br/>OpenAPI"]
    
    ScratchpadSection["Scratchpad Section<br/>(planning area)"]
    AttemptLog["Attempt Log<br/>(max 5 iterations)"]
    
    AdditionalInstructions["additional_instructions<br/>(optional user override)"]
    
    TagContext["Tag-Based Context<br/>(@id, is_fresh, output_mode)"]
    
    FinalPrompt["Complete Prompt String"]
    
    BuildPrompt --> BasePrompt
    
    BasePrompt --> HARPath
    BasePrompt --> UserPrompt
    BasePrompt --> OutputDir
    BasePrompt --> AskUserTool
    
    BasePrompt --> HARAnalysisSteps
    HARAnalysisSteps --> AuthPatterns
    HARAnalysisSteps --> RequestResponse
    
    HARAnalysisSteps --> LanguageSpecific
    LanguageSpecific -->|"client"| ClientInstructions
    LanguageSpecific -->|"docs"| DocsInstructions
    
    ClientInstructions --> ScratchpadSection
    DocsInstructions --> ScratchpadSection
    
    ScratchpadSection --> AttemptLog
    AttemptLog --> AdditionalInstructions
    AdditionalInstructions --> TagContext
    
    TagContext --> FinalPrompt
```

Sources: [src/reverse_api/base_engineer.py:304-424]()

### HAR Analysis Requirements

The prompt instructs the LLM to extract:

1. HTTP methods (GET, POST, PUT, DELETE, etc.)
2. Request URLs and endpoints
3. Request headers (especially authentication-related)
4. Request bodies and parameters
5. Response structures
6. Response status codes
7. Authentication patterns (cookies, tokens, CSRF, API keys)

Sources: [src/reverse_api/base_engineer.py:340-359]()

### Language-Specific Instructions

Each language has dedicated instruction sections generated by `_get_language_instructions()`:

**Language Instruction Components**

| Component | Python | JavaScript | TypeScript |
|-----------|--------|------------|------------|
| HTTP Library | `requests` (default), Playwright (fallback) | `fetch` (default), `axios` (advanced) | `fetch` (default), `axios` (advanced) |
| Type System | Type hints | JSDoc comments | TypeScript interfaces |
| Error Handling | Try-except blocks | Try-catch + custom Error classes | Try-catch + error type classes |
| Code Organization | Functions + main section | Functions + async IIFE | Class-based + main section |
| Documentation | Docstrings + README | JSDoc + README | Inline types + README |
| Package Config | None (optional) | `package.json` with `"type": "module"` | `package.json` with dev deps |

Sources: [src/reverse_api/base_engineer.py:128-250]()

### Scratchpad and Planning

The prompt includes a `<scratchpad>` section that instructs the LLM to:

- Summarize key API endpoints found
- Note authentication mechanisms
- Identify request patterns
- Plan code structure
- Consider edge cases (rate limiting, bot detection)
- Identify questions to ask via `AskUserQuestion`

This planning phase occurs before code generation begins.

Sources: [src/reverse_api/base_engineer.py:368-379]()

## Testing and Iteration

The system enforces an iterative testing loop with a maximum of 5 attempts to ensure generated code works correctly:

**Testing Loop Flow**

```mermaid
flowchart TB
    GenerateCode["Generate Initial Code<br/>(api_client + README)"]
    
    RunCode["Execute Code<br/>python/node/tsx"]
    
    CheckError{"Error Occurred?"}
    
    AnalyzeError["Analyze Error<br/>(parse stack trace)"]
    AttemptCount["Increment Attempt<br/>(track in attempt_log)"]
    
    MaxAttempts{"Attempt >= 5?"}
    
    ModifyCode["Modify Code<br/>(fix identified issue)"]
    
    Success["Success<br/>(return result)"]
    Failure["Failure<br/>(return error)"]
    
    GenerateCode --> RunCode
    RunCode --> CheckError
    
    CheckError -->|No| Success
    CheckError -->|Yes| AnalyzeError
    
    AnalyzeError --> AttemptCount
    AttemptCount --> MaxAttempts
    
    MaxAttempts -->|No| ModifyCode
    MaxAttempts -->|Yes| Failure
    
    ModifyCode --> RunCode
```

Sources: [src/reverse_api/base_engineer.py:234-239](), [src/reverse_api/base_engineer.py:382-389]()

### Attempt Logging

The prompt includes an `<attempt_log>` section that tracks:

- Attempt number (1-5)
- Approach tried
- Error or issue encountered
- Changes made for next attempt

This structured logging helps the LLM learn from failures and avoid repeating mistakes.

Sources: [src/reverse_api/base_engineer.py:382-390]()

### Common Iteration Scenarios

1. **Authentication Errors**: Missing headers, incorrect token format, cookie handling issues
2. **Request Format Errors**: Wrong content-type, malformed JSON, missing parameters
3. **Bot Detection**: Anti-scraping measures trigger switch to Playwright
4. **Library Issues**: Missing dependencies, version incompatibilities
5. **Environment Errors**: Node.js version requirements, missing environment variables

The system can execute `Bash` tools to run package installers (`npm install`, `pip install`) if dependencies are missing.

Sources: [src/reverse_api/engineer.py:165-171](), [src/reverse_api/opencode_engineer.py:486-507]()

## Output Files

The generation process creates multiple files in the `scripts_dir` directory:

**Output File Structure**

```mermaid
graph TB
    ScriptsDir["scripts_dir/<br/>(run_id)"]
    
    ClientFile["api_client.py/js/ts<br/>(main client code)"]
    ReadmeFile["README.md<br/>(usage documentation)"]
    PackageFile["package.json<br/>(JS/TS only)"]
    
    ScriptsDir --> ClientFile
    ScriptsDir --> ReadmeFile
    ScriptsDir --> PackageFile
    
    ClientFile --> Functions["API Functions<br/>(one per endpoint)"]
    ClientFile --> Auth["Authentication<br/>(session/headers)"]
    ClientFile --> Errors["Error Handling<br/>(custom classes)"]
    ClientFile --> Main["Main Section<br/>(example usage)"]
    
    ReadmeFile --> Overview["API Overview"]
    ReadmeFile --> AuthDoc["Authentication Method"]
    ReadmeFile --> Usage["Usage Examples"]
    ReadmeFile --> Limitations["Limitations & Notes"]
    
    PackageFile --> Dependencies["dependencies<br/>(axios, etc.)"]
    PackageFile --> DevDeps["devDependencies<br/>(tsx, typescript, etc.)"]
    PackageFile --> Scripts["scripts<br/>('start' command)"]
    PackageFile --> ESM["'type': 'module'"]
```

Sources: [src/reverse_api/base_engineer.py:114-118](), [src/reverse_api/base_engineer.py:247-250]()

### Client File Contents

The main API client file (determined by `_get_client_filename()`) includes:

**Python (`api_client.py`)**
- Import statements (`requests`, `logging`, etc.)
- Authentication setup (session, headers)
- API endpoint functions with type hints
- Docstrings explaining parameters and returns
- Error handling with logging
- Main block with usage examples

**JavaScript (`api_client.js`)**
- ESM imports
- Base URL configuration
- Async API functions with JSDoc
- Custom Error classes
- Console logging
- Async IIFE with examples

**TypeScript (`api_client.ts`)**
- TypeScript interfaces for types
- API client class definition
- Typed async methods
- Error type classes
- Example instantiation and usage

Sources: [src/reverse_api/base_engineer.py:134-250]()

### README.md Contents

The generated README explains:

1. **API Overview**: What APIs were discovered and their purpose
2. **Authentication**: How to authenticate (tokens, sessions, etc.)
3. **Usage**: How to use each function with code examples
4. **Requirements**: Runtime requirements (Node.js 18+, Python 3.8+, etc.)
5. **Limitations**: Known issues, rate limits, bot detection notes

Sources: [src/reverse_api/base_engineer.py:151-158](), [src/reverse_api/base_engineer.py:193-200](), [src/reverse_api/base_engineer.py:226-232]()

### package.json Contents

For JavaScript and TypeScript clients, `package.json` includes:

```json
{
  "type": "module",
  "scripts": {
    "start": "node api_client.js"  // or "npx tsx api_client.ts"
  },
  "dependencies": {
    "axios": "^1.x.x"  // if used
  },
  "devDependencies": {
    "tsx": "^4.x.x",        // TypeScript only
    "typescript": "^5.x.x", // TypeScript only
    "@types/node": "^20.x.x" // TypeScript only
  }
}
```

The `"type": "module"` field enables ESM support in Node.js.

Sources: [src/reverse_api/base_engineer.py:146-149](), [src/reverse_api/base_engineer.py:187-191]()

## Engineer Implementations

Two engineer classes handle the actual generation process:

### ClaudeEngineer

Uses the Claude Agent SDK to orchestrate code generation:

**ClaudeEngineer Tool Flow**

```mermaid
sequenceDiagram
    participant CE as ClaudeEngineer
    participant SDK as ClaudeSDKClient
    participant LLM as Claude Model
    participant Tools as Tool Handlers
    participant FS as File System
    
    CE->>SDK: query(analysis_prompt)
    SDK->>LLM: Send prompt + tool definitions
    
    loop Tool Execution
        LLM->>SDK: ToolUseBlock (Read/Write/Bash)
        SDK->>Tools: Execute tool
        Tools->>FS: Read/write files
        FS-->>Tools: Result
        Tools-->>SDK: ToolResultBlock
        SDK->>LLM: Return result
    end
    
    LLM->>SDK: AskUserQuestion tool
    SDK->>CE: _handle_ask_user_question()
    CE->>CE: Prompt user with questionary
    CE-->>SDK: User answers
    SDK->>LLM: Continue with answers
    
    LLM->>SDK: ResultMessage (success)
    SDK-->>CE: Return result
    CE->>CE: Calculate costs
    CE->>CE: Display usage metadata
```

Key features:
- **Allowed Tools**: Read, Write, Bash, Glob, Grep, WebSearch, WebFetch, AskUserQuestion
- **Permission Mode**: `"acceptEdits"` (auto-approves file operations)
- **Interactive Questions**: `_handle_ask_user_question()` uses `questionary` for user input
- **Cost Calculation**: Integrates with pricing module for token cost estimation
- **Working Directory**: Set to project root (two levels above `scripts_dir`)

Sources: [src/reverse_api/engineer.py:28-269]()

### OpenCodeEngineer

Uses OpenCode server's HTTP API with Server-Sent Events (SSE):

**OpenCodeEngineer Event Stream**

```mermaid
sequenceDiagram
    participant OCE as OpenCodeEngineer
    participant HTTP as httpx.AsyncClient
    participant Server as OpenCode Server
    participant Events as Event Stream
    
    OCE->>HTTP: POST /session
    HTTP->>Server: Create session
    Server-->>HTTP: session_id
    HTTP-->>OCE: session_id
    
    OCE->>OCE: Start _stream_events() task
    
    par Event Streaming
        OCE->>Events: GET /event (SSE)
        Events-->>OCE: Stream events
    and Message Sending
        OCE->>HTTP: POST /session/:id/message
        HTTP->>Server: Prompt + model config
    end
    
    loop Event Processing
        Events->>OCE: message.part.updated (text)
        OCE->>OCE: Update UI, save to MessageStore
        
        Events->>OCE: message.part.updated (tool)
        OCE->>OCE: Tool start/result tracking
        
        Events->>OCE: permission.updated
        OCE->>HTTP: POST /session/:id/permissions/:id
        HTTP->>Server: Auto-approve ("always")
        
        Events->>OCE: step-finish
        OCE->>OCE: Accumulate usage tokens
        OCE->>OCE: Calculate cost
    end
    
    Events->>OCE: session.idle
    OCE->>OCE: Stop streaming, return result
```

Key features:
- **Model Configuration**: `providerID` (e.g., "anthropic") and `modelID` (e.g., "claude-opus-4-5")
- **Auto-Approval**: Automatically approves all permission requests with `"always"` response
- **Event Types**: Handles text parts, tool parts, step-finish, session.error, session.idle
- **Cost Calculation**: Falls back to local pricing calculation if server cost is 0
- **Authentication**: Optional HTTP Basic Auth via `OPENCODE_SERVER_PASSWORD` environment variable

Sources: [src/reverse_api/opencode_engineer.py:99-569]()

### Cost Tracking

Both engineers track usage metadata and calculate costs:

| Metric | ClaudeEngineer Source | OpenCodeEngineer Source |
|--------|----------------------|-------------------------|
| `input_tokens` | Message.usage dict | `step-finish` event tokens.input |
| `output_tokens` | Message.usage dict | `step-finish` event tokens.output |
| `cache_creation_tokens` | `cache_creation_input_tokens` | `step-finish` event tokens.cache.write |
| `cache_read_tokens` | `cache_read_input_tokens` | `step-finish` event tokens.cache.read |
| `reasoning_tokens` | N/A | `step-finish` event tokens.reasoning |
| `estimated_cost_usd` | Calculated via pricing module | Calculated via pricing module |

The pricing module uses a 3-tier fallback system (local pricing → LiteLLM → default).

Sources: [src/reverse_api/engineer.py:226-254](), [src/reverse_api/opencode_engineer.py:509-543](), [src/reverse_api/pricing.py:203-244]()

## File Synchronization

When `enable_sync` is enabled (via `--real-time-sync` flag or config), the `BaseEngineer` starts a `FileSyncWatcher` that mirrors generated files to a local directory in real-time:

**Sync Process**

```mermaid
flowchart LR
    ScriptsDir["scripts_dir<br/>(run_id directory)"]
    SyncWatcher["FileSyncWatcher<br/>(watchdog observer)"]
    LocalDir["local_scripts_dir<br/>(cwd/scripts/)"]
    
    ScriptsDir -->|"File created/modified"| SyncWatcher
    SyncWatcher -->|"Debounce 500ms"| SyncWatcher
    SyncWatcher -->|"Copy file"| LocalDir
    
    UI["UI Feedback<br/>(sync_flash message)"]
    SyncWatcher -.->|"on_sync callback"| UI
```

The local directory name is generated from the user's prompt using `generate_folder_name()`, and `get_available_directory()` ensures existing non-empty directories are not overwritten by appending timestamps.

Sources: [src/reverse_api/base_engineer.py:54-104](), [src/reverse_api/sync.py:150-254]()

### Sync Lifecycle

1. **Start**: `BaseEngineer.start_sync()` creates watcher before analysis begins
2. **Monitor**: Watchdog observer detects file changes in `scripts_dir`
3. **Debounce**: 500ms delay prevents rapid duplicate syncs
4. **Sync**: Files copied to local directory with `shutil.copy2()`
5. **Stop**: `BaseEngineer.stop_sync()` performs final sync and stops observer

Sources: [src/reverse_api/base_engineer.py:54-104](), [src/reverse_api/sync.py:182-210]()

---

# Page: OpenAPI Documentation

# OpenAPI Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/reverse_api/base_engineer.py](src/reverse_api/base_engineer.py)
- [src/reverse_api/pricing.py](src/reverse_api/pricing.py)
- [src/reverse_api/sync.py](src/reverse_api/sync.py)

</details>



This page documents how `reverse-api-engineer` generates OpenAPI 3.0 specifications from captured HAR files using the `@docs` tag. The system analyzes network traffic to automatically produce API documentation suitable for Swagger UI, Redoc, Postman, and code generation tools.

For information about generating executable API client code (Python/JS/TS), see [API Client Generation](#8.1). For information about generating Playwright automation scripts, see [Playwright Script Generation](#8.3).

## Overview

The OpenAPI documentation generation feature transforms captured HTTP traffic into structured API specifications that follow the OpenAPI 3.0 standard. Unlike API client generation which produces executable code, this mode focuses on creating human-readable and machine-processable documentation that describes the API's structure, endpoints, parameters, and authentication requirements.

The system uses AI-powered analysis to infer endpoint descriptions, parameter types, response schemas, and authentication mechanisms from the raw HAR data. The resulting OpenAPI specification can be used for API portals, contract testing, code generation, and developer documentation.

**Sources:** [README.md:233-239](), [src/reverse_api/base_engineer.py:29-42]()

## Triggering OpenAPI Generation

OpenAPI documentation generation is triggered using the `@docs` tag in Engineer Mode. This tag can be used in two ways:

| Usage Pattern | Description | Example |
|--------------|-------------|---------|
| `@docs` | Generate docs for the most recent run | `@docs` |
| `@id <run_id> @docs` | Generate docs for a specific run | `@id abc123 @docs` |

When the `@docs` tag is detected, the system sets `output_mode = "docs"` which changes the behavior of the engineering pipeline:

```mermaid
graph TB
    UserPrompt["User Prompt<br/>@docs or @id xxx @docs"]
    CLI["CLI REPL<br/>cli.py"]
    ModeDetection["Mode Detection<br/>_parse_command()"]
    EngineerInit["BaseEngineer.__init__()<br/>output_mode='docs'"]
    PathSelection["Path Selection<br/>get_docs_dir() vs get_scripts_dir()"]
    PromptBuilder["Prompt Builder<br/>_build_analysis_prompt()"]
    DocsInstructions["_get_docs_instructions()<br/>OpenAPI 3.0 requirements"]
    Engineer["ClaudeEngineer or<br/>OpenCodeEngineer"]
    Output["Output Files<br/>openapi.json, README.md"]
    
    UserPrompt --> CLI
    CLI --> ModeDetection
    ModeDetection --> EngineerInit
    EngineerInit --> PathSelection
    PathSelection --> PromptBuilder
    PromptBuilder --> DocsInstructions
    DocsInstructions --> Engineer
    Engineer --> Output
    
    PathSelection -.-> DocsDir["~/.reverse-api/runs/docs/{run_id}/"]
    PathSelection -.-> LocalDir["./docs/{descriptive_name}/"]
```

**Diagram: OpenAPI Generation Trigger Flow**

The tag-based dispatch allows users to switch from client code generation to documentation generation without re-capturing network traffic.

**Sources:** [README.md:233-239](), [src/reverse_api/base_engineer.py:29-42](), [src/reverse_api/base_engineer.py:304-424]()

## Output Structure and Location

OpenAPI documentation is written to a different directory structure than API client code. The system uses a dedicated `docs/` directory to separate documentation artifacts from executable code.

### Directory Paths

| Path Type | Location | Purpose |
|-----------|----------|---------|
| Permanent storage | `~/.reverse-api/runs/docs/{run_id}/` | Persistent storage indexed by run ID |
| Local mirror | `./docs/{descriptive_name}/` | Human-readable directory name in current working directory |
| Sync mechanism | `FileSyncWatcher` with real-time mirroring | Live sync if `real_time_sync` is enabled |

The path selection is handled in `BaseEngineer.__init__()`:

```python
if output_mode == "docs":
    self.scripts_dir = get_docs_dir(run_id, output_dir)
else:
    self.scripts_dir = get_scripts_dir(run_id, output_dir)
```

**Sources:** [src/reverse_api/base_engineer.py:38-42](), [src/reverse_api/utils.py:50-68]()

### Output Files

```mermaid
graph LR
    subgraph "Output Files"
        OpenAPI["openapi.json<br/>OpenAPI 3.0 spec"]
        README["README.md<br/>API overview & usage"]
        Examples["examples.md<br/>(optional) curl examples"]
    end
    
    subgraph "File Determination"
        GetFilename["_get_client_filename()"]
        ModeCheck{"output_mode == 'docs'?"}
    end
    
    GetFilename --> ModeCheck
    ModeCheck -->|Yes| OpenAPI
    ModeCheck -->|No| ClientPy["api_client.py/js/ts"]
    
    OpenAPI -.-> SwaggerUI["Swagger UI"]
    OpenAPI -.-> Redoc["Redoc"]
    OpenAPI -.-> Postman["Postman Import"]
    OpenAPI -.-> Codegen["OpenAPI Generator"]
```

**Diagram: OpenAPI Output Files and Usage**

The primary output is `openapi.json` which contains the complete API specification. The filename is determined by `_get_client_filename()` which returns `"openapi.json"` when `output_mode == "docs"`.

**Sources:** [src/reverse_api/base_engineer.py:114-118](), [src/reverse_api/base_engineer.py:252-302]()

## Prompt Engineering for OpenAPI Generation

The system constructs a specialized prompt that instructs the LLM to generate OpenAPI 3.0 specifications rather than executable code. This prompt is built by `_get_docs_instructions()` and integrated into the main analysis prompt by `_build_analysis_prompt()`.

### Instruction Components

```mermaid
graph TB
    BasePrompt["Base Analysis Prompt<br/>HAR file path, user context"]
    ModeSwitch{"output_mode?"}
    DocsInstructions["_get_docs_instructions()"]
    ClientInstructions["_get_language_instructions()"]
    FinalPrompt["Complete Prompt"]
    
    BasePrompt --> ModeSwitch
    ModeSwitch -->|"docs"| DocsInstructions
    ModeSwitch -->|"client"| ClientInstructions
    DocsInstructions --> FinalPrompt
    ClientInstructions --> FinalPrompt
    
    subgraph "Documentation Instructions"
        OpenAPIFormat["OpenAPI 3.0.0 format"]
        EndpointDiscovery["HTTP methods, paths, parameters"]
        SchemaInference["Request/response schemas"]
        AuthDiscovery["Security schemes"]
        TagOrganization["Logical grouping"]
        AIEnhancement["Inferred descriptions"]
    end
    
    DocsInstructions --> OpenAPIFormat
    DocsInstructions --> EndpointDiscovery
    DocsInstructions --> SchemaInference
    DocsInstructions --> AuthDiscovery
    DocsInstructions --> TagOrganization
    DocsInstructions --> AIEnhancement
```

**Diagram: Prompt Construction for OpenAPI Mode**

The documentation instructions are comprehensive and specify both structural requirements and AI-powered enhancements.

**Sources:** [src/reverse_api/base_engineer.py:252-302](), [src/reverse_api/base_engineer.py:304-424]()

### Core Documentation Requirements

The prompt specifies the following OpenAPI generation requirements:

1. **Format Compliance**: Must use OpenAPI 3.0.0 specification format with proper structure
2. **Endpoint Documentation**: Extract all HTTP endpoints with methods, paths, parameters (path/query/body)
3. **Schema Definition**: Define request/response schemas using JSON Schema format
4. **Authentication**: Document security schemes (API keys, Bearer tokens, OAuth, etc.)
5. **Organization**: Group endpoints into logical tags (e.g., "Users", "Products", "Orders")
6. **Examples**: Include example values from actual captured requests where available
7. **Servers**: Add servers array with base URL extracted from HAR file

The full instruction text is defined in [src/reverse_api/base_engineer.py:252-302]().

**Sources:** [src/reverse_api/base_engineer.py:252-270]()

### AI-Powered Enhancement

Beyond structural requirements, the prompt instructs the LLM to apply intelligent inference:

| Enhancement Type | Description | Source Data |
|-----------------|-------------|-------------|
| Parameter types and constraints | Infer types from observed values | Request patterns in HAR |
| Endpoint descriptions | Generate human-readable descriptions | Request/response analysis |
| Required vs optional parameters | Determine based on observations | Multiple request samples |
| Error response documentation | Document observed error codes | Response status codes |
| Rate limiting | Note rate limit headers if present | Response headers |
| Authentication flow | Describe multi-step auth if needed | Request sequence analysis |

These enhancements transform raw API traffic into production-ready documentation that includes context and usage guidance.

**Sources:** [src/reverse_api/base_engineer.py:272-281]()

## OpenAPI Specification Format

The generated `openapi.json` follows the OpenAPI 3.0.0 specification structure:

```mermaid
graph TB
    OpenAPIRoot["openapi: 3.0.0<br/>OpenAPI Root"]
    
    Info["info:<br/>- title<br/>- version<br/>- description"]
    
    Servers["servers:<br/>- url<br/>- description"]
    
    Paths["paths:<br/>/endpoint1<br/>/endpoint2<br/>..."]
    
    Components["components:<br/>- schemas<br/>- securitySchemes"]
    
    Security["security:<br/>- securityScheme: []"]
    
    Tags["tags:<br/>- name<br/>- description"]
    
    OpenAPIRoot --> Info
    OpenAPIRoot --> Servers
    OpenAPIRoot --> Paths
    OpenAPIRoot --> Components
    OpenAPIRoot --> Security
    OpenAPIRoot --> Tags
    
    subgraph "Path Item"
        Operation["get/post/put/delete:<br/>- summary<br/>- tags<br/>- parameters<br/>- requestBody<br/>- responses"]
    end
    
    Paths --> Operation
    
    subgraph "Components"
        Schema["schemas:<br/>UserSchema<br/>ProductSchema"]
        SecScheme["securitySchemes:<br/>bearerAuth<br/>apiKey"]
    end
    
    Components --> Schema
    Components --> SecScheme
```

**Diagram: OpenAPI 3.0 Document Structure**

The specification includes:
- **info**: API metadata (title, version, description)
- **servers**: Base URLs where the API is accessible
- **paths**: All discovered endpoints with operations
- **components**: Reusable schemas and security definitions
- **security**: Global authentication requirements
- **tags**: Logical grouping for API organization

**Sources:** [src/reverse_api/base_engineer.py:254-270]()

## Supplementary Documentation Files

In addition to the OpenAPI specification, the system generates supporting documentation:

### README.md

The README provides human-readable context that complements the machine-readable spec:

```mermaid
graph LR
    subgraph "README.md Contents"
        Overview["API Overview<br/>Purpose and scope"]
        Auth["Authentication Guide<br/>How to obtain credentials"]
        BaseURL["Base URL & Versioning<br/>API endpoint information"]
        UseCases["Common Use Cases<br/>Example workflows"]
        RateLimit["Rate Limiting<br/>Observed limits"]
        SpecLink["OpenAPI Spec Link<br/>View in Swagger UI"]
    end
    
    HAR["HAR Analysis"] --> Overview
    HAR --> Auth
    HAR --> BaseURL
    LLMInference["LLM Inference"] --> UseCases
    HAR --> RateLimit
    SpecLink --> OpenAPISpec["openapi.json"]
```

**Diagram: README Documentation Components**

**Sources:** [src/reverse_api/base_engineer.py:282-290]()

### examples.md (Optional)

The system can optionally generate a separate file with curl examples for common API operations. This provides developers with copy-paste ready commands for testing the API.

**Sources:** [src/reverse_api/base_engineer.py:296]()

## Workflow Integration

OpenAPI generation integrates with the broader reverse engineering workflow:

```mermaid
sequenceDiagram
    participant User
    participant CLI["CLI<br/>cli.py"]
    participant Engineer["BaseEngineer<br/>ClaudeEngineer/OpenCodeEngineer"]
    participant LLM["LLM<br/>Claude/OpenCode"]
    participant Sync["FileSyncWatcher"]
    participant Output["Output Directory"]
    
    User->>CLI: "@docs or @id xxx @docs"
    CLI->>CLI: "Parse command, set output_mode='docs'"
    CLI->>Engineer: "Initialize with output_mode='docs'"
    
    Engineer->>Engineer: "get_docs_dir() for path selection"
    
    alt Real-time sync enabled
        Engineer->>Sync: "start_sync() with docs directory"
        Sync->>Output: "Mirror to ./docs/{name}/"
    end
    
    Engineer->>Engineer: "_build_analysis_prompt()"
    Engineer->>Engineer: "_get_docs_instructions()"
    
    Engineer->>LLM: "Analyze HAR + OpenAPI instructions"
    
    loop OpenAPI Generation
        LLM->>LLM: "Analyze endpoints, infer schemas"
        LLM->>Engineer: "Write openapi.json"
        
        opt Real-time sync
            Engineer->>Sync: "File change detected"
            Sync->>Output: "Sync openapi.json"
            Sync->>User: "Sync notification"
        end
        
        LLM->>Engineer: "Write README.md"
        
        opt Real-time sync
            Engineer->>Sync: "File change detected"
            Sync->>Output: "Sync README.md"
        end
    end
    
    Engineer->>Sync: "stop_sync()"
    Sync->>Output: "Final flush"
    
    Engineer->>CLI: "Return success + paths"
    CLI->>User: "Display docs location"
```

**Diagram: OpenAPI Generation Sequence Flow**

The workflow follows these phases:

1. **Tag Detection**: CLI parses `@docs` tag and sets `output_mode = "docs"`
2. **Path Setup**: Uses `get_docs_dir()` instead of `get_scripts_dir()`
3. **Sync Initialization**: Starts `FileSyncWatcher` if real-time sync is enabled
4. **Prompt Construction**: Builds specialized OpenAPI generation prompt
5. **LLM Analysis**: Analyzes HAR file and generates OpenAPI specification
6. **Real-time Sync**: Files are mirrored to local directory as they're created
7. **Completion**: Final sync flush and success message

**Sources:** [src/reverse_api/base_engineer.py:54-88](), [src/reverse_api/base_engineer.py:304-424](), [src/reverse_api/sync.py:150-254]()

## Usage Examples

### Generate OpenAPI for Latest Run

After capturing browser traffic in Manual or Agent mode:

```bash
$ reverse-api-engineer
Mode: engineer
> @docs

# Analyzes most recent HAR file
# Generates OpenAPI spec
# Output: ./docs/{descriptive_name}/openapi.json
```

### Generate OpenAPI for Specific Run

To generate documentation for a previously captured session:

```bash
$ reverse-api-engineer
Mode: engineer
> @id abc123 @docs

# Loads HAR from run abc123
# Generates OpenAPI spec
# Output: ./docs/{descriptive_name}/openapi.json
```

### Viewing Generated Documentation

The generated OpenAPI specification can be used with various tools:

| Tool | Usage |
|------|-------|
| Swagger UI | Open `openapi.json` in Swagger Editor (https://editor.swagger.io) |
| Redoc | Use `redoc-cli` to generate HTML: `npx redoc-cli bundle openapi.json` |
| Postman | Import `openapi.json` as Postman collection |
| VS Code | Use OpenAPI extension for inline validation and preview |

**Sources:** [README.md:233-239]()

## Relationship to Other Output Modes

The documentation generation mode is one of several output formats supported by the engineering system:

```mermaid
graph TB
    HAR["HAR File<br/>Captured Traffic"]
    
    BaseEngineer["BaseEngineer<br/>base_engineer.py"]
    
    OutputMode{"output_mode"}
    
    ClientMode["output_mode='client'<br/>API Client Generation"]
    DocsMode["output_mode='docs'<br/>OpenAPI Generation"]
    
    ClientOutput["api_client.py/js/ts<br/>README.md<br/>example_usage.*"]
    
    DocsOutput["openapi.json<br/>README.md<br/>examples.md"]
    
    HAR --> BaseEngineer
    BaseEngineer --> OutputMode
    
    OutputMode -->|"Default"| ClientMode
    OutputMode -->|"@docs tag"| DocsMode
    
    ClientMode --> ClientOutput
    DocsMode --> DocsOutput
    
    ClientOutput -.-> Execution["Direct Execution<br/>python/node/tsx"]
    DocsOutput -.-> Documentation["API Documentation<br/>Swagger/Redoc/Postman"]
```

**Diagram: Output Mode Selection and Artifacts**

Key differences between modes:

| Aspect | Client Mode | Docs Mode |
|--------|-------------|-----------|
| Output directory | `scripts/` | `docs/` |
| Primary file | `api_client.{ext}` | `openapi.json` |
| File extension method | `_get_output_extension()` | N/A (always JSON) |
| Testing phase | Execute and iterate up to 5 times | No testing phase |
| Language support | Python/JavaScript/TypeScript | Language-agnostic spec |
| Use case | Direct API consumption | Documentation and code generation |

Both modes share the same base infrastructure (HAR analysis, file sync, pricing calculation, session management) but produce fundamentally different artifacts optimized for different use cases.

**Sources:** [src/reverse_api/base_engineer.py:29-42](), [src/reverse_api/base_engineer.py:106-127](), [src/reverse_api/base_engineer.py:252-302]()

## Cost Tracking

OpenAPI generation uses the same pricing and cost tracking infrastructure as API client generation. However, documentation generation typically requires fewer iterations since there's no testing/execution phase:

- **No Test-Fix Loop**: Unlike client mode which may retry up to 5 times, docs mode completes in a single pass
- **Lower Token Usage**: No bash tool execution for running/testing code
- **Same Pricing Models**: Uses `calculate_cost()` from pricing module with model-specific rates

The cost is calculated based on:
- Input tokens (HAR analysis + prompt)
- Output tokens (OpenAPI spec + README)
- Cache reads (if HAR was previously analyzed)
- Model-specific pricing from `MODEL_PRICING` or LiteLLM fallback

**Sources:** [src/reverse_api/pricing.py:203-244](), [src/reverse_api/base_engineer.py:45]()

---

# Page: Playwright Script Generation

# Playwright Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/reverse_api/action_recorder.py](src/reverse_api/action_recorder.py)
- [src/reverse_api/browser.py](src/reverse_api/browser.py)
- [src/reverse_api/collector.py](src/reverse_api/collector.py)
- [src/reverse_api/collector_ui.py](src/reverse_api/collector_ui.py)
- [src/reverse_api/playwright_codegen.py](src/reverse_api/playwright_codegen.py)

</details>



## Purpose and Scope

This page documents the Playwright script generation system, which converts recorded browser interactions into executable Playwright automation scripts. When a user provides the `@codegen` tag in Manual Mode, the system captures click, fill, navigate, and press actions, then generates a self-contained Python script that can replay those interactions with stealth settings and intelligent selector strategies.

For information about Manual Mode browser sessions, see [Manual Mode](#3.1). For information about the `@record-only` tag which captures HAR files without code generation, see [Tags and Commands](#3.6).

**Sources:** [README.md:217-218](), [src/reverse_api/playwright_codegen.py:1-131]()

---

## System Overview

The Playwright script generation system consists of three primary components: action recording, selector generation, and code generation. The system operates exclusively in Manual Mode when the `@codegen` tag is present.

```mermaid
graph TB
    User["User enters prompt with @codegen tag"]
    ManualBrowser["ManualBrowser<br/>(enable_action_recording=True)"]
    InjectedJS["Injected JavaScript<br/>Document event listeners"]
    ConsoleLog["console.log('__ACTION__' + JSON)"]
    PageListener["page.on('console')"]
    ActionRecorder["ActionRecorder<br/>actions: List[RecordedAction]"]
    ActionsJSON["actions.json<br/>Raw action log"]
    CodeGen["PlaywrightCodeGenerator"]
    AutomationScript["automation.py<br/>Executable Playwright script"]
    
    User --> ManualBrowser
    ManualBrowser --> InjectedJS
    InjectedJS --> ConsoleLog
    ConsoleLog --> PageListener
    PageListener --> ActionRecorder
    ManualBrowser --> ActionsJSON
    ActionRecorder --> ActionsJSON
    ActionsJSON --> CodeGen
    CodeGen --> AutomationScript
    
    style User fill:#f9f9f9,stroke:#333
    style AutomationScript fill:#f9f9f9,stroke:#333
```

**Sources:** [src/reverse_api/browser.py:206-213](), [src/reverse_api/browser.py:227-409](), [src/reverse_api/playwright_codegen.py:9-15]()

---

## Action Recording Infrastructure

### RecordedAction Data Model

The `RecordedAction` dataclass represents a single browser interaction. Each action includes a type, optional selector, value, URL, and timestamp.

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `type` | `str` | Action type: "click", "fill", "navigate", "press" | `"click"` |
| `selector` | `Optional[str]` | CSS/Playwright selector | `"#search-input"` |
| `value` | `Optional[str]` | Value for fill/press actions | `"python tutorial"` |
| `url` | `Optional[str]` | URL for navigate actions | `"https://google.com"` |
| `timestamp` | `float` | Unix timestamp in milliseconds | `1704067200000.0` |
| `metadata` | `Optional[dict]` | Additional action metadata | `{"frame": "main"}` |

**Sources:** [src/reverse_api/action_recorder.py:9-19]()

### ActionRecorder Class

The `ActionRecorder` maintains a list of `RecordedAction` objects and provides methods for adding, retrieving, and persisting actions.

```mermaid
classDiagram
    class RecordedAction {
        +str type
        +Optional~str~ selector
        +Optional~str~ value
        +Optional~str~ url
        +float timestamp
        +Optional~dict~ metadata
    }
    
    class ActionRecorder {
        -List~RecordedAction~ actions
        +add_action(action: RecordedAction) void
        +get_actions() List~RecordedAction~
        +save(path: Path) void
        +load(path: Path) ActionRecorder
    }
    
    ActionRecorder "1" --> "*" RecordedAction : stores
```

**Sources:** [src/reverse_api/action_recorder.py:21-51]()

### Console.log-Based Capture Mechanism

The action recording system uses a novel console.log interception approach that works reliably across frames. JavaScript event listeners are injected into each page via `page.add_init_script()`, and actions are logged with a special `__ACTION__` prefix that the Python side detects via `page.on('console')`.

**Key advantages of this approach:**
- Works in iframes and shadow DOM
- No need for synchronous communication between JS and Python
- Events are captured in their natural DOM order
- Simple JSON serialization for complex selector data

**Sources:** [src/reverse_api/browser.py:227-232](), [src/reverse_api/browser.py:237-337](), [src/reverse_api/browser.py:383-409]()

---

## Selector Generation Strategy

The injected JavaScript implements an 8-tier priority system for generating robust, maintainable selectors. The system attempts each strategy in order, falling back to the next if the current strategy doesn't produce a unique selector.

### Selector Priority Diagram

```mermaid
graph TD
    Element["Clicked/Filled Element"]
    
    P1["Priority 1:<br/>data-testid on element<br/>or parent (depth ≤ 3)"]
    P2["Priority 2:<br/>element.id<br/>(length < 20)"]
    P3["Priority 3:<br/>Parent with short ID<br/>+ descendant path"]
    P4["Priority 4:<br/>name attribute"]
    P5["Priority 5:<br/>aria-label attribute"]
    P6["Priority 6:<br/>role + text content<br/>(buttons only)"]
    P7["Priority 7:<br/>Link text<br/>(anchors only)"]
    P8["Priority 8:<br/>tag + class<br/>(with nth selector)"]
    Fallback["Fallback:<br/>tagName.toLowerCase()"]
    
    Element --> P1
    P1 -->|Not found| P2
    P2 -->|Not found| P3
    P3 -->|Not unique| P4
    P4 -->|Not found| P5
    P5 -->|Not found| P6
    P6 -->|Not applicable| P7
    P7 -->|Not applicable| P8
    P8 -->|Not unique| Fallback
    
    P1 -->|Found| Result["Return Selector"]
    P2 -->|Found| Result
    P3 -->|Unique| Result
    P4 -->|Found| Result
    P5 -->|Found| Result
    P6 -->|Found| Result
    P7 -->|Found| Result
    P8 -->|Unique| Result
    Fallback --> Result
```

**Sources:** [src/reverse_api/browser.py:244-331]()

### Selector Priority Table

| Priority | Strategy | Selector Format | Example | Verification |
|----------|----------|-----------------|---------|--------------|
| 1 | data-testid | `[data-testid="..."]` | `[data-testid="search-button"]` | Parent traverse (depth ≤ 3) |
| 2 | Element ID | `#id` | `#search-box` | Length < 20 chars |
| 3 | Parent ID + path | `#parent > tag > tag` | `#form > div > input` | `querySelectorAll().length === 1` |
| 4 | Name attribute | `[name="..."]` | `[name="username"]` | - |
| 5 | ARIA label | `[aria-label="..."]` | `[aria-label="Search"]` | - |
| 6 | Role + text | `button:has-text("...")` | `button:has-text("Submit")` | Buttons/role=button only |
| 7 | Link text | `a:has-text("...")` | `a:has-text("Learn More")` | Anchors only |
| 8 | Tag + class | `tag.class >> nth=N` | `button.primary >> nth=0` | `querySelectorAll().indexOf()` |
| 9 | Fallback | `tagname` | `button` | Always succeeds |

**Sources:** [src/reverse_api/browser.py:244-316]()

---

## PlaywrightCodeGenerator

The `PlaywrightCodeGenerator` class transforms a list of `RecordedAction` objects into a complete, executable Python script using the Playwright sync API.

### Code Generation Workflow

```mermaid
sequenceDiagram
    participant Actions as actions.json
    participant Loader as CLI/Codegen Handler
    participant Cleaner as _clean_actions()
    participant Generator as PlaywrightCodeGenerator
    participant Output as automation.py
    
    Actions->>Loader: Load recorded actions
    Loader->>Generator: new(actions, start_url)
    Generator->>Cleaner: Deduplicate fills
    Cleaner->>Cleaner: Keep last fill per selector
    Cleaner-->>Generator: Cleaned actions
    Generator->>Generator: generate()
    Generator->>Generator: Add imports & setup
    Generator->>Generator: Add launch config
    Generator->>Generator: Add start_url goto
    
    loop For each action
        Generator->>Generator: Generate action code
        alt click
            Generator->>Generator: page.click(selector)
        else fill
            Generator->>Generator: page.fill(selector, value)
        else press
            Generator->>Generator: page.press(selector, key)
        else navigate
            Generator->>Generator: page.goto(url) if new base URL
        end
        Generator->>Generator: Add wait_for_timeout(1000)
    end
    
    Generator->>Generator: Add cleanup code
    Generator-->>Output: Write complete script
```

**Sources:** [src/reverse_api/playwright_codegen.py:9-131]()

### Action Deduplication Logic

The `_clean_actions()` method implements intelligent deduplication for fill actions. When multiple fill events occur on the same selector (common during typing), only the last fill is retained. This prevents the generated script from repeatedly filling and overwriting the same input field.

```mermaid
graph LR
    A1["fill(#input, 'a')"] --> A2["fill(#input, 'ab')"]
    A2 --> A3["fill(#input, 'abc')"]
    A3 --> A4["click(#submit)"]
    
    A1 -.discard.-> Clean
    A2 -.discard.-> Clean
    A3 --> Clean["fill(#input, 'abc')"]
    A4 --> Clean2["click(#submit)"]
    
    Clean --> Result["Final Actions"]
    Clean2 --> Result
```

**Sources:** [src/reverse_api/playwright_codegen.py:16-38]()

### Navigation Deduplication

The generator tracks the base URL (scheme + netloc + path, excluding query params) to avoid redundant `page.goto()` calls. Navigations to the same base URL with different query parameters are filtered out.

**Sources:** [src/reverse_api/playwright_codegen.py:40-46](), [src/reverse_api/playwright_codegen.py:104-112]()

---

## Generated Script Structure

### Template Components

The `generate()` method produces a self-contained Python script with the following structure:

1. **Module docstring** - Credits reverse-api-engineer
2. **Imports** - `from playwright.sync_api import sync_playwright`
3. **Stealth constants** - `STEALTH_ARGS` list with Chrome arguments
4. **main() function**:
   - Browser launch with stealth settings
   - Context creation with realistic user agent
   - Page creation
   - Start URL navigation (if provided)
   - Action replay loop with 1-second delays
   - Cleanup (2-second pause before closing)
5. **Entry point** - `if __name__ == '__main__': main()`

**Sources:** [src/reverse_api/playwright_codegen.py:48-131]()

### Stealth Configuration

Generated scripts include comprehensive stealth arguments to avoid bot detection:

```python
STEALTH_ARGS = [
    "--disable-blink-features=AutomationControlled",
    "--disable-infobars",
    "--disable-dev-shm-usage",
    "--disable-extensions",
    "--no-first-run",
    "--no-default-browser-check",
]
```

The browser context also includes a realistic Chrome user agent string.

**Sources:** [src/reverse_api/playwright_codegen.py:59-81]()

### Action Code Generation

The generator produces idiomatic Playwright code for each action type:

| Action Type | Generated Code | Notes |
|-------------|---------------|-------|
| **click** | `page.click("selector")` | Selector is JSON-escaped |
| **fill** | `page.fill("selector", "value")` | Both args JSON-escaped for safety |
| **press** | `page.press("selector", "key")` | Typically used for Enter key |
| **navigate** | `page.goto("url")` | Only if base URL changed |

Each action is followed by `page.wait_for_timeout(1000)` to ensure stable execution.

**Sources:** [src/reverse_api/playwright_codegen.py:94-115]()

---

## Usage

### Enabling Action Recording

Use the `@codegen` tag in Manual Mode to enable action recording:

```bash
$ reverse-api-engineer
> @codegen navigate to google and search for python
```

The system will:
1. Launch a browser with action recording enabled
2. Capture all clicks, fills, navigations, and key presses
3. Save actions to `~/.reverse-api/runs/{run_id}/actions.json`
4. Generate `automation.py` in the run directory

**Sources:** [README.md:215-218]()

### Output Locations

Generated scripts are saved to:
- **Permanent storage**: `~/.reverse-api/runs/{run_id}/automation.py`
- **Local copy**: `./scripts/{descriptive_name}/automation.py` (if output_dir configured)

**Sources:** [README.md:143-145]()

### Limitations and Considerations

1. **Frame Restrictions**: In Real Chrome mode, action recording works best in the first tab only. New tabs may not have the recorder injected.
2. **Stealth Mode Recommended**: Action recording is more reliable with Stealth Chromium mode (`use_real_chrome=False`) than with Real Chrome.
3. **Dynamic Content**: Selectors may break if the target site's DOM structure changes significantly.
4. **Duplicate Actions**: The deduplication logic is conservative; manual review of the generated script may identify further optimization opportunities.

**Sources:** [src/reverse_api/browser.py:228-232](), [src/reverse_api/browser.py:446-449]()

---

## Integration Points

### ManualBrowser Integration

The `ManualBrowser` class instantiates an `ActionRecorder` when `enable_action_recording=True`. The recorder is injected into each page via `_inject_action_recorder()`, which adds both the JavaScript event listeners and the Python-side console listener.

```mermaid
graph TB
    CLI["CLI @codegen detection"]
    ManualBrowser["ManualBrowser.__init__()<br/>enable_action_recording=True"]
    ActionRecorder["self.action_recorder = ActionRecorder()"]
    InjectJS["_inject_action_recorder(page)"]
    OnConsole["page.on('console', on_console)"]
    AddInitScript["page.add_init_script(recorder_js)"]
    SaveActions["action_recorder.save(actions.json)"]
    
    CLI --> ManualBrowser
    ManualBrowser --> ActionRecorder
    ManualBrowser --> InjectJS
    InjectJS --> OnConsole
    InjectJS --> AddInitScript
    ManualBrowser --> SaveActions
    
    style CLI fill:#f9f9f9,stroke:#333
    style SaveActions fill:#f9f9f9,stroke:#333
```

**Sources:** [src/reverse_api/browser.py:206-213](), [src/reverse_api/browser.py:669-676]()

### CLI Integration

The CLI detects the `@codegen` tag and sets the appropriate flags when launching `ManualBrowser`. After the browser session closes, the CLI reads `actions.json` and invokes `PlaywrightCodeGenerator` to produce the final script.

**Sources:** [README.md:215-218]()

---

## File Structure Reference

| File Path | Primary Purpose | Key Classes/Functions |
|-----------|----------------|----------------------|
| [src/reverse_api/action_recorder.py]() | Action storage and persistence | `RecordedAction`, `ActionRecorder` |
| [src/reverse_api/playwright_codegen.py]() | Script generation | `PlaywrightCodeGenerator` |
| [src/reverse_api/browser.py:227-409]() | JS injection and console capture | `ManualBrowser._inject_action_recorder()` |
| [src/reverse_api/browser.py:669-676]() | Action persistence | `ManualBrowser.close()` |

**Sources:** [src/reverse_api/action_recorder.py:1-52](), [src/reverse_api/playwright_codegen.py:1-131](), [src/reverse_api/browser.py:227-409](), [src/reverse_api/browser.py:669-676]()

---

# Page: Data Collection Output

# Data Collection Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/reverse_api/action_recorder.py](src/reverse_api/action_recorder.py)
- [src/reverse_api/collector.py](src/reverse_api/collector.py)
- [src/reverse_api/collector_ui.py](src/reverse_api/collector_ui.py)
- [src/reverse_api/playwright_codegen.py](src/reverse_api/playwright_codegen.py)

</details>



## Purpose and Scope

This document describes the output artifacts produced by Collector Mode, including file formats, directory structure, schema inference, and metadata generation. Collector Mode extracts structured data from web sources and exports it in multiple formats for downstream analysis.

For information about running Collector Mode and its AI-powered collection workflow, see [Collector Mode](#3.4). For other output types (API clients, OpenAPI specs, Playwright scripts), see [API Client Generation](#8.1), [OpenAPI Documentation](#8.2), and [Playwright Script Generation](#8.3).

**Sources:** [README.md:176-203]()

---

## Output Artifacts Overview

Collector Mode produces five primary artifacts in the output directory:

| File | Format | Purpose |
|------|--------|---------|
| `items.jsonl` | JSONL (newline-delimited JSON) | Intermediate storage written incrementally during collection |
| `data.json` | JSON | Final structured output with all collected items in a single array |
| `data.csv` | CSV | Tabular export with auto-discovered columns |
| `README.md` | Markdown | Collection metadata, schema documentation, and source list |
| (message logs) | JSON | Full conversation history and tool usage (stored via MessageStore) |

All files are written to two locations:
- **Permanent storage:** `~/.reverse-api/runs/collected/{folder_name}/`
- **Local copy:** `./collected/{folder_name}/`

The `{folder_name}` is generated from the collection prompt using `generate_folder_name()`.

**Sources:** [README.md:188-191](), [collector.py:72-75]()

---

## Incremental Collection Flow

```mermaid
sequenceDiagram
    participant Agent as "ClaudeSDKClient"
    participant Write as "Write Tool"
    participant JSONL as "items.jsonl"
    participant UI as "CollectorUI"
    participant Finalize as "_finalize_collection()"
    participant Export as "Output Files"
    
    Agent->>Agent: "Receive mission prompt"
    Agent->>Write: "Execute Write tool"
    Note over Write: "Append JSONL item"
    Write->>JSONL: "Append single-line JSON"
    Write->>UI: "Trigger item_saved()"
    UI->>UI: "Display item preview"
    
    loop "For each discovered item"
        Agent->>Write: "Execute Write tool"
        Write->>JSONL: "Append JSON line"
        Write->>UI: "item_saved()"
    end
    
    Agent->>Agent: "Collection complete"
    Agent->>Finalize: "Call finalization"
    Finalize->>JSONL: "Read all lines"
    Finalize->>Finalize: "Parse JSON per line"
    Finalize->>Export: "Write data.json"
    Finalize->>Export: "Write data.csv"
    Finalize->>Export: "Write README.md"
```

**Incremental Write Pattern**

The Collector uses JSONL (JSON Lines) format for incremental storage. Each item is written as a complete JSON object on a single line, allowing the agent to append items without loading the entire file into memory.

The agent is instructed via the system prompt to save items to `items.jsonl` using the `Write` tool in append mode:

```
Save collected items to: {self.items_path}
Format: JSONL (one JSON object per line, append mode)
```

When the `Write` tool executes with `items.jsonl` as the target, the UI tracks each save operation and displays a preview:

[collector.py:156-162]()

**Sources:** [collector.py:86-115](), [collector.py:156-162](), [collector_ui.py:34-38]()

---

## Finalization Process

The `_finalize_collection()` method converts the intermediate JSONL file into final output formats. This process runs after the agent loop completes successfully.

```mermaid
graph TB
    Start["_finalize_collection()"]
    ReadJSONL["Read items.jsonl"]
    ParseLines["Parse each line as JSON"]
    TrackSources["Extract source_url fields"]
    ExportJSON["Export data.json"]
    ExportCSV["Export data.csv<br/>via _export_csv()"]
    ExportREADME["Export README.md<br/>via _export_readme()"]
    CalcCost["Calculate usage cost"]
    Display["Display completion UI"]
    Return["Return result dict"]
    
    Start --> ReadJSONL
    ReadJSONL --> ParseLines
    ParseLines --> TrackSources
    TrackSources --> ExportJSON
    ExportJSON --> ExportCSV
    ExportCSV --> ExportREADME
    ExportREADME --> CalcCost
    CalcCost --> Display
    Display --> Return
```

**Error Handling**

The finalization process includes validation to ensure items were actually collected:

[collector.py:216-218]()

If the JSONL file is empty or contains only invalid JSON, the method returns an error result with an empty items list.

**Sources:** [collector.py:188-265](), [collector.py:216-218]()

---

## JSON Export

The JSON export creates a single array containing all collected items:

[collector.py:221-223]()

The output is formatted with 2-space indentation for readability. Each item in the array is a dictionary with keys determined by the agent during collection. No schema validation or transformation is applied—items are exported exactly as collected.

**Example Output (`data.json`)**
```json
[
  {
    "name": "React",
    "website": "https://react.dev",
    "description": "A JavaScript library for building user interfaces",
    "source_url": "https://github.com/facebook/react"
  },
  {
    "name": "Vue.js",
    "website": "https://vuejs.org",
    "description": "The Progressive JavaScript Framework",
    "source_url": "https://github.com/vuejs/core"
  }
]
```

**Sources:** [collector.py:221-223]()

---

## CSV Export

The CSV export uses an auto-discovery mechanism to determine columns. The `_export_csv()` method collects all unique keys from all items, sorts them alphabetically, and creates a CSV with those columns.

```mermaid
graph LR
    Items["collected_items list"]
    CollectKeys["Collect all unique keys"]
    SortKeys["Sort keys alphabetically"]
    CreateWriter["Create DictWriter with fieldnames"]
    WriteHeader["Write header row"]
    WriteRows["Write data rows"]
    
    Items --> CollectKeys
    CollectKeys --> SortKeys
    SortKeys --> CreateWriter
    CreateWriter --> WriteHeader
    WriteHeader --> WriteRows
```

**Implementation Details**

[collector.py:267-286]()

Key behaviors:
- **Column order:** Alphabetically sorted for consistency
- **Missing values:** Filled with empty strings
- **Type conversion:** All values converted to strings via `str(v)`
- **Null handling:** `None` values become empty strings

**Example Output (`data.csv`)**
```csv
description,name,source_url,website
"A JavaScript library for building user interfaces",React,https://github.com/facebook/react,https://react.dev
"The Progressive JavaScript Framework",Vue.js,https://github.com/vuejs/core,https://vuejs.org
```

**Sources:** [collector.py:267-286]()

---

## README Generation

The README provides collection metadata, schema documentation, and source attribution. It is generated by `_export_readme()` using the collection prompt, run ID, item count, and discovered sources.

**README Structure**

[collector.py:288-318]()

The README includes:

1. **Title:** Derived from folder name (underscores replaced with spaces, title-cased)
2. **Query:** The original collection prompt
3. **Metadata:**
   - Run ID (for traceability)
   - Items collected count
   - Number of unique sources
   - Collection timestamp (ISO format)
4. **Files:** List of output files with descriptions
5. **Schema:** Auto-discovered field names from collected items

**Example Output (`README.md`)**
```markdown
# Js Frameworks

## Query
Find 3 JS frameworks

## Metadata
- **Run ID**: abc123def456
- **Items Collected**: 3
- **Sources**: 3
- **Collected At**: 2025-01-15T10:30:00.123456

## Files
- `data.json` - All collected items in JSON format
- `data.csv` - All collected items in CSV format

## Schema
- `description`
- `name`
- `source_url`
- `website`
```

**Source Tracking**

The README tracks unique sources by extracting `source_url` or `url` fields from items during finalization:

[collector.py:207-212]()

**Sources:** [collector.py:288-318](), [collector.py:207-212]()

---

## Schema Inference

Schema inference is fully automatic and happens during finalization. The Collector makes no assumptions about item structure—it discovers the schema by examining all collected items.

```mermaid
graph TB
    Start["Process collected_items"]
    InitSet["Initialize empty set: all_keys"]
    LoopItems["For each item"]
    UpdateKeys["all_keys.update(item.keys())"]
    SortKeys["Sort all_keys alphabetically"]
    CSV["Use for CSV columns"]
    README["Document in README"]
    
    Start --> InitSet
    InitSet --> LoopItems
    LoopItems --> UpdateKeys
    UpdateKeys --> LoopItems
    LoopItems --> SortKeys
    SortKeys --> CSV
    SortKeys --> README
```

**Schema Discovery Algorithm**

For CSV export:
[collector.py:272-278]()

For README documentation:
[collector.py:308-315]()

Both implementations use the same pattern:
1. Initialize an empty set to track unique keys
2. Iterate through all items
3. Add each item's keys to the set via `update()`
4. Sort keys alphabetically
5. Use sorted keys for output formatting

**No Schema Validation**

The Collector does not enforce schema consistency. Items with different fields are valid. The auto-discovery ensures all fields appear in CSV columns and README documentation, with missing fields filled as empty strings in CSV output.

**Sources:** [collector.py:272-278](), [collector.py:308-315]()

---

## Usage Metadata and Cost Tracking

Collector Mode tracks token usage and calculates costs using the same pricing system as other modes. Usage data is accumulated during the agent loop and finalized after collection completes.

**Usage Tracking During Agent Loop**

[collector.py:137-145]()

The Collector accumulates usage from each `message.usage` dictionary:
- `input_tokens`
- `output_tokens`
- `cache_creation_input_tokens`
- `cache_read_input_tokens`

**Cost Calculation**

After collection completes, costs are calculated using the 3-tier pricing system:

[collector.py:234-247]()

The `calculate_cost()` function supports:
- Base input/output token costs
- Cache creation token costs (write to cache)
- Cache read token costs (read from cache)

See [Pricing System](#7.3) for details on the 3-tier pricing fallback mechanism.

**Usage Display**

The CollectorUI displays usage summary at the end:

[collector_ui.py:93-106]()

**Result Dictionary**

The final result includes complete usage metadata:

[collector.py:254-265]()

**Sources:** [collector.py:137-145](), [collector.py:234-247](), [collector_ui.py:93-106](), [collector.py:254-265]()

---

## Directory Structure and File Paths

```mermaid
graph TB
    RunsDir["~/.reverse-api/runs/"]
    CollectedRoot["collected/"]
    FolderName["{folder_name}/"]
    LocalRoot["./collected/"]
    LocalFolder["{folder_name}/"]
    
    ItemsJSONL["items.jsonl<br/>(intermediate)"]
    DataJSON["data.json<br/>(final JSON)"]
    DataCSV["data.csv<br/>(final CSV)"]
    README["README.md<br/>(metadata)"]
    Messages["messages.json<br/>(conversation)"]
    
    RunsDir --> CollectedRoot
    CollectedRoot --> FolderName
    FolderName --> ItemsJSONL
    FolderName --> DataJSON
    FolderName --> DataCSV
    FolderName --> README
    FolderName --> Messages
    
    LocalRoot --> LocalFolder
    LocalFolder --> ItemsJSONL
    LocalFolder --> DataJSON
    LocalFolder --> DataCSV
    LocalFolder --> README
```

**Path Resolution**

The output directory is determined by `get_collected_dir()`:

[collector.py:73]()

The `generate_folder_name()` utility creates a human-readable folder name from the prompt:
- Converts to lowercase
- Replaces spaces with underscores
- Removes special characters
- Truncates to reasonable length

Example transformation:
- Prompt: `"Find 3 JS frameworks"`
- Folder name: `"js_frameworks"`

**Dual Output Locations**

Files are written to both:
1. **Permanent storage:** Under `~/.reverse-api/runs/collected/`
2. **Local copy:** Under `./collected/` in the current working directory

This dual-write pattern matches the behavior of Engineer Mode (see [BaseEngineer](#5.1)), providing both persistent storage for session history and convenient access for immediate use.

**Sources:** [collector.py:72-75](), [README.md:184-186]()

---

## Code Entities Reference

| Entity | Location | Purpose |
|--------|----------|---------|
| `Collector` | [collector.py:28-319]() | Main collector class orchestrating the collection workflow |
| `Collector._finalize_collection()` | [collector.py:188-265]() | Converts JSONL to JSON/CSV and generates README |
| `Collector._export_csv()` | [collector.py:267-286]() | Exports items to CSV with auto-discovered columns |
| `Collector._export_readme()` | [collector.py:288-318]() | Generates README with metadata and schema |
| `Collector._build_collector_prompt()` | [collector.py:86-115]() | Builds system prompt with JSONL output instructions |
| `CollectorUI` | [collector_ui.py:10-107]() | Terminal UI for collection progress |
| `CollectorUI.item_saved()` | [collector_ui.py:34-38]() | Displays incremental item saves |
| `CollectorUI.collection_complete()` | [collector_ui.py:79-84]() | Displays final collection summary |
| `CollectorUI.usage_summary()` | [collector_ui.py:93-106]() | Displays token usage and cost |
| `generate_folder_name()` | [utils.py]() | Generates folder name from prompt |
| `get_collected_dir()` | [utils.py]() | Resolves output directory path |
| `calculate_cost()` | [pricing.py]() | Calculates cost from token usage |

**Sources:** [collector.py:1-319](), [collector_ui.py:1-107]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/clean_build.sh](scripts/clean_build.sh)
- [src/reverse_api/__init__.py](src/reverse_api/__init__.py)
- [uv.lock](uv.lock)

</details>



This guide provides information for developers who want to contribute to or extend the `reverse-api-engineer` project. It covers development environment setup, the build system, code quality tools, version management, and the release process.

For detailed information about specific subsystems:
- **Project Structure**: See [Project Structure](#9.1)
- **Dependency Management**: See [Dependency Management](#9.2)  
- **Contributing Guidelines**: See [Contributing](#9.3)

---

## Development Environment Setup

The project uses `uv` for dependency management and `hatchling` as the build backend. All development can be done with a minimal set of commands.

### Initial Setup

```bash
# Clone the repository
git clone https://github.com/kalil0321/reverse-api-engineer.git
cd reverse-api-engineer

# Install dependencies (creates virtual environment automatically)
uv sync

# Install Playwright browsers
playwright install chromium

# Run the CLI locally
uv run reverse-api-engineer
```

The `uv sync` command reads [pyproject.toml:23-36]() and [uv.lock]() to install all core dependencies plus optional extras that are needed for development.

### Development Dependencies

Development tools are defined in [pyproject.toml:70-74]():

| Tool | Version | Purpose |
|------|---------|---------|
| `mypy` | ≥1.19.1 | Static type checking |
| `ruff` | ≥0.14.10 | Linting and formatting |

These tools are installed automatically with `uv sync` and configured in the same file.

**Sources:** [pyproject.toml:1-116](), [CONTRIBUTING.md:1-47]()

---

## Build System Architecture

The project uses a modern Python build system centered around `uv` for package management and `hatchling` for building distributions.

```mermaid
graph TB
    subgraph "Source Files"
        PyProject["pyproject.toml<br/>Project metadata & config"]
        SourceCode["src/reverse_api/<br/>Python modules"]
        UVLock["uv.lock<br/>Exact dependency versions"]
    end
    
    subgraph "Build Tools"
        UV["uv<br/>Package manager"]
        Hatchling["hatchling<br/>Build backend"]
    end
    
    subgraph "Build Artifacts"
        Wheel["dist/*.whl<br/>Wheel distribution"]
        Tarball["dist/*.tar.gz<br/>Source distribution"]
    end
    
    subgraph "Quality Tools"
        Ruff["ruff<br/>Linter & Formatter"]
        MyPy["mypy<br/>Type checker"]
    end
    
    PyProject --> UV
    UVLock --> UV
    SourceCode --> Hatchling
    PyProject --> Hatchling
    
    UV --> Hatchling
    Hatchling --> Wheel
    Hatchling --> Tarball
    
    PyProject --> Ruff
    PyProject --> MyPy
    SourceCode --> Ruff
    SourceCode --> MyPy
```

**Diagram: Build System Dependencies and Artifacts**

### Key Build Configuration

The build backend is specified in [pyproject.toml:60-62]():

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

The package is built from the `src` layout, configured in [pyproject.toml:67-68]():

```toml
[tool.hatch.build.targets.wheel]
packages = ["src/reverse_api"]
```

This ensures that only the `reverse_api` package is included in distributions, excluding tests, scripts, and other development files.

**Sources:** [pyproject.toml:60-68]()

---

## Code Quality Tools

### Ruff Configuration

Ruff is configured for both linting and formatting in [pyproject.toml:76-99](). The configuration enforces:

| Setting | Value | Description |
|---------|-------|-------------|
| `line-length` | 150 | Maximum line length for code and docstrings |
| `target-version` | py311 | Minimum Python version (3.11) |
| `select` | E, W, F, I, C, B, UP | Error categories to check |
| `max-complexity` | 25 | Maximum McCabe complexity per function |
| `quote-style` | double | Use double quotes for strings |

The selected linter categories include:
- **E/W**: pycodestyle errors and warnings
- **F**: pyflakes (undefined names, unused imports)
- **I**: isort (import sorting)
- **C**: flake8-comprehensions (list/dict comprehension improvements)
- **B**: flake8-bugbear (common bug patterns)
- **UP**: pyupgrade (modern Python idioms)

To run linting:
```bash
uv run ruff check src/
uv run ruff format src/
```

### MyPy Configuration

MyPy is configured with strict type checking in [pyproject.toml:101-115](). Key settings:

```toml
[tool.mypy]
python_version = "3.11"
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
strict_equality = true
ignore_missing_imports = true
```

This enforces:
- All functions must have type annotations
- Type checking within untyped definitions
- Strict equality checking (no implicit bool conversion)
- Missing third-party stubs are ignored

To run type checking:
```bash
uv run mypy src/reverse_api
```

**Sources:** [pyproject.toml:76-115]()

---

## Version Management System

The project uses a single-source-of-truth versioning system to avoid version drift between different files.

```mermaid
graph LR
    subgraph "Single Source"
        PyProjectVersion["pyproject.toml<br/>version = '0.3.2'"]
    end
    
    subgraph "Runtime Detection"
        InitPy["__init__.py<br/>importlib.metadata.version()"]
    end
    
    subgraph "Build Metadata"
        WheelMeta["*.whl metadata<br/>Version: 0.3.2"]
    end
    
    subgraph "CLI Display"
        CLIVersion["--version flag<br/>reverse-api-engineer 0.3.2"]
    end
    
    PyProjectVersion --> WheelMeta
    WheelMeta --> InitPy
    InitPy --> CLIVersion
    
    style PyProjectVersion fill:#f9f9f9
```

**Diagram: Single Source Version Flow**

### Version Declaration

The version is defined **only** in [pyproject.toml:3]():

```toml
version = "0.3.2"
```

### Runtime Version Detection

The [src/reverse_api/__init__.py:1-9]() module reads the version dynamically:

```python
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("reverse-api-engineer")
except PackageNotFoundError:
    __version__ = "0.0.0.dev"
```

This approach:
- **During development** (before install): Shows `0.0.0.dev`
- **After installation**: Shows the correct version from package metadata
- **Never requires manual edits** to `__init__.py`

### Updating the Version

To change the version:
1. Edit [pyproject.toml:3]() only
2. Run the clean build script (see below)
3. The new version propagates automatically

**Warning:** Never manually edit `__version__` in `__init__.py`. It will be overwritten on the next build.

**Sources:** [pyproject.toml:1-10](), [src/reverse_api/__init__.py:1-9](), [RELEASING.md:1-50]()

---

## Building and Testing

### Clean Build Process

The project includes a clean build script at [scripts/clean_build.sh:1-32]() that removes all build artifacts before building to prevent stale bytecode issues.

```mermaid
graph TB
    Start["scripts/clean_build.sh"] --> Clean1["Remove __pycache__"]
    Clean1 --> Clean2["Remove *.pyc, *.pyo"]
    Clean2 --> Clean3["Remove dist/ build/"]
    Clean3 --> Clean4["Remove *.egg-info"]
    Clean4 --> Build["uv build"]
    Build --> Wheel["dist/*.whl"]
    Build --> Tarball["dist/*.tar.gz"]
    
    style Start fill:#f9f9f9
    style Build fill:#f9f9f9
```

**Diagram: Clean Build Workflow**

The script performs:
1. **Cache removal**: Deletes all `__pycache__` directories and `.pyc` files
2. **Artifact removal**: Removes `dist/`, `build/`, and `*.egg-info` directories
3. **Build**: Runs `uv build` to create fresh distributions
4. **Display**: Lists built artifacts in `dist/`

To execute:
```bash
./scripts/clean_build.sh
```

### Local Testing

To test changes locally without publishing:

```bash
# Install in editable mode
uv pip install -e .

# Run the CLI
reverse-api-engineer

# Or run directly with uv
uv run reverse-api-engineer
```

Editable mode creates a link to your source directory, so changes take effect immediately without reinstalling.

**Sources:** [scripts/clean_build.sh:1-32](), [CONTRIBUTING.md:14-22]()

---

## Development Workflow

The following diagram shows the typical development workflow from code changes to local testing:

```mermaid
graph TB
    subgraph "Development Cycle"
        Edit["Edit source code<br/>src/reverse_api/"]
        Lint["Run ruff check/format"]
        Type["Run mypy"]
        Test["Test locally<br/>uv run reverse-api-engineer"]
        Commit["git commit"]
    end
    
    subgraph "Quality Gates"
        LintPass{{"Linting<br/>passes?"}}
        TypePass{{"Type check<br/>passes?"}}
        TestPass{{"Manual test<br/>passes?"}}
    end
    
    Edit --> Lint
    Lint --> LintPass
    LintPass -->|No| Edit
    LintPass -->|Yes| Type
    Type --> TypePass
    TypePass -->|No| Edit
    TypePass -->|Yes| Test
    Test --> TestPass
    TestPass -->|No| Edit
    TestPass -->|Yes| Commit
```

**Diagram: Development and Quality Assurance Workflow**

### Pre-Commit Checklist

Before committing code:

1. **Format code**: `uv run ruff format src/`
2. **Fix linting issues**: `uv run ruff check --fix src/`
3. **Check types**: `uv run mypy src/reverse_api`
4. **Test locally**: `uv run reverse-api-engineer` (run actual commands)
5. **Verify changes**: Ensure new functionality works as expected

**Sources:** [pyproject.toml:76-115](), [CONTRIBUTING.md:24-28]()

---

## Release Process

The release process is documented in [RELEASING.md:1-50](). The workflow ensures clean builds and consistent versioning.

### Release Steps

```mermaid
graph TB
    UpdateVersion["1. Update version<br/>in pyproject.toml"]
    UpdateChangelog["2. Update CHANGELOG.md"]
    CleanBuild["3. Run clean_build.sh"]
    Commit["4. git commit"]
    Tag["5. git tag vX.Y.Z"]
    Push["6. git push origin main"]
    PushTag["7. git push origin vX.Y.Z"]
    Publish["8. uv publish"]
    
    UpdateVersion --> UpdateChangelog
    UpdateChangelog --> CleanBuild
    CleanBuild --> Commit
    Commit --> Tag
    Tag --> Push
    Push --> PushTag
    PushTag --> Publish
    
    style UpdateVersion fill:#f9f9f9
    style CleanBuild fill:#f9f9f9
    style Publish fill:#f9f9f9
```

**Diagram: Release Process Flow**

### Publishing to PyPI

The final step uses `uv publish` to upload to PyPI:

```bash
# Set API token (or use .env file)
export UV_PUBLISH_TOKEN="pypi-..."

# Publish distributions
uv publish
```

This uploads both the wheel (`.whl`) and source distribution (`.tar.gz`) from the `dist/` directory.

### Version Tagging Convention

Git tags follow semantic versioning with a `v` prefix:

```bash
git tag v0.3.2 -m "Release v0.3.2: Description"
```

The tag message should include a brief description of changes. Detailed notes go in [CHANGELOG.md]().

**Sources:** [RELEASING.md:1-50](), [scripts/clean_build.sh:1-32]()

---

## Entry Point Configuration

The CLI is exposed via console scripts in [pyproject.toml:57-58]():

```toml
[project.scripts]
reverse-api-engineer = "reverse_api.cli:main"
```

This creates the `reverse-api-engineer` command that:
1. Imports the `main` function from [src/reverse_api/cli.py]()
2. Executes it as the entry point
3. Makes the command available system-wide after installation

When developing locally, use `uv run reverse-api-engineer` to execute without installation.

**Sources:** [pyproject.toml:57-58]()

---

## Optional Dependencies

The project defines optional extras for features that not all users need, configured in [pyproject.toml:38-50]():

| Extra | Packages | Purpose |
|-------|----------|---------|
| `agent` | `stagehand` | Agent mode with Stagehand provider |
| `pricing` | `litellm>=1.0.0` | LiteLLM pricing database integration |
| `collector` | `markdownify`, `beautifulsoup4` | Collector mode HTML parsing |

**Note:** `browser-use` must be installed separately from git as PyPI doesn't allow git dependencies in package metadata.

To install with extras:
```bash
# Install with pricing support
uv pip install -e ".[pricing]"

# Install with all extras
uv pip install -e ".[agent,pricing,collector]"
```

**Sources:** [pyproject.toml:38-50]()

---

## File Organization

The project follows Python's `src` layout to avoid import conflicts during development:

```
reverse-api-engineer/
├── src/reverse_api/          # Main package
│   ├── __init__.py           # Version declaration
│   ├── cli.py                # CLI entry point
│   ├── config.py             # Configuration management
│   ├── browser/              # Browser automation
│   ├── engineer/             # Reverse engineering engines
│   └── ...
├── scripts/                  # Build and utility scripts
│   └── clean_build.sh        # Clean build script
├── pyproject.toml            # Project metadata and config
├── uv.lock                   # Locked dependencies
└── README.md                 # User documentation
```

For detailed module organization, see [Project Structure](#9.1).

**Sources:** [pyproject.toml:67-68]()

---

## Summary

The development environment for `reverse-api-engineer` is designed for simplicity and reproducibility:

- **Package Manager**: `uv` for fast, reproducible builds
- **Build Backend**: `hatchling` for wheel/sdist generation
- **Version Management**: Single source in `pyproject.toml`
- **Code Quality**: Ruff for linting/formatting, MyPy for type checking
- **Clean Builds**: Automated script to prevent stale bytecode issues

The workflow emphasizes local testing with `uv run`, strict code quality checks, and a streamlined release process. All configuration lives in `pyproject.toml`, eliminating scattered config files.

**Sources:** [pyproject.toml:1-116](), [RELEASING.md:1-50](), [CONTRIBUTING.md:1-47]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/clean_build.sh](scripts/clean_build.sh)
- [src/reverse_api/__init__.py](src/reverse_api/__init__.py)

</details>



This document provides an overview of the `reverse-api-engineer` codebase organization, explaining the directory layout, key modules, and architectural patterns used throughout the project. This guide is intended for developers who want to understand the codebase structure to contribute, extend functionality, or debug issues.

For information about specific subsystems, see:
- Configuration system: [Configuration Management](#7.1)
- Dependency management: [Dependency Management](#9.2)
- Engineering class hierarchy: [Engineering System](#5)
- Browser automation components: [Browser System](#6)

## Package Layout

The project follows a standard Python package structure with all source code located in the `src/reverse_api/` directory. The package is distributed via PyPI as `reverse-api-engineer`, with the CLI entry point defined as `reverse-api-engineer` command that maps to `reverse_api.cli:main`.

```mermaid
graph TB
    subgraph "Repository Root"
        pyproject["pyproject.toml<br/>Project metadata & dependencies"]
        uv_lock["uv.lock<br/>Locked dependency versions"]
        changelog["CHANGELOG.md<br/>Version history"]
        readme["README.md<br/>User documentation"]
        contributing["CONTRIBUTING.md<br/>Contributor guidelines"]
        releasing["RELEASING.md<br/>Release process"]
    end
    
    subgraph "Source Code - src/reverse_api/"
        init["__init__.py<br/>Package entry, version"]
        cli_mod["cli.py<br/>CLI REPL & mode dispatch"]
        config_mod["config.py<br/>ConfigManager"]
        session_mod["session.py<br/>SessionManager"]
        utils_mod["utils.py<br/>Run ID, prompts, paths"]
        pricing_mod["pricing.py<br/>3-tier pricing system"]
        sync_mod["sync.py<br/>FileSyncWatcher"]
    end
    
    subgraph "Engineering - src/reverse_api/engineer/"
        base_eng["base.py<br/>BaseEngineer abstract base"]
        engineer["engineer.py<br/>ClaudeEngineer"]
        opencode_eng["opencode_engineer.py<br/>OpenCodeEngineer"]
        auto_eng["auto_engineer.py<br/>ClaudeAutoEngineer<br/>OpenCodeAutoEngineer"]
    end
    
    subgraph "Browser - src/reverse_api/browser/"
        manual_browser["manual.py<br/>ManualBrowser"]
        agent_browser["agent.py<br/>AgentBrowser"]
        stealth["stealth.py<br/>STEALTH_JS & configs"]
    end
    
    subgraph "UI - src/reverse_api/ui/"
        claude_ui["claude_ui.py<br/>ClaudeUI"]
        opencode_ui["opencode_ui.py<br/>OpenCodeUI"]
        collector_ui["collector_ui.py<br/>CollectorUI"]
    end
    
    subgraph "Tools - src/reverse_api/tools/"
        collector["collector.py<br/>CollectorMode"]
    end
    
    subgraph "Scripts"
        clean_build["scripts/clean_build.sh<br/>Build artifact cleanup"]
    end
    
    pyproject --> init
    cli_mod --> config_mod
    cli_mod --> session_mod
    cli_mod --> utils_mod
    cli_mod --> manual_browser
    cli_mod --> agent_browser
    cli_mod --> base_eng
    
    base_eng --> engineer
    base_eng --> opencode_eng
    engineer --> auto_eng
    opencode_eng --> auto_eng
    
    base_eng --> sync_mod
    base_eng --> pricing_mod
    
    engineer --> claude_ui
    opencode_eng --> opencode_ui
    collector --> collector_ui
```

**Sources:** [pyproject.toml:1-116](), [src/reverse_api/__init__.py:1-10](), [CHANGELOG.md:1-228]()

## Core Module Organization

### Entry Point and CLI System

The `cli.py` module serves as the single entry point for all user interactions. It implements a REPL-style interface that cycles through operational modes (Manual, Agent, Engineer, Collector, Auto) and dispatches to appropriate subsystems based on user selection and tags.

```mermaid
graph LR
    main["cli.py::main()"]
    repl["cli.py::REPL loop"]
    manual["manual_mode()"]
    agent["agent_mode()"]
    engineer["engineer_mode()"]
    collector["collector_mode()"]
    auto["auto_mode()"]
    
    main --> repl
    repl --> manual
    repl --> agent
    repl --> engineer
    repl --> collector
    repl --> auto
    
    manual --> ManualBrowser["browser/manual.py::ManualBrowser"]
    agent --> AgentBrowser["browser/agent.py::AgentBrowser"]
    engineer --> ClaudeEngineer["engineer/engineer.py::ClaudeEngineer"]
    engineer --> OpenCodeEngineer["engineer/opencode_engineer.py::OpenCodeEngineer"]
    auto --> ClaudeAutoEngineer["engineer/auto_engineer.py::ClaudeAutoEngineer"]
    auto --> OpenCodeAutoEngineer["engineer/auto_engineer.py::OpenCodeAutoEngineer"]
    collector --> CollectorMode["tools/collector.py::CollectorMode"]
```

**Sources:** [pyproject.toml:57-58]()

### Configuration and State Management

The system maintains runtime configuration and session state through two manager classes:

| Module | Class | Responsibilities | Storage |
|--------|-------|------------------|---------|
| `config.py` | `ConfigManager` | Model selection, agent provider, output language, real-time sync settings | `~/.reverse-api-engineer/config.json` |
| `session.py` | `SessionManager` | Run history, cost tracking, message storage, `/history` and `/messages` commands | `~/.reverse-api-engineer/history.json` |

Both managers follow a lazy initialization pattern, creating configuration directories and files on first use with sensible defaults.

**Sources:** [pyproject.toml:23-36]()

### Utility Functions

The `utils.py` module provides shared utility functions used across the codebase:

- `generate_run_id()`: Creates unique identifiers in format `YYYYMMDD_HHMMSS` for coordinating browser sessions, HAR files, and output directories
- `parse_prompt_and_tags()`: Extracts special tags (`@record-only`, `@codegen`, `@docs`, `@id`) from user prompts
- `resolve_latest_run()`: Parses "latest" references and retrieves the most recent run ID from session history
- Path manipulation utilities for working with output directories and HAR files

## Engineering Layer Architecture

The engineering layer uses a three-level inheritance hierarchy to progressively specialize functionality:

```mermaid
graph TB
    BaseEngineer["BaseEngineer<br/>(engineer/base.py)"]
    
    subgraph "SDK-Specific Bases"
        ClaudeBase["ClaudeEngineer Base<br/>(engineer/engineer.py)"]
        OpenCodeBase["OpenCodeEngineer Base<br/>(engineer/opencode_engineer.py)"]
    end
    
    subgraph "Auto Mode Specializations"
        ClaudeAuto["ClaudeAutoEngineer<br/>(engineer/auto_engineer.py)"]
        OpenCodeAuto["OpenCodeAutoEngineer<br/>(engineer/auto_engineer.py)"]
    end
    
    BaseEngineer -->|"inherits"| ClaudeBase
    BaseEngineer -->|"inherits"| OpenCodeBase
    
    ClaudeBase -->|"inherits"| ClaudeAuto
    OpenCodeBase -->|"inherits"| OpenCodeAuto
    
    BaseEngineer -.->|"uses"| FileSyncWatcher["sync.py::FileSyncWatcher"]
    BaseEngineer -.->|"uses"| Utils["utils.py utilities"]
    ClaudeBase -.->|"uses"| PricingCalculator["pricing.py::calculate_pricing()"]
    OpenCodeBase -.->|"uses"| PricingCalculator
```

### Inheritance Responsibilities

| Level | Class/Module | Responsibilities |
|-------|--------------|------------------|
| Base | `BaseEngineer` in `engineer/base.py` | File sync initialization, path management, prompt building, output formatting |
| SDK-Specific | `ClaudeEngineer` in `engineer/engineer.py` | Claude Agent SDK integration, UI/MessageStore, file operations, AskUserQuestion tool |
| SDK-Specific | `OpenCodeEngineer` in `engineer/opencode_engineer.py` | HTTP/SSE client, OpenCode server communication, event streaming, permission handling |
| Auto Mode | `ClaudeAutoEngineer` in `engineer/auto_engineer.py` | MCP via SDK options, browser control coordination, real-time HAR capture |
| Auto Mode | `OpenCodeAutoEngineer` in `engineer/auto_engineer.py` | MCP via HTTP POST registration, manual cleanup, dynamic tool registration |

**Sources:** [pyproject.toml:27-28]()

## Browser Automation Layer

The browser automation system provides two distinct session types with different control models:

```mermaid
graph TB
    subgraph "Browser Classes"
        ManualBrowser["ManualBrowser<br/>(browser/manual.py)"]
        AgentBrowser["AgentBrowser<br/>(browser/agent.py)"]
    end
    
    subgraph "Shared Components"
        Stealth["browser/stealth.py<br/>STEALTH_JS<br/>CHROME_ARGS<br/>USER_AGENTS"]
        ActionRecorder["browser/manual.py<br/>ActionRecorder"]
    end
    
    subgraph "External Dependencies"
        Playwright["playwright<br/>Browser automation"]
        PlaywrightStealth["playwright-stealth<br/>Evasion patches"]
        BrowserUse["browser-use<br/>bu-llm agent"]
        Stagehand["stagehand<br/>Computer Use models"]
    end
    
    ManualBrowser -.->|"imports"| Stealth
    AgentBrowser -.->|"imports"| Stealth
    ManualBrowser -->|"uses"| ActionRecorder
    
    ManualBrowser -.->|"requires"| Playwright
    ManualBrowser -.->|"requires"| PlaywrightStealth
    AgentBrowser -.->|"requires"| BrowserUse
    AgentBrowser -.->|"requires"| Stagehand
    
    ManualBrowser -->|"produces"| HAR["recording.har"]
    ManualBrowser -->|"produces"| Actions["actions.json"]
    ManualBrowser -->|"produces"| Metadata["metadata.json"]
    AgentBrowser -->|"produces"| HAR
    AgentBrowser -->|"produces"| Metadata
```

**Key Classes:**

- `ManualBrowser` in `browser/manual.py`: User-driven sessions with HAR and action recording
- `AgentBrowser` in `browser/agent.py`: AI-driven autonomous browsing with provider selection
- `ActionRecorder` in `browser/manual.py`: Console.log-based action capture with CSS selector generation
- Stealth configuration in `browser/stealth.py`: JavaScript injection (`STEALTH_JS`), Chrome arguments (`CHROME_ARGS`), user agent rotation (`USER_AGENTS`)

**Sources:** [pyproject.toml:24-25](), [pyproject.toml:39-43]()

## UI and Feedback System

The UI layer provides real-time feedback during reverse engineering operations through SDK-specific UI components:

```mermaid
graph LR
    subgraph "UI Components"
        ClaudeUI["ui/claude_ui.py<br/>ClaudeUI"]
        OpenCodeUI["ui/opencode_ui.py<br/>OpenCodeUI"]
        CollectorUI["ui/collector_ui.py<br/>CollectorUI"]
    end
    
    subgraph "Engineers"
        ClaudeEngineer["engineer/engineer.py<br/>ClaudeEngineer"]
        OpenCodeEngineer["engineer/opencode_engineer.py<br/>OpenCodeEngineer"]
        CollectorMode["tools/collector.py<br/>CollectorMode"]
    end
    
    subgraph "Terminal Libraries"
        Rich["rich<br/>Formatting & progress"]
        Questionary["questionary<br/>Interactive prompts"]
        Click["click<br/>CLI framework"]
    end
    
    ClaudeEngineer -.->|"uses"| ClaudeUI
    OpenCodeEngineer -.->|"uses"| OpenCodeUI
    CollectorMode -.->|"uses"| CollectorUI
    
    ClaudeUI -.->|"requires"| Rich
    OpenCodeUI -.->|"requires"| Rich
    CollectorUI -.->|"requires"| Rich
    
    ClaudeUI -.->|"requires"| Questionary
    OpenCodeUI -.->|"requires"| Questionary
```

Each UI class provides methods for displaying tool execution, streaming responses, error messages, cost summaries, and file sync notifications.

**Sources:** [pyproject.toml:26-29]()

## Support Systems

### Pricing System

The `pricing.py` module implements a 3-tier fallback mechanism for calculating LLM costs:

```mermaid
graph TB
    Request["Cost calculation request"]
    Tier1["Tier 1: Local pricing DB<br/>pricing.py::LOCAL_MODEL_PRICING"]
    Tier2["Tier 2: LiteLLM API<br/>pricing.py::get_litellm_pricing()"]
    Tier3["Tier 3: Default fallback<br/>Claude Sonnet 4.5 rates"]
    Result["Token cost returned"]
    
    Request --> Tier1
    Tier1 -->|"model not found"| Tier2
    Tier2 -->|"LiteLLM unavailable"| Tier3
    Tier1 -->|"found"| Result
    Tier2 -->|"found"| Result
    Tier3 --> Result
```

The system tracks input/output tokens and computes costs for both Claude and OpenCode SDKs, storing aggregate costs in session history.

**Sources:** [pyproject.toml:44-46]()

### File Synchronization

The `sync.py` module contains `FileSyncWatcher`, which uses the `watchdog` library to mirror generated code from the engineer's workspace to a local directory in real-time. The system implements debouncing (default 500ms) to prevent excessive file operations and includes callback hooks for UI feedback.

**Sources:** [pyproject.toml:34]()

### Collector Mode

The `tools/collector.py` module implements web data extraction functionality, using Claude Agent SDK's `WebFetch` and `WebSearch` tools to autonomously collect structured data based on natural language prompts. Output is exported to `items.jsonl` (incremental), JSON/CSV (final), and README documentation.

**Sources:** [pyproject.toml:47-50]()

## Architectural Patterns

### Single Source of Truth for Versioning

The project uses `pyproject.toml` as the authoritative version source. The `__init__.py` file reads the version dynamically using `importlib.metadata.version()`, eliminating the need to update version strings in multiple locations.

```python
# src/reverse_api/__init__.py pattern
from importlib.metadata import version
__version__ = version("reverse-api-engineer")
```

**Sources:** [src/reverse_api/__init__.py:3-9](), [RELEASING.md:1-50]()

### Optional Dependencies via Extras

The project uses `[project.optional-dependencies]` in `pyproject.toml` to avoid forcing all users to install heavy dependencies they may not need:

| Extra | Dependencies | Use Case |
|-------|--------------|----------|
| `agent` | `stagehand`, `browser-use` (git) | Agent mode with AI-driven browsing |
| `pricing` | `litellm>=1.0.0` | Enhanced pricing support for 100+ models |
| `collector` | `markdownify`, `beautifulsoup4` | Web data extraction and HTML parsing |

Users install extras with: `pip install 'reverse-api-engineer[agent,pricing,collector]'`

**Sources:** [pyproject.toml:38-50]()

### Run ID Coordination

The system uses `generate_run_id()` from `utils.py` to create unique identifiers that coordinate multiple artifacts:

- Browser session identification
- HAR file naming: `~/.reverse-api-engineer/runs/{run_id}/recording.har`
- Output directory: `~/.reverse-api-engineer/runs/{run_id}/scripts/`
- Session history entry in `history.json`
- Message storage for `/messages {run_id}` command

This pattern enables traceability across the entire workflow from capture to code generation.

**Sources:** [CHANGELOG.md:8-228]()

## Module Dependency Graph

```mermaid
graph TB
    subgraph "External Dependencies"
        playwright["playwright"]
        anthropic["anthropic"]
        claude_sdk["claude-agent-sdk"]
        rich["rich"]
        click["click"]
        requests["requests"]
        watchdog["watchdog"]
    end
    
    subgraph "Core Modules"
        cli["cli.py"]
        config["config.py"]
        session["session.py"]
        utils["utils.py"]
        pricing["pricing.py"]
        sync["sync.py"]
    end
    
    subgraph "Engineering"
        base_engineer["engineer/base.py"]
        engineer["engineer/engineer.py"]
        opencode_engineer["engineer/opencode_engineer.py"]
        auto_engineer["engineer/auto_engineer.py"]
    end
    
    subgraph "Browser"
        manual["browser/manual.py"]
        agent["browser/agent.py"]
        stealth["browser/stealth.py"]
    end
    
    subgraph "UI"
        claude_ui["ui/claude_ui.py"]
        opencode_ui["ui/opencode_ui.py"]
        collector_ui["ui/collector_ui.py"]
    end
    
    subgraph "Tools"
        collector["tools/collector.py"]
    end
    
    cli --> config
    cli --> session
    cli --> utils
    cli --> manual
    cli --> agent
    cli --> base_engineer
    cli --> collector
    
    base_engineer --> sync
    base_engineer --> pricing
    base_engineer --> utils
    
    engineer --> base_engineer
    engineer --> claude_ui
    opencode_engineer --> base_engineer
    opencode_engineer --> opencode_ui
    auto_engineer --> engineer
    auto_engineer --> opencode_engineer
    
    manual --> stealth
    agent --> stealth
    
    collector --> collector_ui
    
    manual -.-> playwright
    agent -.-> playwright
    engineer -.-> claude_sdk
    engineer -.-> anthropic
    cli -.-> click
    claude_ui -.-> rich
    opencode_ui -.-> rich
    collector_ui -.-> rich
    opencode_engineer -.-> requests
    sync -.-> watchdog
```

**Sources:** [pyproject.toml:23-36]()

## Build and Development Tools

### Build System

The project uses `hatchling` as the build backend, specified in `[build-system]` of `pyproject.toml`. The source code is explicitly packaged from `src/reverse_api/` via the `[tool.hatch.build.targets.wheel]` configuration.

**Sources:** [pyproject.toml:60-68]()

### Clean Build Script

The `scripts/clean_build.sh` script ensures reproducible builds by removing all cached bytecode (`__pycache__`, `*.pyc`, `*.pyo`), build artifacts (`dist/`, `build/`, `*.egg-info`), and then running `uv build`. This prevents stale bytecode issues that caused incorrect version displays in previous releases.

**Sources:** [scripts/clean_build.sh:1-32](), [CHANGELOG.md:160-165]()

### Development Dependencies

Development tools are specified in `[dependency-groups]` rather than `[project.optional-dependencies]`:

- `mypy>=1.19.1`: Static type checking with strict configuration
- `ruff>=0.14.10`: Linting and formatting (line length 150, Python 3.11 target)

Configuration for these tools is provided in `[tool.mypy]` and `[tool.ruff]` sections.

**Sources:** [pyproject.toml:70-115]()

### Dependency Management with UV

The project uses `uv` for dependency management with exact version locking via `uv.lock`. This file contains SHA256 hashes for all dependencies and their transitive dependencies, ensuring reproducible builds across environments. The `uv sync` command installs dependencies exactly as locked, and `uv publish` handles PyPI publishing.

**Sources:** [CONTRIBUTING.md:13-22]()

## File Organization Summary

| Directory/File | Purpose |
|----------------|---------|
| `src/reverse_api/` | Main package source code |
| `src/reverse_api/cli.py` | Entry point, REPL loop, mode dispatch |
| `src/reverse_api/engineer/` | Reverse engineering engine implementations |
| `src/reverse_api/browser/` | Browser automation classes and stealth configuration |
| `src/reverse_api/ui/` | Terminal UI components for feedback |
| `src/reverse_api/tools/` | Specialized tools (Collector mode) |
| `~/.reverse-api-engineer/` | User data directory (config, history, runs) |
| `~/.reverse-api-engineer/runs/{run_id}/` | Per-run artifacts (HAR, scripts, metadata) |
| `scripts/` | Build and development utilities |
| `pyproject.toml` | Project metadata, dependencies, tool configuration |
| `uv.lock` | Locked dependency versions with SHA256 hashes |

**Sources:** [pyproject.toml:1-116](), [CONTRIBUTING.md:1-47]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/clean_build.sh](scripts/clean_build.sh)
- [src/reverse_api/__init__.py](src/reverse_api/__init__.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document covers the dependency management system used by reverse-api-engineer, including package management with `uv`, dependency declaration in `pyproject.toml`, lock file mechanics, optional extras, version management, and build configuration. For information about project structure and organization, see [Project Structure](#9.1). For release procedures, the [RELEASING.md](RELEASING.md:1-50) document provides step-by-step instructions.

## Package Manager: uv

The project uses **uv** as its package manager instead of traditional pip/pip-tools. uv is a Rust-based Python package installer and resolver that provides faster dependency resolution and more reliable lock file generation.

### Key uv Features Used

- **Lock file generation**: `uv.lock` contains exact versions and SHA256 hashes for all dependencies
- **Build command**: `uv build` creates wheel and sdist distributions
- **Publish command**: `uv publish` uploads to PyPI with token authentication
- **Direct reference support**: Allows git dependencies via `tool.hatch.metadata.allow-direct-references`

The [scripts/clean_build.sh:1-32]() script demonstrates the build workflow:
- Removes Python cache files (`__pycache__`, `.pyc`, `.pyo`)
- Deletes build artifacts (`dist/`, `build/`, `*.egg-info`)
- Runs `uv build` to create clean distributions

**Sources**: [scripts/clean_build.sh:1-32](), [pyproject.toml:64-65]()

## Core Dependencies

The project defines its core dependencies in [pyproject.toml:23-36](). These are installed for all users regardless of optional features.

### Dependency Categories

| Category | Dependencies | Purpose |
|----------|--------------|---------|
| **Browser Automation** | `playwright>=1.40.0`<br/>`playwright-stealth>=1.0.0` | Playwright for browser control, stealth plugin for bot detection evasion |
| **AI/LLM Integration** | `claude-agent-sdk>=0.1.0`<br/>`anthropic>=0.40.0` | Claude Agent SDK for AI-powered reverse engineering |
| **CLI/TUI** | `click>=8.1.0`<br/>`rich>=13.0.0`<br/>`questionary>=2.0.0` | Command-line interface, rich terminal formatting, interactive prompts |
| **HTTP Clients** | `requests>=2.32.5`<br/>`aiohttp>=3.12.15` | Synchronous and asynchronous HTTP communication |
| **Support Libraries** | `brotli>=1.2.0`<br/>`watchdog>=3.0.0`<br/>`setproctitle>=1.3.0` | Compression, file watching, process identification |

### Python Version Constraint

The project requires Python 3.11 or higher: [pyproject.toml:6]()

```toml
requires-python = ">=3.11"
```

This constraint enables use of modern Python features throughout the codebase.

**Sources**: [pyproject.toml:6](), [pyproject.toml:23-36]()

## Core Dependency Architecture

```mermaid
graph TB
    subgraph "Core Dependencies"
        Playwright["playwright>=1.40.0"]
        PlaywrightStealth["playwright-stealth>=1.0.0"]
        ClaudeSDK["claude-agent-sdk>=0.1.0"]
        Anthropic["anthropic>=0.40.0"]
        Click["click>=8.1.0"]
        Rich["rich>=13.0.0"]
        Questionary["questionary>=2.0.0"]
        Requests["requests>=2.32.5"]
        Aiohttp["aiohttp>=3.12.15"]
        Brotli["brotli>=1.2.0"]
        Watchdog["watchdog>=3.0.0"]
        Setproctitle["setproctitle>=1.3.0"]
    end
    
    subgraph "Core Modules"
        ManualBrowser["ManualBrowser<br/>browser/manual.py"]
        AgentBrowser["AgentBrowser<br/>browser/agent.py"]
        ClaudeEngineer["ClaudeEngineer<br/>engineer/engineer.py"]
        OpenCodeEngineer["OpenCodeEngineer<br/>engineer/opencode_engineer.py"]
        CLI["CLI<br/>cli.py"]
        Sync["FileSyncWatcher<br/>support/sync.py"]
    end
    
    Playwright --> ManualBrowser
    PlaywrightStealth --> ManualBrowser
    Playwright --> AgentBrowser
    
    ClaudeSDK --> ClaudeEngineer
    Anthropic --> ClaudeEngineer
    Anthropic --> OpenCodeEngineer
    
    Click --> CLI
    Rich --> CLI
    Questionary --> CLI
    
    Requests --> OpenCodeEngineer
    Aiohttp --> AgentBrowser
    
    Brotli --> ManualBrowser
    Watchdog --> Sync
    Setproctitle --> CLI
    
    style Playwright fill:#f9f9f9
    style ClaudeSDK fill:#f9f9f9
    style Click fill:#f9f9f9
```

**Sources**: [pyproject.toml:23-36]()

## Optional Dependencies (Extras)

The project uses PEP 621 optional dependencies to allow users to install only the features they need. Optional extras are defined in [pyproject.toml:38-50]().

### agent Extra

```toml
[project.optional-dependencies]
agent = [
    # browser-use must be installed separately from git (PyPI doesn't allow git dependencies)
    # See installation instructions in README
    "stagehand"
]
```

**Purpose**: Enables Agent Mode with AI-driven browser automation.

**Installation**: `pip install 'reverse-api-engineer[agent]'`

**Key Components**:
- `stagehand`: Agent provider for autonomous browser interaction
- `browser-use`: Must be installed separately via `pip install git+https://github.com/browser-use/browser-use.git` due to PyPI restrictions on git dependencies

**Note**: The [pyproject.toml:40-41]() comment explicitly documents that `browser-use` cannot be listed here because PyPI doesn't allow git dependencies in published packages.

**Sources**: [pyproject.toml:38-43]()

### pricing Extra

```toml
pricing = [
    "litellm>=1.0.0",
]
```

**Purpose**: Extends the 3-tier pricing fallback system with LiteLLM integration for comprehensive LLM cost tracking across 100+ models.

**Installation**: `pip install 'reverse-api-engineer[pricing]'`

**How it Works**: The pricing system uses a three-tier fallback ([Pricing System](#7.3)):
1. Local pricing database (highest priority)
2. LiteLLM integration (if installed)
3. Default fallback to Claude Sonnet 4.5 pricing

**Sources**: [pyproject.toml:44-46]()

### collector Extra

```toml
collector = [
    "markdownify>=0.12.0",
    "beautifulsoup4>=4.12.0",
]
```

**Purpose**: Enables Collector Mode for AI-powered web data extraction.

**Installation**: `pip install 'reverse-api-engineer[collector]'`

**Components**:
- `markdownify`: Converts HTML to Markdown for LLM processing
- `beautifulsoup4`: HTML parsing for structured data extraction

**Sources**: [pyproject.toml:47-50]()

## Development Dependencies

Development dependencies are defined in a separate `[dependency-groups]` section using PEP 735 dependency groups: [pyproject.toml:70-74]()

```toml
[dependency-groups]
dev = [
    "mypy>=1.19.1",
    "ruff>=0.14.10",
]
```

### Type Checking with mypy

Configuration in [pyproject.toml:101-115]():

```toml
[tool.mypy]
python_version = "3.11"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_incomplete_defs = true
check_untyped_defs = true
disallow_untyped_decorators = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true
warn_unreachable = true
strict_equality = true
ignore_missing_imports = true
```

This strict configuration enforces comprehensive type annotations throughout the codebase.

### Code Quality with ruff

Configuration in [pyproject.toml:76-99]():

- **Line length**: 150 characters
- **Target**: Python 3.11
- **Selected rules**: pycodestyle (E/W), pyflakes (F), isort (I), flake8-comprehensions (C), flake8-bugbear (B), pyupgrade (UP)
- **Max complexity**: 25 (McCabe)

**Sources**: [pyproject.toml:70-115]()

## Lock File and Reproducibility

The [uv.lock:1-1730]() file ensures reproducible builds by locking all transitive dependencies with exact versions and SHA256 hashes.

### Lock File Structure

```
version = 1
revision = 3
requires-python = ">=3.11"
resolution-markers = [
    "python_full_version >= '3.13'",
    "python_full_version < '3.13'",
]
```

Each package entry includes:
- **name**: Package identifier
- **version**: Exact version number
- **source**: Registry URL
- **sdist**: Source distribution with URL and SHA256 hash
- **wheels**: Platform-specific wheels with URLs and SHA256 hashes
- **dependencies**: Direct dependencies with version constraints

### Example Lock Entry

From [uv.lock:19-84](), the `aiohttp` package demonstrates the comprehensive locking:

```
[[package]]
name = "aiohttp"
version = "3.12.15"
source = { registry = "https://pypi.org/simple" }
dependencies = [
    { name = "aiohappyeyeballs" },
    { name = "aiosignal" },
    { name = "attrs" },
    { name = "frozenlist" },
    { name = "multidict" },
    { name = "propcache" },
    { name = "yarl" },
]
sdist = { url = "...", hash = "sha256:...", size = 7823716 }
wheels = [
    { url = "...", hash = "sha256:...", size = 711246 },
    # ... platform-specific wheels for macOS, Linux, Windows, etc.
]
```

This ensures that:
1. The exact version `3.12.15` is installed
2. All transitive dependencies are locked
3. SHA256 hashes verify package integrity
4. Platform-specific wheels are pre-resolved

**Sources**: [uv.lock:1-7](), [uv.lock:19-84]()

## Dependency Resolution Flow

```mermaid
graph TB
    subgraph "Source Files"
        PyProject["pyproject.toml<br/>[project.dependencies]<br/>[project.optional-dependencies]"]
    end
    
    subgraph "Resolution Process"
        UVResolver["uv resolver<br/>Rust-based dependency resolver"]
        PyPI["PyPI registry<br/>https://pypi.org/simple"]
    end
    
    subgraph "Lock File"
        UVLock["uv.lock<br/>version = 1<br/>revision = 3<br/>requires-python >= 3.11"]
        
        subgraph "Locked Packages"
            CorePackages["Core: playwright, anthropic, click, etc.<br/>with exact versions + SHA256"]
            OptionalPackages["Optional: stagehand, litellm, markdownify<br/>if extras installed"]
            TransitiveDeps["Transitive: aiohappyeyeballs, attrs, etc.<br/>all dependencies resolved"]
        end
    end
    
    subgraph "Installation"
        VirtualEnv["Virtual Environment<br/>.venv/"]
        SitePackages["site-packages/<br/>installed packages"]
    end
    
    PyProject --> UVResolver
    UVResolver --> PyPI
    UVResolver --> UVLock
    
    UVLock --> CorePackages
    UVLock --> OptionalPackages
    UVLock --> TransitiveDeps
    
    UVLock --> VirtualEnv
    VirtualEnv --> SitePackages
    
    style PyProject fill:#f9f9f9
    style UVLock fill:#f9f9f9
    style SitePackages fill:#f9f9f9
```

**Sources**: [pyproject.toml:23-50](), [uv.lock:1-1730]()

## Version Management

The project implements a **single source of truth** for version management to avoid desynchronization issues.

### Version Declaration

Version is defined **only** in [pyproject.toml:3]():

```toml
[project]
name = "reverse-api-engineer"
version = "0.3.2"
```

### Dynamic Version Reading

The package reads its version dynamically using `importlib.metadata` in [src/reverse_api/__init__.py:3-9]():

```python
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("reverse-api-engineer")
except PackageNotFoundError:
    # Package is not installed, use a fallback version
    __version__ = "0.0.0.dev"
```

### Why This Approach

The [RELEASING.md:1-50]() document explains the rationale:

1. **Single update point**: Only `pyproject.toml` needs version updates
2. **No duplication**: No risk of version mismatch between files
3. **Build-time resolution**: Version is embedded in package metadata during build
4. **Development fallback**: Shows `0.0.0.dev` when package is not installed

### Version Access Pattern

```mermaid
graph LR
    subgraph "Build Time"
        PyProjectVersion["pyproject.toml<br/>version = '0.3.2'"]
        BuildBackend["hatchling build backend"]
        PackageMetadata["Package Metadata<br/>reverse_api_engineer-0.3.2.dist-info/METADATA"]
    end
    
    subgraph "Runtime"
        ImportLib["importlib.metadata.version()"]
        InitFile["__init__.py<br/>__version__"]
        CLI["cli.py<br/>--version flag"]
    end
    
    PyProjectVersion --> BuildBackend
    BuildBackend --> PackageMetadata
    PackageMetadata --> ImportLib
    ImportLib --> InitFile
    InitFile --> CLI
    
    style PyProjectVersion fill:#f9f9f9
    style PackageMetadata fill:#f9f9f9
    style CLI fill:#f9f9f9
```

**Sources**: [pyproject.toml:3](), [src/reverse_api/__init__.py:3-9](), [RELEASING.md:3-9]()

## Build System Configuration

The project uses **hatchling** as its build backend, configured in [pyproject.toml:60-68]().

### Build Backend Declaration

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

### Hatchling Configuration

```toml
[tool.hatch.metadata]
allow-direct-references = true

[tool.hatch.build.targets.wheel]
packages = ["src/reverse_api"]
```

**Key Settings**:
- `allow-direct-references`: Permits git dependencies (required for browser-use installation instructions)
- `packages`: Specifies source location as `src/reverse_api` (src-layout)

### Entry Point

The CLI entry point is declared in [pyproject.toml:57-58]():

```toml
[project.scripts]
reverse-api-engineer = "reverse_api.cli:main"
```

This creates the `reverse-api-engineer` command that calls the `main()` function in `reverse_api/cli.py`.

**Sources**: [pyproject.toml:57-68]()

## Installation Patterns

### Basic Installation

```bash
pip install reverse-api-engineer
```

Installs core dependencies only: browser automation, Claude SDK, CLI tools, HTTP clients.

### Installation with Extras

```bash
# Agent mode support
pip install 'reverse-api-engineer[agent]'

# Enhanced pricing with LiteLLM
pip install 'reverse-api-engineer[pricing]'

# Collector mode support
pip install 'reverse-api-engineer[collector]'

# Multiple extras
pip install 'reverse-api-engineer[agent,pricing,collector]'
```

### Development Installation

```bash
# Clone repository
git clone https://github.com/kalil0321/reverse-api-engineer.git
cd reverse-api-engineer

# Install with uv
uv pip install -e .

# Install with dev dependencies
uv pip install -e . --group dev
```

### Special: browser-use Installation

Due to PyPI restrictions on git dependencies, `browser-use` must be installed separately:

```bash
pip install git+https://github.com/browser-use/browser-use.git
```

This is documented in [pyproject.toml:40-41]() and should be included in installation instructions for Agent Mode.

**Sources**: [pyproject.toml:38-50]()

## Package Metadata

The [pyproject.toml:1-22]() section defines comprehensive package metadata for PyPI:

```toml
[project]
name = "reverse-api-engineer"
version = "0.3.2"
description = "A tool to capture browser traffic for API reverse engineering"
readme = "README.md"
requires-python = ">=3.11"
authors = [
    { name = "Kalil", email = "kalil0321@users.noreply.github.com" }
]
license = { text = "MIT" }
keywords = ["api", "reverse-engineering", "browser", "har", "playwright", "claude"]
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Topic :: Software Development :: Libraries :: Python Modules",
    "Topic :: Internet :: WWW/HTTP",
]
```

### Project URLs

```toml
[project.urls]
Homepage = "https://github.com/kalil0321/reverse-api-engineer"
Repository = "https://github.com/kalil0321/reverse-api-engineer"
Issues = "https://github.com/kalil0321/reverse-api-engineer/issues"
```

These URLs appear on the PyPI package page and in package metadata.

**Sources**: [pyproject.toml:1-55]()

## Clean Build Process

The [scripts/clean_build.sh:1-32]() script ensures reproducible builds by removing all cached artifacts before building:

### Cache Removal Steps

1. **Remove `__pycache__` directories**: [scripts/clean_build.sh:10]()
   - Python bytecode cache directories
   - Can contain stale `.pyc` files with outdated bytecode

2. **Delete compiled files**: [scripts/clean_build.sh:11-12]()
   - `.pyc` (compiled Python files)
   - `.pyo` (optimized compiled files)

3. **Remove build artifacts**: [scripts/clean_build.sh:16]()
   - `dist/` (distribution files)
   - `build/` (build directory)
   - `*.egg-info` (package metadata)

4. **Clean src directory**: [scripts/clean_build.sh:20]()
   - Additional `.pyc` cleanup in source tree

### Build Execution

```bash
#!/bin/bash
set -e  # Exit on error

# ... cleaning steps ...

echo "🏗️  Building package..."
uv build

echo "📦 Built files:"
ls -lh dist/
```

The script ensures:
- No stale bytecode affects the build
- Fresh distribution files are generated
- Version information is correctly embedded

**Sources**: [scripts/clean_build.sh:1-32]()

## Dependency Update Strategy

While not explicitly documented in the provided files, the dependency management system supports several update patterns:

### Minimal Version Constraints

Most dependencies use `>=` constraints (e.g., `playwright>=1.40.0`) rather than pinning exact versions. This allows:
- Bug fixes and security patches to be installed automatically
- Users to upgrade dependencies independently
- Compatibility with other packages in their environment

### Lock File Stability

The [uv.lock:1-1730]() file provides stability:
- CI/CD environments get reproducible builds
- Developers share identical environments
- Production deployments use tested dependency versions

### Update Workflow

To update dependencies:

1. **Modify pyproject.toml**: Change version constraints if needed
2. **Regenerate lock file**: Run `uv lock` to update `uv.lock`
3. **Test changes**: Verify all modes and features work
4. **Commit both files**: Ensure pyproject.toml and uv.lock stay synchronized

**Sources**: [pyproject.toml:23-50](), [uv.lock:1-1730]()

## Transitive Dependency Example

The lock file captures complex transitive dependency chains. For example, `aiohttp` depends on:

```mermaid
graph TB
    Aiohttp["aiohttp==3.12.15"]
    
    Aiohttp --> Aiohappyeyeballs["aiohappyeyeballs==2.6.1"]
    Aiohttp --> Aiosignal["aiosignal==1.4.0"]
    Aiohttp --> Attrs["attrs==25.4.0"]
    Aiohttp --> Frozenlist["frozenlist"]
    Aiohttp --> Multidict["multidict"]
    Aiohttp --> Propcache["propcache"]
    Aiohttp --> Yarl["yarl"]
    
    Aiosignal --> Frozenlist2["frozenlist"]
    Aiosignal --> TypingExt["typing-extensions<br/>(Python < 3.13)"]
    
    style Aiohttp fill:#f9f9f9
    style Aiosignal fill:#f9f9f9
```

Without the lock file, different users might get different versions of `frozenlist`, `multidict`, etc., potentially causing subtle compatibility issues. The lock file ensures everyone gets the same tested combination.

**Sources**: [uv.lock:19-98]()

## Summary

The dependency management system in reverse-api-engineer demonstrates several best practices:

1. **Modern tooling**: Uses `uv` for fast, reliable dependency resolution
2. **Modular installation**: Optional extras avoid forcing users to install unused dependencies
3. **Reproducible builds**: Lock file with SHA256 hashes ensures consistency
4. **Single source of truth**: Version defined once in `pyproject.toml`
5. **Strict typing**: Development dependencies enforce code quality
6. **Clean builds**: Script removes cache artifacts before building
7. **Git dependency handling**: Documents workarounds for PyPI limitations

This architecture balances flexibility (minimal version constraints) with stability (lock file) while keeping the dependency graph manageable through optional extras.

**Sources**: [pyproject.toml:1-115](), [uv.lock:1-1730](), [src/reverse_api/__init__.py:1-9](), [RELEASING.md:1-50](), [scripts/clean_build.sh:1-32]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [RELEASING.md](RELEASING.md)
- [pyproject.toml](pyproject.toml)
- [scripts/clean_build.sh](scripts/clean_build.sh)
- [src/reverse_api/__init__.py](src/reverse_api/__init__.py)

</details>



This page provides technical guidelines for contributing to the `reverse-api-engineer` project, including development setup, code quality standards, testing procedures, and the release process. This documentation is aimed at developers who want to fix bugs, add features, or improve the codebase.

For information about the overall project structure and architecture, see [Project Structure](#9.1). For details on dependency management, see [Dependency Management](#9.2).

---

## Development Workflow

The project follows a standard fork-and-pull-request workflow with emphasis on code quality and reproducible builds. All development uses `uv` as the package manager and follows strict linting and type-checking standards.

### Development Lifecycle

```mermaid
graph TB
    Fork["Fork Repository<br/>github.com/kalil0321/reverse-api-engineer"]
    Clone["Clone Locally<br/>git clone"]
    Setup["Development Setup<br/>uv sync + playwright install"]
    Branch["Create Feature Branch<br/>git checkout -b feature/xyz"]
    
    subgraph "Development Loop"
        Code["Write Code<br/>Implement feature/fix"]
        Lint["Run Linting<br/>uv run ruff check"]
        Type["Run Type Checking<br/>uv run mypy"]
        Test["Manual Testing<br/>uv run reverse-api-engineer"]
        Fix["Fix Issues"]
    end
    
    Commit["Commit Changes<br/>git commit -m"]
    Push["Push to Fork<br/>git push origin feature/xyz"]
    PR["Create Pull Request<br/>Target: main branch"]
    Review["Code Review<br/>Address feedback"]
    Merge["Merge to Main"]
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Branch
    Branch --> Code
    Code --> Lint
    Lint --> Type
    Type --> Test
    Test --> Fix
    Fix --> Code
    Test --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Merge
    
    style Setup fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [CONTRIBUTING.md:1-47](), [pyproject.toml:70-115]()

---

## Development Setup

### Prerequisites

The project requires Python 3.11 or later, as specified in [pyproject.toml:6](). The `uv` package manager is used for all dependency management and task execution.

**Installation Steps:**

1. **Fork and clone the repository:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/reverse-api-engineer.git
   cd reverse-api-engineer
   ```

2. **Install dependencies:**
   ```bash
   uv sync
   ```
   This installs all core dependencies from [pyproject.toml:23-36]() plus the `dev` dependency group from [pyproject.toml:70-74]() which includes `mypy` and `ruff`.

3. **Install Playwright browser:**
   ```bash
   playwright install chromium
   ```

4. **Install optional extras (as needed):**
   ```bash
   # For agent mode support
   uv sync --extra agent
   
   # For pricing system with LiteLLM
   uv sync --extra pricing
   
   # For collector mode
   uv sync --extra collector
   
   # Install all extras
   uv sync --all-extras
   ```

5. **Run the CLI locally:**
   ```bash
   uv run reverse-api-engineer
   ```

**Sources:** [CONTRIBUTING.md:6-22](), [pyproject.toml:6-50]()

---

## Code Quality Standards

The project enforces strict code quality standards using `ruff` for linting and formatting, and `mypy` for static type checking. Configuration is centralized in [pyproject.toml:76-115]().

### Linting with Ruff

```mermaid
graph LR
    subgraph "Ruff Configuration"
        LineLength["line-length = 150"]
        TargetVersion["target-version = py311"]
        Select["Selected Rules:<br/>E: pycodestyle errors<br/>W: pycodestyle warnings<br/>F: pyflakes<br/>I: isort<br/>C: comprehensions<br/>B: bugbear<br/>UP: pyupgrade"]
        Complexity["max-complexity = 25"]
        Format["Format Options:<br/>double quotes<br/>space indent"]
    end
    
    RuffCheck["uv run ruff check"]
    RuffFormat["uv run ruff format"]
    
    LineLength --> RuffCheck
    TargetVersion --> RuffCheck
    Select --> RuffCheck
    Complexity --> RuffCheck
    Format --> RuffFormat
    
    style RuffCheck fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RuffFormat fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Ruff Configuration Details:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | 150 | Maximum line length for code |
| `target-version` | py311 | Minimum Python version for syntax |
| `quote-style` | double | Use double quotes for strings |
| `indent-style` | space | Use spaces (not tabs) |
| `max-complexity` | 25 | Maximum McCabe complexity |

**Enabled Linters** from [pyproject.toml:81-89]():
- **E/W**: pycodestyle errors and warnings
- **F**: Pyflakes (unused imports, undefined names)
- **I**: isort (import ordering)
- **C**: flake8-comprehensions (list/dict comprehension issues)
- **B**: flake8-bugbear (common bugs and design issues)
- **UP**: pyupgrade (automatic Python syntax upgrades)

**Running Linting:**
```bash
# Check for issues
uv run ruff check

# Check and auto-fix
uv run ruff check --fix

# Format code
uv run ruff format
```

**Sources:** [pyproject.toml:76-99]()

### Type Checking with MyPy

The project uses strict `mypy` configuration from [pyproject.toml:101-115]() to ensure type safety:

| Setting | Value | Purpose |
|---------|-------|---------|
| `python_version` | 3.11 | Target Python version |
| `warn_return_any` | true | Warn on functions returning `Any` |
| `disallow_untyped_defs` | true | All functions must have type hints |
| `disallow_incomplete_defs` | true | Partial type hints not allowed |
| `check_untyped_defs` | true | Check even untyped function bodies |
| `disallow_untyped_decorators` | true | Decorators must be typed |
| `strict_equality` | true | Strict equality checks |
| `ignore_missing_imports` | true | Don't fail on missing stubs |

**Running Type Checking:**
```bash
uv run mypy src/reverse_api
```

**Common Type Checking Patterns:**

All functions in the codebase should follow these patterns:

```python
# Good: Fully typed function
def process_har(har_path: str, skip_patterns: list[str]) -> dict[str, Any]:
    """Process HAR file with given patterns."""
    ...

# Good: Typed method with self
def _build_prompt(self, task: str, context: dict[str, str]) -> str:
    """Build analysis prompt from task and context."""
    ...

# Bad: No type hints
def process_har(har_path, skip_patterns):
    ...
```

**Sources:** [pyproject.toml:101-115]()

---

## Code Style Guidelines

Beyond automated tooling, follow these conventions:

### Naming Conventions

| Type | Convention | Example |
|------|-----------|---------|
| Classes | PascalCase | `ClaudeEngineer`, `ManualBrowser` |
| Functions | snake_case | `generate_run_id()`, `start_sync()` |
| Constants | UPPER_SNAKE_CASE | `STEALTH_JS`, `DEFAULT_MODEL` |
| Private methods | `_snake_case` | `_build_prompt()`, `_execute_tool()` |
| Module-level | snake_case | `config_manager.py`, `utils.py` |

### Docstrings

Use descriptive docstrings for all public classes and functions:

```python
def generate_run_id() -> str:
    """Generate unique run identifier.
    
    Creates timestamp-based identifier in format: run_YYYYMMDD_HHMMSS_random
    Used to coordinate HAR files, output directories, and session history.
    
    Returns:
        Unique run identifier string
    """
    ...
```

### Import Organization

Imports are automatically organized by `ruff` with isort rules:
1. Standard library imports
2. Third-party imports
3. Local application imports

Each group separated by a blank line.

**Sources:** [pyproject.toml:76-99](), [CONTRIBUTING.md:24-28]()

---

## Testing

The project currently relies on manual testing rather than automated test suites. When making changes, manually test affected functionality:

### Manual Testing Checklist

```mermaid
graph TB
    subgraph "Core Functionality Tests"
        Manual["Manual Mode Test<br/>uv run reverse-api-engineer<br/>Select manual mode"]
        Agent["Agent Mode Test<br/>Test browser-use provider"]
        Engineer["Engineer Mode Test<br/>Test HAR reprocessing"]
        Collector["Collector Mode Test<br/>Test data collection"]
        Auto["Auto Mode Test<br/>Test MCP integration"]
    end
    
    subgraph "Feature-Specific Tests"
        Tags["Tag System<br/>@record-only, @codegen, @docs"]
        Commands["Slash Commands<br/>/settings, /history, /messages"]
        Sync["File Sync<br/>Real-time mirroring"]
        Pricing["Cost Tracking<br/>Token usage calculation"]
    end
    
    subgraph "SDK Tests"
        Claude["Claude SDK<br/>Test ClaudeEngineer"]
        OpenCode["OpenCode SDK<br/>Test OpenCodeEngineer"]
    end
    
    Manual -.-> Tags
    Agent -.-> Pricing
    Engineer -.-> Claude
    Engineer -.-> OpenCode
    Auto -.-> Sync
    
    style Manual fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Engineer fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Testing Approach:**

1. **Run the CLI locally** with `uv run reverse-api-engineer`
2. **Test the specific mode** affected by your changes
3. **Verify output files** in `~/.reverse-api/runs/`
4. **Check session history** with `/history` command
5. **Validate cost tracking** shows reasonable token counts
6. **Test error handling** with invalid inputs

**Common Test Scenarios:**

| Scenario | How to Test |
|----------|------------|
| HAR capture | Manual mode → interact with site → verify `recording.har` |
| Code generation | Engineer mode → provide HAR → check output quality |
| File sync | Enable `real_time_sync` → watch files appear locally |
| Agent browsing | Agent mode → provide task → verify completion |
| OpenAPI docs | `@docs` tag → verify OpenAPI spec validity |
| Playwright codegen | Manual mode + `@codegen` → test generated script |

**Sources:** [CONTRIBUTING.md:32-34]()

---

## Pull Request Process

### Creating a Pull Request

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Fork as Fork Repository
    participant Main as Main Repository
    participant CI as Code Review
    
    Dev->>Fork: 1. Create feature branch
    Dev->>Dev: 2. Implement changes
    Dev->>Dev: 3. Run ruff check
    Dev->>Dev: 4. Run mypy
    Dev->>Dev: 5. Test manually
    Dev->>Fork: 6. Commit and push
    Fork->>Main: 7. Create PR
    Main->>CI: 8. Review requested
    CI->>Dev: 9. Feedback provided
    Dev->>Fork: 10. Address feedback
    Fork->>Main: 11. Update PR
    CI->>Main: 12. Approve and merge
```

**PR Requirements:**

1. **Branch naming:** Use descriptive names like `feature/add-xyz`, `fix/issue-123`, `docs/improve-readme`

2. **Commit messages:** Follow conventional commit format:
   ```
   type: description
   
   Optional detailed explanation
   ```
   Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`

3. **Pre-submission checks:**
   - ✅ Code passes `ruff check`
   - ✅ Code passes `mypy` type checking
   - ✅ Functionality tested manually
   - ✅ No breaking changes (or clearly documented)

4. **PR description:** Include:
   - What the PR does
   - Why the change is needed
   - How to test the changes
   - Related issue numbers (if any)

5. **Review process:**
   - Address reviewer feedback
   - Update PR with fixes
   - Request re-review when ready

**Sources:** [CONTRIBUTING.md:30-35]()

---

## Reporting Issues

Use the GitHub issue tracker at [github.com/kalil0321/reverse-api-engineer/issues](https://github.com/kalil0321/reverse-api-engineer/issues).

### Issue Template

When reporting bugs, include:

| Information | Details |
|------------|---------|
| **Description** | Clear summary of the issue |
| **Steps to Reproduce** | Numbered list of exact steps |
| **Expected Behavior** | What should happen |
| **Actual Behavior** | What actually happened |
| **System Info** | OS, Python version, package version |
| **Error Messages** | Full stack traces and logs |
| **HAR/Config Files** | Sanitized example files (if relevant) |

**Example Issue:**

```markdown
### Description
ClaudeEngineer crashes when processing HAR files larger than 10MB

### Steps to Reproduce
1. Run `reverse-api-engineer`
2. Select engineer mode
3. Process HAR file: `~/.reverse-api/runs/run_20260115_143022/recording.har`
4. Observe crash

### Expected Behavior
Should handle large HAR files gracefully

### Actual Behavior
Raises MemoryError after 2 minutes

### System Info
- OS: macOS 14.2
- Python: 3.11.7
- Package: reverse-api-engineer==0.3.2

### Error Message
```
MemoryError: Unable to allocate 500MB for HAR processing
  File "src/reverse_api/engineer.py", line 145, in process_har
```

**Sources:** [CONTRIBUTING.md:37-42]()

---

## Release Process

The project uses a single source of truth for versioning: [pyproject.toml:3](). The version is read dynamically by [src/reverse_api/__init__.py:6]() using `importlib.metadata.version()`.

### Version Management

```mermaid
graph TB
    subgraph "Version Sources"
        PyProject["pyproject.toml:3<br/>version = '0.3.2'"]
        Init["__init__.py:6<br/>version('reverse-api-engineer')"]
    end
    
    subgraph "Runtime Contexts"
        Installed["Installed Package<br/>Reads from metadata"]
        Dev["Development Mode<br/>Falls back to '0.0.0.dev'"]
    end
    
    subgraph "Version Display"
        CLI["CLI --version Flag"]
        Import["import reverse_api<br/>reverse_api.__version__"]
    end
    
    PyProject -->|Build time| Installed
    PyProject -.->|Not found| Dev
    Installed --> Init
    Dev --> Init
    Init --> CLI
    Init --> Import
    
    style PyProject fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Versioning Principles:**

- **Single Source:** Version defined only in [pyproject.toml:3]()
- **Dynamic Loading:** [__init__.py:3-9]() reads version via `importlib.metadata.version()`
- **Development Fallback:** Returns `"0.0.0.dev"` if package not installed
- **Semantic Versioning:** Follows [semver.org](https://semver.org) (MAJOR.MINOR.PATCH)

**Sources:** [RELEASING.md:1-50](), [src/reverse_api/__init__.py:1-10](), [pyproject.toml:1-3]()

### Release Workflow

The complete release process involves version updates, changelog maintenance, clean builds, Git tagging, and PyPI publishing:

```mermaid
graph TB
    Start["Start Release Process"]
    UpdateVersion["1. Update Version<br/>Edit pyproject.toml:3"]
    UpdateChangelog["2. Update CHANGELOG.md<br/>Document changes"]
    CleanBuild["3. Clean Build<br/>./scripts/clean_build.sh"]
    
    subgraph "Clean Build Steps"
        RemovePycache["Remove __pycache__"]
        RemoveBuild["Remove dist/, build/"]
        BuildPackage["uv build"]
    end
    
    Commit["4. Commit Changes<br/>git commit -m 'release: vX.Y.Z'"]
    Tag["5. Create Git Tag<br/>git tag vX.Y.Z"]
    Push["6. Push to GitHub<br/>git push origin main<br/>git push origin vX.Y.Z"]
    Publish["7. Publish to PyPI<br/>uv publish"]
    
    Start --> UpdateVersion
    UpdateVersion --> UpdateChangelog
    UpdateChangelog --> CleanBuild
    CleanBuild --> RemovePycache
    RemovePycache --> RemoveBuild
    RemoveBuild --> BuildPackage
    BuildPackage --> Commit
    Commit --> Tag
    Tag --> Push
    Push --> Publish
    
    style CleanBuild fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Publish fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Detailed Steps:**

### 1. Update Version in `pyproject.toml`

Edit [pyproject.toml:3]():
```toml
version = "0.4.0"  # Update to new version
```

### 2. Update `CHANGELOG.md`

Add entry at top following [Keep a Changelog](https://keepachangelog.com) format:

```markdown
## [0.4.0] - 2026-01-XX

### Added
- Feature X implementation with Y integration

### Changed
- Improved Z performance by refactoring W

### Fixed
- Bug in component A when condition B occurs
```

Categories: `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`

### 3. Run Clean Build Script

Execute [scripts/clean_build.sh:1-32]() to remove stale artifacts:

```bash
./scripts/clean_build.sh
```

This script:
1. Removes all `__pycache__` directories
2. Deletes `*.pyc` and `*.pyo` files
3. Removes `dist/`, `build/`, `*.egg-info`
4. Runs `uv build` to create fresh distribution

**Why Clean Build?** Prevents publishing packages with stale bytecode that reference old version numbers, as happened in releases 0.2.3-0.2.5 (see [CHANGELOG.md:156-164]()).

### 4. Commit Changes

```bash
git add pyproject.toml CHANGELOG.md
git commit -m "release: v0.4.0 - Feature X and improvements"
```

### 5. Create Git Tag

```bash
git tag v0.4.0 -m "Release v0.4.0: Feature X and improvements"
```

### 6. Push to GitHub

```bash
git push origin main
git push origin v0.4.0
```

### 7. Publish to PyPI

Requires `UV_PUBLISH_TOKEN` environment variable:

```bash
# Load token from .env file
source .env

# Or export manually
export UV_PUBLISH_TOKEN="pypi-your-token-here"

# Publish
uv publish
```

The `uv publish` command uploads distribution files from `dist/` to PyPI.

**Sources:** [RELEASING.md:11-42](), [scripts/clean_build.sh:1-32](), [CHANGELOG.md:156-164]()

---

## Release History and Versioning Strategy

The project follows semantic versioning with a clear changelog tracking all changes:

### Version Number Scheme

```mermaid
graph LR
    Version["Version: X.Y.Z"]
    
    subgraph "Semantic Versioning"
        Major["X: MAJOR<br/>Breaking changes"]
        Minor["Y: MINOR<br/>New features"]
        Patch["Z: PATCH<br/>Bug fixes"]
    end
    
    Version --> Major
    Version --> Minor
    Version --> Patch
    
    subgraph "Examples"
        Ex1["0.1.0 → 0.2.0<br/>Added Agent Mode"]
        Ex2["0.2.9 → 0.3.0<br/>Added Collector Mode"]
        Ex3["0.3.1 → 0.3.2<br/>Fixed banner display"]
    end
    
    Minor -.-> Ex1
    Minor -.-> Ex2
    Patch -.-> Ex3
```

### Recent Release Summary

| Version | Date | Key Changes |
|---------|------|-------------|
| 0.3.2 | 2026-01-15 | Update notifications, README improvements |
| 0.3.1 | 2026-01-15 | Chrome Extension (WIP), OpenCode fixes |
| 0.3.0 | 2026-01-10 | Collector Mode, @docs tag, JS/TS client generation |
| 0.2.10 | 2026-01-03 | Claude Code Plugin, example API clients |
| 0.2.9 | 2025-12-30 | Real-time file sync, MCP browser integration |
| 0.2.8 | 2025-12-28 | 3-tier pricing fallback, LiteLLM integration |
| 0.2.7 | 2025-12-27 | Single source of truth versioning |

**Major Milestones:**

- **0.3.x series**: Focus on output diversity (Collector Mode, OpenAPI docs, Playwright codegen)
- **0.2.x series**: SDK expansion (OpenCode support, multi-provider agents, pricing system)
- **0.1.0**: Initial release with core functionality

**Sources:** [CHANGELOG.md:1-227](), [pyproject.toml:3]()

---

## Development Dependencies and Tooling

The project uses a focused set of development tools defined in [pyproject.toml:70-74]():

```mermaid
graph TB
    subgraph "Dev Dependencies"
        DevGroup["[dependency-groups]<br/>dev"]
        MyPy["mypy>=1.19.1<br/>Static type checking"]
        Ruff["ruff>=0.14.10<br/>Linting + Formatting"]
    end
    
    subgraph "Installation"
        UVSync["uv sync<br/>Install all deps + dev group"]
    end
    
    subgraph "Usage"
        RunMyPy["uv run mypy src/reverse_api<br/>Type check"]
        RunRuffCheck["uv run ruff check<br/>Lint code"]
        RunRuffFormat["uv run ruff format<br/>Format code"]
    end
    
    DevGroup --> MyPy
    DevGroup --> Ruff
    DevGroup --> UVSync
    
    UVSync --> RunMyPy
    UVSync --> RunRuffCheck
    UVSync --> RunRuffFormat
    
    style UVSync fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Development Workflow Integration:**

| Tool | Purpose | Configuration | Command |
|------|---------|---------------|---------|
| `mypy` | Type checking | [pyproject.toml:101-115]() | `uv run mypy src/reverse_api` |
| `ruff` | Linting | [pyproject.toml:76-93]() | `uv run ruff check` |
| `ruff` | Formatting | [pyproject.toml:95-99]() | `uv run ruff format` |
| `uv` | Package management | [pyproject.toml:1-69]() | `uv sync`, `uv build` |

**Sources:** [pyproject.toml:70-115]()

---

## Package Metadata and Distribution

The project uses modern Python packaging with `hatchling` as the build backend:

### Build Configuration

Key settings from [pyproject.toml:57-68]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `project.scripts` | `reverse-api-engineer = "reverse_api.cli:main"` | CLI entry point |
| `build-system.requires` | `["hatchling"]` | Build backend |
| `build-system.build-backend` | `hatchling.build` | Build system |
| `hatch.build.targets.wheel.packages` | `["src/reverse_api"]` | Source directory |
| `hatch.metadata.allow-direct-references` | `true` | Allows git dependencies |

### Project URLs

Defined in [pyproject.toml:52-55]():

- **Homepage:** [github.com/kalil0321/reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer)
- **Repository:** [github.com/kalil0321/reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer)
- **Issues:** [github.com/kalil0321/reverse-api-engineer/issues](https://github.com/kalil0321/reverse-api-engineer/issues)

### Package Classifiers

From [pyproject.toml:12-22](), indicating:
- Development Status: Alpha
- License: MIT
- Python versions: 3.11, 3.12, 3.13
- Topic: Software Development Libraries, WWW/HTTP

**Sources:** [pyproject.toml:1-69]()

---

## Contributing Checklist

Before submitting a pull request, verify:

**Code Quality:**
- [ ] Code passes `uv run ruff check` without errors
- [ ] Code passes `uv run mypy src/reverse_api` without errors
- [ ] All functions have type hints
- [ ] All public functions have docstrings
- [ ] Imports are properly organized

**Testing:**
- [ ] Changes tested manually with `uv run reverse-api-engineer`
- [ ] Affected modes tested (manual/agent/engineer/collector/auto)
- [ ] Output files verified in `~/.reverse-api/runs/`
- [ ] No regressions in existing functionality

**Documentation:**
- [ ] CHANGELOG.md updated (if applicable)
- [ ] README.md updated (if user-facing changes)
- [ ] Code comments added for complex logic

**Git:**
- [ ] Commit messages follow conventional format
- [ ] Branch has descriptive name
- [ ] PR description explains what/why/how
- [ ] No merge conflicts with main

**For Releases Only:**
- [ ] Version updated in pyproject.toml
- [ ] CHANGELOG.md has new release entry
- [ ] Clean build executed: `./scripts/clean_build.sh`
- [ ] Git tag created and pushed
- [ ] Package published to PyPI

**Sources:** [CONTRIBUTING.md:1-47](), [RELEASING.md:1-50](), [pyproject.toml:76-115]()