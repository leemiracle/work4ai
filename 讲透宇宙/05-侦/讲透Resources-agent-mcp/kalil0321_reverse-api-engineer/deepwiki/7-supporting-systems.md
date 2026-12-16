<!-- source: DeepWiki mcp.deepwiki.com · repo kalil0321/reverse-api-engineer · page 7 Supporting Systems · fetched 2026-11-16 -->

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

