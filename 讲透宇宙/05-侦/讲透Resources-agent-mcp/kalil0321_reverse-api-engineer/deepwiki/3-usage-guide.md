<!-- source: DeepWiki mcp.deepwiki.com · repo kalil0321/reverse-api-engineer · page 3 Usage Guide · fetched 2026-11-16 -->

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

