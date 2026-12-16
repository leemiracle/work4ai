<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 8 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/images/context7add_to_cursor.png](doc/images/context7add_to_cursor.png)
- [doc/images/github_add_cursor.png](doc/images/github_add_cursor.png)
- [doc/tqsdk_cursor.rst](doc/tqsdk_cursor.rst)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/risk_manager.py](tqsdk/risk_manager.py)
- [tqsdk/risk_rule.py](tqsdk/risk_rule.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)

</details>



This page documents TqSdk's advanced capabilities that extend beyond basic trading functionality. These features include professional data management tools, risk control systems, algorithmic trading utilities, and specialized development integrations.

For basic trading operations, see [Core API](#2). For backtesting capabilities, see [Backtesting and Simulation](#6). For user interface basics, see [User Interfaces](#7).

## Data Management Systems

TqSdk provides sophisticated data management capabilities through two primary systems: `DataDownloader` for historical data acquisition and `DataSeries` for efficient local caching.

### DataDownloader Architecture

```mermaid
graph TB
    subgraph "Professional Data Access"
        AuthCheck["TqAuth Feature Check<br/>_has_feature('tq_dl')"]
        DataDownloader["DataDownloader<br/>Historical Data Export"]
        SymbolList["Symbol List<br/>Multi-Contract Support"]
    end
    
    subgraph "Data Processing Pipeline"
        ChartAPI["Chart API<br/>set_chart Requests"]
        DataAlignment["Time Alignment<br/>Multi-Contract Sync"]
        DividendAdj["Dividend Adjustment<br/>Stock/Fund Support"]
        OutputWriter["CSV Writer<br/>StreamWriter Support"]
    end
    
    subgraph "Data Sources"
        TickData["Tick Data<br/>dur_sec = 0"]
        KlineData["Kline Data<br/>Any Duration"]
        DeadIns["Dead Instruments<br/>DEAD_INS Cache"]
    end
    
    AuthCheck --> DataDownloader
    DataDownloader --> ChartAPI
    DataDownloader --> SymbolList
    ChartAPI --> DataAlignment
    DataAlignment --> DividendAdj
    DividendAdj --> OutputWriter
    
    TickData --> DataAlignment
    KlineData --> DataAlignment
    DeadIns --> DataDownloader
```

**DataDownloader Professional Features**

Sources: [tqsdk/tools/downloader.py:32-46](), [tqsdk/tools/downloader.py:104-107]()

The `DataDownloader` class provides professional-grade historical data export capabilities:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Authentication** | Requires professional subscription | `_has_feature("tq_dl")` check |
| **Multi-Contract** | Time-aligned data export | First contract sets timing reference |
| **Dividend Adjustment** | Stock/fund price corrections | Forward/backward adjustment support |
| **Flexible Output** | CSV files or `StreamWriter` | Configurable write modes ("w"/"a") |

For details, see [Data Downloading](#8.1).

### DataSeries Caching System

Sources: [tqsdk/data_series.py:21-43](), [tqsdk/data_series.py:77-102]()

The `DataSeries` class implements efficient local data caching to minimize network overhead:

- **File Format**: Binary storage using `numpy.dtype` structures [tqsdk/data_series.py:126-127]().
- **Range Tracking**: Manages data via `rangeset_id` and `rangeset_dt` to identify missing segments [tqsdk/data_series.py:82-93]().
- **Concurrency**: Uses `FileLock` to coordinate multi-process access to the same cache files [tqsdk/data_series.py:79-80]().
- **Memory Efficiency**: Employs `numpy.memmap` for fast access to large datasets without loading everything into RAM [tqsdk/data_series.py:127-133]().

## Risk Management

TqSdk includes a extensible risk management framework to prevent unauthorized or erroneous trading activity.

### Risk Control Architecture

```mermaid
graph TD
    subgraph "Risk Framework Entities"
        TqApi["TqApi<br/>Main Interface"]
        TqRiskManager["TqRiskManager<br/>Rule Coordinator"]
        TqRiskRule["TqRiskRule<br/>Base Class"]
    end

    subgraph "Concrete Rules"
        OpenCounts["TqRuleOpenCountsLimit<br/>Daily Trade Count"]
        OpenVolumes["TqRuleOpenVolumesLimit<br/>Daily Volume Limit"]
    end

    subgraph "Check Hooks"
        InsertOrder["_could_insert_order()"]
        CancelOrder["_could_cancel_order()"]
        OnSettle["_on_settle()"]
    end

    TqApi -- "add_risk_rule()" --> TqRiskManager
    TqRiskManager -- "contains" --> TqRiskRule
    TqRiskRule <|-- OpenCounts
    TqRiskRule <|-- OpenVolumes

    TqApi -- "Calls before send" --> InsertOrder
    InsertOrder -- "Raises" --> TqRiskRuleError["TqRiskRuleError"]
```

**Risk Management Implementation**

Sources: [tqsdk/risk_rule.py:16-26](), [tqsdk/risk_manager.py:11-16](), [tqsdk/risk_manager.py:36-42]()

- **Rule Enforcement**: The `TqRiskManager` intercepts order requests and iterates through registered `TqRiskRule` instances [tqsdk/risk_manager.py:38-41]().
- **Daily Resets**: The system tracks trading day boundaries and triggers `_on_settle()` to reset daily counters [tqsdk/risk_manager.py:22-26]().
- **Custom Rules**: Developers can inherit from `TqRiskRule` to implement proprietary logic [tqsdk/risk_rule.py:27-32]().

For details, see [Risk Management](#8.2).

## Algorithmic Trading Utilities

TqSdk provides algorithm generation tools for time-weighted (TWAP) and volume-weighted (VWAP) execution.

### Algorithm Table Generation

Sources: [tqsdk/algorithm/time_table_generater.py:21-48](), [tqsdk/algorithm/time_table_generater.py:145-178]()

The algorithm generators produce a `TqTimeTable` (a specialized `pandas.DataFrame`) that defines execution steps:

| Algorithm | Logic | Key Parameters |
|-----------|-------|----------------|
| **TWAP** | Distributes orders randomly over time to achieve a time-weighted average price | `duration`, `min_volume_each_step`, `max_volume_each_step` |
| **VWAP** | Analyzes 10-day historical volume patterns to align execution with market liquidity | `duration`, `symbol`, `target_pos` |

- **Execution**: Generated tables are typically passed to `TargetPosScheduler` for automated execution [tqsdk/algorithm/time_table_generater.py:61-63]().
- **Randomization**: TWAP uses `_gen_random_list` to prevent predictable order patterns [tqsdk/algorithm/time_table_generater.py:118-126]().

## AI and Development Integrations

Modern quantitative development in TqSdk is supported by specialized AI tool integrations, particularly for the Cursor editor.

Sources: [doc/tqsdk_cursor.rst:7-35](), [doc/tqsdk_cursor.rst:78-108]()

- **Cursor Integration**: Guidance on using AI-powered editors to understand `TqApi` and `TqAccount` concepts [doc/tqsdk_cursor.rst:25-27]().
- **Source Context**: Recommends adding the `tqsdk` source code to the editor workspace to allow AI models to "read" the implementation details [doc/tqsdk_cursor.rst:81-101]().
- **Context7**: Integration with MCP (Model Context Protocol) tools to provide authoritative documentation context to LLMs [doc/tqsdk_cursor.rst:177-183]().

## System Utilities

### Logging and Monitoring

Sources: [tqsdk/log.py:10-17](), [tqsdk/log.py:46-59]()

The logging system provides automatic maintenance:
- **File Organization**: Log files are stored in `~/.tqsdk/logs` with timestamps and PIDs [tqsdk/log.py:10-17]().
- **Retention Policy**: Controlled by `TQ_SAVE_LOG_DAYS` (default 30 days) [tqsdk/log.py:50-53]().
- **Disk Safety**: Automatically clears logs if disk space falls below 3GB, ensuring the system remains operational [tqsdk/log.py:56-57]().

### Calendar and Time Management

Sources: [tqsdk/backtest.py:77-94](), [tqsdk/algorithm/time_table_generater.py:14-16]()

Advanced time utilities manage complex trading calendars:
- **Trading Day Logic**: Functions like `_get_trading_day_start_time` and `_get_trading_day_end_time` handle market session boundaries [tqsdk/backtest.py:80-88]().
- **Backtest Clock**: `TqBacktest` manages its own internal `_current_dt` to simulate time progression [tqsdk/backtest.py:91]().

For details, see [Calendar and Utilities](#8.3).

---

