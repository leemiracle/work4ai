<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 10 MCP Server and AI Integration · fetched 2026-11-12 -->

# MCP Server and AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/mcp/agent_rules.md](jesse/mcp/agent_rules.md)
- [jesse/mcp/manager.py](jesse/mcp/manager.py)
- [jesse/mcp/mcp_config.py](jesse/mcp/mcp_config.py)
- [jesse/mcp/resources/__init__.py](jesse/mcp/resources/__init__.py)
- [jesse/mcp/resources/backtest_management.md](jesse/mcp/resources/backtest_management.md)
- [jesse/mcp/resources/candle.md](jesse/mcp/resources/candle.md)
- [jesse/mcp/resources/indicator.md](jesse/mcp/resources/indicator.md)
- [jesse/mcp/resources/monte_carlo.md](jesse/mcp/resources/monte_carlo.md)
- [jesse/mcp/resources/strategy.md](jesse/mcp/resources/strategy.md)
- [jesse/mcp/resources/strategy_examples.md](jesse/mcp/resources/strategy_examples.md)
- [jesse/mcp/resources/utilities.md](jesse/mcp/resources/utilities.md)
- [jesse/mcp/server.py](jesse/mcp/server.py)
- [jesse/mcp/test.py](jesse/mcp/test.py)
- [jesse/mcp/tools/__init__.py](jesse/mcp/tools/__init__.py)
- [jesse/mcp/tools/backtest.py](jesse/mcp/tools/backtest.py)
- [jesse/mcp/tools/general.py](jesse/mcp/tools/general.py)
- [jesse/mcp/tools/indicator.py](jesse/mcp/tools/indicator.py)
- [jesse/mcp/tools/monte_carlo.py](jesse/mcp/tools/monte_carlo.py)
- [jesse/mcp/tools/optimization.py](jesse/mcp/tools/optimization.py)
- [jesse/mcp/tools/services/__init__.py](jesse/mcp/tools/services/__init__.py)
- [jesse/mcp/tools/services/backtest.py](jesse/mcp/tools/services/backtest.py)
- [jesse/mcp/tools/services/monte_carlo.py](jesse/mcp/tools/services/monte_carlo.py)
- [jesse/mcp/tools/services/optimization.py](jesse/mcp/tools/services/optimization.py)
- [jesse/mcp/tools/services/significance_test.py](jesse/mcp/tools/services/significance_test.py)
- [jesse/mcp/tools/significance_test.py](jesse/mcp/tools/significance_test.py)

</details>



The Model Context Protocol (MCP) server in Jesse acts as a bridge between the Jesse trading framework and AI agents (such as Cursor, Claude Desktop, or custom LLM implementations). It exposes Jesse's internal capabilities—strategy management, backtesting, data importing, and statistical analysis—as standardized tools and resources that an AI can consume to autonomously develop and validate trading strategies.

## Overview

Jesse's MCP implementation allows AI agents to operate as "deterministic strategy engineers." Instead of the agent simply writing code in a text editor, the MCP server provides a controlled environment where the agent can execute backtests, read real performance metrics, and iterate on strategy logic based on empirical data [jesse/mcp/agent_rules.md:1-22]().

The integration consists of three primary layers:
1.  **The MCP Server:** A `FastMCP` instance that handles the protocol lifecycle and communication [jesse/mcp/server.py:56-57]().
2.  **MCP Tools:** Functional endpoints that allow the AI to "do" things, such as `run_backtest` or `import_candles` [jesse/mcp/tools/backtest.py:143-162]().
3.  **MCP Resources:** Documentation and context providers that teach the AI about Jesse's API, strategy structure, and available indicators [jesse/mcp/resources/strategy.md:1-10]().

### AI Integration Architecture

The following diagram illustrates how the MCP server bridges the gap between the AI's natural language reasoning and the Jesse codebase entities.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (AI Agent)"
        A["'Run a backtest on BTC'" ]
        B["'Add an EMA cross filter'"]
        C["'Is this strategy robust?'"]
    end

    subgraph "MCP Bridge"
        A --> T1["run_backtest()"]
        B --> T2["edit_strategy()"]
        C --> T3["run_monte_carlo()"]
    end

    subgraph "Code Entity Space (Jesse Core)"
        T1 --> C1["jesse.modes.backtest_mode"]
        T2 --> C2["jesse.services.strategy_manager"]
        T3 --> C3["jesse.modes.monte_carlo_mode"]
        
        C1 --> D["PostgreSQL / Candle Table"]
        C2 --> E["strategies/MyStrategy/__init__.py"]
    end
```
Sources: [jesse/mcp/agent_rules.md:25-31](), [jesse/mcp/tools/__init__.py:54-80](), [jesse/mcp/server.py:58-64]()

## MCP Server Architecture

The MCP server is built using the `FastMCP` framework and runs as a standalone subprocess managed by Jesse's CLI [jesse/mcp/manager.py:40-53](). It communicates with the main Jesse application via a REST API and WebSockets, typically running on port `9002` by default [jesse/mcp/mcp_config.py:15-17]().

Key architectural components include:
*   **Lifecycle Management:** The `manager.py` module handles starting, monitoring, and gracefully terminating the server process [jesse/mcp/manager.py:5-15]().
*   **Configuration:** The server requires a `PASSWORD` from the `.env` file for secure communication with the Jesse API [jesse/mcp/manager.py:76-80]().
*   **Agent Rules:** A specialized set of instructions (`agent_rules.md`) that defines the boundaries for AI behavior, emphasizing the use of MCP tools over direct file manipulation [jesse/mcp/agent_rules.md:6-9]().

For details, see [MCP Server Architecture](#10.1).

## MCP Tools and Resources

The power of the AI integration lies in the extensive library of tools and resources exposed to the agent. These are categorized to cover the entire strategy development lifecycle.

### Tools Category
Tools are Python functions decorated with `@mcp.tool()` that the AI can invoke.
*   **Backtest Management:** Tools like `create_backtest_draft`, `run_backtest`, and `get_backtest_session` allow the AI to manage the full simulation workflow [jesse/mcp/tools/backtest.py:40-162]().
*   **Strategy CRUD:** Tools for reading, creating, and modifying strategy files within the `strategies/` directory [jesse/mcp/tools/strategy.py:1-20]().
*   **Data & Indicators:** Tools to `import_candles` and `list_indicators` to ensure the environment is prepared for testing [jesse/mcp/tools/candles.py:1-10](), [jesse/mcp/tools/indicator.py:1-15]().
*   **Validation:** Advanced tools for `run_significance_test` and `run_monte_carlo` to check for over-fitting and robustness [jesse/mcp/tools/significance_test.py:1-20](), [jesse/mcp/tools/monte_carlo.py:41-126]().

### Resources Category
Resources are URI-addressable snippets (e.g., `jesse://strategy`) that provide the AI with technical documentation and examples [jesse/mcp/agent_rules.md:47-64]().

**System Component Interaction**
```mermaid
graph LR
    subgraph "AI Client (e.g. Cursor)"
        direction TB
        UI["User Prompt"]
        Agent["AI Agent"]
    end

    subgraph "jesse.mcp.server"
        direction TB
        FMCP["FastMCP Instance"]
        RegT["register_tools()"]
        RegR["register_resources()"]
    end

    subgraph "Jesse Services"
        direction TB
        API["jesse.services.web"]
        Strat["jesse.services.strategy"]
        DB["Database Models"]
    end

    Agent <-->|"JSON-RPC (HTTP)"| FMCP
    FMCP --> RegT
    FMCP --> RegR
    RegT --> API
    RegT --> Strat
    API --> DB
```
Sources: [jesse/mcp/server.py:55-64](), [jesse/mcp/tools/services/backtest.py:1-25](), [jesse/mcp/mcp_config.py:48-55]()

For details, see [MCP Tools and Resources](#10.2).

## Dashboard Integration

Every session created by the MCP server (Backtest, Monte Carlo, etc.) is assigned a unique UUID and is viewable in the Jesse Web Dashboard. The MCP server provides the AI with clickable URLs formatted as `http://127.0.0.1:9000/#/backtest/<session_id>` so the user can inspect visual charts and equity curves that are too complex for text-based AI responses [jesse/mcp/mcp_config.py:30-55]().

Sources: [jesse/mcp/mcp_config.py:23-27](), [jesse/mcp/agent_rules.md:132-135]()

---

