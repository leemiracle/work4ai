<!-- source: DeepWiki mcp.deepwiki.com · repo yutiansut/QUANTAXIS · page 2 Core Framework · fetched 2026-11-12 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAFactor/__init__.py](QUANTAXIS/QAFactor/__init__.py)
- [QUANTAXIS/QAFetch/Fetcher.py](QUANTAXIS/QAFetch/Fetcher.py)
- [QUANTAXIS/QAFetch/QATdx_adv.py](QUANTAXIS/QAFetch/QATdx_adv.py)
- [QUANTAXIS/QAMarket/QAOrder.py](QUANTAXIS/QAMarket/QAOrder.py)
- [QUANTAXIS/QAMarket/__init__.py](QUANTAXIS/QAMarket/__init__.py)
- [QUANTAXIS/QASU/user.py](QUANTAXIS/QASU/user.py)
- [QUANTAXIS/QAUtil/QABar.py](QUANTAXIS/QAUtil/QABar.py)
- [QUANTAXIS/QAUtil/QACfg.py](QUANTAXIS/QAUtil/QACfg.py)
- [QUANTAXIS/QAUtil/QACode.py](QUANTAXIS/QAUtil/QACode.py)
- [QUANTAXIS/QAUtil/QACsv.py](QUANTAXIS/QAUtil/QACsv.py)
- [QUANTAXIS/QAUtil/QADate.py](QUANTAXIS/QAUtil/QADate.py)
- [QUANTAXIS/QAUtil/QADate_trade.py](QUANTAXIS/QAUtil/QADate_trade.py)
- [QUANTAXIS/QAUtil/QALogs.py](QUANTAXIS/QAUtil/QALogs.py)
- [QUANTAXIS/QAUtil/QAMongo.py](QUANTAXIS/QAUtil/QAMongo.py)
- [QUANTAXIS/QAUtil/QAParameter.py](QUANTAXIS/QAUtil/QAParameter.py)
- [QUANTAXIS/QAUtil/QASetting.py](QUANTAXIS/QAUtil/QASetting.py)
- [QUANTAXIS/QAUtil/QASql.py](QUANTAXIS/QAUtil/QASql.py)
- [QUANTAXIS/QAUtil/__init__.py](QUANTAXIS/QAUtil/__init__.py)

</details>



The Core Framework of QUANTAXIS provides the foundation for quantitative financial analysis, backtesting, and trading. It consists of essential data structures, utilities, and parameter definitions that enable the rest of the system to function cohesively. This layer manages resource connections (MongoDB, Redis), time-series alignment, and market metadata.

For details on low-level date handling and data normalization, see [Utility Functions](#2.1). For documentation on market constants and contract metadata, see [Parameter System](#2.2).

## Architecture Overview

The QUANTAXIS Core Framework is designed with modularity and extensibility in mind. It provides common building blocks that other system components leverage to implement specific functionality.

### System Mapping: Logic to Code Entities

The following diagram bridges high-level framework concepts to their specific implementation classes and files.

**Framework Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Config["System Configuration"]
        Params["Market Parameters"]
        Utils["Utility Layer"]
        Resource["Resource Management"]
    end

    subgraph "Code Entity Space"
        QASETTING["QASETTING (QA_Setting)"]
        MARKET_PRESET["MARKET_PRESET"]
        QAParameter["QAParameter Constants"]
        QA_util_log["QA_util_log_info"]
        QA_Fetcher["QA_Fetcher"]
    end

    Config --- QASETTING
    Params --- MARKET_PRESET
    Params --- QAParameter
    Utils --- QA_util_log
    Resource --- QA_Fetcher
    
    style QASETTING stroke-dasharray: 5 5
    style MARKET_PRESET stroke-dasharray: 5 5
```
Sources: [QUANTAXIS/QAUtil/QASetting.py:48-210](), [QUANTAXIS/QAUtil/QAParameter.py:31-246](), [QUANTAXIS/QAFetch/Fetcher.py:61-73]()

## Configuration and Resource Management

The framework centralizes configuration through a singleton pattern, ensuring consistent access to database URIs and market server IP lists.

### Global Settings (`QASETTING`)
The `QA_Setting` class manages the lifecycle of system configurations, reading from `config.ini` in the user's local path [QUANTAXIS/QAUtil/QASetting.py:42-45](). It handles:
- **Database URIs**: Retrieves MongoDB connection strings with fallbacks to environment variables [QUANTAXIS/QAUtil/QASetting.py:40-41]().
- **IP Connection Pools**: Manages lists for stock, future, and info servers (e.g., `stock_ip_list`) [QUANTAXIS/QAUtil/QASetting.py:117-120]().
- **Persistence**: Supports saving and loading settings from both local files and a MongoDB `usersetting` collection [QUANTAXIS/QAUtil/QASetting.py:101-107]().

### Data Gateway (`QA_Fetcher`)
The `QA_Fetcher` serves as the unified entry point for data retrieval [QUANTAXIS/QAFetch/Fetcher.py:61](). It abstracts the complexity of choosing between local MongoDB storage and remote TDX servers via `DATASOURCE.AUTO` [QUANTAXIS/QAFetch/Fetcher.py:125-138]().

**Resource Connection Flow**
```mermaid
flowchart LR
    subgraph "Initialization"
        Init["QA_Setting.__init__"] --> Load["get_config (config.ini)"]
    end
    
    subgraph "Resource Access"
        Load --> Mongo["QA_util_sql_mongo_setting"]
        Load --> IPPool["stock_ip_list"]
    end
    
    subgraph "Execution"
        Mongo --> DATABASE["DATABASE (Global)"]
        IPPool --> TdxExec["QA_Tdx_Executor"]
    end
```
Sources: [QUANTAXIS/QAUtil/QASetting.py:59-77](), [QUANTAXIS/QAUtil/QASql.py:31-56](), [QUANTAXIS/QAFetch/QATdx_adv.py:49-60]()

## Foundational Utilities

The framework provides a robust utility layer (`QAUtil`) used across all sub-systems.

### Date and Time Handling
Financial time-series require strict alignment with trading calendars.
- **Trading Calendar**: Uses `trade_date_sse` to validate trading days [QUANTAXIS/QAUtil/QADate_trade.py:34-37]().
- **Index Generation**: Functions like `QA_util_make_min_index` create standardized pandas `DatetimeIndex` objects for stocks and futures, accounting for market-specific breaks (e.g., lunch breaks) [QUANTAXIS/QAUtil/QABar.py:75-106]().
- **Time Transformations**: Includes high-performance converters for timestamps and TDX-specific time formats [QUANTAXIS/QAUtil/QADate.py:231-261]().

### Logging and Monitoring
The framework wraps standard logging with `zenlog` to provide consistent output formats for debugging and UI updates [QUANTAXIS/QAUtil/QALogs.py:38-73](). It defines three primary levels: `debug`, `info` (warning level by default), and `exception` [QUANTAXIS/QAUtil/QALogs.py:78-194]().

Sources: [QUANTAXIS/QAUtil/QADate.py:36-44](), [QUANTAXIS/QAUtil/QALogs.py:110-151](), [QUANTAXIS/QAUtil/__init__.py:31-54]()

## Parameter and Metadata System

Standardization of market behavior is achieved through a centralized parameter system.

- **Enumerations**: Standard constants for `ORDER_DIRECTION` (BUY/SELL/OPEN/CLOSE), `MARKET_TYPE`, and `ORDER_STATUS` [QUANTAXIS/QAUtil/QAParameter.py:31-158]().
- **Market Presets**: The `MARKET_PRESET` system stores contract-specific metadata. This includes tick sizes, margin rates, and unit tables (multipliers), which are essential for accurate P&L and margin calculation in `QA_Order` and `QA_Position` [QUANTAXIS/QAMarket/QAOrder.py:187](), [QUANTAXIS/QAMarket/market_preset.py]().

For a detailed list of these constants and how to configure new instruments, see [Parameter System](#2.2).

Sources: [QUANTAXIS/QAMarket/QAOrder.py:37-43](), [QUANTAXIS/QAMarket/__init__.py:30-41](), [QUANTAXIS/QAUtil/QAParameter.py:219-246]()

---

