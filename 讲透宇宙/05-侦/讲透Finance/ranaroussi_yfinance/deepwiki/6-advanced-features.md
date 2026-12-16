<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/yfinance · page 6 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_ticker.py](tests/test_ticker.py)
- [yfinance/cache.py](yfinance/cache.py)
- [yfinance/exceptions.py](yfinance/exceptions.py)
- [yfinance/scrapers/history.py](yfinance/scrapers/history.py)

</details>



This document covers yfinance's advanced functionality including data repair, caching systems, and error handling capabilities. These features enhance data quality, performance, and reliability when working with Yahoo Finance data.

## Overview of Advanced Features

yfinance implements several sophisticated systems beyond basic data retrieval:

### Advanced Features Architecture

```mermaid
graph TB
    subgraph "Data Quality System"
        A["PriceHistory.history(repair=True)"]
        B["_fix_unit_mixups()"]
        C["_fix_bad_stock_splits()"]
        D["_fix_zeroes()"]
        E["_fix_bad_div_adjust()"]
    end
    
    subgraph "Caching Infrastructure"
        F["_TzCacheManager"]
        G["_CookieCacheManager"] 
        I["SQLite Databases (tkr-tz.db, cookies.db)"]
    end
    
    subgraph "Error Handling"
        J["YFException"]
        K["YFDataException"]
        L["YFTickerMissingError"]
        M["YFTzMissingError"]
    end
    
    subgraph "Performance & Logic"
        N["Concurrent Downloads"]
        O["Data Reconstruction Engine"]
        P["YfConfig Configuration"]
    end
    
    A --> B
    A --> C  
    A --> D
    A --> E
    
    F --> I
    G --> I
    
    style I fill:#f9f9f9
```

**Core Advanced Features:**

1. **Price Repair System**: Automatic detection and correction of data anomalies (100x errors, bad splits, dividend double-counting) via `PriceHistory` class methods. For details, see [Price Repair System](#6.1).
2. **Multi-Cache Architecture**: Persistent SQLite-backed caching for timezones and cookies managed by `yfinance/cache.py`. For details, see [Caching and Performance](#6.2).
3. **Data Reconstruction**: Missing data recovery using finer-grained intervals (e.g., fetching 1m data to fix gaps in 1h history).
4. **Exception System**: Comprehensive error handling with specialized exception types like `YFRateLimitError` and `YFTzMissingError`. For details, see [Exception Handling and Debugging](#6.3).
5. **Serialization**: Protocol buffer support for live data updates and binary WebSocket message decoding. For details, see [Protocol Buffers and Data Serialization](#6.4).

Sources: [yfinance/scrapers/history.py:32-83](), [yfinance/cache.py:11-106](), [yfinance/exceptions.py:1-54]()

## Persistent Caching System

yfinance implements a multi-tier caching system using SQLite databases to store frequently accessed metadata and session information. This reduces API latency and prevents redundant requests.

### Cache Architecture

```mermaid
graph TB
    subgraph "Cache Managers"
        A["_TzCacheManager"]
        B["_CookieCacheManager"]
    end
    
    subgraph "Database Managers"
        D["_TzDBManager"]
        E["_CookieDBManager"]
    end
    
    subgraph "SQLite Databases"
        G["tkr-tz.db"]
        H["cookies.db"]
    end
    
    subgraph "Peewee Models"
        J["_TZ_KV"]
        K["_CookieSchema"]
    end
    
    A --> D
    B --> E
    
    D --> G
    E --> H
    
    J --> G
    K --> H
    
    subgraph "Directory Management"
        M["platformdirs.user_cache_dir()"]
        N["py-yfinance/"]
    end
    
    M --> N
    N --> G
    N --> H
```

### Cache Types and Functions

| Cache Type | Manager Class | Database | Purpose |
|------------|---------------|----------|---------|
| Timezone | `_TzCacheManager` | `tkr-tz.db` | Store ticker-to-timezone mappings to avoid repeated lookups [yfinance/cache.py:37-50]() |
| Cookie | `_CookieCacheManager` | `cookies.db` | Persist authentication cookies and crumbs for browser impersonation [yfinance/cache.py:232-245]() |

**Cache Lifecycle Management:**
- **Storage**: Uses `peewee.SqliteDatabase` with WAL (Write-Ahead Logging) mode for thread-safe concurrency [yfinance/cache.py:85-88]().
- **Location**: Defaults to a `py-yfinance` folder in the user's platform-specific cache directory [yfinance/cache.py:54]().
- **Configuration**: Users can redirect the cache using `set_tz_cache_location()` which triggers `_TzDBManager.set_location()` [yfinance/cache.py:95-103]().

For details, see [Caching and Performance](#6.2).

## Data Repair Capabilities

The `PriceHistory` class implements comprehensive data repair through the `repair=True` parameter in the `history()` method [yfinance/scrapers/history.py:68-71](). This is essential because Yahoo Finance data often contains unit mixups or adjustment errors.

### Price Repair Workflow

```mermaid
flowchart TD
    A["PriceHistory.history(repair=True)"] --> B["_fix_unit_mixups()"]
    A --> C["_fix_bad_stock_splits()"]  
    A --> D["_fix_zeroes()"]
    A --> E["_fix_bad_div_adjust()"]
    
    B --> F["Detect 100x currency errors (GBp vs GBP)"]
    C --> G["Fix missing split adjustments in OHLC"]
    D --> H["Reconstruction Engine"]
    E --> I["Correct dividend double-counting"]
    
    H --> J["Fetch finer interval data"]
    H --> K["Aggregate to target interval"]
    
    F --> L["Cleaned DataFrame"]
    G --> L
    I --> L
    K --> L
```

**Repair Pipeline Features:**
- **Unit Mixups**: Corrects "100x errors" where prices are reported in subunits (e.g., pence vs pounds) or currency switches occur mid-history.
- **Zero Handling**: Detects missing data points and attempts to fill them using a reconstruction engine that fetches granular data [yfinance/scrapers/history.py:32-34]().
- **Multi-day Logic**: For multi-day intervals like `1wk` or `1mo`, yfinance fetches `1d` data, repairs it, and then resamples to ensure accuracy [yfinance/scrapers/history.py:98-124]().

For details, see [Price Repair System](#6.1).

## Exception System and Debugging

yfinance uses a specialized exception hierarchy and a global configuration object (`YfConfig`) to manage errors and logging.

### Exception Hierarchy

| Exception Class | Description |
|-----------------|-------------|
| `YFException` | Base class for all library-specific exceptions [yfinance/exceptions.py:1-3]() |
| `YFRateLimitError` | Raised when Yahoo Finance returns a 429 "Too Many Requests" status [yfinance/exceptions.py:51-54]() |
| `YFTzMissingError` | Raised when a ticker's timezone cannot be determined, often indicating a delisted symbol [yfinance/exceptions.py:22-25]() |
| `YFPricesMissingError` | Raised when the API returns no historical data for the requested range [yfinance/exceptions.py:27-34]() |
| `YFInvalidPeriodError`| Raised when an unsupported period (e.g. "2wks") is requested [yfinance/exceptions.py:42-49]() |

### Global Configuration and Logging
The library uses `YfConfig` to manage global behavior [yfinance/config.py:21-58]().

- **Error Suppression**: By default, `yf.config.debug.hide_exceptions` is `True`, causing the library to log errors via `utils.get_yf_logger()` instead of crashing [yfinance/scrapers/history.py:111-114]().
- **Debugging**: `enable_debug_mode()` can be used to set `hide_exceptions` to `False` and increase logger verbosity.
- **Hierarchical Logging**: Uses an `IndentLoggerAdapter` to provide visual hierarchy in debug logs for nested operations.

For details, see [Exception Handling and Debugging](#6.3).

## Data Serialization

For high-performance tasks and real-time updates, yfinance utilizes Protocol Buffers (protobuf).

- **Schema**: The `pricing.proto` file defines the structure of market data updates.
- **Implementation**: The compiled `pricing_pb2.py` module parses binary messages received from Yahoo's WebSocket service [yfinance/scrapers/history.py:1-10]().
- **Live Streaming**: Used by the `AsyncWebSocket` and `Ticker.live()` systems to decode binary pricing data into Python objects efficiently.

For details, see [Protocol Buffers and Data Serialization](#6.4).

Sources: [yfinance/scrapers/history.py:32-124](), [yfinance/exceptions.py:1-54](), [yfinance/cache.py:11-106](), [yfinance/config.py:4-58]()

---

