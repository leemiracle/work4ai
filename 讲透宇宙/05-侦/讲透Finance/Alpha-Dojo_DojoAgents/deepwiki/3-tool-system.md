<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 3 Tool System · fetched 2026-11-12 -->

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

