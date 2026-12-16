<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/yfinance · page 3 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yfinance/__init__.py](yfinance/__init__.py)
- [yfinance/base.py](yfinance/base.py)
- [yfinance/data.py](yfinance/data.py)
- [yfinance/scrapers/analysis.py](yfinance/scrapers/analysis.py)
- [yfinance/scrapers/holders.py](yfinance/scrapers/holders.py)
- [yfinance/screener/screener.py](yfinance/screener/screener.py)
- [yfinance/utils.py](yfinance/utils.py)

</details>



The core architecture of yfinance defines the fundamental structure and components that power the library's ability to fetch, process, and provide financial data from Yahoo Finance. This page explains the key architectural components, design patterns, and data flows that form the foundation of the library.

For specific details about individual components, see [TickerBase Class](#3.1) and [YfData System](#3.2). For user-facing classes, see [User Interface Components](#4).

## System Overview

yfinance follows a layered architecture that separates concerns between data retrieval, data processing, and user interfaces. The design employs several patterns including the Singleton Pattern, Lazy Loading, and Proxy Pattern to optimize performance and reliability.

**Overall System Architecture**

```mermaid
graph TB
    subgraph "User-Facing APIs"
        A["Ticker - Single Stock"]
        B["Tickers/download - Multiple Stocks"]
        C["Market - Market Data"]
        D["Search/Lookup - Discovery"]
        E["WebSocket - Live Data"]
        F["Screener - Filtering"]
    end
    
    subgraph "Core Data Layer"
        G["TickerBase - Base Functionality"]
        H["YfData - HTTP Client & Caching"]
    end
    
    subgraph "Specialized Scrapers"
        I["PriceHistory - Historical Data"]
        J["Quote/FastInfo - Current Data"]
        K["Fundamentals - Financial Statements"]
        L["Holders - Ownership Data"]
        M["Analysis - Analyst Data"]
        N["FundsData - ETF/Mutual Fund Data"]
    end
    
    subgraph "Infrastructure"
        O["Cache System - TZ/Cookie/ISIN"]
        P["Utils - Price Repair, Timezone"]
        Q["Exception Handling"]
    end
    
    A --> G
    B --> G
    C --> H
    D --> H
    E --> H
    F --> H
    
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
    G --> N
    
    H --> O
    H --> P
    H --> Q
```

Sources: [yfinance/base.py:54-126](), [yfinance/data.py:75-115](), [yfinance/__init__.py:23-40]()

## Core Components

### TickerBase Class

The `TickerBase` class serves as the foundation for accessing and manipulating ticker data. It acts as a central hub that coordinates between the various specialized data scrapers.

**TickerBase Core Structure**

```mermaid
classDiagram
    class TickerBase {
        +ticker: str
        +session: Session
        -_tz: str
        -_data: YfData
        -_price_history: PriceHistory
        -_quote: Quote
        -_analysis: Analysis
        -_holders: Holders
        -_fundamentals: Fundamentals
        -_funds_data: FundsData
        -_fast_info: FastInfo
        +history()
        +_lazy_load_price_history()
        +_get_ticker_tz()
        +_fetch_ticker_tz()
    }

    class PriceHistory {
        -_data: YfData
        -ticker: str
        -tz: str
        +history()
    }

    class Quote {
        -_data: YfData
        -_symbol: str
        +info
    }

    class FastInfo {
        -_tkr: TickerBase
    }

    TickerBase --> PriceHistory: "lazy creates"
    TickerBase --> Quote: "creates"
    TickerBase --> Analysis: "creates"
    TickerBase --> Holders: "creates"
    TickerBase --> Fundamentals: "creates"
    TickerBase --> FastInfo: "lazy creates"
```

Key characteristics of `TickerBase`:

1. **Lazy Loading**: Most data retrieval components (`_price_history`, `_fast_info`) are initialized as `None` [yfinance/base.py:115-122]() and only loaded when needed via methods like `_lazy_load_price_history()` [yfinance/base.py:133-136]().
2. **ISIN Support**: Handles International Securities Identification Numbers (ISIN) with automatic conversion to ticker symbols using the ISIN cache and `utils.get_ticker_by_isin()` [yfinance/base.py:103-112]().
3. **Timezone Management**: Centralized timezone handling through `_get_ticker_tz()` with fallback strategies and caching [yfinance/base.py:138-169]().
4. **Delegation Pattern**: Rather than implementing all functionality directly, `TickerBase` delegates specific data retrieval tasks to specialized scraper classes like `PriceHistory` [yfinance/base.py:128-129]().

Sources: [yfinance/base.py:54-126](), [yfinance/base.py:133-170](), [yfinance/utils.py:196-222]()

### YfData System

The `YfData` class is a crucial component that centralizes all HTTP requests to Yahoo Finance. It implements the Singleton pattern to ensure that all parts of the application share the same session and cookie state.

**YfData Singleton Architecture**

```mermaid
flowchart TD
    subgraph "SingletonMeta"
        Lock["threading.Lock()"]
        Instances["_instances dict"]
    end

    subgraph "YfData Singleton"
        Init["__init__(session)"]
        CacheGet["cache_get()"]
        CookieBasic["_get_cookie_basic()"]
        CookieCSRF["_get_cookie_csrf()"]
        SetStrategy["_set_cookie_strategy()"]
    end

    subgraph "Request Processing"
        MakeRequest["_make_request()"]
        PrepareRequest["Add crumb & cookies"]
        SendRequest["HTTP Request via curl_cffi"]
        HandleResponse["Check status code"]
        CacheResult["LRU Cache with lru_cache_freezeargs"]
    end

    Client["Client Code"] --> CacheGet
    CacheGet --> MakeRequest
    MakeRequest --> PrepareRequest
    PrepareRequest --> CookieBasic
    PrepareRequest --> CookieCSRF
    PrepareRequest --> SendRequest
    SendRequest --> HandleResponse
    HandleResponse --> CacheResult
```

Key features of `YfData`:

1. **Singleton Pattern**: Uses `SingletonMeta` metaclass with thread-safe locks to ensure a single instance manages all HTTP requests [yfinance/data.py:55-73]().
2. **Dual Cookie Strategies**: Implements both 'basic' and 'csrf' cookie acquisition strategies with automatic toggling via `_set_cookie_strategy()` [yfinance/data.py:120-142]().
3. **Session Management**: Validates and sets the session, ensuring compatibility with `curl_cffi` or standard `requests` while explicitly rejecting `requests_cache` due to crumb rotation issues [yfinance/data.py:103-122]().
4. **LRU Caching**: Implements caching through `@lru_cache` with `lru_cache_freezeargs` decorator to handle mutable arguments like dicts and lists [yfinance/data.py:34-52]().
5. **Cookie Persistence**: Saves and loads cookies using `cache.get_cookie_cache()` for session persistence across runs [yfinance/data.py:153-190]().

Sources: [yfinance/data.py:55-142](), [yfinance/data.py:153-190](), [yfinance/data.py:34-52]()

### Scraper Components

The library uses specialized scraper modules to extract different types of financial data, mapping to specific Yahoo Finance API endpoints.

**Scraper Ecosystem and Data Mapping**

| Scraper | Purpose | Key Properties | API Endpoints |
|---------|---------|----------------|---------------|
| `PriceHistory` | Historical price data, dividends, splits | `history()` | Chart API (`/v8/finance/chart/`) [yfinance/base.py:179]() |
| `Quote` | Company information, recommendations | `info` | Quote Summary API (`/v10/finance/quoteSummary`) [yfinance/scrapers/holders.py:10]() |
| `Fundamentals` | Financial statements, earnings | `financials` | Fundamentals API (`/ws/fundamentals-timeseries/`) |
| `Holders` | Ownership and insider data | `major`, `institutional` | Quote Summary API modules [yfinance/scrapers/holders.py:64-69]() |
| `Analysis` | Analyst estimates and targets | `earnings_estimate` | Quote Summary API modules [yfinance/scrapers/analysis.py:180-187]() |

Each scraper follows a similar pattern:
1. **Dependency Injection**: Receives a `YfData` instance and ticker symbol during initialization [yfinance/base.py:116-119]().
2. **Lazy Property Loading**: Data is often fetched only when accessed via properties [yfinance/scrapers/holders.py:28-62]().
3. **Data Transformation**: Converts raw JSON responses into Pandas DataFrames [yfinance/scrapers/analysis.py:45-50]().

Sources: [yfinance/base.py:39-44](), [yfinance/base.py:116-119](), [yfinance/scrapers/holders.py:10-69](), [yfinance/scrapers/analysis.py:180-187]()

## Data Flow Architecture

The data flow in yfinance follows a consistent pattern from user request to data delivery, with extensive caching and lazy loading optimizations.

Key aspects of the data flow:

1. **Request Delegation**: User requests flow from `Ticker` → `TickerBase` → specialized scrapers [yfinance/base.py:128-129]().
2. **Centralized HTTP Handling**: All HTTP requests funnel through the `YfData` singleton [yfinance/base.py:100]().
3. **Error Propagation**: Exceptions like `YFRateLimitError` propagate up the chain to allow for proper error handling at the user level [yfinance/base.py:184-186]().
4. **Screener Execution**: The `screen()` function executes queries against the screener endpoint, supporting both predefined and custom queries [yfinance/screener/screener.py:64-72]().

Sources: [yfinance/base.py:128-129](), [yfinance/base.py:184-186](), [yfinance/screener/screener.py:64-72]()

## Design Patterns

yfinance employs several design patterns to create a robust, maintainable architecture:

### Singleton Pattern
The `YfData` class uses a `SingletonMeta` metaclass to ensure only one instance manages all HTTP requests to Yahoo Finance [yfinance/data.py:55-73]().

### Lazy Loading
Many components use lazy loading to defer resource-intensive operations until needed, such as `_price_history` and `_fast_info` [yfinance/base.py:115-122](), [yfinance/base.py:133-136]().

### Proxy Pattern
The `TickerBase` class acts as a hub, providing a simplified interface to the complex subsystems of data retrieval and processing [yfinance/base.py:128-129]().

### Strategy Pattern
The `YfData` class implements different cookie retrieval strategies ('basic' vs 'csrf') that can be swapped at runtime [yfinance/data.py:129-144]().

## Caching Architecture

yfinance employs a multi-level caching system:

1. **TZ Cache**: Persistent storage for ticker timezone data [yfinance/base.py:141-164]().
2. **Cookie Cache**: Persistent storage for authentication cookies via `cache.get_cookie_cache()` [yfinance/data.py:170-177]().
3. **ISIN Cache**: Persistent storage for ISIN-to-Ticker mappings [yfinance/base.py:105-112]().
4. **HTTP Response Cache**: In-memory LRU cache for API responses using `lru_cache_freezeargs` [yfinance/data.py:31-52]().

Sources: [yfinance/data.py:31-52](), [yfinance/base.py:105-112](), [yfinance/base.py:141-164]()

## Summary

The architecture of yfinance is designed around efficiency through caching and lazy loading, and reliability through fallback strategies. The layered design separates the user interface from the data retrieval mechanisms, allowing for a clean API while handling the complexities of interacting with Yahoo Finance's web services.

---

