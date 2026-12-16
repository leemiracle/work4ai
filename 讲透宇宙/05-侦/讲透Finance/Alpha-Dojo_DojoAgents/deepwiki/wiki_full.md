# Page: DojoAgents Overview

# DojoAgents Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/imgs/structure.png](docs/imgs/structure.png)
- [dojoagents/dashboard/web/src/assets/images/logo-dark.svg](dojoagents/dashboard/web/src/assets/images/logo-dark.svg)
- [dojoagents/dashboard/web/src/i18n/messages/en.ts](dojoagents/dashboard/web/src/i18n/messages/en.ts)
- [dojoagents/dashboard/web/src/i18n/messages/zh.ts](dojoagents/dashboard/web/src/i18n/messages/zh.ts)
- [dojoagents/tools/af_unix_asyncio_compat.py](dojoagents/tools/af_unix_asyncio_compat.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



DojoAgents is a full-market AI agent framework specifically engineered for personal investment and portfolio management. Unlike traditional financial dashboards that provide static data visualization, DojoAgents deploys an autonomous **Agent Loop** engine capable of multi-step reasoning, cross-market analysis, and dynamic portfolio diagnosis [README.md:28-31]().

The system bridges the gap between individual investors and institutional-grade tools by providing a unified interface to fundamental data, technical indicators, and automated research pipelines [README.md:41-47]().

## System Architecture

DojoAgents is built on a seven-layer architecture that spans from user interfaces to core infrastructure [README.md:32-39]().

```mermaid
graph TD
    subgraph UI ["1. Presentation Layer"]
        CLI["dojoagents CLI"]
        WEB["React Dashboard (alphadojo-web)"]
        GW["Chat Gateways (WeChat/Telegram)"]
    end

    subgraph ORCH ["2. Orchestration & Runtime"]
        AL["AgentLoop (strands-agents)"]
        RT["Runtime"]
        PM["PluginManager"]
    end

    subgraph LOGIC ["3. Intelligence & Skills"]
        SK["SkillManager"]
        MEM["MemoryManager"]
        LLM["LLM Providers (OpenAI/Gemini)"]
    end

    subgraph EXEC ["4. Execution & Tools"]
        TS["ToolRegistry"]
        SB["Sandbox (Python Execution)"]
        MCP["MCP Tool Bridge"]
    end

    subgraph DATA ["5. Data & Services"]
        DG["DojoDataGateway"]
        PS["PortfolioService"]
        KS["KlineStore"]
    end

    subgraph INFRA ["6. Infrastructure"]
        CS["ConfigStore (~/.dojo/agents.yaml)"]
        SS["SessionStore (SQLite/Local)"]
    end

    UI --> ORCH
    ORCH --> LOGIC
    ORCH --> EXEC
    EXEC --> DATA
    DATA --> INFRA
```
**Sources:** [README.md:32-39](), [pyproject.toml:14-34](), [README_ZH.md:190-198]()

## Primary Use Cases

DojoAgents is designed to handle complex financial workflows that require both data retrieval and logical deduction:

1.  **Daily Market Overview:** Aggregates global market movers, sector rankings, and volume shifts across A-shares, US equities, and HK stocks [README.md:61-66]().
2.  **News Impact Analysis:** Decomposes breaking news to identify affected supply chains and specific tickers using sector taxonomy [README.md:75-80]().
3.  **Portfolio Diagnosis:** Uses multimodal models to analyze holdings from screenshots, identifying over-concentration and risk exposure [README.md:89-94]().
4.  **Simulated Portfolio Management:** Generates optimized watchlist recommendations and tracks performance attribution (NAV, Sharpe, Max Drawdown) [README.md:103-106]().

## Major Subsystems

### Agent Loop and Runtime
The core reasoning engine is the `AgentLoop`, which manages multi-turn conversations and tool orchestration. It utilizes a `Runtime` to wire together LLM providers, tools, and session memory.
*   For details, see [Runtime and Agent Loop](#2.1).

### Tool and Sandbox System
DojoAgents employs a robust tool system including a `ToolRegistry` for financial domain tools and an `execute_code` tool that runs in a secure sandbox. It also supports the **Model Context Protocol (MCP)** for extending agent capabilities.
*   For details, see [Tool System](#3).

### Dashboard and Data Services
The system includes a FastAPI backend and a React SPA (Dojo Dashboard). The backend provides the `DojoDataGateway` for accessing market data and the `PortfolioService` for managing user holdings.
*   For details, see [Dashboard: Backend](#4) and [Dashboard: Frontend](#5).

### Plugin and Skill System
The framework is highly extensible through a `DojoPluginRegistry` and a `SkillManager`. Skills are reusable programmatic workflows (e.g., "writing-plans") that inject specific logic into the agent's context.
*   For details, see [Plugin System](#6) and [Skills and Memory](#7).

## Mapping Language to Code

The following diagrams bridge high-level system concepts to specific code entities within the repository.

### Agent Execution Bridge
This diagram maps the abstract "Thinking" process to the classes responsible for execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'Analyze my portfolio'"]
        Plan["Step-by-step Plan"]
    end

    subgraph "Code Entity Space"
        AL["AgentLoop [strands-agents]"]
        RT["Runtime.from_config_store()"]
        TS["ToolSpec / ToolRegistry"]
        EC["execute_code (dojoagents/tools/code_executor.py)"]
    end

    UserPrompt --> AL
    AL --> RT
    RT --> Plan
    Plan --> TS
    TS --> EC
```
**Sources:** [README.md:43-47](), [pyproject.toml:26-27](), [dojoagents/cli/main.py:38]()

### Configuration and Setup Bridge
This diagram maps user configuration files to the internal management classes.

```mermaid
graph LR
    subgraph "File System"
        YAML["~/.dojo/agents.yaml"]
        DB["~/.dojo/agents/sessions.db"]
    end

    subgraph "Code Entity Space"
        CS["ConfigStore (dojoagents/core/config.py)"]
        SM["DojoAgentSessionManager"]
        LLM["LLMConfig / AgentConfig"]
    end

    YAML --> CS
    CS --> LLM
    DB --> SM
```
**Sources:** [README.md:182-188](), [README_ZH.md:182-188]()

## Next Steps

To get started with DojoAgents, follow these guides:
*   [Getting Started](#1.1) — Installation via `uv` or `npm` and initial configuration.
*   [Configuration Reference](#1.2) — Detailed schema for `agents.yaml`.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/en/reference/cli.md](docs/site/en/reference/cli.md)
- [docs/site/en/reference/dashboard-api.md](docs/site/en/reference/dashboard-api.md)
- [docs/site/zh/reference/cli.md](docs/site/zh/reference/cli.md)
- [docs/site/zh/reference/dashboard-api.md](docs/site/zh/reference/dashboard-api.md)
- [dojoagents/cli/main.py](dojoagents/cli/main.py)
- [dojoagents/cli/model_setup.py](dojoagents/cli/model_setup.py)
- [dojoagents/cli/tasks.py](dojoagents/cli/tasks.py)
- [dojoagents/cli/tasks_client.py](dojoagents/cli/tasks_client.py)
- [dojoagents/dashboard/agent_runs.py](dojoagents/dashboard/agent_runs.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/test_agent_run_manager.py](tests/test_agent_run_manager.py)
- [tests/test_cli_tasks.py](tests/test_cli_tasks.py)
- [tests/test_cli_tasks_client.py](tests/test_cli_tasks_client.py)

</details>



This page provides a technical guide for installing, configuring, and running DojoAgents for the first time. It covers the CLI entry point, the automated model configuration wizard, and the initial execution flow.

## 1. Installation and Dependencies

DojoAgents is built with Python 3.11+ and utilizes a modern stack for both the agent runtime and the dashboard interface.

### Prerequisites
- **Python**: `>=3.11` [pyproject.toml:13-13]()
- **Node.js & npm**: Required for building the dashboard frontend (contained in `dojoagents.dashboard.web`).
- **Package Manager**: Recommended to use `uv` or `pip`.

### Dependency Overview
The system relies on several core libraries:
- **Agent Framework**: `strands-agents` and `strands-agents-tools` [pyproject.toml:26-27]().
- **Financial Intelligence**: `dojosdk` (for market data) and `exchange-calendars` [pyproject.toml:28-29]().
- **Web Backend**: `fastapi` and `uvicorn` [pyproject.toml:16-17]().
- **Data Processing**: `pandas` and `pyarrow` [pyproject.toml:21-22]().

```bash
# Install core dependencies
pip install -r requirements.txt

# Install dev dependencies (optional)
pip install "dojoagents[dev]"
```

Sources: [pyproject.toml:5-34](), [requirements.txt:1-25]()

---

## 2. Initial Configuration

DojoAgents stores its configuration in a YAML file, typically located at `~/.dojo/agents.yaml`. This file governs LLM providers, agent personas, sandbox settings, and dashboard parameters.

### Configuration Wizard
The easiest way to set up your first model is via the interactive CLI wizard:

```bash
dojoagents model
```

This command invokes `configure_model_connection` [dojoagents/cli/model_setup.py:42-42](), which:
1.  **Selects a Provider**: Offers presets for OpenAI, Anthropic, Gemini, DeepSeek, GLM, MiniMax, and Kimi [dojoagents/cli/model_setup.py:12-20]().
2.  **Probes Endpoints**: Attempts to verify the `base_url` and list available models via the `/models` endpoint [dojoagents/cli/model_setup.py:23-39]().
3.  **Persists Settings**: Saves the chosen `api_key`, `base_url`, and `model` into the `llm_provider` section of the YAML file [dojoagents/cli/model_setup.py:125-143]().

### Data Flow: CLI to Config
The following diagram illustrates how the CLI interacts with the `ConfigStore` to establish the system state.

**Figure 1: Configuration Initialization Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as "dojoagents.cli.main:main"
    participant Setup as "dojoagents.cli.model_setup:configure_model_connection"
    participant Store as "dojoagents.config.loader:ConfigStore"
    participant FS as "~/.dojo/agents.yaml"

    User->>CLI: dojoagents model
    CLI->>Setup: invoke
    Setup->>Store: raw()
    Store->>FS: read existing
    Setup->>User: Prompt for Provider/API Key
    User-->>Setup: Input credentials
    Setup->>Store: save_raw(updated_dict)
    Store->>FS: write to disk
    Setup->>User: Success Message
```
Sources: [dojoagents/cli/main.py:75-76](), [dojoagents/cli/model_setup.py:42-147]()

---

## 3. Launching the Dashboard

The DojoAgents Dashboard is a FastAPI application that serves both a REST API and a React SPA.

### Starting the Server
```bash
dojoagents dashboard --host 127.0.0.1 --port 8765
```

This command triggers `create_dashboard_app` [dojoagents/dashboard/server.py](), which initializes the `Runtime` from the default configuration [dojoagents/cli/main.py:158-159]().

### Internal Components
When the dashboard starts, it initializes several key services:
- **AgentRunManager**: Manages the lifecycle of background agent tasks [dojoagents/dashboard/agent_runs.py:130-130]().
- **FinancialDomainRegistry**: Orchestrates access to market data tools [dojoagents/cli/tasks.py:174-175]().
- **Uvicorn**: Runs the ASGI app factory [dojoagents/cli/main.py:159-159]().

Sources: [dojoagents/cli/main.py:29-32](), [dojoagents/cli/main.py:157-160](), [dojoagents/dashboard/agent_runs.py:130-145]()

---

## 4. Running the First Query

You can interact with the agent either through the web dashboard or directly via the CLI for testing.

### Local CLI Chat
To run a quick query without the dashboard:
```bash
dojoagents chat "What is the current trend for NVDA?" --market stock --symbols NVDA
```

### Execution Logic
1.  **Runtime Creation**: `Runtime.from_default_config()` is called [dojoagents/cli/main.py:95-95]().
2.  **Quant Context**: If `--market` and `--symbols` are provided, a `QuantContext` is instantiated [dojoagents/cli/main.py:97-102]().
3.  **Agent Run**: The message is passed to `runtime.agent.run()` [dojoagents/cli/main.py:103-110]().

### Request Processing Architecture
The diagram below bridges the Natural Language input to the internal Code Entities that process it.

**Figure 2: Request Processing Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["'What is the current trend for NVDA?'"]
    end

    subgraph "Code Entity Space"
        CLI["dojoagents.cli.main:_run_chat"]
        Req["dojoagents.agent.models:ChatRequest"]
        Quant["dojoagents.quant.context:QuantContext"]
        RT["dojoagents.agent.runtime:Runtime"]
        AL["dojoagents.agent.loop:AgentLoop"]
        ES["dojoagents.agent.events:AgentEventSink"]
    end

    Input --> CLI
    CLI --> Req
    CLI --> Quant
    Req --> AL
    Quant --> Req
    RT --> AL
    AL --> ES
    ES -- "Streaming Events" --> CLI
```
Sources: [dojoagents/cli/main.py:94-112](), [dojoagents/agent/models.py:10-11](), [dojoagents/dashboard/agent_runs.py:176-176]()

---

## 5. Summary of CLI Entry Points

The `dojoagents` command is the primary entry point, defined in `pyproject.toml` [pyproject.toml:37-38]().

| Command | Function | Purpose |
| :--- | :--- | :--- |
| `chat` | `_run_chat` | Interactive local agent session [dojoagents/cli/main.py:22-28]() |
| `dashboard` | `create_dashboard_app` | Launch the web interface [dojoagents/cli/main.py:29-32]() |
| `model` | `configure_model_connection` | Interactive model setup wizard [dojoagents/cli/main.py:75-76]() |
| `tasks run` | `run_tasks_command` | Execute automated pipelines (e.g., daily market events) [dojoagents/cli/tasks.py:32-51]() |
| `sessions export`| `_run_sessions` | Export chat history to JSONL/Markdown [dojoagents/cli/main.py:33-44]() |

Sources: [dojoagents/cli/main.py:18-91](), [dojoagents/cli/tasks.py:28-51]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/schemas/agent.py](dojoagents/dashboard/schemas/agent.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/dashboard/web/.gitignore](dojoagents/dashboard/web/.gitignore)
- [dojoagents/dashboard/web/src/agent/AgentModelContext.tsx](dojoagents/dashboard/web/src/agent/AgentModelContext.tsx)
- [dojoagents/dashboard/web/src/components/settings/SettingsModal.css](dojoagents/dashboard/web/src/components/settings/SettingsModal.css)
- [dojoagents/dashboard/web/src/components/settings/SettingsModal.tsx](dojoagents/dashboard/web/src/components/settings/SettingsModal.tsx)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [tests/test_dashboard_config_update.py](tests/test_dashboard_config_update.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The DojoAgents system is governed by a centralized configuration model defined in `agents.yaml` (typically located at `~/.dojo/agents.yaml`). This configuration drives the behavior of the LLM providers, the agentic reasoning loop, sandboxed tool execution, and the financial data dashboard.

## Configuration Architecture

The configuration is managed by the `ConfigStore` class, which handles loading, environment variable expansion, and deep-merging of defaults.

### ConfigStore and Loading Logic
The `ConfigStore` [dojoagents/config/loader.py:18]() loads the YAML file and converts it into a structured `AgentsConfig` dataclass. The loading process follows these steps:
1.  **File Loading**: Reads the YAML from the specified path.
2.  **Environment Expansion**: Uses `_expand_env` [dojoagents/config/loader.py:65-72]() to replace patterns like `${VAR_NAME}` with actual system environment variables.
3.  **Deep Merging**: Merges user-defined values over system defaults using `_deep_merge` [dojoagents/config/loader.py:55-62]().
4.  **Model Validation**: Instantiates a hierarchy of frozen dataclasses defined in `dojoagents/config/models.py`.

### Data Flow: Config to Runtime
The following diagram illustrates how the `ConfigStore` populates the system components during the `Runtime.from_config_store` initialization.

**Configuration Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (agents.yaml)"
        YAML["agents.yaml"]
        ENV["Environment Variables"]
    end

    subgraph "Code Entity Space (Python Classes)"
        CS["ConfigStore (loader.py)"]
        AC["AgentsConfig (models.py)"]
        RT["Runtime (runtime.py)"]
        AL["AgentLoop (loop.py)"]
        TR["ToolRegistry (registry.py)"]
    end

    YAML --> CS
    ENV --> CS
    CS -- "snapshot()" --> AC
    AC -- "config" --> RT
    AC -- "agent_cfg" --> AL
    AC -- "sandbox_cfg" --> TR
    RT -- "from_config_store()" --> AL
```
**Sources:** [dojoagents/config/loader.py:18-128](), [dojoagents/agent/runtime.py:51-180]()

---

## Schema Reference

### LLMConfig and LLMProviderConfig
Defines the available AI backends. The system supports OpenAI-compatible APIs and native Google Gemini integration.

| Field | Type | Description |
| :--- | :--- | :--- |
| `default` | `str` | The key of the provider to use by default. |
| `providers` | `dict` | A map of `LLMProviderConfig` objects. |

**LLMProviderConfig Attributes:**
*   `model`: The specific model string (e.g., `gpt-4o`, `claude-3-5-sonnet`).
*   `api_key_env`: Name of the environment variable containing the API key.
*   `api_key`: Direct API key (redacted in UI). [dojoagents/config/loader.py:100-102]()
*   `base_url`: Custom endpoint for local LLMs (Ollama) or proxies.

**Sources:** [dojoagents/config/models.py:11-25]()

### AgentConfig
Controls the core `AgentLoop` reasoning parameters.

*   `max_iterations`: Hard limit on the number of tool-use cycles (default: 100). [dojoagents/config/models.py:30]()
*   `enable_context_compression`: If true, summarizes or prunes history when tokens exceed threshold. [dojoagents/config/models.py:36]()
*   `compression_threshold_ratio`: Percentage of context window used before triggering compression (default: 0.8). [dojoagents/config/models.py:37]()
*   `default_skills`: List of skills loaded by default (e.g., `dojo-quant-analyst`). [dojoagents/config/models.py:42]()

**Sources:** [dojoagents/config/models.py:28-43]()

### SandboxConfig
Defines the security boundaries for the `execute_code` and `terminal` tools.

*   `allowed_roots`: List of directories the agent can read/write. Defaults to `["${PWD}", "/tmp"]`. [dojoagents/config/models.py:47]()
*   `allow_network`: Boolean to permit/block outbound network calls from agent scripts. [dojoagents/config/models.py:48]()
*   `timeout_seconds`: Max execution time for a single tool call. [dojoagents/config/models.py:50]()

**Sources:** [dojoagents/config/models.py:46-51]()

### WebToolsConfig
Configures the `web_search` and `web_extract` capabilities.

*   `search_backend`: Supports `ddgs` (DuckDuckGo), `tavily`, `exa`, etc. [dojoagents/config/models.py:55]()
*   `max_extract_urls`: Maximum number of pages to crawl per search. [dojoagents/config/models.py:60]()
*   `summary_threshold_chars`: Length at which extracted content is summarized to save context. [dojoagents/config/models.py:62]()

**Sources:** [dojoagents/config/models.py:54-65]()

### SchedulerConfig & GatewayConfig
*   **Scheduler**: Manages `APScheduler` jobs for market data refreshes. Defaults to `Asia/Shanghai` timezone. [dojoagents/config/models.py:90-93]()
*   **Gateway**: Enables platform adapters like WeChat or Telegram. [dojoagents/config/models.py:97-99]()

---

## Settings UI and Runtime Syncing

The Dashboard provides a **Settings Modal** [dojoagents/dashboard/web/src/components/settings/SettingsModal.tsx:1]() that allows users to modify these configurations without manually editing YAML.

### Runtime Syncing Mechanism
When a user updates settings in the UI, the backend performs a "hot sync" to update the live agent without a full restart.
1.  **PUT /api/config**: The dashboard sends updated JSON to the server. [tests/test_dashboard_config_update.py:74]()
2.  **Deep Merge & Save**: `ConfigStore` merges the changes and writes back to `agents.yaml`. [tests/test_dashboard_config_update.py:82]()
3.  **Runtime Sync**: `_sync_runtime_agent_from_config` [dojoagents/dashboard/server.py:91-143]() is called to:
    *   Re-resolve the LLM provider.
    *   Update the `llm_provider` implementation in `AgentLoop`.
    *   Update token caps and context window sizes in the live `agent.config`.

**Settings Update Sequence**
```mermaid
sequenceDiagram
    participant UI as SettingsModal (React)
    participant API as server.py (FastAPI)
    participant CS as ConfigStore
    participant RT as Runtime
    participant AL as AgentLoop

    UI->>API: PUT /api/config {agent: {max_iterations: 20}}
    API->>CS: update_config(payload)
    CS->>CS: _deep_merge()
    CS->>YAML: write_text()
    API->>RT: _sync_runtime_agent_from_config(runtime)
    RT->>AL: update agent.config.max_iterations
    AL-->>UI: 200 OK (Updated Config)
```
**Sources:** [dojoagents/dashboard/server.py:91-143](), [dojoagents/config/loader.py:55-62](), [tests/test_dashboard_config_update.py:62-87]()

### Sensitive Data Handling
To prevent leaking API keys, the `ConfigStore` and API routers implement redaction. When the config is requested via `GET /api/config`, any field named `api_key` is replaced with `***` [tests/test_dashboard_config_update.py:150-175](). Similarly, internal metadata like `thought_signature` is redacted using `_redact_provider_metadata` [dojoagents/agent/providers.py:10-21]().

**Sources:** [dojoagents/agent/providers.py:10-21](), [tests/test_dashboard_config_update.py:150-175]()

---

# Page: Core Agent Architecture

# Core Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/imgs/structure.png](docs/imgs/structure.png)
- [dojoagents/agent/dashboard_tool_protocol.py](dojoagents/agent/dashboard_tool_protocol.py)
- [dojoagents/agent/loop.py](dojoagents/agent/loop.py)
- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/dashboard/web/src/assets/images/logo-dark.svg](dojoagents/dashboard/web/src/assets/images/logo-dark.svg)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [dojoagents/tools/af_unix_asyncio_compat.py](dojoagents/tools/af_unix_asyncio_compat.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The DojoAgents core architecture is designed as a high-performance, multi-turn reasoning stack that bridges high-level investment intent with institutional-grade financial tools. At its center is the **Agent Loop**, a cognitive engine that manages conversation state, tool orchestration, and context optimization.

## System Overview

The runtime wires together several independent subsystems into a unified execution context. This allows the agent to maintain "portfolio awareness" while executing complex, multi-step financial analyses.

### High-Level Component Interaction
The following diagram illustrates how a request flows from a user interface through the `Runtime` and `AgentLoop` to interact with external tools and LLM providers.

**DojoAgents Runtime Stack**
```mermaid
graph TD
    User["User (Dashboard/CLI/Gateway)"] -->|"ChatRequest"| Manager["AgentRunManager / GatewayRunner"]
    Manager -->|"run()"| Loop["AgentLoop"]
    
    subgraph "Core Runtime Entities"
        Loop -->|"Context Assembly"| Memory["MemoryManager"]
        Loop -->|"Tool Selection"| Registry["ToolRegistry"]
        Loop -->|"Inference"| Provider["LLMProvider (OpenAI/Gemini)"]
    end

    Registry -->|"Execute"| Executor["ToolExecutor"]
    Executor -->|"Sandboxed Code"| Python["Python Sandbox / DojoSDK"]
    
    Loop -.->|"State Persistence"| Sessions["DojoAgentSessionManager"]
    
    Provider -->|"StreamEvent"| Sink["AgentEventSink"]
    Sink -->|"SSE/JSON"| User
```
**Sources:** [dojoagents/agent/runtime.py:34-45](), [dojoagents/agent/loop.py:147-172](), [dojoagents/dashboard/server.py:146-157]()

---

## The Runtime and Agent Loop

The `Runtime` class is the primary entry point for initializing the agent's environment. It is typically constructed via `Runtime.from_config_store()`, which assembles the `ToolRegistry`, `SkillManager`, and `DojoExtensionRegistry` based on the user's `agents.yaml` configuration [dojoagents/agent/runtime.py:51-110]().

The `AgentLoop` drives the iterative reasoning process:
1.  **Context Assembly**: Merges system prompts, session history, temporal context (current time/market status), and active "Skills" [dojoagents/agent/loop.py:11-25]().
2.  **Inference**: Sends the assembled context to the `LLMProvider`.
3.  **Tool Execution**: If the LLM requests a tool, `DojoBridgedTool` interfaces with the `ToolExecutor` to run code or fetch data [dojoagents/agent/loop.py:72-105]().
4.  **Observation**: Tool results are fed back into the conversation for the next iteration.

For details, see [Runtime and Agent Loop](#2.1).

---

## LLM Providers

DojoAgents abstracts model interactions through the `LLMProvider` protocol [dojoagents/agent/providers.py:54-66](). This allows the system to support diverse backends while maintaining a consistent internal interface.

| Provider Class | Target Backend | Key Feature |
| :--- | :--- | :--- |
| `OpenAICompatibleProvider` | OpenAI, DeepSeek, Groq, Ollama | Standardized tool-calling support [dojoagents/agent/providers.py:139-180](). |
| `GeminiNativeProvider` | Google Gemini | Native multimodal and large-context handling [dojoagents/dashboard/server.py:104-109](). |
| `DojoStrandsModelBridge` | Strands Internal | Bridges the internal Strands event model to Dojo tools [dojoagents/agent/loop.py:147-152](). |

The system supports on-the-fly model switching via `_sync_runtime_agent_from_config`, allowing the dashboard to update the agent's brain without restarting the service [dojoagents/dashboard/server.py:91-143]().

For details, see [LLM Providers](#2.2).

---

## Session Management

All agent interactions are scoped to a session managed by `DojoAgentSessionManager` [dojoagents/agent/runtime.py:38](). 

*   **Persistence**: Conversations are stored in the `strands_sessions` directory (default: `~/.dojo/agents/strands_sessions`) [dojoagents/config/models.py:191]().
*   **Token Management**: Each session tracks its own `SessionTokenLedger` to enforce limits and trigger context compression when the model's window is nearly full [dojoagents/agent/loop.py:36]().
*   **Attachments**: Sessions support inputs like images (for portfolio screenshot diagnosis) and output artifacts (CSV/Excel files) generated by tools [dojoagents/agent/loop.py:46-49]().

For details, see [Session Management](#2.3).

---

## Guardrails and Safety

Safety is integrated directly into the `AgentLoop`. Before any tool is executed or any response is finalized, the system passes the data through a multi-layer guardrail system [dojoagents/agent/loop.py:29-31]().

*   **Tool Call Guardrails**: Prevents the agent from calling dangerous or hallucinated tool parameters.
*   **Code Guardrails**: Specifically inspects `execute_code` payloads to block scripts that attempt to hardcode sensitive market data or bypass sandbox policies [dojoagents/config/models.py:152]().
*   **Sandbox Policy**: Restricts file system access, network connectivity, and command execution for the underlying Python process [dojoagents/agent/runtime.py:103-109]().

For details, see [Guardrails and Safety](#2.4).

---

## Event Flow: Request to Response

The flow of information is strictly event-driven, utilizing `AgentEventSink` to stream intermediate reasoning steps and tool outputs to the user.

**Code Entity Flow Diagram**
```mermaid
sequenceDiagram
    participant API as dashboard/server.py
    participant Loop as agent/loop.py
    participant Bridge as DojoStrandsModelBridge
    participant Tool as agent/loop.py:DojoBridgedTool
    participant Sink as agent/events.py:AgentEventSink

    API->>Loop: AgentLoop.run(ChatRequest)
    Loop->>Bridge: stream(messages, tool_specs)
    Bridge-->>Loop: StreamEvent (Chunk/ToolCall)
    Loop->>Tool: stream(tool_use)
    Tool->>Sink: tool_result(res)
    Sink-->>API: SSE Event (Tool Output)
    Tool-->>Loop: ToolResultEvent
    Loop->>Bridge: resume with Observation
    Bridge-->>API: Final Answer Chunk
```
**Sources:** [dojoagents/agent/loop.py:106-145](), [dojoagents/dashboard/server.py:146-177](), [dojoagents/agent/events.py:9-10]()

**Child Pages:**
* [Runtime and Agent Loop](#2.1)
* [LLM Providers](#2.2)
* [Session Management](#2.3)
* [Guardrails and Safety](#2.4)

---

# Page: Runtime and Agent Loop

# Runtime and Agent Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/canvas_protocol.py](dojoagents/agent/canvas_protocol.py)
- [dojoagents/agent/dashboard_tool_protocol.py](dojoagents/agent/dashboard_tool_protocol.py)
- [dojoagents/agent/execute_code_guardrails.py](dojoagents/agent/execute_code_guardrails.py)
- [dojoagents/agent/loop.py](dojoagents/agent/loop.py)
- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [tests/test_execute_code_guardrails.py](tests/test_execute_code_guardrails.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The **Runtime** and **Agent Loop** constitute the execution core of DojoAgents. The Runtime serves as the orchestration layer that wires together LLM providers, tool registries, and session management, while the `AgentLoop` drives the multi-turn conversation logic, context assembly, and tool execution.

## Runtime Initialization

The `Runtime` class [dojoagents/agent/runtime.py:34-45]() is the central container for an agent's operational state. It is typically instantiated via `Runtime.from_config_store(store)` [dojoagents/agent/runtime.py:51-248](), which performs the following wiring:

1.  **Extension Loading**: Registers core extensions like `DojoResearchExtension` [dojoagents/agent/runtime.py:53-55]().
2.  **Tool Registration**: Populates a `ToolRegistry` with terminal tools, SDK tools, and session file utilities [dojoagents/agent/runtime.py:57-175]().
3.  **Skill Management**: Initializes the `SkillManager` with paths for built-in, generated, and plugin-provided skills [dojoagents/agent/runtime.py:65-86]().
4.  **Loop Assembly**: Creates the `AgentLoop` instance, injecting the `ToolExecutor`, `SessionTokenLedger`, and `MemoryManager` [dojoagents/agent/runtime.py:228-245]().

### Runtime Data Flow
The following diagram illustrates how the `Runtime` factory assembles the code entities from the configuration.

**Title: Runtime Assembly and Entity Mapping**
```mermaid
graph TD
    subgraph "Configuration Space"
        ConfigStore["ConfigStore"]
        AgentsConfig["AgentsConfig"]
    end

    subgraph "Code Entity Space (Runtime)"
        RT["Runtime Instance"]
        AL["AgentLoop"]
        TE["ToolExecutor"]
        TR["ToolRegistry"]
        SM["SkillManager"]
        SL["SessionTokenLedger"]
    end

    ConfigStore -- "snapshot()" --> AgentsConfig
    AgentsConfig -- "from_config_store()" --> RT
    RT -- "owns" --> AL
    AL -- "calls" --> TE
    TE -- "queries" --> TR
    RT -- "manages" --> SM
    AL -- "updates" --> SL
```
Sources: [dojoagents/agent/runtime.py:51-248](), [dojoagents/config/loader.py:128-217]()

## Agent Loop Execution

The `AgentLoop.run()` method [dojoagents/agent/loop.py]() is the primary entry point for processing a `ChatRequest`. It manages the iterative cycle of:
1.  **Context Assembly**: Building the full prompt (system, temporal, memory, and history).
2.  **LLM Invocation**: Streaming chunks from the provider.
3.  **Tool Execution**: Handling parallel or sequential tool calls via `DojoBridgedTool`.
4.  **Event Emission**: Sinking lifecycle events to `AgentEventSink`.

### DojoStrandsModelBridge
DojoAgents utilizes the `strands` library for loop orchestration. The `DojoStrandsModelBridge` [dojoagents/agent/loop.py:147-172]() adapts the internal `LLMProvider` to the `strands.Model` interface. It handles the conversion between `strands` message formats and the internal `dojo_messages` [dojoagents/agent/loop.py:173]().

### DojoBridgedTool
Tools registered in the `ToolRegistry` are wrapped in `DojoBridgedTool` [dojoagents/agent/loop.py:72-145]() before being passed to the loop. This bridge:
*   Translates `ToolSpec` to the format expected by the LLM [dojoagents/agent/loop.py:96-101]().
*   Routes execution to `ToolExecutor.execute_one` or `execute_many` [dojoagents/agent/loop.py:116-122]().
*   Reports detailed results (artifacts, viz_blocks, latency) back to the `AgentEventSink` [dojoagents/agent/loop.py:126-140]().

Sources: [dojoagents/agent/loop.py:72-172](), [dojoagents/agent/runtime.py:228-245]()

## Context Assembly and Protocols

The system prompt is dynamically assembled for every turn to include protocol-specific instructions and temporal awareness.

### System Prompt Injection
The loop injects several mandatory protocols:
*   **DASHBOARD_TOOL_PROTOCOL**: Strict guidelines for financial tool selection (e.g., preferring sector taxonomy over keyword search) [dojoagents/agent/dashboard_tool_protocol.py:5-145]().
*   **DASHBOARD_VIZ_PROTOCOL**: Instructions for generating structured `viz_blocks` (charts, tables, KPIs) [dojoagents/canvas_protocol.py:11-145]().
*   **Temporal Context**: The `build_temporal_context_block` [dojoagents/agent/loop.py:11]() function injects the current date and time to ensure the agent understands relative time queries (e.g., "last week's performance").

### Channel-Specific Protocols
The `ChatRequest` includes a `channel` field [dojoagents/agent/models.py:44-58](). The loop uses this to adjust protocols; for instance, the `dashboard` channel receives the full visualization protocol, while the `gateway` (WeChat/Telegram) channel might receive a simplified text-only protocol.

Sources: [dojoagents/agent/dashboard_tool_protocol.py:5-145](), [dojoagents/agent/canvas_protocol.py:11-145](), [dojoagents/agent/loop.py:11-12]()

## Token Ledger and Compression

To maintain performance and stay within model context limits, the loop implements active token management.

| Component | Function | File Reference |
| :--- | :--- | :--- |
| **SessionTokenLedger** | Tracks cumulative token usage (prompt, completion) per session. | [dojoagents/agent/token_ledger.py]() |
| **ContextLengthExceededError** | Raised when the LLM provider signals context exhaustion. | [dojoagents/agent/context_length.py:3]() |
| **ContextCompressor** | Summarizes older conversation turns to free up context window space. | [dojoagents/agent/compressor.py:33]() |
| **TokenCompressionPolicy** | Defines the `compression_threshold_ratio` (default 0.8) for triggering compression. | [dojoagents/config/models.py:37]() |

Sources: [dojoagents/agent/loop.py:32-37](), [dojoagents/config/models.py:28-43]()

## Recovery and Guardrails

The `AgentLoop` includes mechanisms to recover from common LLM failure modes and enforce safety.

### Empty Assistant Recovery
If the model returns an empty response or fails to call a tool when expected, the loop uses `build_empty_assistant_recovery_prompt` [dojoagents/agent/loop.py:13-17]() to re-prompt the model or trigger a harness re-invocation.

### Execute Code Guardrails
The `classify_execute_code` function [dojoagents/agent/execute_code_guardrails.py:107-154]() uses a secondary LLM call to inspect Python scripts before execution. It blocks:
*   **Hardcoded Market Data**: Scripts containing literal OHLC data instead of using `dojo_tools` [dojoagents/agent/execute_code_guardrails.py:24-26]().
*   **Presentation Only**: Scripts used only for ASCII art or formatting instead of computation [dojoagents/agent/execute_code_guardrails.py:27-29]().

**Title: Tool Call Guardrail Flow**
```mermaid
sequenceDiagram
    participant AL as AgentLoop
    participant GC as ToolCallGuardrailController
    participant ECG as ExecuteCodeGuardrails
    participant TE as ToolExecutor

    AL->>GC: before_call(tool_name, args)
    alt tool_name is "execute_code"
        GC->>ECG: classify_execute_code(script)
        ECG-->>GC: ExecuteCodeClassification
    end
    GC-->>AL: ToolGuardrailDecision (Allow/Block)
    
    alt decision is Block
        AL->>AL: Inject Synthetic Error Message
    else decision is Allow
        AL->>TE: execute_one(call)
    end
```
Sources: [dojoagents/agent/execute_code_guardrails.py:15-54](), [dojoagents/agent/loop.py:29-31](), [tests/test_execute_code_guardrails.py:33-143]()

---

# Page: LLM Providers

# LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/gemini_provider.py](dojoagents/agent/gemini_provider.py)
- [dojoagents/agent/models.py](dojoagents/agent/models.py)
- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [tests/test_dashboard_chat_openai.py](tests/test_dashboard_chat_openai.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The LLM Provider layer in DojoAgents abstracts the underlying model backends, allowing the system to interact with various AI services (OpenAI, Google Gemini, Ollama, etc.) through a unified interface. This abstraction supports on-the-fly model switching, consistent streaming protocols, and automatic metadata redaction for security.

## LLMProvider Protocol

The system defines a core `LLMProvider` protocol that all backends must implement. This ensures that the `AgentLoop` can interact with any model regardless of its native API structure.

### Key Components
*   **`LLMProvider` (Protocol)**: Defines the `chat` method signature, requiring support for messages, tools, streaming, and callbacks [dojoagents/agent/providers.py:54-66]().
*   **`LLMResult`**: A standardized data container for model outputs, including content, tool calls, and provider-specific metadata [dojoagents/agent/models.py:61-65]().
*   **`LLMProviderRegistry`**: A central registry for managing available provider instances [dojoagents/agent/providers.py:69-78]().

### LLM Provider Data Flow
This diagram illustrates how a request from the `AgentLoop` is translated by a specific provider implementation into a network request.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        SystemPrompt["System Prompt"]
    end

    subgraph "Code Entity Space"
        AgentLoop["AgentLoop.run()"]
        Provider["LLMProvider (Protocol)"]
        OAIProvider["OpenAICompatibleProvider"]
        GeminiProvider["GeminiNativeProvider"]
        
        AgentLoop -- "calls chat()" --> Provider
        Provider -- "implemented by" --> OAIProvider
        Provider -- "implemented by" --> GeminiProvider
        
        OAIProvider -- "AsyncOpenAI.chat.completions" --> OAIApi["OpenAI API"]
        GeminiProvider -- "httpx.post (v1beta)" --> GeminiApi["Google Gemini API"]
    end

    UserMsg --> AgentLoop
    SystemPrompt --> AgentLoop
```
Sources: [dojoagents/agent/providers.py:54-66](), [dojoagents/agent/providers.py:139-180](), [dojoagents/agent/gemini_provider.py:1-15]()

---

## Provider Selection and Runtime Syncing

DojoAgents supports dynamic provider selection based on the `agents.yaml` configuration. The selection logic is centralized in `resolve_provider_config` [dojoagents/config/loader.py:117-126]().

### Dynamic Switching via `_sync_runtime_agent_from_config`
When the dashboard or a gateway requests a specific model, the system uses `_sync_runtime_agent_from_config` to reconfigure the `AgentLoop` without restarting the process.

1.  **Config Resolution**: It calls `resolve_provider_config` to find the correct `LLMProviderConfig` based on the requested name or the configured default [dojoagents/dashboard/server.py:99-102]().
2.  **Implementation Selection**:
    *   If the provider name is "gemini", it instantiates a `GeminiNativeProvider` [dojoagents/dashboard/server.py:104-109]().
    *   Otherwise, it defaults to `OpenAICompatibleProvider` [dojoagents/dashboard/server.py:111-112]().
3.  **Parameter Update**: It updates the `AgentLoop` configuration, including `model`, `session_max_tokens_cap`, and `default_context_window` to match the selected provider's capabilities [dojoagents/dashboard/server.py:124-143]().

### Configuration Logic Diagram
```mermaid
flowchart TD
    Start["Request Model Change"] --> Resolve["resolve_provider_config()"]
    Resolve --> CheckGemini{"Is 'gemini'?"}
    
    CheckGemini -- "Yes" --> CreateGemini["Instantiate GeminiNativeProvider"]
    CheckGemini -- "No" --> CreateOAI["Instantiate OpenAICompatibleProvider"]
    
    CreateGemini --> Sync["_sync_runtime_agent_from_config()"]
    CreateOAI --> Sync
    
    Sync --> UpdateLoop["Update AgentLoop.llm_provider"]
    UpdateLoop --> UpdateCtx["Refresh ModelContextRegistry"]
```
Sources: [dojoagents/dashboard/server.py:91-144](), [dojoagents/config/loader.py:117-126]()

---

## Implementation Details

### OpenAI-Compatible Provider
The `OpenAICompatibleProvider` uses the `openai` Python client. It handles the translation of Dojo tool specifications into OpenAI's `{"type": "function", "function": ...}` format [dojoagents/agent/providers.py:182-190](). It also includes specialized logic to parse `ContextLengthExceededError` to facilitate context compression or truncation strategies [dojoagents/agent/providers.py:193-206]().

### Gemini Native Provider
The `GeminiNativeProvider` bypasses the OpenAI compatibility layer to use Gemini's native `v1beta` API.
*   **Content Normalization**: Converts OpenAI-style multimodal messages into Gemini's `parts` structure via `openai_content_to_gemini_parts` [dojoagents/agent/gemini_provider.py:9]().
*   **Tool Handling**: Maps Dojo tools to Gemini's `functionDeclarations` [dojoagents/agent/gemini_provider.py:58-72]().
*   **Thought Signatures**: Specifically handles Google's reasoning/thought signatures in tool calls, preserving them in the metadata for downstream processing [dojoagents/agent/gemini_provider.py:135-139]().

### Metadata Redaction
To prevent leaking sensitive internal provider details (like cryptographic signatures or internal reasoning tokens) to the frontend or logs, the `_redact_provider_metadata` function recursively scrubs keys like `thought_signature` and `reasoningSignature` [dojoagents/agent/providers.py:7-21]().

---

## Streaming and Callbacks

Both providers support asynchronous streaming. The `AgentLoop` passes a `stream_callback` (usually `Callable[[str], None]`) to the provider's `chat` method.

| Feature | OpenAI Implementation | Gemini Implementation |
| :--- | :--- | :--- |
| **Streaming Client** | `AsyncOpenAI.chat.completions.create(stream=True)` | `httpx.stream("POST", ...)` |
| **Usage Tracking** | `stream_options={"include_usage": True}` | Parsed from final chunk metadata |
| **Callback Trigger** | Per `choice.delta.content` [dojoagents/agent/providers.py:171]() | Per response line buffer [dojoagents/agent/gemini_provider.py:5]() |

Sources: [dojoagents/agent/providers.py:163-172](), [dojoagents/agent/gemini_provider.py:143-205](), [dojoagents/dashboard/server.py:50]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/en/development/session-history-design.md](docs/site/en/development/session-history-design.md)
- [docs/site/zh/development/session-history-design.md](docs/site/zh/development/session-history-design.md)
- [dojoagents/agent/empty_assistant.py](dojoagents/agent/empty_assistant.py)
- [dojoagents/agent/session_manager.py](dojoagents/agent/session_manager.py)
- [dojoagents/agent/session_models.py](dojoagents/agent/session_models.py)
- [dojoagents/agent/session_repository.py](dojoagents/agent/session_repository.py)
- [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx](dojoagents/dashboard/web/src/agent/AgentRunContext.tsx)
- [dojoagents/dashboard/web/src/agent/agentIndexedDb.ts](dojoagents/dashboard/web/src/agent/agentIndexedDb.ts)
- [dojoagents/dashboard/web/src/agent/agentIndexedDbPolicy.ts](dojoagents/dashboard/web/src/agent/agentIndexedDbPolicy.ts)
- [dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts](dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts)
- [dojoagents/dashboard/web/src/agent/agentServerSessions.ts](dojoagents/dashboard/web/src/agent/agentServerSessions.ts)
- [dojoagents/dashboard/web/src/agent/agentSessionPersist.ts](dojoagents/dashboard/web/src/agent/agentSessionPersist.ts)
- [dojoagents/dashboard/web/src/agent/agentStorage.ts](dojoagents/dashboard/web/src/agent/agentStorage.ts)
- [dojoagents/dashboard/web/src/agent/agentStoragePolicy.ts](dojoagents/dashboard/web/src/agent/agentStoragePolicy.ts)
- [dojoagents/dashboard/web/src/agent/useAgentSessions.ts](dojoagents/dashboard/web/src/agent/useAgentSessions.ts)
- [tests/dashboard/routers/test_chat_sessions.py](tests/dashboard/routers/test_chat_sessions.py)
- [tests/test_dojo_agent_session_manager.py](tests/test_dojo_agent_session_manager.py)
- [tests/test_dojo_session_repository.py](tests/test_dojo_session_repository.py)

</details>



The session management system in DojoAgents provides a robust infrastructure for persisting agent interactions across both the backend (Python/Strands) and frontend (React/IndexedDB). It ensures that multi-turn conversations, tool execution traces, and token usage are reliably stored, while employing a "draft-and-persist" strategy to maintain UI responsiveness during streaming.

## DojoAgentSessionManager

The `DojoAgentSessionManager` is the primary backend orchestrator for session lifecycles. It bridges the `strands` session protocol with Dojo-specific requirements like metadata projection and export capabilities [dojoagents/agent/session_manager.py:144-164]().

### Key Responsibilities
- **Lifecycle Hooks**: Manages `begin_run_sync` and `finish_run_sync` to wrap agent execution turns [dojoagents/agent/session_manager.py:236-258](), [dojoagents/agent/session_manager.py:273-305]().
- **Strands Integration**: Provides a `RepositorySessionManager` for the agent loop, allowing the `strands` library to read/write messages using the Dojo repository [dojoagents/agent/session_manager.py:166-174]().
- **Projection**: Converts raw Strands messages into `DojoProjectedMessage` objects, which include OpenAI-compatible formats and aggregated tool results for the dashboard [dojoagents/agent/session_manager.py:440-475]().

### Session Repository
The `DojoSessionRepository` handles low-level file I/O. It stores sessions in a hierarchical directory structure under the configured root [dojoagents/agent/session_repository.py:35-42]().
- **Sessions**: `sessions/{session_id}/session.json`
- **Agents**: `sessions/{session_id}/agents/{agent_id}.json`
- **Messages**: `sessions/{session_id}/agents/{agent_id}/messages/{msg_id}.json`
- **Turns/Traces**: `sessions/{session_id}/turns.jsonl` (stores granular streaming events and tool traces) [dojoagents/agent/session_manager.py:202-204]().

**Sources:** [dojoagents/agent/session_manager.py:144-305](), [dojoagents/agent/session_repository.py:35-42](), [tests/test_dojo_agent_session_manager.py:17-64]().

---

## Session Lifecycle and Data Flow

The following diagram illustrates the transition from Natural Language user input to the Code Entities responsible for session persistence.

### Data Flow: User Input to Session Persistence
```mermaid
graph TD
    User["User (Dashboard UI)"] -- "POST /api/chat" --> ChatAPI["Chat Router (FastAPI)"]
    ChatAPI -- "begin_run_sync" --> Manager["DojoAgentSessionManager"]
    Manager -- "create_message" --> Repo["DojoSessionRepository"]
    
    subgraph "Agent Runtime"
        Loop["AgentLoop (strands)"] -- "sync_turn" --> Memory["MemoryManager"]
        Loop -- "save" --> StrandsRepo["RepositorySessionManager"]
    end
    
    StrandsRepo -- "Delegates to" --> Repo
    Repo -- "Atomic Write" --> Disk["Filesystem (~/.dojo/sessions)"]
    
    Manager -- "finish_run_sync" --> TurnStore["turns.jsonl"]
    TurnStore -- "Persists" --> ToolTrace["Tool Traces & Events"]
```
**Sources:** [dojoagents/agent/session_manager.py:236-305](), [dojoagents/dashboard/server.py:1-50](), [tests/test_dojo_agent_session_manager.py:17-46]().

---

## Draft-and-Persist Strategy

During streaming, the system uses a dual-layer persistence strategy to prevent UI lag while ensuring data safety.

1.  **Draft Layer (IndexedDB/LocalStorage)**: As SSE (Server-Sent Events) arrive, the `AgentRunContext` updates a local draft message. This draft is saved to `localStorage` (metadata) and `IndexedDB` (full message content) frequently [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:147-172]().
2.  **Persistence Layer (Server)**: Once the run is finalized (status `done` or `error`), the final message state is sent to the backend and the local draft is cleared [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:174-187]().

### Client-Side Storage Entities
| Entity | Storage Mechanism | Purpose |
| :--- | :--- | :--- |
| `AGENT_SESSIONS_STORAGE_KEY` | LocalStorage | List of session summaries and active ID [dojoagents/dashboard/web/src/agent/agentStorage.ts:11](). |
| `AGENT_DRAFT_STORAGE_KEY` | LocalStorage | Lightweight pointer to the current session's draft [dojoagents/dashboard/web/src/agent/agentStorage.ts:14](). |
| `AgentStreamDraft` | IndexedDB | Full content of the ongoing stream for recovery [dojoagents/dashboard/web/src/agent/agentStorage.ts:16-24](). |
| `AgentActiveRunDraft` | LocalStorage | Tracking for background runs surviving page reloads [dojoagents/dashboard/web/src/agent/agentStorage.ts:27-35](). |

**Sources:** [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:147-187](), [dojoagents/dashboard/web/src/agent/agentStorage.ts:1-98]().

---

## Session Attachments and Storage Policy

### Attachments (Inputs/Outputs)
Sessions support file attachments in two directions:
- **Inputs**: Files uploaded by the user, managed via `AgentSessionInputFile` [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:93]().
- **Outputs**: Files generated by tools (e.g., CSV exports, charts). The system employs a `compactActivityStep` logic to replace large raw tool data with file pointers (`session_output_files`) before saving to local storage to save space [dojoagents/dashboard/web/src/agent/agentStoragePolicy.ts:41-71]().

### Storage Bounding
To prevent `QuotaExceededError` in the browser, `boundSessionStore` enforces limits:
- **MAX_AGENT_SESSIONS**: 50 [dojoagents/dashboard/web/src/agent/agentStoragePolicy.ts:9]().
- **MAX_AGENT_SESSION_STORAGE_BYTES**: ~3.5 MB [dojoagents/dashboard/web/src/agent/agentStoragePolicy.ts:10]().
- **Strategy**: When limits are reached, the system trims the oldest inactive sessions, then the oldest messages within the active session, and finally falls back to a minimal store [dojoagents/dashboard/web/src/agent/agentStoragePolicy.ts:178-208]().

**Sources:** [dojoagents/dashboard/web/src/agent/agentStoragePolicy.ts:9-208](), [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:93]().

---

## Export and Token Management

### Session Export
The `DojoAgentSessionManager` supports exporting sessions into multiple formats for training or auditing [dojoagents/agent/session_manager.py:532-540]():
- **sessions.json**: Metadata for all sessions.
- **messages.jsonl**: Flat list of all projected messages.
- **openai_dataset.jsonl**: Messages formatted for OpenAI fine-tuning.
- **transcripts/**: Markdown files for human reading.

### Token Ledger
The backend tracks token usage per session via the `SessionTokenLedger`. Usage metadata is captured during `finish_run_sync` and stored in the session's `dojo_session.json` sidecar file [dojoagents/agent/session_manager.py:288-295]().

### Code Entity Mapping
```mermaid
classDiagram
    class DojoAgentSessionManager {
        +repository: DojoSessionRepository
        +begin_run_sync(request, model)
        +finish_run_sync(handle, response)
        +export_all_sync(params)
    }
    class DojoSessionRepository {
        +create_message(session_id, agent_id, message)
        +list_messages(session_id, agent_id)
        +read_agent(session_id, agent_id)
    }
    class AgentRunContext {
        +startRun(params)
        +patchRunDraft(state)
        +finalizeRunFromState(state)
    }
    class useAgentSessions {
        +createSession(modelId)
        +selectSession(sessionId)
        +hydrateSessionMessages(sessionId)
    }
    
    DojoAgentSessionManager --> DojoSessionRepository : Uses
    AgentRunContext ..> DojoAgentSessionManager : Finalizes via API
    useAgentSessions --> AgentRunContext : Provides ID context
```
**Sources:** [dojoagents/agent/session_manager.py:144-164](), [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:96-109](), [dojoagents/dashboard/web/src/agent/useAgentSessions.ts:80-100]().

---

# Page: Guardrails and Safety

# Guardrails and Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/canvas_protocol.py](dojoagents/agent/canvas_protocol.py)
- [dojoagents/agent/execute_code_guardrails.py](dojoagents/agent/execute_code_guardrails.py)
- [dojoagents/agent/guardrails.py](dojoagents/agent/guardrails.py)
- [dojoagents/agent/turn_intent.py](dojoagents/agent/turn_intent.py)
- [dojoagents/agent/viz_policy.py](dojoagents/agent/viz_policy.py)
- [dojoagents/agent/write_session_file_guardrails.py](dojoagents/agent/write_session_file_guardrails.py)
- [dojoagents/dashboard/tools/portfolio_tools.py](dojoagents/dashboard/tools/portfolio_tools.py)
- [dojoagents/tools/session_file_tool.py](dojoagents/tools/session_file_tool.py)
- [tests/test_agent_guardrails.py](tests/test_agent_guardrails.py)
- [tests/test_execute_code_guardrails.py](tests/test_execute_code_guardrails.py)
- [tests/test_session_file_tool.py](tests/test_session_file_tool.py)
- [tests/test_turn_intent.py](tests/test_turn_intent.py)
- [tests/test_write_session_file_guardrails.py](tests/test_write_session_file_guardrails.py)

</details>



The DojoAgents guardrail system is a multi-layered security and quality control framework designed to prevent LLM hallucinations, enforce data fidelity in financial analysis, and protect the local environment from unsafe code execution. It operates across the natural language, tool execution, and sandbox layers.

## Multi-Layer Guardrail Architecture

The safety system is integrated directly into the `AgentLoop` and `ToolExecutor` lifecycles. It transitions from high-level intent classification to granular tool-call validation.

### Data Flow and Code Entity Mapping

The following diagram bridges the conceptual guardrail stages to their specific implementations in the codebase.

**Guardrail Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input / ChatRequest"]
    end

    subgraph "Code Entity Space (Logic)"
        B["AgentLoop.run()"]
        C["classify_turn_intent"]
        D["classify_execute_code"]
        E["ToolCallGuardrailController"]
        F["SandboxPolicy"]
    end

    subgraph "Guardrail Mechanisms"
        G["check_guardrails_before"]
        H["check_guardrails_after"]
        I["execute_code_guardrails"]
        J["write_session_file_guardrails"]
    end

    A --> B
    B --> C
    B --> G
    G --> E
    G --> D
    G --> J
    E --> F
    B --> H
    
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
    style J stroke-dasharray: 5 5
```
**Sources:** [dojoagents/agent/guardrails.py:66-85](), [dojoagents/agent/execute_code_guardrails.py:107-114](), [dojoagents/agent/write_session_file_guardrails.py:11-15]()

## 1. Loop-Level Guardrails (`AgentLoop`)

The `AgentLoop` manages stateful guardrails that track behavior across multiple turns using the `ToolCallGuardrailController` [dojoagents/agent/guardrails.py:66-81]().

### Pre-Call and Post-Call Checks
*   **`check_guardrails_before`**: Intercepts tool calls before execution. It blocks repeated identical failures and prevents the use of specific internal functions (like `dojo_tools.load_tool_result`) inside the generic `terminal` tool [dojoagents/agent/guardrails.py:99-114]().
*   **`check_guardrails_after`**: Analyzes the result of a tool call. It detects "no progress" scenarios where idempotent tools (e.g., `read_file`, `web_search`) return identical results across turns, triggering a warning or block [dojoagents/agent/guardrails.py:159-177]().

### Guardrail Decision Logic
Decisions are encapsulated in the `ToolGuardrailDecision` class, which supports four actions: `allow`, `warn`, `block`, and `halt` [dojoagents/agent/guardrails.py:49-55]().

| Action | Behavior |
| :--- | :--- |
| `allow` | Execution proceeds normally. |
| `warn` | Execution proceeds, but a guidance message is appended to the tool output to steer the LLM [dojoagents/agent/guardrails.py:92-95](). |
| `block` | Execution is cancelled. A synthetic `ToolResult` is returned containing the guardrail error [dojoagents/agent/guardrails.py:97-105](). |
| `halt` | Execution is cancelled and the agent loop is immediately terminated via `GuardrailHaltException`. |

**Sources:** [dojoagents/agent/guardrails.py:30-65](), [dojoagents/agent/guardrails.py:181-187]()

## 2. Execute Code Guardrails

The `execute_code` tool uses an LLM-based classifier to enforce financial data fidelity and prevent the tool from being used for simple text formatting [dojoagents/agent/execute_code_guardrails.py:15-32]().

### Classification Criteria
The `classify_execute_code` function [dojoagents/agent/execute_code_guardrails.py:107-114]() evaluates scripts against two primary block reasons:

1.  **`hardcoded_market_data`**: Blocks scripts that embed OHLC (Open, High, Low, Close) rows or financial literals as Python variables. Agents are forced to fetch live data via `dojo_tools` or `load_tool_result` [dojoagents/agent/execute_code_guardrails.py:24-26]().
2.  **`presentation_only`**: Blocks scripts that only print ASCII diagrams, tables, or text reports without performing numerical computation (pandas/numpy) or batch orchestration [dojoagents/agent/execute_code_guardrails.py:27-29]().

### Classifier Data Flow
```mermaid
sequenceDiagram
    participant AL as AgentLoop
    participant C as classify_execute_code
    participant LLM as LLM Provider (Classifier)
    participant T as ToolExecutor

    AL->>C: code + user_message
    C->>C: Generate Cache Key (SHA256)
    alt Cache Hit
        C-->>AL: Return Cached Classification
    else Cache Miss
        C->>LLM: JSON Prompt + Code Snippet
        LLM-->>C: {"allow_execution": bool, "block_reason": "..."}
        C-->>AL: ExecuteCodeClassification
    end
    alt allow_execution is False
        AL->>AL: Generate synthetic blocked result
    else allow_execution is True
        AL->>T: run script in Sandbox
    end
```
**Sources:** [dojoagents/agent/execute_code_guardrails.py:96-104](), [dojoagents/agent/execute_code_guardrails.py:133-144](), [dojoagents/agent/execute_code_guardrails.py:156-167]()

## 3. Session File Guardrails

The `write_session_file` tool prevents agents from cluttering the session storage or exfiltrating data unless explicitly requested by the user or required by an automated task [dojoagents/tools/session_file_tool.py:8-14]().

*   **User Request Requirement**: In standard chat mode, the `classify_write_session_file` LLM classifier checks if the user explicitly asked for a file export (e.g., "Save this to JSON") [tests/test_write_session_file_guardrails.py:37-60]().
*   **Task Mode Bypass**: If the agent is running in `task_mode` (automated pipelines), writes are permitted without LLM classification if the filename matches the expected output defined in the `active_task` metadata [tests/test_write_session_file_guardrails.py:89-109]().
*   **Path Validation**: `validate_output_filename` ensures that filenames are basenames only, preventing directory traversal attacks (e.g., `../escape.json`) [dojoagents/tools/session_file_names.py:21-22]().

**Sources:** [dojoagents/tools/session_file_tool.py:169-179](), [tests/test_session_file_tool.py:20-22]()

## 4. Visualization Policy

The `viz_policy.py` module defines a declarative stance on when the agent is allowed to call `agent_viz_build` to render dashboard charts [dojoagents/agent/viz_policy.py:1-6]().

### Policy Stances
*   **`encouraged`**: Used when `execute_code` has produced structured `VIZ_DATA` [dojoagents/agent/viz_policy.py:102-107]().
*   **`optional`**: The default for exploratory analysis [dojoagents/agent/viz_policy.py:109-115]().
*   **`forbidden`**: Active during portfolio mutation tasks (write/delete/order). The agent must summarize in markdown only to avoid distracting from trade confirmations [dojoagents/agent/viz_policy.py:86-93]().

**Sources:** [dojoagents/agent/viz_policy.py:60-66](), [dojoagents/agent/canvas_protocol.py:89-94]()

## 5. Sandbox and Execution Safety

All code execution (Python and Terminal) is governed by the `SandboxPolicy`.

*   **Subprocess Isolation**: Scripts are run in isolated subprocesses via the `AsyncCodeExecutionRPC` Unix domain socket server.
*   **Timeout Enforcement**: The `SandboxPolicy` defines strict `timeout_seconds` to prevent resource exhaustion from infinite loops [tests/test_session_file_tool.py:64]().
*   **RPC Bridge**: The `dojo_tools` library inside the sandbox communicates back to the host via RPC, allowing the sandboxed script to call registered host tools while remaining restricted to the host's tool permissions [tests/test_session_file_tool.py:121-133]().

**Sources:** [dojoagents/tools/sandbox.py:12](), [tests/test_session_file_tool.py:104-119]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/hooks/turn_completion.py](dojoagents/agent/hooks/turn_completion.py)
- [dojoagents/agent/presenters.py](dojoagents/agent/presenters.py)
- [dojoagents/agent/turn_completion.py](dojoagents/agent/turn_completion.py)
- [dojoagents/cron/jobs.py](dojoagents/cron/jobs.py)
- [dojoagents/dashboard/static/index.html](dojoagents/dashboard/static/index.html)
- [dojoagents/memory/manager.py](dojoagents/memory/manager.py)
- [dojoagents/memory/provider.py](dojoagents/memory/provider.py)
- [dojoagents/tools/agent_viz.py](dojoagents/tools/agent_viz.py)
- [dojoagents/tools/executor.py](dojoagents/tools/executor.py)
- [dojoagents/tools/registry.py](dojoagents/tools/registry.py)
- [tests/test_agent_viz_tool.py](tests/test_agent_viz_tool.py)

</details>



The **Tool System** provides the mechanism for agents to interact with the external world, execute code, and access financial datasets. It bridges the "Natural Language Space" of the LLM with the "Code Entity Space" of the DojoAgents runtime through a structured registry and execution pipeline.

The system is built around three primary components:
1.  **`ToolSpec`**: A declarative definition of a tool's schema (name, description, parameters) and its underlying implementation handler [dojoagents/tools/registry.py:9-22]().
2.  **`ToolRegistry`**: A central store for managing available tools, providing methods to register, retrieve, and export schemas for LLM consumption [dojoagents/tools/registry.py:24-49]().
3.  **`ToolExecutor`**: The orchestration layer that handles the asynchronous execution of tool calls, enforces sandboxing, manages timeouts, and processes results for the dashboard [dojoagents/tools/executor.py:24-35]().

### Tool Execution Flow

When an agent decides to use a tool, the `ToolExecutor` manages the lifecycle of that call. It ensures the tool is registered, checks it against the `SandboxPolicy`, and wraps the execution in a timeout [dojoagents/tools/executor.py:51-70]().

#### Tool Invocation Pipeline
```mermaid
sequenceDiagram
    participant AL as AgentLoop
    participant TE as ToolExecutor
    participant SP as SandboxPolicy
    participant TR as ToolRegistry
    participant TH as ToolHandler (Async)

    AL->>TE: execute_many(tool_calls)
    loop For each ToolCall
        TE->>TR: get(tool_name)
        TR-->>TE: ToolSpec
        TE->>SP: check_tool(tool_name)
        TE->>TH: await handler(args)
        TH-->>TE: raw_result
        TE->>TE: _coerce_result()
    end
    TE-->>AL: ToolResultList
```
**Sources:** [dojoagents/tools/executor.py:37-72](), [dojoagents/tools/registry.py:31-32]()

### Result Normalization and Visualization

Raw data returned by tools is processed by the `ToolResultPresenterRegistry`. This registry transforms raw JSON or strings into a standardized `ToolResult` [dojoagents/agent/presenters.py:56-102](). 

A key feature of this layer is the **Agent Visualization Protocol**. Tools like `search_company_ticker` or `portfolio_read_list` have their outputs automatically mapped to UI components (e.g., tables, quote cards, or K-line charts) via `build_viz_blocks` [dojoagents/agent/presenters.py:72-89](). This allows the dashboard to render rich financial data without the LLM needing to generate complex UI code.

#### Visualization Mapping
| Tool Category | Mapping Hint | Target UI Component |
| :--- | :--- | :--- |
| Ticker Search | `search_company_ticker` | `table` with market groups [dojoagents/tools/agent_viz.py:174-201]() |
| Real-time Quote | `ticker_quote` | `quote_card` [dojoagents/tools/agent_viz.py:260-285]() |
| K-Line Data | `dojo.sdk.stock.kline` | `price_kline` [dojoagents/tools/agent_viz.py:334-360]() |
| Portfolio | `portfolio_analysis` | `kpi_row`, `donut`, `line` [dojoagents/tools/agent_viz.py:465-515]() |

**Sources:** [dojoagents/agent/presenters.py:12-19](), [dojoagents/tools/agent_viz.py:14-26]()

### Subsystems and Child Pages

The Tool System is divided into specialized domains covered in detail on the following pages:

#### [Code Execution Tool and RPC Bridge](#3.1)
The `execute_code` tool allows agents to write and run Python scripts. It utilizes a sandboxed subprocess and an `AsyncCodeExecutionRPC` server to maintain state across turns. It also manages large outputs via the `ToolResultArtifactStore`, offloading content to disk when it exceeds `ARTIFACT_PERSIST_THRESHOLD_CHARS` [dojoagents/tools/executor.py:141-160]().

#### [Financial Domain Tools](#3.2)
This domain provides high-level abstractions for financial operations. It includes tools for searching tickers, analyzing sectors, and managing portfolios. It leverages the `DojoSDKToolManager` to wrap the underlying Dojo Data SDK into LLM-compatible tool specs.

#### [MCP Integration](#3.3)
DojoAgents supports the **Model Context Protocol (MCP)**. This allows the system to dynamically load tools from external MCP servers defined in the `agents.yaml` or plugin manifests, providing a standardized way to extend the agent's capabilities with third-party integrations.

### Turn Completion Policy
To prevent infinite loops or redundant tool calls, the system employs a `TurnCompletionHook`. This evaluates the `AgentLoop` state to determine if a "deliverable" (a sufficient answer) is already present in the text, allowing the system to `absorb_tools` (cancel pending calls) and stop the loop early [dojoagents/agent/turn_completion.py:1-21]().

**Sources:** [dojoagents/agent/turn_completion.py:56-62](), [dojoagents/agent/hooks/turn_completion.py:11-35]()

---

# Page: Code Execution Tool and RPC Bridge

# Code Execution Tool and RPC Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/imgs/structure.png](docs/imgs/structure.png)
- [dojoagents/agent/tool_result_artifacts.py](dojoagents/agent/tool_result_artifacts.py)
- [dojoagents/agent/tool_schema_hints.py](dojoagents/agent/tool_schema_hints.py)
- [dojoagents/dashboard/web/src/assets/images/logo-dark.svg](dojoagents/dashboard/web/src/assets/images/logo-dark.svg)
- [dojoagents/tools/af_unix_asyncio_compat.py](dojoagents/tools/af_unix_asyncio_compat.py)
- [dojoagents/tools/code_execution_tool.py](dojoagents/tools/code_execution_tool.py)
- [dojoagents/tools/dojo_tools_runtime.py](dojoagents/tools/dojo_tools_runtime.py)
- [dojoagents/tools/dojo_tools_stub.py](dojoagents/tools/dojo_tools_stub.py)
- [dojoagents/tools/process_registry.py](dojoagents/tools/process_registry.py)
- [tests/test_code_execution_ptc.py](tests/test_code_execution_ptc.py)
- [tests/test_dojo_tools_runtime.py](tests/test_dojo_tools_runtime.py)
- [tests/test_tool_schema_hints.py](tests/test_tool_schema_hints.py)

</details>



The code execution system in DojoAgents provides a secure, sandboxed environment for the agent to perform data analysis, technical indicator calculations, and complex multi-step tool orchestrations. It bridges the gap between the Python subprocess (where raw code runs) and the Agent Runtime (where tools and data reside) via a Unix domain socket RPC mechanism.

## Overview and Execution Flow

When the agent invokes the `execute_code` tool, the system spawns a sandboxed subprocess to run the generated Python script. To allow this script to access Dojo's financial data and tools, an `AsyncCodeExecutionRPC` server is established for the duration of the execution.

### Data Flow Diagram

The following diagram illustrates the interaction between the LLM-generated code, the RPC bridge, and the Dojo tool registry.

**Code Execution RPC Pipeline**
```mermaid
graph TD
    subgraph "Dojo Runtime Process"
        A["AgentLoop"] -- "ToolCall(execute_code)" --> B["handle_code_execution"]
        B -- "Start Server" --> C["AsyncCodeExecutionRPC"]
        C -- "Registry Lookup" --> D["ToolRegistry"]
        E["ToolResultArtifactStore"] -- "Load Data" --> C
    end

    subgraph "Sandboxed Subprocess"
        F["LLM Generated Code"] -- "import dojo_tools" --> G["dojo_tools_stub.py"]
        G -- "RPC (Unix Socket)" --> C
        F -- "Data Analysis" --> H["Pandas / Numpy"]
    end

    C -- "JSON Response" --> G
    G -- "Dict/DataFrame" --> F
    B -- "Stdout/Stderr + Artifacts" --> A
```
Sources: `[dojoagents/tools/code_execution_tool.py:182-200]()`, `[dojoagents/tools/executor.py:27-32]()`, `[dojoagents/tools/dojo_tools_stub.py:125-140]()`

## AsyncCodeExecutionRPC Server

The `AsyncCodeExecutionRPC` class manages a Unix domain socket server that listens for requests from the code execution subprocess `[dojoagents/tools/code_execution_tool.py:182-191]()`. 

- **Tool Dispatching**: It resolves tool names against the `ToolRegistry` and executes them within the runtime context `[dojoagents/tools/code_execution_tool.py:204-215]()`.
- **Protocol**: It uses `RpcJsonLineProtocol`, a buffered newline-delimited JSON framing mechanism designed to handle large payloads (up to 32MB) such as file writes or large dataframes `[dojoagents/tools/code_execution_tool.py:51-57]()`.
- **Internal Tools**: It exposes special internal methods like `__dojo_load_tool_result__` and `__dojo_list_tool_results__` to allow the script to retrieve data from previous turns in the conversation `[dojoagents/tools/dojo_tools_stub.py:6-7]()`.

## Dojo Tools Stub Generation

Before execution, Dojo dynamically generates a `dojo_tools` Python module (the "stub") tailored to the current environment `[dojoagents/tools/dojo_tools_stub.py:49-58]()`. This stub is injected into the subprocess to provide a natural Pythonic interface to Dojo's capabilities.

| Feature | Implementation |
| :--- | :--- |
| **Function Mapping** | Converts dotted tool names (e.g., `dojo.sdk.stock.kline`) into snake_case Python functions (`dojo_sdk_stock_kline`) `[dojoagents/tools/dojo_tools_stub.py:26-33]()`. |
| **Convenience Wrappers** | Provides simplified signatures for common tools like `terminal`, `read_file`, and `write_session_file` `[dojoagents/tools/dojo_tools_stub.py:158-186]()`. |
| **Runtime Helpers** | Injects `dojo_tools_runtime` utilities for converting tool outputs directly into Pandas DataFrames via `tool_df()` `[dojoagents/tools/dojo_tools_runtime.py:15-21]()`. |

Sources: `[dojoagents/tools/dojo_tools_stub.py:67-86]()`, `[dojoagents/tools/code_execution_tool.py:28-39]()`

## Artifact Management and Persistence

Dojo uses the `ToolResultArtifactStore` to manage large data objects that would otherwise bloat the LLM's context window.

### Offloading Mechanism
If a tool result exceeds `ARTIFACT_PERSIST_THRESHOLD_CHARS` (default 5000), the content is saved to disk, and the LLM receives a lightweight "Artifact Pointer" instead of the raw data `[dojoagents/agent/tool_result_artifacts.py:16-22]()`. The code execution tool can then "re-hydrate" this data using `dojo_tools.load_tool_result(call_id)` `[dojoagents/tools/dojo_tools_stub.py:148-149]()`.

### VIZ_DATA Extraction
The execution tool monitors subprocess output for a specific marker: `=== VIZ_DATA ===` `[dojoagents/agent/tool_result_artifacts.py:24]()`. 
- **Mechanism**: `extract_viz_payload_from_content` searches for this marker followed by a JSON blob `[dojoagents/agent/tool_result_artifacts.py:165-177]()`.
- **Purpose**: This allows scripts to pass visualization instructions (e.g., price charts, KPI rows) directly to the Dashboard's rendering engine without polluting the textual response.

## Security and Sandboxing

Execution is governed by the `SandboxPolicy` `[dojoagents/tools/sandbox.py:24]()`. 
- **Subprocess Spawning**: Processes are managed via `AsyncProcessRegistry`, which tracks active PIDs and ensures cleanup on system exit `[dojoagents/tools/process_registry.py:60-73]()`.
- **Resource Limits**: The RPC server enforces a `max_tool_calls` limit (default 20) to prevent infinite loops or resource exhaustion within the script `[dojoagents/tools/code_execution_tool.py:194-198]()`.
- **Guardrails**: The `write_session_file` tool is protected by `WriteSessionFileGuardContext`, which can use LLM-based classifiers to block scripts that attempt to generate presentation-only content or bypass market data restrictions `[dojoagents/tools/process_registry.py:17-29]()`.

## Bridge Entity Mapping

This diagram maps the natural language concepts of "Code Execution" to the specific Python entities in the codebase.

**System Entity Map**
```mermaid
classDiagram
    class LLM_Space {
        <<Natural Language>>
        "Run Python"
        "Analyze Data"
        "Save Plot"
    }

    class Code_Entity_Space {
        <<Python Classes>>
        execute_code_tool
        AsyncCodeExecutionRPC
        RpcJsonLineProtocol
        ToolResultArtifactStore
        dojo_tools_stub
    }

    LLM_Space --> execute_code_tool : triggers
    execute_code_tool --> AsyncCodeExecutionRPC : initializes
    AsyncCodeExecutionRPC --> RpcJsonLineProtocol : uses for transport
    execute_code_tool --> dojo_tools_stub : generates & injects
    execute_code_tool --> ToolResultArtifactStore : persists results
```
Sources: `[dojoagents/tools/code_execution_tool.py:182-191]()`, `[dojoagents/agent/tool_result_artifacts.py:9-14]()`, `[dojoagents/tools/dojo_tools_stub.py:49-50]()`

## Implementation Details: `dojo_tools_runtime`

The `dojo_tools_runtime.py` file provides the logic for the agent to manipulate complex tool responses within their scripts.

| Function | Purpose |
| :--- | :--- |
| `tool_json(res)` | Validates the RPC response and returns the `data` dictionary `[dojoagents/tools/dojo_tools_runtime.py:32-43]()`. |
| `tool_table(res)` | Uses `schema_hint` to flatten nested tool responses (like `get_market_overview`) into a list of uniform records `[dojoagents/tools/dojo_tools_runtime.py:116-120]()`. |
| `tool_df(res)` | Converts the result of `tool_table` into a Pandas DataFrame `[dojoagents/tools/dojo_tools_runtime.py:20-21]()`. |
| `tool_meta(res)` | Extracts top-level scalar metadata (e.g., `as_of` dates) while ignoring large tabular data `[dojoagents/tools/dojo_tools_runtime.py:44-46]()`. |

Sources: `[dojoagents/tools/dojo_tools_runtime.py:1-43]()`, `[tests/test_dojo_tools_runtime.py:58-70]()`

---

# Page: Financial Domain Tools

# Financial Domain Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/guardrails.py](dojoagents/agent/guardrails.py)
- [dojoagents/agent/tool_result_artifacts.py](dojoagents/agent/tool_result_artifacts.py)
- [dojoagents/agent/tool_schema_hints.py](dojoagents/agent/tool_schema_hints.py)
- [dojoagents/agent/viz_policy.py](dojoagents/agent/viz_policy.py)
- [dojoagents/dashboard/routers/market.py](dojoagents/dashboard/routers/market.py)
- [dojoagents/dashboard/services/dojo_data_gateway.py](dojoagents/dashboard/services/dojo_data_gateway.py)
- [dojoagents/dashboard/services/domain_api.py](dojoagents/dashboard/services/domain_api.py)
- [dojoagents/dashboard/services/financial_registry.py](dojoagents/dashboard/services/financial_registry.py)
- [dojoagents/dashboard/services/kline_store.py](dojoagents/dashboard/services/kline_store.py)
- [dojoagents/dashboard/services/stock_quote_filter.py](dojoagents/dashboard/services/stock_quote_filter.py)
- [dojoagents/dashboard/store_manager.py](dojoagents/dashboard/store_manager.py)
- [dojoagents/dashboard/tools/domain_tools.py](dojoagents/dashboard/tools/domain_tools.py)
- [dojoagents/dashboard/tools/portfolio_tools.py](dojoagents/dashboard/tools/portfolio_tools.py)
- [dojoagents/tools/code_execution_tool.py](dojoagents/tools/code_execution_tool.py)
- [dojoagents/tools/dojo_sdk_tool.py](dojoagents/tools/dojo_sdk_tool.py)
- [dojoagents/tools/dojo_tools_stub.py](dojoagents/tools/dojo_tools_stub.py)
- [dojoagents/tools/web_searcher.py](dojoagents/tools/web_searcher.py)
- [tests/dashboard/stores/test_kline_working_set.py](tests/dashboard/stores/test_kline_working_set.py)
- [tests/dashboard/stores/test_store_contracts.py](tests/dashboard/stores/test_store_contracts.py)
- [tests/dashboard/test_dojo_data_gateway.py](tests/dashboard/test_dojo_data_gateway.py)
- [tests/dashboard/test_stock_screen_filters.py](tests/dashboard/test_stock_screen_filters.py)
- [tests/test_agent_guardrails.py](tests/test_agent_guardrails.py)
- [tests/test_code_execution_ptc.py](tests/test_code_execution_ptc.py)
- [tests/test_config_multi_agent_plan.py](tests/test_config_multi_agent_plan.py)
- [tests/test_tool_schema_hints.py](tests/test_tool_schema_hints.py)
- [tests/test_web_searcher.py](tests/test_web_searcher.py)

</details>



The Financial Domain Tools provide the interface between the agent's natural language reasoning and the specialized financial data services of the DojoAgents platform. These tools enable complex market analysis, sector exploration, and portfolio management by bridging high-level intent to the `FinancialDomainRegistry` and `DojoDataGateway`.

## 1. Financial Tool Registry (`domain_tools.py`)

The `domain_tools.py` file serves as the primary registry for financial analysis tools. It wraps the business logic found in `domain_api.py` and provides a schema-compliant interface for the LLM.

### Key Search and Analysis Tools
*   **`search_company_ticker`**: Resolves company names or descriptions to specific tickers and markets [dojoagents/dashboard/tools/domain_tools.py:23-24]().
*   **`search_sector_taxonomy`**: Performs keyword-based searches across the multi-level (L1/L2/L3) sector tree to find relevant `sector_path_id`s [dojoagents/dashboard/tools/domain_tools.py:129-153]().
*   **`filter_sector_constituents`**: Retrieves stocks within a specific sector, supporting filters for market capitalization and price performance [dojoagents/dashboard/tools/domain_tools.py:11-12]().
*   **`get_sector_analysis`**: Aggregates performance metrics, valuation (PE), and market breadth for a defined sector scope [dojoagents/dashboard/tools/domain_tools.py:10-11]().
*   **`get_ticker_realtime_quote`**: Fetches current price, volume, and intraday change for one or more tickers [dojoagents/dashboard/tools/domain_tools.py:20-21]().

### Data Flow: Natural Language to Sector Resolution
The system strictly enforces a "Search-then-Act" workflow for sector operations to prevent hallucinations of sector IDs.

| Step | User Intent | Tool Invocation | Code Entity |
| :--- | :--- | :--- | :--- |
| 1 | "Find AI sectors" | `search_sector_taxonomy(query="AI")` | `build_sector_taxonomy_search` |
| 2 | "Analyze Semiconductors" | `get_sector_analysis(sector_path_id="...")` | `resolve_sector_path` |
| 3 | "List stocks in it" | `filter_sector_constituents(...)` | `build_sector_constituents_v1` |

**Sources:** [dojoagents/dashboard/tools/domain_tools.py:154-193](), [dojoagents/dashboard/services/domain_api.py:22-27]()

---

## 2. Portfolio Management Tools

Portfolio tools allow agents to manage virtual investment portfolios. These tools interact with the `PortfolioService` to handle CRUD operations and order execution.

### Tool Categories
*   **Read Tools**: `portfolio_read_list`, `portfolio_read_detail`, and `portfolio_read_search` [dojoagents/dashboard/tools/portfolio_tools.py:117-137]().
*   **Write Tools**: `portfolio_write_create_order` (records a transaction) and `portfolio_write_add_candidate` (adds to watchlist) [dojoagents/dashboard/tools/portfolio_tools.py:178-200]().
*   **Management**: `portfolio_write_sync_positions` and `portfolio_write_auto_allocate` for rebalancing [dojoagents/dashboard/tools/portfolio_tools.py:13-14]().

### Order Preflight and Validation
Before an order is executed, the `_preflight_portfolio_buy_orders` function checks the portfolio's available capital against the `detail` of the portfolio [dojoagents/dashboard/tools/portfolio_tools.py:90-111](). If the order exceeds the budget, an `AgentEscalationError` is raised [dojoagents/dashboard/tools/portfolio_tools.py:105-110]().

**Sources:** [dojoagents/dashboard/tools/portfolio_tools.py:1-25](), [dojoagents/dashboard/tools/portfolio_tools.py:113-163]()

---

## 3. Code Execution and RPC Bridge

The `execute_code` tool allows the agent to perform arbitrary data manipulation using Python (Pandas/NumPy). It uses a Unix Domain Socket bridge to allow the sandboxed code to call back into the main DojoAgents toolset.

### AsyncCodeExecutionRPC
The `AsyncCodeExecutionRPC` class manages the lifecycle of the communication channel between the agent's sandbox and the system [dojoagents/tools/code_execution_tool.py:182-200]().

**Tool Execution via RPC Diagram**
Title: "Code Execution Tool Bridge Architecture"
```mermaid
graph TD
    subgraph "Sandbox (Subprocess)"
        A["Agent Python Script"] --> B["dojo_tools (Stub)"]
        B --> C["_rpc_call (Socket Client)"]
    end

    subgraph "DojoAgents Host"
        C -- "JSON Line over AF_UNIX" --> D["AsyncCodeExecutionRPC"]
        D --> E["ToolRegistry"]
        E --> F["Financial Domain Tools"]
        F -- "Result" --> D
        D -- "JSON Response" --> C
    end
```
**Sources:** [dojoagents/tools/code_execution_tool.py:182-203](), [dojoagents/tools/dojo_tools_stub.py:67-156]()

### Tool Stubs (`dojo_tools_stub.py`)
To make host tools available inside the sandbox, `build_dojo_tools_stub_code` generates a Python module named `dojo_tools` [dojoagents/tools/dojo_tools_stub.py:49-65](). This allows the agent to write code like:
`res = dojo_tools.get_ticker_price_trends(ticker='AAPL')` [tests/test_code_execution_ptc.py:84-87]().

---

## 4. Tool Schema Hints and Artifacts

To help the LLM understand how to process tool outputs in code, the system provides "Schema Hints." These hints describe the tabular structure of JSON responses.

### Schema Hint Mapping
The `TOOL_RESPONSE_MODELS` dictionary maps tool names to Pydantic models [dojoagents/agent/tool_schema_hints.py:49-64](). `infer_schema_hint_from_model` then extracts structural metadata (e.g., whether the data is a `list` of records or a `dict_side_lists`) [dojoagents/agent/tool_schema_hints.py:10-24]().

### Data Conversion Utilities
The `dojo_tools_runtime.py` (exposed via the RPC stub) provides utilities for the agent to convert tool results into DataFrames:
*   **`tool_df(res)`**: Converts the tool result directly into a Pandas DataFrame based on the schema hint [dojoagents/tools/dojo_tools_runtime.py:78]().
*   **`tool_table(res)`**: Extracts the primary data table as a list of dictionaries [dojoagents/tools/dojo_tools_runtime.py:85]().

**Sources:** [dojoagents/agent/tool_schema_hints.py:1-64](), [dojoagents/agent/tool_result_artifacts.py:27-30](), [dojoagents/tools/dojo_tools_stub.py:73-86]()

---

## 5. System Integration Diagram

This diagram shows the relationship between the natural language tools exposed to the agent and the underlying code entities.

Title: "Financial Tool Entity Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space (LLM)"
        T1["get_ticker_price_trends"]
        T2["portfolio_read_detail"]
        T3["execute_code"]
    end

    subgraph "Code Entity Space"
        T1 --> S1["KlineStore.get_or_fetch_kline"]
        T2 --> S2["PortfolioService.get_detail"]
        T3 --> S3["AsyncCodeExecutionRPC"]
        
        S1 --> G["DojoDataGateway"]
        S2 --> G
        G --> SDK["Dojo SDK / AsyncDojo"]
    end

    subgraph "Data Storage"
        SDK --> DB[("Upstream Market Data")]
    end
```
**Sources:** [dojoagents/dashboard/services/kline_store.py:108-120](), [dojoagents/dashboard/tools/portfolio_tools.py:126-137](), [dojoagents/dashboard/services/dojo_data_gateway.py:110-112](), [dojoagents/tools/code_execution_tool.py:182-191]()

---

## 6. Guardrails and Safety

The `ToolCallGuardrailController` monitors tool usage to prevent infinite loops or inefficient patterns [dojoagents/agent/guardrails.py:66-87]().

*   **Idempotency Checks**: Prevents repeating the same read-only call (e.g., `web_search`) if the result hasn't changed [dojoagents/agent/guardrails.py:159-177]().
*   **Mutation Limits**: Blocks multiple single-ticker deletions in one turn, suggesting batch operations instead [dojoagents/agent/guardrails.py:121-140]().
*   **Code Safety**: Blocks `terminal` commands that attempt to bypass the `execute_code` sandbox by calling `dojo_tools` directly from a shell [dojoagents/agent/guardrails.py:99-114]().

**Sources:** [dojoagents/agent/guardrails.py:1-180]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/tools/mcp_tool.py](dojoagents/tools/mcp_tool.py)
- [tests/test_mcp_bridge.py](tests/test_mcp_bridge.py)
- [tests/test_mcp_loop.py](tests/test_mcp_loop.py)
- [tests/test_mcp_runtime_integration.py](tests/test_mcp_runtime_integration.py)

</details>



DojoAgents integrates with the **Model Context Protocol (MCP)** to extend agent capabilities with external tools and resources. This integration allows agents to interact with third-party MCP servers (e.g., filesystem, databases, search engines) using a standardized communication protocol. The implementation centers around a background event loop that manages persistent connections to MCP servers and bridges them into the DojoAgents `ToolRegistry`.

## Architecture Overview

The MCP integration is designed to be non-blocking and resilient. It utilizes a dedicated background thread for the MCP event loop to prevent blocking the main agent execution or the dashboard's FastAPI server.

### Data Flow and Component Bridge

The following diagram illustrates how an MCP server's tools are discovered, registered, and eventually executed by an agent.

**MCP Tool Registration and Execution Flow**
```mermaid
sequenceDiagram
    participant CS [ConfigStore]
    participant R [Runtime]
    participant MT [mcp_tool.py]
    participant EL [mcp-event-loop Thread]
    participant MS [MCP Server Process]

    Note over CS, MS: Initialization Phase
    R->>CS: snapshot()
    R->>MT: register_mcp_servers(config, registry)
    MT->>MT: _ensure_mcp_loop()
    MT->>EL: spawn thread
    MT->>MT: MCPServerTask(name, config)
    MT->>EL: _run_on_mcp_loop(task.connect())
    EL->>MS: stdio_client (spawn process)
    MS-->>EL: capabilities & tools
    EL-->>MT: List[Tool]
    MT->>R: registry.register(DojoBridgedTool)

    Note over CS, MS: Execution Phase
    R->>MT: make_mcp_tool_handler (call)
    MT->>EL: _run_on_mcp_loop(session.call_tool)
    EL->>MS: JSON-RPC call_tool
    MS-->>EL: ToolResult
    EL-->>MT: dict
    MT-->>R: Tool Result
```
**Sources:** `dojoagents/tools/mcp_tool.py:110-122` (Loop initialization), `dojoagents/tools/mcp_tool.py:304-338` (Connection logic), `dojoagents/tools/mcp_tool.py:393-424` (Tool registration).

## The MCP Bridge (`mcp_tool.py`)

The core of the integration resides in `dojoagents/tools/mcp_tool.py`. It provides the bridge between the `mcp` Python library and the DojoAgents `ToolRegistry`.

### Key Classes and Functions

| Entity | Role |
| :--- | :--- |
| `_ensure_mcp_loop` | Initializes a global `asyncio` event loop in a daemon thread named `mcp-event-loop` [dojoagents/tools/mcp_tool.py:110-122](). |
| `MCPServerTask` | Manages the lifecycle of a single MCP server connection, including process spawning via `stdio_client` and tool discovery [dojoagents/tools/mcp_tool.py:284-365](). |
| `SamplingHandler` | Implements the MCP "Sampling" capability, allowing MCP servers to request LLM completions back from the DojoAgents runtime [dojoagents/tools/mcp_tool.py:134-214](). |
| `register_mcp_servers` | The entry point for the `Runtime` to load servers from `agents.yaml` or plugin manifests [dojoagents/tools/mcp_tool.py:393-424](). |
| `make_mcp_tool_handler` | Generates a closure that wraps an MCP tool call into a standard DojoAgents tool execution function [dojoagents/tools/mcp_tool.py:255-281](). |

### Circuit Breaker and Safety
To prevent a failing MCP server from degrading the entire agent session, the bridge implements a circuit breaker:
- **Threshold:** 3 consecutive failures [dojoagents/tools/mcp_tool.py:94]().
- **Cooldown:** 60 seconds [dojoagents/tools/mcp_tool.py:95]().
- **Sanitization:** Error messages and tool descriptions are scanned for credentials and injection patterns using `_CREDENTIAL_PATTERN` and `_MCP_INJECTION_PATTERNS` [dojoagents/tools/mcp_tool.py:27-52]().

**Sources:** `dojoagents/tools/mcp_tool.py:87-108` (Circuit breaker state), `dojoagents/tools/mcp_tool.py:65-85` (Sanitization).

## Configuration and Loading

MCP servers can be defined in two locations: the global `agents.yaml` file or within individual plugin manifests.

### Global Configuration
In `agents.yaml`, servers are defined under the `mcp_servers` key:
```yaml
mcp_servers:
  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed/dir"]
    enabled: true
```
**Sources:** `tests/test_mcp_runtime_integration.py:11-18` (Example config).

### Plugin-Based Loading
Plugins can bundle MCP servers by including them in their `plugin.yaml` manifest. The `DojoPluginRegistry` merges these server definitions into the runtime's active server list during initialization.

## Implementation Details: Code Entity Mapping

The following diagram maps the logical MCP concepts to the specific code entities within the `dojoagents` package.

**MCP Integration Entity Map**
```mermaid
graph TD
    subgraph "DojoAgents Core"
        R["Runtime [dojoagents/agent/runtime.py]"]
        TR["ToolRegistry [dojoagents/tools/registry.py]"]
    end

    subgraph "MCP Bridge [dojoagents/tools/mcp_tool.py]"
        MTL["_mcp_loop"]
        MST["MCPServerTask"]
        SH["SamplingHandler"]
        MTH["make_mcp_tool_handler"]
    end

    subgraph "External"
        S["MCP Server (Process)"]
    end

    R -- "calls" --> TR
    R -- "initializes" --> MST
    MST -- "runs on" --> MTL
    MST -- "spawns" --> S
    TR -- "references" --> MTH
    MTH -- "proxies to" --> S
    S -- "requests LLM via" --> SH
    SH -- "uses" --> R
```
**Sources:** `dojoagents/tools/mcp_tool.py:284-365` (MCPServerTask), `dojoagents/tools/mcp_tool.py:134-214` (SamplingHandler), `dojoagents/tools/mcp_tool.py:255-281` (make_mcp_tool_handler).

## Testing Patterns

Testing MCP integration involves mocking the asynchronous protocol exchange and ensuring the `Runtime` correctly registers tools.

1.  **Runtime Integration:** Tests verify that when a `ConfigStore` contains MCP definitions, the `Runtime` populates the `ToolRegistry` with prefixed tool names (e.g., `mcp_[server_name]_[tool_name]`).
    - *Example:* `tests/test_mcp_runtime_integration.py:10-39`()
2.  **Loop Management:** Ensures the background thread starts correctly and remains singleton.
    - *Example:* `tests/test_mcp_loop.py:9-12`()
3.  **Bridge Execution:** Uses `AsyncMock` to simulate MCP `ClientSession.call_tool` responses and verify the handler correctly parses `CallToolResult`.
    - *Example:* `tests/test_mcp_bridge.py:17-35`()

**Sources:** `tests/test_mcp_runtime_integration.py:1-39`, `tests/test_mcp_bridge.py:1-35`, `tests/test_mcp_loop.py:1-33`.

---

# Page: Dashboard: Backend

# Dashboard: Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/deps.py](dojoagents/dashboard/deps.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/dashboard/services/chat_session_service.py](dojoagents/dashboard/services/chat_session_service.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The DojoAgents backend is a high-performance **FastAPI** application designed to serve both the React-based Single Page Application (SPA) and the agentic API infrastructure. It acts as the orchestration layer that wires together the `Runtime` (agent loop, tools, and providers), financial data services, and persistent storage.

The backend is responsible for session management, real-time event streaming via Server-Sent Events (SSE), and providing a unified data gateway for financial market analysis.

## Application Architecture

The application is initialized via an app factory in `dojoagents/dashboard/server.py`. It manages a complex `lifespan` that preloads financial data, initializes the agent `Runtime`, and starts background maintenance tasks.

### Server Factory and Lifespan
The `create_app` function [dojoagents/dashboard/server.py:228-306]() configures the FastAPI instance, including:
*   **Middleware**: CORS for frontend communication and `PyInstrumentProfilerMiddleware` for performance debugging [dojoagents/dashboard/server.py:236-248]().
*   **Lifespan Management**: An `asynccontextmanager` handles the startup and shutdown sequences, including starting the `start_refresh_loop` for market data [dojoagents/dashboard/server.py:215-224]().
*   **Static Assets**: Serving the compiled React frontend via `setup_frontend_static_files` [dojoagents/dashboard/server.py:302-304]().

### Backend System Context
The following diagram illustrates how the Backend serves as the bridge between the user interface and the core agent logic.

**Diagram: Backend Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User/Frontend)"
        User["User Prompt"]
        UI["React Dashboard"]
    end

    subgraph "Code Entity Space (Backend)"
        FastAPI["FastAPI App (server.py)"]
        RT["Runtime (runtime.py)"]
        Loop["AgentLoop (loop.py)"]
        Registry["FinancialDomainRegistry"]
        RunMgr["AgentRunManager"]
    end

    User -->|POST /api/chat| FastAPI
    UI -->|GET /api/market| FastAPI
    FastAPI --> RunMgr
    RunMgr --> RT
    RT --> Loop
    FastAPI --> Registry
```
Sources: [dojoagents/dashboard/server.py:16-58](), [dojoagents/agent/runtime.py:34-44](), [dojoagents/dashboard/agent_runs.py:31-31]()

## Router Organization

The backend is modularized into specialized routers, each handling a specific domain of the dashboard or agent API.

| Router | Purpose | Key Routes |
| :--- | :--- | :--- |
| `chat_sessions` | Session lifecycle and history | `GET /api/chat/sessions`, `DELETE /api/chat/sessions/{id}` |
| `market` / `markets` | Real-time and historical market data | `GET /api/market/quote`, `GET /api/markets/indices` |
| `sector` / `sectors` | Industry taxonomy and analysis | `GET /api/sectors/tree`, `GET /api/sector/{id}/performance` |
| `portfolio` | Portfolio CRUD and performance | `POST /api/portfolio/orders`, `GET /api/portfolio/stats` |
| `utility` | System configuration and health | `GET /api/health`, `GET /api/config/llm` |

Sources: [dojoagents/dashboard/server.py:16-29](), [dojoagents/dashboard/deps.py:30-148]()

## Core Backend Services

The backend functionality is divided into three primary areas, detailed in the child pages:

### 1. Chat and Run API
This service handles the core interaction with the AI. It supports standard OpenAI-compatible requests and a specialized "Runs" API for long-running agentic tasks. It uses an `AgentEventSink` to stream internal agent thoughts and tool executions to the frontend via SSE.
*   **Key Class**: `AgentRunManager` [dojoagents/dashboard/agent_runs.py:31-31]()
*   **For details, see [Chat and Run API](#4.1)**

### 2. Financial Data Services
A data access layer that abstracts multiple financial data providers. It utilizes a `FinancialDomainRegistry` to manage specialized stores for K-lines, tickers, and sectors. It also manages the `start_refresh_loop` to keep dashboard data current.
*   **Key Class**: `FinancialDomainRegistry` [dojoagents/dashboard/services/financial_registry.py:34-34]()
*   **For details, see [Financial Data Services](#4.2)**

### 3. Portfolio Service
Provides the logic for managing virtual portfolios, calculating risk metrics (Sharpe, Volatility), and executing simulated orders. It integrates with the agent loop to allow AI-driven portfolio rebalancing.
*   **Key Class**: `PortfolioService` [dojoagents/dashboard/services/portfolio_service.py:10-10]()
*   **For details, see [Portfolio Service](#4.3)**

## Runtime Synchronization

A critical role of the backend is ensuring the `Runtime` stays in sync with user configuration changes made via the Dashboard UI. The function `_sync_runtime_agent_from_config` [dojoagents/dashboard/server.py:91-144]() dynamically updates the `AgentLoop` provider and model settings whenever the underlying `ConfigStore` is updated, allowing users to switch between models (e.g., OpenAI to Gemini) without restarting the server.

**Diagram: Configuration Flow**
```mermaid
graph LR
    Config["~/.dojo/agents.yaml"] -->|Load| CS["ConfigStore"]
    CS -->|Snapshot| RT["Runtime"]
    RT -->|Sync| Provider["OpenAI/Gemini Provider"]
    UI["Dashboard Settings"] -->|POST /api/utility/config| CS
```
Sources: [dojoagents/dashboard/server.py:91-144](), [dojoagents/config/loader.py:117-125]()

## Dependency Injection

The backend uses a dependency injection pattern via `dojoagents/dashboard/deps.py` to provide services to FastAPI routes. This ensures that components like the `KlineStore` or `PortfolioService` are only accessed when the application lifespan is active [dojoagents/dashboard/deps.py:24-27]().

Sources: [dojoagents/dashboard/deps.py:1-148]()

---

# Page: Chat and Run API

# Chat and Run API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/site/en/reference/cli.md](docs/site/en/reference/cli.md)
- [docs/site/en/reference/dashboard-api.md](docs/site/en/reference/dashboard-api.md)
- [docs/site/zh/reference/cli.md](docs/site/zh/reference/cli.md)
- [docs/site/zh/reference/dashboard-api.md](docs/site/zh/reference/dashboard-api.md)
- [dojoagents/cli/main.py](dojoagents/cli/main.py)
- [dojoagents/cli/tasks.py](dojoagents/cli/tasks.py)
- [dojoagents/cli/tasks_client.py](dojoagents/cli/tasks_client.py)
- [dojoagents/dashboard/agent_runs.py](dojoagents/dashboard/agent_runs.py)
- [dojoagents/dashboard/routers/chat_sessions.py](dojoagents/dashboard/routers/chat_sessions.py)
- [dojoagents/dashboard/web/src/api/agent.ts](dojoagents/dashboard/web/src/api/agent.ts)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentToolActivity.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentToolActivity.tsx)
- [dojoagents/dashboard/web/src/types/agent.ts](dojoagents/dashboard/web/src/types/agent.ts)
- [dojoagents/dashboard/web/src/utils/agentToolDetail.ts](dojoagents/dashboard/web/src/utils/agentToolDetail.ts)
- [tests/test_agent_run_manager.py](tests/test_agent_run_manager.py)
- [tests/test_cli_tasks.py](tests/test_cli_tasks.py)
- [tests/test_cli_tasks_client.py](tests/test_cli_tasks_client.py)

</details>



The **Chat and Run API** serves as the primary interface for interacting with DojoAgents via the Dashboard backend. It supports two main interaction patterns: a standard **Chat API** (OpenAI-compatible) for direct LLM interaction and a robust **Agent Run API** managed by the `AgentRunManager`. The latter provides lifecycle management for long-running agent tasks, including multi-step tool execution, Server-Sent Events (SSE) streaming, and run cancellation.

## 1. Interaction Models

DojoAgents provides two distinct ways to execute agent logic through the FastAPI backend:

| Feature | `POST /api/chat` | `POST /api/chat/runs` |
| :--- | :--- | :--- |
| **Primary Use** | Legacy / Simple streaming | Production Dashboard / CLI Tasks |
| **Lifecycle** | Synchronous Request/Response | Asynchronous Managed Run |
| **Streaming** | Standard SSE Delta | `AgentRunManager` Event Sink |
| **Cancellation** | Connection drop | Explicit `POST /api/chat/runs/{id}/cancel` |
| **Persistence** | Session-based | Event-logged with cursor support |

Sources: `dojoagents/dashboard/server.py` (App Router), `dojoagents/dashboard/agent_runs.py` [15-160]()

---

## 2. Managed Runs Lifecycle (`AgentRunManager`)

The `AgentRunManager` handles the execution of agents in a background thread pool, allowing the dashboard to track progress, capture intermediate tool results, and provide a persistent event log for the UI.

### 2.1 Run State Machine
A run transitions through several states defined by the `RunStatus` type: `running`, `done`, `error`, and `cancelled` [dojoagents/dashboard/agent_runs.py:15-15]().

### 2.2 Execution Flow
When a run is initiated via `POST /api/chat/runs`, the following sequence occurs:

1.  **Validation**: The system checks if the requested model supports the input modalities (e.g., text vs. images) using `validate_request_modalities` [dojoagents/dashboard/agent_runs.py:106-127]().
2.  **Creation**: An `AgentRunRecord` is created with a unique `run_id` [dojoagents/dashboard/agent_runs.py:163-164]().
3.  **Event Sink Binding**: An `AgentEventSink` is initialized. This sink intercepts events from the `AgentLoop` (planning, tool starts, tool results, thinking deltas) and appends them to the `AgentRunRecord.events` list [dojoagents/dashboard/agent_runs.py:172-176]().
4.  **Background Task**: The agent is executed in a background thread. If the request is part of a pipeline, `run_agent_with_tasks` is used to wrap the execution [dojoagents/dashboard/agent_runs.py:178-188]().

### 2.3 System Architecture Diagram

Title: Agent Run Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Client)"
        UI["DojoAgentPanel (React)"]
        CLI["dojoagents tasks run"]
    end

    subgraph "Code Entity Space (Backend)"
        Router["chat_runs.py Router"]
        ARM["AgentRunManager"]
        Record["AgentRunRecord"]
        Sink["AgentEventSink"]
        Loop["AgentLoop / Runtime"]
    end

    UI -- "POST /api/chat/runs" --> Router
    CLI -- "create_chat_run()" --> Router
    Router -- "create_run()" --> ARM
    ARM -- "instantiates" --> Record
    ARM -- "starts thread" --> Loop
    Loop -- "emits events" --> Sink
    Sink -- "append_event()" --> Record
    
    UI -- "GET /events?cursor=N" --> Router
    Router -- "wait_for_events()" --> Record
```
Sources: `dojoagents/dashboard/agent_runs.py` [130-200](), `dojoagents/cli/tasks_client.py` [68-95]()

---

## 3. Event Streaming and the Sink Model

DojoAgents uses a structured event model to communicate the agent's internal state to the frontend. This is facilitated by the `AgentEventSink`.

### 3.1 Event Types
Events are streamed as JSON objects via SSE. Key event types include:
*   `delta`: Text fragments for the final response.
*   `think_delta`: LLM "thinking" process fragments.
*   `tool_start` / `tool_result`: Metadata about tool invocation, including `call_id`, `latency_ms`, and `viz_blocks` [dojoagents/dashboard/web/src/api/agent.ts:152-213]().
*   `phase`: Indicates if the agent is `planning`, `tools`, or `answering`.

### 3.2 Server-Sent Events (SSE) Endpoint
`GET /api/chat/runs/{run_id}/events` allows clients to stream events. It supports a `cursor` parameter, enabling clients to resume streaming or fetch missed events without duplication [dojoagents/dashboard/agent_runs.py:99-103]().

### 3.3 Event Handling Logic

Title: Frontend Event Dispatching
```mermaid
sequenceDiagram
    participant S as Server (SSE)
    participant A as agent.ts (parseSseBlock)
    participant H as AgentStreamHandlers
    participant U as UI (AgentToolStep)

    S->>A: data: {"type": "tool_start", "tool": "execute_code", ...}
    A->>H: onToolStart()
    H->>U: Update ActivitySteps (status: 'running')
    S->>A: data: {"type": "tool_result", "ok": true, "data": {...}}
    A->>H: onToolResult()
    H->>U: Render VizBlocks / Artifacts
```
Sources: `dojoagents/dashboard/web/src/api/agent.ts` [118-213](), `dojoagents/dashboard/web/src/components/DojoAgent/AgentToolActivity.tsx` [83-163]()

---

## 4. CLI Task Integration

The Chat and Run API is also utilized by the `dojoagents` CLI to execute pipelines remotely on a running dashboard instance.

*   **Remote Execution**: When `dojoagents tasks run` is called without the `--local` flag, it uses `run_pipeline_via_dashboard` [dojoagents/cli/tasks.py:12-16]().
*   **Polling**: The CLI client polls `fetch_chat_run` until a terminal status (`done`, `error`, `cancelled`) is reached [dojoagents/cli/tasks_client.py:112-134]().
*   **Exit Codes**: The CLI maps the `AgentRunRecord` metadata (e.g., `pipeline_completed`, `validation_errors`) to process exit codes [dojoagents/cli/tasks.py:83-92]().

Sources: `dojoagents/cli/tasks.py` [65-92](), `dojoagents/cli/tasks_client.py` [137-162]()

---

## 5. Session and Artifact Management

The API integrates with `ChatSessionService` to manage persistent data associated with chat runs.

*   **Session Inputs**: `POST /api/chat/sessions/{id}/inputs` allows uploading files that the agent can read during a run [dojoagents/dashboard/routers/chat_sessions.py:148-167]().
*   **Session Outputs**: Tools like `execute_code` generate artifacts stored in the session's output directory. These are listed via `GET /api/chat/sessions/{id}/outputs` [dojoagents/dashboard/routers/chat_sessions.py:105-111]().
*   **Visualization**: Tool results often contain `viz_blocks`. The frontend uses `AgentVizBlockView` to render these financial charts and tables directly in the chat timeline [dojoagents/dashboard/web/src/components/DojoAgent/AgentToolActivity.tsx:19-76]().

Sources: `dojoagents/dashboard/routers/chat_sessions.py` [105-192](), `dojoagents/dashboard/web/src/types/agent.ts` [46-59]()

---

# Page: Financial Data Services

# Financial Data Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/dashboard/routers/market.py](dojoagents/dashboard/routers/market.py)
- [dojoagents/dashboard/routers/sector.py](dojoagents/dashboard/routers/sector.py)
- [dojoagents/dashboard/schemas/dojo_core.py](dojoagents/dashboard/schemas/dojo_core.py)
- [dojoagents/dashboard/schemas/stock.py](dojoagents/dashboard/schemas/stock.py)
- [dojoagents/dashboard/services/dojo_core_quote.py](dojoagents/dashboard/services/dojo_core_quote.py)
- [dojoagents/dashboard/services/dojo_data_gateway.py](dojoagents/dashboard/services/dojo_data_gateway.py)
- [dojoagents/dashboard/services/domain_api.py](dojoagents/dashboard/services/domain_api.py)
- [dojoagents/dashboard/services/financial_registry.py](dojoagents/dashboard/services/financial_registry.py)
- [dojoagents/dashboard/services/kline_store.py](dojoagents/dashboard/services/kline_store.py)
- [dojoagents/dashboard/services/market_refresh_jobs.py](dojoagents/dashboard/services/market_refresh_jobs.py)
- [dojoagents/dashboard/services/portfolio_allocation.py](dojoagents/dashboard/services/portfolio_allocation.py)
- [dojoagents/dashboard/services/portfolio_kline_fetch.py](dojoagents/dashboard/services/portfolio_kline_fetch.py)
- [dojoagents/dashboard/services/precompute_sector_daily.py](dojoagents/dashboard/services/precompute_sector_daily.py)
- [dojoagents/dashboard/services/sector_precomputed_store.py](dojoagents/dashboard/services/sector_precomputed_store.py)
- [dojoagents/dashboard/services/sector_scope_stats.py](dojoagents/dashboard/services/sector_scope_stats.py)
- [dojoagents/dashboard/services/stock_event_store.py](dojoagents/dashboard/services/stock_event_store.py)
- [dojoagents/dashboard/services/stock_fin_indicators_store.py](dojoagents/dashboard/services/stock_fin_indicators_store.py)
- [dojoagents/dashboard/services/stock_income_store.py](dojoagents/dashboard/services/stock_income_store.py)
- [dojoagents/dashboard/services/stock_news_store.py](dojoagents/dashboard/services/stock_news_store.py)
- [dojoagents/dashboard/services/stock_quote_filter.py](dojoagents/dashboard/services/stock_quote_filter.py)
- [dojoagents/dashboard/services/stock_store.py](dojoagents/dashboard/services/stock_store.py)
- [dojoagents/dashboard/store_manager.py](dojoagents/dashboard/store_manager.py)
- [dojoagents/dashboard/tools/domain_tools.py](dojoagents/dashboard/tools/domain_tools.py)
- [dojoagents/tools/dojo_sdk_tool.py](dojoagents/tools/dojo_sdk_tool.py)
- [dojoagents/tools/web_searcher.py](dojoagents/tools/web_searcher.py)
- [tests/dashboard/stores/test_kline_working_set.py](tests/dashboard/stores/test_kline_working_set.py)
- [tests/dashboard/stores/test_store_contracts.py](tests/dashboard/stores/test_store_contracts.py)
- [tests/dashboard/test_dojo_data_gateway.py](tests/dashboard/test_dojo_data_gateway.py)
- [tests/dashboard/test_domain_api_log_regressions.py](tests/dashboard/test_domain_api_log_regressions.py)
- [tests/dashboard/test_domain_api_optimizations.py](tests/dashboard/test_domain_api_optimizations.py)
- [tests/dashboard/test_stock_screen_filters.py](tests/dashboard/test_stock_screen_filters.py)
- [tests/test_config_multi_agent_plan.py](tests/test_config_multi_agent_plan.py)
- [tests/test_web_searcher.py](tests/test_web_searcher.py)

</details>



The Financial Data Services layer provides a unified, high-performance data access interface for the DojoAgents dashboard and agentic tools. It abstracts the complexities of upstream SDK calls, manages multi-level caching for market data (quotes, K-lines, financials), and orchestrates the precomputation of sector-level metrics.

## Architecture Overview

The data layer is organized into a hierarchy of specialized stores managed by a central registry. It bridges the gap between raw SDK responses and the structured schemas required by the dashboard.

### Data Flow Diagram

Title: Financial Data Flow and Store Orchestration
```mermaid
graph TD
    subgraph "External Providers"
        SDK["Dojo SDK (AsyncDojo)"]
        HF["HuggingFace (Precomputed Datasets)"]
    end

    subgraph "Gateway Layer"
        DDG["DojoDataGateway"]
    end

    subgraph "Domain Registry (FinancialDomainRegistry)"
        KS["KlineStore (Cache)"]
        SPS["SectorPrecomputedStore"]
        SS["StockStore"]
        SEC["SectorStore"]
        BS["BenchmarkStore"]
        PS["PortfolioStore"]
    end

    subgraph "Application Layer"
        API["domain_api.py (Resolvers)"]
        Tools["domain_tools.py (LLM Tools)"]
    end

    SDK --> DDG
    DDG --> SS
    DDG --> SEC
    DDG --> BS
    DDG --> KS
    
    HF --> SPS
    SPS -.-> KS
    
    SS & SEC & KS & SPS --> API
    API --> Tools
```
Sources: [dojoagents/dashboard/services/financial_registry.py:45-66](), [dojoagents/dashboard/services/dojo_data_gateway.py:110-112](), [dojoagents/dashboard/services/sector_precomputed_store.py:71-82]()

## Key Components

### DojoDataGateway
The `DojoDataGateway` acts as a robust wrapper around the `AsyncDojo` client. It provides:
*   **Resilience**: Implements error mapping for timeouts and unavailability [dojoagents/dashboard/services/dojo_data_gateway.py:123-134]().
*   **Normalization**: Maps inconsistent market codes (e.g., "cn"/"zh" to "sh") and ensures symbols are canonicalized [dojoagents/dashboard/services/dojo_data_gateway.py:72-82]().
*   **Bulk Optimization**: Attempts to use bulk K-line fetches (`get_all_klines_with_df`) before falling back to individual symbol requests [dojoagents/dashboard/services/dojo_data_gateway.py:168-185]().

### KlineStore (Candlestick Cache)
`KlineStore` manages the retrieval and caching of price bars. It handles the "Tail Limit" logic where users can request a specific number of bars relative to a date window [dojoagents/dashboard/services/kline_store.py:121-131]().

*   **Caching Strategy**: Uses a key-value cache based on symbol, timeframe, and date bounds [dojoagents/dashboard/services/kline_store.py:129-134]().
*   **Data Integration**: Merges real-time fetched K-lines with precomputed historical data from `SectorPrecomputedStore` to provide long-term performance analysis [dojoagents/dashboard/services/kline_store.py:108-110]().

### FinancialDomainRegistry
This class serves as the central orchestration point for all financial services. It is responsible for the lifecycle of every store and service in the system [dojoagents/dashboard/services/financial_registry.py:45-66]().

*   **Preload Phases**: To ensure dashboard responsiveness, it loads data in two phases:
    1.  Metadata stores (Sectors, Stocks, Benchmarks, Portfolios) [dojoagents/dashboard/services/financial_registry.py:27-40]().
    2.  Heavy data stores (K-lines) [dojoagents/dashboard/services/financial_registry.py:41-42]().

### SectorPrecomputedStore
To avoid expensive on-the-fly calculations for sector indices, this store manages Parquet-based datasets (often synced from HuggingFace) containing precomputed daily returns and constituent mappings [dojoagents/dashboard/services/sector_precomputed_store.py:71-82]().

| File | Purpose |
| :--- | :--- |
| `constituents.parquet` | Mapping of tickers to L1/L2/L3 sectors [dojoagents/dashboard/services/precompute_sector_daily.py:25-25](). |
| `sector_daily.parquet` | Daily index levels and returns for every sector scope [dojoagents/dashboard/services/precompute_sector_daily.py:26-26](). |
| `ticker_daily.parquet` | Normalized daily returns for individual stocks [dojoagents/dashboard/services/precompute_sector_daily.py:27-27](). |

Sources: [dojoagents/dashboard/services/financial_registry.py:68-119](), [dojoagents/dashboard/services/kline_store.py:86-107](), [dojoagents/dashboard/services/sector_precomputed_store.py:45-59]()

## Domain Resolvers and Tools

The `domain_api.py` file contains the logic to transform raw store data into complex response objects for the frontend and LLM tools.

Title: Natural Language to Code Entity Mapping (Financial Tools)
```mermaid
graph LR
    subgraph "Natural Language Prompt"
        NLP["'How did the tech sector perform?'"]
    end

    subgraph "Tool Layer (domain_tools.py)"
        TS["search_sector_taxonomy"]
        GA["get_sector_analysis"]
    end

    subgraph "Resolver Layer (domain_api.py)"
        BSA["build_sector_analysis"]
        RSP["resolve_sector_path"]
    end

    subgraph "Service Layer"
        SMS["SectorMoversService"]
        KLS["KlineStore"]
    end

    NLP --> TS
    TS --> RSP
    RSP --> GA
    GA --> BSA
    BSA --> SMS
    BSA --> KLS
```
Sources: [dojoagents/dashboard/tools/domain_tools.py:154-193](), [dojoagents/dashboard/services/domain_api.py:25-33]()

### Key Resolver Functions
*   **`resolve_sector_path`**: Converts a user-provided sector name or ID into a validated `ResolvedSectorPath` object [dojoagents/dashboard/tools/domain_tools.py:154-177]().
*   **`build_market_overview`**: Aggregates benchmark snapshots and sector movers for the "DojoMesh" view [dojoagents/dashboard/services/domain_api.py:9-15]().
*   **`build_ticker_quote_v1`**: Combines real-time price data with sector classification and basic financials for a specific ticker [dojoagents/dashboard/services/domain_api.py:42-43]().

## Background Jobs and Refresh

Market data is kept fresh through the `market_refresh_jobs.py` module.

*   **Daily Preload**: At 8:00 AM daily, the system triggers `client.preload_offline_data()` to update the local SDK cache [dojoagents/dashboard/services/market_refresh_jobs.py:17-31]().
*   **Registry Update**: After the SDK update, the registry calls `refresh_after_offline_data_update()` to invalidate internal caches and reload stores [dojoagents/dashboard/services/market_refresh_jobs.py:32-33]().

Sources: [dojoagents/dashboard/services/market_refresh_jobs.py:11-41](), [dojoagents/dashboard/services/financial_registry.py:121-162]()

---

# Page: Portfolio Service

# Portfolio Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/compressor.py](dojoagents/agent/compressor.py)
- [dojoagents/agent/escalation.py](dojoagents/agent/escalation.py)
- [dojoagents/agent/harness.py](dojoagents/agent/harness.py)
- [dojoagents/agent/harnesses/portfolio.py](dojoagents/agent/harnesses/portfolio.py)
- [dojoagents/agent/harnesses/portfolio_eval.py](dojoagents/agent/harnesses/portfolio_eval.py)
- [dojoagents/agent/harnesses/portfolio_task_intent.py](dojoagents/agent/harnesses/portfolio_task_intent.py)
- [dojoagents/dashboard/routers/portfolio.py](dojoagents/dashboard/routers/portfolio.py)
- [dojoagents/dashboard/schemas/domain_api.py](dojoagents/dashboard/schemas/domain_api.py)
- [dojoagents/dashboard/schemas/portfolio.py](dojoagents/dashboard/schemas/portfolio.py)
- [dojoagents/dashboard/services/kline_bar_utils.py](dojoagents/dashboard/services/kline_bar_utils.py)
- [dojoagents/dashboard/services/market_trading_calendar.py](dojoagents/dashboard/services/market_trading_calendar.py)
- [dojoagents/dashboard/services/portfolio_order_execution.py](dojoagents/dashboard/services/portfolio_order_execution.py)
- [dojoagents/dashboard/services/portfolio_order_resolution.py](dojoagents/dashboard/services/portfolio_order_resolution.py)
- [dojoagents/dashboard/services/portfolio_performance.py](dojoagents/dashboard/services/portfolio_performance.py)
- [dojoagents/dashboard/services/portfolio_service.py](dojoagents/dashboard/services/portfolio_service.py)
- [dojoagents/dashboard/services/sector_scope_performance.py](dojoagents/dashboard/services/sector_scope_performance.py)
- [dojoagents/dashboard/web/src/components/Entity/EntityCreateOrderButton.tsx](dojoagents/dashboard/web/src/components/Entity/EntityCreateOrderButton.tsx)
- [dojoagents/dashboard/web/src/components/Entity/EntitySnapshotPanel.tsx](dojoagents/dashboard/web/src/components/Entity/EntitySnapshotPanel.tsx)
- [dojoagents/dashboard/web/src/utils/agentFolioSync.ts](dojoagents/dashboard/web/src/utils/agentFolioSync.ts)
- [dojoagents/dashboard/web/src/utils/agentToolDetail.test.ts](dojoagents/dashboard/web/src/utils/agentToolDetail.test.ts)
- [dojoagents/dashboard/web/src/views/EntityView.tsx](dojoagents/dashboard/web/src/views/EntityView.tsx)
- [tests/dashboard/test_kline_window_limit.py](tests/dashboard/test_kline_window_limit.py)
- [tests/dashboard/test_portfolio_order_resolution.py](tests/dashboard/test_portfolio_order_resolution.py)
- [tests/dashboard/test_portfolio_orders.py](tests/dashboard/test_portfolio_orders.py)
- [tests/dashboard/test_portfolio_performance.py](tests/dashboard/test_portfolio_performance.py)
- [tests/dashboard/test_portfolio_ticker_resolution.py](tests/dashboard/test_portfolio_ticker_resolution.py)
- [tests/dashboard/test_ticker_price_trends_optimizations.py](tests/dashboard/test_ticker_price_trends_optimizations.py)

</details>



The Portfolio Service provides the core business logic for managing investment portfolios within DojoAgents. It handles the lifecycle of portfolios, from creation and candidate management to order execution and performance attribution.

## Core Components

### PortfolioService
The `PortfolioService` class is the primary entry point for portfolio operations. It coordinates between the persistence layer (`PortfolioStore`), market data services (`KlineStore`, `StockStore`), and performance calculators.

*   **CRUD Operations**: Manages `PortfolioDetail` and `PortfolioSummary` objects [dojoagents/dashboard/services/portfolio_service.py:34-53]().
*   **Order Management**: Orchestrates the preflight, placement, and execution of orders [dojoagents/dashboard/services/portfolio_service.py:14-21]().
*   **Performance Engine**: Triggers NAV (Net Asset Value) calculations and risk metric generation [dojoagents/dashboard/services/portfolio_service.py:57-65]().

### PortfolioStore
A filesystem-based persistence layer that stores portfolio data as JSON files. It tracks holdings, pending orders, filled orders, and capital configurations [dojoagents/dashboard/services/portfolio_store.py:22]().

## Order Execution Pipeline

The service implements a simulated execution pipeline that validates orders against real-world market constraints.

### 1. Order Preflight & Resolution
Before an order is accepted, it passes through `portfolio_order_resolution.py`. This ensures that tickers are valid for the target market and that the requested quantities/prices are realistic.
*   **Ticker Resolution**: Uses `resolve_ticker_symbol` to map agent-provided strings to canonical market tickers [dojoagents/dashboard/services/portfolio_service.py:33]().
*   **Validation**: Checks for sufficient cash (for buys) or sufficient position (for sells).

### 2. Execution Logic
Orders are processed by `process_pending_orders` [dojoagents/dashboard/services/portfolio_order_execution.py:18]().
*   **Fill Mechanism**: Orders are typically filled based on the closing price of the day or the `fill_price` if specified.
*   **Position Aggregation**: The system uses `aggregate_positions_bounded` to calculate the current state of holdings after replaying the order history [dojoagents/dashboard/services/portfolio_order_execution.py:15]().

### 3. Position Sync
The `SyncPortfolioPositionsRequest` allows agents to reconcile the internal portfolio state with external reality, effectively "resetting" holdings to a specific set of shares [dojoagents/dashboard/services/portfolio_service.py:51]().

## Performance and Risk Metrics

The service calculates comprehensive performance views (`PortfolioPerformanceView`) including daily NAV and standardized risk statistics.

### NAV Calculation
The `build_market_performance` function generates a time-series of the portfolio's value [dojoagents/dashboard/services/portfolio_performance.py:184-194]().
*   **Cash Replay**: Replays the cash balance by subtracting buy costs and adding sell proceeds over time [dojoagents/dashboard/services/portfolio_order_execution.py:19]().
*   **Market Valuation**: Multiplies current shares by historical daily closing prices from `KlineStore` [dojoagents/dashboard/services/portfolio_performance.py:117-156]().
*   **Benchmarking**: Compares the portfolio NAV against market indices like `^SPX` (US), `000001.SS` (CN), or `^HSI` (HK) [dojoagents/dashboard/services/portfolio_service.py:70]().

### Risk Statistics
The `compute_risk_stats` function provides the following metrics [dojoagents/dashboard/services/portfolio_performance.py:19-82]():

| Metric | Implementation Detail |
| :--- | :--- |
| **Cumulative Return** | Percentage change from start to end value. |
| **Volatility** | Annualized standard deviation of daily returns (252 trading days). |
| **Sharpe Ratio** | Risk-adjusted return (excess return / volatility). |
| **Max Drawdown** | The largest peak-to-trough decline in NAV. |
| **Calmar Ratio** | Annualized return divided by maximum drawdown. |

Sources: `dojoagents/dashboard/services/portfolio_service.py` [1-70](), `dojoagents/dashboard/services/portfolio_performance.py` [1-194](), `dojoagents/dashboard/services/portfolio_order_execution.py` [14-21]().

## Allocation Strategies
The service supports automated allocation via `AutoAllocateRequest` [dojoagents/dashboard/services/portfolio_service.py:36]().
*   **Equal Weight**: Distributes capital equally across all candidates.
*   **Market Cap Weighted**: Uses `allocate_market_cap_weighted` to assign weights based on the relative size of the companies [dojoagents/dashboard/services/portfolio_allocation.py:9]().
*   **Risk Parity**: (Conceptual) Distributes weights to equalize the risk contribution of each holding [dojoagents/dashboard/schemas/domain_api.py:10]().

## Agent Interaction & Harnessing

The `PortfolioTaskHarness` manages how the LLM interacts with portfolio tools, ensuring safety and task completion.

### Intent Classification
The harness uses `classify_portfolio_task` to determine if the agent is building a portfolio, trading, or simply analyzing [dojoagents/agent/harnesses/portfolio_task_intent.py:62-73]().

### Tool Guardrails
The harness blocks certain tool calls to prevent logical errors:
*   **Read-Only Protection**: Blocks mutating tools if the run was classified as analysis-only [dojoagents/agent/harnesses/portfolio.py:119-125]().
*   **Order Confirmation**: If a `STOP_CODE_NEEDS_USER_INPUT` is found, the harness blocks further `create_order` calls until the user confirms [dojoagents/agent/harnesses/portfolio.py:99-104]().

### Portfolio Entity Bridge
The following diagram maps the logical Portfolio entities to their code representations.

**Portfolio Entity to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_P["'Create a new portfolio'"]
        NL_O["'Buy 100 shares of AAPL'"]
        NL_V["'Show me my returns'"]
    end

    subgraph "Code Entity Space"
        PS["PortfolioService"]
        PD["PortfolioDetail (Schema)"]
        PO["PortfolioOrderView (Schema)"]
        PV["PortfolioPerformanceView (Schema)"]
        STORE["PortfolioStore (JSON Storage)"]
    end

    NL_P -->|calls| PS
    PS -->|creates| PD
    PD -->|persists to| STORE
    
    NL_O -->|triggers| PS
    PS -->|validates| PO
    
    NL_V -->|requests| PS
    PS -->|calculates| PV
```
Sources: `dojoagents/agent/harnesses/portfolio.py` [73-135](), `dojoagents/dashboard/schemas/portfolio.py` [34-53](), `dojoagents/agent/harnesses/portfolio_task_intent.py` [62-73]().

## Data Flow: Order Execution

This diagram illustrates the flow of an order from the Dashboard UI/Agent through to execution and performance update.

**Order Execution Flow**
```mermaid
sequenceDiagram
    participant UI as Dashboard / Agent
    participant SVC as PortfolioService
    participant RES as PortfolioOrderResolution
    participant EXEC as PortfolioOrderExecution
    participant KLINE as KlineStore
    participant STR as PortfolioStore

    UI->>SVC: create_order(ticker, qty, side)
    SVC->>RES: resolve_ticker_symbol(ticker)
    RES-->>SVC: Canonical Ticker (e.g., AAPL.US)
    SVC->>KLINE: get_or_fetch_kline(ticker)
    KLINE-->>SVC: Current Price
    SVC->>STR: save_pending_order()
    
    Note over SVC, EXEC: Background / Next Sync
    
    SVC->>EXEC: process_pending_orders()
    EXEC->>EXEC: replay_market_balance()
    EXEC->>STR: update_filled_orders()
    SVC->>SVC: build_market_performance()
    SVC-->>UI: PortfolioDetail (Updated NAV)
```
Sources: `dojoagents/dashboard/services/portfolio_service.py` [14-28](), `dojoagents/dashboard/services/portfolio_order_execution.py` [14-21](), `dojoagents/dashboard/services/portfolio_order_resolution.py` [1-20]().

## Frontend Integration
The Dashboard's **Folio View** interacts with this service via `folio.ts` API wrappers.
*   **Syncing**: `syncFolioFromAgentTool` invalidates the frontend cache and triggers a refresh when an agent successfully calls a `PORTFOLIO_MUTATING_TOOLS` [dojoagents/dashboard/web/src/utils/agentFolioSync.ts:10-26, 74-100]().
*   **Order UI**: The `EntityCreateOrderButton` allows users to manually initiate the order flow for a specific ticker [dojoagents/dashboard/web/src/components/Entity/EntityCreateOrderButton.tsx:32-155]().

Sources: `dojoagents/dashboard/web/src/utils/agentFolioSync.ts` [10-100](), `dojoagents/dashboard/web/src/components/Entity/EntityCreateOrderButton.tsx` [32-155]().

---

# Page: Dashboard: Frontend

# Dashboard: Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/dashboard/web/package-lock.json](dojoagents/dashboard/web/package-lock.json)
- [dojoagents/dashboard/web/package.json](dojoagents/dashboard/web/package.json)
- [dojoagents/dashboard/web/src/App.tsx](dojoagents/dashboard/web/src/App.tsx)
- [dojoagents/dashboard/web/src/components/ui/DojoButton.tsx](dojoagents/dashboard/web/src/components/ui/DojoButton.tsx)
- [dojoagents/dashboard/web/src/components/ui/DojoControls.css](dojoagents/dashboard/web/src/components/ui/DojoControls.css)
- [dojoagents/dashboard/web/src/components/ui/DojoInput.tsx](dojoagents/dashboard/web/src/components/ui/DojoInput.tsx)
- [dojoagents/dashboard/web/src/components/ui/DojoSelect.tsx](dojoagents/dashboard/web/src/components/ui/DojoSelect.tsx)
- [dojoagents/dashboard/web/src/components/ui/LoadingIndicator.css](dojoagents/dashboard/web/src/components/ui/LoadingIndicator.css)
- [dojoagents/dashboard/web/src/components/ui/index.ts](dojoagents/dashboard/web/src/components/ui/index.ts)
- [dojoagents/dashboard/web/src/i18n/messages/en.ts](dojoagents/dashboard/web/src/i18n/messages/en.ts)
- [dojoagents/dashboard/web/src/i18n/messages/zh.ts](dojoagents/dashboard/web/src/i18n/messages/zh.ts)
- [dojoagents/dashboard/web/vite.config.ts](dojoagents/dashboard/web/vite.config.ts)

</details>



The DojoAgents frontend is a high-performance React Single Page Application (SPA) named `alphadojo-web`. It serves as the primary interface for market analysis, portfolio management, and multi-agent interaction. Built with **Vite** and **TypeScript**, the dashboard provides a real-time, data-intensive environment that bridges the gap between financial data visualization and generative AI reasoning.

### Build Pipeline and Core Stack

The application utilizes a modern build pipeline designed for fast iteration and optimized delivery of heavy financial components.

*   **Build Tooling**: [Vite](https://vite.dev/) is used for the build pipeline, configured to handle complex chunking strategies for third-party vendors like Ant Design and Markdown parsers [dojoagents/dashboard/web/vite.config.ts:1-39]().
*   **Component System**: The UI is built on **Ant Design (antd)** [dojoagents/dashboard/web/package.json:12](), supplemented by a custom set of "Dojo" primitives for a consistent terminal-inspired financial aesthetic [dojoagents/dashboard/web/src/components/ui/DojoControls.css:1-335]().
*   **State Management**: Uses React Context for global state, including `AgentRunProvider` for streaming execution state [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx]() and `AgentModelProvider` for LLM configuration [dojoagents/dashboard/web/src/agent/AgentModelContext.tsx]().
*   **Localization (i18n)**: A robust i18n architecture supports English and Chinese, with type-safe message trees [dojoagents/dashboard/web/src/i18n/messages/zh.ts:1-241](), [dojoagents/dashboard/web/src/i18n/messages/en.ts:1-180]().

### Application Architecture

The frontend follows a "Shell and Pane" architecture where the `App` component manages the global navigation and the persistent `DojoAgentPanel`.

#### Component Entry Space to Code Entity Space
The following diagram maps the visual areas of the dashboard to their implementing React components and routes.

```mermaid
graph TD
    subgraph "App Shell [App.tsx]"
        Header["Header.tsx"]
        MainContent["MainView (Switch)"]
        AgentSidebar["DojoAgentPanel.tsx"]
    end

    Header -->|onTabChange| MainContent
    MainContent -->|"tab: market"| MarketView["MarketView.tsx"]
    MainContent -->|"tab: sector"| SectorView["SectorView.tsx"]
    MainContent -->|"tab: entity"| EntityView["EntityView.tsx"]
    MainContent -->|"tab: folio"| FolioView["FolioView.tsx"]

    AgentSidebar -.->|AgentRunContext| MainContent
    AgentSidebar -.->|AgentModelContext| Header
```
Sources: [dojoagents/dashboard/web/src/App.tsx:24-132](), [dojoagents/dashboard/web/src/components/Header.tsx]()

### Main Application Views

The dashboard is organized into four primary views, each accessible via the main navigation header [dojoagents/dashboard/web/src/App.tsx:33-61]().

| View | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Market** | High-level overview of global market health and indices. | `MarketView` |
| **Sector** | Taxonomy-based discovery of industry trends and movers. | `SectorView` |
| **Entity** | Deep-dive analysis of specific tickers (K-lines, financials). | `EntityView` |
| **Folio** | Portfolio tracking, risk analysis, and order execution. | `FolioView` |

For details on the specific data visualizations and financial logic within these views, see [Financial Views (Market, Sector, Entity, Folio)](#5.2).

### UI Component System

DojoAgents uses a custom set of UI primitives defined in `src/components/ui`. These components wrap standard HTML elements with the "Dojo" design system, supporting multiple sizes (`xs`, `sm`, `md`) and variants (`primary`, `secondary`, `error`).

*   **DojoButton**: Standardized button with loading and icon states [dojoagents/dashboard/web/src/components/ui/DojoButton.tsx:16-40]().
*   **DojoInput**: Form input with integrated labels and consistent focus styling [dojoagents/dashboard/web/src/components/ui/DojoInput.tsx:14-41]().
*   **DojoSelect**: Custom styled dropdowns with chevron icons [dojoagents/dashboard/web/src/components/ui/DojoSelect.tsx:22-83]().
*   **LoadingIndicator**: Orbit-based spinner used for both inline and full-page loading states [dojoagents/dashboard/web/src/components/ui/LoadingIndicator.css:1-106]().

### Agent Integration

The `DojoAgentPanel` is a persistent sidebar (or maximized overlay) that allows users to interact with the AI. It is decoupled from the main views but can interact with them through the `AgentRunContext`.

#### Natural Language to Protocol Mapping
This diagram illustrates how the frontend translates Agent responses into visual components using the internal protocol.

```mermaid
graph LR
    subgraph "Natural Language Space"
        LLM_OUT["LLM Markdown Response"]
    end

    subgraph "Code Entity Space"
        BLOCK_EXT["VIZ_DATA Extraction"]
        VIZ_PROTO["DASHBOARD_VIZ_PROTOCOL"]
        COMP_MAP["AgentVizPanel.tsx"]
    end

    LLM_OUT -->|Regex Match| BLOCK_EXT
    BLOCK_EXT -->|JSON Parse| VIZ_PROTO
    VIZ_PROTO -->|type: price_kline| COMP_MAP
    VIZ_PROTO -->|type: hbar_rank| COMP_MAP
```
Sources: [dojoagents/dashboard/web/src/components/DojoAgent/AgentVizPanel.tsx](), [dojoagents/dashboard/web/src/i18n/messages/en.ts:201-241]()

### Child Pages

*   [DojoAgent Panel](#5.1): Detailed breakdown of the chat interface, session persistence, and streaming state machine.
*   [Financial Views (Market, Sector, Entity, Folio)](#5.2): Deep dive into the four core dashboard views and their associated data fetching logic.
*   [Agent Visualization Protocol](#5.3): Technical specification of the `VIZ_DATA` format and how the agent renders complex charts directly in the chat.

Sources: [dojoagents/dashboard/web/src/App.tsx:1-132](), [dojoagents/dashboard/web/package.json:1-26](), [dojoagents/dashboard/web/vite.config.ts:1-40](), [dojoagents/dashboard/web/src/components/ui/index.ts:1-15]()

---

# Page: DojoAgent Panel

# DojoAgent Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx](dojoagents/dashboard/web/src/agent/AgentRunContext.tsx)
- [dojoagents/dashboard/web/src/agent/agentIndexedDb.ts](dojoagents/dashboard/web/src/agent/agentIndexedDb.ts)
- [dojoagents/dashboard/web/src/agent/agentIndexedDbPolicy.ts](dojoagents/dashboard/web/src/agent/agentIndexedDbPolicy.ts)
- [dojoagents/dashboard/web/src/agent/agentSessionPersist.ts](dojoagents/dashboard/web/src/agent/agentSessionPersist.ts)
- [dojoagents/dashboard/web/src/agent/agentStorage.ts](dojoagents/dashboard/web/src/agent/agentStorage.ts)
- [dojoagents/dashboard/web/src/agent/agentStoragePolicy.ts](dojoagents/dashboard/web/src/agent/agentStoragePolicy.ts)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentActivityTimeline.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentActivityTimeline.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentCommandPalette.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentCommandPalette.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentConversationCheckpoints.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentConversationCheckpoints.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentSessionInputFile.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentSessionInputFile.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentSessionInputsPanel.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentSessionInputsPanel.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentSessionOutputFile.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentSessionOutputFile.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentStatusPanel.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentStatusPanel.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/DojoAgentPanel.css](dojoagents/dashboard/web/src/components/DojoAgent/DojoAgentPanel.css)
- [dojoagents/dashboard/web/src/components/DojoAgent/DojoAgentPanel.tsx](dojoagents/dashboard/web/src/components/DojoAgent/DojoAgentPanel.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioOrderEventRail.tsx](dojoagents/dashboard/web/src/components/Folio/FolioOrderEventRail.tsx)
- [dojoagents/dashboard/web/src/utils/agentActivityTimeline.test.ts](dojoagents/dashboard/web/src/utils/agentActivityTimeline.test.ts)
- [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts](dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts)
- [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.test.ts](dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.test.ts)
- [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.ts](dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.ts)
- [dojoagents/dashboard/web/src/utils/agentSessionSearch.test.ts](dojoagents/dashboard/web/src/utils/agentSessionSearch.test.ts)
- [dojoagents/dashboard/web/src/utils/agentSessionSearch.ts](dojoagents/dashboard/web/src/utils/agentSessionSearch.ts)
- [dojoagents/dashboard/web/src/utils/agentVizContent.test.ts](dojoagents/dashboard/web/src/utils/agentVizContent.test.ts)
- [dojoagents/dashboard/web/src/utils/agentVizContent.ts](dojoagents/dashboard/web/src/utils/agentVizContent.ts)
- [dojoagents/dashboard/web/tsconfig.app.tsbuildinfo](dojoagents/dashboard/web/tsconfig.app.tsbuildinfo)

</details>



The `DojoAgentPanel` is the primary conversational interface of the DojoAgents dashboard. It provides a multi-modal chat environment supporting real-time streaming, tool execution visualization, session management, and file attachment handling.

## Layout and View Modes

The panel is implemented as a responsive component with three primary layout modes defined via CSS classes and React state.

| Mode | Trigger | CSS Class | Behavior |
| :--- | :--- | :--- | :--- |
| **Sidebar** | Default | `.dojo-agent-panel` | Occupies up to 50% of the viewport width, pushing main content. [dojoagents/dashboard/web/src/components/DojoAgent/DojoAgentPanel.css:1-17]() |
| **Maximized** | UI Toggle | `.dojo-agent-panel--maximized` | Fixed overlay covering the entire dashboard with an internal split-pane for history. [dojoagents/dashboard/web/src/components/DojoAgent/DojoAgentPanel.css:88-102]() |
| **Mobile** | Viewport < 900px | Media Queries | Switches to a vertical flex layout with hidden history rails. [dojoagents/dashboard/web/src/components/DojoAgent/DojoAgentPanel.css:209-219]() |

The panel utilizes a custom resize handle to allow users to adjust the width dynamically, managed by the `useAgentPanelWidth` hook. [dojoagents/dashboard/web/src/components/DojoAgent/DojoAgentPanel.tsx:21-22]()

## AgentRunContext: Streaming State Machine

The `AgentRunContext` manages the lifecycle of an agent's execution turn. It acts as a state machine that transitions through phases as it consumes Server-Sent Events (SSE) from the backend.

### Execution Phases
The `AgentLivePhase` type defines the current state of the active run:
*   `planning`: The agent is generating internal reasoning or "thought" blocks.
*   `tools`: The agent is invoking or awaiting results from external tools.
*   `answering`: The agent is streaming the final natural language response.
*   `done`: The run has completed and state is ready for persistence.
[dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:43-43]()

### Event Processing Pipeline
The context listens to the SSE stream via `streamAgentRunEvents` and updates the `InternalRunState`.

1.  **Text Deltas**: Appended via `appendTextDelta` to the active assistant message. [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:64-78]()
2.  **Thought Blocks**: Managed via `appendThinkStart`, `appendThinkDelta`, and `appendThinkEnd`. These blocks are often collapsed by default once finished. [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:84-132]()
3.  **Tool Invocations**: `appendToolStart` initializes a "running" state for a tool, which is later updated by `resolveToolResult` once the backend returns data or errors. [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:154-212]()

**Entity Mapping: Streaming Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Prompt"]
        Thinking["'I am thinking...'"]
        ToolUse["'Searching Market...'"]
        FinalAns["Final Response"]
    end

    subgraph "Code Entity Space"
        UI["DojoAgentPanel"]
        Ctx["AgentRunContext.tsx"]
        Util["agentActivityTimeline.ts"]
        
        UI -- "startRun()" --> Ctx
        Ctx -- "appendThinkDelta()" --> Util
        Ctx -- "resolveToolResult()" --> Util
        Util -- "AgentActivityStep[]" --> UI
    end

    UserMsg --> UI
    Thinking --> Ctx
    ToolUse --> Ctx
    FinalAns --> Ctx
```
Sources: [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:98-112](), [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:1-10]()

## Session Persistence

DojoAgents employs a "draft-and-persist" strategy to ensure data safety during long-running agent loops.

### Draft Storage
During a live stream, the current state of the conversation is frequently saved to `localStorage` using the `saveStreamDraft` and `saveActiveRunDraft` functions. This allows the UI to recover the exact state if the browser is refreshed mid-run. [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:147-172]()

### IndexedDB Persistence
Once a run is completed (`finishRun`), the final message list is persisted to a more permanent store.
*   **`persistSessionMessagesSync`**: The primary entry point for committing a finished conversation to storage. [dojoagents/dashboard/web/src/agent/agentSessionPersist.ts:41-41]()
*   **`AgentIndexedDb`**: Handles the underlying storage logic, ensuring large conversation histories do not hit `localStorage` limits. [dojoagents/dashboard/web/src/agent/agentIndexedDb.ts:1-10]()

## Activity Timeline Rendering

The `AgentActivityTimeline` component transforms a flat list of `AgentActivityStep` objects into a rich UI.

*   **Step Resolution**: The `resolveActivitySteps` utility normalizes legacy message formats into a unified timeline of text, thoughts, tools, and evaluation hints. [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:35-51]()
*   **Visualization Integration**: If a tool result contains visualization data, `collectVizBlocksFromSteps` extracts these for rendering in the `AgentVizPanel`. [dojoagents/dashboard/web/src/utils/agentVizContent.ts:52-56]()
*   **Conversation Checkpoints**: For long threads, `deriveConversationCheckpoints` generates a navigation rail (ticks) allowing users to jump to specific user-assistant exchanges. [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.ts:28-58]()

**Entity Mapping: Timeline Pipeline**
```mermaid
graph LR
    Raw["AgentChatMessage"] -- "resolveActivitySteps()" --> Steps["AgentActivityStep[]"]
    
    subgraph "Timeline Components"
        Steps -- "kind: 'think'" --> TB["AgentThinking"]
        Steps -- "kind: 'tool'" --> TA["AgentToolActivity"]
        Steps -- "kind: 'eval'" --> EH["AgentEvalHints"]
    end
    
    Steps -- "deriveConversationCheckpoints()" --> CP["AgentConversationCheckpoints"]
```
Sources: [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:35-51](), [dojoagents/dashboard/web/src/components/DojoAgent/AgentActivityTimeline.tsx:1-20]()

## Attachment Handling

The panel supports two categories of attachments: images and session files.

1.  **Images**: Users can paste images directly from the clipboard or drag-and-drop. `extractDataImageUrlFromClipboard` handles the data extraction, and images are limited by `AGENT_MAX_IMAGE_ATTACHMENTS`. [dojoagents/dashboard/web/src/utils/agentImageAttachments.ts:58-63]()
2.  **Session Files**: Non-image files are routed via `partitionAttachmentFiles`. [dojoagents/dashboard/web/src/utils/agentAttachmentRouting.ts:67-68]()
    *   **Upload**: Handled by `uploadSessionInputFile`, which interacts with the backend file service. [dojoagents/dashboard/web/src/utils/agentFileAttachments.ts:72-73]()
    *   **Panels**: `AgentSessionInputsPanel` and `AgentSessionOutputsPanel` display files associated with the current session context. [dojoagents/dashboard/web/src/components/DojoAgent/AgentSessionInputsPanel.tsx:1-10]()

## AgentCommandPalette

The `AgentCommandPalette` provides a quick-access interface for system commands (e.g., `/status`). It is triggered by specific keyboard inputs in the composer and allows for keyboard-driven navigation (`↵` to select). [dojoagents/dashboard/web/src/components/DojoAgent/AgentCommandPalette.tsx:10-43]()

The `/status` command specifically triggers the `AgentStatusPanel`, which fetches token usage, context window utilization, and compression statistics from `fetchAgentSessionTokenStatus`. [dojoagents/dashboard/web/src/components/DojoAgent/AgentStatusPanel.tsx:19-53]()

Sources:
*   [dojoagents/dashboard/web/src/components/DojoAgent/DojoAgentPanel.tsx:1-85]()
*   [dojoagents/dashboard/web/src/agent/AgentRunContext.tsx:1-112]()
*   [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:1-230]()
*   [dojoagents/dashboard/web/src/components/DojoAgent/AgentCommandPalette.tsx:1-43]()
*   [dojoagents/dashboard/web/src/components/DojoAgent/AgentStatusPanel.tsx:1-115]()
*   [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.ts:1-63]()

---

# Page: Financial Views (Market, Sector, Entity, Folio)

# Financial Views (Market, Sector, Entity, Folio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WECHAT.md](docs/WECHAT.md)
- [dojoagents/dashboard/routers/dojo_core.py](dojoagents/dashboard/routers/dojo_core.py)
- [dojoagents/dashboard/services/dojo_core_fin.py](dojoagents/dashboard/services/dojo_core_fin.py)
- [dojoagents/dashboard/services/fin_currency_conversion.py](dojoagents/dashboard/services/fin_currency_conversion.py)
- [dojoagents/dashboard/services/fin_indicators_utils.py](dojoagents/dashboard/services/fin_indicators_utils.py)
- [dojoagents/dashboard/services/forex_store.py](dojoagents/dashboard/services/forex_store.py)
- [dojoagents/dashboard/services/market_stats.py](dojoagents/dashboard/services/market_stats.py)
- [dojoagents/dashboard/services/portfolio_service.py](dojoagents/dashboard/services/portfolio_service.py)
- [dojoagents/dashboard/services/sector_constituents_list.py](dojoagents/dashboard/services/sector_constituents_list.py)
- [dojoagents/dashboard/web/src/api/entity.ts](dojoagents/dashboard/web/src/api/entity.ts)
- [dojoagents/dashboard/web/src/components/Entity/EntityCreateOrderButton.tsx](dojoagents/dashboard/web/src/components/Entity/EntityCreateOrderButton.tsx)
- [dojoagents/dashboard/web/src/components/Entity/EntitySnapshotPanel.tsx](dojoagents/dashboard/web/src/components/Entity/EntitySnapshotPanel.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioCandidatesPanel.tsx](dojoagents/dashboard/web/src/components/Folio/FolioCandidatesPanel.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioConfirmDialog.tsx](dojoagents/dashboard/web/src/components/Folio/FolioConfirmDialog.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioCreateOrderModal.tsx](dojoagents/dashboard/web/src/components/Folio/FolioCreateOrderModal.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioHoldingsPanel.tsx](dojoagents/dashboard/web/src/components/Folio/FolioHoldingsPanel.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioInlineConfig.tsx](dojoagents/dashboard/web/src/components/Folio/FolioInlineConfig.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioNavCurveChart.tsx](dojoagents/dashboard/web/src/components/Folio/FolioNavCurveChart.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioOverviewPanel.tsx](dojoagents/dashboard/web/src/components/Folio/FolioOverviewPanel.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioPortfolioMarketStats.tsx](dojoagents/dashboard/web/src/components/Folio/FolioPortfolioMarketStats.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioPortfolioSidebar.tsx](dojoagents/dashboard/web/src/components/Folio/FolioPortfolioSidebar.tsx)
- [dojoagents/dashboard/web/src/hooks/useFolioPortfolios.ts](dojoagents/dashboard/web/src/hooks/useFolioPortfolios.ts)
- [dojoagents/dashboard/web/src/styles/uiPrimitives.css](dojoagents/dashboard/web/src/styles/uiPrimitives.css)
- [dojoagents/dashboard/web/src/utils/folioConfigMarkets.test.ts](dojoagents/dashboard/web/src/utils/folioConfigMarkets.test.ts)
- [dojoagents/dashboard/web/src/utils/folioConfigMarkets.ts](dojoagents/dashboard/web/src/utils/folioConfigMarkets.ts)
- [dojoagents/dashboard/web/src/views/EntityView.css](dojoagents/dashboard/web/src/views/EntityView.css)
- [dojoagents/dashboard/web/src/views/EntityView.tsx](dojoagents/dashboard/web/src/views/EntityView.tsx)
- [dojoagents/dashboard/web/src/views/FolioView.css](dojoagents/dashboard/web/src/views/FolioView.css)
- [dojoagents/dashboard/web/src/views/MarketView.css](dojoagents/dashboard/web/src/views/MarketView.css)
- [dojoagents/dashboard/web/src/views/SectorView.css](dojoagents/dashboard/web/src/views/SectorView.css)
- [tests/dashboard/test_dojo_core_fin.py](tests/dashboard/test_dojo_core_fin.py)
- [tests/dashboard/test_fin_currency_conversion.py](tests/dashboard/test_fin_currency_conversion.py)
- [tests/dashboard/test_portfolio_ticker_resolution.py](tests/dashboard/test_portfolio_ticker_resolution.py)
- [tests/test_forex_store.py](tests/test_forex_store.py)

</details>



The DojoAgents dashboard provides four specialized financial views that allow users to navigate from a global market perspective down to individual security analysis and portfolio management. These views are powered by the `DojoDataGateway` and specialized services that handle K-line data, sector taxonomies, and portfolio accounting.

## DojoMesh (Market Overview)

DojoMesh serves as the high-level market overview. It displays multiple market columns (e.g., US, SH, HK) with hero cards showing real-time indices and market-wide statistics.

### Implementation and Layout
The layout is defined in `MarketView.css` using a flexible grid system.
- **Market Columns**: Markets are rendered as columns (`.mesh-market-column`) containing a `market-hero` card and sector rows [dojoagents/dashboard/web/src/views/MarketView.css:223-254]().
- **Hero Stats**: The `market-hero__stats` grid displays four primary metrics: Price, Change, Volume, and Turnover [dojoagents/dashboard/web/src/views/MarketView.css:309-328]().
- **Interactivity**: Users can add new markets via the `mesh-market-add` button, which triggers the `mesh-add-market-dialog` [dojoagents/dashboard/web/src/views/MarketView.css:145-192]().

### Data Flow
The `DojoDataGateway` fetches index quotes and market breadth data. This data is then cached in the frontend to ensure smooth transitions between market segments.

**Sources:** [dojoagents/dashboard/web/src/views/MarketView.css:1-350]()

---

## DojoSphere (Sector Taxonomy)

DojoSphere visualizes the three-level sector taxonomy (L1, L2, L3). It allows users to analyze industry performance and drill down into specific sub-sectors.

### Taxonomy Levels
- **L1 (Macro Sector)**: Broad categories like Technology or Healthcare.
- **L2 (Industry Group)**: Intermediate classifications.
- **L3 (Specific Industry)**: Granular industry segments.

### UI Components
The view uses a grid layout to display sector "cards" and fundamental metrics.
- **Sector Hero**: Displays the sector name, description, and primary metrics at the top of the view [dojoagents/dashboard/web/src/views/SectorView.css:34-41]().
- **Level Cards**: `.sphere-level-card` components represent different levels of the taxonomy, allowing for navigation between L1, L2, and L3 [dojoagents/dashboard/web/src/views/SectorView.css:274-306]().
- **Constituents**: A grid (`.sphere-constituents-grid`) lists the stocks belonging to the selected sector, organized by market [dojoagents/dashboard/web/src/views/SectorView.css:115-132]().

**Sources:** [dojoagents/dashboard/web/src/views/SectorView.css:1-310]()

---

## DojoCore (Entity Deep-Dive)

DojoCore is the deep-dive view for individual equities. It provides professional-grade charting, fundamental analysis, and valuation bands.

### Technical Architecture
The `EntityView` combines real-time price data with deep fundamental history.
- **Snapshot Panel**: The `EntitySnapshotPanel` displays the ticker identity, real-time quote, and a grid of key metrics (PE, PB, Market Cap) [dojoagents/dashboard/web/src/components/Entity/EntitySnapshotPanel.tsx:81-142]().
- **Sector Integration**: The `EntitySectorToolbar` allows users to see where a stock fits within the DojoSphere taxonomy and cycle through its primary/secondary classifications [dojoagents/dashboard/web/src/components/Entity/EntitySnapshotPanel.tsx:107-122]().
- **Order Integration**: Users can initiate trades directly from the entity view via the `EntityCreateOrderButton`, which interfaces with the Portfolio Service [dojoagents/dashboard/web/src/components/Entity/EntityCreateOrderButton.tsx:32-52]().

### Visual Logic: Natural Language to Code
This diagram shows how user actions in the Entity View map to specific React components and API calls.

**Entity View Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Look at Apple's PE ratio'"]
        B["'Buy 100 shares of AAPL'"]
        C["'What sector is this in?'"]
    end

    subgraph "Code Entity Space"
        A --> D["EntitySnapshotPanel (metricRows)"]
        D --> E["CORE_METRIC_COLUMN_COUNT"]
        
        B --> F["EntityCreateOrderButton"]
        F --> G["FolioCreateOrderModal"]
        G --> H["POST /api/folio/{id}/orders"]
        
        C --> I["EntitySectorToolbar"]
        I --> J["SectorPathSelection"]
    end
```

**Sources:** [dojoagents/dashboard/web/src/components/Entity/EntitySnapshotPanel.tsx:1-145](), [dojoagents/dashboard/web/src/components/Entity/EntityCreateOrderButton.tsx:1-52](), [dojoagents/dashboard/web/src/views/EntityView.css:1-250]()

---

## Folio (Portfolio Management)

The Folio view is a comprehensive management suite for portfolios, supporting multiple markets, multi-currency accounting, and performance attribution.

### Core Components
- **Portfolio Sidebar**: Manages the list of portfolios, allowing for creation, selection, and search [dojoagents/dashboard/web/src/views/FolioView.css:76-110]().
- **NAV Curve Chart**: The `FolioNavCurveChart` renders the Net Asset Value (NAV) performance against benchmarks using SVG paths [dojoagents/dashboard/web/src/components/Folio/FolioNavCurveChart.tsx:157-222]().
- **Order Execution**: Handles order creation with price pre-fetching and validation [dojoagents/dashboard/web/src/components/Folio/FolioCreateOrderModal.tsx:43-112]().

### Portfolio Service and Logic
The backend logic in `portfolio_service.py` handles the heavy lifting of performance calculation.
- **Position Aggregation**: `aggregate_positions_bounded` calculates holdings at any point in time based on historical orders [dojoagents/dashboard/services/portfolio_service.py:14-21]().
- **Benchmark Alignment**: `alignMarketSeriesToMasterDates` ensures that portfolio returns are correctly compared against benchmarks like SPX or HSI even when market calendars differ [dojoagents/dashboard/web/src/components/Folio/FolioNavCurveChart.tsx:98-106]().
- **Currency Conversion**: The service uses `fin_currency_conversion.py` to normalize multi-market portfolios into a single base currency (usually USD) for NAV calculation.

### Portfolio State Machine
The following diagram illustrates the flow from a user order to the updated performance view.

**Portfolio Update Flow**
```mermaid
sequenceDiagram
    participant User
    participant UI as FolioCreateOrderModal
    participant API as PortfolioService
    participant Store as PortfolioStore
    participant Calc as PortfolioPerformance

    User->>UI: Input Qty/Price/Ticker
    UI->>API: POST /api/folio/{id}/orders
    API->>API: process_pending_orders()
    API->>Store: Save Order
    API->>Calc: build_market_performance()
    Calc->>API: Return NAV Series
    API->>UI: SSE Event: FOLIO_UPDATED
    UI->>User: Update NavCurveChart
```

**Sources:** [dojoagents/dashboard/services/portfolio_service.py:1-212](), [dojoagents/dashboard/web/src/hooks/useFolioPortfolios.ts:136-206](), [dojoagents/dashboard/web/src/components/Folio/FolioNavCurveChart.tsx:1-222](), [dojoagents/dashboard/web/src/views/FolioView.css:1-340]()

---

# Page: Agent Visualization Protocol

# Agent Visualization Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/canvas_protocol.py](dojoagents/agent/canvas_protocol.py)
- [dojoagents/agent/dashboard_tool_protocol.py](dojoagents/agent/dashboard_tool_protocol.py)
- [dojoagents/agent/execute_code_guardrails.py](dojoagents/agent/execute_code_guardrails.py)
- [dojoagents/agent/hooks/turn_completion.py](dojoagents/agent/hooks/turn_completion.py)
- [dojoagents/agent/loop.py](dojoagents/agent/loop.py)
- [dojoagents/agent/presenters.py](dojoagents/agent/presenters.py)
- [dojoagents/agent/turn_completion.py](dojoagents/agent/turn_completion.py)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentThinking.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentThinking.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/viz/AgentMarketBadge.tsx](dojoagents/dashboard/web/src/components/DojoAgent/viz/AgentMarketBadge.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/viz/AgentVizPanel.css](dojoagents/dashboard/web/src/components/DojoAgent/viz/AgentVizPanel.css)
- [dojoagents/dashboard/web/src/components/DojoAgent/viz/AgentVizPanel.tsx](dojoagents/dashboard/web/src/components/DojoAgent/viz/AgentVizPanel.tsx)
- [dojoagents/dashboard/web/src/utils/marketDisplay.ts](dojoagents/dashboard/web/src/utils/marketDisplay.ts)
- [dojoagents/tools/agent_viz.py](dojoagents/tools/agent_viz.py)
- [dojoagents/tools/executor.py](dojoagents/tools/executor.py)
- [tests/test_agent_viz_tool.py](tests/test_agent_viz_tool.py)
- [tests/test_execute_code_guardrails.py](tests/test_execute_code_guardrails.py)

</details>



The **Agent Visualization Protocol** defines the structured communication between the agent runtime and the dashboard frontend for rendering interactive financial visualizations. It encompasses the `DASHBOARD_VIZ_PROTOCOL` system prompt, the `agent_viz_build` tool, and the `AgentVizPanel` rendering architecture.

## Overview

The protocol shifts the agent away from generating raw code (e.g., ECharts or JavaScript) toward emitting structured `viz_blocks`. These blocks are processed by the dashboard to render native React components for market data, portfolios, and analytical charts.

### Implementation Core
*   **Prompt Protocol**: `DASHBOARD_VIZ_PROTOCOL` in `dojoagents/agent/canvas_protocol.py` provides the LLM with JSON schemas and usage guidelines [dojoagents/agent/canvas_protocol.py:11-145]().
*   **Data Tool**: `agent_viz_build` (defined in `dojoagents/tools/agent_viz.py`) transforms raw tool outputs or Python computation results into `viz_blocks` [dojoagents/tools/agent_viz.py:8-26]().
*   **Automatic Extraction**: The `ToolExecutor` and `ToolResultPresenterRegistry` automatically extract visualization markers from tool outputs [dojoagents/tools/executor.py:149-160](), [dojoagents/agent/presenters.py:57-91]().

## Visualization Data Flow

The following diagram illustrates how natural language requests for data are transformed into structured UI components.

### From Request to Render
```mermaid
graph TD
    User["User Query (e.g. 'Plot NVDA price')"] --> LLM["LLM (AgentLoop)"]
    LLM -- "Calls Tool" --> SDK["DojoSDK Tools / execute_code"]
    SDK -- "Returns Raw Data" --> Executor["ToolExecutor"]
    
    subgraph "Code Entity Space: Backend"
        Executor --> Presenter["ToolResultPresenterRegistry"]
        Presenter --> VizBuild["agent_viz_build (Mapper Functions)"]
        VizBuild -- "Generates" --> VizBlock["viz_block (JSON)"]
    end
    
    VizBlock -- "SSE Event" --> Frontend["DojoAgentPanel (React)"]
    
    subgraph "Code Entity Space: Frontend"
        Frontend --> VizPanel["AgentVizPanel.tsx"]
        VizPanel --> Components["KPI / Kline / Table Components"]
    end
```
Sources: [dojoagents/agent/loop.py:126-140](), [dojoagents/tools/executor.py:178-187](), [dojoagents/agent/presenters.py:56-102](), [dojoagents/tools/agent_viz.py:64-75]().

## Visualization Block Types

The protocol supports several specialized `viz_block` types tailored for financial analysis.

| Kind | Purpose | Key Data Fields |
| :--- | :--- | :--- |
| `price_kline` | Candlestick charts | `ticker`, `market`, `klines` (OHLCV) |
| `line` | Time series / NAV curves | `series` (id, label, points) |
| `kpi_row` | Headline metrics | `metrics` (label, value, trend) |
| `hbar_rank` | Gainer/Loser rankings | `gainers`, `losers` (label, value) |
| `donut` | Allocation / Weights | `slices` (label, value) |
| `quote_card` | Real-time snapshot | `ticker`, `last_price`, `change_percent` |
| `table` | Tabular data | `columns`, `rows` |

Sources: [dojoagents/agent/canvas_protocol.py:22-75](), [dojoagents/tools/agent_viz.py:14-26]().

## The `agent_viz_build` Tool

The `agent_viz_build` tool is the primary mechanism for the agent to explicitly request a visualization. It supports a `mapping_hint` parameter that allows the tool to automatically infer the correct visualization type from common data structures (e.g., `ticker_kline`, `portfolio_analysis`) [dojoagents/tools/agent_viz.py:31-135]().

### Auto-Visualization Logic
The `ToolResultPresenterRegistry` attempts to build `viz_blocks` automatically even if the LLM does not call `agent_viz_build`, provided the tool name is in `_LIST_MAPPABLE_TOOLS` (e.g., `search_company_ticker`, `screen_market_stocks`) [dojoagents/agent/presenters.py:12-18](), [dojoagents/agent/presenters.py:72-91]().

## `execute_code` and VIZ_DATA Extraction

When the agent uses `execute_code` for custom data processing (e.g., calculating a moving average in Pandas), it follows a specific extraction protocol:

1.  **Computation**: The script runs in a sandbox and prints a JSON object prefixed with `VIZ_DATA` [dojoagents/agent/canvas_protocol.py:79-82]().
2.  **Extraction**: The `ToolExecutor` uses `extract_viz_payload_from_content` to find this marker in the stdout [dojoagents/tools/executor.py:149-150]().
3.  **Enrichment**: The `enrich_execute_code_tool_result` function in the presenter layer processes this data into a `viz_block` [dojoagents/agent/presenters.py:59-60]().

### Guardrails
To maintain data fidelity, `execute_code_guardrails.py` blocks scripts that hardcode market data instead of fetching it via `dojo_tools` [dojoagents/agent/execute_code_guardrails.py:15-32]().
*   **Reason**: `hardcoded_market_data` [dojoagents/agent/execute_code_guardrails.py:35-41]().
*   **Reason**: `presentation_only` (blocking scripts that only print ASCII tables) [dojoagents/agent/execute_code_guardrails.py:42-48]().

## Frontend Rendering

The `AgentVizPanel` component in the React dashboard is responsible for rendering the array of `viz_blocks` returned in a tool result.

### Component Architecture
*   **AgentVizPanel**: Iterates through `viz_blocks` and selects the appropriate sub-component based on the `kind` field.
*   **AgentMarketBadge**: A utility component used within tables and cards to display consistent market identifiers (US, CN, HK) with localized styling.
*   **Market Display**: The `marketDisplay.ts` utility provides normalization logic for market codes (e.g., converting `sh`/`sz` to `cn`) [dojoagents/tools/agent_viz.py:29-35]().

### Logical Entity Mapping
```mermaid
graph LR
    subgraph "Backend Entities"
        ToolRes["ToolResult (viz_blocks: [])"]
        Mapper["MapperFn (agent_viz.py)"]
    end

    subgraph "Frontend Entities"
        VizPanel["AgentVizPanel.tsx"]
        MarketBadge["AgentMarketBadge.tsx"]
        Timeline["AgentThinking.tsx (Deprecated)"]
    end

    ToolRes -- "Serializes" --> VizPanel
    Mapper -- "Determines Kind" --> VizPanel
    VizPanel -- "Uses" --> MarketBadge
```
Sources: [dojoagents/agent/models.py:136](), [dojoagents/tools/agent_viz.py:11](), [dojoagents/dashboard/web/src/components/DojoAgent/AgentThinking.tsx:53-54]().

## Turn Completion and Visualization Policy

The `TurnCompletionHook` and `VizPolicyContext` regulate when visualizations are allowed.

*   **Blocking**: Visualizations may be blocked in sensitive contexts, such as during portfolio mutation or trade confirmation, to prevent UI clutter or distraction from critical actions [dojoagents/agent/turn_completion.py:180-193]().
*   **Absorbing**: If the `VizPolicy` determines a visualization is forbidden for the current scene, the `absorb_tools_from_llm_result` function can strip `agent_viz_build` calls from the agent's response before execution [dojoagents/agent/turn_completion.py:109-125]().

Sources: [dojoagents/agent/hooks/turn_completion.py:11-51](), [dojoagents/agent/turn_completion.py:180-193]().

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [VERSION](VERSION)
- [docs/site/en/reference/plugin-manifest.md](docs/site/en/reference/plugin-manifest.md)
- [docs/site/zh/reference/plugin-manifest.md](docs/site/zh/reference/plugin-manifest.md)
- [dojoagents/dashboard/schemas/chat_sessions.py](dojoagents/dashboard/schemas/chat_sessions.py)
- [dojoagents/plugins/registry.py](dojoagents/plugins/registry.py)

</details>



The DojoAgents Plugin System is a flexible architecture designed to extend the core agent runtime without modifying the internal codebase. It enables the registration of new tools, the interception of agent events via lifecycle hooks, the injection of skills, and the integration of external Model Context Protocol (MCP) servers. The system is managed by the `DojoPluginRegistry`, which handles discovery across built-in and user-defined directories.

## Overview of DojoPluginRegistry

The `DojoPluginRegistry` serves as the central management hub for all extensions. It is responsible for scanning directories, parsing manifests, and loading both Python-based imperative plugins and JSON/YAML-based declarative hooks.

### Discovery Logic
The registry scans two primary locations for plugins:
1.  **Built-in Plugins**: Located within the package at `dojoagents/plugins/built_in` [dojoagents/plugins/registry.py:114-115]().
2.  **User Plugins**: Located in the user's home directory at `~/.dojo/plugins` [dojoagents/plugins/registry.py:118-119]().

### Plugin Discovery Flow
The following diagram illustrates how the `DojoPluginRegistry` bridges the physical file system to the runtime entity space.

**Plugin Loading Architecture**
```mermaid
graph TD
    subgraph "File System (Natural Language Space)"
        A["~/.dojo/plugins/my-plugin/"]
        B["dojoagents/plugins/built_in/guardrails/"]
    end

    subgraph "DojoPluginRegistry (Code Entity Space)"
        C["_scan_directory()"]
        D["PluginManifest"]
        E["_load_plugin()"]
        F["DojoPluginContext"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G["_hooks (Dict[str, List[Callable]])"]
    F --> H["_tools (List[ToolSpec])"]
    F --> I["_mcp_configs (Dict)"]

    style C fill:none,stroke-dasharray: 5 5
    style E fill:none,stroke-dasharray: 5 5
```
**Sources:** [dojoagents/plugins/registry.py:73-121](), [dojoagents/plugins/registry.py:123-184]()

## Plugin Loading Mechanisms

DojoAgents supports multiple ways to define plugin behavior, catering to both simple configuration-based extensions and complex Python integrations.

### 1. Declarative Manifests
Plugins are identified by the presence of a `plugin.yaml` or `plugin.json` file [dojoagents/plugins/registry.py:135-137](). These manifests define metadata such as `name`, `version`, and the capabilities the plugin provides (e.g., `provides_tools`, `provides_hooks`) [dojoagents/plugins/registry.py:39-48]().

### 2. Python Imperative Hooks
If a plugin directory contains an `__init__.py`, the registry attempts to load it as a Python module using `importlib` [dojoagents/plugins/registry.py:3-4](). The plugin can then use the `DojoPluginContext` to register dynamic logic:
*   **`register_hook(hook_name, callback)`**: Attaches a Python function to a specific lifecycle event [dojoagents/plugins/registry.py:57-61]().
*   **`register_tool(name, schema, handler)`**: Registers a new tool that the agent can invoke [dojoagents/plugins/registry.py:63-70]().

### 3. Declarative Shell Hooks
Plugins can also define "shell hooks" in a `hooks.json` file. These allow developers to run shell commands or scripts in response to agent events without writing Python code. These hooks often use regex matchers to trigger actions based on LLM output or tool results.

For more details on directory structures and manifest fields, see [Plugin Manifest and Discovery](#6.1).

**Sources:** [dojoagents/plugins/registry.py:142-164](), [docs/site/en/reference/plugin-manifest.md:7-15]()

## Lifecycle Hooks and Event Integration

The plugin system integrates with the `strands-agents` event loop through a set of predefined lifecycle hooks. These hooks allow plugins to inspect or modify data as it flows through the `AgentLoop`.

### Supported Hooks
The registry validates hooks against a set of `VALID_HOOKS` [dojoagents/plugins/registry.py:16-27]():
*   **Session Lifecycle**: `on_session_start`, `on_session_end`.
*   **LLM Interaction**: `pre_llm_call`, `post_llm_call`, `transform_llm_output`.
*   **Tool Execution**: `pre_tool_call`, `post_tool_call`, `transform_tool_result`.

### Claude Compatibility
To support the ecosystem of Claude Desktop plugins, DojoAgents provides a mapping layer `CLAUDE_TO_DOJO_HOOKS` that translates Claude-style hook names (e.g., `UserPromptSubmit`) to native Dojo hooks (e.g., `pre_llm_call`) [dojoagents/plugins/registry.py:29-35]().

**Hook Execution Context**
```mermaid
graph LR
    subgraph "AgentLoop (strands-agents)"
        Loop["run()"]
    end

    subgraph "DojoPluginBridge"
        Trigger["trigger_hooks(hook_name)"]
    end

    subgraph "Plugins"
        H1["on_session_start"]
        H2["pre_tool_call"]
        H3["GuardrailCheck"]
    end

    Loop --> Trigger
    Trigger --> H1
    Trigger --> H2
    H3 -- "GuardrailHaltException" --> Loop
```
**Sources:** [dojoagents/plugins/registry.py:16-35](), [docs/site/en/reference/plugin-manifest.md:30-43]()

For details on implementing these hooks and using the `GuardrailHaltException` for safety, see [Lifecycle Hooks and Guardrails](#6.2).

## Integration Capabilities

Beyond simple hooks and tools, plugins serve as a bridge for several advanced features:

| Capability | Description | Code Reference |
| :--- | :--- | :--- |
| **MCP Servers** | Plugins can define `mcpServers` in their manifests, which are merged into the global agent configuration. | [dojoagents/plugins/registry.py:82]() |
| **Skill Injection** | Plugins can provide directories containing `.md` skill definitions to be loaded by the `SkillManager`. | [dojoagents/plugins/registry.py:81]() |
| **Path Resolution** | Manifests support template variables like `${DOJO_PLUGIN_ROOT}` to ensure portable path references. | [dojoagents/plugins/registry.py:87-92]() |
| **Environment Injection** | Plugins can inject their `bin/` directories into the system `PATH` for the agent's execution environment. | [docs/site/en/reference/plugin-manifest.md:59]() |

**Sources:** [dojoagents/plugins/registry.py:81-97](), [docs/site/en/reference/plugin-manifest.md:45-54]()

---

# Page: Plugin Manifest and Discovery

# Plugin Manifest and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [VERSION](VERSION)
- [docs/site/en/reference/plugin-manifest.md](docs/site/en/reference/plugin-manifest.md)
- [docs/site/zh/reference/plugin-manifest.md](docs/site/zh/reference/plugin-manifest.md)
- [dojoagents/dashboard/schemas/chat_sessions.py](dojoagents/dashboard/schemas/chat_sessions.py)
- [dojoagents/plugins/registry.py](dojoagents/plugins/registry.py)
- [dojoagents/skills/built_in/plan/SKILL.md](dojoagents/skills/built_in/plan/SKILL.md)
- [dojoagents/skills/built_in/subagent-driven-development/SKILL.md](dojoagents/skills/built_in/subagent-driven-development/SKILL.md)
- [dojoagents/skills/built_in/writing-plans/SKILL.md](dojoagents/skills/built_in/writing-plans/SKILL.md)
- [dojoagents/tools/plugin_manage.py](dojoagents/tools/plugin_manage.py)

</details>



The DojoAgents plugin system enables modular extension of the agent's capabilities through a structured discovery and loading process. The `DojoPluginRegistry` manages the lifecycle of plugins, supporting both native Dojo manifests and Claude-compatible plugin formats.

## Plugin Manifest Formats

DojoAgents identifies plugins by scanning for specific manifest files within subdirectories of the plugin search paths.

### Supported Manifest Files
A directory is recognized as a plugin if it contains one of the following files:
*   `plugin.yaml`: Native Dojo manifest format [dojoagents/plugins/registry.py:142-146]().
*   `.claude-plugin/plugin.json`: Claude compatibility manifest [dojoagents/plugins/registry.py:149-154]().
*   `plugin.json`: Alternative Claude compatibility manifest [dojoagents/plugins/registry.py:157-162]().

### Manifest Schema
The `PluginManifest` dataclass represents the parsed configuration of a plugin [dojoagents/plugins/registry.py:38-47]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | Unique identifier for the plugin. |
| `version` | `str` | Plugin version (defaults to current system version). |
| `description`| `str` | Human-readable description of plugin functionality. |
| `provides_tools`| `List[str]`| List of tool names exposed by the plugin. |
| `provides_hooks`| `List[str]`| List of lifecycle hooks implemented by the plugin. |
| `path` | `str` | Absolute filesystem path to the plugin directory. |
| `source` | `str` | Origin of the plugin (`built_in` or `user`). |
| `is_claude` | `bool` | Flag indicating if the plugin uses Claude compatibility mode. |

**Sources:** [dojoagents/plugins/registry.py:38-47](), [docs/site/en/reference/plugin-manifest.md:18-28]()

---

## Discovery and Scanning

The `DojoPluginRegistry.discover_and_load()` method orchestrates the scanning process [dojoagents/plugins/registry.py:99-121]().

### Search Locations
1.  **Built-in Plugins**: Located at `dojoagents/plugins/built_in/` relative to the package root [dojoagents/plugins/registry.py:114-115]().
2.  **User Plugins**: Located at `~/.dojo/plugins/`. This directory is automatically created if it does not exist [dojoagents/plugins/registry.py:118-119](), [dojoagents/plugins/registry.py:125-126]().

### Path Resolution and Template Expansion
During loading, the registry resolves environment-specific path templates within the manifest to ensure portability. The method `_resolve_manifest_paths` recursively replaces the following placeholders [dojoagents/plugins/registry.py:87-97]():
*   `${DOJO_PLUGIN_ROOT}`: Resolves to the plugin's absolute directory path.
*   `${CLAUDE_PLUGIN_ROOT}`: Resolves to the plugin's absolute directory path (for compatibility).

**Discovery Data Flow**
The following diagram illustrates how the `DojoPluginRegistry` transforms filesystem directories into runtime entities.

**Plugin Discovery Pipeline**
```mermaid
graph TD
    subgraph "Filesystem Space"
        DIR_A["~/.dojo/plugins/my_plugin/"]
        YAML["plugin.yaml"]
        INIT["__init__.py"]
        DIR_A --> YAML
        DIR_A --> INIT
    end

    subgraph "Code Entity Space"
        REG["DojoPluginRegistry"]
        SCAN["_scan_directory()"]
        LOAD["_load_plugin()"]
        MANIFEST["PluginManifest"]
        IMPL["importlib.util.spec_from_file_location"]
    end

    REG -- "triggers" --> SCAN
    SCAN -- "reads" --> YAML
    SCAN -- "creates" --> MANIFEST
    MANIFEST -- "passed to" --> LOAD
    LOAD -- "loads module" --> IMPL
    IMPL -- "executes" --> INIT
```
**Sources:** [dojoagents/plugins/registry.py:99-121](), [dojoagents/plugins/registry.py:123-184]()

---

## Module Loading and Injection

Once a manifest is identified, the registry performs several initialization steps to integrate the plugin into the runtime.

### Python Module Loading
If an `__init__.py` exists in the plugin root, it is loaded dynamically using `importlib` [dojoagents/plugins/registry.py:3-4]().
1.  The plugin directory is added to `sys.path` [dojoagents/plugins/registry.py:228]().
2.  The module is loaded via `spec_from_file_location` [dojoagents/plugins/registry.py:230]().
3.  If the module defines a `setup(context: DojoPluginContext)` function, it is invoked to allow imperative registration of tools and hooks [dojoagents/plugins/registry.py:245-247]().

### Bin/ PATH Injection
If a plugin directory contains a `bin/` subdirectory, that path is automatically prepended to the `PATH` environment variable for the current process [dojoagents/plugins/registry.py:218-223](). This allows plugins to provide CLI utilities or binary dependencies that sandboxed tools can execute.

### MCP Server Integration
Plugins can define Model Context Protocol (MCP) servers within their manifests. The registry extracts `mcpServers` configurations and merges them into the global `_mcp_configs` map [dojoagents/plugins/registry.py:207-210]().

**Sources:** [dojoagents/plugins/registry.py:218-247](), [dojoagents/plugins/registry.py:207-210]()

---

## Plugin Registration Interface

The `DojoPluginContext` serves as a facade provided to plugins during their `setup()` phase, allowing them to interact with the registry safely.

**Registration Logic**
```mermaid
graph LR
    subgraph "Plugin Code (__init__.py)"
        SETUP["setup(context)"]
    end

    subgraph "DojoPluginContext"
        RH["register_hook(name, callback)"]
        RT["register_tool(name, schema, handler)"]
    end

    subgraph "DojoPluginRegistry"
        HOOKS["_hooks: Dict[str, List[Callable]]"]
        TOOLS["_tools: List[ToolSpec]"]
    end

    SETUP --> RH
    SETUP --> RT
    RH -- "validates & appends" --> HOOKS
    RT -- "wraps in ToolSpec" --> TOOLS
```

### Key Functions
*   `register_hook(hook_name, callback)`: Validates the hook name against `VALID_HOOKS` and appends the callback to the registry [dojoagents/plugins/registry.py:57-61]().
*   `register_tool(name, schema, handler)`: Converts a JSON schema and Python callable into a `ToolSpec` and registers it with the system [dojoagents/plugins/registry.py:63-70]().

**Sources:** [dojoagents/plugins/registry.py:50-72](), [dojoagents/plugins/registry.py:16-27]()

## Management Tools

The system provides built-in tools for inspecting and managing the plugin state at runtime:
*   `list_plugins`: Returns a JSON list of all loaded plugin manifests, including their source (`built_in` vs `user`) and capabilities [dojoagents/tools/plugin_manage.py:18-47]().
*   `delete_plugin`: Safely removes a user-installed plugin by deleting its directory and triggering a registry hot-reload via `discover_and_load(force=True)` [dojoagents/tools/plugin_manage.py:56-117]().

**Sources:** [dojoagents/tools/plugin_manage.py:14-120]()

---

# Page: Lifecycle Hooks and Guardrails

# Lifecycle Hooks and Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [VERSION](VERSION)
- [docs/site/en/reference/plugin-manifest.md](docs/site/en/reference/plugin-manifest.md)
- [docs/site/zh/reference/plugin-manifest.md](docs/site/zh/reference/plugin-manifest.md)
- [dojoagents/agent/guardrails.py](dojoagents/agent/guardrails.py)
- [dojoagents/agent/viz_policy.py](dojoagents/agent/viz_policy.py)
- [dojoagents/dashboard/schemas/chat_sessions.py](dojoagents/dashboard/schemas/chat_sessions.py)
- [dojoagents/dashboard/tools/portfolio_tools.py](dojoagents/dashboard/tools/portfolio_tools.py)
- [dojoagents/plugins/registry.py](dojoagents/plugins/registry.py)
- [tests/test_agent_guardrails.py](tests/test_agent_guardrails.py)

</details>



The DojoAgents plugin system provides a robust lifecycle management framework that allows developers to intercept and modify the agent's behavior at critical execution points. This is coupled with a multi-layered guardrail system that monitors tool execution to prevent infinite loops, redundant operations, and unauthorized resource access.

## Lifecycle Hooks

Lifecycle hooks are discrete events within the `AgentLoop` where plugins can inject custom logic. These hooks are defined in `VALID_HOOKS` and cover the entire span from session initialization to termination [dojoagents/plugins/registry.py:16-27]().

### Supported Hooks

| Hook Name | Execution Timing | Primary Use Case |
| :--- | :--- | :--- |
| `on_session_start` | When a new `DojoAgentSession` is initialized. | Setting up session-specific state or logging. |
| `pre_llm_call` | Before the request is sent to the `LLMProvider`. | Prompt injection or context redaction. |
| `pre_api_request` | Before a network request is made by the agent. | Auth header injection or proxy routing. |
| `post_api_request` | After a network request returns. | Response caching or error normalization. |
| `pre_tool_call` | Before a `ToolExecutor` runs a tool. | Input validation and safety checks. |
| `post_tool_call` | After a tool execution finishes. | Audit logging or state synchronization. |
| `transform_tool_result` | After tool execution but before returning to LLM. | Data formatting (e.g., Markdown to JSON). |
| `transform_llm_output` | After LLM returns a response. | Output filtering or auto-correction. |
| `post_llm_call` | After the LLM interaction is fully processed. | Token usage tracking and cost analysis. |
| `on_session_end` | When the session is closed or timed out. | Resource cleanup and final state persistence. |

Sources: [dojoagents/plugins/registry.py:16-27](), [docs/site/en/reference/plugin-manifest.md:31-41]()

### Claude Compatibility Mapping
For developers migrating plugins from the Claude ecosystem, DojoAgents provides the `CLAUDE_TO_DOJO_HOOKS` mapping to ensure compatibility with legacy manifest definitions [dojoagents/plugins/registry.py:29-35]().

* `SessionStart` -> `on_session_start`
* `UserPromptSubmit` -> `pre_llm_call`
* `PreToolUse` -> `pre_tool_call`
* `PostToolUse` -> `post_tool_call`
* `SessionEnd` -> `on_session_end`

Sources: [dojoagents/plugins/registry.py:29-35](), [docs/site/en/reference/plugin-manifest.md:43-43]()

## Plugin Registration Interface

Plugins interact with the system via the `DojoPluginContext`, which acts as a facade for the `DojoPluginRegistry` [dojoagents/plugins/registry.py:50-55]().

### Key Registration Methods
1.  **`register_hook(hook_name, callback)`**: Associates a Python function with one of the `VALID_HOOKS`. If an unknown hook name is provided, a warning is logged [dojoagents/plugins/registry.py:57-61]().
2.  **`register_tool(name, schema, handler)`**: Dynamically adds a tool to the agent's capability set. It converts the provided schema into a `ToolSpec` and appends it to the registry's tool list [dojoagents/plugins/registry.py:63-70]().

### Data Flow: Plugin Registration to Runtime
The following diagram illustrates how plugin entities are moved from discovery to the active registry.

**Plugin Registration Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["DojoPluginRegistry._scan_directory()"] -- "finds" --> B["PluginManifest"]
        B -- "passed to" --> C["DojoPluginRegistry._load_plugin()"]
        C -- "creates" --> D["DojoPluginContext"]
        D -- "calls" --> E["register_hook()"]
        D -- "calls" --> F["register_tool()"]
        E -- "updates" --> G["DojoPluginRegistry._hooks"]
        F -- "updates" --> H["DojoPluginRegistry._tools"]
    end

    subgraph "Natural Language Space"
        I["File System (built_in / ~/.dojo)"] --> A
        G --> J["Runtime Lifecycle Events"]
        H --> K["Agent Tool Capabilities"]
    end
```
Sources: [dojoagents/plugins/registry.py:50-85](), [dojoagents/plugins/registry.py:113-121]()

## Guardrails and Tool Control

The `ToolCallGuardrailController` is responsible for monitoring tool execution patterns to ensure stability and safety [dojoagents/agent/guardrails.py:66-75]().

### Decision Logic
The controller evaluates tool calls using a `ToolCallSignature` (a hash of the tool name and its arguments) [dojoagents/agent/guardrails.py:31-45](). It returns a `ToolGuardrailDecision` which can be `allow`, `warn`, `block`, or `halt` [dojoagents/agent/guardrails.py:49-55]().

*   **Repeated Failure Protection**: If the same tool call (identical signature) fails multiple times (default 5), it is blocked to prevent "infinite retry" loops [dojoagents/agent/guardrails.py:143-157]().
*   **Idempotency Checks**: For read-only tools like `read_file` or `web_search`, if the tool returns the exact same result multiple times without progress, it is blocked [dojoagents/agent/guardrails.py:159-177]().
*   **Domain-Specific Rules**:
    *   **Terminal Blocking**: Blocks `terminal` commands that attempt to use `dojo_tools.load_tool_result`, as this is restricted to the `execute_code` sandbox [dojoagents/agent/guardrails.py:99-114]().
    *   **Portfolio Batching**: Blocks consecutive single-ticker removals in a single turn, forcing the agent to use batch tools like `portfolio_write_remove_candidates` [dojoagents/agent/guardrails.py:121-140]().

### Guardrail Halt Mechanism
When a critical violation occurs, the system raises a `GuardrailHaltException`. This immediately stops the current execution branch.

**Tool Execution Guardrail Logic**
```mermaid
sequenceDiagram
    participant AL as AgentLoop
    participant GC as ToolCallGuardrailController
    participant TE as ToolExecutor

    AL->>GC: before_call(tool_name, args)
    alt is Blocked/Halt
        GC-->>AL: ToolGuardrailDecision(action="block")
        AL->>AL: Generate synthetic failure result
    else is Allowed
        GC-->>AL: ToolGuardrailDecision(action="allow")
        AL->>TE: execute(tool_name, args)
        TE-->>AL: result
        AL->>GC: after_call(tool_name, args, result, failed)
        GC-->>AL: Decision (Update failure counts)
    end
```
Sources: [dojoagents/agent/guardrails.py:96-180](), [tests/test_agent_guardrails.py:11-56]()

## Visualization Policies

The `viz_policy.py` module defines declarative rules for when the agent should use the `agent_viz_build` tool versus standard Markdown [dojoagents/agent/viz_policy.py:1-6]().

*   **Encouraged**: When structured `VIZ_DATA` is available from `execute_code` [dojoagents/agent/viz_policy.py:102-107]().
*   **Forbidden**: During mutating tasks (create/delete/order) to prevent distracting visuals during critical confirmation flows [dojoagents/agent/viz_policy.py:87-93]().
*   **Optional**: Default state for read-only analysis where standard Markdown or auto-attached blocks are sufficient [dojoagents/agent/viz_policy.py:109-122]().

Sources: [dojoagents/agent/viz_policy.py:85-123](), [dojoagents/agent/viz_policy.py:185-212]()

---

# Page: Skills and Memory

# Skills and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/cron/jobs.py](dojoagents/cron/jobs.py)
- [dojoagents/dashboard/static/index.html](dojoagents/dashboard/static/index.html)
- [dojoagents/memory/manager.py](dojoagents/memory/manager.py)
- [dojoagents/memory/provider.py](dojoagents/memory/provider.py)
- [dojoagents/skills/built_in/plan/SKILL.md](dojoagents/skills/built_in/plan/SKILL.md)
- [dojoagents/skills/built_in/subagent-driven-development/SKILL.md](dojoagents/skills/built_in/subagent-driven-development/SKILL.md)
- [dojoagents/skills/built_in/writing-plans/SKILL.md](dojoagents/skills/built_in/writing-plans/SKILL.md)
- [dojoagents/tools/plugin_manage.py](dojoagents/tools/plugin_manage.py)
- [dojoagents/tools/registry.py](dojoagents/tools/registry.py)

</details>



The **Skills** and **Memory** subsystems provide DojoAgents with reusable programmatic workflows and long-term contextual awareness. While tools allow agents to perform atomic actions, **Skills** represent higher-level methodologies (like TDD or structured planning) that guide the agent's behavior across multiple turns. **Memory** ensures that relevant context from past interactions or skill executions is available to the LLM during the current session.

### System Interaction Overview

The following diagram illustrates how the `SkillManager` and `MemoryManager` bridge the gap between high-level natural language instructions and concrete code execution.

**Skills and Memory Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query"]
        SkillManifest["SKILL.md (Manifest)"]
    end

    subgraph "Code Entity Space"
        SM["SkillManager"]
        MM["MemoryManager"]
        AL["AgentLoop"]
        SPP["SkillSummaryMemoryProvider"]
        LM["LocalMemory"]
    end

    UserQuery --> AL
    SkillManifest -- "Loaded by" --> SM
    SM -- "Injects Prompt Blocks" --> AL
    
    AL -- "Syncs Turns" --> MM
    MM -- "Delegates to" --> SPP
    MM -- "Delegates to" --> LM
    
    SPP -- "Summarizes Skills" --> AL
    LM -- "Retrieves Context" --> AL
```
Sources: [dojoagents/memory/manager.py:8-12](), [dojoagents/memory/manager.py:26-28](), [dojoagents/memory/manager.py:36-41]()

---

## 7.1 Skills System

Skills are encapsulated workflows defined via a `SKILL.md` manifest. They allow the agent to adopt specific personas or follow strict operational procedures. The system supports built-in skills, user-generated skills, and external skill directories.

### Key Components
*   **SkillManager**: Responsible for discovery, lazy loading, and caching of skills from multiple directories.
*   **SKILL.md**: A standardized format containing YAML metadata (name, version, tags) and Markdown instructions that are injected into the agent's system prompt.
*   **SkillManagerTool**: A specialized tool that allows the agent to discover and inspect available skills during a session.

### Built-in Skills
DojoAgents ships with several core skills that define its standard operating procedures:
*   **`plan`**: Forces the agent into a non-mutating planning mode, saving markdown plans to `.hermes/plans/` [dojoagents/skills/built_in/plan/SKILL.md:1-50]().
*   **`writing-plans`**: Guides the agent in creating "bite-sized" implementation tasks (2-5 minutes each) following TDD principles [dojoagents/skills/built_in/writing-plans/SKILL.md:14-46]().
*   **`subagent-driven-development`**: A complex workflow for executing plans by dispatching fresh subagents for implementation and two-stage review (Spec Compliance and Code Quality) [dojoagents/skills/built_in/subagent-driven-development/SKILL.md:14-151]().

For more details, see [Skills System](#7.1).

---

## 7.2 Memory Providers

The Memory subsystem is orchestrated by the `MemoryManager`, which manages a collection of `MemoryProvider` implementations. These providers are responsible for persisting and retrieving context to keep the LLM's prompt relevant and within token limits.

### Memory Architecture
The `MemoryManager` uses a hook-based system (`MemoryHookProvider`) to intercept `AgentLoop` events, such as `BeforeInvocationEvent` to inject context and `AfterInvocationEvent` to save new turns [dojoagents/memory/manager.py:77-86]().

| Provider | Role | Key File |
| :--- | :--- | :--- |
| **`MemoryManager`** | Orchestrates multiple providers and builds the final system prompt block. | [dojoagents/memory/manager.py:8-12]() |
| **`SkillSummaryMemoryProvider`** | Generates and injects summaries of active or relevant skills into the context. | [dojoagents/memory/manager.py:15-16]() |
| **`LocalMemory`** | Handles session-specific storage and retrieval of recent interactions. | [dojoagents/memory/manager.py:59-71]() |

### Context Assembly
Before each LLM call, the `MemoryManager` performs a `prefetch_all` operation. This gathers prompt blocks from all active providers and joins them into a single system message that is prepended to the conversation history [dojoagents/memory/manager.py:26-34]().

**Memory Context Injection**
```mermaid
sequenceDiagram
    participant AL as AgentLoop
    participant MHP as MemoryHookProvider
    participant MM as MemoryManager
    participant P as MemoryProvider

    AL->>MHP: Trigger BeforeInvocationEvent
    MHP->>MM: initialize(session_id)
    MHP->>MM: prefetch_all(query)
    MM->>P: prefetch(query)
    P-->>MM: prompt_block
    MM-->>MHP: joined_blocks
    MHP->>AL: insert_system_message(joined_blocks)
```
Sources: [dojoagents/memory/manager.py:87-109](), [dojoagents/memory/manager.py:30-34]()

For more details, see [Memory Providers](#7.2).

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [dojoagents/skills/built_in/plan/SKILL.md](dojoagents/skills/built_in/plan/SKILL.md)
- [dojoagents/skills/built_in/subagent-driven-development/SKILL.md](dojoagents/skills/built_in/subagent-driven-development/SKILL.md)
- [dojoagents/skills/built_in/writing-plans/SKILL.md](dojoagents/skills/built_in/writing-plans/SKILL.md)
- [dojoagents/tools/plugin_manage.py](dojoagents/tools/plugin_manage.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The Skills System in DojoAgents provides a mechanism for reusable programmatic workflows and expert behaviors. Unlike simple tools, skills inject structured prompt blocks, guidelines, and complex interaction patterns into the agent's context, enabling sophisticated capabilities like implementation planning, subagent orchestration, and specialized financial analysis.

## Skill Architecture and Manifest

Skills are defined as directory-based modules containing a `SKILL.md` manifest. This manifest uses YAML frontmatter to define metadata and Markdown for the core prompt injection.

### `SKILL.md` Format
The manifest structure defines how the skill is identified and categorized:
*   **name**: Unique identifier for the skill (e.g., `writing-plans`).
*   **description**: Short summary used for skill discovery.
*   **metadata**: Contains tags and related skills, specifically under the `hermes` key for compatibility with underlying agent protocols [dojoagents/skills/built_in/writing-plans/SKILL.md:1-12]().

### Data Flow: Skill to Context
The `SkillManager` loads these manifests and provides them to the `AgentLoop`. During the context assembly phase, active skills have their Markdown content injected into the system prompt, effectively "teaching" the agent new workflows.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["SKILL.md (Markdown + YAML)"] --> B["Skill Content Injection"]
    end

    subgraph "Code Entity Space"
        B --> C["SkillManager (skills/manager.py)"]
        C --> D["AgentLoop (agent/loop.py)"]
        D --> E["LLM System Prompt"]
    end

    subgraph "Storage"
        F["~/.dojo/skills/"] --> C
        G["dojoagents/skills/built_in/"] --> C
    end
```
**Sources:** [dojoagents/skills/built_in/writing-plans/SKILL.md:1-20](), [dojoagents/agent/runtime.py:80-86]().

## Built-in Skills

DojoAgents ships with several core skills that define the platform's operational philosophy:

| Skill | Purpose | Key Features |
| :--- | :--- | :--- |
| `plan` | Pure planning mode | Restricts the agent to writing plans in `.dojo/plans/` without executing code [dojoagents/skills/built_in/plan/SKILL.md:14-27](). |
| `writing-plans` | Implementation design | Enforces TDD, YAGNI, and bite-sized task granularity (2-5 min tasks) [dojoagents/skills/built_in/writing-plans/SKILL.md:18-45](). |
| `subagent-driven-development` | Multi-agent execution | Orchestrates `delegate_task` calls for implementation and two-stage reviews (Spec vs Quality) [dojoagents/skills/built_in/subagent-driven-development/SKILL.md:18-28](). |
| `canvas-chart` | Visualization | Guidelines for using the dashboard visualization protocol. |

**Sources:** [dojoagents/skills/built_in/plan/SKILL.md:1-59](), [dojoagents/skills/built_in/writing-plans/SKILL.md:1-274](), [dojoagents/skills/built_in/subagent-driven-development/SKILL.md:1-218]().

## Skill Management and Loading

The `Runtime` initializes the `SkillManager` by scanning multiple directories defined in `SkillsConfig` [dojoagents/config/models.py:80-87]().

### Discovery Paths
The `SkillManager` aggregates skills from:
1.  **User Dir**: `~/.dojo/skills` [dojoagents/agent/runtime.py:69]().
2.  **Generated Dir**: `~/.dojo/skills/generated` [dojoagents/agent/runtime.py:70]().
3.  **Built-in Dir**: Internal package skills [dojoagents/agent/runtime.py:71]().
4.  **Plugins**: Directories contributed by loaded plugins [dojoagents/agent/runtime.py:74]().
5.  **External**: Optional paths like `~/.claude/skills` if `read_claude_skills` is enabled [dojoagents/agent/runtime.py:77-78]().

### Lazy Loading and Caching
To optimize startup time and memory, the system supports:
*   **Lazy Loading**: Skills are only fully parsed when requested by the agent loop, controlled by `agent.lazy_skills` config [dojoagents/config/loader.py:150]().
*   **Skill Cache**: Parsed manifests are cached to avoid redundant disk I/O, controlled by `agent.enable_skill_cache` [dojoagents/config/loader.py:151]().

**Sources:** [dojoagents/agent/runtime.py:65-86](), [dojoagents/config/loader.py:128-161]().

## Skill Tools

The agent interacts with the skill system through specialized tools registered in the `ToolRegistry` [dojoagents/agent/runtime.py:88-94]().

*   **`SkillManagerTool`**: Allows the agent to create or modify skills dynamically.
*   **`SkillsListTool`**: Enables the agent to browse available skills to decide which one to apply.
*   **`SkillViewTool`**: Allows the agent to read the full content/instructions of a specific skill.

```mermaid
sequenceDiagram
    participant A as AgentLoop
    participant TR as ToolRegistry
    participant ST as SkillViewTool
    participant SM as SkillManager
    
    A->>TR: execute_tool("view_skill", {"name": "writing-plans"})
    TR->>ST: handle_call({"name": "writing-plans"})
    ST->>SM: get_skill("writing-plans")
    SM-->>ST: SkillManifest(content=...)
    ST-->>A: Markdown Instructions
```
**Sources:** [dojoagents/agent/runtime.py:88-94](), [dojoagents/tools/skill_manage.py:1-120]().

## Integration with Agent Context

Skills are not just static text; they are integrated into the `AgentLoop` through the `MemoryManager` and `SkillSummaryMemoryProvider` [dojoagents/agent/runtime.py:23-25]().

1.  **Selection**: The agent's `default_skills` (e.g., `dojo-quant-analyst`) are loaded by default [dojoagents/config/models.py:42]().
2.  **Summarization**: For long-running sessions, `SkillSummaryMemoryProvider` can inject condensed versions of skill instructions to save tokens while maintaining behavioral guardrails [dojoagents/memory/skill_summary.py:1-20]().
3.  **Injection**: The `Runtime` ensures that the `SkillManager` is available to the `AgentLoop` so that every LLM call includes the relevant "know-how" from the active skill set [dojoagents/agent/runtime.py:80-86]().

**Sources:** [dojoagents/agent/runtime.py:80-86](), [dojoagents/config/models.py:42](), [dojoagents/config/loader.py:160]().

---

# Page: Memory Providers

# Memory Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/dashboard_tool_protocol.py](dojoagents/agent/dashboard_tool_protocol.py)
- [dojoagents/agent/loop.py](dojoagents/agent/loop.py)
- [dojoagents/cron/jobs.py](dojoagents/cron/jobs.py)
- [dojoagents/dashboard/static/index.html](dojoagents/dashboard/static/index.html)
- [dojoagents/memory/manager.py](dojoagents/memory/manager.py)
- [dojoagents/memory/provider.py](dojoagents/memory/provider.py)
- [dojoagents/tools/registry.py](dojoagents/tools/registry.py)

</details>



The Memory system in DojoAgents provides a pluggable architecture for injecting long-term context, skill summaries, and session-specific history into the LLM's system prompt. This ensures the agent maintains awareness of past interactions and available programmatic capabilities without overwhelming the context window.

## Memory Management Architecture

The `MemoryManager` serves as the central orchestrator for all memory-related operations [dojoagents/memory/manager.py:8-9](). It manages a collection of `MemoryProvider` implementations and coordinates their lifecycle during an agent's execution loop.

### Core Lifecycle Functions
- **Initialization**: Providers are initialized at the start of a session via `initialize(session_id, **context)` [dojoagents/memory/manager.py:21-25]().
- **Context Injection**: The `build_system_prompt()` method aggregates blocks from all active providers into a single string injected into the system prompt [dojoagents/memory/manager.py:26-28]().
- **Turn Synchronization**: As the conversation progresses, `sync_turn(user_content, assistant_content, session_id)` ensures providers update their internal state with the latest exchange [dojoagents/memory/manager.py:36-46]().
- **Persistence**: Upon session completion, `on_session_end(messages)` is triggered to allow providers to persist relevant data [dojoagents/memory/manager.py:51-53]().

### Memory Provider Protocol
All providers must implement the `MemoryProvider` protocol, which defines the interface for availability checks, prefetching, and memory retrieval [dojoagents/memory/provider.py:6-30]().

| Method | Purpose |
| :--- | :--- |
| `system_prompt_block` | Returns static context to be included in every system prompt. |
| `prefetch` | Asynchronously fetches relevant context based on a specific query. |
| `save_memory` | Persists specific content and metadata to the provider's storage. |
| `retrieve_memory` | Queries the provider for specific historical information. |

**Sources:** [dojoagents/memory/manager.py:8-74](), [dojoagents/memory/provider.py:6-30]()

---

## Integration with Agent Loop

The `MemoryManager` is integrated into the `AgentLoop` through the `MemoryHookProvider` [dojoagents/memory/manager.py:77-78](). This bridge uses a hook-based system to intercept model invocations and inject memory context dynamically.

### Data Flow: Natural Language to Memory Context

This diagram illustrates how a user's natural language query triggers memory retrieval and context assembly within the code entities.

```mermaid
graph TD
    UserQuery["User Message (Natural Language)"] --> Loop["AgentLoop.run()"]
    Loop --> Hook["MemoryHookProvider._on_before_invocation"]
    
    subgraph "Code Entity Space: Context Assembly"
        Hook --> Prefetch["MemoryManager.prefetch_all(query)"]
        Prefetch --> P1["SkillSummaryMemoryProvider.prefetch()"]
        Prefetch --> P2["LocalMemoryProvider.prefetch()"]
        P1 -- "Skill Markdown" --> Aggregator["MemoryManager Context Block"]
        P2 -- "Historical Turns" --> Aggregator
    end

    Aggregator --> SystemPrompt["SystemContentBlock (Role: system)"]
    SystemPrompt --> LLM["LLMProvider.stream()"]
    
    Sources["Sources: dojoagents/agent/loop.py:22, dojoagents/memory/manager.py:87-109"]
```

**Sources:** [dojoagents/agent/loop.py:22](), [dojoagents/memory/manager.py:77-109](), [dojoagents/memory/manager.py:26-34]()

---

## Specialized Providers

### SkillSummaryMemoryProvider
This provider is responsible for generating and injecting summaries of available "Skills" (programmatic workflows defined in `SKILL.md` files). It ensures the agent understands high-level capabilities like `plan` or `canvas-chart` without needing the full source code of every skill in the prompt.

- **Purpose**: Context injection of skill manifests.
- **Registration**: It is treated as a core provider; the `MemoryManager` allows only one "external" memory provider alongside it [dojoagents/memory/manager.py:14-19]().

### LocalMemory
`LocalMemory` (often referred to as session memory) tracks the immediate history of the current session. 
- It captures `user` and `assistant` turns via `sync_turn` [dojoagents/memory/manager.py:36-41]().
- It provides the `retrieve_memory` functionality for the agent to look back at specific facts mentioned earlier in the conversation [dojoagents/memory/manager.py:64-71]().

**Sources:** [dojoagents/memory/manager.py:12-19](), [dojoagents/memory/manager.py:36-46](), [dojoagents/memory/manager.py:64-71]()

---

## Prompt Assembly Logic

The system prompt is not a static string but a composition of several blocks managed by the `AgentLoop`. The `MemoryManager` contributes one of the most significant blocks.

### Context Composition Sequence
When `AgentLoop` constructs the context for the LLM:
1. **Base System Prompt**: Loaded from `AgentConfig`.
2. **Memory Block**: Generated by `MemoryManager.build_system_prompt()` [dojoagents/memory/manager.py:26-28]().
3. **Temporal Context**: Current date/time via `build_temporal_context_block` [dojoagents/agent/loop.py:11]().
4. **Tool Protocols**: Mandatory guidelines for tool usage, such as `DASHBOARD_TOOL_PROTOCOL` [dojoagents/agent/dashboard_tool_protocol.py:5-6]().

### Memory Sync Flow

This diagram bridges the conceptual "Memory Sync" to the specific code functions that handle the persistence of turns.

```mermaid
sequenceDiagram
    participant AL as AgentLoop
    participant MHP as MemoryHookProvider
    participant MM as MemoryManager
    participant MP as MemoryProvider (Implementation)

    AL->>MHP: _on_after_invocation(event)
    MHP->>MHP: Extract assistant_content & user_content
    MHP->>MM: sync_turn(user, assistant, session_id)
    MM->>MP: sync_turn(user, assistant, session_id)
    MP->>MP: Update local state / store to DB
    
    Note over AL, MP: Sources: dojoagents/memory/manager.py:113-145, dojoagents/memory/provider.py:19-21
```

**Sources:** [dojoagents/agent/loop.py:11-25](), [dojoagents/memory/manager.py:113-145](), [dojoagents/agent/dashboard_tool_protocol.py:5-83]()

---

# Page: Task Pipelines and Scheduling

# Task Pipelines and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/cli/main.py](dojoagents/cli/main.py)
- [dojoagents/cli/tasks.py](dojoagents/cli/tasks.py)
- [dojoagents/cli/tasks_client.py](dojoagents/cli/tasks_client.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/agent_runs.py](dojoagents/dashboard/agent_runs.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [tests/test_agent_run_manager.py](tests/test_agent_run_manager.py)
- [tests/test_cli_tasks.py](tests/test_cli_tasks.py)
- [tests/test_cli_tasks_client.py](tests/test_cli_tasks_client.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The **Task Pipelines and Scheduling** system provides the automation layer for DojoAgents. It allows the system to transition from a reactive chat assistant to a proactive agent capable of executing multi-step workflows (pipelines) and recurring background operations (jobs). This system manages the lifecycle of complex tasks, ensures output data integrity through schema validation, and integrates with `APScheduler` for time-based triggers.

## Pipeline Architecture

The pipeline system is designed to handle sequences of tasks that require specific inputs and produce validated artifacts. The `Runtime` class [dojoagents/agent/runtime.py:115-145]() initializes the core components when `config.tasks.enabled` is true.

### Key Components

| Component | Code Entity | Responsibility |
|:---|:---|:---|
| **Prompt Manager** | `TaskPromptManager` | Discovers and loads task definitions and pipeline templates from YAML/Markdown files in `task_dirs` and `pipeline_dirs`. |
| **Activator** | `TaskActivator` | Manages the instantiation of `ActiveTask` objects and tracks their state within a specific session root. |
| **Pipeline Runner** | `PipelineRunner` | Orchestrates the progression of multiple tasks, handling dependencies and state transitions. |
| **Output Validator** | `TaskOutputValidator` | Enforces data contracts by validating task results against defined JSON schemas. |
| **Command Router** | `CommandRouter` | Interprets user or system commands (e.g., `/pipeline daily-market-events`) to trigger specific automation. |

### Pipeline Execution Flow

The following diagram illustrates how a pipeline request moves from the CLI or Dashboard through the code entities to execution.

**Natural Language to Pipeline Execution Bridge**
```mermaid
graph TD
    User["User / Cron Trigger"] -- "/pipeline {id} {date}" --> CR["CommandRouter [dojoagents/tasks/command_router.py]"]
    CR -- "resolve" --> TPM["TaskPromptManager [dojoagents/tasks/manager.py]"]
    CR -- "activate" --> TA["TaskActivator [dojoagents/tasks/activator.py]"]
    
    TA -- "creates" --> PR["PipelineRunner [dojoagents/tasks/pipeline.py]"]
    PR -- "loop: maybe_advance()" --> AL["AgentLoop [dojoagents/agent/loop.py]"]
    
    AL -- "produces result" --> TOV["TaskOutputValidator [dojoagents/tasks/schema_validator.py]"]
    TOV -- "validate JSON" --> Artifacts["Task Artifact Store (~/.dojo/tasks/outputs)"]
    
    subgraph "Code Entity Space"
        CR
        TPM
        TA
        PR
        TOV
    end
```
Sources: [dojoagents/agent/runtime.py:115-145](), [dojoagents/cli/tasks.py:151-156]()

## Pipeline Execution Modes

DojoAgents supports two primary execution paths for pipelines, controlled via the CLI `dojoagents tasks run` command [dojoagents/cli/tasks.py:17-28]().

1.  **Local Execution (`--local`)**: The pipeline runs directly within the CLI process using a locally initialized `Runtime`. This is useful for CI/CD or local development.
2.  **Remote Execution**: The CLI acts as a client (`tasks_client.py`) that submits a run request to a running `dojoagents dashboard` instance via `POST /api/chat/runs` [dojoagents/cli/tasks_client.py:68-94]().

For a deep dive into state management, artifact specs, and the `maybe_advance()` logic, see **[Pipeline Execution](#8.1)**.

## Scheduled Jobs

Periodic maintenance and data refresh tasks are managed by an `APScheduler` integration. The configuration is defined in `SchedulerConfig` [dojoagents/config/models.py:90-94](), and job definitions are persisted in a YAML-based `JobStore` [dojoagents/cron/jobs.py:20]().

### Built-in Financial Jobs
The system includes several pre-configured jobs to maintain the dashboard's financial data integrity:
*   **Constituent Kline Refresh**: Periodically polls and updates candlestick data for sector constituents [dojoagents/dashboard/server.py:32-33]().
*   **Sector Precompute**: A daily job (or manual CLI command `precompute-sector`) that calculates metrics like market cap and sector returns [dojoagents/cli/main.py:82-85]().

**Scheduling Entity Map**
```mermaid
graph LR
    Config["SchedulerConfig [agents.yaml]"] --> JS["JobStore [~/.dojo/agents/jobs.yaml]"]
    JS --> APS["APScheduler Instance"]
    APS --> MKR["market_refresh_jobs [dojoagents/dashboard/services/market_refresh_jobs.py]"]
    APS --> PS["precompute-sector [dojoagents/cli/main.py]"]
    
    Dashboard["Dashboard API"] -- "GET /api/jobs" --> JS
```
Sources: [dojoagents/config/models.py:90-94](), [dojoagents/agent/runtime.py:40](), [dojoagents/dashboard/server.py:32-33]()

For details on configuring cron expressions and managing job persistence, see **[Scheduled Jobs](#8.2)**.

## Task and Output Security

The task system respects the `SandboxPolicy` defined in the configuration [dojoagents/agent/runtime.py:103-109](). Tools used within pipelines, such as `write_session_file` and `read_session_output`, are restricted to specific `allowed_roots` and `task_output_root` directories [dojoagents/agent/runtime.py:153-166](). This ensures that automated pipelines cannot read or write sensitive files outside of their designated workspace.

Sources: [dojoagents/agent/runtime.py:103-109](), [dojoagents/agent/runtime.py:153-166]()

---

# Page: Pipeline Execution

# Pipeline Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/cli/main.py](dojoagents/cli/main.py)
- [dojoagents/cli/tasks.py](dojoagents/cli/tasks.py)
- [dojoagents/cli/tasks_client.py](dojoagents/cli/tasks_client.py)
- [dojoagents/dashboard/agent_runs.py](dojoagents/dashboard/agent_runs.py)
- [dojoagents/dashboard/routers/sector.py](dojoagents/dashboard/routers/sector.py)
- [dojoagents/dashboard/services/constituent_kline_refresh_state.py](dojoagents/dashboard/services/constituent_kline_refresh_state.py)
- [dojoagents/dashboard/services/portfolio_allocation.py](dojoagents/dashboard/services/portfolio_allocation.py)
- [dojoagents/dashboard/services/precompute_sector_daily.py](dojoagents/dashboard/services/precompute_sector_daily.py)
- [dojoagents/dashboard/services/sector_precomputed_store.py](dojoagents/dashboard/services/sector_precomputed_store.py)
- [dojoagents/dashboard/services/sector_scope_stats.py](dojoagents/dashboard/services/sector_scope_stats.py)
- [dojoagents/data/ticker_label_aliases.jsonl](dojoagents/data/ticker_label_aliases.jsonl)
- [tests/dashboard/test_domain_api_log_regressions.py](tests/dashboard/test_domain_api_log_regressions.py)
- [tests/dashboard/test_domain_api_optimizations.py](tests/dashboard/test_domain_api_optimizations.py)
- [tests/dashboard/test_market_refresh_jobs.py](tests/dashboard/test_market_refresh_jobs.py)
- [tests/test_agent_run_manager.py](tests/test_agent_run_manager.py)
- [tests/test_cli_tasks.py](tests/test_cli_tasks.py)
- [tests/test_cli_tasks_client.py](tests/test_cli_tasks_client.py)

</details>



The Pipeline Execution system in DojoAgents provides a structured framework for running multi-step automated tasks, such as daily market data processing, sector attribution, and event-triggered analysis. It leverages the `PipelineRunner` to orchestrate sequences of `ActiveTask` objects, ensuring data integrity through `TaskOutputValidator` and providing both local and remote execution paths.

## Pipeline Architecture and State

Pipeline execution is managed by the `PipelineRunner`, which coordinates the lifecycle of a pipeline from activation to completion. A pipeline consists of a series of tasks defined in a manifest, where each task may produce specific `TaskArtifactSpec` outputs required by subsequent steps.

### Key Data Structures

*   **`PipelineState`**: Tracks the overall progress of the pipeline, including the current step, accumulated artifacts, and validation status.
*   **`ActiveTask`**: Represents a single unit of work within a pipeline, including its prompt, required inputs, and expected output schema.
*   **`TaskArtifactSpec`**: Defines the metadata for artifacts generated by tasks (e.g., file paths, formats, and validation rules).

### Implementation Overview
The `PipelineRunner` is initialized within the `Runtime` and utilizes a `TaskPromptManager` to load pipeline definitions from disk [tests/test_agent_run_manager.py:88-109]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        PR["PipelineRunner"]
        TA["TaskActivator"]
        TPM["TaskPromptManager"]
        TOV["TaskOutputValidator"]
        AL["AgentLoop"]
    end

    subgraph "Natural Language Space"
        P_DEF["Pipeline Definition"]
        T_EXEC["Task Execution"]
        V_STEP["Validation Step"]
    end

    P_DEF --> TPM
    TPM --> PR
    PR --> TA
    TA --> T_EXEC
    T_EXEC --> AL
    AL --> TOV
    TOV --> V_STEP
    V_STEP -- "Success" --> PR
```
Sources: [tests/test_agent_run_manager.py:88-109](), [dojoagents/cli/tasks.py:22-23]()

## PipelineRunner.maybe_advance()

The `maybe_advance()` method is the core state machine logic for pipeline progression. It is typically invoked by `run_agent_with_tasks` after an agent turn completes [dojoagents/dashboard/agent_runs.py:181-188]().

1.  **Check Current Status**: It inspects the `PipelineState` to determine if the previous task met its `TaskArtifactSpec` requirements.
2.  **Validation**: It calls `TaskOutputValidator.validate()` to ensure the generated artifacts match the expected JSON schema or file format [tests/test_agent_run_manager.py:104-109]().
3.  **Next Task Activation**: If valid, it retrieves the next `ActiveTask` from the `TaskPromptManager` and updates the `AgentLoop` context with the new task instructions.
4.  **Completion**: If no more tasks remain, it marks the pipeline as completed in the `AgentResponse` metadata [dojoagents/cli/tasks.py:78-79]().

Sources: [dojoagents/dashboard/agent_runs.py:181-188](), [dojoagents/cli/tasks.py:78-79](), [tests/test_agent_run_manager.py:104-109]()

## Execution Paths: Local vs. Remote

DojoAgents supports two primary modes for running pipelines via the `dojoagents tasks run` CLI command [dojoagents/cli/tasks.py:32-50]().

### Remote Execution (Dashboard)
By default, the CLI acts as a client to a running DojoAgents Dashboard instance. It communicates via the `AgentRunManager` API [dojoagents/cli/tasks_client.py:68-74]().

*   **Flow**: The CLI sends a `POST /api/chat/runs` request with a special `/pipeline {id} {date}` message [dojoagents/cli/tasks_client.py:151-162]().
*   **Monitoring**: The client polls `/api/chat/runs/{run_id}` until the status reaches a terminal state (`done`, `error`, or `cancelled`) [dojoagents/cli/tasks_client.py:112-133]().
*   **Exit Codes**: The CLI maps dashboard status and pipeline metadata to process exit codes (0 for success, 1 for failure) [dojoagents/cli/tasks.py:83-92]().

### Local Execution (`--local`)
When the `--local` flag is provided, the CLI bypasses the dashboard and executes the pipeline within the current process [dojoagents/cli/tasks.py:37-40]().

*   **Initialization**: Loads a full `Runtime` from the local `agents.yaml` config [dojoagents/cli/tasks.py:157-159]().
*   **Data Loading**: Directly initializes the `FinancialDomainRegistry` and preloads DojoSDK offline market data [dojoagents/cli/tasks.py:174-188]().
*   **Direct Execution**: Invokes `run_agent_with_tasks` using the local agent instance [dojoagents/cli/tasks.py:146-156]().

| Feature | Remote (Default) | Local (`--local`) |
| :--- | :--- | :--- |
| **Process** | CLI Client + Dashboard Server | CLI Process only |
| **Market Data** | Server-side cache/DB | Local DojoSDK preloading |
| **Config** | Server's `agents.yaml` | CLI's `--config` |
| **Command** | `dojoagents tasks run --pipeline X` | `dojoagents tasks run --local --pipeline X` |

Sources: [dojoagents/cli/tasks.py:32-50](), [dojoagents/cli/tasks.py:83-92](), [dojoagents/cli/tasks.py:157-188](), [dojoagents/cli/tasks_client.py:68-74](), [dojoagents/cli/tasks_client.py:112-162]()

## Sector Precomputation CLI

The `precompute-sector` command is a specialized pipeline entry point for generating the `dojo_sector_precomputed` dataset [dojoagents/cli/main.py:82-86](). This dataset powers the DojoSphere and DojoMesh visualizations.

### Data Flow
The precomputation process involves three main files generated in the `dojo_sector_precomputed` directory [dojoagents/dashboard/services/precompute_sector_daily.py:24-28]():
1.  `constituents.parquet`: Sector membership and static metrics (Market Cap, PE) [dojoagents/dashboard/services/precompute_sector_daily.py:33-42]().
2.  `ticker_daily.parquet`: Daily returns and prices for all constituents [dojoagents/dashboard/services/precompute_sector_daily.py:43-50]().
3.  `sector_daily.parquet`: Aggregated index levels and weighted performance metrics [dojoagents/dashboard/services/precompute_sector_daily.py:51-65]().

### Implementation: `prepare_sector_precompute_input`
This function orchestrates the data gathering:
*   Iterates through resolved sector paths from `SectorStore` [dojoagents/dashboard/services/precompute_sector_daily.py:165-170]().
*   Filters constituents using `ConstituentEligibilityChecker` based on K-line availability [dojoagents/dashboard/services/precompute_sector_daily.py:132-188]().
*   Calculates `total_market_cap` and `weighted_pe` for each sector level (L1, L2, L3) [dojoagents/dashboard/services/precompute_sector_daily.py:58-62]().

```mermaid
sequenceDiagram
    participant CLI as dojoagents precompute-sector
    participant SStore as SectorPrecomputedStore
    participant KStore as KlineStore
    participant HF as HuggingFace (Optional)

    CLI->>SStore: reload_async()
    SStore->>HF: download_dataset("dojo_sector_precomputed")
    SStore->>SStore: _normalize_sector_daily_frame()
    SStore->>KStore: prioritize_sector_path()
    CLI->>SStore: get_sector_movers_for_window()
```
Sources: [dojoagents/cli/main.py:82-86](), [dojoagents/dashboard/services/precompute_sector_daily.py:24-65](), [dojoagents/dashboard/services/precompute_sector_daily.py:132-188](), [dojoagents/dashboard/services/sector_precomputed_store.py:71-82](), [tests/dashboard/test_domain_api_log_regressions.py:24-40]()

## Output Validation

Pipeline integrity is enforced by the `TaskOutputValidator`. Every task in a pipeline can specify `TaskArtifactSpec` requirements in its manifest.

*   **Schema Validation**: For JSON outputs, the validator checks against the provided JSON schema.
*   **File Existence**: Ensures that expected files (e.g., `.parquet` or `.csv`) were actually written to the `task_output_root` [tests/test_agent_run_manager.py:108-109]().
*   **Metadata Reporting**: If validation fails, the `pipeline_validation_errors` field is populated in the agent response metadata, causing the CLI to exit with code 1 [dojoagents/cli/tasks.py:69-71]().

Sources: [dojoagents/cli/tasks.py:69-71](), [tests/test_agent_run_manager.py:108-109]()

---

# Page: Scheduled Jobs

# Scheduled Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/dashboard/routers/sector.py](dojoagents/dashboard/routers/sector.py)
- [dojoagents/dashboard/services/market_refresh_jobs.py](dojoagents/dashboard/services/market_refresh_jobs.py)
- [dojoagents/dashboard/services/portfolio_allocation.py](dojoagents/dashboard/services/portfolio_allocation.py)
- [dojoagents/dashboard/services/precompute_sector_daily.py](dojoagents/dashboard/services/precompute_sector_daily.py)
- [dojoagents/dashboard/services/sector_precomputed_store.py](dojoagents/dashboard/services/sector_precomputed_store.py)
- [dojoagents/dashboard/services/sector_scope_stats.py](dojoagents/dashboard/services/sector_scope_stats.py)
- [tests/dashboard/test_domain_api_log_regressions.py](tests/dashboard/test_domain_api_log_regressions.py)
- [tests/dashboard/test_domain_api_optimizations.py](tests/dashboard/test_domain_api_optimizations.py)

</details>



The automated task system in DojoAgents ensures that financial data remains fresh and that computationally expensive sector analytics are pre-calculated for the dashboard. This is achieved through a combination of `APScheduler` integration for persistent jobs and a background `asyncio` loop for market data synchronization.

## System Overview

Scheduled jobs in DojoAgents are divided into two primary categories:
1.  **Market Refresh Jobs**: Background loops that synchronize K-line data and trigger daily precomputations.
2.  **Infrastructure Jobs**: Managed via `APScheduler`, which handles job persistence and provides an API for job management.

### Architecture Diagram

The following diagram illustrates how the scheduler interacts with the financial data services and the configuration store.

**Scheduled Jobs Data Flow**
```mermaid
graph TD
    subgraph "Configuration Layer"
        Config["ConfigStore (~/.dojo/agents.yaml)"]
        SchedConfig["SchedulerConfig"]
    end

    subgraph "Scheduler Subsystem"
        AP["APScheduler Instance"]
        JobStore["JobStore (~/.dojo/agents/jobs.yaml)"]
        CLI["'dojoagents scheduler' CLI"]
    end

    subgraph "Refresh Logic"
        MRL["market_refresh_jobs.py (start_refresh_loop)"]
        PSD["precompute_sector_daily.py"]
        SPS["SectorPrecomputedStore"]
    end

    subgraph "External Systems"
        SDK["DojoSDK (Data Gateway)"]
        HF["HuggingFace (Dataset Sync)"]
    end

    Config --> SchedConfig
    SchedConfig --> AP
    AP --> JobStore
    MRL --> SDK
    MRL --> PSD
    PSD --> SPS
    SPS --> HF
    CLI --> AP
```
Sources: [dojoagents/dashboard/services/market_refresh_jobs.py:11-41](), [dojoagents/dashboard/services/sector_precomputed_store.py:45-107](), [dojoagents/dashboard/services/precompute_sector_daily.py:121-212]()

---

## Market Refresh Loop

The core background task is the `start_refresh_loop`, which manages daily data synchronization.

### Logic and Timing
The loop operates on a polling interval (defaulting to 3600 seconds) and targets a daily execution at **8:00 AM** [dojoagents/dashboard/services/market_refresh_jobs.py:11-19]().

1.  **Offline Data Preload**: It calls `client.preload_offline_data()` via the `DojoDataGateway` (registry client) to fetch the latest market snapshots [dojoagents/dashboard/services/market_refresh_jobs.py:24-30]().
2.  **Persistence**: The last refresh date is recorded in the `RefreshStateStore` located at the runtime directory [dojoagents/dashboard/services/market_refresh_jobs.py:12-31]().
3.  **Registry Update**: After the data is preloaded, it triggers `registry.refresh_after_offline_data_update()` to ensure all in-memory caches and stores (like `KlineStore`) are updated [dojoagents/dashboard/services/market_refresh_jobs.py:32-33]().

### Sector Precomputation
The `precompute_sector_daily.py` module is responsible for calculating sector-level metrics from raw ticker data. This includes:
*   **Constituent Eligibility**: Using `ConstituentEligibilityChecker` to filter stocks based on available K-line data [dojoagents/dashboard/services/precompute_sector_daily.py:132-188]().
*   **Metric Calculation**: Computing `weighted_pe`, `total_market_cap`, and `index_level` for L1, L2, and L3 sector scopes [dojoagents/dashboard/services/precompute_sector_daily.py:51-65]().
*   **Artifact Generation**: Results are saved as Parquet files (`constituents.parquet`, `sector_daily.parquet`) in the `dojo_sector_precomputed` directory [dojoagents/dashboard/services/precompute_sector_daily.py:24-28]().

Sources: [dojoagents/dashboard/services/market_refresh_jobs.py:11-41](), [dojoagents/dashboard/services/precompute_sector_daily.py:24-65](), [dojoagents/dashboard/services/precompute_sector_daily.py:121-212]()

---

## Sector Precomputed Store

The `SectorPrecomputedStore` manages access to the precalculated data and handles synchronization with remote datasets.

### Dataset Syncing
The store attempts to sync the `dojo_sector_precomputed` dataset from HuggingFace using `download_dataset` unless `DOJO_HF_OFFLINE` is enabled [dojoagents/dashboard/services/sector_precomputed_store.py:70-81]().

### Data Access Methods
| Method | Description |
| :--- | :--- |
| `get_sector_constituents` | Returns list of tickers for a specific sector path and market [dojoagents/dashboard/services/sector_precomputed_store.py:134-155](). |
| `get_sector_daily` | Retrieves historical index levels and returns for a sector scope [dojoagents/dashboard/services/sector_precomputed_store.py:170-172](). |
| `stats()` | Returns availability status and row counts for the underlying Parquet files [dojoagents/dashboard/services/sector_precomputed_store.py:124-132](). |

Sources: [dojoagents/dashboard/services/sector_precomputed_store.py:45-132](), [dojoagents/dashboard/services/sector_precomputed_store.py:134-172]()

---

## API and CLI Interface

### REST API
The dashboard provides an endpoint to monitor and manage scheduled jobs.

*   **GET `/api/jobs`**: Returns a list of all currently registered jobs in the `APScheduler` instance, including their next run times and trigger configurations.

### CLI Command
The scheduler can be run as a standalone process or managed via the CLI:
```bash
dojoagents scheduler --start
```
This command initializes the `APScheduler` using the `SchedulerConfig` defined in `agents.yaml`. It uses a YAML-based job store located at `~/.dojo/agents/jobs.yaml` to ensure that jobs persist across process restarts.

### Code Entity Mapping
The following diagram maps the high-level scheduler concepts to specific classes and files in the codebase.

**Scheduler Implementation Map**
```mermaid
classDiagram
    class RefreshStateStore {
        +set_last_refresh_date_async()
        +get_last_refresh_date()
    }
    class SectorPrecomputedStore {
        +reload_async()
        +get_sector_daily()
        +get_sector_constituents()
    }
    class market_refresh_jobs {
        <<module>>
        +start_refresh_loop()
    }
    class precompute_sector_daily {
        <<module>>
        +prepare_sector_precompute_input()
    }

    market_refresh_jobs ..> RefreshStateStore : uses
    market_refresh_jobs ..> precompute_sector_daily : triggers
    SectorPrecomputedStore ..> precompute_sector_daily : consumes output
```
Sources: [dojoagents/dashboard/services/market_refresh_jobs.py:11-13](), [dojoagents/dashboard/services/sector_precomputed_store.py:45-51](), [dojoagents/dashboard/services/precompute_sector_daily.py:121-130]()

---

# Page: Gateway and Chat Integrations

# Gateway and Chat Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/gateway/adapters/wechat.py](dojoagents/gateway/adapters/wechat.py)
- [dojoagents/gateway/pairing.py](dojoagents/gateway/pairing.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [dojoagents/gateway/state.py](dojoagents/gateway/state.py)
- [dojoagents/gateway/stream_consumer.py](dojoagents/gateway/stream_consumer.py)
- [dojoagents/logging.py](dojoagents/logging.py)
- [tests/test_cli_gateway_setup.py](tests/test_cli_gateway_setup.py)
- [tests/test_gateway_adapters.py](tests/test_gateway_adapters.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



The Gateway system provides the infrastructure for connecting DojoAgents to external messaging platforms. Managed by the `GatewayRunner`, this layer handles platform-specific message normalization, session routing, security through pairing codes, and asynchronous response delivery.

## GatewayRunner Architecture

The `GatewayRunner` is the central orchestrator for chat integrations. It manages the lifecycle of various platform adapters, maintains session state in a persistent store, and routes inbound events to the agent `Runtime`.

### Core Components
*   **GatewayRunner**: The main runtime class that owns platform lifecycles and session routing [dojoagents/gateway/runner.py:35-42]().
*   **GatewayRegistry**: A registry that holds `PlatformEntry` definitions for available adapters like WeChat, Slack, and Telegram [dojoagents/gateway/runner.py:19-19]().
*   **GatewaySessionStore**: A SQLite-backed store for persisting gateway-specific session metadata [dojoagents/gateway/runner.py:56-58]().
*   **PairingStore**: Manages temporary pairing codes used to authorize new users on private messaging channels [dojoagents/gateway/runner.py:59-61]().

### Gateway System Entity Map
This diagram shows the relationship between the Gateway runtime and the core Agent entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User (WeChat/Telegram)"]
        Msg["Message Text / Commands"]
    end

    subgraph "Code Entity Space"
        GR["GatewayRunner (runner.py)"]
        GA["GatewayAdapter (base.py)"]
        GSS["GatewaySessionStore (state.py)"]
        PS["PairingStore (pairing.py)"]
        RT["Runtime (runtime.py)"]
        AL["AgentLoop (loop.py)"]
        
        GR -->|loads| GA
        GR -->|manages| GSS
        GR -->|verifies| PS
        GR -->|invokes| RT
        RT -->|drives| AL
    end

    User -->|Webhook/Poll| GA
    Msg -->|normalize_message| GA
    GA -->|GatewayEvent| GR
```
**Sources:** [dojoagents/gateway/runner.py:35-61](), [dojoagents/gateway/adapters/base.py:85-95]()

## Platform Adapters

Adapters normalize platform-specific payloads (e.g., WeChat XML or Telegram JSON) into a standard `GatewayEvent`. The system supports both webhook-based and polling-based integrations.

| Adapter | Class | Key Implementation Details |
| :--- | :--- | :--- |
| **WeChat** | `WeChatAdapter` | Supports iLink QR login, message polling, and context token management [dojoagents/gateway/adapters/wechat.py:85-135](). |
| **Telegram** | `TelegramAdapter` | Uses standard Bot API for sending and receiving messages [dojoagents/gateway/adapters/telegram.py](). |
| **Slack** | `SlackAdapter` | Implements Slack Web API for chat.postMessage [dojoagents/gateway/adapters/slack.py](). |
| **Discord** | `DiscordAdapter` | Integrates with Discord REST API for channel messaging [dojoagents/gateway/adapters/discord.py](). |
| **Feishu** | `FeishuAdapter` | Normalizes Feishu's complex event structure and handles receive_id_type [dojoagents/gateway/adapters/feishu.py](). |

For details on specific adapter implementations and the pairing flow, see [Gateway Adapters](#9.1).

**Sources:** [dojoagents/gateway/adapters/wechat.py:85-135](), [dojoagents/gateway/runner.py:54-54](), [tests/test_gateway_adapters.py:59-104]()

## Security and Command Routing

The gateway includes a built-in command router and security layer to protect the agent from unauthorized access.

### Pairing Code Security
When a new user contacts the agent on a platform like WeChat, the `GatewayRunner` generates a pairing code via the `PairingStore` [dojoagents/gateway/runner.py:175-180](). The user must enter this code in the Dashboard UI to link their platform ID to their DojoAgents account.

### Command Router
The `GatewayRunner` intercepts messages starting with `/` to perform administrative tasks without invoking the LLM:
*   `/reset`: Clears the current session state.
*   `/model`: Switches the active LLM for the session.
*   `/plugins`: Lists or manages active plugins.

**Sources:** [dojoagents/gateway/runner.py:171-180](), [dojoagents/gateway/pairing.py]()

## Completion Queue and Background Processing

To handle the latency of LLM generation and platform rate limits, the `GatewayRunner` utilizes a background completion queue.

### Request Flow
1.  **Inbound**: `handle_webhook` receives a payload and normalizes it to a `GatewayEvent` [dojoagents/gateway/runner.py:158-171]().
2.  **Processing**: The runner creates a `ChatRequest` and calls `self.runtime.agent.run()` [dojoagents/gateway/runner.py:13-15]().
3.  **Queueing**: If the response takes time, it is processed asynchronously. The `_watch_completion_queue` task monitors for finished agent runs [dojoagents/gateway/runner.py:101-101]().
4.  **Delivery**: Once the `AgentResponse` is ready, the runner uses the corresponding adapter's `send()` method to deliver the message back to the user [dojoagents/gateway/adapters/base.py:18-18]().

### Gateway Event Normalization
```mermaid
sequenceDiagram
    participant P as Platform (WeChat/Slack)
    participant A as GatewayAdapter
    participant R as GatewayRunner
    participant RT as Runtime
    
    P->>A: Raw Payload (JSON/XML)
    A->>A: normalize_message()
    A->>R: GatewayEvent
    R->>R: _authorized() check
    R->>RT: ChatRequest
    RT-->>R: AgentResponse
    R->>A: send(target, text)
    A->>P: Platform API Call
```
**Sources:** [dojoagents/gateway/runner.py:158-180](), [dojoagents/gateway/adapters/base.py:85-118]()

## Multi-Agent Orchestration

The Gateway supports complex workflows through the `multi_agent` module. This allows the gateway to delegate tasks to specialized sub-agents (e.g., "analyst", "implementer") within a single chat session.

*   **Orchestrator**: Manages delegation via the `delegate_task` tool [tests/test_runtime_multi_agent_plan.py:51-56]().
*   **AgentPool**: A collection of available specialist agents.
*   **MultiAgentTriggerHook**: Intercepts the agent loop to determine if a task should be broken down into sub-tasks.

For details on how the system coordinates multiple agents, see [Multi-Agent Orchestration](#9.2).

**Sources:** [dojoagents/config/models.py:159-169](), [tests/test_runtime_multi_agent_plan.py:76-85]()

## Configuration

Gateway settings are defined in `agents.yaml` under the `gateway` key [dojoagents/config/models.py:97-100]().

```yaml
gateway:
  enabled: true
  session_store: "~/.dojo/gateway/state.db"
  hooks:
    wechat:
      enabled: true
      account_id: "my-bot"
      home_channel: "user-123"
    telegram:
      enabled: true
      bot_token: "${TELEGRAM_TOKEN}"
```

**Sources:** [dojoagents/config/models.py:97-100](), [dojoagents/config/loader.py:187-187]()

---

# Page: Gateway Adapters

# Gateway Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WECHAT.md](docs/WECHAT.md)
- [dojoagents/dashboard/web/src/components/Folio/FolioConfirmDialog.tsx](dojoagents/dashboard/web/src/components/Folio/FolioConfirmDialog.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioCreateOrderModal.tsx](dojoagents/dashboard/web/src/components/Folio/FolioCreateOrderModal.tsx)
- [dojoagents/dashboard/web/src/components/Folio/FolioPortfolioSidebar.tsx](dojoagents/dashboard/web/src/components/Folio/FolioPortfolioSidebar.tsx)
- [dojoagents/dashboard/web/src/hooks/useFolioPortfolios.ts](dojoagents/dashboard/web/src/hooks/useFolioPortfolios.ts)
- [dojoagents/gateway/adapters/wechat.py](dojoagents/gateway/adapters/wechat.py)
- [dojoagents/gateway/pairing.py](dojoagents/gateway/pairing.py)
- [dojoagents/gateway/state.py](dojoagents/gateway/state.py)
- [dojoagents/gateway/stream_consumer.py](dojoagents/gateway/stream_consumer.py)
- [dojoagents/logging.py](dojoagents/logging.py)
- [tests/test_cli_gateway_setup.py](tests/test_cli_gateway_setup.py)
- [tests/test_gateway_adapters.py](tests/test_gateway_adapters.py)

</details>



The Gateway subsystem enables DojoAgents to interact with external messaging platforms. This architecture relies on a unified adapter pattern that normalizes platform-specific payloads into standard `GatewayEvent` objects and provides a consistent interface for delivering agent responses across services like WeChat, Telegram, Slack, and Discord.

## Architecture Overview

The gateway architecture is built around the `GatewayRegistry` which manages the lifecycle and selection of platform-specific adapters. Each adapter inherits from `BaseGatewayAdapter` [dojoagents/gateway/adapters/base.py:16-19](), implementing methods for starting, stopping, normalizing incoming messages, and sending outgoing content.

### Code-to-System Mapping: Gateway Entities
This diagram maps the natural language concepts of "Platform Integration" to the specific Python classes and functions within the `dojoagents/gateway` package.

Title: Gateway Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Message Normalization"]
        B["Platform Connection"]
        C["Response Delivery"]
        D["User Authorization"]
    end

    subgraph "Code Entity Space"
        A --- E["normalize_message()"]
        B --- F["GatewayRegistry"]
        C --- G["send() / edit()"]
        D --- H["PairingStore"]
    end

    F --> I["dojoagents/gateway/adapters/"]
    E --> J["dojoagents/gateway/adapters/base.py"]
    G --> K["dojoagents/gateway/stream_consumer.py"]
    H --> L["dojoagents/gateway/pairing.py"]
```
Sources: [dojoagents/gateway/adapters/base.py:15-19](), [dojoagents/gateway/pairing.py:8-9](), [dojoagents/gateway/stream_consumer.py:9-12]()

### Default Registry
The `create_default_gateway_registry` function initializes the standard suite of supported adapters [tests/test_gateway_adapters.py:45-47]().

| Adapter | Platform Key | Implementation Class |
| :--- | :--- | :--- |
| **Slack** | `slack` | `SlackAdapter` |
| **WeChat** | `wechat` | `WeChatAdapter` |
| **WeCom** | `wecom` | `WeComAdapter` |
| **Feishu** | `feishu` | `FeishuAdapter` |
| **Discord** | `discord` | `DiscordAdapter` |
| **Telegram** | `telegram` | `TelegramAdapter` |

Sources: [tests/test_gateway_adapters.py:44-57]()

## WeChat Adapter Implementation

The `WeChatAdapter` integrates with the WeChat ecosystem via the iLink protocol [dojoagents/gateway/adapters/wechat.py:22-24](). Unlike webhook-based adapters, it primarily operates via a polling loop to retrieve updates from the iLink servers.

### Data Flow: WeChat Message Handling
This diagram illustrates the flow from a raw WeChat event to an agent response.

Title: WeChat Data Flow
```mermaid
sequenceDiagram
    participant W as WeChat/iLink
    participant A as WeChatAdapter
    participant R as AgentLoop
    participant S as GatewayStreamConsumer

    A->>W: _poll_once() (EP_GET_UPDATES)
    W-->>A: Raw JSON Payload
    A->>A: normalize_message(payload)
    A->>R: dispatch to message_handler
    R->>S: on_delta(token)
    S->>S: _strip_thinking(text)
    S->>A: send(target, display_text)
    A->>W: POST EP_SEND_MESSAGE
```
Sources: [dojoagents/gateway/adapters/wechat.py:26-27](), [dojoagents/gateway/adapters/wechat.py:183-191](), [dojoagents/gateway/adapters/wechat.py:201-210](), [dojoagents/gateway/stream_consumer.py:77-88]()

### Key Features
*   **Polling Mechanism**: Controlled by `_poll_loop`, which executes `_poll_once` at intervals defined by `poll_interval_seconds` [dojoagents/gateway/adapters/wechat.py:201-209]().
*   **State Persistence**: Sync buffers and account credentials are saved to `~/.dojo/wechat/accounts/` to maintain session continuity across restarts [dojoagents/gateway/adapters/wechat.py:35-47](), [dojoagents/gateway/adapters/wechat.py:141-152]().
*   **Message Shaping**: The `send` method constructs a complex `item_list` containing `text_item` objects, adhering to the iLink `ITEM_TEXT` (1) and `MSG_TYPE_BOT` (2) requirements [tests/test_gateway_adapters.py:167-173]().

## Pairing and Security

To prevent unauthorized access, the gateway utilizes a `PairingStore` to manage user approval via pairing codes.

### Pairing Flow
1.  **Code Generation**: A user requests access; the system generates a cryptographically random 8-character code using `PairingStore.generate_code` [dojoagents/gateway/pairing.py:37-47]().
2.  **Rate Limiting**: Requests are limited to one every 10 minutes per `platform:user_id` [dojoagents/gateway/pairing.py:38-43]().
3.  **Approval**: An administrator approves the code via the `/approve` command, which calls `PairingStore.approve_code` [dojoagents/gateway/pairing.py:72-82]().
4.  **Lockout**: Five consecutive failed validation attempts trigger a lockout state [dojoagents/gateway/pairing.py:73-74]().

Sources: [dojoagents/gateway/pairing.py:8-124]()

## Message Delivery and Normalization

### Normalization
Every adapter must implement `normalize_message` to convert platform-specific JSON into a `GatewayEvent`. For example, the `TelegramAdapter` extracts text from `message["text"]` while the `FeishuAdapter` must parse a nested JSON string inside `event["message"]["content"]` [tests/test_gateway_adapters.py:70-89]().

### Stream Consumption
The `GatewayStreamConsumer` handles the asynchronous delivery of LLM tokens to the messaging platforms [dojoagents/gateway/stream_consumer.py:9-12]().

*   **Token Accumulation**: Tokens are queued via `on_delta` and accumulated [dojoagents/gateway/stream_consumer.py:34-43]().
*   **Thinking Suppression**: The `_strip_thinking` method uses regex to remove `<think>`, `<thought>`, or `<reasoning>` blocks before the text is sent to the user [dojoagents/gateway/stream_consumer.py:102-108]().
*   **Throttled Edits**: To avoid platform rate limits, the consumer flushes updates at a defined `edit_interval` (default 0.2s), using the adapter's `edit` method if supported [dojoagents/gateway/stream_consumer.py:19-24](), [dojoagents/gateway/stream_consumer.py:91-100]().

Sources: [dojoagents/gateway/stream_consumer.py:9-109]()

## Configuration and Setup

Gateway adapters are configured via the `gateway` section of `agents.yaml`. The CLI provides a `gateway setup` command to assist in credential entry [tests/test_cli_gateway_setup.py:83-90]().

*   **WeChat QR Flow**: The setup includes a `WeChatQRLoginClient` that polls the iLink API to facilitate login via a QR code URL [tests/test_cli_gateway_setup.py:26-59]().
*   **Session Storage**: The `GatewaySessionStore` uses a SQLite database (default `~/.dojo/gateway/sessions.db`) to track session status, model overrides, and conversation transcripts [dojoagents/gateway/state.py:24-35](), [dojoagents/gateway/state.py:51-73]().

Sources: [dojoagents/gateway/state.py:24-73](), [tests/test_cli_gateway_setup.py:23-59]()

---

# Page: Multi-Agent Orchestration

# Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gifs/market_overview.gif](docs/gifs/market_overview.gif)
- [docs/gifs/news_impact.gif](docs/gifs/news_impact.gif)
- [docs/gifs/simulated_portfolio.gif](docs/gifs/simulated_portfolio.gif)
- [docs/gifs/upload_screenshot.gif](docs/gifs/upload_screenshot.gif)
- [dojoagents/agent/harnesses/__init__.py](dojoagents/agent/harnesses/__init__.py)
- [dojoagents/agent/harnesses/artifact_synthesis.py](dojoagents/agent/harnesses/artifact_synthesis.py)
- [dojoagents/agent/harnesses/tool_orchestrated.py](dojoagents/agent/harnesses/tool_orchestrated.py)
- [dojoagents/agent/providers.py](dojoagents/agent/providers.py)
- [dojoagents/agent/runtime.py](dojoagents/agent/runtime.py)
- [dojoagents/config/loader.py](dojoagents/config/loader.py)
- [dojoagents/config/models.py](dojoagents/config/models.py)
- [dojoagents/dashboard/server.py](dojoagents/dashboard/server.py)
- [dojoagents/gateway/runner.py](dojoagents/gateway/runner.py)
- [tests/test_runtime_multi_agent_plan.py](tests/test_runtime_multi_agent_plan.py)
- [tests/test_service_contracts.py](tests/test_service_contracts.py)

</details>



Multi-agent orchestration in DojoAgents allows a primary agent to delegate specialized tasks to a pool of sub-agents, enabling complex workflows that exceed the capabilities of a single context window or role definition. This system is governed by the `multi_agent` module and integrated into the core `AgentLoop` via lifecycle hooks.

## Architecture Overview

The multi-agent system consists of an **Orchestrator** that manages a collection of specialist agents defined in the **AgentPool**. When multi-agent mode is active, the primary agent gains access to delegation tools, and the system intercepts calls to provide coordinated execution.

### Key Components

| Component | Responsibility |
| :--- | :--- |
| `Orchestrator` | Manages specialist delegation via the `delegate_task` tool. |
| `AgentPool` | A registry of available agent configurations (roles, models, skills). |
| `MultiAgentTriggerHook` | Intercepts `pre_llm_call` and `post_tool_call` to inject multi-agent context. |
| `PlanExecutionEngine` | Manages the lifecycle of multi-step plans when planning mode is enabled. |

### System Data Flow
This diagram illustrates how a user request flows through the `Runtime` to trigger multi-agent delegation.

```mermaid
graph TD
    User["User Request"] --> Server["server.py: POST /api/chat"]
    Server --> Runtime["runtime.py: Runtime"]
    Runtime --> AgentLoop["loop.py: AgentLoop"]
    
    subgraph "Multi-Agent Orchestration"
        AgentLoop --> Hook["MultiAgentTriggerHook: pre_llm_call"]
        Hook --> Tool["delegate_task (Tool)"]
        Tool --> Orchestrator["Orchestrator.delegate_task()"]
        Orchestrator --> Pool["AgentPool: resolve_specialist"]
        Pool --> SubAgent["Sub-Agent AgentLoop.run()"]
    end
    
    SubAgent --> Result["Task Result"]
    Result --> AgentLoop
    AgentLoop --> User
```
Sources: [dojoagents/agent/runtime.py:51-175](), [dojoagents/dashboard/server.py:146-176](), [tests/test_runtime_multi_agent_plan.py:51-57]()

## Multi-Agent Activation

Multi-agent mode is activated per session based on the `AgentsConfig`. When `multi_agent.enabled` is set to `True`, the `Runtime` automatically registers the necessary tools and hooks.

*   **Configuration**: Defined in `MultiAgentConfig` within [dojoagents/config/models.py:159-169]().
*   **Tool Registration**: The `delegate_task` tool is conditionally added to the `ToolRegistry` during `Runtime` initialization [dojoagents/agent/runtime.py:227-235]().
*   **Hook Injection**: A `MultiAgentTriggerHook` is registered in the `DojoPluginRegistry` to intercept the agent loop [tests/test_runtime_multi_agent_plan.py:76-86]().

### Configuration Schema
The `multi_agent` block in `agents.yaml` controls the behavior:
```yaml
multi_agent:
  enabled: true
  max_workers: 3
  default_agents:
    - role: "analyst"
      name: "financial_analyst"
    - role: "implementer"
      name: "code_specialist"
```
Sources: [dojoagents/config/loader.py:128-161](), [dojoagents/config/models.py:159-169]()

## Specialist Delegation

The core mechanism for multi-agent interaction is the `delegate_task` tool. When the primary agent invokes this tool, the `Orchestrator` performs the following steps:

1.  **Specialist Resolution**: Queries the `AgentPool` for an agent matching the requested `role` or `name`.
2.  **Context Transfer**: Summarizes the current session state to provide context to the sub-agent.
3.  **Sub-loop Execution**: Spawns a new `AgentLoop` instance for the specialist.
4.  **Result Integration**: Returns the specialist's output as a tool result to the primary agent.

### Code Entity Mapping: Delegation Flow
This diagram maps the natural language concept of "Delegation" to specific classes and methods in the codebase.

```mermaid
sequenceDiagram
    participant P as Primary: AgentLoop
    participant T as Tool: delegate_task
    participant O as Orchestrator: delegate_task()
    participant S as Specialist: AgentLoop
    
    P->>T: call(role="analyst", task="Analyze BTC")
    T->>O: execute(task_params)
    O->>S: run(request)
    Note over S: Specialist executes<br/>independently
    S-->>O: AgentResponse
    O-->>T: ToolResult
    T-->>P: "Analysis complete: ..."
```
Sources: [dojoagents/agent/runtime.py:147-160](), [tests/test_runtime_multi_agent_plan.py:51-57]()

## Planning and Execution

When `planning.enabled` is set to `True`, the agent loop incorporates the `PlanExecutionEngine`. This allows the agent to break down complex queries into discrete steps before execution.

*   **Plan Tools**: The `Runtime` registers `create_plan`, `execute_plan`, and `revise_plan` [tests/test_runtime_multi_agent_plan.py:59-67]().
*   **Activation Hook**: The `AgentLoop` utilizes `_plan_activation_hook` to trigger planning logic when a query exceeds the `auto_plan_threshold` [tests/test_runtime_multi_agent_plan.py:69-74]().
*   **Harness Integration**: The `ToolOrchestratedHarness` manages the constraints and budget for multi-step tasks, ensuring tools like `get_market_overview` are used correctly within a plan [dojoagents/agent/harnesses/tool_orchestrated.py:14-60]().

### Planning Configuration
| Attribute | Description | File Reference |
| :--- | :--- | :--- |
| `auto_plan_threshold` | Token/Complexity count that triggers planning. | [dojoagents/config/models.py:174]() |
| `max_plan_steps` | Maximum allowed steps in a single plan. | [dojoagents/config/models.py:176]() |
| `plan_store_path` | Persistence location for active plans. | [dojoagents/config/models.py:175]() |

Sources: [dojoagents/config/models.py:172-177](), [dojoagents/agent/harnesses/tool_orchestrated.py:62-96]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/session_manager.py](dojoagents/agent/session_manager.py)
- [dojoagents/agent/session_models.py](dojoagents/agent/session_models.py)
- [dojoagents/agent/tool_result_artifacts.py](dojoagents/agent/tool_result_artifacts.py)
- [dojoagents/agent/tool_schema_hints.py](dojoagents/agent/tool_schema_hints.py)
- [dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts](dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts)
- [dojoagents/dashboard/web/src/agent/agentServerSessions.ts](dojoagents/dashboard/web/src/agent/agentServerSessions.ts)
- [dojoagents/dashboard/web/src/agent/useAgentSessions.ts](dojoagents/dashboard/web/src/agent/useAgentSessions.ts)
- [dojoagents/tools/code_execution_tool.py](dojoagents/tools/code_execution_tool.py)
- [dojoagents/tools/dojo_tools_stub.py](dojoagents/tools/dojo_tools_stub.py)
- [tests/dashboard/routers/test_chat_sessions.py](tests/dashboard/routers/test_chat_sessions.py)
- [tests/test_code_execution_ptc.py](tests/test_code_execution_ptc.py)
- [tests/test_dojo_agent_session_manager.py](tests/test_dojo_agent_session_manager.py)
- [tests/test_tool_schema_hints.py](tests/test_tool_schema_hints.py)

</details>



The DojoAgents test suite is designed to ensure the reliability of the agentic investment loop, financial data integrity, and the interactive dashboard. It utilizes a mirrored directory structure where tests for a specific module are located in a corresponding path within the `tests/` directory.

The codebase employs `pytest` and `pytest-asyncio` for backend verification and `Vitest` for frontend unit and integration testing.

## Backend Testing

Backend tests focus on the agent runtime, tool execution, and the FastAPI service layer. A key pattern is the use of **Fakes** and **Contract Tests** to verify that different storage implementations (e.g., File vs. Repository) behave identically.

### Key Backend Patterns
*   **Agent Loop Testing**: Verifies the multi-turn conversation logic, including how `AgentLoop` handles tool calls and streaming responses.
*   **Tool Execution & RPC**: Tests the `execute_code` tool and its Unix domain socket bridge to other tools. For example, `tests/test_code_execution_ptc.py` verifies that Python code executed in the sandbox can successfully call registered tools like `terminal` via RPC [tests/test_code_execution_ptc.py:21-34]().
*   **Session Management**: The `DojoAgentSessionManager` is tested for its ability to persist messages, export sessions to JSONL/Markdown, and rebuild visualization blocks from historical data [tests/test_dojo_agent_session_manager.py:17-64]().
*   **Schema & Artifacts**: Tests ensure that tool outputs are correctly hinted for the LLM and that large results are offloaded to the `ToolResultArtifactStore` [dojoagents/agent/tool_result_artifacts.py:16-22]().

### Backend Test Entities
| Entity | Responsibility | Source |
| :--- | :--- | :--- |
| `ToolExecutor` | Orchestrates the execution of one or more tool calls. | [dojoagents/tools/executor.py]() |
| `DojoAgentSessionManager` | Manages session lifecycle, persistence, and exports. | [dojoagents/agent/session_manager.py:144-164]() |
| `ToolResultArtifactStore` | Persists large tool outputs to disk to keep LLM context slim. | [dojoagents/agent/tool_result_artifacts.py]() |
| `SandboxPolicy` | Defines security constraints for code execution. | [dojoagents/tools/sandbox.py]() |

For detailed implementation patterns and mocking strategies, see **[Backend Test Patterns](#10.1)**.

**Sources:** [tests/test_code_execution_ptc.py:21-34](), [tests/test_dojo_agent_session_manager.py:17-64](), [dojoagents/agent/session_manager.py:144-164]().

---

## Frontend Testing

The frontend test suite, powered by **Vitest**, validates the React components and TypeScript utilities used in the `alphadojo-web` dashboard.

### Key Frontend Patterns
*   **Activity Timeline Rendering**: Tests the logic in `agentActivityTimeline.ts` that transforms raw server events (thought deltas, tool starts, tool results) into a visual sequence for the user.
*   **Session Hydration**: Verifies `useAgentSessions.ts` and `agentServerSessions.ts`, ensuring that local IndexedDB state correctly merges with incoming data from the FastAPI backend [dojoagents/dashboard/web/src/agent/useAgentSessions.ts:95-109]().
*   **Mock Data**: Uses `interactiveMockData.ts` to simulate complex financial responses (K-lines, portfolio allocations) without requiring a running backend.

### Frontend Test Mapping
The following diagram illustrates how frontend testing entities bridge the gap between UI logic and data synchronization.

**Frontend Synchronization Logic**
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        UserMsg["User Message"]
        Timeline["Activity Timeline UI"]
        SessionList["Session Sidebar"]
    end

    subgraph "Code Entity Space"
        UAS["useAgentSessions.ts"]
        ASS["agentServerSessions.ts"]
        AAT["agentActivityTimeline.ts"]
        IDB["agentIndexedDb.ts"]
    end

    UserMsg --> UAS
    UAS -- "Syncs" --> IDB
    UAS -- "Fetches" --> ASS
    ASS -- "Maps to" --> AAT
    AAT -- "Renders" --> Timeline
    UAS -- "Populates" --> SessionList
```

For details on testing React hooks and visualization logic, see **[Frontend Test Patterns](#10.2)**.

**Sources:** [dojoagents/dashboard/web/src/agent/useAgentSessions.ts:95-109](), [dojoagents/dashboard/web/src/agent/agentServerSessions.ts:58-83]().

---

## Running Tests

### Backend Tests
Run the suite using `pytest`. Ensure you have the development dependencies installed via `uv`.

```bash
# Run all backend tests
pytest

# Run a specific test file
pytest tests/test_code_execution_ptc.py

# Run tests with logs enabled
pytest -s
```

### Frontend Tests
Run the suite using `npm` or `yarn` within the `dojoagents/dashboard/web` directory.

```bash
# Run Vitest in watch mode
npm run test

# Run Vitest once (CI mode)
npm run test:run
```

## Tool Execution Test Flow
The following diagram maps the code entities involved when testing the `execute_code` tool, which is a critical integration point between the agent and the financial system.

**Code Execution Test Bridge**
```mermaid
sequenceDiagram
    participant T as test_code_execution_ptc.py
    participant E as ToolExecutor
    participant R as AsyncCodeExecutionRPC
    participant S as dojo_tools_stub.py

    T->>E: execute_one(ToolCall "execute_code")
    E->>R: handle_code_execution(code)
    Note over R: Starts Unix Socket Server
    R->>S: build_dojo_tools_stub_code()
    Note over S: Generates Python bridge
    R->>R: Subprocess run(python + stub + code)
    R-->>T: Return ToolResult (ok=True, content=...)
```

**Sources:** [dojoagents/tools/code_execution_tool.py:182-203](), [dojoagents/tools/dojo_tools_stub.py:49-66](), [tests/test_code_execution_ptc.py:21-34]().

---

# Page: Backend Test Patterns

# Backend Test Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/harness.py](dojoagents/agent/harness.py)
- [dojoagents/agent/harnesses/portfolio.py](dojoagents/agent/harnesses/portfolio.py)
- [dojoagents/agent/harnesses/portfolio_task_intent.py](dojoagents/agent/harnesses/portfolio_task_intent.py)
- [dojoagents/agent/tool_result_artifacts.py](dojoagents/agent/tool_result_artifacts.py)
- [dojoagents/agent/tool_schema_hints.py](dojoagents/agent/tool_schema_hints.py)
- [dojoagents/dashboard/routers/portfolio.py](dojoagents/dashboard/routers/portfolio.py)
- [dojoagents/dashboard/schemas/domain_api.py](dojoagents/dashboard/schemas/domain_api.py)
- [dojoagents/dashboard/schemas/portfolio.py](dojoagents/dashboard/schemas/portfolio.py)
- [dojoagents/dashboard/services/market_trading_calendar.py](dojoagents/dashboard/services/market_trading_calendar.py)
- [dojoagents/dashboard/services/portfolio_performance.py](dojoagents/dashboard/services/portfolio_performance.py)
- [dojoagents/dashboard/services/sector_scope_performance.py](dojoagents/dashboard/services/sector_scope_performance.py)
- [dojoagents/dashboard/web/src/utils/agentFolioSync.ts](dojoagents/dashboard/web/src/utils/agentFolioSync.ts)
- [dojoagents/tools/code_execution_tool.py](dojoagents/tools/code_execution_tool.py)
- [dojoagents/tools/dojo_tools_stub.py](dojoagents/tools/dojo_tools_stub.py)
- [tests/dashboard/test_portfolio_performance.py](tests/dashboard/test_portfolio_performance.py)
- [tests/test_agent_escalation.py](tests/test_agent_escalation.py)
- [tests/test_code_execution_ptc.py](tests/test_code_execution_ptc.py)
- [tests/test_tool_schema_hints.py](tests/test_tool_schema_hints.py)
- [tests/test_turn_completion.py](tests/test_turn_completion.py)

</details>



The DojoAgents backend test suite is designed to validate complex agent behaviors, financial data integrity, and tool execution safety. It utilizes `pytest-asyncio` for asynchronous agent loop testing and a robust set of fakes and stubs to simulate external LLM providers and data gateways.

## Agent Loop and Harness Testing

Testing the `AgentLoop` involves verifying that the agent correctly sequences tool calls, handles task-specific logic via `TaskHarness`, and recovers from incomplete states.

### Task Harness Verification
`TaskHarness` subclasses like `PortfolioTaskHarness` are tested to ensure they correctly block or repair tool calls based on the session state [dojoagents/agent/harnesses/portfolio.py:73-89](). Key patterns include:
*   **Blocking Logic**: Verifying that `block_tool_call` prevents redundant actions, such as creating a new portfolio when one already exists in the current run [dojoagents/agent/harnesses/portfolio.py:105-118]().
*   **Repair Logic**: Ensuring `repair_tool_calls` automatically injects missing context, such as a `portfolio_id`, into tool arguments [dojoagents/agent/harnesses/portfolio.py:136-154]().
*   **Progress Validation**: Testing `validate_progress` to ensure the agent doesn't exit before critical verification steps (e.g., calling `portfolio_read_detail` after a write) [dojoagents/agent/harnesses/portfolio.py:156-178]().

### Data Flow: Agent to Harness
The following diagram illustrates how the `HarnessLoopState` is used to evaluate agent progress during a test run.

**Agent Harness Evaluation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Create a portfolio for AI stocks'"]
    end

    subgraph "Code Entity Space"
        AL["AgentLoop.run()"]
        HLS["HarnessLoopState"]
        PTH["PortfolioTaskHarness"]
        TC["ToolCall (portfolio_write_create)"]
        TR["ToolResult"]
    end

    UserQuery --> AL
    AL --> TC
    TC --> TR
    TR --> HLS
    HLS -- "matches()" --> PTH
    PTH -- "validate_progress(HLS)" --> Decision["HarnessDecision"]
    Decision -- "complete=False" --> AL
    AL -- "build_recovery_prompt()" --> LLM["LLM Provider"]
```
Sources: [dojoagents/agent/harness.py:22-29](), [dojoagents/agent/harnesses/portfolio.py:76-89](), [dojoagents/agent/harness.py:145-147]()

## Code Execution and RPC Bridge Tests

The `execute_code` tool relies on a Unix domain socket RPC bridge to allow sandboxed Python scripts to call back into Dojo tools. Tests in `tests/test_code_execution_ptc.py` validate this bridge.

### RPC and Stub Testing
*   **Tool Mapping**: `hermes_function_name` is tested to ensure dotted tool names (e.g., `dojo.sdk.stock.kline`) are safely mapped to Python-compatible function names (e.g., `dojo_sdk_stock_kline`) [tests/test_code_execution_ptc.py:153-165]().
*   **Call Limits**: Tests verify that `handle_code_execution` enforces `max_tool_calls` to prevent infinite loops or resource exhaustion within the sandbox [tests/test_code_execution_ptc.py:38-57]().
*   **Bootstrap Injection**: Verification that the `EXECUTE_CODE_BOOTSTRAP` correctly pre-loads libraries like `pandas` (as `pd`) and `numpy` (as `np`) so the agent can use them without explicit imports [tests/test_code_execution_ptc.py:168-175]().

### Artifact Store Mocking
To test data persistence without full integration, `ToolResultArtifactStore` is mocked or pointed to a `tmp_path` [tests/test_code_execution_ptc.py:93-104](). This allows testing the `load_tool_result` RPC call, which retrieves large datasets that were offloaded to disk via the `ARTIFACT_PERSIST_THRESHOLD_CHARS` mechanism [dojoagents/agent/tool_result_artifacts.py:16-22]().

Sources: [dojoagents/tools/code_execution_tool.py:182-200](), [dojoagents/tools/dojo_tools_stub.py:26-33](), [tests/test_code_execution_ptc.py:107-115]()

## Portfolio and Financial Service Tests

Tests for the `PortfolioService` and `portfolio_performance.py` focus on the mathematical accuracy of financial metrics and the correctness of order execution state machines.

### Performance Calculation Patterns
*   **Risk Stats Determinism**: `compute_risk_stats` is tested with fixed NAV series to ensure Sharpe, Volatility, and Max Drawdown calculations match expected values [tests/dashboard/test_portfolio_performance.py:21-37]().
*   **Gap Filling**: Tests verify that `compute_risk_stats` correctly forward-fills missing NAV data points using the market's trading calendar [tests/dashboard/test_portfolio_performance.py:39-63]().
*   **Market Alignment**: `build_market_performance` is tested to ensure portfolio NAV is correctly rebased against benchmarks (e.g., `^SPX`) starting from the first order date [tests/dashboard/test_portfolio_performance.py:96-115]().

### Order Pipeline Mocking
When testing `PortfolioService.get_detail`, the `DojoDataGateway` and `KlineStore` are replaced with lightweight stubs to prevent unnecessary network calls [tests/dashboard/test_portfolio_performance.py:178-208]().

**Portfolio Performance Data Flow**
```mermaid
graph LR
    subgraph "Data Sources"
        PS["PortfolioStore (SQLite/JSON)"]
        KC["KlineStore (Market Data)"]
    end

    subgraph "Service Logic"
        PPS["PortfolioService.get_detail()"]
        CR["compute_risk_stats()"]
        BMP["build_market_performance()"]
    end

    subgraph "Output Contracts"
        PD["PortfolioDetail"]
        PMP["PortfolioMarketPerformance"]
        PRS["PortfolioRiskStats"]
    end

    PS -- "Load Orders" --> PPS
    KC -- "Fetch Prices" --> BMP
    PPS --> BMP
    BMP --> CR
    CR --> PRS
    BMP --> PMP
    PMP --> PD
```
Sources: [dojoagents/dashboard/services/portfolio_performance.py:19-23](), [dojoagents/dashboard/services/portfolio_performance.py:184-194](), [tests/dashboard/test_portfolio_performance.py:117-156]()

## Tool Schema and Contract Tests

Contract tests ensure that the metadata generated for the LLM matches the actual runtime behavior of the tools.

### Schema Hint Validation
`tests/test_tool_schema_hints.py` validates that `infer_schema_hint_from_model` correctly extracts table structures from Pydantic models [tests/test_tool_schema_hints.py:138-149]().
*   **Bilingual Expansion**: Verifies that tools returning `BilingualText` (e.g., `screen_market_stocks`) have their output expanded into `name_zh` and `name_en` fields for easier processing in `execute_code` [tests/test_tool_schema_hints.py:178-202]().
*   **Pandas Examples**: Ensures that the `pandas_example` provided in the tool hint correctly uses `dojo_tools.tool_print(res)` or `dojo_tools.tool_df(res)` based on the tool's return shape [tests/test_tool_schema_hints.py:29-40]().

### Guardrail Tests
Guardrail tests check the classification logic that prevents the agent from performing unsafe operations.
*   **Intent Classification**: Testing `classify_portfolio_task` to ensure the agent correctly identifies whether a request is "Analysis/Browse" (Read-only) or "Mutating/Build" (Write) [dojoagents/agent/harnesses/portfolio_task_intent.py:14-16]().
*   **Execution Blocking**: Verifying that the `PortfolioTaskHarness` blocks mutating tools like `portfolio_write_create` when the classified intent is read-only [dojoagents/agent/harnesses/portfolio.py:119-125]().

Sources: [dojoagents/agent/tool_schema_hints.py:49-64](), [dojoagents/agent/tool_schema_hints.py:187-199](), [dojoagents/agent/harnesses/portfolio.py:98-104]()

---

# Page: Frontend Test Patterns

# Frontend Test Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dojoagents/agent/session_manager.py](dojoagents/agent/session_manager.py)
- [dojoagents/agent/session_models.py](dojoagents/agent/session_models.py)
- [dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts](dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts)
- [dojoagents/dashboard/web/src/agent/agentServerSessions.ts](dojoagents/dashboard/web/src/agent/agentServerSessions.ts)
- [dojoagents/dashboard/web/src/agent/useAgentSessions.ts](dojoagents/dashboard/web/src/agent/useAgentSessions.ts)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentActivityTimeline.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentActivityTimeline.tsx)
- [dojoagents/dashboard/web/src/components/DojoAgent/AgentConversationCheckpoints.tsx](dojoagents/dashboard/web/src/components/DojoAgent/AgentConversationCheckpoints.tsx)
- [dojoagents/dashboard/web/src/mocks/interactiveMockData.ts](dojoagents/dashboard/web/src/mocks/interactiveMockData.ts)
- [dojoagents/dashboard/web/src/utils/agentActivityTimeline.test.ts](dojoagents/dashboard/web/src/utils/agentActivityTimeline.test.ts)
- [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts](dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts)
- [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.test.ts](dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.test.ts)
- [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.ts](dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.ts)
- [dojoagents/dashboard/web/src/utils/agentSessionSearch.test.ts](dojoagents/dashboard/web/src/utils/agentSessionSearch.test.ts)
- [dojoagents/dashboard/web/src/utils/agentSessionSearch.ts](dojoagents/dashboard/web/src/utils/agentSessionSearch.ts)
- [dojoagents/dashboard/web/src/utils/agentVizContent.test.ts](dojoagents/dashboard/web/src/utils/agentVizContent.test.ts)
- [dojoagents/dashboard/web/src/utils/agentVizContent.ts](dojoagents/dashboard/web/src/utils/agentVizContent.ts)
- [dojoagents/dashboard/web/tsconfig.app.json](dojoagents/dashboard/web/tsconfig.app.json)
- [tests/dashboard/routers/test_chat_sessions.py](tests/dashboard/routers/test_chat_sessions.py)
- [tests/test_dojo_agent_session_manager.py](tests/test_dojo_agent_session_manager.py)

</details>



This page details the testing infrastructure and patterns for the `alphadojo-web` frontend. The test suite is built on **Vitest** and focuses on unit testing TypeScript utilities, session synchronization logic, and timeline rendering transformations.

## 1. Session Synchronization and Integration

Testing the bridge between local state (IndexedDB/LocalStorage) and the FastAPI backend is critical for the "draft-and-persist" strategy. The `agentServerSessions.ts` utility handles the projection of server-side `AgentServerSessionSummary` and `AgentServerSessionMessage` objects into frontend `AgentSession` types.

### Implementation Details
The tests in `agentServerSessions.test.ts` verify:
*   **Deduplication**: `appendMissingServerSessions` ensures server-side sessions are merged into the local list without overwriting existing local metadata [dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts:40-73]().
*   **Message Projection**: `serverMessagesToAgentMessages` transforms flat message lists from the backend into grouped conversation turns suitable for the React UI [dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts:75-149]().
*   **Activity Reconstruction**: Rebuilding `activitySteps` (thoughts, tool calls, and results) from both SSE events and historical message objects [dojoagents/dashboard/web/src/agent/agentServerSessions.ts:58-83]().

### Session Data Flow
The following diagram illustrates how server-side entities are mapped to frontend entities during synchronization.

**Entity Mapping: Server to Frontend**
```mermaid
graph TD
    subgraph "Backend Space (Python)"
        A["DojoSessionSummary"] -->|GET /api/v1/chat/sessions| B["AgentServerSessionSummary"]
        C["SessionMessage"] -->|GET /api/v1/chat/sessions/{id}/messages| D["AgentServerSessionMessage"]
    end

    subgraph "Frontend Space (TypeScript)"
        B -->|serverSummaryToAgentSession| E["AgentSession"]
        D -->|serverMessagesToAgentMessages| F["AgentChatMessage"]
        G["AgentServerSessionTurn"] -->|serverTurnToActivitySteps| H["AgentActivityStep"]
    end

    E -->|IndexedDB| I["Local Store"]
    F -->|messages[]| E
    H -->|activitySteps[]| F
```
Sources: [dojoagents/dashboard/web/src/agent/agentServerSessions.ts:27-45](), [dojoagents/dashboard/web/src/agent/agentServerSessions.ts:58-83](), [dojoagents/agent/session_models.py:17-35]()

## 2. Activity Timeline Patterns

The activity timeline represents the internal "thought process" of the agent, including `think` blocks, `tool` executions, and `eval` hints.

### Key Testing Functions
*   **`resolveToolResult`**: Tests verify that tool results are correctly associated with their "running" counterparts using `callId` or tool names [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:170-212]().
*   **`appendTextDelta`**: Ensures that streaming text chunks are appended to the last `text` step or create a new one if the previous step was a tool/think block [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:64-78]().
*   **`finalizeThinkSteps`**: Validates that empty thoughts are stripped and completed thoughts are collapsed for the final UI state [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:134-142]().

**Timeline State Transition**
```mermaid
stateDiagram-v2
    [*] --> tool_start: "Agent calls Tool"
    tool_start --> tool_running: "appendToolStart()"
    tool_running --> tool_done: "resolveToolResult(ok=true)"
    tool_running --> tool_error: "resolveToolResult(ok=false)"
    
    [*] --> think_start: "Agent begins reasoning"
    think_start --> think_delta: "appendThinkDelta()"
    think_delta --> think_end: "appendThinkEnd()"
    
    tool_done --> text: "appendTextDelta()"
    tool_error --> text
    think_end --> text
```
Sources: [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:154-168](), [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:170-181](), [dojoagents/dashboard/web/src/utils/agentActivityTimeline.ts:84-107]()

## 3. Navigation and Search Utilities

### Conversation Checkpoints
The `AgentConversationCheckpoints` component provides a "minimap" for long chats. Tests in `agentConversationCheckpoints.test.ts` ensure:
*   Checkpoints are derived only from completed assistant replies [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.test.ts:9-33]().
*   Streaming messages are excluded from the checkpoint list [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.test.ts:35-56]().
*   Tick widths scale mathematically based on the distance from the user's focus point [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.test.ts:101-106]().

### Session Search
The search utility `agentSessionSearch.ts` is tested for:
*   **Case-insensitivity**: Matching "Market" with "market" [dojoagents/dashboard/web/src/utils/agentSessionSearch.test.ts:29-33]().
*   **Normalization**: Handling leading/trailing whitespace in queries [dojoagents/dashboard/web/src/utils/agentSessionSearch.test.ts:25-27]().

## 4. Mock Data Infrastructure

The codebase utilizes `interactiveMockData.ts` to provide stable fixtures for Vitest and Storybook. This includes:
*   Complex `AgentSession` objects with multi-turn histories.
*   Mocked `AgentVizBlock` payloads (tables, charts, and KPI cards) to test the visualization rendering pipeline [dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts:202-211]().

## 5. Summary of Test Coverage

| Utility / Logic | File | Key Patterns Tested |
| :--- | :--- | :--- |
| **Session Sync** | `agentServerSessions.test.ts` | Server-to-local merging, message projection. |
| **Timeline** | `agentActivityTimeline.test.ts` | Tool state transitions, delta appending. |
| **Checkpoints** | `agentConversationCheckpoints.test.ts` | Navigation derivation, UI scaling logic. |
| **Search** | `agentSessionSearch.test.ts` | Case-insensitive filtering. |

Sources: [dojoagents/dashboard/web/src/agent/agentServerSessions.test.ts:1-14](), [dojoagents/dashboard/web/src/utils/agentActivityTimeline.test.ts:1-10](), [dojoagents/dashboard/web/src/utils/agentConversationCheckpoints.test.ts:1-7](), [dojoagents/dashboard/web/src/utils/agentSessionSearch.test.ts:1-4]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [VERSION](VERSION)
- [docs/imgs/structure.png](docs/imgs/structure.png)
- [docs/site/en/reference/plugin-manifest.md](docs/site/en/reference/plugin-manifest.md)
- [docs/site/zh/reference/plugin-manifest.md](docs/site/zh/reference/plugin-manifest.md)
- [dojoagents/agent/canvas_protocol.py](dojoagents/agent/canvas_protocol.py)
- [dojoagents/agent/dashboard_tool_protocol.py](dojoagents/agent/dashboard_tool_protocol.py)
- [dojoagents/agent/execute_code_guardrails.py](dojoagents/agent/execute_code_guardrails.py)
- [dojoagents/agent/harness.py](dojoagents/agent/harness.py)
- [dojoagents/agent/harnesses/portfolio.py](dojoagents/agent/harnesses/portfolio.py)
- [dojoagents/agent/harnesses/portfolio_task_intent.py](dojoagents/agent/harnesses/portfolio_task_intent.py)
- [dojoagents/agent/loop.py](dojoagents/agent/loop.py)
- [dojoagents/agent/tool_result_artifacts.py](dojoagents/agent/tool_result_artifacts.py)
- [dojoagents/agent/tool_schema_hints.py](dojoagents/agent/tool_schema_hints.py)
- [dojoagents/dashboard/routers/market.py](dojoagents/dashboard/routers/market.py)
- [dojoagents/dashboard/routers/portfolio.py](dojoagents/dashboard/routers/portfolio.py)
- [dojoagents/dashboard/schemas/chat_sessions.py](dojoagents/dashboard/schemas/chat_sessions.py)
- [dojoagents/dashboard/schemas/domain_api.py](dojoagents/dashboard/schemas/domain_api.py)
- [dojoagents/dashboard/schemas/portfolio.py](dojoagents/dashboard/schemas/portfolio.py)
- [dojoagents/dashboard/services/dojo_data_gateway.py](dojoagents/dashboard/services/dojo_data_gateway.py)
- [dojoagents/dashboard/services/domain_api.py](dojoagents/dashboard/services/domain_api.py)
- [dojoagents/dashboard/services/financial_registry.py](dojoagents/dashboard/services/financial_registry.py)
- [dojoagents/dashboard/services/kline_store.py](dojoagents/dashboard/services/kline_store.py)
- [dojoagents/dashboard/services/stock_quote_filter.py](dojoagents/dashboard/services/stock_quote_filter.py)
- [dojoagents/dashboard/store_manager.py](dojoagents/dashboard/store_manager.py)
- [dojoagents/dashboard/tools/domain_tools.py](dojoagents/dashboard/tools/domain_tools.py)
- [dojoagents/dashboard/web/src/assets/images/logo-dark.svg](dojoagents/dashboard/web/src/assets/images/logo-dark.svg)
- [dojoagents/dashboard/web/src/i18n/messages/en.ts](dojoagents/dashboard/web/src/i18n/messages/en.ts)
- [dojoagents/dashboard/web/src/i18n/messages/zh.ts](dojoagents/dashboard/web/src/i18n/messages/zh.ts)
- [dojoagents/dashboard/web/src/utils/agentFolioSync.ts](dojoagents/dashboard/web/src/utils/agentFolioSync.ts)
- [dojoagents/plugins/registry.py](dojoagents/plugins/registry.py)
- [dojoagents/tools/af_unix_asyncio_compat.py](dojoagents/tools/af_unix_asyncio_compat.py)
- [dojoagents/tools/code_execution_tool.py](dojoagents/tools/code_execution_tool.py)
- [dojoagents/tools/dojo_sdk_tool.py](dojoagents/tools/dojo_sdk_tool.py)
- [dojoagents/tools/dojo_tools_stub.py](dojoagents/tools/dojo_tools_stub.py)
- [dojoagents/tools/web_searcher.py](dojoagents/tools/web_searcher.py)
- [tests/dashboard/stores/test_kline_working_set.py](tests/dashboard/stores/test_kline_working_set.py)
- [tests/dashboard/stores/test_store_contracts.py](tests/dashboard/stores/test_store_contracts.py)
- [tests/dashboard/test_dojo_data_gateway.py](tests/dashboard/test_dojo_data_gateway.py)
- [tests/dashboard/test_stock_screen_filters.py](tests/dashboard/test_stock_screen_filters.py)
- [tests/test_code_execution_ptc.py](tests/test_code_execution_ptc.py)
- [tests/test_config_multi_agent_plan.py](tests/test_config_multi_agent_plan.py)
- [tests/test_execute_code_guardrails.py](tests/test_execute_code_guardrails.py)
- [tests/test_tool_schema_hints.py](tests/test_tool_schema_hints.py)
- [tests/test_web_searcher.py](tests/test_web_searcher.py)

</details>



This page provides definitions for codebase-specific terminology, architectural patterns, and domain concepts used throughout the DojoAgents framework.

## Core Concepts

### Agent Loop
The **Agent Loop** is the central reasoning engine of DojoAgents. Unlike a simple request-response LLM wrapper, the loop manages multi-turn tool execution, planning, and self-correction. It orchestrates the flow between the LLM provider, tool execution, and the state management of a session.

*   **Implementation:** The primary entry point is `AgentLoop.run()`, which iteratively calls the LLM and executes tools until a final answer is produced or a limit is reached [dojoagents/agent/loop.py:1-25]().
*   **Context Management:** It uses `DojoStrandsModelBridge` to adapt LLM providers to a unified interface [dojoagents/agent/loop.py:147-152]().

### Tool Result Artifacts
Artifacts are persistent records of tool outputs that are too large to fit directly into the LLM's context window. Instead of passing a 50,000-character JSON string, the system saves the data to disk and passes a small "pointer" or "summary" to the LLM.

*   **Threshold:** Controlled by `ARTIFACT_PERSIST_THRESHOLD_CHARS` (default 5000) [dojoagents/agent/tool_result_artifacts.py:16-16]().
*   **Storage:** Managed by `ToolResultArtifactStore` [dojoagents/agent/tool_result_artifacts.py:9-12]().
*   **Retrieval:** Tools like `execute_code` can use `load_tool_result(call_id)` to bring these artifacts back into a Python sandbox for analysis [dojoagents/tools/dojo_tools_stub.py:148-149]().

### VIZ_DATA
A specific protocol for embedding visualization instructions within tool outputs. If a tool output contains the marker `=== VIZ_DATA ===`, the dashboard parses the subsequent JSON to render charts (K-lines, bar charts, donut charts) in the UI.

*   **Extraction:** Handled by `extract_viz_payload_from_content` [dojoagents/agent/tool_result_artifacts.py:165-170]().
*   **Protocol:** Defined in `DASHBOARD_VIZ_PROTOCOL` and used to drive `AgentVizPanel` components [dojoagents/dashboard/web/src/i18n/messages/zh.ts:201-225]().

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol. A standard for connecting AI agents to external data/tools. | `dojoagents/tools/mcp_tool.py` |
| **K-Line** | Candlestick chart data (Open, High, Low, Close, Volume). | `dojoagents/dashboard/services/kline_store.py` |
| **SSE** | Server-Sent Events. Used for streaming agent thoughts and tool results to the UI. | `dojoagents/dashboard/routers/chat.py` |
| **PE Band** | Price-to-Earnings valuation bands used for equity analysis. | `dojoagents/dashboard/services/dojo_core_pe.py` |
| **DojoMesh** | The internal name for the global market overview and heatmap data structure. | `dojoagents/dashboard/web/src/i18n/messages/zh.ts:38-40]()` |
| **DojoSphere** | The sector taxonomy visualization (L1/L2/L3 hierarchy). | `dojoagents/dashboard/web/src/i18n/messages/zh.ts:19-20]()` |
| **DojoCore** | The detailed equity analysis view for individual tickers. | `dojoagents/dashboard/web/src/i18n/messages/zh.ts:20-21]()` |

## System Data Flow

### Code Execution & RPC Bridge
When the agent calls `execute_code`, it spawns a Python subprocess. To allow this subprocess to call other tools (like `get_ticker_price_trends`), an RPC bridge is established over a Unix Domain Socket.

**Natural Language Space to Code Entity Space: Tool Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'Analyze Tesla's price trends'"]
    end

    subgraph "Code Entity Space"
        Loop["AgentLoop.run() [dojoagents/agent/loop.py]"]
        Exec["ToolExecutor.execute_one() [dojoagents/tools/executor.py]"]
        CodeTool["execute_code_tool [dojoagents/tools/code_execution_tool.py]"]
        RPC["AsyncCodeExecutionRPC [dojoagents/tools/code_execution_tool.py]"]
        Stub["dojo_tools_stub [dojoagents/tools/dojo_tools_stub.py]"]
    end

    UserMsg --> Loop
    Loop --> Exec
    Exec --> CodeTool
    CodeTool --> RPC
    RPC -.->|"Unix Socket"| Stub
    Stub -->|"dojo_tools.get_ticker_price_trends()"| RPC
```
Sources: `[dojoagents/agent/loop.py:1-100]()`, `[dojoagents/tools/code_execution_tool.py:182-205]()`, `[dojoagents/tools/dojo_tools_stub.py:125-145]()`

### Financial Domain Layer
The system uses a multi-layered approach to resolve financial data, moving from high-level "Bilingual" schemas to low-level data providers.

**Natural Language Space to Code Entity Space: Financial Data**
```mermaid
graph LR
    subgraph "User Intent"
        Q["'Show me top gainers in US Tech'"]
    end

    subgraph "Dashboard Service Layer"
        DA["domain_api.py [dojoagents/dashboard/services/domain_api.py]"]
        SM["sector_movers_ranking.py [dojoagents/dashboard/services/sector_movers_ranking.py]"]
        MS["market_stats.py [dojoagents/dashboard/services/market_stats.py]"]
    end

    subgraph "Data Provider Layer"
        DG["DojoDataGateway [dojoagents/dashboard/services/dojo_data_gateway.py]"]
        KS["KlineStore [dojoagents/dashboard/services/kline_store.py]"]
    end

    Q --> DA
    DA --> SM
    DA --> MS
    SM --> DG
    MS --> KS
```
Sources: `[dojoagents/dashboard/services/domain_api.py:1-50]()`, `[dojoagents/dashboard/services/market_stats.py:1-20]()`, `[dojoagents/dashboard/services/sector_movers_ranking.py:1-30]()`

## Domain Concepts

### Sector Taxonomy (L1/L2/L3)
DojoAgents categorizes the market into a three-level hierarchy.
1.  **Level 1 (L1):** Broad sectors (e.g., Technology, Financials).
2.  **Level 2 (L2):** Industry groups (e.g., Software & Services).
3.  **Level 3 (L3):** Specific industries (e.g., Application Software).

*   **Usage:** Tools like `get_sector_movers` and `filter_sector_constituents` rely on these IDs to filter stocks [dojoagents/agent/dashboard_tool_protocol.py:68-73]().

### Portfolio Diagnosis
A specialized workflow where the agent evaluates a user's holdings (often via multimodal image recognition) to identify risks like over-concentration or style drift.

*   **Logic:** Defined in the `portfolio_eval` harness [dojoagents/agent/harnesses/portfolio_eval.py]().
*   **Output:** Generates a `PortfolioAnalysisResponseV1` containing KPI rows and risk radar data [dojoagents/dashboard/schemas/domain_api.py:21-23]().

### Context Compression
To handle long conversations, the `ContextCompressor` monitors token usage. When a session exceeds a percentage of the model's limit, it triggers a "compression" turn to summarize previous history.

*   **Hook:** `TokenCompressionHook` [dojoagents/agent/hooks/token_compression.py]().
*   **Policy:** `TokenCompressionPolicy` [dojoagents/agent/token_policy.py]().
*   **Thresholds:** Displayed in the UI via `statusCompressionAt` [dojoagents/dashboard/web/src/i18n/messages/en.ts:118-119]().

Sources: `[dojoagents/agent/loop.py:33-37]()`, `[dojoagents/agent/tool_result_artifacts.py:1-25]()`, `[dojoagents/dashboard/services/domain_api.py:150-170]()`