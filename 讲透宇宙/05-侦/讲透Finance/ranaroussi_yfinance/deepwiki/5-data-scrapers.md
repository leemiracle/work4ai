<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/yfinance · page 5 Data Scrapers · fetched 2026-11-12 -->

# Data Scrapers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yfinance/base.py](yfinance/base.py)
- [yfinance/scrapers/fundamentals.py](yfinance/scrapers/fundamentals.py)
- [yfinance/scrapers/quote.py](yfinance/scrapers/quote.py)
- [yfinance/utils.py](yfinance/utils.py)

</details>



## Purpose and Scope

This document covers the specialized scraper classes in `yfinance` that fetch different types of financial data from Yahoo Finance APIs. These scrapers handle the complexities of data retrieval, parsing, and formatting for specific data categories such as historical prices, fundamentals, ownership information, and analyst estimates.

The scraper architecture follows a delegation pattern where the `TickerBase` class [yfinance/base.py:54-126]() initializes specialized objects to handle distinct data domains.

For information about the core data infrastructure that these scrapers depend on, see [YfData System](#3.2). For details about user-facing interfaces that utilize these scrapers, see [User Interface Components](#4).

## Scraper Architecture Overview

The `yfinance` scraper ecosystem consists of specialized classes that each handle a specific category of financial data. All scrapers depend on the `YfData` singleton [yfinance/data.py]() for HTTP requests, session management, and caching.

### Scraper Class Hierarchy

The following diagram maps the relationship between the central `TickerBase` hub, the `YfData` communication layer, and the specialized scraper entities.

Title: Scraper Delegation and Data Flow
```mermaid
graph TB
    subgraph "Core Infrastructure"
        YfData["YfData<br/>(yfinance/data.py)"]
    end
    
    subgraph "Specialized Scrapers"
        PriceHistory["PriceHistory<br/>(yfinance/scrapers/history.py)"]
        Fundamentals["Fundamentals<br/>(yfinance/scrapers/fundamentals.py)"]
        Holders["Holders<br/>(yfinance/scrapers/holders.py)"]
        Analysis["Analysis<br/>(yfinance/scrapers/analysis.py)"]
        Quote["Quote<br/>(yfinance/scrapers/quote.py)"]
        FastInfo["FastInfo<br/>(yfinance/scrapers/quote.py)"]
        FundsData["FundsData<br/>(yfinance/scrapers/funds.py)"]
    end
    
    YfData --> PriceHistory
    YfData --> Fundamentals
    YfData --> Holders
    YfData --> Analysis
    YfData --> Quote
    
    subgraph "Ticker Hub"
        TickerBase["TickerBase<br/>(yfinance/base.py)"]
    end

    TickerBase --> PriceHistory
    TickerBase --> Fundamentals
    TickerBase --> Holders
    TickerBase --> Analysis
    TickerBase --> Quote
    TickerBase --> FastInfo
    TickerBase --> FundsData
```

**Sources:** [yfinance/base.py:115-122](), [yfinance/scrapers/fundamentals.py:12-25](), [yfinance/scrapers/quote.py:27-31](), [yfinance/base.py:39-44]()

### Data Category to Scraper Mapping

| Data Category | Scraper Class | Primary Methods/Properties | Yahoo API Endpoint |
|---------------|---------------|-----------------|-------------------|
| Historical Prices | `PriceHistory` | `history()`, `get_dividends()`, `get_splits()` | `/v8/finance/chart/` |
| Financial Statements | `Fundamentals` | `financials.get_income_time_series()` | `/ws/fundamentals-timeseries/` |
| Ownership Data | `Holders` | `major`, `institutional`, `mutualfund` | `/v10/finance/quoteSummary` |
| Analyst Data | `Analysis` | `earnings_estimate`, `analyst_price_targets` | `/v10/finance/quoteSummary` |
| Market Snapshot | `Quote` | `info` | `/v10/finance/quoteSummary` |
| Fast Market Data | `FastInfo` | `last_price`, `market_cap`, `shares` | `/v8/finance/chart/` |

**Sources:** [yfinance/base.py:179](), [yfinance/scrapers/fundamentals.py:116-117](), [yfinance/scrapers/quote.py:24](), [yfinance/scrapers/quote.py:129-132]()

## Historical Price Data Scraper

The `PriceHistory` class manages OHLCV data, corporate actions, and data quality issues. It is lazy-loaded by `TickerBase` [yfinance/base.py:133-136]() when the `history()` method is first called. It targets the `v8/finance/chart` endpoint [yfinance/base.py:179]().

For a deep dive into the reconstruction engine and interval repair, see [Historical Price Data](#5.1).

**Sources:** [yfinance/base.py:128-136](), [yfinance/scrapers/history.py:34-45]()

## Quote and Fast Info System

The `Quote` class scrapes the `quoteSummary` endpoint to build the massive `info` dictionary. Because `quoteSummary` is often slow or restricted, the `FastInfo` class provides a subset of high-frequency data (like `last_price` and `market_cap`) by extracting it from the faster `chart` endpoint via `Ticker.history(period="1y")` [yfinance/scrapers/quote.py:131]().

For details on lazy-loading and module-based scraping, see [Quote and Fast Info System](#5.2).

**Sources:** [yfinance/scrapers/quote.py:27-87](), [yfinance/scrapers/quote.py:129-132]()

## Fundamentals and Financial Statements

The `Fundamentals` class handles the retrieval of balance sheets, income statements, and cash flow reports. It primarily uses the `fundamentals-timeseries` API [yfinance/scrapers/fundamentals.py:116-117](), which allows for fetching `yearly`, `quarterly`, and `trailing` twelve month (TTM) data [yfinance/scrapers/fundamentals.py:76]().

For details on template-based ordering and label formatting, see [Fundamentals and Financial Statements](#5.3).

### Financials Retrieval Flow

Title: Fundamentals Data Fetching Process
```mermaid
graph LR
    subgraph "Fundamentals Interface"
        F["Fundamentals Class<br/>(yfinance/scrapers/fundamentals.py)"]
        FS["Financials Class<br/>(yfinance/scrapers/fundamentals.py)"]
    end
    
    subgraph "Time Series API"
        URL["/ws/fundamentals-timeseries/v1/..."]
    end
    
    F --> FS
    FS -- "get_income_time_series()" --> URL
    FS -- "get_balance_sheet_time_series()" --> URL
    FS -- "get_cash_flow_time_series()" --> URL
```

**Sources:** [yfinance/scrapers/fundamentals.py:25-29](), [yfinance/scrapers/fundamentals.py:51-67](), [yfinance/scrapers/fundamentals.py:116-121]()

## Holders and Analysis Data

Ownership and Analyst data utilize specific modules of the `quoteSummary` endpoint [yfinance/const.py:118]().

- **`Holders`**: Parses institutional ownership, mutual fund holders, and insider transactions.
- **`Analysis`**: Parses analyst price targets, earnings estimates, and revenue growth forecasts.

For detailed documentation on these modules and their data structures, see [Holders and Analysis Data](#5.4).

**Sources:** [yfinance/base.py:116-117](), [yfinance/scrapers/quote.py:24]()

## Scraper Delegation Pattern

`TickerBase` acts as a delegation hub. It does not contain scraping logic itself but initializes the specialized scrapers and routes property access to them [yfinance/base.py:114-122]().

Title: Sequence of a Data Request via Scraper Delegation
```mermaid
sequenceDiagram
    participant T as TickerBase (yfinance/base.py)
    participant H as Holders (yfinance/scrapers/holders.py)
    participant D as YfData (yfinance/data.py)
    
    T->>H: Access .institutional
    H->>H: Check if cached
    alt No cached data
        H->>D: cache_get(url, params)
        D-->>H: JSON Response
        H->>H: _parse_methods()
    end
    H-->>T: pandas.DataFrame
```

**Sources:** [yfinance/base.py:116-119](), [yfinance/base.py:100]()

## Error Handling and Exceptions

Scrapers utilize a unified logging and exception system via `utils.get_yf_logger()` [yfinance/utils.py:177](). If a scraper fails to parse a specific module, it typically logs the error and returns an empty `DataFrame` or `None` rather than crashing, provided `YfConfig.debug.hide_exceptions` is enabled [yfinance/scrapers/fundamentals.py:91-95]().

**Sources:** [yfinance/scrapers/fundamentals.py:91-95](), [yfinance/base.py:188-191](), [yfinance/utils.py:116-129]()

---

