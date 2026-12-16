<!-- source: DeepWiki mcp.deepwiki.com · repo kalil0321/reverse-api-engineer · page 4 Architecture Overview · fetched 2026-11-16 -->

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

