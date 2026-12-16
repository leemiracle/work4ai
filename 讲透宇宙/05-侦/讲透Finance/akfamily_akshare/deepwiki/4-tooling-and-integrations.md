<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · page 4 Tooling and Integrations · fetched 2026-11-12 -->

# Tooling and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_templates/ak-navbar.html](docs/_templates/ak-navbar.html)
- [docs/aktools.md](docs/aktools.md)
- [docs/backtest.md](docs/backtest.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/search.md](docs/search.md)
- [docs/trade.md](docs/trade.md)
- [docs/uv.md](docs/uv.md)
- [llms.txt](llms.txt)

</details>



This page provides a high-level overview of AKShare's companion tools and third-party integrations, bridging the core Python library with language-agnostic HTTP clients, AI assistants, quantitative backtesting frameworks, and live trading services. 

AKShare is primarily designed as a Python library (`import akshare as ak`) [llms.txt:67-71](). However, companion ecosystem tools such as **AKTools** and **AKQuant** extend its utility to web services, language models, and high-performance execution engines [llms.txt:14-17](), [docs/backtest.md:14-17]().

---

## 4.1. AKTools HTTP API and MCP Server

The companion project **AKTools** (`https://github.com/akfamily/aktools`) acts as an HTTP API wrapper and a Model Context Protocol (MCP) server [llms.txt:14-17](), [docs/aktools.md:1-5](), [docs/mcp.md:1-3](). It allows non-Python applications (such as Node.js, Java, or Go services) to query AKShare data via standard REST endpoints (`/api/public/<interface_name>`), and enables AI assistants (like Claude Code, Claude Desktop, and Cursor) to retrieve market data using natural language without writing custom wrapper scripts [llms.txt:14-17](), [docs/aktools.md:40](), [docs/mcp.md:1-3]().

The MCP server exposes three generic, read-only tools to AI clients:
- `search_interfaces(keyword)`: Ranked search across interface names and metadata [llms.txt:50-51](), [docs/mcp.md:126]().
- `describe_interface(name)`: Returns parameters, defaults, description, output columns, and examples [llms.txt:52-53](), [docs/mcp.md:127]().
- `get_data(name, params, max_rows, offset)`: Executes the target interface and returns structured rows [llms.txt:54-57](), [docs/mcp.md:128]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL[""AI Assistant / Natural Language Query""
            AI_PROMPT["\"Get daily stock quotes for 600000\""]
        ]
    end

    subgraph "MCPProtocolSpace"
        MCP[""Model Context Protocol Server""
            TOOL_SEARCH["\"search_interfaces(keyword)\""]
            TOOL_DESC["\"describe_interface(name)\""]
            TOOL_DATA["\"get_data(name, params)\""]
        ]
    end

    subgraph "CodeEntitySpace"
        CODE[""AKTools & AKShare Core""
            MOD_AKTOOLS["\"aktools.mcp\""]
            MOD_REGISTRY["\"akshare/registry.py\""]
            FUNC_EXEC["\"ak.stock_zh_a_daily()\""]
        ]
    end

    NL -->|Prompt| MCP
    AI_PROMPT --> TOOL_SEARCH
    TOOL_SEARCH --> TOOL_DESC
    TOOL_DESC --> TOOL_DATA
    
    TOOL_SEARCH --> MOD_AKTOOLS
    TOOL_DESC --> MOD_REGISTRY
    TOOL_DATA --> FUNC_EXEC
```
**Diagram: Natural Language to Code Mapping for MCP Server**

Sources: [llms.txt:14-17](), [docs/aktools.md:1-5](), [docs/mcp.md:1-3]()

For detailed deployment instructions, server configuration, environment variables (`AKTOOLS_PROXY`, `AKTOOLS_TIMEOUT`), and MCP client setups, see [AKTools HTTP API and MCP Server](#4.1).

---

## 4.2. Quantitative Analysis Integration

AKShare integrates seamlessly with popular quantitative research, strategy backtesting, and high-performance execution frameworks. Users can feed standardized `pandas.DataFrame` outputs directly into backtesting engines like **PyBroker**, **Backtrader**, and the Rust-powered **AKQuant** engine [docs/backtest.md:14-17](), [docs/backtest.md:148-151]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        STRAT_IDEA[""Quantitative Strategy Idea""
            IDEA["\"Moving Average Crossover / ML Strategy\""]
        ]
    end

    subgraph "BacktestingFrameworks"
        FW[""Backtesting & Execution""
            PYBROKER["\"pybroker.ext.data.AKShare\""]
            BACKTRADER["\"backtrader Feed API\""]
            AKQUANT["\"akquant.run_backtest()\""]
        ]
    end

    subgraph "CodeEntitySpace"
        API[""AKShare Data Functions""
            FUNC_DAILY["\"ak.stock_zh_a_daily()\""]
            FUNC_HIST["\"ak.stock_zh_a_hist()\""]
        ]
    end

    STRAT_IDEA --> IDEA
    IDEA --> PYBROKER
    IDEA --> BACKTRADER
    IDEA --> AKQUANT
    
    PYBROKER --> FUNC_DAILY
    BACKTRADER --> FUNC_HIST
    AKQUANT --> FUNC_DAILY
```
**Diagram: Quantitative Framework Integration**

Sources: [docs/backtest.md:14-17](), [docs/backtest.md:148-151]()

For complete code examples using PyBroker, Backtrader, and AKQuant configuration patterns, see [Quantitative Analysis Integration](#4.2).

---

## 4.3. Live Trading Services

To transition quantitative models from historical backtesting to live production, AKShare ecosystem partners provide professional securities and futures live trading services [docs/trade.md:1-4](). These services cover broker API connectivity for stocks, ETFs, options, margin trading (`两融`), and multi-asset hedging strategies [docs/trade.md:8-15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        USER_GOAL[""Live Trading Deployment""
            GOAL_STOCK["\"Stock / ETF / Options API Trading\""]
            GOAL_FUT["\"Futures Quantitative Execution\""]
        ]
    end

    subgraph "ServicePartners"
        BROKER_STOCK["\"Listed Securities Quant Team\""]
        BROKER_FUT["\"AA-Class Futures Quant Team\""]
    end

    subgraph "CodeEntitySpace"
        INFRA["\"Execution & Infrastructure\"
            QMT["\"QMT / PTRADE Platforms\""]
            HOSTING["\"Low-Latency Colocation & Hosting\""]
            DB["\"AKShare Historical & Realtime Data\""]
        ]
    end

    USER_GOAL --> GOAL_STOCK
    USER_GOAL --> GOAL_FUT
    
    GOAL_STOCK --> BROKER_STOCK
    GOAL_FUT --> BROKER_FUT
    
    BROKER_STOCK --> QMT
    BROKER_STOCK --> HOSTING
    BROKER_FUT --> QMT
    BROKER_FUT --> HOSTING
    
    QMT --> DB
```
**Diagram: Live Trading and Broker Integration**

Sources: [docs/trade.md:1-15](), [docs/trade.md:67-71]()

For details on broker API channels, co-location setups, and specialized execution tooling, see [Live Trading Services](#4.3).

---

