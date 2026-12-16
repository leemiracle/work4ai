<!-- source: DeepWiki mcp.deepwiki.com · repo Micro-sheep/efinance · page 2 Core Components · fetched 2026-11-12 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efinance/common/__init__.py](efinance/common/__init__.py)
- [efinance/common/config.py](efinance/common/config.py)
- [efinance/common/getter.py](efinance/common/getter.py)
- [efinance/utils/__init__.py](efinance/utils/__init__.py)

</details>



The Core Components of efinance provide the foundational infrastructure that powers all asset-specific modules (stock, fund, bond, futures). This page documents the shared components that handle data retrieval, processing, and configuration across the library. For asset-specific functionality, see the respective module documentation: [Stock Module](#3), [Fund Module](#4), [Bond Module](#5), and [Futures Module](#6).

## Core Component Architecture

The following diagram illustrates the relationships between the core components and how they support the asset-specific modules:

```mermaid
flowchart TB
    subgraph "Asset-Specific Modules"
        Stock["stock module"]
        Fund["fund module"]
        Bond["bond module"]
        Futures["futures module"]
    end

    subgraph "Core Components"
        CommonGetter["common.getter
        - get_quote_history()
        - get_realtime_quotes_by_fs()
        - get_latest_quote()
        - get_deal_detail()"]

        Utils["utils
        - to_numeric
        - get_quote_id()
        - search_quote()
        - rename_dataframe_and_series()"]

        Config["common.config
        - MarketType enum
        - MARKET_NUMBER_DICT
        - EASTMONEY_*_FIELDS mappings"]

        Session["shared.session
        - HTTP request handling
        - Connection pooling"]
    end

    Stock --> CommonGetter
    Fund --> CommonGetter
    Bond --> CommonGetter
    Futures --> CommonGetter

    CommonGetter --> Utils
    CommonGetter --> Config
    CommonGetter --> Session

    Utils --> Config
    Utils --> Session
```

Sources: [efinance/common/getter.py:1-601](), [efinance/common/config.py:1-184](), [efinance/utils/__init__.py:1-413]()

## Data Flow Through Core Components

This diagram shows how data flows through the core components, from initial request to processed DataFrame:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant GetterFunc as "common.getter Function"
    participant Utils as "utils Functions"
    participant Session as "shared.session"
    participant Eastmoney as "Eastmoney API"

    Client->>GetterFunc: Call function (e.g., get_quote_history())
    GetterFunc->>Utils: get_quote_id(code)
    Utils->>Utils: search_quote(code)
    Utils-->>GetterFunc: quote_id
    GetterFunc->>Session: HTTP request
    Session->>Eastmoney: API call with params
    Eastmoney-->>Session: JSON response
    Session-->>GetterFunc: JSON data
    GetterFunc->>GetterFunc: Extract data using jsonpath
    GetterFunc->>GetterFunc: Convert to DataFrame
    GetterFunc->>Utils: Apply to_numeric decorator
    Utils->>GetterFunc: Processed DataFrame
    GetterFunc-->>Client: Return clean DataFrame
```

Sources: [efinance/common/getter.py:109-169](), [efinance/common/getter.py:223-313](), [efinance/utils/__init__.py:20-73]()

## Common Data Retrieval Functions

The core data retrieval functionality is implemented in the `common.getter` module. These functions are used by the asset-specific modules to fetch various types of financial data.

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `get_quote_history()` | Retrieves historical K-line data for stocks, ETFs, and bonds | `codes`, `beg`, `end`, `klt`, `fqt`, etc. | DataFrame or Dict of DataFrames |
| `get_realtime_quotes_by_fs()` | Gets real-time quotes based on FS filter string | `fs` | DataFrame |
| `get_latest_quote()` | Gets the latest market quotes for securities | `quote_id_list` | DataFrame |
| `get_deal_detail()` | Retrieves transaction details | `quote_id`, `max_count` | DataFrame |
| `get_history_bill()` | Gets historical fund flow data | `code` | DataFrame |
| `get_today_bill()` | Gets intraday minute-level fund flow data | `code` | DataFrame |

The most versatile function is `get_quote_history()`, which can retrieve historical price data with different time intervals and adjust for stock splits:

```mermaid
flowchart LR
    Start["get_quote_history()"]
    CheckType["Check codes type"]
    Single["get_quote_history_single()"]
    Multi["get_quote_history_multi()"]
    ResultSingle["DataFrame"]
    ResultMulti["Dict[code, DataFrame]"]

    Start --> CheckType
    CheckType -->|"codes is str"| Single
    CheckType -->|"codes is List[str]"| Multi
    Single --> ResultSingle
    Multi --> ResultMulti
```

Sources: [efinance/common/getter.py:223-313](), [efinance/common/getter.py:26-106](), [efinance/common/getter.py:489-546]()

## Utility Functions

The `utils` module contains critical functions that support data processing and ID resolution across the library.

### Quote ID Resolution System

A key function is `get_quote_id()`, which converts standard security codes to Eastmoney's proprietary quote IDs needed for API calls:

```mermaid
flowchart TB
    Start["get_quote_id(stock_code)"]
    Search["search_quote(stock_code)"]
    SearchLocal["search_quote_locally()"]
    SearchRemote["Remote API search"]
    Cache["Save to cache"]
    Return["Return quote_id"]

    Start --> Search
    Search -->|"use_local=True"| SearchLocal
    SearchLocal -->|"Cache hit"| Return
    SearchLocal -->|"Cache miss"| SearchRemote
    Search -->|"use_local=False"| SearchRemote
    SearchRemote --> Cache
    Cache --> Return
```

Sources: [efinance/utils/__init__.py:98-138](), [efinance/utils/__init__.py:140-206](), [efinance/utils/__init__.py:209-251]()

### Data Processing Decorators

The `utils` module provides several important decorators that standardize data processing across the library:

1. `to_numeric`: Automatically converts string values to appropriate numeric types in DataFrames
2. `rename_dataframe_and_series`: Renames columns in DataFrames
3. `process_dataframe_and_series`: Applies functions to specific columns

These decorators ensure consistent data processing throughout the codebase and simplify the implementation of data retrieval functions.

Sources: [efinance/utils/__init__.py:20-73](), [efinance/utils/__init__.py:276-315](), [efinance/utils/__init__.py:318-352]()

## Configuration System

The configuration system in `common.config` provides standardized settings used throughout the library.

### Market Type Enumeration

The `MarketType` enum defines the supported market types:

```python
class MarketType(enum.Enum):
    A_stock = "AStock"          # A股
    A_stock_index = "Index"     # A股指数
    B_stock = "BStock"          # B股
    index = "Index"             # 沪深京指数
    STAR_market = "23"          # 科创板
    CSI_free_float = "24"       # 中证系列指数
    NEEQ = "NEEQ"               # 京A，新三板
    BK = "BK"                   # 板块
    Hongkong = "HK"             # 港股
    US_stock = "UsStock"        # 美股
    London_stock = "LSE"        # 英股
    London_stock_IOB = "LSEIOB" # 伦敦交易所国际挂盘册
    universal_index = "UniversalIndex" # 国外指数
    SIX_Swiss = "SIX"           # SIX瑞士股市
```

Sources: [efinance/common/config.py:7-25]()

### Field Mappings

The configuration includes multiple field mapping dictionaries that define the correspondence between API response fields and human-readable column names:

| Configuration Constant | Purpose |
|------------------------|---------|
| `EASTMONEY_KLINE_FIELDS` | Maps API fields to readable column names for K-line data |
| `EASTMONEY_QUOTE_FIELDS` | Maps API fields to readable column names for quote data |
| `EASTMONEY_HISTORY_BILL_FIELDS` | Maps API fields for historical fund flow data |
| `EASTMONEY_BASE_INFO_FIELDS` | Maps API fields for security base information |

Sources: [efinance/common/config.py:99-183]()

### Market and Filter Configurations

The configuration system defines two critical dictionaries that control market filtering:

1. `MARKET_NUMBER_DICT`: Maps market codes to readable market names
2. `FS_DICT`: Provides filter strings for querying different market segments

These configurations allow fine-grained control over which securities are retrieved by the data functions.

Sources: [efinance/common/config.py:36-97]()

## Data Processing Pipeline

The core components implement a consistent data processing pipeline that transforms raw API responses into clean, usable DataFrames:

```mermaid
flowchart LR
    API["Eastmoney API"]
    JSON["JSON Response"]
    Extract["jsonpath Extraction"]
    DataFrame["Raw DataFrame"]
    TypeConversion["to_numeric Conversion"]
    ColumnRename["Column Renaming"]
    Clean["Clean DataFrame"]

    API --> JSON
    JSON --> Extract
    Extract --> DataFrame
    DataFrame --> TypeConversion
    TypeConversion --> ColumnRename
    ColumnRename --> Clean
```

Key aspects of this pipeline include:

1. **JSON Extraction**: Most functions use `jsonpath` to extract data from nested JSON responses
2. **Numeric Conversion**: The `to_numeric` decorator automatically converts string data to appropriate numeric types
3. **Column Renaming**: API field codes are mapped to readable column names using the configuration dictionaries
4. **Result Consistency**: All functions return pandas DataFrames with consistent column naming

This standardized pipeline ensures that clients receive clean, usable data regardless of which data retrieval function they call.

Sources: [efinance/common/getter.py:109-169](), [efinance/utils/__init__.py:20-73](), [efinance/common/config.py:99-183]()

## Concurrency and Performance Features

The core components include several features to optimize performance when retrieving data:

1. **Multitasking**: The `get_quote_history_multi()` function uses the `multitasking` library to fetch data for multiple securities concurrently
2. **ThreadPoolExecutor**: Some functions like `get_realtime_quotes_by_fs()` use `ThreadPoolExecutor` for parallel processing
3. **Retry Mechanism**: Critical functions are decorated with `@retry` to automatically handle transient errors
4. **Caching**: Quote IDs and search results are cached to reduce redundant API calls

These features ensure that efinance can efficiently retrieve large volumes of financial data with minimal latency.

Sources: [efinance/common/getter.py:171-220](), [efinance/common/getter.py:77-78](), [efinance/utils/__init__.py:209-251]()

---

