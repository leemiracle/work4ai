<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 11 Agent Evaluation · fetched 2026-11-28 -->

# Agent Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/gdpval.md](docs/en/benchmarks/gdpval.md)
- [docs/en/benchmarks/mcp_atlas.md](docs/en/benchmarks/mcp_atlas.md)
- [docs/en/get_started/supported_dataset/agent.md](docs/en/get_started/supported_dataset/agent.md)
- [docs/en/user_guides/agent/index.md](docs/en/user_guides/agent/index.md)
- [docs/en/user_guides/agent/native.md](docs/en/user_guides/agent/native.md)
- [docs/zh/benchmarks/gdpval.md](docs/zh/benchmarks/gdpval.md)
- [docs/zh/benchmarks/mcp_atlas.md](docs/zh/benchmarks/mcp_atlas.md)
- [docs/zh/get_started/supported_dataset/agent.md](docs/zh/get_started/supported_dataset/agent.md)
- [docs/zh/user_guides/agent/index.md](docs/zh/user_guides/agent/index.md)
- [docs/zh/user_guides/agent/native.md](docs/zh/user_guides/agent/native.md)
- [evalscope/agent/runner.py](evalscope/agent/runner.py)
- [evalscope/api/agent/__init__.py](evalscope/api/agent/__init__.py)
- [evalscope/api/agent/runner.py](evalscope/api/agent/runner.py)
- [evalscope/api/agent/types.py](evalscope/api/agent/types.py)
- [evalscope/benchmarks/_meta/gdpval.json](evalscope/benchmarks/_meta/gdpval.json)
- [evalscope/benchmarks/_meta/mcp_atlas.json](evalscope/benchmarks/_meta/mcp_atlas.json)
- [evalscope/benchmarks/gdpval/gdpval_adapter.py](evalscope/benchmarks/gdpval/gdpval_adapter.py)
- [evalscope/benchmarks/mcp_atlas/metadata.py](evalscope/benchmarks/mcp_atlas/metadata.py)
- [pyproject.toml](pyproject.toml)
- [tests/api/test_gdpval_benchmark.py](tests/api/test_gdpval_benchmark.py)
- [tests/benchmark/test_agent.py](tests/benchmark/test_agent.py)

</details>



EvalScope provides a robust framework for evaluating AI agents across a spectrum of complexity, from simple tool-calling models to autonomous software engineering agents. The system supports multiple execution modes, integration with the Model Context Protocol (MCP), and a wide array of industry-standard agent benchmarks.

## Evaluation Modes

EvalScope categorizes agent evaluation into two primary operational modes based on how the agent loop is managed. Both modes are configured via `TaskConfig.agent_config` [evalscope/config.py:104-105]().

### Native AgentLoop Mode
In this mode, EvalScope orchestrates the multi-turn interaction loop. It transforms standard benchmarks (e.g., GSM8K, GAIA) into agentic tasks by allowing the model to use tools like `python_exec` or `bash` to solve problems. The framework handles the **Generate → Parse → Execute → Observe** cycle [evalscope/agent/runner.py:1-6]().

Key features include:
*   **Strategy Configuration**: Support for `function_calling`, `react`, and specialized protocols like `swe_bench_backticks` [docs/en/user_guides/agent/native.md:61-69]().
*   **Sandbox Environments**: Tools can be executed in `local` or `docker` environments to ensure isolation [evalscope/agent/runner.py:74-82]().
*   **Tool Registration**: Built-in tools for shell execution and Python, with automatic `submit` tool injection [evalscope/agent/runner.py:69-77]().

For details, see [Native AgentLoop Mode](#11.1).

### External Agent Bridge Mode
This mode is designed for evaluating off-the-shelf agent CLIs (e.g., Claude Code, Codex, OpenCode) that manage their own internal loops. EvalScope acts as a protocol translation bridge, translating requests (e.g., Anthropic Messages or Gemini generateContent) into OpenAI-compatible Chat Completions for the backend model [docs/en/user_guides/agent/bridge.md:3-3]().

Key features include:
*   **Protocol Translation**: Supports Anthropic Messages, OpenAI Responses, and Gemini protocols [docs/en/user_guides/agent/bridge.md:47-54]().
*   **AgentTrace Recording**: Captures external interactions for replay in the Web UI [docs/en/user_guides/agent/bridge.md:3-3]().
*   **Pre-built Dockerfiles**: Provided for major agent CLIs to simplify setup [docs/en/user_guides/agent/bridge.md:114-116]().

For details, see [External Agent Bridge Mode](#11.2).

## MCP Tool Integration

EvalScope supports the **Model Context Protocol (MCP)**, allowing models to access a vast ecosystem of third-party tools without custom implementation. By configuring `mcp_servers` within `NativeAgentConfig`, models can interact with local processes or remote endpoints [evalscope/agent/runner.py:112-125]().

**Supported MCP Transports:**
| Config Class | Description |
| :--- | :--- |
| `MCPServerConfigStdio` | Spawns a local MCP server process via command line [evalscope/api/agent/mcp.py:12-12](). |
| `MCPServerConfigHTTP` | Connects to remote Streamable HTTP endpoints [evalscope/api/agent/mcp.py:13-13](). |
| `MCPServerConfigSSE` | Connects to legacy Server-Sent Events (SSE) endpoints [evalscope/api/agent/mcp.py:14-14](). |

**Sources:** [evalscope/agent/runner.py:112-125](), [docs/en/user_guides/agent/native.md:140-149](), [evalscope/api/agent/mcp.py:12-14]()

## Agent Benchmark Catalog

EvalScope includes a comprehensive suite of benchmarks specifically designed for agentic capabilities, ranging from general reasoning to complex software engineering.

| Benchmark | Category | Description |
| :--- | :--- | :--- |
| `gaia` | Reasoning/Multi-turn | Requires tool use (search, fetch) for real-world questions [docs/en/get_started/supported_dataset/agent.md:12-12](). |
| `swe_bench_verified_agentic` | Coding/Agentic | Autonomous software engineering tasks with internal loop [docs/en/get_started/supported_dataset/agent.md:25-25](). |
| `gdpval` | Professional Work | Evaluates production of economically valuable deliverables [evalscope/benchmarks/gdpval/gdpval_adapter.py:56-65](). |
| `tau_bench` | Function Calling | Evaluates tool-use reasoning in realistic scenarios [docs/en/get_started/supported_dataset/agent.md:29-29](). |

**Sources:** [docs/en/get_started/supported_dataset/agent.md:7-33](), [evalscope/benchmarks/gdpval/gdpval_adapter.py:53-92]()

## System Data Flow

The following diagrams illustrate the internal architecture and data flow for both Native and External modes.

### Native Agent Loop Architecture
This diagram maps the model's interaction loop to the core Python classes and execution components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset Sample Input"]
        B["Model Thought / Reasoning"]
        C["Observation (Tool Output)"]
    end

    subgraph "Code Entity Space"
        D["TaskConfig"]
        E["NativeAgentConfig"]
        F["run_agent_loop"]
        G["get_strategy"]
        H["resolve_tools"]
        I["AgentEnvironment"]
        J["MCPServerConfig"]
    end

    A --> D
    D --> E
    E --> F
    F --> G
    F -- "Uses" --> H
    H -- "Executes in" --> I
    E -- "Configures" --> J
    J -- "Adds Tools to" --> F
    G -- "Parses" --> B
    H -- "Returns" --> C
    C -- "Fed to" --> F
    F -- "Produces" --> Final["AgentLoopResult"]
```
**Sources:** [evalscope/agent/runner.py:38-130](), [evalscope/api/agent/runner.py:34-111](), [evalscope/api/agent/__init__.py:8-22]()

### External Agent Bridge Data Flow
This diagram shows how the `ModelProxyServer` acts as a protocol translator between an external CLI and EvalScope models.

```mermaid
graph LR
    subgraph "External CLI Space"
        CLI["Agent CLI (e.g. Claude Code)"]
        REQ["Protocol Request (Anthropic/Gemini)"]
    end

    subgraph "Bridge Space"
        MPS["ModelProxyServer"]
        TS["TrialSession"]
        BTR["BridgeTraceRecorder"]
    end

    subgraph "EvalScope Model Space"
        M["Model.generate_async"]
        MO["ModelOutput"]
    end

    CLI -- "HTTP" --> REQ
    REQ -- "Captured by" --> MPS
    MPS -- "Keyed by Token" --> TS
    TS -- "Translate & Call" --> M
    M -- "Return" --> MO
    MO -- "Record" --> BTR
    MO -- "Translate & Respond" --> CLI
```
**Sources:** [evalscope/agent/external/bridge/server.py:104-168](), [evalscope/agent/external/adapter.py:125-135](), [evalscope/agent/external/bridge/__init__.py:1-8]()

## Visualization and Replay

When Agent Evaluation is enabled, EvalScope records an `AgentTrace` [evalscope/api/agent/types.py:12-12](). These traces can be visualized via the Web UI:
1. Start the service: `evalscope service --outputs ./outputs` [docs/zh/user_guides/agent/index.md:18-18]().
2. Navigate to the "Prediction" tab in the dashboard.
3. Replay step-by-step: model replies, tool calls, sandbox commands, and system observations [docs/zh/user_guides/agent/index.md:22-27]().

**Sources:** [docs/zh/user_guides/agent/index.md:14-29](), [evalscope/api/agent/types.py:12-12]()

---

