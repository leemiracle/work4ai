# Page: QUANTAXIS Overview

# QUANTAXIS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [QUANTAXIS/__init__.py](QUANTAXIS/__init__.py)
- [QUANTAXIS/__main__.py](QUANTAXIS/__main__.py)
- [README.md](README.md)
- [STU/P1_Prepare.md](STU/P1_Prepare.md)
- [STU/P3_Backtest.md](STU/P3_Backtest.md)
- [STU/P4_Analysis.md](STU/P4_Analysis.md)
- [STU/P5_REALTIME.md](STU/P5_REALTIME.md)
- [STU/P6_Thought.md](STU/P6_Thought.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



QUANTAXIS is a comprehensive quantitative financial framework designed for trading strategy development, backtesting, real-time simulation, and production deployment. It provides an integrated ecosystem for quantitative researchers, traders, and financial analysts to work with multiple financial markets including stocks, futures, options, bonds, and cryptocurrencies.

The framework has evolved into a hybrid architecture, integrating a high-performance Rust core (**QARS2**) with its mature Python ecosystem to achieve significant performance gains in account operations and backtesting.

## Framework Architecture

QUANTAXIS is organized as a modular system with several interconnected components. The version 2.1.0 update introduced the **QARSBridge** and **QADataBridge** layers to facilitate seamless integration between Python and Rust.

```mermaid
graph TD
    subgraph "Hybrid Core"
        QA_Core["QUANTAXIS Core (Python)"]
        QARS2["QARS2 Core (Rust)"]
        QARSBridge["QARSBridge (FFI)"]
    end
    
    subgraph "Data System"
        QA_Fetch["QAFetch (Data Retrieval)"]
        QA_Data["QAData (Structures)"]
        QA_DataBridge["QADataBridge (Zero-Copy)"]
    end
    
    subgraph "Account & Portfolio"
        QA_Account["QAAccount (Python)"]
        QARSAccount["QARSAccount (Rust)"]
        QIFI["QIFI Protocol (Unified)"]
    end
    
    subgraph "Market & Trading"
        QA_Market["QAMarket (Simulation)"]
        QA_Order["Order Management"]
        QA_Engine["QAEngine (Async)"]
    end
    
    subgraph "Analysis & Backtesting"
        QA_Backtest["Backtesting System"]
        QA_Indicator["QAIndicator"]
        QA_Factor["QAFactor"]
    end
    
    QA_Core <--> QARSBridge <--> QARS2
    QA_Data <--> QA_DataBridge <--> QARS2
    
    QA_Fetch --> QA_Data
    QA_Account <--> QIFI
    QARSAccount <--> QIFI
    
    QA_Market --> QA_Order
    QA_Market --> QA_Engine
    
    QA_Backtest --> QA_Indicator
    QA_Backtest --> QA_Factor
```

Sources: [QUANTAXIS/__init__.py:38-53](), [README.md:22-50](), [setup.py:97-100]()

## Hybrid Architecture & Performance

The v2.1.0 release introduced a performance-first hybrid architecture. By leveraging Rust for compute-intensive tasks, the framework achieves:
*   **100x Account Acceleration**: Creating and updating accounts dropped from ~50ms to ~0.5ms [README.md:26-26]().
*   **10x Backtest Speed**: 10-year daily backtests reduced from 30 seconds to 3 seconds [README.md:27-27]().
*   **90% Memory Optimization**: Significant reduction in overhead for large-scale position tracking [README.md:28-28]().

### Key Integration Layers

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Rust Core** | `qars3` | The compiled Rust binary providing the high-performance backend [QUANTAXIS/__init__.py:39-41](). |
| **Account Bridge** | `QARSAccount` | A Python wrapper for the Rust account implementation, maintaining 100% QIFI compatibility [README.md:100-104](). |
| **Data Bridge** | `QADataBridge` | Provides zero-copy data transfer between Python (Pandas/Polars) and Rust (Arrow) [README.md:127-142](). |
| **Backtest Bridge**| `QARSBacktest`| Rust-accelerated backtesting engine exposed to Python [README.md:106-109](). |

Sources: [README.md:22-50](), [setup.py:159-179]()

## System Data Flow

The following diagram illustrates how market data flows from external providers into the internal structures, utilizing the zero-copy layer for high-speed processing.

```mermaid
flowchart TD
    subgraph "External Providers"
        TDX["PyTDX (TongDaxin)"]
        TS["Tushare Pro"]
        BS["Baostock"]
    end

    subgraph "Data Retrieval (Python)"
        QAFetch["QA_Fetcher"]
        QASU["QA_SU (Save Utils)"]
    end

    subgraph "Storage"
        MongoDB[(MongoDB)]
        ClickHouse[(ClickHouse)]
    end

    subgraph "Processing Layer"
        QADataStruct["QADataStruct (Pandas)"]
        QADatabridge["QADataBridge (Arrow/SharedMem)"]
        RustCore["QARS2 (Rust/Polars)"]
    end

    TDX --> QAFetch
    TS --> QAFetch
    BS --> QAFetch
    
    QAFetch --> QASU
    QASU --> MongoDB
    QASU --> ClickHouse
    
    MongoDB --> QADataStruct
    ClickHouse --> QADatabridge
    
    QADataStruct <--> QADatabridge
    QADatabridge <--> RustCore
```

Sources: [QUANTAXIS/__init__.py:68-104](), [QUANTAXIS/__init__.py:118-175](), [README.md:127-142]()

## Core Sub-systems

### 1. Data System (QAData & QAFetch)
The data system is responsible for the full lifecycle of market information.
*   **QAFetch**: Unified gateway for retrieving data from TDX, Tushare, and various Crypto exchanges [QUANTAXIS/__init__.py:118-175]().
*   **QADataStruct**: Standardized containers for multi-market data (Stock, Future, Index, Crypto) that support resampling and financial adjustments [QUANTAXIS/__init__.py:83-98]().
*   **QADataBridge**: Facilitates high-speed conversion between Pandas and Polars/Arrow formats, supporting 7x faster cross-process data transfer [README.md:137-140]().

### 2. Account & Market (QIFI & QAMarket)
QUANTAXIS uses the **QIFI (QUANTAXIS Interactive Financial Interface)** protocol as its backbone for account states.
*   **QIFI Protocol**: A cross-language standard ensuring that account, position, and order data are identical whether processed in Python, Rust, or C++ [README.md:190-194]().
*   **QARSAccount**: The high-performance implementation of the QIFI account in Rust, supporting both Stock (T+1) and Future (Margin/Short) trading rules [README.md:100-104]().

### 3. Execution Engine (QAEngine)
The `QAEngine` provides the asynchronous foundation for the framework.
*   **QA_Event & QA_Worker**: Core classes for event-driven programming [QUANTAXIS/__init__.py:113-116]().
*   **QA_AsyncScheduler**: Manages non-blocking task execution for real-time strategies [QUANTAXIS/__init__.py:109-109]().
*   **QAPubSub**: A RabbitMQ-based messaging system for distributed order flow and market data distribution [README.md:222-228]().

### 4. Analysis & Strategy (QAIndicator & QAFactor)
*   **QAIndicator**: A library of technical indicators and a framework for applying them across entire markets [README.md:210-214]().
*   **QAFactor**: A dedicated pipeline for factor research, including storage, backtesting, and factor combination [README.md:196-201]().

## Deployment and Services

QUANTAXIS is designed to run as a set of microservices:
*   **QAWebServer**: A Tornado-based RESTful API server providing endpoints for market data and account management [README.md:235-240]().
*   **QASchedule**: A task scheduling framework for automated maintenance and periodic data updates [setup.py:97-97]().
*   **Docker Support**: Pre-configured environments including `qa-base`, `qa-jupyter`, and `qa-service` for rapid deployment [README.md:76-101]().

Sources: [README.md:235-246](), [setup.py:80-100]()

## Getting Started

### Installation
The framework requires Python 3.9-3.12 [setup.py:41-41]().
```bash
# Basic installation
pip install -e .

# Full installation with Rust performance components
pip install -e .[full]
```

### CLI Tools
*   `quantaxis`: Main entry point for environment initialization and data maintenance [setup.py:182-182]().
*   `qawebserver`: Starts the Tornado web service [setup.py:185-185]().
*   `qarun`: CLI runner for strategies [setup.py:184-184]().

Sources: [setup.py:138-196](), [QUANTAXIS/__init__.py:66-66]()

---

# Page: Core Framework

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

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAFactor/__init__.py](QUANTAXIS/QAFactor/__init__.py)
- [QUANTAXIS/QAUtil/QAAuth.py](QUANTAXIS/QAUtil/QAAuth.py)
- [QUANTAXIS/QAUtil/QABar.py](QUANTAXIS/QAUtil/QABar.py)
- [QUANTAXIS/QAUtil/QACfg.py](QUANTAXIS/QAUtil/QACfg.py)
- [QUANTAXIS/QAUtil/QACode.py](QUANTAXIS/QAUtil/QACode.py)
- [QUANTAXIS/QAUtil/QACsv.py](QUANTAXIS/QAUtil/QACsv.py)
- [QUANTAXIS/QAUtil/QADate.py](QUANTAXIS/QAUtil/QADate.py)
- [QUANTAXIS/QAUtil/QADate_Adv.py](QUANTAXIS/QAUtil/QADate_Adv.py)
- [QUANTAXIS/QAUtil/QADate_trade.py](QUANTAXIS/QAUtil/QADate_trade.py)
- [QUANTAXIS/QAUtil/QAError.py](QUANTAXIS/QAUtil/QAError.py)
- [QUANTAXIS/QAUtil/QAMail.py](QUANTAXIS/QAUtil/QAMail.py)
- [QUANTAXIS/QAUtil/QAPlot.py](QUANTAXIS/QAUtil/QAPlot.py)
- [QUANTAXIS/QAUtil/QARandom.py](QUANTAXIS/QAUtil/QARandom.py)
- [QUANTAXIS/QAUtil/QATransform.py](QUANTAXIS/QAUtil/QATransform.py)
- [QUANTAXIS/QAUtil/__init__.py](QUANTAXIS/QAUtil/__init__.py)

</details>



The QUANTAXIS utility functions module provides essential tools and helper functions that support the entire QUANTAXIS framework's operations. These utilities handle common tasks such as date/time manipulation, code formatting, data transformation, file operations, and more. The utility functions serve as the foundation for many of the framework's higher-level components, including the `QAFactor` sub-system.

## Overview

The utility functions in QUANTAXIS are organized in the `QAUtil` package and provide functionality that's used across the system. This page documents the core utility functions that form the backbone of many QUANTAXIS operations.

```mermaid
flowchart TD
    subgraph "QAUtil Package"
        QA_Date["Date Utilities"]
        QA_DateTrade["Trade Date Utilities"]
        QA_Code["Code Formatting"]
        QA_Transform["Data Transformation"]
        QA_Bar["Time Bar Utilities"]
        QA_File["File Operations"]
        QA_Random["Random Generators"]
        QA_Mail["Email Functionality"]
        QA_Cfg["Configuration"]
        QA_Plot["Plotting Utilities"]
    end

    QA_Core["QUANTAXIS Core"] --> QA_Date
    QA_Core --> QA_DateTrade
    QA_Core --> QA_Code
    QA_Core --> QA_Transform
    QA_Core --> QA_Bar
    QA_Core --> QA_File
    QA_Core --> QA_Random
    QA_Core --> QA_Mail
    QA_Core --> QA_Cfg
    QA_Core --> QA_Plot

    QA_Market["Market System"] -.-> QA_DateTrade
    QA_Backtest["Backtesting Engine"] -.-> QA_Date
    QA_Backtest -.-> QA_Bar
    QA_Data["Data System"] -.-> QA_Transform
    QA_Data -.-> QA_File
```

Sources: [QUANTAXIS/QAUtil/__init__.py:24-191]()

## Date and Time Utilities

The date and time utilities are among the most extensive in QUANTAXIS, providing functions for handling market dates, trade days, timestamps, and time-related operations essential for financial data analysis.

### Basic Date/Time Functions

```mermaid
flowchart LR
    subgraph "Date/Time Core Functions"
        direction TB
        QA_util_time_now["QA_util_time_now()"]
        QA_util_date_today["QA_util_date_today()"]
        QA_util_today_str["QA_util_today_str()"]
        QA_util_date_str2int["QA_util_date_str2int()"]
        QA_util_date_int2str["QA_util_date_int2str()"]
        QA_util_to_datetime["QA_util_to_datetime()"]
        QA_util_datetime_to_strdate["QA_util_datetime_to_strdate()"]
    end

    User["Application Code"] --> QA_util_time_now
    User --> QA_util_date_today
    User --> QA_util_today_str
    QA_util_date_today --> QA_util_today_str
    User --> QA_util_date_str2int
    User --> QA_util_date_int2str
    User --> QA_util_to_datetime
    User --> QA_util_datetime_to_strdate
```

Sources: [QUANTAXIS/QAUtil/QADate.py:36-156]()

The date/time functions provide essential capabilities for:

- Getting current time and date
- Converting between various date/time formats
- Handling date strings and integer representations
- Time formatting for analysis and data storage

Key functions include:

| Function | Description |
|----------|-------------|
| `QA_util_time_now()` | Returns current datetime [QUANTAXIS/QAUtil/QADate.py:36-44]() |
| `QA_util_date_today()` | Returns current date [QUANTAXIS/QAUtil/QADate.py:47-55]() |
| `QA_util_today_str()` | Returns today's date as a string [QUANTAXIS/QAUtil/QADate.py:58-68]() |
| `QA_util_date_str2int(date)` | Converts date string to integer (e.g., 20110911) [QUANTAXIS/QAUtil/QADate.py:70-95]() |
| `QA_util_date_int2str(int_date)` | Converts integer date to string format [QUANTAXIS/QAUtil/QADate.py:97-116]() |
| `QA_util_to_datetime(time)` | Converts string to datetime object [QUANTAXIS/QAUtil/QADate.py:118-139]() |
| `QA_util_datetime_to_strdate(dt)` | Converts datetime to string date [QUANTAXIS/QAUtil/QADate.py:141-156]() |

Sources: [QUANTAXIS/QAUtil/QADate.py:36-156]()

### Time Stamp and Unix Functions

QUANTAXIS handles high-precision timestamps and Unix epoch conversions, specifically catering to timezone requirements (defaulting to Beijing time).

| Function | Description |
|----------|-------------|
| `QA_util_date_stamp(date)` | Converts date string to Unix timestamp [QUANTAXIS/QAUtil/QADate.py:185-204]() |
| `QA_util_time_stamp(time_)` | Converts date-time string to Unix timestamp [QUANTAXIS/QAUtil/QADate.py:206-229]() |
| `QA_util_stamp2datetime(timestamp)` | Converts timestamp to datetime object [QUANTAXIS/QAUtil/QADate.py:296-312]() |
| `QA_util_tdxtimestamp(time_stamp)` | Decodes TDX market data high-precision timestamps [QUANTAXIS/QAUtil/QADate.py:231-261]() |
| `QA_util_datetime_to_Unix_timestamp()` | Returns current UTC timestamp (defaulting to +0800) [QUANTAXIS/QAUtil/QADate_Adv.py:36-44]() |

Sources: [QUANTAXIS/QAUtil/QADate.py:185-312](), [QUANTAXIS/QAUtil/QADate_Adv.py:36-44]()

### Trade Date and Calendar Utilities

The trade date utilities handle market trading calendar calculations, using a pre-defined SSE (Shanghai Stock Exchange) calendar.

| Function | Description |
|----------|-------------|
| `QA_util_if_trade(date)` | Checks if a date is a trading day [QUANTAXIS/QAUtil/QADate_trade.py:1731-1740]() |
| `QA_util_get_next_trade_date(date)` | Gets the next trading day [QUANTAXIS/QAUtil/QADate_trade.py:1754-1763]() |
| `QA_util_get_pre_trade_date(date)` | Gets the previous trading day [QUANTAXIS/QAUtil/QADate_trade.py:1742-1751]() |
| `QA_util_get_trade_range(start, end)` | Gets all trading days in a range [QUANTAXIS/QAUtil/QADate_trade.py:1777-1786]() |

The framework maintains a comprehensive list of trading days in the `trade_date_sse` variable, which contains all Shanghai Stock Exchange trading dates from 1990 to the present.

Sources: [QUANTAXIS/QAUtil/QADate_trade.py:34-1740]()

## Bar Data and Index Generation

The bar data utilities create time indices for various market sessions and handle time gap calculations for backtesting.

```mermaid
flowchart TD
    subgraph "Index Generation Entities"
        QA_util_make_min_index["QA_util_make_min_index()"]
        QA_util_make_hour_index["QA_util_make_hour_index()"]
        QA_util_make_future_min_index["QA_util_make_future_min_index()"]
    end

    subgraph "Market Rules"
        StockRules["Stock: 09:30-11:30, 13:00-15:00"]
        FutureRules["Future: 21:00-..., 09:00-..., 13:00-15:00"]
    end

    QA_util_make_min_index -- "follows" --> StockRules
    QA_util_make_hour_index -- "follows" --> StockRules
    QA_util_make_future_min_index -- "follows" --> FutureRules
```

Sources: [QUANTAXIS/QAUtil/QABar.py:40-140]()

- **`QA_util_make_min_index`**: Generates a `pd.date_range` for standard stock market hours (09:30-11:30 and 13:00-15:00) [QUANTAXIS/QAUtil/QABar.py:75-106]().
- **`QA_util_time_gap`**: A complex utility that calculates time offsets (forward or backward) while respecting trading day boundaries and specific frequencies [QUANTAXIS/QAUtil/QABar.py:143-255]().

Sources: [QUANTAXIS/QAUtil/QABar.py:40-255]()

## Code Formatting and Normalization

QUANTAXIS provides utilities to normalize asset codes between different data providers (CTP, TDX, JoinQuant, Wind).

| Function | Description |
|----------|-------------|
| `QA_util_code_tostr(code)` | Converts various provider formats (e.g., '600000.XSHG', 'SH600000') to standard 6-digit strings [QUANTAXIS/QAUtil/QACode.py:35-68]() |
| `QA_util_code_adjust_ctp(code, source)` | Translates between CTP (e.g., 'AP001') and TDX (e.g., 'AP2001') futures codes [QUANTAXIS/QAUtil/QACode.py:100-136]() |
| `QA_util_code_change_format(code)` | Specifically converts codes to JoinQuant-style `.XSHE`/`.XSHG` format [QUANTAXIS/QAUtil/QACode.py:28-30]() |

Sources: [QUANTAXIS/QAUtil/QACode.py:28-137]()

## Data Transformation and I/O

These functions facilitate zero-copy-like transfers and format conversions between Pandas, Numpy, and JSON.

- **`QA_util_to_json_from_pandas`**: Converts a DataFrame to a list of records (JSON), ensuring `datetime` columns are cast to strings to avoid serialization errors [QUANTAXIS/QAUtil/QATransform.py:32-61]().
- **`QA_util_save_csv`**: A wrapper for the Python `csv` module that handles iterable data and optional column headers [QUANTAXIS/QAUtil/QACsv.py:28-71]().
- **`QA_util_get_cfg`**: Uses `ConfigParser` to retrieve system or user-defined configuration settings [QUANTAXIS/QAUtil/QACfg.py:38-58]().

Sources: [QUANTAXIS/QAUtil/QATransform.py:32-61](), [QUANTAXIS/QAUtil/QACsv.py:28-71](), [QUANTAXIS/QAUtil/QACfg.py:38-58]()

## QAFactor Sub-system Foundation

The `QAFactor` module provides the base classes for factor research, leveraging the utility layer for data alignment and processing.

```mermaid
flowchart TD
    subgraph "QAFactor Base Entities"
        QASingleFactor_DailyBase["QASingleFactor_DailyBase"]
        QAFeatureAnalysis["QAFeatureAnalysis"]
        QAFeatureView["QAFeatureView"]
        QAFeatureBacktest["QAFeatureBacktest"]
    end

    subgraph "QAUtil Support"
        QA_Transform["QA_util_to_pandas"]
        QA_Date["QA_util_date_trade"]
    end

    QASingleFactor_DailyBase -- "uses" --> QA_Date
    QAFeatureAnalysis -- "uses" --> QA_Transform
```

Sources: [QUANTAXIS/QAFactor/__init__.py:1-20]()

Key components include:
- **`QASingleFactor_DailyBase`**: Foundation for daily factor calculation [QUANTAXIS/QAFactor/__init__.py:16]().
- **`QAFeatureAnalysis`**: Tools for factor distribution and performance analysis [QUANTAXIS/QAFactor/__init__.py:19]().
- **`QAFeatureBacktest`**: Pipeline for testing factor-based strategies [QUANTAXIS/QAFactor/__init__.py:20]().

Sources: [QUANTAXIS/QAFactor/__init__.py:1-20]()

## Logging and Parallelism

The framework includes standard wrappers for logging and process management.

- **Logging**: `QA_util_log_info`, `QA_util_log_debug`, and `QA_util_log_expection` provide unified logging across the framework [QUANTAXIS/QAUtil/__init__.py:102-103]().
- **Parallelism**: While core parallelism is handled by `QAEngine`, `QAUtil` provides singleton patterns via the `@singleton` decorator to ensure resource safety in multi-threaded environments [QUANTAXIS/QAUtil/__init__.py:121]().

Sources: [QUANTAXIS/QAUtil/__init__.py:102-121]()

---

# Page: Parameter System

# Parameter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAFetch/Fetcher.py](QUANTAXIS/QAFetch/Fetcher.py)
- [QUANTAXIS/QAFetch/QATdx_adv.py](QUANTAXIS/QAFetch/QATdx_adv.py)
- [QUANTAXIS/QAMarket/QAOrder.py](QUANTAXIS/QAMarket/QAOrder.py)
- [QUANTAXIS/QAMarket/__init__.py](QUANTAXIS/QAMarket/__init__.py)
- [QUANTAXIS/QASU/user.py](QUANTAXIS/QASU/user.py)
- [QUANTAXIS/QAUtil/QALogs.py](QUANTAXIS/QAUtil/QALogs.py)
- [QUANTAXIS/QAUtil/QAMongo.py](QUANTAXIS/QAUtil/QAMongo.py)
- [QUANTAXIS/QAUtil/QAParameter.py](QUANTAXIS/QAUtil/QAParameter.py)
- [QUANTAXIS/QAUtil/QAResourceManager.py](QUANTAXIS/QAUtil/QAResourceManager.py)
- [QUANTAXIS/QAUtil/QASetting.py](QUANTAXIS/QAUtil/QASetting.py)
- [QUANTAXIS/QAUtil/QASql.py](QUANTAXIS/QAUtil/QASql.py)
- [examples/resource_manager_example.py](examples/resource_manager_example.py)

</details>



The QUANTAXIS Parameter System provides standardized constants and enumerations used throughout the framework to ensure consistent behavior in trading, data processing, and system operations. This system ensures that entities like orders, accounts, and data fetchers share a unified vocabulary for states and types.

## Core Parameter Classes

The Parameter System is primarily defined in `QUANTAXIS/QAUtil/QAParameter.py`. It uses class-based namespaces to organize constants.

```mermaid
graph TD
    subgraph "Parameter System [QAParameter.py]"
        QAParameter["QAParameter Module"]
        
        OrderDirection["ORDER_DIRECTION"]
        OrderStatus["ORDER_STATUS"]
        MarketType["MARKET_TYPE"]
        OrderModel["ORDER_MODEL"]
        AmountModel["AMOUNT_MODEL"]
        RunningEnv["RUNNING_ENVIRONMENT"]
        
        QAParameter --> OrderDirection
        QAParameter --> OrderStatus
        QAParameter --> MarketType
        QAParameter --> OrderModel
        QAParameter --> AmountModel
        QAParameter --> RunningEnv
    end
    
    subgraph "Market Metadata [market_preset.py]"
        MarketPreset["MARKET_PRESET Class"]
        Metadata["Tick Size / Margin / Commission"]
        MarketPreset --> Metadata
    end

    QAParameter -.->|"Informs"| MarketPreset
```

Sources: [QUANTAXIS/QAUtil/QAParameter.py:1-28](), [QUANTAXIS/QAMarket/market_preset.py:1-30]()

### ORDER_DIRECTION
Defines constants for buy and sell directions, including specialized constants for futures trading (Open/Close/CloseToday):

| Constant | Value | Description |
|----------|-------|-------------|
| `BUY` | 1 | Stock Buy |
| `SELL` | -1 | Stock Sell |
| `BUY_OPEN` | 2 | Futures Long Open |
| `BUY_CLOSE` | 3 | Futures Short Close (Close History) |
| `SELL_OPEN` | -2 | Futures Short Open |
| `SELL_CLOSE` | -3 | Futures Long Close (Close History) |
| `SELL_CLOSETODAY` | -4 | Futures Long Close (Close Today) |
| `BUY_CLOSETODAY` | 4 | Futures Short Close (Close Today) |

Sources: [QUANTAXIS/QAUtil/QAParameter.py:31-54]()

### ORDER_STATUS
Defines the lifecycle states of a `QA_Order` object. These are string-based to ensure readability in JSON/QIFI exports:

| Constant | Value | Description |
|----------|-------|-------------|
| `NEW` | 'new' | Order initialized but not yet queued |
| `SUCCESS_ALL` | 'success_all' | Fully executed |
| `SUCCESS_PART` | 'success_part' | Partially executed, remainder in queue |
| `QUEUED` | 'queued' | Order alive and waiting in the broker queue |
| `CANCEL_ALL` | 'cancel_all' | Fully cancelled |
| `CANCEL_PART` | 'cancel_part' | Partially executed, then remainder cancelled |
| `SETTLED` | 'settled' | Order closed during end-of-day settlement |
| `FAILED` | 'failed' | Order rejected or failed |

Sources: [QUANTAXIS/QAUtil/QAParameter.py:124-158]()

### MARKET_TYPE
Used by `QA_Fetcher` and `QA_Order` to determine routing and validation logic:

| Constant | Value | Description |
|----------|-------|-------------|
| `STOCK_CN` | 'stock_cn' | China A-Shares |
| `FUTURE_CN` | 'future_cn' | China Commodity/Financial Futures |
| `CRYPTOCURRENCY`| 'cryptocurrency' | Digital Assets (Binance, Huobi, etc.) |
| `INDEX_CN` | 'index_cn' | China Market Indices |
| `OPTION_CN` | 'option_cn' | China Options |

Sources: [QUANTAXIS/QAUtil/QAParameter.py:219-248]()

## Market Preset System

The `MARKET_PRESET` system provides contract-specific metadata that is not available in standard K-line data. It is essential for calculating margins, commissions, and slippage.

### Implementation and Data Flow
The `MARKET_PRESET` class in `QUANTAXIS/QAMarket/market_preset.py` serves as a lookup table. When a `QA_Order` is initialized, it calls `MARKET_PRESET().get_code(self.code)` to load these parameters.

```mermaid
graph LR
    subgraph "Code Entity Space"
        QA_Order["QA_Order.__init__"]
        MP["MARKET_PRESET.get_code()"]
        Table["Internal Preset Dictionary"]
    end

    subgraph "Metadata Parameters"
        Unit["unit_table (Multiplier)"]
        Tick["price_tick (Min Move)"]
        Margin["buy_frozen_coeff (Margin Rate)"]
        Comm["commission_coeff"]
    end

    QA_Order --> MP
    MP --> Table
    Table --> Metadata
```

Sources: [QUANTAXIS/QAMarket/QAOrder.py:187-187](), [QUANTAXIS/QAMarket/market_preset.py:44-54]()

### Key Metadata Fields
*   **unit_table**: The contract multiplier (e.g., 10 for RB, 300 for IF).
*   **price_tick**: The minimum price fluctuation (e.g., 1.0 for RB).
*   **buy_frozen_coeff**: The margin rate required to open a long position.
*   **commission_coeff**: Default fee rate used if no specific account fee is set.

Sources: [QUANTAXIS/QAMarket/__init__.py:44-54]()

## Frequency Constants (FREQUENCE)

QUANTAXIS uses standardized strings for time intervals, primarily handled in data fetching and resampling.

| Constant | Code Representation | Common Aliases |
|----------|---------------------|----------------|
| `DAY` | 'day' | 'd', 'D', '1d' |
| `ONE_MIN` | '1min' | '1m', '1' |
| `FIVE_MIN` | '5min' | '5m', '5' |
| `FIFTEEN_MIN`| '15min' | '15m', '15' |
| `SIXTY_MIN` | '60min' | '60m', '1h' |

The `QA_Tdx_Executor` class includes a `get_frequence` helper to map these strings to internal TDX integer codes (e.g., 'day' maps to 9).

Sources: [QUANTAXIS/QAFetch/QATdx_adv.py:101-123](), [QUANTAXIS/QAFetch/Fetcher.py:50-52]()

## Order Execution Models (ORDER_MODEL)

The `ORDER_MODEL` defines the price at which an order should be filled during backtesting or live execution.

*   **LIMIT**: Fills at the specified `price`.
*   **MARKET**: Fills at the current best available price (or next bar's open in backtests).
*   **CLOSE**: Fills at the closing price of the current bar.
*   **NEXT_OPEN**: Fills at the opening price of the subsequent bar.
*   **STRICT**: A backtest-only mode that buys at the High and sells at the Low of a bar to test "worst-case" scenarios.

Sources: [QUANTAXIS/QAUtil/QAParameter.py:102-121]()

## Global Settings and Resource Parameters

The `QA_Setting` class manages system-level parameters such as database URIs and IP lists for data providers.

```mermaid
graph TD
    subgraph "QASETTING Singleton [QASetting.py]"
        QASETTING["QASETTING Object"]
        Config["config.ini"]
        Env["Environment Variables"]
        Mongo["MongoDB usersetting"]
    end

    subgraph "Resource Allocation"
        DATABASE["DATABASE (Global)"]
        StockIP["stock_ip_list"]
        FutureIP["future_ip_list"]
    end

    QASETTING --> Config
    QASETTING --> Env
    QASETTING --> Mongo
    QASETTING --> DATABASE
    QASETTING --> StockIP
```

Sources: [QUANTAXIS/QAUtil/QASetting.py:48-77](), [QUANTAXIS/QAUtil/QASetting.py:210-213]()

### Database Configuration
`QA_Setting` prioritizes configuration in the following order:
1.  Environment variables (e.g., `MONGODB` or `MONGOURI`).
2.  Local `config.ini` file located in the `~/.quantaxis/setting/` directory.
3.  Default hardcoded values (`localhost:27017`).

Sources: [QUANTAXIS/QAUtil/QASetting.py:40-42](), [QUANTAXIS/QAUtil/QASetting.py:59-77]()

---

# Page: Account and Portfolio Management

# Account and Portfolio Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QADataBridge/__init__.py](QUANTAXIS/QADataBridge/__init__.py)
- [QUANTAXIS/QADataBridge/arrow_converter.py](QUANTAXIS/QADataBridge/arrow_converter.py)
- [QUANTAXIS/QADataBridge/shared_memory.py](QUANTAXIS/QADataBridge/shared_memory.py)
- [QUANTAXIS/QAFactor/featurebacktest.py](QUANTAXIS/QAFactor/featurebacktest.py)
- [QUANTAXIS/QAMarket/QAPosition.py](QUANTAXIS/QAMarket/QAPosition.py)
- [QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md](QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md)
- [QUANTAXIS/QARSBridge/__init__.py](QUANTAXIS/QARSBridge/__init__.py)
- [QUANTAXIS/QARSBridge/qars_account.py](QUANTAXIS/QARSBridge/qars_account.py)
- [QUANTAXIS/QARSBridge/qars_backtest.py](QUANTAXIS/QARSBridge/qars_backtest.py)
- [QUANTAXIS/QIFI/QifiAccount.py](QUANTAXIS/QIFI/QifiAccount.py)
- [QUANTAXIS/QIFI/QifiManager.py](QUANTAXIS/QIFI/QifiManager.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the account, portfolio, and risk management systems in QUANTAXIS. It details how the framework manages trading balances, tracks positions across different markets (stocks and futures), and implements the **QIFI (Quantaxis Interactive Financial Interface)** protocol for cross-language and cross-system communication. This system supports backtesting, paper trading, and live execution.

## System Architecture Overview

The account management system is built on a hierarchical model where a `QA_Portfolio` aggregates multiple `QA_Account` (or `QIFI_Account`) instances, which in turn manage individual `QA_Position` objects.

```mermaid
graph TD
    subgraph "Code Entity Space: Account Management"
        QA_Portfolio["QA_Portfolio"]
        QA_Account["QA_Account"]
        QIFI_Account["QIFI_Account"]
        QARSAccount["QARSAccount (Rust Wrapper)"]
    end
    
    subgraph "Position Tracking"
        QA_Position["QA_Position"]
    end
    
    subgraph "Analysis & Bridge"
        QA_QIFIMANAGER["QA_QIFIMANAGER"]
        QARSBridge["QARSBridge"]
        QADataBridge["QADataBridge"]
    end
    
    QA_Portfolio --> QA_Account
    QA_Account --> QA_Position
    QIFI_Account --> QA_Position
    QARSAccount -- "via QARSBridge" --> QIFI_Account
    QA_QIFIMANAGER --> QIFI_Account
    QARSAccount -- "Zero-Copy" --> QADataBridge
```

Sources: [QUANTAXIS/QIFI/QifiAccount.py:35-54](), [QUANTAXIS/QARSBridge/__init__.py:1-22](), [QUANTAXIS/QIFI/QifiManager.py:28-37]()

## Position Management

Position management is centered on the `QA_Position` class, which provides a unified model for both stock (T+1) and futures (margin-based) trading. It implements the **DIFF** protocol for real-time state synchronization.

### Key Logic and Features
- **Multi-Market Support**: Handles stock T+1 rules and futures "Close-Today" vs "Close-Yesterday" logic [QUANTAXIS/QAMarket/QAPosition.py:148-150]().
- **Volume Tracking**: Distinguishes between `volume_long_today` and `volume_long_his` to comply with exchange settlement rules [QUANTAXIS/QAMarket/QAPosition.py:25-33]().
- **Cost Accounting**: Calculates `open_cost` (total capital committed) vs `position_cost` (mark-to-market basis) [QUANTAXIS/QAMarket/QAPosition.py:43-47]().
- **Order Validation**: The `order_check()` method ensures that sufficient volume or margin is available before an order is queued [QUANTAXIS/QAMarket/QAPosition.py:65-66]().

For details on settlement and margin logic, see [Position Management](#3.1).

Sources: [QUANTAXIS/QAMarket/QAPosition.py:17-67](), [QUANTAXIS/QAMarket/QAPosition.py:152-178]()

## QIFI Protocol and High Performance

The **QIFI** protocol is the backbone of QUANTAXIS account communication. It allows accounts to be serialized into JSON/BSON for storage in MongoDB or ClickHouse and transmitted over WebSockets.

### QIFI Account Lifecycle
1. **Initial**: Setup account with `init_cash` and load state via `reload()` [QUANTAXIS/QIFI/QifiAccount.py:114-144]().
2. **Trade Flow**: Orders are sent via `send_order()`, and updates are processed through `receive_deal()` or `make_deal()` [QUANTAXIS/QAFactor/featurebacktest.py:113-135]().
3. **Synchronization**: `sync()` persists the current state to the database [QUANTAXIS/QIFI/QifiAccount.py:143-143]().
4. **Settlement**: `settle()` performs end-of-day accounting and updates historical equity curves [QUANTAXIS/QAFactor/featurebacktest.py:156-156]().

### Performance Acceleration (QARSBridge)
For large-scale backtesting or high-frequency trading, QUANTAXIS provides the `QARSBridge`. This component wraps the **QARS2 Rust core**, offering significant speedups:
- **Account Operations**: Up to 100x faster than pure Python implementations [QUANTAXIS/QARSBridge/qars_account.py:4-8]().
- **Zero-Copy Data**: Uses `QADataBridge` and Apache Arrow for zero-copy data transfer between Python and Rust [QUANTAXIS/QADataBridge/arrow_converter.py:1-15]().

For details on the protocol specification and Rust integration, see [QIFI Protocol](#3.2).

Sources: [QUANTAXIS/QARSBridge/qars_account.py:20-61](), [QUANTAXIS/QARSBridge/__init__.py:35-55](), [QUANTAXIS/QADataBridge/__init__.py:1-25]()

## Account Analysis and Management

QUANTAXIS provides manager classes for historical performance analysis and multi-account monitoring.

| Class | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `QA_QIFIMANAGER` | Single account performance analysis. | `get_historyassets()`, `get_sharpe()`, `create_returns_tear_sheet()` |
| `QA_QIFISMANAGER` | Multi-account/Portfolio monitoring. | `get_portfolio_account()`, `get_portfolio_panel()`, `rankstrategy()` |

```mermaid
graph LR
    subgraph "Data Storage"
        MongoDB[("MongoDB: QAREALTIME / quantaxis")]
        ClickHouse[("ClickHouse: qifi.accounts")]
    end

    subgraph "Manager Entities"
        M1["QA_QIFIMANAGER (Python)"]
        M2["QA_QIFISMANAGER (Python)"]
    end

    M1 -- "Query History" --> MongoDB
    M1 -- "Performance Stats" --> Pyfolio["Pyfolio / Empyrical"]
    M2 -- "Aggregate Data" --> ClickHouse
```

Sources: [QUANTAXIS/QIFI/QifiManager.py:28-51](), [QUANTAXIS/QIFI/QifiManager.py:141-160](), [QUANTAXIS/QIFI/QifiAccount.py:116-133]()

## Integration with Strategy Framework

The account system is designed to be injected into strategies. For example, `QAFeatureBacktest` initializes a `QIFI_Account` and uses it to execute signals generated from factor analysis.

- **Initialization**: `self.account = QIFI_Account(...)` [QUANTAXIS/QAFactor/featurebacktest.py:47-48]()
- **Execution**: Signals trigger `account.send_order()` followed by `account.make_deal()` [QUANTAXIS/QAFactor/featurebacktest.py:113-115]()
- **Monitoring**: Real-time price updates are pushed to the account via `on_price_change()` [QUANTAXIS/QAFactor/featurebacktest.py:155-155]()

Sources: [QUANTAXIS/QAFactor/featurebacktest.py:16-53](), [QUANTAXIS/QAFactor/featurebacktest.py:95-157]()

---

# Page: Position Management

# Position Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAFactor/featurebacktest.py](QUANTAXIS/QAFactor/featurebacktest.py)
- [QUANTAXIS/QAFetch/Fetcher.py](QUANTAXIS/QAFetch/Fetcher.py)
- [QUANTAXIS/QAMarket/QAOrder.py](QUANTAXIS/QAMarket/QAOrder.py)
- [QUANTAXIS/QAMarket/QAPosition.py](QUANTAXIS/QAMarket/QAPosition.py)
- [QUANTAXIS/QAMarket/__init__.py](QUANTAXIS/QAMarket/__init__.py)
- [QUANTAXIS/QASU/save_account.py](QUANTAXIS/QASU/save_account.py)
- [QUANTAXIS/QASU/save_position.py](QUANTAXIS/QASU/save_position.py)
- [QUANTAXIS/QAUtil/QAParameter.py](QUANTAXIS/QAUtil/QAParameter.py)
- [QUANTAXIS/QIFI/QifiAccount.py](QUANTAXIS/QIFI/QifiAccount.py)
- [QUANTAXIS/QIFI/QifiManager.py](QUANTAXIS/QIFI/QifiManager.py)

</details>



Position Management in QUANTAXIS provides a robust system for tracking, updating, and managing trading positions for both stocks and futures markets. This documentation covers the core position management functionality, including position tracking, margin calculation, profit/loss computation, and integration with the QIFI protocol.

For account management information, see [Account and Portfolio Management](#3) and for order processing details, see [Order System](#4.1).

## Core Concepts

Position management in QUANTAXIS revolves around the `QA_Position` class, which maintains detailed information about trading positions including:

- Long and short positions (both today's and historical).
- Frozen positions (reserved for pending orders).
- Margin requirements for leveraged instruments.
- Open prices and position prices (for mark-to-market).
- Profit and loss calculations (Float P/L vs Position P/L).

The system is designed to support both stock trading (T+1 rules) and futures trading (Close-Today vs Close-Yesterday rules) with specific margin requirements and settlement logic.

## Position Management Architecture

```mermaid
flowchart TD
    subgraph "QAMarket Entity Space"
        QAPos["QA_Position (QAPosition.py)"]
        MarketPreset["MARKET_PRESET (market_preset.py)"]
        QAOrder["QA_Order (QAOrder.py)"]
        QAPMS["QA_PMS (Portfolio Management)"]
    end

    subgraph "QIFI Account Space"
        QIFIAcc["QIFI_Account (QifiAccount.py)"]
        QIFIMan["QA_QIFIMANAGER (QifiManager.py)"]
    end

    subgraph "Data Persistence"
        MongoDB[(MongoDB: positions collection)]
        ClickHouse[(ClickHouse: qifi.positions)]
    end

    QAPos -- "Reads metadata" --> MarketPreset
    QIFIAcc -- "Holds dict of" --> QAPos
    QAPMS -- "Aggregates" --> QAPos
    QAPos -- "Validates" --> QAOrder
    QAPos -- "save_position()" --> MongoDB
    QIFIAcc -- "save_ck()" --> ClickHouse
```

Sources: [QUANTAXIS/QAMarket/QAPosition.py:17-67](), [QUANTAXIS/QAMarket/__init__.py:38-41](), [QUANTAXIS/QIFI/QifiAccount.py:35-67](), [QUANTAXIS/QASU/save_position.py:7-27]()

## QA_Position Class

The `QA_Position` class is the core component for position management, handling detailed tracking of positions, costs, and profits/losses. It identifies instruments by `code` and handles metadata via `MARKET_PRESET` [QUANTAXIS/QAMarket/QAPosition.py:122-123]().

### Key Attributes

| Attribute | Description | Code Reference |
|-----------|-------------|----------------|
| `volume_long_today` | Today's long position volume | [QAPosition.py:25]() |
| `volume_long_his` | Historical (yesterday) long position volume | [QAPosition.py:26]() |
| `volume_short_today` | Today's short position volume | [QAPosition.py:27]() |
| `volume_short_his` | Historical (yesterday) short position volume | [QAPosition.py:28]() |
| `volume_long_frozen_today` | Frozen today's long volume | [QAPosition.py:31]() |
| `volume_long_frozen_his` | Frozen historical long volume | [QAPosition.py:30]() |
| `margin_long` / `margin_short` | Margin for long/short positions | [QAPosition.py:35-36]() |
| `open_cost_long` | Total cost based on open prices | [QAPosition.py:43]() |
| `position_cost_long` | Cost based on daily settlement (Mark-to-Market) | [QAPosition.py:45]() |

Sources: [QUANTAXIS/QAMarket/QAPosition.py:24-52]()

### Position Calculations

The class includes computed properties that automatically calculate current position status. These properties distinguish between "floating" profit (from original open price) and "position" profit (from the last settlement price).

```mermaid
flowchart TD
    subgraph "Volume Aggregation"
        volume_long["volume_long = volume_long_today + volume_long_his"]
        volume_short["volume_short = volume_short_today + volume_short_his"]
    end

    subgraph "Profit & Loss (P/L)"
        float_profit_long["float_profit_long = (last_price - open_price_long) * volume_long * unit_table"]
        position_profit_long["position_profit_long = (last_price - position_price_long) * volume_long * unit_table"]
    end

    volume_long --> float_profit_long
    volume_long --> position_profit_long
```

Sources: [QUANTAXIS/QAMarket/QAPosition.py:266-325]()

## Position Operations

### Order Validation (order_check)

Before an order is queued, `QA_Position.order_check()` validates if the account has sufficient assets. This handles T+1 rules for stocks and specific closing rules for futures.

- **Opening Positions**: Checks if `moneypresetLeft` (available cash/margin) is sufficient [QUANTAXIS/QAMarket/QAPosition.py:516-525]().
- **Closing Positions**:
    - For `SELL` (Stock): Checks `volume_long_his` (Yesterday's long) [QUANTAXIS/QAMarket/QAPosition.py:488-494]().
    - For `SELL_CLOSETODAY` (Futures): Checks `volume_long_today` [QUANTAXIS/QAMarket/QAPosition.py:495-501]().
    - For `BUY_CLOSE` (Futures): Checks `volume_short` [QUANTAXIS/QAMarket/QAPosition.py:502-508]().

Sources: [QUANTAXIS/QAMarket/QAPosition.py:481-539]()

### Position Update Process (update_pos)

When a trade execution is received, `update_pos()` modifies the volumes and recalculates costs. It uses `towards` (direction) to determine the logic branch.

| Towards | Action | Impacted Fields |
|---------|--------|-----------------|
| `BUY` | Open Long (Stock/Future) | `volume_long_today` ↑, `open_cost_long` ↑ |
| `SELL` | Close Long (Stock) | `volume_long_his` ↓ |
| `SELL_OPEN` | Open Short (Future) | `volume_short_today` ↑, `margin_short` ↑ |
| `BUY_CLOSE` | Close Short (Future) | `volume_short_his` ↓ (FIFO) or `volume_short_today` ↓ |

Sources: [QUANTAXIS/QAMarket/QAPosition.py:563-797]()

### End-of-Day Settlement

The `settle()` method performs the transition from one trading day to the next.

1.  **Volume Migration**: Today's volumes are added to historical volumes: `self.volume_long_his += self.volume_long_today` [QUANTAXIS/QAMarket/QAPosition.py:802-803]().
2.  **Reset Today**: Today's volume and frozen counters are reset to 0 [QUANTAXIS/QAMarket/QAPosition.py:804-807]().
3.  **Price Carryover**: `position_price` is updated to the last known price for the next day's mark-to-market [QUANTAXIS/QAMarket/QAPosition.py:808]().

Sources: [QUANTAXIS/QAMarket/QAPosition.py:801-809]()

## Integration with QIFI Protocol

The `QA_Position` class is the granular data provider for the `QIFI_Account`.

### QIFI Data Flow

```mermaid
flowchart LR
    subgraph "Execution"
        QA_Order["QA_Order"] -- "Deal" --> QIFIAcc["QIFI_Account"]
    end

    subgraph "Position Logic"
        QIFIAcc -- "update_pos()" --> QAPos["QA_Position"]
        QAPos -- "on_price_change()" --> QAPos
    end

    subgraph "Persistence"
        QIFIAcc -- "save_ck()" --> CK[(ClickHouse)]
        QAPos -- "save_position()" --> Mongo[(MongoDB)]
    end
```

Sources: [QUANTAXIS/QIFI/QifiAccount.py:574-582](), [QUANTAXIS/QIFI/QifiAccount.py:147-154](), [QUANTAXIS/QASU/save_position.py:21-26]()

### Position Data Formats

- **Static Message**: Used for persistence and basic UI. It includes raw volumes and costs [QUANTAXIS/QAMarket/QAPosition.py:326-383]().
- **QIFI Message**: A protocol-compliant dictionary including calculated floating P/L and current market value, suitable for real-time dashboards [QUANTAXIS/QAMarket/QAPosition.py:384-444]().

## Backtesting Integration

In factor backtesting via `QAFeatureBacktest`, positions are updated manually using `account.on_price_change()` and `account.settle()` within the trade loop to simulate daily mark-to-market and settlement [QUANTAXIS/QAFactor/featurebacktest.py:150-156]().

Sources: [QUANTAXIS/QAFactor/featurebacktest.py:16-53](), [QUANTAXIS/QAFactor/featurebacktest.py:150-156]()

---

# Page: QIFI Protocol

# QIFI Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QADataBridge/__init__.py](QUANTAXIS/QADataBridge/__init__.py)
- [QUANTAXIS/QADataBridge/arrow_converter.py](QUANTAXIS/QADataBridge/arrow_converter.py)
- [QUANTAXIS/QADataBridge/shared_memory.py](QUANTAXIS/QADataBridge/shared_memory.py)
- [QUANTAXIS/QAFactor/featurebacktest.py](QUANTAXIS/QAFactor/featurebacktest.py)
- [QUANTAXIS/QAFetch/QAClickhouse.py](QUANTAXIS/QAFetch/QAClickhouse.py)
- [QUANTAXIS/QAMarket/QAPosition.py](QUANTAXIS/QAMarket/QAPosition.py)
- [QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md](QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md)
- [QUANTAXIS/QARSBridge/__init__.py](QUANTAXIS/QARSBridge/__init__.py)
- [QUANTAXIS/QARSBridge/qars_account.py](QUANTAXIS/QARSBridge/qars_account.py)
- [QUANTAXIS/QARSBridge/qars_backtest.py](QUANTAXIS/QARSBridge/qars_backtest.py)
- [QUANTAXIS/QASU/save_strategy.py](QUANTAXIS/QASU/save_strategy.py)
- [QUANTAXIS/QASchedule/__init__.py](QUANTAXIS/QASchedule/__init__.py)
- [QUANTAXIS/QASchedule/schedulefunc.py](QUANTAXIS/QASchedule/schedulefunc.py)
- [QUANTAXIS/QASetting/QALocalize.py](QUANTAXIS/QASetting/QALocalize.py)
- [QUANTAXIS/QASetting/__init__.py](QUANTAXIS/QASetting/__init__.py)
- [QUANTAXIS/QASetting/cache.py](QUANTAXIS/QASetting/cache.py)
- [QUANTAXIS/QASetting/executor.py](QUANTAXIS/QASetting/executor.py)
- [QUANTAXIS/QIFI/QifiAccount.py](QUANTAXIS/QIFI/QifiAccount.py)
- [QUANTAXIS/QIFI/QifiManager.py](QUANTAXIS/QIFI/QifiManager.py)
- [QUANTAXIS/QIFI/qifi.md](QUANTAXIS/QIFI/qifi.md)
- [QUANTAXIS/QIFI/qifi.sql](QUANTAXIS/QIFI/qifi.sql)
- [QUANTAXIS/QIFI/qifisql.py](QUANTAXIS/QIFI/qifisql.py)
- [examples/qifiaccountexample.py](examples/qifiaccountexample.py)
- [examples/test_ckread_qifi.py](examples/test_ckread_qifi.py)

</details>



The QIFI (QUANTAXIS Interactive Financial Interface) Protocol is a standardized communication interface that enables seamless interaction between trading strategies and account implementations. It decouples trading logic from the underlying execution and storage backends, supporting both stock and futures markets through a unified JSON-compatible message format.

## Purpose and Scope

The QIFI Protocol standardizes the representation of financial entities including accounts, positions, orders, and trades. It allows a single strategy to transition from backtesting to paper trading or live execution by simply swapping the `QIFI_Account` implementation or its backend (MongoDB vs. ClickHouse).

For information on Position Management, see [Position Management](#3.1).

Sources: [QUANTAXIS/QIFI/QifiAccount.py:41-54](), [QUANTAXIS/QIFI/qifi.md:1-10]()

## Protocol Architecture

The protocol serves as the bridge between the **Natural Language Space** of trading operations (Buy, Sell, Settle) and the **Code Entity Space** of persistence and analysis.

```mermaid
flowchart TB
    subgraph "Trading Strategy Space"
        Strategy["QAStrategyCtaBase / QAFeatureBacktest"]
    end
    
    subgraph "QIFI Protocol Entities"
        AccountObj["QIFI_Account"]
        PosObj["QA_Position"]
        ManagerObj["QA_QIFIMANAGER"]
    end
    
    subgraph "Persistence Space"
        MongoDB[("MongoDB (QAREALTIME / quantaxis)")]
        ClickHouse[("ClickHouse (qifi database)")]
    end
    
    subgraph "High Performance Space"
        QARSBridge["QARSBridge (Rust)"]
        RustAccount["qars3::QA_QIFIAccount"]
    end
    
    Strategy -- "send_order()" --> AccountObj
    AccountObj -- "update" --> PosObj
    AccountObj -- "sync() / save_ck()" --> MongoDB
    AccountObj -- "save_ck()" --> ClickHouse
    
    ManagerObj -- "get_historyassets()" --> MongoDB
    
    Strategy -- "if has_qars_support()" --> QARSBridge
    QARSBridge -- "wraps" --> RustAccount
```

Sources: [QUANTAXIS/QIFI/QifiAccount.py:35-145](), [QUANTAXIS/QARSBridge/__init__.py:11-30](), [QUANTAXIS/QAFactor/featurebacktest.py:47-54]()

## Core Components

### QIFI_Account Class
The `QIFI_Account` class implements the protocol's lifecycle. It handles the transition of orders to trades and the resulting impact on positions and cash.

| Function | Description | Source |
| :--- | :--- | :--- |
| `initial()` | Loads account state from DB and prepares for trading. | [QifiAccount.py:114-144]() |
| `send_order()` | Creates an order message and updates frozen capital/volume. | [QifiAccount.py:432-510]() |
| `make_deal()` | Executes an order, updates positions, and calculates realized PNL. | [QifiAccount.py:530-580]() |
| `settle()` | Performs end-of-day settlement, transfers today's volume to yesterday. | [QifiAccount.py:730-760]() |
| `on_price_change()` | Updates floating PNL based on latest market prices. | [QifiAccount.py:680-710]() |

### Data Flow: Order to Position
The following diagram illustrates how the `QIFI_Account` class interacts with `QA_Position` to maintain the account state.

```mermaid
sequenceDiagram
    participant S as Strategy
    participant A as QIFI_Account
    participant P as QA_Position
    participant DB as MongoDB/ClickHouse

    S->>A: send_order(code, amount, price, towards)
    A->>P: update frozen volume/money
    A->>DB: sync() state
    
    Note over A,P: Market fills order
    
    S->>A: make_deal(order)
    A->>P: update_pos(price, amount)
    P->>P: calculate cost/margin
    A->>DB: save_ck() / sync()
```

Sources: [QUANTAXIS/QAMarket/QAPosition.py:17-67](), [QUANTAXIS/QIFI/QifiAccount.py:530-580]()

## Performance Optimization: QARSBridge

For high-frequency backtesting or large-scale portfolio management, QUANTAXIS provides `QARSBridge`, a Rust-accelerated implementation of the QIFI protocol.

- **Acceleration**: Account operations are approximately 100x faster than the pure Python implementation.
- **Compatibility**: `QARSAccount` is designed to be a drop-in replacement for `QIFI_Account`.
- **Fallback**: If the `qars3` Rust binary is not found, the system automatically falls back to the Python `QIFI_Account`.

Sources: [QUANTAXIS/QARSBridge/__init__.py:35-55](), [QUANTAXIS/QARSBridge/qars_account.py:20-61]()

## Persistence Backends

### ClickHouse (High-Performance Analytics)
QIFI supports ClickHouse for storing large volumes of historical trade data. The `save_ck()` method flattens the account object into relational tables.

| Table Name | Entity Mapped | Source |
| :--- | :--- | :--- |
| `qifi.accounts` | Financial state (balance, margin, available) | [QifiAccount.py:148-155]() |
| `qifi.positions` | Current holdings and costs | [QifiAccount.py:148-155]() |
| `qifi.orders` | Order history and status | [QifiAccount.py:148-155]() |
| `qifi.trades` | Execution details | [QifiAccount.py:148-155]() |

Sources: [QUANTAXIS/QIFI/QifiAccount.py:147-155](), [QUANTAXIS/QAFetch/QAClickhouse.py:21-30]()

### MongoDB (Real-time State)
In `SIM` or `REAL` models, QIFI uses MongoDB for real-time state synchronization. The `sync()` method persists the entire account dictionary to the `QAREALTIME` database.

Sources: [QUANTAXIS/QIFI/QifiAccount.py:127-133](), [QUANTAXIS/QIFI/QifiAccount.py:403-419]()

## Historical Analysis: QA_QIFIMANAGER

The `QA_QIFIMANAGER` class is used to reconstruct and analyze account performance from persisted QIFI data.

- **`get_historyassets()`**: Retrieves the time-series of account balance for equity curve plotting. [QifiManager.py:97-111]()
- **`get_historytrade()`**: Aggregates all trades across the account's history. [QifiManager.py:113-123]()
- **Pyfolio Integration**: Directly supports `create_returns_tear_sheet` for professional risk analysis. [QifiManager.py:135-138]()

Sources: [QUANTAXIS/QIFI/QifiManager.py:28-54](), [QUANTAXIS/QIFI/QifiManager.py:152-184]()

## Example Implementation

A typical workflow using `QIFI_Account` with a ClickHouse backend:

```python
from QUANTAXIS.QIFI.QifiAccount import QIFI_Account

# 1. Initialize Account
account = QIFI_Account(
    username='test_user', 
    model='BACKTEST', 
    dbname='ck'
)
account.initial()

# 2. Execute Strategy Logic
order = account.send_order("000001", 200, 20.5, 1, datetime='2023-01-01')
account.make_deal(order)

# 3. Daily Settlement
account.settle()

# 4. Persistence
account.save_ck()
```

Sources: [examples/qifiaccountexample.py:1-38](), [QUANTAXIS/QAFactor/featurebacktest.py:100-115]()

---

# Page: Market and Trading System

# Market and Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAAnalysis/QAAnalysis_block.py](QUANTAXIS/QAAnalysis/QAAnalysis_block.py)
- [QUANTAXIS/QAEngine/QAEvent.py](QUANTAXIS/QAEngine/QAEvent.py)
- [QUANTAXIS/QAEngine/QATask.py](QUANTAXIS/QAEngine/QATask.py)
- [QUANTAXIS/QAEngine/QAThreadEngine.py](QUANTAXIS/QAEngine/QAThreadEngine.py)
- [QUANTAXIS/QAEngine/__init__.py](QUANTAXIS/QAEngine/__init__.py)
- [QUANTAXIS/QAFetch/Fetcher.py](QUANTAXIS/QAFetch/Fetcher.py)
- [QUANTAXIS/QAMarket/QAOrder.py](QUANTAXIS/QAMarket/QAOrder.py)
- [QUANTAXIS/QAMarket/__init__.py](QUANTAXIS/QAMarket/__init__.py)
- [QUANTAXIS/QAPubSub/__init__.py](QUANTAXIS/QAPubSub/__init__.py)
- [QUANTAXIS/QAPubSub/base.py](QUANTAXIS/QAPubSub/base.py)
- [QUANTAXIS/QAPubSub/consumer.py](QUANTAXIS/QAPubSub/consumer.py)
- [QUANTAXIS/QAPubSub/debugtoool.py](QUANTAXIS/QAPubSub/debugtoool.py)
- [QUANTAXIS/QAPubSub/declaters.py](QUANTAXIS/QAPubSub/declaters.py)
- [QUANTAXIS/QAPubSub/producer.py](QUANTAXIS/QAPubSub/producer.py)
- [QUANTAXIS/QAPubSub/setting.py](QUANTAXIS/QAPubSub/setting.py)
- [QUANTAXIS/QAUtil/QAParameter.py](QUANTAXIS/QAUtil/QAParameter.py)
- [scripts/test_backward_compatibility.py](scripts/test_backward_compatibility.py)

</details>



The Market and Trading System is the core component in QUANTAXIS that handles order management, broker integration, and market simulation. This system facilitates the execution of trading operations and maintains the state of orders throughout their lifecycle. For information about performance analysis of trades, see [Analysis and Backtesting](#6).

## System Overview

The Market and Trading System consists of several key components that work together to enable trading operations:

```mermaid
flowchart TD
    subgraph "Order Management"
        QA_Order["QA_Order"]
        QA_OrderQueue["QA_OrderQueue"]
    end
    
    subgraph "Market System"
        QA_Market["QA_Market"]
        QA_Broker["QA_Broker"]
        QA_Dealer["QA_Dealer"]
    end
    
    subgraph "Engine System"
        QA_Engine["QA_Engine"]
        QA_Thread["QA_Thread"]
        QA_Task["QA_Task"]
        QA_Event["QA_Event"]
    end
    
    subgraph "Persistence Layer"
        QA_SU_save_order["QA_SU_save_order"]
        QA_SU_save_deal["QA_SU_save_deal"]
        QA_SU_save_order_queue["QA_SU_save_order_queue"]
        MongoDB["MongoDB"]
    end
    
    QA_Order -- "Managed by" --> QA_OrderQueue
    QA_OrderQueue -- "Sent to" --> QA_Market
    QA_Market -- "Routes to" --> QA_Broker
    QA_Broker -- "Matches with" --> QA_Dealer
    
    QA_Market -- "Uses" --> QA_Engine
    QA_Engine -- "Manages" --> QA_Thread
    QA_Thread -- "Processes" --> QA_Task
    QA_Task -- "Contains" --> QA_Event
    
    QA_OrderQueue -- "Persisted via" --> QA_SU_save_order_queue
    QA_Order -- "Persisted via" --> QA_SU_save_order
    QA_Dealer -- "Generates deals persisted via" --> QA_SU_save_deal
    
    QA_SU_save_order -- "Saves to" --> MongoDB
    QA_SU_save_deal -- "Saves to" --> MongoDB
    QA_SU_save_order_queue -- "Saves to" --> MongoDB
```

Sources: 
- [QUANTAXIS/QAMarket/QAOrder.py:68-147]()
- [QUANTAXIS/QAMarket/QAOrder.py:180-210]()
- [QUANTAXIS/QAEngine/QAThreadEngine.py:131-218]()
- [QUANTAXIS/QAMarket/__init__.py:127-153]()

## Order Management

The order management component is responsible for defining and tracking orders throughout their lifecycle. It utilizes the QIFI protocol standards to ensure compatibility across different execution environments.

### QA_Order Class

The `QA_Order` class is the fundamental building block of the trading system, representing a trade instruction. Each order is initialized with parameters like price, amount, and market type, and it maintains its own internal state machine.

```mermaid
classDiagram
    class QA_Order {
        +price: float
        +date: str
        +datetime: str
        +sending_time: str
        +trade_time: list
        +amount: float
        +trade_amount: float
        +cancel_amount: float
        +towards: int
        +code: str
        +user_cookie: str
        +account_cookie: str
        +order_id: str
        +status: str
        +direction: str
        +offset: str
        +market_preset: dict
    }
```

Sources:
- [QUANTAXIS/QAMarket/QAOrder.py:68-147]()
- [QUANTAXIS/QAMarket/QAOrder.py:149-215]()

An order can have various properties defining its behavior, many of which are standardized in `QAParameter.py`:

| Property | Description | Code Reference |
|----------|-------------|----------------|
| `price` | The price at which the order is placed | [QUANTAXIS/QAMarket/QAOrder.py:149-149]() |
| `amount` | The quantity of the asset to be traded | [QUANTAXIS/QAMarket/QAOrder.py:167-167]() |
| `towards` | The direction of the order (buy/sell/open/close) | [QUANTAXIS/QAUtil/QAParameter.py:31-54]() |
| `order_model` | The execution model (LIMIT, MARKET, etc.) | [QUANTAXIS/QAUtil/QAParameter.py:102-121]() |
| `status` | Current status of the order | [QUANTAXIS/QAUtil/QAParameter.py:124-158]() |
| `market_type` | Market category (STOCK_CN, FUTURE_CN, etc.) | [QUANTAXIS/QAUtil/QAParameter.py:219-247]() |

### Order States and Lifecycle

Orders transition through various states, from creation to settlement. For a detailed breakdown of the lifecycle and logic, see [Order System](#4.1).

```mermaid
stateDiagram-v2
    [*] --> NEW: NEW
    NEW --> QUEUED: QUEUED
    QUEUED --> SUCCESS_PART: SUCCESS_PART
    QUEUED --> SUCCESS_ALL: SUCCESS_ALL
    QUEUED --> CANCEL_ALL: CANCEL_ALL
    SUCCESS_PART --> CANCEL_PART: CANCEL_PART
    SUCCESS_PART --> SUCCESS_ALL: SUCCESS_ALL
    SUCCESS_ALL --> SETTLED: SETTLED
    CANCEL_ALL --> SETTLED: SETTLED
    CANCEL_PART --> SETTLED: SETTLED
    NEW --> FAILED: FAILED
    FAILED --> [*]
    SETTLED --> [*]
```

Sources:
- [QUANTAXIS/QAMarket/QAOrder.py:139-147]()
- [QUANTAXIS/QAUtil/QAParameter.py:124-158]()

## Asynchronous Execution Engine

The Market and Trading System is powered by a thread-based engine (`QAEngine`) that enables asynchronous task distribution and execution.

### Threading Architecture

The engine architecture allows for specialized kernels (threads) to handle different aspects of the trading system (e.g., a dedicated thread for order matching, another for market data).

```mermaid
classDiagram
    class QA_Thread {
        +queue: Queue
        +run()
        +put(task)
        +stop()
    }
    
    class QA_Engine {
        +kernels_dict: dict
        +create_kernel(name)
        +run_job(task)
    }
    
    class QA_Task {
        +worker: QA_Worker
        +event: QA_Event
        +do()
    }
    
    class QA_Worker {
        <<interface>>
        +run(event)
    }
    
    QA_Engine --|> QA_Thread
    QA_Engine "1" *-- "n" QA_Thread : manages
    QA_Thread "1" o-- "n" QA_Task : queue
    QA_Task --> QA_Worker : executes
```

Sources:
- [QUANTAXIS/QAEngine/QAThreadEngine.py:36-129]()
- [QUANTAXIS/QAEngine/QAThreadEngine.py:131-185]()
- [QUANTAXIS/QAEngine/QAEvent.py:31-52]()
- [QUANTAXIS/QAEngine/QATask.py:28-50]()

For a deep dive into the task scheduling and real-time messaging via RabbitMQ, see [Thread Engine](#4.2).

## Strategy and Web Interface

Trading logic is encapsulated within strategy base classes, while a web server provides external access to the Order Management System (OMS).

*   **Strategy Framework**: Provides base classes like `QAStrategyCtaBase` for implementing trading logic that interacts with the `QA_Account` and `QA_Market`.
*   **Web Server**: A Tornado-based server (`QAWebServer`) that handles QIFI protocol requests, command execution, and real-time monitoring.

For implementation details on strategies and the web interface, see [Strategy Framework and Web Server](#4.3).

## Market Data Integration

The trading system relies on the `QA_Fetcher` gateway to retrieve market data for order validation and backtesting. It supports a hybrid `DATASOURCE.AUTO` mode that prioritizes local MongoDB data and falls back to online sources like TDX.

Sources:
- [QUANTAXIS/QAFetch/Fetcher.py:61-96]()
- [QUANTAXIS/QAFetch/Fetcher.py:125-174]()

## Real-time Messaging (Pub/Sub)

QUANTAXIS uses a RabbitMQ-based Pub/Sub system to broadcast order updates and market events across distributed components. The `base_ps` class provides the foundation for producers and consumers to communicate using the `QAPubSub` infrastructure.

Sources:
- [QUANTAXIS/QAPubSub/base.py:14-53]()
- [QUANTAXIS/QAPubSub/setting.py:3-6]()

---

# Page: Order System

# Order System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAFetch/Fetcher.py](QUANTAXIS/QAFetch/Fetcher.py)
- [QUANTAXIS/QAMarket/QAOrder.py](QUANTAXIS/QAMarket/QAOrder.py)
- [QUANTAXIS/QAMarket/__init__.py](QUANTAXIS/QAMarket/__init__.py)
- [QUANTAXIS/QASU/save_orderhandler.py](QUANTAXIS/QASU/save_orderhandler.py)
- [QUANTAXIS/QAUtil/QAParameter.py](QUANTAXIS/QAUtil/QAParameter.py)

</details>



The Order System is a critical component of QUANTAXIS that manages the creation, execution, and monitoring of trading orders. It provides a standardized way to represent orders across different markets and trading scenarios, from simple stock trading to complex futures contracts. This page documents the design and implementation of the order infrastructure, which serves as the intermediary between account management and market execution.

## 1. Order Structure and Components

The Order System consists of two primary classes:
- `QA_Order`: Represents an individual order with its properties and methods [QUANTAXIS/QAMarket/QAOrder.py:68-71]().
- `QA_OrderQueue`: Manages collections of orders throughout their lifecycle [QUANTAXIS/QAMarket/QAOrder.py:694-697]().

### 1.1 Order Class Structure

The `QA_Order` class encapsulates all information related to a single trading order. It includes market metadata such as `market_preset` to handle contract-specific details like price ticks and multipliers [QUANTAXIS/QAMarket/QAOrder.py:187-187]().

```mermaid
classDiagram
    class QA_Order {
        +string order_id
        +float price
        +string datetime
        +string date
        +list trade_time
        +int amount
        +int trade_amount
        +int cancel_amount
        +int towards
        +string code
        +string account_cookie
        +string order_model
        +string status
        +float trade_price
        +dict market_preset
        +create()
        +cancel()
        +failed()
        +trade()
        +settle()
        +to_dict()
        +to_qifi()
    }
```
Sources: [QUANTAXIS/QAMarket/QAOrder.py:68-102](), [QUANTAXIS/QAMarket/QAOrder.py:148-198]()

### 1.2 Order Properties and Logic

Each `QA_Order` instance tracks execution details and costs. It calculates direction (BUY/SELL) and offset (OPEN/CLOSE) based on the `towards` parameter [QUANTAXIS/QAMarket/QAOrder.py:204-213]().

| Property | Description | Source |
|----------|-------------|--------|
| `commission_coeff` | Fee rate (default 0.00025) | [QUANTAXIS/QAMarket/QAOrder.py:96-96]() |
| `tax_coeff` | Stamp tax rate (default 0.001) | [QUANTAXIS/QAMarket/QAOrder.py:97-97]() |
| `order_model` | Execution logic (LIMIT, MARKET, etc.) | [QUANTAXIS/QAMarket/QAOrder.py:178-178]() |
| `trade_id` | List of execution IDs for this order | [QUANTAXIS/QAMarket/QAOrder.py:186-186]() |
| `market_preset` | Metadata from `MARKET_PRESET` | [QUANTAXIS/QAMarket/QAOrder.py:187-187]() |

## 2. Order Lifecycle and Status Transitions

Orders in QUANTAXIS follow a state-machine pattern [QUANTAXIS/QAMarket/QAOrder.py:136-137](), transitioning through statuses defined in `ORDER_STATUS` [QUANTAXIS/QAUtil/QAParameter.py:124-158]().

### 2.1 Order Status States

```mermaid
flowchart TD
    subgraph "Order Status Flow (QA_Order._status)"
        NEW["NEW ('new')"] --> QUEUED["QUEUED ('queued')"]
        QUEUED --> SUCCESS_ALL["SUCCESS_ALL ('success_all')"]
        QUEUED --> SUCCESS_PART["SUCCESS_PART ('success_part')"]
        QUEUED --> CANCEL_ALL["CANCEL_ALL ('cancel_all')"]
        SUCCESS_PART --> CANCEL_PART["CANCEL_PART ('cancel_part')"]
        QUEUED --> NEXT["NEXT ('next')"]
        QUEUED --> FAILED["FAILED ('failed')"]
        SUCCESS_ALL --> SETTLED["SETTLED ('settled')"]
        SUCCESS_PART --> SETTLED
        CANCEL_ALL --> SETTLED
        CANCEL_PART --> SETTLED
        FAILED --> SETTLED
    end
```
Sources: [QUANTAXIS/QAUtil/QAParameter.py:149-158](), [QUANTAXIS/QAMarket/QAOrder.py:139-147]()

### 2.2 Order Status Transitions

The `QA_Order` class implements methods to manage these status transitions:

1.  **Queued** (`queued()`): Marks the order as waiting in the broker's queue [QUANTAXIS/QAMarket/QAOrder.py:359-366]().
2.  **Trade** (`trade()`): Records execution. If `trade_amount` equals total `amount`, status becomes `SUCCESS_ALL`; otherwise `SUCCESS_PART` [QUANTAXIS/QAMarket/QAOrder.py:387-415]().
3.  **Cancel** (`cancel()`): Updates `cancel_amount`. Status becomes `CANCEL_ALL` or `CANCEL_PART` based on previous trades [QUANTAXIS/QAMarket/QAOrder.py:417-438]().
4.  **Settle** (`settle()`): Finalizes the order for the trading day [QUANTAXIS/QAMarket/QAOrder.py:456-463]().

## 3. Order Queue Management

The `QA_OrderQueue` class manages active and historical orders for an account.

```mermaid
classDiagram
    class QA_OrderQueue {
        +dict order_list
        +dict deal_list
        +insert_order(order)
        +update_order(order)
        +settle()
    }
    QA_OrderQueue "1" --* "n" QA_Order : "contains"
```
Sources: [QUANTAXIS/QAMarket/QAOrder.py:694-712]()

The queue provides filtered views of orders:
- `pending`: Orders with status `QUEUED`, `NEXT`, or `SUCCESS_PART` [QUANTAXIS/QAMarket/QAOrder.py:728-742]().
- `untrade`: Orders that have not seen any execution [QUANTAXIS/QAMarket/QAOrder.py:765-771]().

## 4. Commission and Tax Calculation

QUANTAXIS handles fee calculation differently for stocks and futures, primarily through the `QA_Order.trade()` method.

- **Stocks**: Commission is calculated based on `trade_amount * trade_price * commission_coeff`. Stamp tax (`tax_coeff`) is typically applied to SELL orders [QUANTAXIS/QAMarket/QAOrder.py:96-97]().
- **Futures**: Fees are derived from `MARKET_PRESET`, which includes `unit_table` (contract multiplier) and specific fee rates per contract [QUANTAXIS/QAMarket/QAOrder.py:187-187]().

Sources: [QUANTAXIS/QAMarket/QAOrder.py:96-97](), [QUANTAXIS/QAMarket/market_preset.py:29-29]()

## 5. Protocols and Interoperability

The Order System acts as a translation layer between various trading protocols.

### 5.1 QIFI and OTG Protocol Translation
The `QA_Order` class provides methods to serialize itself into different formats:
- `to_qifi()`: Converts the order to a QIFI-compliant dictionary for cross-language interoperability [QUANTAXIS/QAMarket/QAOrder.py:644-681]().
- `to_otgdict()`: Converts to the OTG (Open Trade Gateway) protocol [QUANTAXIS/QAMarket/QAOrder.py:545-585]().
- `from_otgformat()`: A static method to reconstruct a `QA_Order` from OTG data [QUANTAXIS/QAMarket/QAOrder.py:683-692]().

### 5.2 Unified Data Gateway: QA_Fetcher
The `QA_Fetcher` class serves as the unified interface for retrieving market data required to validate or simulate orders [QUANTAXIS/QAFetch/Fetcher.py:61-61](). It supports:
- **Real-time Data**: via `QA_get_realtime()` [QUANTAXIS/QAFetch/Fetcher.py:112-112]().
- **Tick Data**: via `QA_get_tick()` [QUANTAXIS/QAFetch/Fetcher.py:100-100]().
- **Hybrid Fetching**: `QA_quotation_adv()` can automatically switch between MongoDB and TDX [QUANTAXIS/QAFetch/Fetcher.py:125-141]().

## 6. Persistence Logic

Orders and deals are persisted to MongoDB using `save_orderhandler.py`.

- `QA_SU_save_order()`: Upserts orders into the `order` collection, indexed by `account_cookie` and `realorder_id` [QUANTAXIS/QASU/save_orderhandler.py:31-67]().
- `QA_SU_save_deal()`: Inserts execution records into the `deal` collection [QUANTAXIS/QASU/save_orderhandler.py:70-96]().
- `QA_SU_save_order_queue()`: Iterates through a `QA_OrderQueue` and saves every order object [QUANTAXIS/QASU/save_orderhandler.py:99-128]().

Sources: [QUANTAXIS/QASU/save_orderhandler.py:43-49](), [QUANTAXIS/QASU/save_orderhandler.py:84-90](), [QUANTAXIS/QASU/save_orderhandler.py:109-115]()

## 7. Code Mapping: NL to Entities

The following diagram maps natural language concepts to the specific code entities in the QUANTAXIS Order System.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Direction["Order Direction"]
        Status["Order Status"]
        Storage["Order Storage"]
        Logic["Order Logic"]
    end

    subgraph "Code Entity Space"
        Direction --> ORDER_DIRECTION["QAUtil.QAParameter.ORDER_DIRECTION"]
        Status --> ORDER_STATUS["QAUtil.QAParameter.ORDER_STATUS"]
        Storage --> QA_SU_save_order["QASU.save_orderhandler.QA_SU_save_order"]
        Logic --> QA_Order["QAMarket.QAOrder.QA_Order"]
        Logic --> QA_OrderQueue["QAMarket.QAOrder.QA_OrderQueue"]
    end
```
Sources: [QUANTAXIS/QAUtil/QAParameter.py:31-31](), [QUANTAXIS/QAUtil/QAParameter.py:124-124](), [QUANTAXIS/QASU/save_orderhandler.py:31-31](), [QUANTAXIS/QAMarket/QAOrder.py:68-68](), [QUANTAXIS/QAMarket/QAOrder.py:694-694]()

---

# Page: Thread Engine

# Thread Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAAnalysis/QAAnalysis_block.py](QUANTAXIS/QAAnalysis/QAAnalysis_block.py)
- [QUANTAXIS/QACmd/runner.py](QUANTAXIS/QACmd/runner.py)
- [QUANTAXIS/QAEngine/QAAsyncSchedule.py](QUANTAXIS/QAEngine/QAAsyncSchedule.py)
- [QUANTAXIS/QAEngine/QAAsyncThread.py](QUANTAXIS/QAEngine/QAAsyncThread.py)
- [QUANTAXIS/QAEngine/QAEvent.py](QUANTAXIS/QAEngine/QAEvent.py)
- [QUANTAXIS/QAEngine/QATask.py](QUANTAXIS/QAEngine/QATask.py)
- [QUANTAXIS/QAEngine/QAThreadEngine.py](QUANTAXIS/QAEngine/QAThreadEngine.py)
- [QUANTAXIS/QAEngine/__init__.py](QUANTAXIS/QAEngine/__init__.py)
- [QUANTAXIS/QAFetch/QABaostock.py](QUANTAXIS/QAFetch/QABaostock.py)
- [QUANTAXIS/QAPubSub/__init__.py](QUANTAXIS/QAPubSub/__init__.py)
- [QUANTAXIS/QAPubSub/base.py](QUANTAXIS/QAPubSub/base.py)
- [QUANTAXIS/QAPubSub/consumer.py](QUANTAXIS/QAPubSub/consumer.py)
- [QUANTAXIS/QAPubSub/debugtoool.py](QUANTAXIS/QAPubSub/debugtoool.py)
- [QUANTAXIS/QAPubSub/declaters.py](QUANTAXIS/QAPubSub/declaters.py)
- [QUANTAXIS/QAPubSub/producer.py](QUANTAXIS/QAPubSub/producer.py)
- [QUANTAXIS/QAPubSub/setting.py](QUANTAXIS/QAPubSub/setting.py)
- [scripts/test_backward_compatibility.py](scripts/test_backward_compatibility.py)

</details>



The Thread Engine is the asynchronous task execution framework that powers QUANTAXIS's market operations, order handling, and data processing. It provides a standardized way to execute tasks in separate threads, improving system responsiveness by preventing long-running operations from blocking the main thread.

## 1. Architecture Overview

The Thread Engine consists of several key components that work together to provide an asynchronous execution framework. At its core, it uses Python's native threading library with additional queue-based task management and an `asyncio` extension for modern asynchronous scheduling.

### Thread Engine Architecture

```mermaid
graph TD
    subgraph "Thread Engine Components"
        QA_Thread["QA_Thread"]
        QA_Engine["QA_Engine"]
        QA_Task["QA_Task"]
        QA_Event["QA_Event"]
        QA_Worker["QA_Worker (Abstract)"]
    end

    subgraph "Async Extensions"
        QA_AsyncThread["QA_AsyncThread"]
        QA_AsyncScheduler["QA_AsyncScheduler"]
        QA_AsyncTask["QA_AsyncTask"]
    end

    subgraph "Implementation Examples"
        QA_Broker["QA_Broker"]
        QA_Account["QA_Account"]
        QA_OrderHandler["QA_OrderHandler"]
    end

    QA_Engine -->|"manages"| QA_Thread
    QA_Thread -->|"executes"| QA_Task
    QA_Task -->|"contains"| QA_Event
    QA_Task -->|"invokes"| QA_Worker

    QA_Worker -.->|"implemented by"| QA_Broker
    QA_Worker -.->|"implemented by"| QA_Account
    QA_Worker -.->|"implemented by"| QA_OrderHandler

    QA_AsyncThread -->|"uses"| QA_AsyncQueue["janus.Queue"]
    QA_AsyncScheduler -->|"manages"| QA_AsyncTask
```

Sources: [QUANTAXIS/QAEngine/QAThreadEngine.py:36-160](), [QUANTAXIS/QAEngine/QAEvent.py:31-47](), [QUANTAXIS/QAEngine/QATask.py:28-59](), [QUANTAXIS/QAEngine/QAAsyncThread.py:11-35](), [QUANTAXIS/QAEngine/QAAsyncSchedule.py:9-19]()

### Task Execution Flow

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Engine as QA_Engine
    participant Thread as QA_Thread
    participant Worker as QA_Worker
    
    Main->>Engine: run_job(QA_Task)
    Engine->>Thread: Find kernel in kernels_dict
    Engine->>Thread: put(task) into self.queue
    Thread->>Thread: run() loop: get() from queue
    Thread->>Worker: _task.do() -> worker.run(event)
    Worker-->>Thread: Return result
    Thread->>Thread: task.callback(res) if callback
```

Sources: [QUANTAXIS/QAEngine/QAThreadEngine.py:73-99](), [QUANTAXIS/QAEngine/QAThreadEngine.py:175-184](), [QUANTAXIS/QAEngine/QAThreadEngine.py:202-234](), [QUANTAXIS/QAEngine/QATask.py:46-49]()

## 2. Core Components

### 2.1 QA_Thread
`QA_Thread` is the basic building block, extending `threading.Thread` [QUANTAXIS/QAEngine/QAThreadEngine.py:36-52](). It maintains an internal `queue.Queue` [QUANTAXIS/QAEngine/QAThreadEngine.py:53]() and manages thread state using `threading.Event` flags for pausing (`__flag`) and running (`__running`) [QUANTAXIS/QAEngine/QAThreadEngine.py:55-58]().

### 2.2 QA_Engine
`QA_Engine` acts as a kernel manager. It maintains a `kernels_dict` [QUANTAXIS/QAEngine/QAThreadEngine.py:144]() where each entry is a named `QA_Thread`. It can route tasks to specific kernels via `run_job(task)` [QUANTAXIS/QAEngine/QAThreadEngine.py:175-184]() or execute them in its own thread if `task.engine` is None [QUANTAXIS/QAEngine/QAThreadEngine.py:215-225]().

### 2.3 QA_AsyncThread
A modern alternative using `asyncio` and `janus.Queue` for thread-safe communication between sync and async code [QUANTAXIS/QAEngine/QAAsyncThread.py:1-13](). It runs an `asyncio` event loop within a thread [QUANTAXIS/QAEngine/QAAsyncThread.py:37-44]() and processes events via `event_hadler` [QUANTAXIS/QAEngine/QAAsyncThread.py:46-47]().

### 2.4 QA_AsyncScheduler
Manages the lifecycle of multiple `QA_AsyncTask` objects. It provides concurrency control via a `limit` parameter (maximum active jobs) and a `pending_limit` for the waiting queue [QUANTAXIS/QAEngine/QAAsyncSchedule.py:10-20](). New jobs are spawned using `spawn(coro)` [QUANTAXIS/QAEngine/QAAsyncSchedule.py:64-76]().

## 3. Real-time Messaging (QAPubSub)

For real-time order flows and market data distribution, QUANTAXIS uses a RabbitMQ-based Pub/Sub system defined in `QAPubSub`.

### Pub/Sub Implementation
The system relies on `pika` to connect to RabbitMQ [QUANTAXIS/QAPubSub/base.py:3-31](). The `base_ps` class handles connection management, including credentials and heartbeat settings [QUANTAXIS/QAPubSub/base.py:16-35]().

| Component | Role | File Reference |
|-----------|------|----------------|
| `base_ps` | Base class for RabbitMQ connections | [QUANTAXIS/QAPubSub/base.py:14-16]() |
| `QARabbitMQResourceManager` | Unified resource manager for connections | [QUANTAXIS/QAPubSub/base.py:8-9]() |
| `qapubsub_ip` | Environment-configurable host (Default: localhost) | [QUANTAXIS/QAPubSub/setting.py:3]() |

### Context Management
Modern implementation supports the `with` statement for graceful resource cleanup, ensuring channels and connections are closed correctly [QUANTAXIS/QAPubSub/base.py:55-90]().

## 4. Code Entity Space Mapping

### Engine Task Distribution

```mermaid
graph LR
    subgraph "Code Entities (QAEngine)"
        QA_Engine["QA_Engine (QAThreadEngine.py)"]
        QA_Task["QA_Task (QATask.py)"]
        QA_Worker["QA_Worker (QAEvent.py)"]
        QA_Thread["QA_Thread (QAThreadEngine.py)"]
    end

    QA_Task -- "worker" --> QA_Worker
    QA_Engine -- "kernels_dict" --> QA_Thread
    QA_Engine -- "put(task)" --> QA_Thread
    QA_Thread -- "task.do()" --> QA_Worker
```

Sources: [QUANTAXIS/QAEngine/QAThreadEngine.py:144-162](), [QUANTAXIS/QAEngine/QATask.py:30-31](), [QUANTAXIS/QAEngine/QAThreadEngine.py:85]()

### Async Scheduling System

```mermaid
graph LR
    subgraph "Async Entities"
        Scheduler["QA_AsyncScheduler (QAAsyncSchedule.py)"]
        Task["QA_AsyncTask (QAAsyncTask.py)"]
        Queue["QA_AsyncQueue (janus)"]
        Loop["asyncio.new_event_loop()"]
    end

    Scheduler -- "spawn()" --> Task
    Scheduler -- "_pending" --> Queue
    Task -- "create_task" --> Loop
```

Sources: [QUANTAXIS/QAEngine/QAAsyncSchedule.py:17-19](), [QUANTAXIS/QAEngine/QAAsyncSchedule.py:64-67](), [QUANTAXIS/QAEngine/QAAsyncThread.py:12-13]()

## 5. Integration Summary

The Thread Engine serves as the backbone for:
1.  **Order Lifecycle**: Managing status transitions from `NEW` (100) to `SUCCESS_ALL` (200) or `FAILED` (600) asynchronously.
2.  **Market Operations**: Running `QA_Broker` and `QA_Dealer` logic without blocking strategy execution.
3.  **Real-time Data**: Using `QAPubSub` to stream RabbitMQ messages into the `QA_Engine` task queues for immediate processing.

Sources: [QUANTAXIS/QAEngine/QAThreadEngine.py:1-200](), [QUANTAXIS/QAPubSub/base.py:1-50](), [QUANTAXIS/QAEngine/QAAsyncSchedule.py:135-143]()

---

# Page: Strategy Framework and Web Server

# Strategy Framework and Web Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAStrategy/__init__.py](QUANTAXIS/QAStrategy/__init__.py)
- [QUANTAXIS/QAStrategy/qactabase.py](QUANTAXIS/QAStrategy/qactabase.py)
- [QUANTAXIS/QAStrategy/qamultibase.py](QUANTAXIS/QAStrategy/qamultibase.py)
- [QUANTAXIS/QAWebServer/__init__.py](QUANTAXIS/QAWebServer/__init__.py)
- [QUANTAXIS/QAWebServer/basehandles.py](QUANTAXIS/QAWebServer/basehandles.py)
- [QUANTAXIS/QAWebServer/commandhandler.py](QUANTAXIS/QAWebServer/commandhandler.py)
- [QUANTAXIS/QAWebServer/qifiserver.py](QUANTAXIS/QAWebServer/qifiserver.py)
- [QUANTAXIS/QAWebServer/schedulehandler.py](QUANTAXIS/QAWebServer/schedulehandler.py)
- [QUANTAXIS/QAWebServer/server.py](QUANTAXIS/QAWebServer/server.py)
- [QUANTAXIS/QIFI/__init__.py](QUANTAXIS/QIFI/__init__.py)
- [examples/scheduleserver.py](examples/scheduleserver.py)

</details>



The QUANTAXIS Strategy Framework provides a set of standardized base classes for developing trading algorithms across various markets and asset classes. These strategies are supported by a Tornado-based Web Server (`QAWebServer`) that facilitates remote command execution, task scheduling via MongoDB, and real-time account monitoring through the QIFI (QUANTAXIS Interactive Financial Interface) protocol.

## Strategy Framework Base Classes

The framework defines four primary strategy archetypes to handle different trading scenarios. These classes encapsulate common logic for data subscription, account synchronization, and order management [QUANTAXIS/QAStrategy/__init__.py:7-18]().

### Strategy Hierarchy

| Class | Purpose | Key Features |
| :--- | :--- | :--- |
| `QAStrategyCtaBase` | Single-target CTA research | Supports single or list of codes, automatic market detection (Stock/Future) [QUANTAXIS/QAStrategy/qactabase.py:27-35](). |
| `QAMultiBase` | Multi-target/Multi-market | Optimized for handling large portfolios and cross-market data streams [QUANTAXIS/QAStrategy/__init__.py:13](). |
| `QAHedgeBase` | Hedging and Arbitrage | Logic for pair trading and spread-based execution [QUANTAXIS/QAStrategy/__init__.py:15](). |
| `QAFactorBase` | Factor Factory | Base for quantitative factor-driven research and production [QUANTAXIS/QAStrategy/__init__.py:17](). |

### QAStrategyCtaBase Implementation
The `QAStrategyCtaBase` class serves as the foundation for most strategies. It manages connection parameters for both data and trade event buses (RabbitMQ/EventMQ) [QUANTAXIS/QAStrategy/qactabase.py:30-32]().

*   **Initialization**: Configures the `QIFI_Account` for position tracking and sets up RabbitMQ publishers for order routing (`QAORDER_ROUTER`) and account updates (`QAAccount`) [QUANTAXIS/QAStrategy/qactabase.py:150-158]().
*   **Execution Modes**: Supports `backtest` (historical simulation) and `sim` (real-time simulation/paper trading) [QUANTAXIS/QAStrategy/qactabase.py:127-181]().
*   **Data Flow**: In simulation mode, it subscribes to real-time topics and uses `on_sync` to broadcast account status changes [QUANTAXIS/QAStrategy/qactabase.py:120-124]().

**Sources:** [QUANTAXIS/QAStrategy/__init__.py:1-20](), [QUANTAXIS/QAStrategy/qactabase.py:27-186](), [QUANTAXIS/QAStrategy/qamultibase.py:25-36]()

## QAWebServer Architecture

The `QAWebServer` is a Tornado-based application that acts as the management gateway for the QUANTAXIS ecosystem [QUANTAXIS/QAWebServer/server.py:28-41](). It exposes REST and WebSocket endpoints for strategy control and monitoring.

### Core Handlers and Routing
The server routes requests to specialized handlers defined in `handlers` [QUANTAXIS/QAWebServer/server.py:61-77]():

| Route | Handler | Description |
| :--- | :--- | :--- |
| `/command/run` | `CommandHandler` | Executes shell commands asynchronously [QUANTAXIS/QAWebServer/commandhandler.py:26](). |
| `/command/runws` | `CommandHandlerWS` | WebSocket for streaming command output [QUANTAXIS/QAWebServer/commandhandler.py:50](). |
| `/scheduler/map` | `QASchedulerHandler` | Add/Remove scheduled jobs [QUANTAXIS/QAWebServer/schedulehandler.py:43](). |
| `/qifi` | `QAQIFI_Handler` | Access QIFI account history and PnL [QUANTAXIS/QAWebServer/qifiserver.py:6](). |

### Natural Language to Code Entity Mapping: Web Server

```mermaid
graph TD
    subgraph "Web Interface (External)"
        UI["User/Client Request"]
    end

    subgraph "QAWebServer (Code Entity Space)"
        SERVER["QAWebServer.server.main()"]
        APPS["tornado.web.Application"]
        
        subgraph "Handlers"
            CH["CommandHandler"]
            SH["QASchedulerHandler"]
            QH["QAQIFI_Handler"]
        end
    end

    subgraph "Execution & Storage"
        SUB["subprocess.Popen"]
        SCHED["APScheduler (TornadoScheduler)"]
        MDB[("MongoDB (qascheduler)")]
    end

    UI -->|HTTP POST /command/run| CH
    UI -->|HTTP GET /scheduler/map| SH
    CH -->|shlex.split| SUB
    SH -->|add_job| SCHED
    SCHED -->|persist| MDB
    SERVER -->|Application| APPS
    APPS -->|route| CH
    APPS -->|route| SH
    APPS -->|route| QH
```
**Sources:** [QUANTAXIS/QAWebServer/server.py:61-110](), [QUANTAXIS/QAWebServer/commandhandler.py:15-38](), [QUANTAXIS/QAWebServer/schedulehandler.py:22-31]()

## Task Scheduling and Command Execution

### QAScheduler
The scheduling system uses `APScheduler` with a `MongoDBJobStore` to ensure persistence across restarts [QUANTAXIS/QAWebServer/schedulehandler.py:22-31]().

*   **Initialization**: `init_scheduler` connects to MongoDB (default db `qascheduler`) and starts the `TornadoScheduler` [QUANTAXIS/QAWebServer/schedulehandler.py:22-31]().
*   **Job Management**: The `QASchedulerHandler` supports `add` and `remove` actions via query arguments. It can schedule tasks as `interval` or `cron` jobs [QUANTAXIS/QAWebServer/schedulehandler.py:48-72](), [examples/scheduleserver.py:33-41]().

### Remote Command Execution
The `CommandHandler` and `RunnerHandler` allow users to trigger Python scripts or shell commands remotely.
*   **Asynchronous Execution**: `CommandHandler` uses `threading.Thread` to wrap `subprocess.Popen`, preventing the web server from blocking during long-running backtests [QUANTAXIS/QAWebServer/commandhandler.py:15-38]().
*   **WebSocket Streaming**: `CommandHandlerWS` captures `stdout` from the sub-process and sends it back to the client in real-time via `self.write_message(line)` [QUANTAXIS/QAWebServer/commandhandler.py:52-63]().

**Sources:** [QUANTAXIS/QAWebServer/schedulehandler.py:1-93](), [QUANTAXIS/QAWebServer/commandhandler.py:1-97](), [examples/scheduleserver.py:1-51]()

## QIFI Server and Account Monitoring

The QIFI server component (`qifiserver.py`) provides endpoints to query account performance and trade history. It utilizes `QA_QIFIMANAGER` and `QA_QIFISMANAGER` to interface with the MongoDB backend where account data is stored [QUANTAXIS/QAWebServer/qifiserver.py:5-8]().

### Data Retrieval Endpoints
*   **Account History**: `action=acchistory` returns the time-series of account assets [QUANTAXIS/QAWebServer/qifiserver.py:15-42]().
*   **Monthly Profit**: `action=monthprofit` calculates PnL aggregated by month [QUANTAXIS/QAWebServer/qifiserver.py:43-57]().
*   **Trade Details**: `action=historytrade` retrieves specific trade executions including commission, direction, and price [QUANTAXIS/QAWebServer/qifiserver.py:58-92]().

### Strategy-to-OMS Data Flow

```mermaid
graph LR
    subgraph "Strategy Logic"
        STRAT["QAStrategyCtaBase"]
        ACC["QIFI_Account"]
    end

    subgraph "Messaging Layer"
        PUB_ORD["publisher_routing (QAORDER_ROUTER)"]
        PUB_ACC["publisher_topic (QAAccount)"]
    end

    subgraph "Web & Management"
        QIFI_H["QAQIFI_Handler"]
        QIFI_M["QA_QIFIMANAGER"]
    end

    STRAT -->|send_order| ACC
    ACC -->|sync| PUB_ORD
    ACC -->|on_sync| PUB_ACC
    PUB_ACC -->|Real-time Update| QIFI_H
    QIFI_H -->|Query DB| QIFI_M
    QIFI_M -->|Fetch| MONGO[("MongoDB")]
```
**Sources:** [QUANTAXIS/QAStrategy/qactabase.py:150-165](), [QUANTAXIS/QAWebServer/qifiserver.py:6-14](), [QUANTAXIS/QIFI/QifiAccount.py:21]() (referenced via import).

## Technical Implementation Details

### Base Handlers
All web handlers inherit from `QABaseHandler`, which provides standardized CORS headers to allow cross-origin requests from frontend dashboards [QUANTAXIS/QAWebServer/basehandles.py:46-68]().

### Server Startup
The `main()` function in `server.py` initializes the event loop, defines the listening port (default `8010`), starts the scheduler, and launches the Tornado IOLoop [QUANTAXIS/QAWebServer/server.py:80-110]().

**Sources:** [QUANTAXIS/QAWebServer/basehandles.py:46-110](), [QUANTAXIS/QAWebServer/server.py:80-113]()

---

# Page: Data System

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QACmd/__init__.py](QUANTAXIS/QACmd/__init__.py)
- [QUANTAXIS/QAData/QADataStruct.py](QUANTAXIS/QAData/QADataStruct.py)
- [QUANTAXIS/QAData/__init__.py](QUANTAXIS/QAData/__init__.py)
- [QUANTAXIS/QAData/base_datastruct.py](QUANTAXIS/QAData/base_datastruct.py)
- [QUANTAXIS/QAData/data_fq.py](QUANTAXIS/QAData/data_fq.py)
- [QUANTAXIS/QAData/data_resample.py](QUANTAXIS/QAData/data_resample.py)
- [QUANTAXIS/QAFetch/QAQuery.py](QUANTAXIS/QAFetch/QAQuery.py)
- [QUANTAXIS/QAFetch/QAQuery_Advance.py](QUANTAXIS/QAFetch/QAQuery_Advance.py)
- [QUANTAXIS/QAFetch/QATdx.py](QUANTAXIS/QAFetch/QATdx.py)
- [QUANTAXIS/QAFetch/QATushare.py](QUANTAXIS/QAFetch/QATushare.py)
- [QUANTAXIS/QAFetch/__init__.py](QUANTAXIS/QAFetch/__init__.py)
- [QUANTAXIS/QASU/main.py](QUANTAXIS/QASU/main.py)
- [QUANTAXIS/QASU/save_backtest.py](QUANTAXIS/QASU/save_backtest.py)
- [QUANTAXIS/QASU/save_tdx.py](QUANTAXIS/QASU/save_tdx.py)
- [QUANTAXIS/QASU/save_tushare.py](QUANTAXIS/QASU/save_tushare.py)

</details>



The QUANTAXIS Data System is a comprehensive framework for fetching, processing, storing, and analyzing financial market data. It provides standardized interfaces for accessing data from various sources, unified data structures for efficient manipulation, and a robust storage solution using MongoDB and ClickHouse.

## Overview

The Data System is a core component of the QUANTAXIS architecture, providing foundational data services that support trading, backtesting, and analysis functions. It is designed to handle multiple data sources, frequencies, and financial instruments in a consistent manner.

```mermaid
flowchart TD
    subgraph "Data System"
        Fetch["Data Fetching (QAFetch)"]
        DataStruct["Data Structures (QADataStruct)"]
        Storage["Data Storage (QASU)"]
        
        Fetch --> Storage
        Storage --> DataStruct
    end
    
    subgraph "External Data Sources"
        TDX["TDX (Tongdaxin)"]
        Tushare["Tushare API"]
        Eastmoney["Eastmoney"]
        Baostock["Baostock"]
        Crypto["Crypto Exchanges"]
    end
    
    subgraph "Consumers"
        Backtest["Backtesting Engine"]
        Analysis["Analysis Tools"]
        Trading["Trading Systems"]
    end
    
    TDX --> Fetch
    Tushare --> Fetch
    Eastmoney --> Fetch
    Baostock --> Fetch
    Crypto --> Fetch
    
    DataStruct --> Backtest
    DataStruct --> Analysis
    DataStruct --> Trading
```

Sources:
- [QUANTAXIS/QAFetch/__init__.py:25-50]()
- [QUANTAXIS/QAData/base_datastruct.py:50-98]()
- [QUANTAXIS/QASU/main.py:41-101]()

## Core Data Structures (QADataStruct)

The foundation of the Data System is the `_quotation_base` abstract class, which implements common functionality for all financial data structures. It serves as the parent class for specialized data structures for various financial instruments and timeframes.

```mermaid
classDiagram
    class _quotation_base {
        +data: DataFrame
        +type: str
        +if_fq: str
        +choose_db()
        +to_json()
        +to_pandas()
        +open/high/low/close
    }
    
    class QA_DataStruct_Stock_day {
        +choose_db()
        +to_qfq()
        +to_hfq()
    }
    
    class QA_DataStruct_Stock_min {
        +choose_db()
    }
    
    class QA_DataStruct_Future_day {
        +choose_db()
    }
    
    class QA_DataStruct_CryptoCurrency_day {
        +choose_db()
    }
    
    _quotation_base <|-- QA_DataStruct_Stock_day
    _quotation_base <|-- QA_DataStruct_Stock_min
    _quotation_base <|-- QA_DataStruct_Future_day
    _quotation_base <|-- QA_DataStruct_CryptoCurrency_day
```

Sources:
- [QUANTAXIS/QAData/base_datastruct.py:50-101]()
- [QUANTAXIS/QAData/QADataStruct.py:114-135]()
- [QUANTAXIS/QAFetch/QAQuery_Advance.py:31-45]()

The `_quotation_base` class provides standardized accessors (`open`, `high`, `low`, `close`, `volume`) and supports multi-level indexing by `date`/`datetime` and `code`. This allows for efficient querying across multiple securities simultaneously [QUANTAXIS/QAData/base_datastruct.py:76-83]().

## Data Fetching (QAFetch)

The Data Fetching subsystem provides a unified interface to acquire financial data from various external sources. It supports multiple data vendors through a factory-like `use()` function [QUANTAXIS/QAFetch/__init__.py:65-79]().

| Data Source | Module | Description |
|-------------|--------|-------------|
| **TDX** | `QATdx` | Best-IP selection and high-speed binary protocol for A-shares and Futures [QUANTAXIS/QAFetch/QATdx.py:108-160](). |
| **Tushare** | `QATushare` | Integration with Tushare Pro for fundamental and market data [QUANTAXIS/QAFetch/QATushare.py:33-40](). |
| **Baostock** | `QABaostock` | Support for free market data without token requirements [QUANTAXIS/QAFetch/__init__.py:89-91](). |
| **EastMoney** | `QAEastMoney` | Web crawler for financial reports and EastMoney specific indicators [QUANTAXIS/QASU/main.py:45-48](). |

For details, see [Data Fetching](#5.1).

## Cryptocurrency Support

QUANTAXIS provides specialized support for digital assets. This includes integration with major exchanges like Binance, Huobi, and OKEx [QUANTAXIS/QACmd/__init__.py:86-106](). The system handles unique crypto requirements such as 24/7 trading calendars, gap detection via `QA_util_find_missing_kline`, and high-frequency WebSocket streaming.

For details, see [Cryptocurrency Support](#5.2).

## Financial Data Processing

This component handles the transformation of raw market data into analysis-ready formats. Key features include:

*   **Price Adjustment (XDXR)**: Calculation of Forward (QFQ) and Backward (HFQ) adjustment factors using Ex-Dividend and Rights (XDXR) data [QUANTAXIS/QAData/data_fq.py:102-157]().
*   **Resampling Engine**: Conversion of tick data to minutes, or minutes to daily bars using `QA_data_tick_resample` [QUANTAXIS/QAData/data_resample.py:32-82]().
*   **Storage Abstraction**: Unified query interface via `QAQuery` and `QAQuery_Advance` which returns `QADataStruct` objects [QUANTAXIS/QAFetch/QAQuery_Advance.py:82-91]().

For details, see [Financial Data Processing](#5.3).

## Data Storage (QASU)

The QASU (QUANTAXIS Save Utilities) module manages persistence to MongoDB. It implements incremental update logic: checking the latest local record and fetching only the missing data from the provider [QUANTAXIS/QASU/save_tdx.py:127-154]().

```mermaid
flowchart LR
    subgraph "QASU Logic"
        Check["Check MongoDB Latest Date"]
        Fetch["Fetch Delta from Provider"]
        Insert["Insert Many to Collection"]
    end
    
    Check -- "ref[-1]['date']" --> Fetch
    Fetch -- "QA_util_to_json_from_pandas" --> Insert
    Insert --> DB[("MongoDB / ClickHouse")]
```

Sources:
- [QUANTAXIS/QASU/save_tdx.py:119-155]()
- [QUANTAXIS/QASU/save_tushare.py:119-156]()
- [QUANTAXIS/QAFetch/QAQuery.py:55-98]()

### Database Collections
*   `stock_day`: Daily K-line data for A-shares [QUANTAXIS/QASU/save_tdx.py:110]().
*   `stock_min`: Minute-level data (1min, 5min, etc.) [QUANTAXIS/QAFetch/QAQuery.py:190]().
*   `stock_xdxr`: Ex-dividend and rights information [QUANTAXIS/QASU/save_tdx.py:48]().
*   `stock_info`: Metadata such as industry, area, and IPO date [QUANTAXIS/QASU/save_tushare.py:185-212]().

---

# Page: Data Fetching

# Data Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QACmd/__init__.py](QUANTAXIS/QACmd/__init__.py)
- [QUANTAXIS/QAFetch/QACrawler.py](QUANTAXIS/QAFetch/QACrawler.py)
- [QUANTAXIS/QAFetch/QAEastMoney.py](QUANTAXIS/QAFetch/QAEastMoney.py)
- [QUANTAXIS/QAFetch/QAQuery_Async.py](QUANTAXIS/QAFetch/QAQuery_Async.py)
- [QUANTAXIS/QAFetch/QATdx.py](QUANTAXIS/QAFetch/QATdx.py)
- [QUANTAXIS/QAFetch/QATdx_adv.py](QUANTAXIS/QAFetch/QATdx_adv.py)
- [QUANTAXIS/QAFetch/QAThs.py](QUANTAXIS/QAFetch/QAThs.py)
- [QUANTAXIS/QAFetch/QATushare.py](QUANTAXIS/QAFetch/QATushare.py)
- [QUANTAXIS/QAFetch/__init__.py](QUANTAXIS/QAFetch/__init__.py)
- [QUANTAXIS/QAFetch/base.py](QUANTAXIS/QAFetch/base.py)
- [QUANTAXIS/QASU/main.py](QUANTAXIS/QASU/main.py)
- [QUANTAXIS/QASU/save_backtest.py](QUANTAXIS/QASU/save_backtest.py)
- [QUANTAXIS/QASU/save_tdx.py](QUANTAXIS/QASU/save_tdx.py)
- [QUANTAXIS/QASU/save_tdx_parallelism.py](QUANTAXIS/QASU/save_tdx_parallelism.py)
- [QUANTAXIS/QASU/save_tushare.py](QUANTAXIS/QASU/save_tushare.py)
- [QUANTAXIS/QASU/user.py](QUANTAXIS/QASU/user.py)
- [QUANTAXIS/QAUtil/Parallelism.py](QUANTAXIS/QAUtil/Parallelism.py)
- [QUANTAXIS/QAUtil/QALogs.py](QUANTAXIS/QAUtil/QALogs.py)
- [QUANTAXIS/QAUtil/QAMongo.py](QUANTAXIS/QAUtil/QAMongo.py)
- [QUANTAXIS/QAUtil/QASetting.py](QUANTAXIS/QAUtil/QASetting.py)
- [QUANTAXIS/QAUtil/QASql.py](QUANTAXIS/QAUtil/QASql.py)
- [config/ubuntu16.sh](config/ubuntu16.sh)

</details>



The QUANTAXIS data fetching system is a multi-source ingestion pipeline designed to retrieve financial market data from various providers including TongDaxin (TDX), Tushare, Baostock, and EastMoney. It provides a unified factory interface (`QA_Fetcher`) to abstract provider-specific APIs, implements high-performance connection pooling for real-time data, and includes robust failover logic.

## Unified Fetcher Architecture

The system uses a factory pattern via the `use()` function to dispatch requests to specific adapters. The top-level `QA_fetch_get_*` functions provide a standardized signature across different packages.

```mermaid
flowchart TD
    subgraph "Entry Points"
        F_DAY["QA_fetch_get_stock_day()"]
        F_MIN["QA_fetch_get_stock_min()"]
        F_RT["QA_fetch_get_stock_realtime()"]
    end

    subgraph "Factory Layer"
        USE["use(package)"]
    end

    subgraph "Adapters"
        TDX_A["QATdx Adapter"]
        TS_A["QATushare Adapter"]
        BS_A["QABaostock Adapter"]
        EM_A["QAEastMoney Crawler"]
    end

    F_DAY --> USE
    F_MIN --> USE
    F_RT --> USE

    USE -->|"package='tdx'"| TDX_A
    USE -->|"package='ts'"| TS_A
    USE -->|"package='bs'"| BS_A
    USE -->|"package='em'"| EM_A
```

Sources: [QUANTAXIS/QAFetch/__init__.py:65-80](), [QUANTAXIS/QAFetch/__init__.py:81-94]()

## TDX Integration & Best-IP Selection

The TDX integration utilizes the `pytdx` library but adds a sophisticated management layer to handle server reliability and latency.

### Best-IP Selection Logic
The `select_best_ip()` function performs a multi-threaded ping test across a predefined list of stock and future servers. It filters out excluded IPs and caches the fastest responsive server in the `QASETTING` configuration.

- **Function**: `select_best_ip()` [QUANTAXIS/QAFetch/QATdx.py:108-160]()
- **Mechanism**: Uses `get_ip_list_by_multi_process_ping()` to rank servers by response time. [QUANTAXIS/QAFetch/QATdx.py:168-185]()
- **Validation**: Performs a `get_security_list` call to ensure the server returns valid data, not just a TCP response. [QUANTAXIS/QAFetch/QATdx.py:65-105]()

### QA_Tdx_Executor Connection Pool
For high-frequency or bulk real-time data retrieval, the `QA_Tdx_Executor` class manages a pool of active TDX connections.

| Entity | Role | Implementation |
| :--- | :--- | :--- |
| `QA_Tdx_Executor` | Thread-safe connection pool | [QUANTAXIS/QAFetch/QATdx_adv.py:49-51]() |
| `api_worker` | Background maintenance of connections | [QUANTAXIS/QAFetch/QATdx_adv.py:141-157]() |
| `get_available` | Retrieves a ready API object from the queue | [QUANTAXIS/QAFetch/QATdx_adv.py:133-139]() |
| `executor` | `ThreadPoolExecutor` for concurrent requests | [QUANTAXIS/QAFetch/QATdx_adv.py:59]() |

Sources: [QUANTAXIS/QAFetch/QATdx.py:108-185](), [QUANTAXIS/QAFetch/QATdx_adv.py:49-71]()

## Tushare & Tushare Pro Adapter

QUANTAXIS supports both the legacy Tushare and the newer Tushare Pro (TSPRO) API.

- **Token Management**: Tokens are retrieved from `~/.quantaxis/setting/config.ini` under the `[TSPRO]` section via `QASETTING.get_config`. [QUANTAXIS/QAFetch/QATushare.py:38-51]()
- **Data Normalization**: The `QA_fetch_get_stock_day` function converts Tushare's format into QUANTAXIS-standard DataFrames, including `date_stamp` generation and adjustment factor mapping (`qfq`, `hfq`, `bfq`). [QUANTAXIS/QAFetch/QATushare.py:133-171]()
- **Fallback Logic**: During data synchronization (`QA_SU_save_stock_list`), if TDX fails, the system automatically falls back to Tushare to retrieve the latest stock list. [QUANTAXIS/QASU/save_tdx.py:190-205](), [QUANTAXIS/QASU/save_tushare.py:119-158]()

Sources: [QUANTAXIS/QAFetch/QATushare.py:38-64](), [QUANTAXIS/QASU/save_tushare.py:119-158]()

## Data Persistence (QASU)

The `QASU` (QUANTAXIS Storage Unit) module bridges the Fetchers with the MongoDB storage layer.

```mermaid
flowchart LR
    subgraph "QASU Entry"
        CMD["QA_SU_save_stock_day"]
    end

    subgraph "Engines"
        TDX_E["save_tdx.py"]
        TS_E["save_tushare.py"]
    end

    subgraph "Logic"
        INC["Incremental Check"]
        SAVE["insert_many()"]
    end

    CMD -->|"engine='tdx'"| TDX_E
    TDX_E --> INC
    INC -->|"New Data Only"| SAVE
    SAVE --> DB[("MongoDB: stock_day")]
```

- **Incremental Updates**: `QA_SU_save_single_stock_day` queries the database for the last existing record (`ref[-1]['date']`) and only fetches data from that date forward to the current day. [QUANTAXIS/QASU/save_tdx.py:119-154]()
- **Parallelization**: `QA_SU_save_stock_day` supports a `paralleled` flag, which utilizes `ProcessPoolExecutor` to speed up the ingestion of thousands of symbols. [QUANTAXIS/QASU/main.py:215-228]()

Sources: [QUANTAXIS/QASU/save_tdx.py:119-181](), [QUANTAXIS/QASU/main.py:215-230]()

## Crawlers and Specialized Sources

Beyond standard APIs, QUANTAXIS includes scrapers for non-structured data:
- **EastMoney**: Used for financial reports and specialized data via `QA_SU_crawl_eastmoney`. [QUANTAXIS/QACmd/__init__.py:45]()
- **Financial Files**: `QA_SU_save_financialfiles` handles the bulk download and parsing of financial statement zip files. [QUANTAXIS/QACmd/__init__.py:48]()
- **Baostock**: Integrated as a fallback for high-quality stock day/minute bars. [QUANTAXIS/QAFetch/__init__.py:89-90]()

Sources: [QUANTAXIS/QACmd/__init__.py:45-85](), [QUANTAXIS/QAFetch/__init__.py:62-72]()

## Configuration and Environment

Data fetching behavior is governed by the `QA_Setting` singleton.

- **Storage**: Config is stored in `~/.quantaxis/setting/config.ini`. [QUANTAXIS/QAUtil/QASetting.py:42]()
- **IP Management**: Fast TDX IPs are stored in `stock_ip.json` and `future_ip.json` within the setting directory. [QUANTAXIS/QAUtil/QASetting.py:44-45]()
- **Database Connection**: The `DATABASE` variable provides the primary MongoDB handle used by all `QASU` saving functions. [QUANTAXIS/QAUtil/QASetting.py:210-211]()

Sources: [QUANTAXIS/QAUtil/QASetting.py:40-77](), [QUANTAXIS/QAUtil/QASetting.py:210-213]()

---

# Page: Cryptocurrency Support

# Cryptocurrency Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAFetch/QABitfinex.py](QUANTAXIS/QAFetch/QABitfinex.py)
- [QUANTAXIS/QAFetch/QABitmex.py](QUANTAXIS/QAFetch/QABitmex.py)
- [QUANTAXIS/QAFetch/QAOKEx.py](QUANTAXIS/QAFetch/QAOKEx.py)
- [QUANTAXIS/QAFetch/QAbinance.py](QUANTAXIS/QAFetch/QAbinance.py)
- [QUANTAXIS/QAFetch/QAhuobi.py](QUANTAXIS/QAFetch/QAhuobi.py)
- [QUANTAXIS/QAFetch/QAhuobi_realtime.py](QUANTAXIS/QAFetch/QAhuobi_realtime.py)
- [QUANTAXIS/QASU/save_binance.py](QUANTAXIS/QASU/save_binance.py)
- [QUANTAXIS/QASU/save_bitfinex.py](QUANTAXIS/QASU/save_bitfinex.py)
- [QUANTAXIS/QASU/save_bitmex.py](QUANTAXIS/QASU/save_bitmex.py)
- [QUANTAXIS/QASU/save_huobi.py](QUANTAXIS/QASU/save_huobi.py)
- [QUANTAXIS/QASU/save_okex.py](QUANTAXIS/QASU/save_okex.py)
- [QUANTAXIS/QAUtil/QAcrypto.py](QUANTAXIS/QAUtil/QAcrypto.py)

</details>



QUANTAXIS provides comprehensive cryptocurrency market data support for fetching, processing, and storing data from multiple exchanges. This page documents the integration with major exchanges, the gap-detection engine, and the normalization layer that unifies disparate exchange data formats into the QUANTAXIS ecosystem.

## Supported Exchanges

QUANTAXIS integrates with the following cryptocurrency exchanges through standardized REST and WebSocket interfaces:

- **Binance**: Full support for daily and minute klines [QUANTAXIS/QAFetch/QAbinance.py:28-30]().
- **Huobi**: Includes REST and real-time WebSocket streaming [QUANTAXIS/QAFetch/QAhuobi_realtime.py:27-30]().
- **BitMEX**: Supports trade bucketed data for futures [QUANTAXIS/QAFetch/QABitmex.py:28-30]().
- **OKEx**: Integration for spot instruments and candles [QUANTAXIS/QAFetch/QAOKEx.py:28-30]().
- **Bitfinex**: Support for public API klines [QUANTAXIS/QAFetch/QABitfinex.py:28-30]().

## System Architecture

The following diagram maps the cryptocurrency data flow from external exchange APIs to the internal MongoDB storage, highlighting the key code entities involved in normalization and persistence.

```mermaid
graph TD
    subgraph "External_APIs"
        B_API["Binance_REST"]
        H_API["Huobi_WS/REST"]
        M_API["BitMEX_REST"]
    end

    subgraph "QAFetch_Layer"
        fetch_b["QA_fetch_binance_kline"]
        fetch_h["QA_fetch_huobi_kline"]
        fetch_m["QA_fetch_bitmex_kline"]
    end

    subgraph "Normalization_Layer"
        norm_b["format_binance_data_fields"]
        norm_h["format_huobi_data_fields"]
        norm_m["format_btimex_data_fields"]
    end

    subgraph "QASU_Storage_Unit"
        save_b["QA_SU_save_binance"]
        save_h["QA_SU_save_huobi"]
        save_m["QA_SU_save_bitmex"]
    end

    subgraph "Database_Persistence"
        db_day["DATABASE.cryptocurrency_day"]
        db_min["DATABASE.cryptocurrency_min"]
    end

    B_API --> fetch_b
    H_API --> fetch_h
    M_API --> fetch_m

    fetch_b --> norm_b
    fetch_h --> norm_h
    fetch_m --> norm_m

    norm_b --> save_b
    norm_h --> save_h
    norm_m --> save_m

    save_b --> db_day
    save_h --> db_min
    save_m --> db_day
```

Sources:
- [QUANTAXIS/QAFetch/QAbinance.py:97-153]()
- [QUANTAXIS/QAFetch/QAhuobi_realtime.py:114-151]()
- [QUANTAXIS/QAFetch/QABitmex.py:80-119]()
- [QUANTAXIS/QASU/save_binance.py:66-74]()
- [QUANTAXIS/QASU/save_huobi.py:70-77]()

## Data Normalization Layer

To ensure consistency across different exchanges, QUANTAXIS implements a normalization layer. This layer maps exchange-specific fields (like `vol`, `amount`, `count`) to a unified schema.

| QUANTAXIS Field | Description | Mapping Example (Huobi) |
|:---|:---|:---|
| `symbol` | Standardized ID | `HUOBI.{symbol}` [QUANTAXIS/QAFetch/QAhuobi_realtime.py:130]() |
| `time_stamp` | Unix Epoch (seconds) | `id` (Huobi) [QUANTAXIS/QAFetch/QAhuobi_realtime.py:148]() |
| `date` | YYYY-MM-DD | Converted from timestamp [QUANTAXIS/QAFetch/QAhuobi_realtime.py:136]() |
| `datetime` | YYYY-MM-DD HH:MM:SS | Converted from timestamp [QUANTAXIS/QAFetch/QAhuobi_realtime.py:141]() |
| `type` | Frequency | Mapped via `Huobi2QA_FREQUENCY_DICT` [QUANTAXIS/QAFetch/QAhuobi_realtime.py:150]() |
| `trade` | Transaction count | `count` (Huobi) [QUANTAXIS/QAFetch/QAhuobi_realtime.py:148]() |

### Frequency Mapping
Exchanges use varied frequency identifiers which are mapped to `QUANTAXIS.QAUtil.QAParameter.FREQUENCE` constants:
- **Binance**: `1m` -> `1min`, `1d` -> `day` [QUANTAXIS/QAFetch/QAbinance.py:76-83]().
- **OKEx**: `60` -> `1min`, `86400` -> `day` [QUANTAXIS/QAFetch/QAOKEx.py:70-77]().
- **BitMEX**: `1m` -> `1min`, `1d` -> `day` [QUANTAXIS/QAFetch/QABitmex.py:60-68]().

## Gap Detection Engine: `QA_util_find_missing_kline`

A critical component for cryptocurrency data integrity is the gap-detection engine. Since crypto markets trade 24/7, any missing K-line represents a data loss that must be recovered.

### Algorithm Flow
1. **Retrieve Local Data**: Queries the local MongoDB collection for existing timestamps for a specific symbol and frequency [QUANTAXIS/QAUtil/QAcrypto.py:118-128]().
2. **Generate Full Range**: Uses `pd.date_range` to generate an expected continuous timeline from the minimum to maximum local timestamp [QUANTAXIS/QAUtil/QAcrypto.py:180-184]().
3. **Difference Calculation**: Performs a set difference between the expected timeline and the local data to identify "leaks" [QUANTAXIS/QAUtil/QAcrypto.py:184]().
4. **Time-Slicing**: Groups individual missing timestamps into continuous blocks (expected start, between, missing) to optimize REST API requests [QUANTAXIS/QAUtil/QAcrypto.py:225-245]().

```mermaid
graph LR
    subgraph "Gap_Detection_Process"
        direction TB
        local_data["Local_MongoDB_Query"]
        exp_range["Expected_24/7_Timeline"]
        diff["Set_Difference_Calculation"]
        blocks["Time_Sliced_Blocks"]
    end

    local_data --> exp_range
    exp_range --> diff
    diff --> blocks
    blocks --> fetcher["Exchange_Fetch_Logic"]
```

Sources:
- [QUANTAXIS/QAUtil/QAcrypto.py:61-81]()
- [QUANTAXIS/QAUtil/QAcrypto.py:114-140]()
- [QUANTAXIS/QAUtil/QAcrypto.py:180-204]()

## Real-Time WebSocket Streaming

For Huobi, QUANTAXIS implements a robust WebSocket client in `QA_Fetch_Huobi` to handle real-time market data subscriptions and on-demand history requests.

- **Job Management**: Uses `QA_Fetch_Job` to track the status of data requests (`INITIAL`, `READY`, `RUNNING`, `FINISHED`) [QUANTAXIS/QAFetch/QAhuobi_realtime.py:103-112]().
- **Time-Slicing Retrieval**: Because Huobi's WebSocket limit is 300 bars per request, the engine automatically slices large time ranges into multiple requests using `FREQUENCY_SHIFTING` offsets [QUANTAXIS/QAFetch/QAhuobi_realtime.py:91-100]().
- **Callback Mechanism**: Processes incoming GZIP-compressed JSON messages and triggers a `callback_save_data_func` to persist data [QUANTAXIS/QAFetch/QAhuobi_realtime.py:214-217]().

Sources:
- [QUANTAXIS/QAFetch/QAhuobi_realtime.py:162-188]()
- [QUANTAXIS/QAFetch/QAhuobi_realtime.py:214-217]()
- [QUANTAXIS/QAFetch/QAhuobi_realtime.py:308-315]()

## MongoDB Indexing Strategy

Cryptocurrency data volumes are high; therefore, QUANTAXIS applies strict indexing in MongoDB to maintain query performance.

### Minute Data Index (`cryptocurrency_min`)
- **Primary Unique Index**: `(symbol, type, time_stamp)` ensures no duplicate K-lines for a given frequency [QUANTAXIS/QAUtil/QAcrypto.py:95-105]().
- **Search Index**: `(symbol, time_stamp, date_stamp)` for efficient range queries [QUANTAXIS/QAUtil/QAcrypto.py:85-94]().

### Day Data Index (`cryptocurrency_day`)
- **Unique Index**: `(symbol, date_stamp)` for daily bars [QUANTAXIS/QASU/save_binance.py:86-94]().

### Symbol Metadata (`symbols`)
- Stores exchange-specific instrument details like `price_precision`, `status`, and `listing` date [QUANTAXIS/QASU/save_binance.py:434-450]().

Sources:
- [QUANTAXIS/QAUtil/QAcrypto.py:83-112]()
- [QUANTAXIS/QASU/save_binance.py:85-94]()
- [QUANTAXIS/QASU/save_binance.py:562-582]()

## Data Retrieval Algorithms

Exchanges often impose limits on historical data retrieval (e.g., Binance allows 500 bars, OKEx allows 200). QUANTAXIS fetchers implement recursive or iterative slicing:

- **Iterative Slicing**: In `QA_fetch_binance_kline`, the engine loops through time increments, updating `start_time` with each successful batch until the `end_time` is reached [QUANTAXIS/QAFetch/QAbinance.py:235-242]().
- **Rate Limiting**: Includes `time.sleep(0.5)` and header checks (e.g., `x-ratelimit-remaining` on BitMEX) to prevent IP bans [QUANTAXIS/QAFetch/QABitmex.py:198-204]().

Sources:
- [QUANTAXIS/QAFetch/QAbinance.py:235-242]()
- [QUANTAXIS/QAFetch/QABitmex.py:186-204]()
- [QUANTAXIS/QAFetch/QAOKEx.py:180-203]()

---

# Page: Financial Data Processing

# Financial Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAData/QABlockStruct.py](QUANTAXIS/QAData/QABlockStruct.py)
- [QUANTAXIS/QAData/QADataStruct.py](QUANTAXIS/QAData/QADataStruct.py)
- [QUANTAXIS/QAData/QAFinancialStruct.py](QUANTAXIS/QAData/QAFinancialStruct.py)
- [QUANTAXIS/QAData/QAIndicatorStruct.py](QUANTAXIS/QAData/QAIndicatorStruct.py)
- [QUANTAXIS/QAData/__init__.py](QUANTAXIS/QAData/__init__.py)
- [QUANTAXIS/QAData/base_datastruct.py](QUANTAXIS/QAData/base_datastruct.py)
- [QUANTAXIS/QAData/data_fq.py](QUANTAXIS/QAData/data_fq.py)
- [QUANTAXIS/QAData/data_marketvalue.py](QUANTAXIS/QAData/data_marketvalue.py)
- [QUANTAXIS/QAData/data_resample.py](QUANTAXIS/QAData/data_resample.py)
- [QUANTAXIS/QAData/dsmethods.py](QUANTAXIS/QAData/dsmethods.py)
- [QUANTAXIS/QAData/financial_mean.py](QUANTAXIS/QAData/financial_mean.py)
- [QUANTAXIS/QAData/level2.py](QUANTAXIS/QAData/level2.py)
- [QUANTAXIS/QAData/paneldatastruct.py](QUANTAXIS/QAData/paneldatastruct.py)
- [QUANTAXIS/QAFetch/QAClickhouse.py](QUANTAXIS/QAFetch/QAClickhouse.py)
- [QUANTAXIS/QAFetch/QAQuery.py](QUANTAXIS/QAFetch/QAQuery.py)
- [QUANTAXIS/QAFetch/QAQuery_Advance.py](QUANTAXIS/QAFetch/QAQuery_Advance.py)
- [QUANTAXIS/QAFetch/QAfinancial.py](QUANTAXIS/QAFetch/QAfinancial.py)
- [QUANTAXIS/QASU/save_financialfiles.py](QUANTAXIS/QASU/save_financialfiles.py)
- [QUANTAXIS/QASU/save_strategy.py](QUANTAXIS/QASU/save_strategy.py)
- [QUANTAXIS/QASchedule/__init__.py](QUANTAXIS/QASchedule/__init__.py)
- [QUANTAXIS/QASchedule/schedulefunc.py](QUANTAXIS/QASchedule/schedulefunc.py)
- [QUANTAXIS/QASetting/QALocalize.py](QUANTAXIS/QASetting/QALocalize.py)
- [QUANTAXIS/QASetting/__init__.py](QUANTAXIS/QASetting/__init__.py)
- [QUANTAXIS/QASetting/cache.py](QUANTAXIS/QASetting/cache.py)
- [QUANTAXIS/QASetting/executor.py](QUANTAXIS/QASetting/executor.py)
- [QUANTAXIS/QAUtil/QADateTools.py](QUANTAXIS/QAUtil/QADateTools.py)
- [QUANTAXIS/QAUtil/QAFile.py](QUANTAXIS/QAUtil/QAFile.py)
- [config/update_all.py](config/update_all.py)
- [config/update_fin.py](config/update_fin.py)
- [config/update_x.py](config/update_x.py)

</details>



## Purpose and Scope

This document details the financial data processing capabilities within QUANTAXIS. It covers the ingestion, storage, and manipulation of financial data, including the `QADataStruct` hierarchy, price adjustment (QFQ/HFQ), resampling engines for frequency conversion, and the handling of fundamental financial reports.

## QADataStruct Hierarchy

The `QADataStruct` is the core abstraction for handling financial time-series data in QUANTAXIS. It provides a unified interface for various market types and frequencies, wrapping pandas DataFrames with specialized methods for financial analysis.

### Base Architecture
All data structures inherit from `_quotation_base`, an abstract base class defined in `QUANTAXIS/QAData/base_datastruct.py`.

- **`_quotation_base`**: Implements common operations like merging (`__add__`), slicing, and conversion to dict/json. It enforces a multi-index of `(datetime/date, code)` [QUANTAXIS/QAData/base_datastruct.py:50-103]().
- **`QA_DataStruct_Stock_day`**: Specialized for A-share daily data. Includes methods for price adjustment and technical indicators [QUANTAXIS/QAData/QADataStruct.py:114-128]().
- **`QA_DataStruct_Stock_min`**: Handles intraday minute-level data [QUANTAXIS/QAData/QADataStruct.py:276-285]().
- **`QA_DataStruct_Future_day/min`**: Tailored for futures markets, accounting for contract codes and specific trading hours [QUANTAXIS/QAData/QADataStruct.py:756-764]().

### Code Entity Mapping
The following diagram maps the high-level data categories to their corresponding class implementations.

```mermaid
flowchart TD
    subgraph "QADataStruct Entity Mapping"
        A["_quotation_base\n(Abstract Base)"] --> B["QA_DataStruct_Stock_day"]
        A --> C["QA_DataStruct_Stock_min"]
        A --> D["QA_DataStruct_Future_day"]
        A --> E["QA_DataStruct_Future_min"]
        
        B -.->|"Wraps"| F["pd.DataFrame\nIndex: (date, code)"]
        C -.->|"Wraps"| G["pd.DataFrame\nIndex: (datetime, code)"]
    end
```
Sources: [QUANTAXIS/QAData/base_datastruct.py:50-59](), [QUANTAXIS/QAData/QADataStruct.py:114-120]()

## Price Adjustment (XDXR)

QUANTAXIS handles Ex-Dividend and Ex-Rights (XDXR) adjustments to ensure continuity in price series. The system supports three types of adjustments:
1.  **BFQ (Base/None)**: Unadjusted prices.
2.  **QFQ (Forward Adjustment)**: Adjusts historical prices based on current price [QUANTAXIS/QAData/QADataStruct.py:145-191]().
3.  **HFQ (Backward Adjustment)**: Adjusts current and future prices based on historical price [QUANTAXIS/QAData/QADataStruct.py:194-212]().

### Adjustment Logic
The adjustment factors (ADJ) are fetched via `_QA_fetch_stock_adj` from the `stock_adj` collection [QUANTAXIS/QAData/QADataStruct.py:74-111](). The `to_qfq()` method joins this data with the price DataFrame and applies the factor to `open`, `high`, `low`, and `close` columns [QUANTAXIS/QAData/QADataStruct.py:162-177]().

Sources: [QUANTAXIS/QAData/data_fq.py:102-175](), [QUANTAXIS/QAData/QADataStruct.py:145-212]()

## Resampling Engine

The resampling engine converts high-frequency data (e.g., ticks or 1-min) into lower-frequency bars (e.g., 5-min, Daily).

### Key Functions
- **`QA_data_tick_resample_1min`**: Specifically tuned to match TDX 1-minute bar generation from tick data, including handling of the 09:25 auction period [QUANTAXIS/QAData/data_resample.py:32-153]().
- **`QA_data_min_resample`**: Generic resampler for minute data using pandas `resample` with custom OHLCV aggregation [QUANTAXIS/QAData/data_resample.py:228-268]().
- **`QA_data_day_resample`**: Converts daily data to weekly or monthly frequencies [QUANTAXIS/QAData/data_resample.py:199-225]().

Sources: [QUANTAXIS/QAData/data_resample.py:1-268]()

## Financial Report Fetching and Parsing

Fundamental data is retrieved primarily from TDX servers in compressed binary formats.

### Data Flow
1.  **Download**: `download_financialzip()` fetches `.zip` files from `down.tdx.com.cn` [QUANTAXIS/QAFetch/QAfinancial.py:90-108]().
2.  **Parsing**: `QAHistoryFinancialReader` uses `pytdx` to parse binary `.dat` files into DataFrames [QUANTAXIS/QAFetch/QAfinancial.py:59-76]().
3.  **Storage**: `QA_SU_save_financial_files()` iterates through downloaded files, converts them to JSON, and performs an `upsert` into the MongoDB `financial` collection [QUANTAXIS/QASU/save_financialfiles.py:39-79]().

### Financial Metrics Dictionary
The system uses `financial_dict` to map TDX's numeric field codes (e.g., '001') to human-readable English keys (e.g., 'EPS') [QUANTAXIS/QAData/financial_mean.py:3-111]().

Sources: [QUANTAXIS/QAFetch/QAfinancial.py:38-148](), [QUANTAXIS/QASU/save_financialfiles.py:39-80](), [QUANTAXIS/QAData/financial_mean.py:3-155]()

## ClickHouse Integration

For high-performance analytical queries, QUANTAXIS integrates with ClickHouse via the `QACKClient`.

- **Implementation**: The client uses `clickhouse_driver` to execute SQL and return results as DataFrames [QUANTAXIS/QAFetch/QAClickhouse.py:21-29]().
- **QFQ Support**: The `get_stock_day_qfq` method performs server-side joins between price data (`stock_cn_day`) and adjustment factors (`stock_adj`) to return pre-adjusted DataFrames [QUANTAXIS/QAFetch/QAClickhouse.py:136-159]().

```mermaid
flowchart LR
    subgraph "ClickHouse Data Flow"
        CK["ClickHouse Server"] <--> CLIENT["QACKClient\n(QUANTAXIS/QAFetch/QAClickhouse.py)"]
        CLIENT -->|"get_stock_day_qfq"| DS["QA_DataStruct_Stock_day"]
        CLIENT -->|"execute(sql)"| PD["pandas.DataFrame"]
    end
```
Sources: [QUANTAXIS/QAFetch/QAClickhouse.py:21-58](), [QUANTAXIS/QAFetch/QAClickhouse.py:136-160]()

## Advanced Querying (QAQuery_Advance)

The `QAQuery_Advance` module provides the high-level API for end-users. Instead of raw DataFrames, these functions return `QADataStruct` objects.

- **`QA_fetch_stock_day_adv`**: Fetches daily stock data and wraps it in `QA_DataStruct_Stock_day` [QUANTAXIS/QAFetch/QAQuery_Advance.py:108-149]().
- **`QA_fetch_stock_min_adv`**: Fetches minute stock data and wraps it in `QA_DataStruct_Stock_min` [QUANTAXIS/QAFetch/QAQuery_Advance.py:152-224]().

Sources: [QUANTAXIS/QAFetch/QAQuery_Advance.py:31-224]()

---

# Page: Analysis and Backtesting

# Analysis and Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py](QUANTAXIS/QAAnalysis/QAAnalysis_signal.py)
- [QUANTAXIS/QAAnalysis/__init__.py](QUANTAXIS/QAAnalysis/__init__.py)
- [QUANTAXIS/QAData/QAFeatureStruct.py](QUANTAXIS/QAData/QAFeatureStruct.py)
- [QUANTAXIS/QAFactor/feature.py](QUANTAXIS/QAFactor/feature.py)
- [QUANTAXIS/QAFactor/featureAnalysis.py](QUANTAXIS/QAFactor/featureAnalysis.py)
- [QUANTAXIS/QAFactor/featureView.py](QUANTAXIS/QAFactor/featureView.py)
- [QUANTAXIS/QAFactor/featurepool.py](QUANTAXIS/QAFactor/featurepool.py)
- [QUANTAXIS/QAFactor/readme.md](QUANTAXIS/QAFactor/readme.md)
- [QUANTAXIS/QAIndicator/__init__.py](QUANTAXIS/QAIndicator/__init__.py)
- [QUANTAXIS/QAIndicator/base.py](QUANTAXIS/QAIndicator/base.py)
- [QUANTAXIS/QAIndicator/indicators.py](QUANTAXIS/QAIndicator/indicators.py)
- [QUANTAXIS/QAIndicator/talib_indicators.py](QUANTAXIS/QAIndicator/talib_indicators.py)
- [QUANTAXIS/QAIndicator/talib_numpy.py](QUANTAXIS/QAIndicator/talib_numpy.py)
- [QUANTAXIS/QAIndicator/talib_series.py](QUANTAXIS/QAIndicator/talib_series.py)
- [examples/factoranalysis.py](examples/factoranalysis.py)

</details>



The Analysis and Backtesting subsystem provides the foundational tools for performing technical analysis, factor research, and strategic backtesting in QUANTAXIS. It bridges the gap between raw market data and actionable trading signals through a rich library of indicators and a multi-tiered backtesting pipeline.

For information about data retrieval, see [Data System](#5). For details about position and account management, see [Account and Portfolio Management](#3).

## Technical Indicators

QUANTAXIS provides an extensive suite of technical indicators. These are categorized into trend, momentum, volume, and volatility indicators. The system supports multiple implementation backends, including native Pandas/NumPy, TA-Lib integrations, and Numba-accelerated signal processing.

### Indicator Architecture

The indicator system is built on a hierarchy of complexity, from simple Series operations to complex DataFrame transformations that can be injected directly into DataStructs.

```mermaid
flowchart TD
    subgraph "QAIndicator Implementation Space"
        Base["base.py \n (Series-based primitives)"]
        Ind["indicators.py \n (DataFrame-based indicators)"]
        TAL["talib_indicators.py \n (TA-Lib wrappers)"]
        TAN["talib_numpy.py \n (NumPy-optimized TA-Lib)"]
        TAS["talib_series.py \n (Series-compatible TA-Lib)"]
    end

    subgraph "Core Entities"
        QA_DS["QA_DataStruct"]
        MA["MA / EMA / SMA"]
        MACD["QA_indicator_MACD"]
        KDJ["QA_indicator_KDJ"]
    end

    QA_DS -- "add_func()" --> Ind
    Ind -- "uses" --> Base
    Ind -- "wraps" --> TAL
    TAN -- "accelerates" --> Ind
    Base --> MA
    Ind --> MACD
    Ind --> KDJ
```

Sources: [QUANTAXIS/QAIndicator/base.py:32-282](), [QUANTAXIS/QAIndicator/indicators.py:1-195](), [QUANTAXIS/QAIndicator/__init__.py:31-42]()

### Key Components
- **QAIndicator.base**: Provides low-level primitives like `MA`, `EMA`, `CROSS`, and `LLV/HHV` using Pandas Series [QUANTAXIS/QAIndicator/base.py:40-150]().
- **QAIndicator.indicators**: Contains standard technical indicators (MACD, KDJ, RSI, BOLL) designed to work with `QA_DataStruct.add_func()` [QUANTAXIS/QAIndicator/indicators.py:92-223]().
- **QAAnalysis.QAAnalysis_signal**: Implements advanced signal processing, including Butterworth filters and peak detection for trend analysis [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:89-150]().

For details, see [Technical Indicators](#6.1).

## Factor Research Pipeline

The factor research system (QAFactor) provides a structured workflow for alpha research, including factor calculation, persistence, and performance evaluation.

### Factor Workflow and Data Entities

This diagram illustrates how factor classes interact with the ClickHouse-backed storage and analysis tools.

```mermaid
graph LR
    subgraph "Natural Language Space"
        FR["Factor Registration"]
        FC["Factor Calculation"]
        FA["Factor Analysis"]
    end

    subgraph "Code Entity Space"
        BaseClass["QASingleFactor_DailyBase"]
        CalcMethod["calc()"]
        CKClient["QACKClient"]
        Analysis["QAFeatureAnalysis"]
        View["QAFeatureView"]
    end

    FR --> BaseClass
    FC --> CalcMethod
    CalcMethod --> CKClient
    CKClient -- "Saves to" --> FactorDB[("ClickHouse: factor")]
    FactorDB --> View
    View --> Analysis
    FA --> Analysis
```

Sources: [QUANTAXIS/QAFactor/feature.py:9-114](), [QUANTAXIS/QAFactor/featureAnalysis.py:29-115](), [QUANTAXIS/QAFactor/featureView.py:9-48]()

### Components
- **QASingleFactor_DailyBase**: The base class for defining new factors. It handles registration and persistence into the ClickHouse `factor` database [QUANTAXIS/QAFactor/feature.py:9-32]().
- **QAFeatureAnalysis**: Provides statistical tools for factor evaluation, including IC (Information Coefficient), IR (Information Ratio), and integration with `alphalens` for tear sheets [QUANTAXIS/QAFactor/featureAnalysis.py:127-136]().
- **QAFeatureView**: A management utility to query available factors and retrieve values across specific date ranges [QUANTAXIS/QAFactor/featureView.py:22-48]().

## Backtest Analysis

Backtest analysis in QUANTAXIS involves evaluating the results of a strategy execution. This includes generating performance metrics and visualizing equity curves.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| **QAFeatureBacktest** | Orchestrates factor-based backtesting | [QUANTAXIS/QAFactor/featureAnalysis.py:29-58]() |
| **QARSBacktest** | Rust-accelerated engine for high-frequency backtesting | [QUANTAXIS/QAFactor/readme.md:1-10]() |
| **save_backtest** | Persists account and PnL data to MongoDB | [QUANTAXIS/QASU/save_backtest.py:29-84]() |

### Performance Metrics
The system calculates standard financial metrics to evaluate strategy robustness:
- **Returns**: Total, Annualized, and benchmark-relative returns [QUANTAXIS/QAFactor/featureAnalysis.py:65-79]().
- **Risk**: Sharpe Ratio, Maximum Drawdown, and Volatility.
- **Factor Specifics**: IC/IR and turnover rates [QUANTAXIS/QAFactor/featureAnalysis.py:127-136]().

For details, see [Backtest Analysis](#6.2).

## Performance Acceleration
To handle large-scale data, QUANTAXIS utilizes several acceleration techniques:
1. **Numba (JIT)**: Used in signal processing for functions like `Timeline_Integral` to achieve near-C speeds in Python [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:180-204]().
2. **NumPy/TA-Lib**: The `talib_numpy` module bypasses Pandas overhead by working directly with NumPy arrays [QUANTAXIS/QAIndicator/talib_numpy.py:37-45]().
3. **Rust Core**: High-performance backtesting and factor calculations are offloaded to the `QARSBacktest` engine.

Sources: [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:180-204](), [QUANTAXIS/QAIndicator/talib_numpy.py:1-45]()

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py](QUANTAXIS/QAAnalysis/QAAnalysis_signal.py)
- [QUANTAXIS/QAAnalysis/__init__.py](QUANTAXIS/QAAnalysis/__init__.py)
- [QUANTAXIS/QAIndicator/__init__.py](QUANTAXIS/QAIndicator/__init__.py)
- [QUANTAXIS/QAIndicator/base.py](QUANTAXIS/QAIndicator/base.py)
- [QUANTAXIS/QAIndicator/indicators.py](QUANTAXIS/QAIndicator/indicators.py)
- [QUANTAXIS/QAIndicator/talib_indicators.py](QUANTAXIS/QAIndicator/talib_indicators.py)
- [QUANTAXIS/QAIndicator/talib_numpy.py](QUANTAXIS/QAIndicator/talib_numpy.py)
- [QUANTAXIS/QAIndicator/talib_series.py](QUANTAXIS/QAIndicator/talib_series.py)

</details>



## Overview

The Technical Indicators module in QUANTAXIS provides a comprehensive suite of analytical tools for market data processing. It is designed around a modular architecture that separates low-level mathematical primitives (Series-based) from high-level indicator definitions (DataFrame-based). The system integrates deeply with `QADataStruct` objects, allowing users to apply complex technical analysis via the `add_func` interface.

## Module Architecture

The indicator system is split into several layers to balance ease of use with computational performance:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Trend Analysis"]
        B["Volatility Analysis"]
        C["Momentum Analysis"]
    end

    subgraph "Code Entity Space"
        direction TB
        subgraph "QAIndicator Module"
            BASE["base.py: Mathematical Primitives<br/>(MA, EMA, SMA, CROSS)"]
            IND["indicators.py: Standard Indicators<br/>(MACD, KDJ, RSI)"]
            TALIB_N["talib_numpy.py: High-speed NumPy/TA-Lib<br/>(TA_MACD, TA_RSI)"]
            TALIB_S["talib_series.py: Pandas Series TA-Lib<br/>(BBANDS, CMO)"]
        end
        
        subgraph "QAAnalysis Module"
            SIG["QAAnalysis_signal.py:<br/>Signal Processing (Butterworth, Peaks)"]
            BLK["QAAnalysis_block.py:<br/>Sector/Block Analysis"]
        end
    end

    A --> IND
    B --> TALIB_S
    C --> SIG
```

Sources: [QUANTAXIS/QAIndicator/__init__.py:23-30](), [QUANTAXIS/QAAnalysis/__init__.py:26-26]()

### Data Flow and Integration

Indicators typically consume a `pandas.DataFrame` or `pandas.Series` and return a structured `DataFrame` with labeled columns. When used with `QADataStruct`, the framework automatically handles multi-index data (code/date).

```mermaid
sequenceDiagram
    participant DS as QA_DataStruct
    participant IF as Indicator Function
    participant BASE as base.py (Primitives)
    participant NP as NumPy/Pandas

    DS->>IF: add_func(QA_indicator_MACD)
    IF->>BASE: EMA(CLOSE, 12)
    BASE->>NP: Series.ewm().mean()
    NP-->>BASE: Result Series
    BASE-->>IF: DIF / DEA
    IF-->>DS: Return DataFrame with DIF, DEA, MACD
```

Sources: [QUANTAXIS/QAIndicator/__init__.py:31-42](), [QUANTAXIS/QAIndicator/base.py:40-41]()

## Core Components

### 1. Base Primitives (`base.py`)
This file contains the foundational mathematical operations used to build complex indicators. These functions are designed to mimic the syntax of traditional trading software (like TDX/TongDaxin).

*   **Moving Averages**: `MA` (Rolling Mean), `EMA` (Exponential), and `SMA` (Weighted/William's SMA) [QUANTAXIS/QAIndicator/base.py:40-74]().
*   **Logic Gates**: `IF`, `IFAND`, `IFOR` for conditional branching in vectorized operations [QUANTAXIS/QAIndicator/base.py:179-199]().
*   **Signal Detection**: `CROSS` (Gold/Dead cross detection), `EVERY` (Condition persists for N days), `EXIST` (Condition met at least once in N days) [QUANTAXIS/QAIndicator/base.py:113-149]().
*   **Statistical Utilities**: `STD` (Standard Deviation), `AVEDEV` (Mean Absolute Deviation) [QUANTAXIS/QAIndicator/base.py:221-232]().

### 2. Standard Indicators (`indicators.py`)
High-level wrappers that accept a `DataFrame` containing `open`, `high`, `low`, `close`, and `volume`.

*   **Trend Following**: `QA_indicator_MACD`, `QA_indicator_DMI`, `QA_indicator_DMA`, `QA_indicator_EXPMA` [QUANTAXIS/QAIndicator/indicators.py:92-177]().
*   **Oscillators**: `QA_indicator_KDJ`, `QA_indicator_RSI`, `QA_indicator_BIAS`, `QA_indicator_CCI` [QUANTAXIS/QAIndicator/indicators.py:213-301]().
*   **Volume Analysis**: `QA_indicator_OBV`, `QA_indicator_VR`, `QA_indicator_CHO` [QUANTAXIS/QAIndicator/indicators.py:440-446](), [QUANTAXIS/QAIndicator/indicators.py:331-340](), [QUANTAXIS/QAIndicator/indicators.py:180-193]().

### 3. High-Performance Signal Processing (`QAAnalysis_signal.py`)
Beyond standard technical analysis, QUANTAXIS includes advanced signal processing techniques:

*   **Filtering**: Implementation of Butterworth lowpass filters via `scipy.signal` to reduce noise in price series [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:117-133]().
*   **Peak Detection**: `find_peak_vextors` uses `peakutils` and `argrelextrema` to identify local maxima and minima for trend line construction [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:89-149]().
*   **Time Series Momentum**: `time_series_momemtum` calculates risk-adjusted momentum [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:57-62]().
*   **Integration**: `Timeline_Integral` uses `numba.jit` to accelerate the calculation of cumulative signal sums (e.g., counting days since a cross) [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:181-204]().

## TA-Lib Integration

QUANTAXIS provides three specialized modules for TA-Lib integration, depending on the data format:

| Module | Purpose | Key Benefit |
| :--- | :--- | :--- |
| `talib_indicators.py` | DataFrame-to-DataFrame wrappers | Direct compatibility with `add_func` [QUANTAXIS/QAIndicator/talib_indicators.py:35-55]() |
| `talib_series.py` | Series-to-Series wrappers | Granular control over individual columns [QUANTAXIS/QAIndicator/talib_series.py:34-42]() |
| `talib_numpy.py` | NumPy-to-NumPy wrappers | Maximum speed; avoids Pandas overhead; used for heavy batch processing [QUANTAXIS/QAIndicator/talib_numpy.py:37-45]() |

### Specialized NumPy Indicators
`talib_numpy.py` includes custom implementations not found in standard TA-Lib, such as:
*   **HMA (Hull Moving Average)**: `TA_HMA` [QUANTAXIS/QAIndicator/talib_numpy.py:181-191]().
*   **ADX_MA**: A trend-color indicator that combines ADX and Moving Averages [QUANTAXIS/QAIndicator/talib_numpy.py:193-222]().

## Specialized Analysis

### Candlestick Patterns
The `QA_indicator_shadow` function provides structural analysis of price bars, calculating `upper_shadow`, `lower_shadow`, and `body` sizes to identify price action patterns [QUANTAXIS/QAIndicator/indicators.py:597-628]().

### Hurst Exponent
Though often implemented in factor research, the module supports analyzing the "memory" of a time series to determine if it is trending, mean-reverting, or random walk.

Sources: [QUANTAXIS/QAIndicator/indicators.py:1-15](), [QUANTAXIS/QAIndicator/base.py:1-23](), [QUANTAXIS/QAAnalysis/QAAnalysis_signal.py:1-26]()

---

# Page: Backtest Analysis

# Backtest Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAData/QAFeatureStruct.py](QUANTAXIS/QAData/QAFeatureStruct.py)
- [QUANTAXIS/QADataBridge/__init__.py](QUANTAXIS/QADataBridge/__init__.py)
- [QUANTAXIS/QADataBridge/arrow_converter.py](QUANTAXIS/QADataBridge/arrow_converter.py)
- [QUANTAXIS/QADataBridge/shared_memory.py](QUANTAXIS/QADataBridge/shared_memory.py)
- [QUANTAXIS/QAFactor/feature.py](QUANTAXIS/QAFactor/feature.py)
- [QUANTAXIS/QAFactor/featureAnalysis.py](QUANTAXIS/QAFactor/featureAnalysis.py)
- [QUANTAXIS/QAFactor/featureView.py](QUANTAXIS/QAFactor/featureView.py)
- [QUANTAXIS/QAFactor/featurepool.py](QUANTAXIS/QAFactor/featurepool.py)
- [QUANTAXIS/QAFactor/readme.md](QUANTAXIS/QAFactor/readme.md)
- [QUANTAXIS/QAFetch/QATushare.py](QUANTAXIS/QAFetch/QATushare.py)
- [QUANTAXIS/QAFetch/__init__.py](QUANTAXIS/QAFetch/__init__.py)
- [QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md](QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md)
- [QUANTAXIS/QARSBridge/__init__.py](QUANTAXIS/QARSBridge/__init__.py)
- [QUANTAXIS/QARSBridge/qars_account.py](QUANTAXIS/QARSBridge/qars_account.py)
- [QUANTAXIS/QARSBridge/qars_backtest.py](QUANTAXIS/QARSBridge/qars_backtest.py)
- [QUANTAXIS/QASU/save_backtest.py](QUANTAXIS/QASU/save_backtest.py)
- [QUANTAXIS/QASU/save_tushare.py](QUANTAXIS/QASU/save_tushare.py)
- [examples/factoranalysis.py](examples/factoranalysis.py)

</details>



## Purpose and Scope

This document details the backtest analysis functionality in QUANTAXIS, covering the factor research pipeline, performance evaluation tools, and high-performance Rust-accelerated analysis. It explains how to process simulation results, analyze factor effectiveness via `QAFactor`, and persist results using `save_backtest` or ClickHouse.

For details on the core backtesting engines, see [Analysis and Backtesting](#6). For technical indicators used during analysis, see [Technical Indicators](#6.1).

## QAFactor Analysis Pipeline

The `QAFactor` module provides a structured pipeline for factor research and analysis, moving from raw data to performance metrics.

### Factor Research Flow

```mermaid
flowchart TD
    subgraph "Factor Definition"
        DailyBase["QASingleFactor_DailyBase"]
        FactorPool["Factor Pool (e.g., MA10)"]
    end
    
    subgraph "Data Storage"
        CH_Factor[("ClickHouse: factor.factormetadata")]
        CH_Values[("ClickHouse: factor.{factorname}")]
    end
    
    subgraph "Analysis & Visualization"
        QAFeatureView["QAFeatureView"]
        QAFeatureAnalysis["QAFeatureAnalysis"]
        Alphalens["Alphalens (Tear Sheets)"]
    end

    DailyBase --> FactorPool
    FactorPool -- "calc()" --> CH_Values
    FactorPool -- "register()" --> CH_Factor
    CH_Values --> QAFeatureView
    CH_Factor --> QAFeatureView
    QAFeatureView --> QAFeatureAnalysis
    QAFeatureAnalysis -- "create_tear_sheet()" --> Alphalens
```

Sources: [QUANTAXIS/QAFactor/feature.py:9-27](), [QUANTAXIS/QAFactor/featureAnalysis.py:29-58](), [QUANTAXIS/QAFactor/featureView.py:9-21]()

### Key Factor Classes

| Class | Role | Key Methods |
|:---|:---|:---|
| `QASingleFactor_DailyBase` | Base class for defining daily factors. Handles ClickHouse registration and persistence. | `calc()`, `register()`, `insert_data()` |
| `QAFeatureView` | Management layer for multiple factors. Supports querying metadata and combining factor values. | `get_all_factorname()`, `get_single_factor()` |
| `QAFeatureAnalysis` | Statistical analysis engine for factors. Integrates with `alphalens` for performance evaluation. | `create_tear_sheet()`, `ic_statistic()`, `make_ret()` |

Sources: [QUANTAXIS/QAFactor/feature.py:9-32](), [QUANTAXIS/QAFactor/featureView.py:9-48](), [QUANTAXIS/QAFactor/featureAnalysis.py:29-115]()

## Performance Analysis & Metrics

QUANTAXIS utilizes both internal risk calculations and external libraries like `pyfolio` and `alphalens` to generate performance stats.

### Feature Analysis Metrics
The `QAFeatureAnalysis` class calculates specific metrics for factor evaluation:
*   **Information Coefficient (IC)**: Spearman correlation between factor values and forward returns [QUANTAXIS/QAFactor/featureAnalysis.py:127-131]().
*   **Information Ratio (IR)**: Rolling 20-day mean of IC divided by its standard deviation [QUANTAXIS/QAFactor/featureAnalysis.py:134-136]().
*   **Forward Returns**: Calculated based on `next_open` or `close` price models [QUANTAXIS/QAFactor/featureAnalysis.py:65-78]().

### Alphalens Integration
`QAFeatureAnalysis` prepares factor data for `alphalens` using `get_clean_factor_and_forward_returns`, allowing the generation of full "tear sheets" including quantile returns and turnover analysis [QUANTAXIS/QAFactor/featureAnalysis.py:92-115]().

## Rust-Accelerated Backtest Analysis

For large-scale data, QUANTAXIS provides the `QARSBridge` to access high-performance Rust components.

### Acceleration Components

```mermaid
classDiagram
    class QARSAccount {
        +buy()
        +sell()
        +get_qifi()
        +get_positions()
        -- 100x Speedup --
    }
    class QARSBacktest {
        +run(strategy)
        -- 10x Speedup --
    }
    class QARSStrategy {
        +on_bar(bar)
        +on_tick(tick)
    }
    QARSBacktest ..> QARSStrategy : executes
    QARSBacktest ..> QARSAccount : manages
```

Sources: [QUANTAXIS/QARSBridge/qars_account.py:20-61](), [QUANTAXIS/QARSBridge/qars_backtest.py:18-54]()

The `QARSBacktest` engine significantly reduces analysis time for 10-year daily backtests from ~30 seconds (Python) to ~3 seconds (Rust) [QUANTAXIS/QARSBridge/qars_backtest.py:49-53](). It returns comprehensive result dictionaries containing `total_return`, `annual_return`, `sharpe_ratio`, and `max_drawdown` [QUANTAXIS/QARSBridge/qars_backtest.py:85-91]().

## Persistence and Data Flow

### Factor Storage (ClickHouse)
Factors are persisted in a ClickHouse database named `factor`. Metadata is tracked in `factormetadata` with versioning and descriptions [QUANTAXIS/QAFactor/feature.py:14-23](). Factor values are stored in individual tables named after the factor, indexed by `(date, code)` [QUANTAXIS/QAFactor/feature.py:51-60]().

### Legacy Backtest Persistence
The `save_backtest` module provides functions to save account messages and history, though it is largely superseded by modern QIFI-based persistence.
*   **MongoDB**: Historically saved to `backtest_history` and `backtest_info` [QUANTAXIS/QASU/save_backtest.py:33-54]().
*   **CSV Export**: `QA_SU_save_account_to_csv` writes transaction logs including price, towards, amount, and commission fees to local files [QUANTAXIS/QASU/save_backtest.py:57-74]().

## System Entity Mapping

The following diagram maps high-level analysis concepts to their specific code entities within the QUANTAXIS ecosystem.

```mermaid
flowchart LR
    subgraph "Logic Space"
        IC["IC/IR Calculation"]
        TearSheet["Full Performance Report"]
        Persistence["Result Persistence"]
        RustEngine["High-Perf Engine"]
    end

    subgraph "Code Entity Space"
        QAFA["QAFeatureAnalysis"]
        AL["alphalens.tears"]
        SB["save_backtest.py"]
        QARSB["QARSBacktest"]
    end

    IC --- QAFA
    TearSheet --- AL
    Persistence --- SB
    RustEngine --- QARSB
```

Sources: [QUANTAXIS/QAFactor/featureAnalysis.py:7-8](), [QUANTAXIS/QASU/save_backtest.py:1-28](), [QUANTAXIS/QARSBridge/qars_backtest.py:18-30]()

### Code-to-Data Mapping

| Code Entity | Target Data Source | Purpose |
|:---|:---|:---|
| `QACKClient` | ClickHouse | High-speed retrieval of OHLCV and industry data [QUANTAXIS/QAFactor/featurepool.py:13-27]() |
| `QASingleFactor_DailyBase` | `factor` DB (ClickHouse) | Storage of calculated factor values [QUANTAXIS/QAFactor/feature.py:11-12]() |
| `DATABASE` (MongoDB) | `stock_day`, `stock_list` | Reference data for validation [QUANTAXIS/QASU/save_tushare.py:76-120]() |

Sources: [QUANTAXIS/QAFactor/feature.py](), [QUANTAXIS/QASU/save_tushare.py](), [QUANTAXIS/QAFactor/featurepool.py]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-publish.yml](.github/workflows/docker-publish.yml)
- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [.github/workflows/pythonpackage.yml](.github/workflows/pythonpackage.yml)
- [.github/workflows/qabase_docker.yml](.github/workflows/qabase_docker.yml)
- [.github/workflows/qaeventmq_docker.yml](.github/workflows/qaeventmq_docker.yml)
- [.github/workflows/qajupyter_docker.yml](.github/workflows/qajupyter_docker.yml)
- [docker/qa-base-gitee/Dockerfile](docker/qa-base-gitee/Dockerfile)
- [docker/qa-base/Dockerfile](docker/qa-base/Dockerfile)
- [docker/qa-community-rust/Dockerfile](docker/qa-community-rust/Dockerfile)
- [docker/qa-community-rust/run-community.sh](docker/qa-community-rust/run-community.sh)
- [docker/qa-community-rust/runcelery.sh](docker/qa-community-rust/runcelery.sh)
- [docker/qa-community-rust/wait_for_it.sh](docker/qa-community-rust/wait_for_it.sh)
- [docker/qa-jupyter-go-r/Dockerfile](docker/qa-jupyter-go-r/Dockerfile)
- [docker/qa-jupyter/Dockerfile](docker/qa-jupyter/Dockerfile)
- [docker/qa-jupyter/jupyter_notebook_config.py](docker/qa-jupyter/jupyter_notebook_config.py)
- [docker/qa-service-future/docker-compose.yaml](docker/qa-service-future/docker-compose.yaml)
- [docker/qa-service-pro/docker-compose.yaml](docker/qa-service-pro/docker-compose.yaml)
- [docker/qa-service-rust/docker-compose.yaml](docker/qa-service-rust/docker-compose.yaml)
- [docker/qa-service-rust/env.env](docker/qa-service-rust/env.env)
- [docker/qa-service-rust/start.bat](docker/qa-service-rust/start.bat)
- [docker/qa-service-rust/wait_for_it.sh](docker/qa-service-rust/wait_for_it.sh)
- [docker/qa-service/docker-compose.yaml](docker/qa-service/docker-compose.yaml)
- [docker/qa-service/start.bat](docker/qa-service/start.bat)

</details>



This document provides a high-level overview of the deployment strategies and configurations for the QUANTAXIS system. QUANTAXIS is designed as a microservices-based platform, utilizing Docker and modern orchestration tools to manage data fetching, analysis, and trading workflows.

## 1. Deployment Overview

QUANTAXIS utilizes a containerized architecture to ensure environment consistency across research and production. The deployment ecosystem ranges from a single-container research environment to a multi-service professional trading stack.

```mermaid
graph TD
    subgraph "External Sources"
        TDX["TDX/Tushare/Binance"]
    end

    subgraph "Data Layer"
        MGDB["mgdb (MongoDB)"]
        CH["qaclickhouse (ClickHouse)"]
        RD["redis (Redis)"]
    end

    subgraph "Messaging"
        MQ["qaeventmq (RabbitMQ)"]
    end

    subgraph "Execution & Logic"
        QA["qa (QA Community/Jupyter)"]
        WEB["qaweb (Celery/Webserver)"]
        TRD["qatrader (Trading Server)"]
        COL["qamarketcollector (Collector)"]
    end

    TDX --> COL
    COL --> MGDB
    COL --> MQ
    QA --> MGDB
    QA --> MQ
    WEB --> MQ
    TRD --> MQ
    TRD --> MGDB
    CH -.-> QA
```

Sources: [docker/qa-service/docker-compose.yaml:2-115](), [docker/qa-service-pro/docker-compose.yaml:2-207]()

## 2. Deployment Tiers

QUANTAXIS offers several deployment configurations, defined via `docker-compose.yaml` files, to match different use cases:

*   **Standard (`qa-service`)**: The baseline deployment featuring MongoDB, RabbitMQ, the QA Community container (Jupyter), and the QA Web server. [docker/qa-service/docker-compose.yaml:1-128]().
*   **Futures Trading (`qa-service-future`)**: Adds specialized components for futures, including `qactpbeebroker` for CTP integration and a dedicated market collector. [docker/qa-service-future/docker-compose.yaml:112-143]().
*   **Professional (`qa-service-pro`)**: A full-stack production environment including Airflow for DAG scheduling, ClickHouse for high-performance analytics, and the Open Trade Gateway. [docker/qa-service-pro/docker-compose.yaml:108-248]().
*   **Rust Enhanced (`qa-service-rust`)**: Integrates Rust-based components and Redis for high-frequency data caching and performance-critical tasks. [docker/qa-service-rust/docker-compose.yaml:86-118]().

For details, see [Service Architecture](#7.2).

## 3. Container Images

The QUANTAXIS ecosystem is built upon a hierarchy of Docker images:

| Image Name | Purpose | Key Components |
| :--- | :--- | :--- |
| `qabase` | Foundation | Python 3.8, locales, base requirements [docker/qa-base/Dockerfile:1-48]() |
| `qa-jupyter` | Research | Jupyter Lab, TA-Lib, interactive widgets [docker/qa-jupyter/Dockerfile:1-48]() |
| `qacommunity-rust` | All-in-one | Rust 1.55, Go 1.15, Celery, Webserver, Jupyter [docker/qa-community-rust/Dockerfile:1-113]() |
| `qaeventmq` | Messaging | RabbitMQ with pre-configured exchanges [docker/qa-service/docker-compose.yaml:79-90]() |

For details, see [Docker Setup](#7.1).

## 4. Environment and Configuration

The framework relies on a centralized setting management system. The `QA_Setting` class (often accessed via the `QASETTING` singleton) manages connections to the various microservices.

### Service Coordination
Services are coordinated using environment variables and entrypoint scripts. For instance, the `wait_for_it.sh` script is used to ensure RabbitMQ is available before starting Celery workers or trading servers. [docker/qa-community-rust/wait_for_it.sh:1-10]().

### Startup Flow
1.  **Network Setup**: A dedicated bridge network (e.g., `172.19.0.0/24`) is created with static IPs. [docker/qa-service/docker-compose.yaml:123-128]().
2.  **Resource Initialization**: Volumes like `qamg` (database) and `qacode` (user logic) are mapped. [docker/qa-service/docker-compose.yaml:116-122]().
3.  **Service Launch**: Containers start, and scripts like `runcelery.sh` launch background tasks. [docker/qa-community-rust/runcelery.sh:1-14]().

For details, see [Environment Configuration](#7.3).

## 5. CI/CD Workflows

QUANTAXIS uses GitHub Actions to automate the building and publishing of Docker images to registries (Docker Hub and GHCR).

*   **Docker Publish**: Triggered on master/develop branch pushes or version tags. [ .github/workflows/docker-publish.yml:12-23]().
*   **Compatibility Verification**: Before building, a `verify_compatibility.py` script is executed to ensure framework integrity. [ .github/workflows/docker-publish.yml:43-44]().
*   **Multi-Platform Support**: Images are built for both `linux/amd64` and `linux/arm64`. [ .github/workflows/docker-publish.yml:72]().

Sources: [ .github/workflows/docker-publish.yml:1-76](), [ .github/workflows/qabase_docker.yml:1-30]()

***

**Child Pages:**
*   [Docker Setup](#7.1) — Detailed Dockerfile structures, base images, and Jupyter configurations.
*   [Service Architecture](#7.2) — Deep dive into the microservices, Airflow DAGs, and Kubernetes options.
*   [Environment Configuration](#7.3) — Guide to `QA_Setting`, database resource managers, and setup scripts.

---

# Page: Docker Setup

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonpackage.yml](.github/workflows/pythonpackage.yml)
- [docker/ctpbee-base/Dockerfile](docker/ctpbee-base/Dockerfile)
- [docker/qa-base-gitee/Dockerfile](docker/qa-base-gitee/Dockerfile)
- [docker/qa-base/Dockerfile](docker/qa-base/Dockerfile)
- [docker/qa-community-gpu/Dockerfile](docker/qa-community-gpu/Dockerfile)
- [docker/qa-community-gpu/readme.txt](docker/qa-community-gpu/readme.txt)
- [docker/qa-community-gpu/setup.sh](docker/qa-community-gpu/setup.sh)
- [docker/qa-community-rust/Dockerfile](docker/qa-community-rust/Dockerfile)
- [docker/qa-community-rust/run-community.sh](docker/qa-community-rust/run-community.sh)
- [docker/qa-community-rust/runcelery.sh](docker/qa-community-rust/runcelery.sh)
- [docker/qa-community-rust/wait_for_it.sh](docker/qa-community-rust/wait_for_it.sh)
- [docker/qa-eventmq/Dockerfile](docker/qa-eventmq/Dockerfile)
- [docker/qa-jupyter-go-r/Dockerfile](docker/qa-jupyter-go-r/Dockerfile)
- [docker/qa-jupyter/Dockerfile](docker/qa-jupyter/Dockerfile)
- [docker/qa-jupyter/entrypoint.sh](docker/qa-jupyter/entrypoint.sh)
- [docker/qa-jupyter/runpy.sh](docker/qa-jupyter/runpy.sh)
- [docker/qa-jupyter/wait_for_it.sh](docker/qa-jupyter/wait_for_it.sh)
- [docker/qa-service-rust/docker-compose.yaml](docker/qa-service-rust/docker-compose.yaml)
- [docker/qa-service-rust/env.env](docker/qa-service-rust/env.env)
- [docker/qa-service-rust/start.bat](docker/qa-service-rust/start.bat)
- [docker/qa-service-rust/wait_for_it.sh](docker/qa-service-rust/wait_for_it.sh)
- [docker/qa-service/wait_for_it.sh](docker/qa-service/wait_for_it.sh)
- [docker/qa-web/Dockerfile](docker/qa-web/Dockerfile)
- [docker/qa-web/entrypoint.sh](docker/qa-web/entrypoint.sh)
- [docker/qavscode/Dockerfile](docker/qavscode/Dockerfile)
- [docker/readme.md](docker/readme.md)

</details>



This page documents the Docker-based deployment options for QUANTAXIS, including available Docker images, their configurations, and setup procedures. QUANTAXIS offers multiple specialized Docker containers for different use cases, from basic development environments to high-performance Rust-accelerated analysis and GPU-accelerated machine learning.

## Docker Images Overview

QUANTAXIS provides several Docker images to support different deployment scenarios:

| Image | Description | Base Image | Exposed Ports |
|-------|-------------|------------|---------------|
| `qa-base` | Core QUANTAXIS libraries and dependencies | `daocloud.io/quantaxis/qaanaconda` | - |
| `qa-jupyter` | Jupyter notebook/lab environment | `qa-base` | 8888 |
| `qa-web` | Web interface for QUANTAXIS | `qa-base` | 8010 |
| `qa-community-rust` | High-performance Rust/Go environment | `qa-jupyter` | 80, 8010, 8787, 8020, 8080 |
| `qa-community-gpu` | GPU-enabled ML/DL environment | `nvidia/cuda:10.2-runtime` | 8888, 80 |
| `qa-eventmq` | RabbitMQ for event messaging | `rabbitmq:management` | 15672, 5672, 4369 |
| `qa-base-gitee` | Chinese mirror-optimized base image | `python:3.8.6-buster` | - |

Sources: [docker/qa-base/Dockerfile:1-2](), [docker/qa-jupyter/Dockerfile:1-1](), [docker/qa-community-rust/Dockerfile:1-1](), [docker/qa-web/Dockerfile:1-1](), [docker/qa-base-gitee/Dockerfile:1-1]()

## Docker Image Hierarchy

The image hierarchy is designed to minimize redundancy by layering specialized tools on top of a common base.

```mermaid
graph TD
    subgraph "Base Layer"
        QAAnaconda["daocloud.io/quantaxis/qaanaconda"]
        PythonBuster["python:3.8.6-buster"]
        CUDA["nvidia/cuda:10.2-runtime"]
    end
    
    subgraph "Core Images"
        QABase["qa-base"]
        QABaseGitee["qa-base-gitee"]
    end
    
    subgraph "Application Images"
        QAJupyter["qa-jupyter"]
        QAWeb["qa-web"]
        QACommunityRust["qa-community-rust"]
        QACommunityGPU["qa-community-gpu"]
    end
    
    QAAnaconda --> QABase
    PythonBuster --> QABaseGitee
    QABase --> QAJupyter
    QABase --> QAWeb
    QAJupyter --> QACommunityRust
    CUDA --> QACommunityGPU
```

Sources: [docker/qa-base/Dockerfile:1-1](), [docker/qa-jupyter/Dockerfile:1-1](), [docker/qa-community-rust/Dockerfile:1-1](), [docker/qa-web/Dockerfile:1-1](), [docker/qa-base-gitee/Dockerfile:1-1]()

## Docker Image Details

### qa-base
The foundation for most QUANTAXIS images. It provides the core environment, locale settings, and pre-installed core libraries.
*   **Locale:** Configures `zh_CN.UTF-8` for proper Chinese character support [docker/qa-base/Dockerfile:15-21]().
*   **Timezone:** Sets `Asia/Shanghai` [docker/qa-base/Dockerfile:39-41]().
*   **Structure:** Pre-creates `/root/.quantaxis/setting` for configuration persistence [docker/qa-base/Dockerfile:47-47]().

### qa-jupyter
Extends `qa-base` with a full data science stack.
*   **TA-Lib:** Compiles `ta-lib` from source to ensure high-performance technical indicator calculation [docker/qa-jupyter/Dockerfile:9-15]().
*   **Extensions:** Enables `widgetsnbextension` and `jupyterlab` server extensions [docker/qa-jupyter/Dockerfile:22-23]().
*   **Entrypoint:** Uses `runpy.sh` to launch JupyterLab [docker/qa-jupyter/Dockerfile:47-47]().

### qa-community-rust
A heavy-duty image for the modern QUANTAXIS ecosystem, incorporating Rust and Go for performance.
*   **Rust Toolchain:** Installs Rust 1.55.0 and `evcxr_jupyter` for Rust support within Jupyter [docker/qa-community-rust/Dockerfile:22-52](), [docker/qa-community-rust/Dockerfile:85-86]().
*   **Go Toolchain:** Installs Go 1.15.6 and `gophernotes` for Go kernel support [docker/qa-community-rust/Dockerfile:64-84]().
*   **Services:** Includes `quantaxis_webserver`, `qifi_manager`, `qavifiserver`, and a binary `portfoliohandler` [docker/qa-community-rust/Dockerfile:13-17](), [docker/qa-community-rust/Dockerfile:98-99]().
*   **Execution:** Uses `run-community.sh` as the primary command, which starts Jupyter and the community web server [docker/qa-community-rust/Dockerfile:112-112](), [docker/qa-community-rust/run-community.sh:1-10]().

### qa-community-gpu
Designed for deep learning workloads using NVIDIA GPUs.
*   **ML Stack:** Installs `tensorflow-gpu==1.15.0`, `keras-gpu`, and `py-xgboost-gpu` via Conda [docker/qa-community-gpu/setup.sh:54-54]().
*   **Web Layer:** Includes an Nginx configuration to proxy Jupyter and provide basic authentication [docker/qa-community-gpu/setup.sh:108-180]().
*   **Visualization:** Configures Matplotlib with Chinese font support (`WenQuanYi Micro Hei`) [docker/qa-community-gpu/setup.sh:85-91]().

## Service Architecture and Deployment

The `qa-service-rust` deployment utilizes a multi-container architecture orchestrated via `docker-compose`.

### Container Interaction Diagram

This diagram maps the natural language service names to their specific code entities and network configurations.

```mermaid
flowchart LR
    subgraph "QA Service Cluster"
        QA["qacommunity-rust (172.19.0.3)"]
        QAWEB["qaweb (172.19.0.4)"]
        MGDB["mgdb (172.19.0.2)"]
        MQ["qaeventmq (172.19.0.5)"]
        TRADER["qatrader (172.19.0.9)"]
    end

    QA -- "MONGODB=mgdb" --> MGDB
    QAWEB -- "QARUN_AMQP" --> MQ
    QAWEB -- "MONGODB=mgdb" --> MGDB
    TRADER -- "QAPUBSUB_IP" --> MQ
    
    subgraph "Code Entities"
        QA_SRV["quantaxis_webserver"]
        QIFI_MGR["qifi_manager"]
        CELERY["celery -A quantaxis_run"]
        QATRADER_SRV["qatraderserver"]
    end

    QAWEB -.-> QA_SRV
    QAWEB -.-> QIFI_MGR
    QAWEB -.-> CELERY
    TRADER -.-> QATRADER_SRV
```

Sources: [docker/qa-service-rust/docker-compose.yaml:3-119](), [docker/qa-community-rust/runcelery.sh:7-13]()

### Network and Volumes
*   **Network:** Uses a static subnet `172.19.0.0/24` [docker/qa-service-rust/docker-compose.yaml:131-133]().
*   **Volumes:**
    *   `qamg`: Persistent storage for MongoDB data files [docker/qa-service-rust/docker-compose.yaml:122-124]().
    *   `qacode`: Persistent storage for user strategies and code [docker/qa-service-rust/docker-compose.yaml:125-127]().

## Deployment Procedures

### Volume Initialization
Before running the services, external volumes must be created to ensure data persistence [docker/readme.md:106-107]():
```bash
docker volume create --name=qamg
docker volume create --name=qacode
```

### Starting the Stack
Deployment is managed via `docker-compose`. The `wait_for_it.sh` script is used to ensure RabbitMQ is ready before dependent services start [docker/qa-service-rust/docker-compose.yaml:54-54]().

```bash
# Standard startup
docker-compose up -d

# Updating images
docker-compose pull
docker-compose up -d
```

Sources: [docker/readme.md:128-131](), [docker/qa-service-rust/docker-compose.yaml:54-54]()

### Database Operations
The documentation provides specific patterns for backing up and restoring the `qamg` volume using an Alpine-based temporary container.

**Backup:**
```bash
docker run --rm -v qamg:/data/db -v $(pwd):/backup alpine tar zcvf /backup/dbbackup.tar /data/db
```
Sources: [docker/readme.md:224-227]()

**Restore:**
```bash
docker run --rm -v qamg:/data/db -v $(pwd):/backup alpine sh -c "cd /data/db && rm -rf diagnostic.data journal configdb && cd / && tar xvf /backup/dbbackup.tar"
```
Sources: [docker/readme.md:237-245]()

## Port Mapping Reference

| Port | Service | Image |
|------|---------|-------|
| 27017 | MongoDB | `qamongo_single` |
| 8888 | JupyterLab | `qa-jupyter` / `qa-community-rust` |
| 8010 | QUANTAXIS Web Server | `qa-web` / `qa-community-rust` |
| 81 | Community Interface (Nginx) | `qa-community-rust` |
| 15672 | RabbitMQ Management | `qa-eventmq` |
| 5672 | RabbitMQ AMQP | `qa-eventmq` |
| 8020 | QATrader Server | `qatrader` |

Sources: [docker/qa-service-rust/docker-compose.yaml:12-118](), [docker/readme.md:154-162]()

---

# Page: Service Architecture

# Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/just_database.yaml](docker/just_database.yaml)
- [docker/qa-jupyter/jupyter_notebook_config.py](docker/qa-jupyter/jupyter_notebook_config.py)
- [docker/qa-service-future/docker-compose.yaml](docker/qa-service-future/docker-compose.yaml)
- [docker/qa-service-future/docker-compose3.yaml](docker/qa-service-future/docker-compose3.yaml)
- [docker/qa-service-future/env.env](docker/qa-service-future/env.env)
- [docker/qa-service-pro/docker-compose.yaml](docker/qa-service-pro/docker-compose.yaml)
- [docker/qa-service-pro/docker-compose3.yaml](docker/qa-service-pro/docker-compose3.yaml)
- [docker/qa-service-pro/env.env](docker/qa-service-pro/env.env)
- [docker/qa-service/docker-compose.yaml](docker/qa-service/docker-compose.yaml)
- [docker/qa-service/docker-compose3.yaml](docker/qa-service/docker-compose3.yaml)
- [docker/qa-service/env.env](docker/qa-service/env.env)
- [docker/qa-service/start.bat](docker/qa-service/start.bat)
- [docker/qaservice_docker.sh](docker/qaservice_docker.sh)

</details>



This document details the microservices architecture of QUANTAXIS deployment. It covers the core services, their interactions, deployment configurations, and communication patterns. For Docker setup instructions, see [7.1 Docker Setup](). For environment configuration details, see [7.3 Environment Configuration]().

## Core Services Overview

QUANTAXIS employs a microservices architecture where components run as separate Docker containers that communicate through well-defined interfaces. This modular approach enables scalability, component isolation, and flexible deployment options.

```mermaid
graph TD
    subgraph "Data Storage"
        mgdb[("mgdb (MongoDB)")]
        qaclickhouse[("qaclickhouse (ClickHouse)")]
    end
    
    subgraph "Message Queue"
        qaeventmq["qaeventmq (RabbitMQ)"]
        qaredis["qaredis (Redis)"]
    end
    
    subgraph "Core Services"
        qa["qa (QA Community)"]
        qaweb["qaweb (Web Interface)"]
        qatrader["qatrader (Trading Server)"]
    end
    
    subgraph "Trading Integration"
        qactpbeebroker["qactpbeebroker"]
        otg["open-trade-gateway"]
    end

    mgdb --- qa
    mgdb --- qaweb
    mgdb --- qatrader
    
    qaeventmq --- qa
    qaeventmq --- qaweb
    qaeventmq --- qatrader
    qaeventmq --- qactpbeebroker
    
    qatrader --- otg
    qatrader --- qactpbeebroker
```

Sources: [docker/qa-service/docker-compose.yaml:2-114](), [docker/qa-service-pro/docker-compose.yaml:2-206]()

## Service Descriptions

### MongoDB (mgdb)

MongoDB serves as the primary data storage service for financial market data, account information, and backtest results. In all deployment tiers, it is configured as a single instance.

*   **Volume Mapping**: Data is persisted to an external volume named `qamg` mapped to `/data/db` [docker/qa-service/docker-compose.yaml:71-72]().
*   **Initialization**: The default database is set via `MONGO_INITDB_DATABASE=quantaxis` [docker/qa-service/docker-compose.yaml:70]().

### RabbitMQ (qaeventmq)

RabbitMQ provides the message broker functionality for the `QAPubSub` system, handling real-time order flows and event distribution.

*   **Ports**: Exposes `5672` (AMQP), `15672` (Management UI), and `4369` (EPM) [docker/qa-service/docker-compose.yaml:81-84]().
*   **Role**: Acts as the backbone for the `QARUN_AMQP` connection string used by Celery workers [docker/qa-service/docker-compose.yaml:51]().

### QA Community (qa)

The primary application container providing Jupyter notebooks and the core Python/Rust framework.

*   **Execution**: Often runs the `qaweb` process or Jupyter environment [docker/qa-service/docker-compose.yaml:20]().
*   **Static IP**: Assigned `172.19.0.3` in standard networks [docker/qa-service/docker-compose.yaml:11]().

### QA Web & Celery (qaweb)

This service manages the Tornado-based web server and distributed task execution via Celery.

*   **Startup Sequence**: Uses `/root/wait_for_it.sh` to ensure `qaeventmq:5672` is available before executing `/root/runcelery.sh` [docker/qa-service/docker-compose.yaml:54]().
*   **Task Broker**: Connected via `QARUN_AMQP` [docker/qa-service/docker-compose.yaml:51]().

### QA Trader (qatrader)

The execution engine for live trading and order management.

*   **Command**: Executes `qatraderserver` after waiting for the message queue [docker/qa-service/docker-compose.yaml:109]().
*   **Endpoints**: Listens on port `8020` [docker/qa-service/docker-compose.yaml:96]().

## Deployment Tiers

QUANTAXIS supports three primary deployment tiers, each defined by a specific `docker-compose.yaml` configuration.

### 1. Basic Service (qa-service)
The standard deployment for research and basic automated trading.
*   **Components**: `qa`, `qaweb`, `mgdb`, `qaeventmq`, `qatrader` [docker/qa-service/docker-compose.yaml:2-114]().
*   **Network**: Uses `qanetwork` on subnet `172.19.0.0/24` [docker/qa-service/docker-compose.yaml:127]().

### 2. Future Trading (qa-service-future)
Optimized for high-frequency futures data collection and CTP integration.
*   **Additional Components**:
    *   `qactpbeebroker`: Integrates with CTP using `QACTPBEE` command [docker/qa-service-future/docker-compose.yaml:113-128]().
    *   `qamarketcollector`: Rust-based market data collector (`qamarket-rs`) [docker/qa-service-future/docker-compose.yaml:131-141]().

### 3. Professional Pipeline (qa-service-pro)
A production-grade architecture including analytical databases and workflow orchestration.
*   **Data Tier**: Adds `qaclickhouse` for high-performance OLAP on port `8123` [docker/qa-service-pro/docker-compose.yaml:173-184]().
*   **Orchestration**: Deploys a full Airflow stack (Webserver, Scheduler, Worker, Flower) with a `postgres` backend and `redis` broker [docker/qa-service-pro/docker-compose.yaml:208-282]().
*   **Gateway**: Includes `open-trade-gateway` for institutional execution [docker/qa-service-pro/docker-compose.yaml:108-124]().

## Service Communication & Startup

### Startup Sequencing
To prevent race conditions where application logic starts before databases are ready, QUANTAXIS utilizes a "wait-for-it" pattern.

```mermaid
sequenceDiagram
    participant MQ as "qaeventmq (RabbitMQ)"
    participant Collector as "qamarketcollector"
    participant Web as "qaweb (Celery)"
    participant Trader as "qatrader"

    Note over Collector, Trader: Services in "Wait" State
    Collector->>MQ: TCP Check (Port 5672)
    Web->>MQ: TCP Check (Port 5672)
    Trader->>MQ: TCP Check (Port 5672)
    MQ-->>Collector: Success
    MQ-->>Web: Success
    MQ-->>Trader: Success
    Collector->>Collector: Execute start_collector.sh
    Web->>Web: Execute runcelery.sh
    Trader->>Trader: Execute qatraderserver
```

Sources: [docker/qa-service/docker-compose.yaml:54](), [docker/qa-service-pro/docker-compose.yaml:170](), [docker/qa-service-pro/docker-compose.yaml:201]()

### Static IP Assignments
For reliable internal service discovery, QUANTAXIS uses static IPv4 assignments within the Docker bridge network.

| Service | Standard IP (`qanetwork`) | Pro IP (`qanetwork_pro`) | Port |
| :--- | :--- | :--- | :--- |
| `mgdb` | `172.19.0.2` | `172.19.3.2` | 27017 |
| `qa` | `172.19.0.3` | `172.19.3.3` | 8888 |
| `qaweb` | `172.19.0.4` | `172.19.3.4` | 8010 |
| `qaeventmq` | `172.19.0.5` | `172.19.3.5` | 5672 |
| `qactpbeebroker`| `172.19.0.7` | `172.19.3.7` | 5000 |
| `qamarketcollector`| `172.19.0.8` | `172.19.3.8` | 8011 |
| `qaclickhouse` | N/A | `172.19.3.10` | 8123 |
| `qatrader` | `172.19.0.9` | `172.19.3.12` | 8020 |

Sources: [docker/qa-service/docker-compose.yaml:11-113](), [docker/qa-service-pro/docker-compose.yaml:34-205]()

## Volume Mapping Strategy

QUANTAXIS relies on external Docker volumes to ensure data persistence across container restarts and updates.

*   **`qamg`**: Persists MongoDB data [docker/qa-service/docker-compose.yaml:117-119]().
*   **`qacode`**: Maps to `/root/code`, allowing users to persist Jupyter notebooks and custom strategy scripts [docker/qa-service/docker-compose.yaml:25-26]().
*   **`qadag`**: Used in the Pro tier to sync Airflow DAGs between the host and the `scheduler`/`worker` containers [docker/qa-service-pro/docker-compose.yaml:223, 266]().
*   **OTG Volumes**: `qaconf`, `qauser`, and `qalog` provide persistence for the Open Trade Gateway's configuration and logs [docker/qa-service-pro/docker-compose.yaml:115-118]().

Sources: [docker/qa-service/docker-compose.yaml:116-122](), [docker/qa-service-pro/docker-compose.yaml:305-326]()

## Airflow/Celery Production Pipeline

In the `qa-service-pro` deployment, task management is handled by a distributed Airflow cluster.

1.  **Workflow Definition**: DAGs are stored in the `qadag` volume [docker/qa-service-pro/docker-compose.yaml:223]().
2.  **Scheduling**: The `scheduler` monitors DAGs and triggers tasks based on market events or time [docker/qa-service-pro/docker-compose.yaml:262-271]().
3.  **Execution**: Tasks are dispatched to `worker` nodes via the `redis` broker using the `CeleryExecutor` [docker/qa-service-pro/docker-compose.yaml:217, 274-282]().
4.  **Monitoring**: The `flower` service provides a real-time dashboard for Celery worker health on port `5555` [docker/qa-service-pro/docker-compose.yaml:235-245]().

Sources: [docker/qa-service-pro/docker-compose.yaml:208-282]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUANTAXIS/QAFetch/QATdx_adv.py](QUANTAXIS/QAFetch/QATdx_adv.py)
- [QUANTAXIS/QAFetch/QAdata.py](QUANTAXIS/QAFetch/QAdata.py)
- [QUANTAXIS/QASU/user.py](QUANTAXIS/QASU/user.py)
- [QUANTAXIS/QAUtil/QALogs.py](QUANTAXIS/QAUtil/QALogs.py)
- [QUANTAXIS/QAUtil/QAMongo.py](QUANTAXIS/QAUtil/QAMongo.py)
- [QUANTAXIS/QAUtil/QAResourceManager.py](QUANTAXIS/QAUtil/QAResourceManager.py)
- [QUANTAXIS/QAUtil/QASetting.py](QUANTAXIS/QAUtil/QASetting.py)
- [QUANTAXIS/QAUtil/QASql.py](QUANTAXIS/QAUtil/QASql.py)
- [STU/views01.md](STU/views01.md)
- [config/data_init.py](config/data_init.py)
- [config/install_rust.sh](config/install_rust.sh)
- [config/readme.md](config/readme.md)
- [config/run_backend.sh](config/run_backend.sh)
- [config/update_data.py](config/update_data.py)
- [examples/resource_manager_example.py](examples/resource_manager_example.py)
- [install_afterrequirements.txt](install_afterrequirements.txt)

</details>



This page provides a technical guide for setting up and managing the QUANTAXIS environment. It covers the configuration lifecycle managed by `QA_Setting`, database resource management through specialized managers, and the scripts provided for environment initialization and data maintenance.

## Configuration Lifecycle and QASETTING

The core of the QUANTAXIS configuration system is the `QA_Setting` class, which is instantiated as a singleton `QASETTING` [QUANTAXIS/QAUtil/QASetting.py:210](). It manages the connection strings and application-wide parameters.

### Configuration Hierarchy
QUANTAXIS follows a multi-tier configuration lookup strategy:
1.  **Environment Variables**: Checks for `MONGOURI` or `MONGODB` [QUANTAXIS/QAUtil/QASetting.py:40,191-192]().
2.  **Local config.ini**: Reads from `~/.quantaxis/setting/config.ini` [QUANTAXIS/QAUtil/QASetting.py:42,61-62]().
3.  **Database Fallback**: If a setting is missing in the local file, it attempts to retrieve it from the MongoDB collection `quantaxis.usersetting` [QUANTAXIS/QAUtil/QASetting.py:101-104]().
4.  **Defaults**: Hardcoded fallbacks (e.g., `localhost:27017`) [QUANTAXIS/QAUtil/QASetting.py:41]().

### Configuration Flow
The following diagram illustrates how `QA_Setting` resolves configuration values:

```mermaid
sequenceDiagram
    participant User as "User/Code"
    participant QAS as "QASETTING (QA_Setting)"
    participant INI as "config.ini"
    participant MDB as "MongoDB (usersetting)"

    User->>QAS: get_config(section, option)
    QAS->>INI: Read [section][option]
    alt Found in INI
        INI-->>QAS: value
        QAS-->>User: value
    else Not found in INI
        QAS->>MDB: find_one({'section': section})
        alt Found in DB
            MDB-->>QAS: value
            QAS-->>User: value
        else Not found in DB
            QAS->>MDB: set_config(default_value)
            MDB-->>QAS: ACK
            QAS-->>User: default_value
        end
    end
```
Sources: [QUANTAXIS/QAUtil/QASetting.py:79-108]()

## Database Resource Management

QUANTAXIS utilizes a unified resource management layer to handle connections to various backends. The `QAResourcePool` singleton manages lifecycle for MongoDB, RabbitMQ, ClickHouse, and Redis [QUANTAXIS/QAUtil/QAResourceManager.py:95-110]().

### Specialized Resource Managers
Each manager inherits from `QABaseResourceManager` [QUANTAXIS/QAUtil/QAResourceManager.py:162]() and implements connection pooling and health checks.

| Manager Class | Backend | Key Features |
|:---|:---|:---|
| `QAMongoResourceManager` | MongoDB | Supports sync/async modes, connection pooling (max 100) [QUANTAXIS/QAUtil/QAResourceManager.py:226-241](). |
| `QARabbitMQResourceManager` | RabbitMQ | Manages channels and automatic reconnection [QUANTAXIS/QAUtil/QAResourceManager.py:60-69](). |
| `QAClickHouseResourceManager` | ClickHouse | Optimized for high-throughput OLAP data insertion [QUANTAXIS/QAUtil/QAResourceManager.py:74-81](). |
| `QARedisResourceManager` | Redis | Handles caching and state management [QUANTAXIS/QAUtil/QAResourceManager.py:84-91](). |

### Resource Management Entity Map
This diagram maps system resources to their respective code entities and connection utilities.

```mermaid
graph LR
    subgraph "Resource Management Layer"
        RM_BASE["QABaseResourceManager"]
        POOL["QAResourcePool"]
    end

    subgraph "Database Entities"
        MDB_RM["QAMongoResourceManager"]
        CH_RM["QAClickHouseResourceManager"]
        RMQ_RM["QARabbitMQResourceManager"]
        RED_RM["QARedisResourceManager"]
    end

    subgraph "Connection Utilities"
        M_SET["QA_util_sql_mongo_setting"]
        AM_SET["QA_util_sql_async_mongo_setting"]
    end

    POOL --> MDB_RM
    POOL --> CH_RM
    POOL --> RMQ_RM
    POOL --> RED_RM

    MDB_RM -- "uses" --> M_SET
    MDB_RM -- "uses" --> AM_SET
    
    RM_BASE <|-- MDB_RM
    RM_BASE <|-- CH_RM
    RM_BASE <|-- RMQ_RM
    RM_BASE <|-- RED_RM
```
Sources: [QUANTAXIS/QAUtil/QAResourceManager.py:121-172](), [QUANTAXIS/QAUtil/QASql.py:31-90]()

## Setup and Initialization Scripts

QUANTAXIS provides a suite of scripts in the `config/` directory for system setup and data initialization.

### Environment Setup
*   **Ubuntu Setup**: `config/ubuntu16.sh` automates the installation of MongoDB, Python dependencies, and system libraries.
*   **Rust Integration**: `config/install_rust.sh` sets up the Rust toolchain (v1.57.0) and CMAKE required for the high-performance Rust core and Jupyter extensions [config/install_rust.sh:1-42]().
*   **Backend Services**: `config/run_backend.sh` restarts the MongoDB service and launches the Node.js based webkit backend [config/run_backend.sh:1-12]().

### Data Initialization
The `config/data_init.py` script provides a `datamodelx` class to initialize ClickHouse tables for various market types (Stock, Future, Index, ETF) [config/data_init.py:24-75]().

```python
# Example: Creating ClickHouse tables for Stock Day data
model = datamodelx(market='stock', frequence='day')
model.create_table()
```
Sources: [config/data_init.py:94-123]()

### Maintenance and Updates
Routine data updates are handled by `config/update_data.py`, which invokes the `QA_SU_save_*` series of functions to synchronize local MongoDB storage with remote TDX servers [config/update_data.py:28-41]().

## Connection Pool Execution (QA_Tdx_Executor)

For high-concurrency data fetching, QUANTAXIS uses the `QA_Tdx_Executor` connection pool [QUANTAXIS/QAFetch/QATdx_adv.py:49](). It maintains a queue of active TDX connections and uses a `ThreadPoolExecutor` to parallelize requests.

*   **Thread Management**: Defaults to 2 threads but can be scaled [QUANTAXIS/QAFetch/QATdx_adv.py:50]().
*   **Health Checks**: Periodically tests IP speed and rotates connections [QUANTAXIS/QAFetch/QATdx_adv.py:78-94, 141-158]().
*   **Queue System**: Uses a `queue.Queue` (maxsize 200) to manage `TdxHq_API` instances [QUANTAXIS/QAFetch/QATdx_adv.py:53]().

Sources: [QUANTAXIS/QAFetch/QATdx_adv.py:49-71]()

---

# Page: Rust Implementation

# Rust Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [QUANTAXIS/QADataBridge/__init__.py](QUANTAXIS/QADataBridge/__init__.py)
- [QUANTAXIS/QADataBridge/arrow_converter.py](QUANTAXIS/QADataBridge/arrow_converter.py)
- [QUANTAXIS/QADataBridge/shared_memory.py](QUANTAXIS/QADataBridge/shared_memory.py)
- [QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md](QUANTAXIS/QARSBridge/QIFI_PROTOCOL.md)
- [QUANTAXIS/QARSBridge/__init__.py](QUANTAXIS/QARSBridge/__init__.py)
- [QUANTAXIS/QARSBridge/qars_account.py](QUANTAXIS/QARSBridge/qars_account.py)
- [QUANTAXIS/QARSBridge/qars_backtest.py](QUANTAXIS/QARSBridge/qars_backtest.py)
- [QUANTAXIS/__init__.py](QUANTAXIS/__init__.py)
- [README.md](README.md)
- [qapro-rs/Cargo.toml](qapro-rs/Cargo.toml)
- [qapro-rs/examples/backtest.rs](qapro-rs/examples/backtest.rs)
- [qapro-rs/examples/factorplayground.rs](qapro-rs/examples/factorplayground.rs)
- [qapro-rs/examples/qafactor.rs](qapro-rs/examples/qafactor.rs)
- [qapro-rs/readme.md](qapro-rs/readme.md)
- [qapro-rs/src/parsers/engine.rs](qapro-rs/src/parsers/engine.rs)
- [qapro-rs/src/parsers/mod.rs](qapro-rs/src/parsers/mod.rs)
- [qapro-rs/src/parsers/parser/func.rs](qapro-rs/src/parsers/parser/func.rs)
- [qapro-rs/src/qadatastruct/factorstruct.rs](qapro-rs/src/qadatastruct/factorstruct.rs)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



The Rust implementation of QUANTAXIS, known as **QAPRO-RS** or **QARS2**, provides a high-performance core designed to leverage Rust's speed, safety, and concurrency features. Starting with version 2.1.0, this core is integrated directly into the main QUANTAXIS framework via bridge layers, offering up to 100x performance improvements for account operations and 10x for backtesting [README.md:22-30]().

## Hybrid Architecture

QUANTAXIS uses a hybrid architecture where the high-level strategy logic remains in Python, while performance-critical components are offloaded to Rust. This is achieved through two primary bridge modules:

1.  **QARSBridge**: A Python wrapper for the Rust core (QARS2) using PyO3 bindings. It provides high-performance versions of `QARSAccount` and `QARSBacktest` [QUANTAXIS/QARSBridge/__init__.py:1-22]().
2.  **QADataBridge**: A zero-copy data transfer layer based on `QADataSwap`. It enables high-speed communication between Python, Rust, and C++ using Apache Arrow and Shared Memory [README.md:127-143]().

### Bridge Component Mapping

The following diagram maps the Python bridge entities to their underlying Rust implementations and communication protocols.

**Bridge Entity Mapping**
```mermaid
graph LR
    subgraph "Python Space (QUANTAXIS)"
        QA_Acc["QARSAccount (Python)"]
        QA_BT["QARSBacktest (Python)"]
        QA_DB["QADataBridge (Python)"]
    end

    subgraph "Rust Space (QAPRO-RS / QARS2)"
        R_Acc["QA_QIFIAccount (Rust Struct)"]
        R_BT["QARSBacktest (Rust Engine)"]
        R_DS["QADataStruct (Polars/Arrow)"]
    end

    subgraph "Communication Layer"
        PyO3["PyO3 Bindings"]
        DataSwap["QADataSwap (Shared Memory)"]
    end

    QA_Acc -- "Wraps via PyO3" --> R_Acc
    QA_BT -- "Wraps via PyO3" --> R_BT
    QA_DB -- "Zero-copy via Arrow" --> DataSwap
    DataSwap -- "Memory Mapping" --> R_DS
```
Sources: [QUANTAXIS/QARSBridge/__init__.py:35-43](), [QUANTAXIS/QARSBridge/qars_account.py:17-25](), [setup.py:159-169]()

## Core Rust Components

The Rust implementation is organized into several crates and modules that handle the heavy lifting of the framework.

### QARSBridge Integration
The `QARSBridge` module allows Python users to benefit from Rust performance with minimal code changes. It includes an automatic fallback mechanism: if the `qars3` Rust library is not detected, it reverts to standard Python implementations [QUANTAXIS/QARSBridge/__init__.py:35-55]().

*   **QARSAccount**: A Rust-implemented account system that is 100% compatible with the QIFI protocol. It reduces account creation time from 50ms to 0.5ms [QUANTAXIS/QARSBridge/qars_account.py:1-13]().
*   **QARSBacktest**: A Rust-accelerated backtesting engine that significantly reduces memory overhead and execution time [README.md:106-110]().

### Rust Crate Structure
The `qapro-rs` implementation relies on a modern stack including `Polars` for dataframes, `Actix` for asynchronous runtimes, and `Serde` for serialization [qapro-rs/Cargo.toml:14-55]().

| Module | Responsibility | Code Reference |
| :--- | :--- | :--- |
| `qaconnector` | High-speed data retrieval from ClickHouse/MongoDB | [qapro-rs/src/qaconnector/clickhouse/ckclient.rs:45-445]() |
| `qadatastruct` | Polars-based data structures (StockDay, StockAdj) | [qapro-rs/src/qadatastruct/stockday.rs:1-207]() |
| `qaaccount` | Core account logic, position management, and QIFI sync | [qapro-rs/src/qaaccount/account.rs:1-100]() |
| `qafactor` | Factor calculation and backtesting logic | [qapro-rs/src/qafactor/factorbacktest.rs:1-447]() |
| `parsers` | PQL (QUANTAXIS Query Language) and expression evaluation | [qapro-rs/src/parsers/mod.rs:1-10]() |

Sources: [qapro-rs/Cargo.toml:86-141](), [qapro-rs/readme.md:1-20]()

## Data and Factor Analysis

The Rust implementation leverages the `Polars` library for extremely fast data manipulation. This is particularly evident in factor analysis where stock data and factor data are joined and ranked [qapro-rs/examples/factorplayground.rs:55-81]().

### High-Performance Data Pipeline
The following diagram illustrates the high-performance data flow using the Rust core.

**Rust Data Flow (Code Space)**
```mermaid
flowchart TD
    subgraph "Persistence"
        CK["ClickHouse (QACKClient)"]
        PQ["Parquet (Local Cache)"]
    end

    subgraph "Rust Processing (qapro-rs)"
        DS["QADataStruct_StockDay"]
        FCT["QADataStruct_Factor"]
        Lazy["Polars LazyFrame (pct_change, groupby)"]
    end

    subgraph "Execution"
        ACC["QA_Account (Rust)"]
    end

    CK -- "async fetch" --> DS
    PQ -- "new_from_parquet" --> DS
    DS -- "JoinType::Inner" --> Lazy
    FCT -- "factor data" --> Lazy
    Lazy -- "collect()" --> ACC
    ACC -- "settle()" --> ACC
```
Sources: [qapro-rs/examples/factorplayground.rs:25-70](), [qapro-rs/examples/backtest.rs:27-60]()

## Sub-pages

### [Rust Data Connectors](#8.1)
Covers the technical details of the ClickHouse (`ckclient.rs`) and MongoDB (`mongoclient.rs`) connectors, the Arrow-based `QADataBridge` for zero-copy transfers, and the internal `QADataStruct` types in Rust.
For details, see [Rust Data Connectors](#8.1).

### [Factor Analysis in Rust](#8.2)
Covers the `qafactor` module, the WebSocket-based `qahandlers` API, the PQL query language parser, and the high-performance backtesting engine logic exposed through `QARSBridge`.
For details, see [Factor Analysis in Rust](#8.2).

## Performance Summary

| Operation | Python (Standard) | Rust (QARS2) | Improvement |
| :--- | :--- | :--- | :--- |
| Account Creation | 50 ms | 0.5 ms | 100x |
| Order Processing | 5 ms | 0.05 ms | 100x |
| 10-Year Day Backtest | 30 s | 3 s | 10x |
| Memory Usage | High | -90% | 10x |

Sources: [README.md:22-30](), [QUANTAXIS/QARSBridge/qars_account.py:4-9]()

---

# Page: Rust Data Connectors

# Rust Data Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/qa-rust-base/Dockerfile](docker/qa-rust-base/Dockerfile)
- [qapro-rs/Cargo.lock](qapro-rs/Cargo.lock)
- [qapro-rs/example.toml](qapro-rs/example.toml)
- [qapro-rs/examples/getdata.rs](qapro-rs/examples/getdata.rs)
- [qapro-rs/examples/getdataadv.rs](qapro-rs/examples/getdataadv.rs)
- [qapro-rs/examples/makeqfq.rs](qapro-rs/examples/makeqfq.rs)
- [qapro-rs/src/main.rs](qapro-rs/src/main.rs)
- [qapro-rs/src/qaconnector/clickhouse/ckclient.rs](qapro-rs/src/qaconnector/clickhouse/ckclient.rs)
- [qapro-rs/src/qaconnector/mod.rs](qapro-rs/src/qaconnector/mod.rs)
- [qapro-rs/src/qaconnector/mongo/mongoclient.rs](qapro-rs/src/qaconnector/mongo/mongoclient.rs)
- [qapro-rs/src/qadata/arrowbase.rs](qapro-rs/src/qadata/arrowbase.rs)
- [qapro-rs/src/qadata/mod.rs](qapro-rs/src/qadata/mod.rs)
- [qapro-rs/src/qadata/resample.rs](qapro-rs/src/qadata/resample.rs)
- [qapro-rs/src/qadatastruct/futureday.rs](qapro-rs/src/qadatastruct/futureday.rs)
- [qapro-rs/src/qadatastruct/futuremin.rs](qapro-rs/src/qadatastruct/futuremin.rs)
- [qapro-rs/src/qadatastruct/mod.rs](qapro-rs/src/qadatastruct/mod.rs)
- [qapro-rs/src/qadatastruct/stockadj.rs](qapro-rs/src/qadatastruct/stockadj.rs)
- [qapro-rs/src/qadatastruct/stockblock.rs](qapro-rs/src/qadatastruct/stockblock.rs)
- [qapro-rs/src/qadatastruct/stockday.rs](qapro-rs/src/qadatastruct/stockday.rs)
- [qapro-rs/src/qadatastruct/stockl1snapshot.rs](qapro-rs/src/qadatastruct/stockl1snapshot.rs)
- [qapro-rs/src/qadatastruct/stockl2snapshot.rs](qapro-rs/src/qadatastruct/stockl2snapshot.rs)
- [qapro-rs/src/qadatastruct/stockmin.rs](qapro-rs/src/qadatastruct/stockmin.rs)
- [qapro-rs/src/qaenv/localenv.rs](qapro-rs/src/qaenv/localenv.rs)
- [qapro-rs/src/qaprotocol/mifi/mod.rs](qapro-rs/src/qaprotocol/mifi/mod.rs)
- [qapro-rs/src/qaprotocol/mifi/qafastkline.rs](qapro-rs/src/qaprotocol/mifi/qafastkline.rs)
- [qapro-rs/src/qapubsub/instruct_mq.rs](qapro-rs/src/qapubsub/instruct_mq.rs)
- [qapro-rs/src/qautil/tradedate.rs](qapro-rs/src/qautil/tradedate.rs)

</details>



The Rust Data Connectors module provides high-performance interfaces for retrieving, processing, and caching financial data in the QUANTAXIS Rust implementation (QAPRO-RS). It facilitates efficient access to market data from ClickHouse and MongoDB, utilizing Polars for memory-efficient data manipulation and Arrow-compatible storage.

## Architecture Overview

The data connector system is built around the `DataConnector` trait, providing a unified interface for various storage backends.

### Component Relationship Diagram

```mermaid
flowchart TD
    subgraph "Data Connectors [qaconnector]"
        QACKClient["QACKClient (ClickHouse)"]
        QAMongoClient["QAMongoClient (MongoDB)"]
        DataConnector["DataConnector Trait"]
    end
    
    subgraph "Data Structures [qadatastruct]"
        StockDay["QADataStruct_StockDay"]
        StockMin["QADataStruct_StockMin"]
        FutureDay["QADataStruct_FutureDay"]
        StockAdj["QADataStruct_StockAdj"]
    end
    
    subgraph "Persistence"
        CK_DB[("ClickHouse DB")]
        MG_DB[("MongoDB")]
        Parquet[(".parquet Files")]
    end

    QACKClient --|> DataConnector
    QAMongoClient --|> DataConnector
    
    CK_DB <--> QACKClient
    MG_DB <--> QAMongoClient
    
    QACKClient -->|instantiates| StockDay
    QACKClient -->|instantiates| StockAdj
    
    StockDay -->|save_cache| Parquet
    Parquet -->|new_from_parquet| StockDay
```

Sources:
- [qapro-rs/src/qaconnector/clickhouse/ckclient.rs:45-63]()
- [qapro-rs/src/qadatastruct/mod.rs:1-12]()
- [qapro-rs/src/qadatastruct/stockday.rs:14-16]()

## ClickHouse Client (ckclient.rs)

The `QACKClient` is the primary high-speed data retrieval engine. It uses the `clickhouse-rs` pool to manage connections and executes asynchronous queries to fetch market bars, adjustment factors, and stock lists.

### DataConnector Implementation
The `DataConnector` trait defines the standard methods for data access:
- `get_stocklist`: Retrieves active symbols from `quantaxis.stock_cn_codelist` [qapro-rs/src/qaconnector/clickhouse/ckclient.rs:106-120]().
- `get_stock`: Fetches raw `QAColumnBar` data for specific codes and date ranges [qapro-rs/src/qaconnector/clickhouse/ckclient.rs:160-238]().
- `get_stock_adv`: Returns a high-level `QADataStruct_StockDay` container [qapro-rs/src/qaconnector/clickhouse/ckclient.rs:73-79]().
- `get_stock_adj`: Retrieves price adjustment factors (split/dividend info) [qapro-rs/src/qaconnector/clickhouse/ckclient.rs:89-94]().

### Internal Data Flow (Code Entity Space)

```mermaid
sequenceDiagram
    participant App as "main.rs / Examples"
    participant CKC as "QACKClient"
    participant Pool as "clickhouse_rs::Pool"
    participant DS as "QADataStruct_StockDay"

    App->>CKC: init()
    CKC->>Pool: new(CONFIG.clickhouse.uri)
    App->>CKC: get_stock_adv(codelist, start, end, freq)
    CKC->>Pool: get_handle()
    CKC->>CKC: format SQL (SELECT * FROM quantaxis.stock_cn_...)
    CKC->>Pool: query().fetch_all()
    CKC->>DS: new_from_vec(date, code, open, high, low, close, ...)
    DS-->>App: QADataStruct_StockDay { data: DataFrame }
```

Sources:
- [qapro-rs/src/qaconnector/clickhouse/ckclient.rs:55-60]()
- [qapro-rs/src/qaconnector/clickhouse/ckclient.rs:170-173]()
- [qapro-rs/src/qadatastruct/stockday.rs:49-61]()

## QADataStruct Types in Rust

The `qadatastruct` module provides specialized containers that wrap Polars `DataFrame` objects. These structures ensure type safety and provide financial-specific methods.

| Structure | File | Key Fields/Methods |
| :--- | :--- | :--- |
| `QADataStruct_StockDay` | `stockday.rs` | Daily K-line data; `query_code()`, `save_cache()` |
| `QADataStruct_StockMin` | `stockmin.rs` | Intraday (1min/5min) K-line data |
| `QADataStruct_FutureDay` | `futureday.rs` | Commodity/Financial futures daily data |
| `QADataStruct_StockAdj` | `stockadj.rs` | `date`, `order_book_id`, `adj` (Float32) |
| `QADataStruct_StockList` | `stocklist.rs` | Metadata for symbols (listed_date, symbol) |
| `QADataStruct_StockL1Snapshot` | `stockl1snapshot.rs` | Level 1 Real-time snapshots |

Sources:
- [qapro-rs/src/qadatastruct/mod.rs:1-12]()
- [qapro-rs/src/qadatastruct/stockday.rs:14-16]()
- [qapro-rs/src/qadatastruct/stockadj.rs:16-19]()
- [qapro-rs/src/qadatastruct/stocklist.rs:152-157]()

## Data Caching and Arrow Integration

QUANTAXIS Rust leverages the Apache Arrow ecosystem via Polars for zero-copy data handling and efficient persistence.

### Parquet Storage
The `QADataStruct_StockDay` and `QADataStruct_StockAdj` implementations include native Parquet support for local caching. This reduces the load on ClickHouse for repetitive backtesting tasks.
- `save_cache()`: Writes the internal DataFrame to a Parquet file defined in `CONFIG.DataPath.cache` [qapro-rs/src/qadatastruct/stockday.rs:127-132]().
- `new_from_parquet(path)`: Reconstructs the data structure from a Parquet file [qapro-rs/src/qadatastruct/stockday.rs:98-102]().

### Shared Memory and QADataBridge
While `arrowbase.rs` provides the foundation for Arrow-based operations, the `QADataBridge` (implemented in the broader QAPRO ecosystem) enables zero-copy transfer between Python and Rust. In Rust, this is facilitated by Polars' ability to consume Arrow memory buffers directly.

Sources:
- [qapro-rs/src/qadata/arrowbase.rs:1-2]()
- [qapro-rs/src/qadatastruct/stockday.rs:1-4]()
- [qapro-rs/src/qaenv/localenv.rs:221-225]()

## Configuration and Environment

The `qaenv::localenv` module manages the connection strings and file paths used by the connectors.

- **`CONFIG` Singleton**: A `lazy_static` instance that loads settings from a TOML file [qapro-rs/src/qaenv/localenv.rs:243-245]().
- **`ClickhouseConfig`**: Contains the `uri` for ClickHouse TCP connections [qapro-rs/src/qaenv/localenv.rs:130-132]().
- **`DataPath`**: Defines `cache`, `cachestart`, and `cacheend` for the local Parquet storage [qapro-rs/src/qaenv/localenv.rs:221-225]().

Sources:
- [qapro-rs/src/qaenv/localenv.rs:42-58]()
- [qapro-rs/example.toml:45-46]()
- [qapro-rs/example.toml:55-61]()

## Resampling and Transformation

Data retrieved via connectors often requires frequency conversion or price adjustment.

- **Resampling**: The `qadata/resample.rs` module provides logic for converting high-frequency data (e.g., 1min) to lower frequencies (e.g., 5min, 15min, Day) using Polars' aggregation capabilities.
- **Price Adjustment (QFQ)**: The `makeqfq.rs` example demonstrates applying `QADataStruct_StockAdj` to `QADataStruct_StockDay` by performing an inner join on `date` and `order_book_id`, followed by multiplying OHLC columns by the `adj` factor [qapro-rs/examples/makeqfq.rs:42-70]().

Sources:
- [qapro-rs/src/qadata/resample.rs:1-2]()
- [qapro-rs/examples/makeqfq.rs:16-25]()

---

# Page: Factor Analysis in Rust

# Factor Analysis in Rust

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [qapro-rs/Cargo.toml](qapro-rs/Cargo.toml)
- [qapro-rs/database.yaml](qapro-rs/database.yaml)
- [qapro-rs/examples/api.rs](qapro-rs/examples/api.rs)
- [qapro-rs/examples/backtest.rs](qapro-rs/examples/backtest.rs)
- [qapro-rs/examples/factorlib.rs](qapro-rs/examples/factorlib.rs)
- [qapro-rs/examples/factorplayground.rs](qapro-rs/examples/factorplayground.rs)
- [qapro-rs/examples/qafactor.rs](qapro-rs/examples/qafactor.rs)
- [qapro-rs/examples/wsserver.rs](qapro-rs/examples/wsserver.rs)
- [qapro-rs/rustfmt.toml](qapro-rs/rustfmt.toml)
- [qapro-rs/src/lib.rs](qapro-rs/src/lib.rs)
- [qapro-rs/src/parsers/lang.rs](qapro-rs/src/parsers/lang.rs)
- [qapro-rs/src/parsers/models.rs](qapro-rs/src/parsers/models.rs)
- [qapro-rs/src/parsers/parser/clauses.rs](qapro-rs/src/parsers/parser/clauses.rs)
- [qapro-rs/src/parsers/parser/elements.rs](qapro-rs/src/parsers/parser/elements.rs)
- [qapro-rs/src/parsers/parser/expressions.rs](qapro-rs/src/parsers/parser/expressions.rs)
- [qapro-rs/src/parsers/parser/func.rs](qapro-rs/src/parsers/parser/func.rs)
- [qapro-rs/src/parsers/parser/math.rs](qapro-rs/src/parsers/parser/math.rs)
- [qapro-rs/src/parsers/parser/select_statement.rs](qapro-rs/src/parsers/parser/select_statement.rs)
- [qapro-rs/src/parsers/planner/eval.rs](qapro-rs/src/parsers/planner/eval.rs)
- [qapro-rs/src/parsers/planner/filter.rs](qapro-rs/src/parsers/planner/filter.rs)
- [qapro-rs/src/parsers/planner/project.rs](qapro-rs/src/parsers/planner/project.rs)
- [qapro-rs/src/parsers/sql/env.rs](qapro-rs/src/parsers/sql/env.rs)
- [qapro-rs/src/parsers/sql/expr.rs](qapro-rs/src/parsers/sql/expr.rs)
- [qapro-rs/src/parsers/sql/field.rs](qapro-rs/src/parsers/sql/field.rs)
- [qapro-rs/src/parsers/sql/selector.rs](qapro-rs/src/parsers/sql/selector.rs)
- [qapro-rs/src/parsers/sql/sql.rs](qapro-rs/src/parsers/sql/sql.rs)
- [qapro-rs/src/parsers/value/mod.rs](qapro-rs/src/parsers/value/mod.rs)
- [qapro-rs/src/parsers/value/pql_value.rs](qapro-rs/src/parsers/value/pql_value.rs)
- [qapro-rs/src/parsers/value/table.rs](qapro-rs/src/parsers/value/table.rs)
- [qapro-rs/src/qaaccount/position.rs](qapro-rs/src/qaaccount/position.rs)
- [qapro-rs/src/qadatastruct/factorstruct.rs](qapro-rs/src/qadatastruct/factorstruct.rs)
- [qapro-rs/src/qafactor/factorbacktest.rs](qapro-rs/src/qafactor/factorbacktest.rs)
- [qapro-rs/src/qafactor/mod.rs](qapro-rs/src/qafactor/mod.rs)
- [qapro-rs/src/qafuncs/qafactor/hzfactor.rs](qapro-rs/src/qafuncs/qafactor/hzfactor.rs)
- [qapro-rs/src/qahandlers/factorhandler.rs](qapro-rs/src/qahandlers/factorhandler.rs)
- [qapro-rs/src/qahandlers/mod.rs](qapro-rs/src/qahandlers/mod.rs)
- [qapro-rs/src/qahandlers/realtime.rs](qapro-rs/src/qahandlers/realtime.rs)
- [qapro-rs/src/qahandlers/state.rs](qapro-rs/src/qahandlers/state.rs)
- [qapro-rs/src/qahandlers/subunsub.rs](qapro-rs/src/qahandlers/subunsub.rs)
- [qapro-rs/src/qahandlers/websocket.rs](qapro-rs/src/qahandlers/websocket.rs)
- [qapro-rs/src/qahandlers/wshandle.rs](qapro-rs/src/qahandlers/wshandle.rs)
- [qapro-rs/src/qapraser.rs](qapro-rs/src/qapraser.rs)
- [qapro-rs/src/qaruntime/monitor.rs](qapro-rs/src/qaruntime/monitor.rs)
- [qapro-rs/src/qaruntime/qacontext.rs](qapro-rs/src/qaruntime/qacontext.rs)

</details>



This page documents the factor-based analysis and backtesting capabilities in the Rust implementation of QUANTAXIS (QAPRO-RS). Factor analysis is a quantitative approach used to identify security characteristics that can explain market returns. The Rust implementation provides high-performance factor analysis tools that leverage Polars for DataFrame operations, ClickHouse for data storage, and the Actix actor framework for real-time factor distribution.

## Overview of Factor Analysis in QAPRO-RS

QAPRO-RS implements factor analysis through a combination of data structures, database connectors, and computational engines. The system allows users to:

1. Load factor data from ClickHouse database.
2. Combine factors with historical price data using high-performance joins.
3. Perform sorting, grouping, and ranking based on factors using Polars.
4. Backtest trading strategies using factors via the `QA_Account` position management system.
5. Stream real-time factors through WebSocket handlers.

```mermaid
flowchart TD
    subgraph "Data Sources"
        CK["ClickHouse (ckclient.rs)"]
        Cache["Local Parquet Cache"]
    end
    
    subgraph "Data Structures"
        Factor["QADataStruct_Factor"]
        StockDay["QADataStruct_StockDay"]
    end
    
    subgraph "Analysis & Processing"
        Join["Join (factorplayground.rs)"]
        Rank["Rank/Sort (Polars Lazy)"]
        PQL["PQL Query Parser"]
    end
    
    subgraph "Execution & Monitoring"
        Account["QA_Account (account.rs)"]
        Runtime["QARuntime Monitor"]
        WS["WebSocket (qahandlers)"]
    end
    
    CK --> Factor
    Cache --> StockDay
    Factor --> Join
    StockDay --> Join
    Join --> Rank
    Rank --> Account
    Account --> Runtime
    Factor --> WS
```

Sources: [qapro-rs/examples/factorplayground.rs:1-167](), [qapro-rs/src/lib.rs:18-22](), [qapro-rs/src/qaruntime/monitor.rs:1-10]()

## Factor Data Structure and Management

The core data structure for working with factors is `QADataStruct_Factor`. In the Rust implementation, this is designed to be compatible with the Polars DataFrame ecosystem, enabling SIMD-accelerated calculations.

### Factor Management in Code
The system associates factor processing with specific code entities:

| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| **Factor Handler** | `FactorHandler` | [qapro-rs/src/qahandlers/factorhandler.rs:1-10]() |
| **Factor Struct** | `QADataStruct_Factor` | [qapro-rs/src/qadatastruct/factorstruct.rs:1-39]() |
| **Factor Backtest** | `factorbacktest.rs` | [qapro-rs/src/qafactor/factorbacktest.rs:1-50]() |
| **Position Management** | `QA_Position` | [qapro-rs/src/qaaccount/position.rs:1-20]() |

Sources: [qapro-rs/src/lib.rs:18-22](), [qapro-rs/src/qaaccount/account.rs:11-11]()

## Real-time Factor API (qahandlers)

QAPRO-RS includes a WebSocket-based API server (`qahandlers`) built on Actix-Web to stream factors and handle subscriptions.

### WebSocket Data Flow
The `websocket_router` handles incoming connections and upgrades them to `WebsocketHandler` actors. These actors communicate with a central `Realtime` actor to manage subscriptions to factor "rooms".

```mermaid
sequenceDiagram
    participant Client as "WS Client"
    participant Router as "websocket_router"
    participant Handler as "WebsocketHandler (Actor)"
    participant RT as "Realtime (Actor)"
    participant FactorH as "FactorHandler"

    Client->>Router: GET /ws/
    Router->>Handler: start()
    Handler->>RT: Connect { id, addr }
    Client->>Handler: {"topic": "realtime_sub", "room": "factor_alpha_001"}
    Handler->>RT: Join { id, room, RoomType::Factor }
    FactorH->>RT: RoomMessage { msg, room }
    RT->>Handler: WSMessage(msg)
    Handler->>Client: Text(msg)
```

Sources: [qapro-rs/src/qahandlers/websocket.rs:21-34](), [qapro-rs/src/qahandlers/realtime.rs:169-195](), [qapro-rs/src/qahandlers/websocket.rs:109-119]()

## PQL: The Parser Query Language

The Rust implementation introduces a query language and expression evaluator for factors. It utilizes the `evalexpr` and `nom` crates to parse and execute factor logic dynamically.

- **Keywords**: Defined using `define_keywords!` macro, including `SELECT`, `AVG`, and `ABS` [qapro-rs/src/qapraser.rs:40-43]().
- **Context Evaluation**: Uses `context_map!` to provide mathematical functions like `avg` and variables to the evaluator [qapro-rs/src/qapraser.rs:59-81]().
- **Multi-format Support**: The `Lang` struct supports parsing factor definitions from JSON, TOML, YAML, and XML [qapro-rs/src/parsers/lang.rs:28-35]().

Sources: [qapro-rs/src/qapraser.rs:7-37](), [qapro-rs/src/parsers/lang.rs:55-65]()

## Factor Playground and Backtesting

The `factorplayground.rs` example demonstrates the full lifecycle of a factor analysis task in Rust, from data ingestion to account settlement.

### High-Performance Join and Rank
The implementation uses Polars' `join` and `lazy` API to process full-market data efficiently:

1. **Data Ingestion**: Loads stock data from Parquet and factor data from ClickHouse [qapro-rs/examples/factorplayground.rs:33-53]().
2. **Inner Join**: Merges price and factor data on `date` and `order_book_id` [qapro-rs/examples/factorplayground.rs:56-65]().
3. **Lazy Ranking**: Groups by date, sorts by factor value, and selects the top 40 securities [qapro-rs/examples/factorplayground.rs:75-81]().
4. **Percentage Change**: Computes returns using `.pct_change(1)` within a lazy execution graph [qapro-rs/examples/factorplayground.rs:95-105]().

### Account Execution
The `QA_Account` manage positions during the backtest:
- **Settlement**: `acc.settle()` is called on every date change to update historical volumes and PnL [qapro-rs/examples/factorplayground.rs:144-144]().
- **Position Check**: `acc.get_position(code)` retrieves current holdings [qapro-rs/examples/factorplayground.rs:147-147]().
- **Order Execution**: `acc.buy()` and `acc.sell()` execute trades against the backtest data [qapro-rs/examples/factorplayground.rs:151-154]().

Sources: [qapro-rs/examples/factorplayground.rs:137-166](), [qapro-rs/src/qaaccount/account.rs:11-11]()

## Runtime and Context (qaruntime)

The factor analysis is monitored by the `qaruntime` module, which maintains the execution context and monitors system health.

- **QAContext**: Holds the state of the factor engine, including current date and configuration [qapro-rs/src/qaruntime/qacontext.rs:1-10]().
- **Monitor**: Tracks performance metrics of factor calculations and backtest progress [qapro-rs/src/qaruntime/monitor.rs:1-10]().

Sources: [qapro-rs/src/lib.rs:9-9]()

## Summary of Key Components

| Component | Role | Source File |
| :--- | :--- | :--- |
| `qafactor` | Core factor logic and backtesting | [qapro-rs/src/qafactor/mod.rs]() |
| `qahandlers` | WebSocket and HTTP API endpoints | [qapro-rs/src/qahandlers/mod.rs]() |
| `parsers/PQL` | Query language for factor expressions | [qapro-rs/src/qapraser.rs]() |
| `qaaccount` | Position and account management | [qapro-rs/src/qaaccount/account.rs]() |
| `qadatastruct` | Factor and Stock data structures | [qapro-rs/src/qadatastruct/factorstruct.rs]() |

Sources: [qapro-rs/src/lib.rs:1-23]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [QUANTAXIS/QACmd/__init__.py](QUANTAXIS/QACmd/__init__.py)
- [QUANTAXIS/QAData/QADataStruct.py](QUANTAXIS/QAData/QADataStruct.py)
- [QUANTAXIS/QAData/__init__.py](QUANTAXIS/QAData/__init__.py)
- [QUANTAXIS/QAData/base_datastruct.py](QUANTAXIS/QAData/base_datastruct.py)
- [QUANTAXIS/QAData/data_fq.py](QUANTAXIS/QAData/data_fq.py)
- [QUANTAXIS/QAData/data_resample.py](QUANTAXIS/QAData/data_resample.py)
- [QUANTAXIS/QAFactor/__init__.py](QUANTAXIS/QAFactor/__init__.py)
- [QUANTAXIS/QAFactor/featurebacktest.py](QUANTAXIS/QAFactor/featurebacktest.py)
- [QUANTAXIS/QAFetch/Fetcher.py](QUANTAXIS/QAFetch/Fetcher.py)
- [QUANTAXIS/QAFetch/QAQuery.py](QUANTAXIS/QAFetch/QAQuery.py)
- [QUANTAXIS/QAFetch/QAQuery_Advance.py](QUANTAXIS/QAFetch/QAQuery_Advance.py)
- [QUANTAXIS/QAFetch/QATdx.py](QUANTAXIS/QAFetch/QATdx.py)
- [QUANTAXIS/QAMarket/QAOrder.py](QUANTAXIS/QAMarket/QAOrder.py)
- [QUANTAXIS/QAMarket/QAPosition.py](QUANTAXIS/QAMarket/QAPosition.py)
- [QUANTAXIS/QAMarket/__init__.py](QUANTAXIS/QAMarket/__init__.py)
- [QUANTAXIS/QASU/main.py](QUANTAXIS/QASU/main.py)
- [QUANTAXIS/QASU/save_tdx.py](QUANTAXIS/QASU/save_tdx.py)
- [QUANTAXIS/QAUtil/QABar.py](QUANTAXIS/QAUtil/QABar.py)
- [QUANTAXIS/QAUtil/QACfg.py](QUANTAXIS/QAUtil/QACfg.py)
- [QUANTAXIS/QAUtil/QACode.py](QUANTAXIS/QAUtil/QACode.py)
- [QUANTAXIS/QAUtil/QACsv.py](QUANTAXIS/QAUtil/QACsv.py)
- [QUANTAXIS/QAUtil/QADate.py](QUANTAXIS/QAUtil/QADate.py)
- [QUANTAXIS/QAUtil/QADate_trade.py](QUANTAXIS/QAUtil/QADate_trade.py)
- [QUANTAXIS/QAUtil/QAParameter.py](QUANTAXIS/QAUtil/QAParameter.py)
- [QUANTAXIS/QAUtil/__init__.py](QUANTAXIS/QAUtil/__init__.py)
- [QUANTAXIS/QIFI/QifiAccount.py](QUANTAXIS/QIFI/QifiAccount.py)
- [QUANTAXIS/QIFI/QifiManager.py](QUANTAXIS/QIFI/QifiManager.py)
- [QUANTAXIS/__init__.py](QUANTAXIS/__init__.py)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides definitions and technical implementation details for core terms, abbreviations, and domain-specific concepts within the QUANTAXIS framework.

## Core System Architecture

### QARS (QUANTAXIS Rust System)
The high-performance core implemented in Rust. Version 2.1 introduces `QARS2` which provides a significant performance leap (up to 100x) for account operations and backtesting [README.md:16-29](). It is integrated into the Python environment via `qars3` (PyO3 bindings) [QUANTAXIS/__init__.py:38-44]().

### QIFI (QUANTAXIS Interactive Financial Interface)
A unified protocol for account communication and data exchange. It ensures 100% consistency across Python, Rust, and C++ implementations [README.md:183-194]().
*   **Code Entity**: `QifiAccount` [QUANTAXIS/QIFI/QifiAccount.py:1-10]().
*   **Bridge**: `QARSAccount` in the bridge layer automatically utilizes the Rust implementation if available, falling back to Python otherwise [QUANTAXIS/QARSBridge/qars_account.py:1-20]().

### QADataBridge
A zero-copy data transfer layer powered by `qadataswap`. It facilitates high-speed communication between Python and Rust/C++ processes using Apache Arrow and Shared Memory [README.md:127-142]().
*   **Key Function**: `convert_pandas_to_polars` [README.md:146-150]().
*   **Shared Memory**: `SharedMemoryWriter` and `SharedMemoryReader` [README.md:153-162]().

### Natural Language to Code Entity Map: Framework Core
The following diagram maps high-level framework concepts to their specific class and module implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["High Performance Core"]
        B["Unified Account Protocol"]
        C["Zero-Copy Data Layer"]
        D["Market Simulation"]
    end

    subgraph "Code Entity Space"
        A --> "qars3 (Rust Core)"
        B --> "QifiAccount (QIFI/QifiAccount.py)"
        C --> "QADataBridge (QADataBridge/)"
        D --> "QAMarket (QAMarket/)"
    end

    "qars3 (Rust Core)" --- "QARSAccount (QARSBridge/qars_account.py)"
    "QADataBridge (QADataBridge/)" --- "qadataswap (External Crate)"
```
Sources: [QUANTAXIS/__init__.py:38-52](), [README.md:98-142](), [setup.py:98-99]()

---

## Data Domain Concepts

### QADataStruct
The fundamental multi-security data container in QUANTAXIS. It wraps `pandas.DataFrame` objects to provide financial-specific methods like resampling and price adjustment [QUANTAXIS/QAData/QADataStruct.py:114-127]().

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **BFQ** | Base Fully Qualified (No Adjustment). The raw price data. | [QUANTAXIS/QAData/QADataStruct.py:120]() |
| **QFQ** | Quick Forward Quantity (Forward Adjustment). Adjusted for splits/dividends relative to current price. | [QUANTAXIS/QAData/QADataStruct.py:145-177]() |
| **HFQ** | History Forward Quantity (Backward Adjustment). Adjusted relative to IPO price. | [QUANTAXIS/QAData/QADataStruct.py:194-205]() |
| **XDXR** | Ex-Dividend Ex-Rights. Data used to calculate adjustment factors. | [QUANTAXIS/QAData/QADataStruct.py:50]() |

### Data Resampling
The process of converting high-frequency data (e.g., 1min) to lower-frequency data (e.g., 5min, Daily).
*   **Logic**: Handled by `QA_data_min_resample` and `QA_data_day_resample` [QUANTAXIS/QAData/data_resample.py:1-50]().
*   **Types**: Supports Stock, Future, and Cryptocurrency [QUANTAXIS/QAData/QADataStruct.py:51-58]().

### Best IP Selection
A mechanism in `QATdx` that pings multiple TongDaxin (TDX) servers to find the lowest latency connection for data fetching [QUANTAXIS/QAFetch/QATdx.py:108-160]().

---

## Trading and Position Management

### Position State Variables
The `QA_Position` class tracks granular details for both Stock (T+1) and Futures (T+0) markets [QUANTAXIS/QAMarket/QAPosition.py:17-67]().

*   **volume_long_today**: Quantity of long positions opened today [QUANTAXIS/QAMarket/QAPosition.py:25]().
*   **volume_long_his**: Quantity of long positions carried over from previous days [QUANTAXIS/QAMarket/QAPosition.py:26]().
*   **frozen**: Quantity locked due to pending sell orders or margin requirements [QUANTAXIS/QAMarket/QAPosition.py:30-33]().
*   **position_cost**: The cost based on mark-to-market (逐日盯市) settlement prices [QUANTAXIS/QAMarket/QAPosition.py:45-46]().

### Order Lifecycle
Orders transition through several states defined in `QAParameter`:
1.  **NEW**: Created but not yet sent.
2.  **QUEUED**: Sent to broker/exchange and waiting in the order book.
3.  **SUCCESS_PART / SUCCESS_ALL**: Partially or fully filled.
4.  **CANCEL_PART / CANCEL_ALL**: Cancelled by user or system.
*   **Source**: [QUANTAXIS/QAUtil/QAParameter.py:10-12](), [QUANTAXIS/QAMarket/QAOrder.py:1-20]().

### Natural Language to Code Entity Map: Data & Trading
This diagram shows how data flows from external sources into the internal position management system.

```mermaid
graph LR
    subgraph "External Sources"
        TDX["TDX (TongDaxin)"]
        Mongo["MongoDB Collections"]
    end

    subgraph "Data Transformation"
        Fetcher["QA_fetch_stock_day (QAFetch/QAQuery.py)"]
        DS["QA_DataStruct_Stock_day (QAData/QADataStruct.py)"]
    end

    subgraph "Trading Logic"
        POS["QA_Position (QAMarket/QAPosition.py)"]
        PRESET["MARKET_PRESET (QAMarket/market_preset.py)"]
    end

    TDX --> Fetcher
    Fetcher --> DS
    DS --> POS
    PRESET -.->|"Tick Size/Margin"| POS
```
Sources: [QUANTAXIS/QAFetch/QAQuery.py:55-135](), [QUANTAXIS/QAData/QADataStruct.py:114-142](), [QUANTAXIS/QAMarket/QAPosition.py:122-150]()

---

## Infrastructure and Utilities

### QAEngine
An asynchronous event-driven engine used for task scheduling and market data distribution [QUANTAXIS/__init__.py:107-117]().
*   **QA_Event**: The base message object [QUANTAXIS/QAEngine/__init__.py:113]().
*   **QA_Worker**: The consumer that processes events [QUANTAXIS/QAEngine/__init__.py:116]().

### QAPubSub
A messaging subsystem based on RabbitMQ for 1-N and N-N message distribution, primarily used for real-time order flows and distributed computing [README.md:222-228]().

### MARKET_PRESET
A configuration system providing metadata for financial instruments, including:
*   **unit_table**: Contract multiplier (e.g., 10 for Gold futures) [QUANTAXIS/QAMarket/QAPosition.py:133]().
*   **price_tick**: Minimum price fluctuation [QUANTAXIS/QAMarket/QAPosition.py:134]().
*   **commission_coeff**: Fee rates for trading [QUANTAXIS/QAMarket/QAPosition.py:138-141]().

Sources:
- [QUANTAXIS/__init__.py:38-117]()
- [README.md:16-246]()
- [QUANTAXIS/QAData/QADataStruct.py:114-213]()
- [QUANTAXIS/QAFetch/QATdx.py:108-160]()
- [QUANTAXIS/QAMarket/QAPosition.py:17-192]()
- [QUANTAXIS/QAUtil/QAParameter.py:1-12]()