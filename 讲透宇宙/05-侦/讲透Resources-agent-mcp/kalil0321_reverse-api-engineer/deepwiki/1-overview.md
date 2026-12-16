<!-- source: DeepWiki mcp.deepwiki.com · repo kalil0321/reverse-api-engineer · page 1 Overview · fetched 2026-11-16 -->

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

