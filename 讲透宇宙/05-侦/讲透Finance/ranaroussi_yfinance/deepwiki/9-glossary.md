<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/yfinance · page 9 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.rst](CHANGELOG.rst)
- [doc/source/reference/yfinance.functions.rst](doc/source/reference/yfinance.functions.rst)
- [doc/source/reference/yfinance.screener.rst](doc/source/reference/yfinance.screener.rst)
- [meta.yaml](meta.yaml)
- [tests/test_screener.py](tests/test_screener.py)
- [tests/test_ticker.py](tests/test_ticker.py)
- [yfinance/base.py](yfinance/base.py)
- [yfinance/const.py](yfinance/const.py)
- [yfinance/data.py](yfinance/data.py)
- [yfinance/exceptions.py](yfinance/exceptions.py)
- [yfinance/scrapers/analysis.py](yfinance/scrapers/analysis.py)
- [yfinance/scrapers/history.py](yfinance/scrapers/history.py)
- [yfinance/scrapers/holders.py](yfinance/scrapers/holders.py)
- [yfinance/screener/__init__.py](yfinance/screener/__init__.py)
- [yfinance/screener/query.py](yfinance/screener/query.py)
- [yfinance/screener/screener.py](yfinance/screener/screener.py)
- [yfinance/utils.py](yfinance/utils.py)
- [yfinance/version.py](yfinance/version.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and architectural patterns used throughout the `yfinance` library. It is intended for onboarding engineers to bridge the gap between financial domain language and the internal implementation details.

## Core Architectural Terms

### TickerBase
The foundational class for all ticker-related operations. It acts as a "hub" that initializes specialized scraper objects and manages shared state like the ticker symbol and session.
*   **Implementation**: It uses a lazy-loading strategy for the `PriceHistory` scraper to avoid unnecessary overhead if only metadata is requested [yfinance/base.py:115-136]().
*   **Key Logic**: Handles ticker symbol normalization, including MIC (Market Identifier Code) to Yahoo suffix conversion [yfinance/base.py:68-81]().
*   **Sources**: [yfinance/base.py:54-126]()

### YfData (The Data Singleton)
A singleton class responsible for all HTTP communication with Yahoo Finance. It centralizes cookie management, "crumb" authentication, and request memoization.
*   **Role**: Ensures that all threads share the same session and authentication state to minimize rate-limiting [yfinance/data.py:75-80]().
*   **Cookie Strategies**: Supports `basic` and `csrf` strategies to bypass Yahoo's bot detection [yfinance/data.py:85-88]().
*   **Browser Impersonation**: Uses `curl_cffi` to mimic browser TLS fingerprints, which is critical for maintaining access to Yahoo's endpoints [yfinance/data.py:153-171]().
*   **Sources**: [yfinance/data.py:75-185]()

### Scraper Delegation Pattern
Instead of `Ticker` containing all logic, it delegates specific data domains (History, Fundamentals, Analysis, etc.) to dedicated classes.
*   **Entities**: `PriceHistory`, `Analysis`, `Holders`, `Quote`, `Fundamentals`.
*   **Initialization**: These are instantiated within `TickerBase.__init__` [yfinance/base.py:115-120]().
*   **Sources**: [yfinance/base.py:39-44](), [yfinance/base.py:115-120]()

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Crumb** | A temporary authentication token required by Yahoo's `query1/query2` APIs. | [yfinance/data.py:82]() |
| **MIC** | Market Identifier Code. Used to resolve symbols across different global exchanges (e.g., 'XPAR' for Paris). | [yfinance/base.py:60-75]() |
| **OHLCV** | Open, High, Low, Close, Volume. The standard format for historical price data. | [yfinance/scrapers/history.py:32-36]() |
| **TTM** | Trailing Twelve Months. Refers to financial data calculated over the most recent 12-month period. | [yfinance/const.py:232]() |
| **100x Error** | A specific data corruption in Yahoo Finance where prices are occasionally reported 100x larger/smaller due to currency unit mixups. | [yfinance/scrapers/history.py:68-71]() |
| **Prepost** | Pre-market and Post-market trading sessions data. | [yfinance/scrapers/history.py:60-62]() |

## System Data Flow Diagrams

### Data Retrieval & Authentication Flow
The following diagram illustrates how a request for data moves from a `Ticker` object through the `YfData` singleton to the network, including the authentication layer and the use of the `cache_get` method.

**Title: Ticker to Network Data Flow**
```mermaid
graph TD
    User["User Code"] -- "Ticker.history()" --> TBase["TickerBase (base.py)"]
    TBase -- "_lazy_load_price_history()" --> PHist["PriceHistory (scrapers/history.py)"]
    PHist -- "YfData.cache_get(url)" --> YD["YfData Singleton (data.py)"]
    
    subgraph "Authentication & Session Layer"
        YD -- "check" --> Cookie["Cookie Cache (cache.py)"]
        YD -- "if missing" --> Crumb["_get_cookie_and_crumb()"]
        YD -- "apply" --> Proxy["YfConfig.network.proxy"]
    end
    
    YD -- "curl_cffi / requests" --> Yahoo["Yahoo Finance API"]
    Yahoo -- "JSON Response" --> YD
    YD -- "lru_cache_freezeargs" --> PHist
    PHist -- "Repair Logic" --> TBase
    TBase -- "pd.DataFrame" --> User
```
**Sources**: [yfinance/base.py:128-136](), [yfinance/data.py:75-90](), [yfinance/data.py:121-128](), [yfinance/scrapers/history.py:17-42]()

### Fundamentals Data Scraper Structure
The `Fundamentals` class uses a template-based system to map Yahoo's internal keys to human-readable titles.

**Title: Fundamentals Scraper Entity Map**
```mermaid
graph LR
    subgraph "Scraper Logic"
        F["Fundamentals (scrapers/fundamentals.py)"]
        F -- "fetches" --> API["/v10/finance/quoteSummary"]
    end

    subgraph "Internal Constants (const.py)"
        K["fundamentals_keys"]
    end

    subgraph "Data Structures"
        IS["income_stmt"]
        BS["balance_sheet"]
        CF["cashflow"]
    end

    F -- "Uses keys from" --> K
    F -- "Generates" --> IS
    F -- "Generates" --> BS
    F -- "Generates" --> CF
```
**Sources**: [yfinance/base.py:119](), [yfinance/const.py:9-100](), [yfinance/scrapers/fundamentals.py:1-50]()

## Exception Hierarchy
The codebase uses a custom exception hierarchy to handle financial data specific errors.

*   **`YFException`**: Base class for all library exceptions [yfinance/utils.py:43]().
*   **`YFDataException`**: General errors related to data format or parsing [yfinance/exceptions.py:17]().
*   **`YFRateLimitError`**: Specifically for HTTP 429 responses or crumb fetch failures [yfinance/exceptions.py:17](), [yfinance/base.py:184]().
*   **`YFTzMissingError`**: Raised when a ticker's timezone cannot be resolved, which is fatal for historical data alignment [yfinance/scrapers/history.py:15](), [yfinance/scrapers/history.py:108]().
*   **`YFInvalidPeriodError`**: Raised when an invalid time period is requested in `history()` [yfinance/scrapers/history.py:15]().

**Sources**: [yfinance/exceptions.py:1-20](), [yfinance/scrapers/history.py:15-115]()

## Internal Constants and Logging
*   **`_QUERY1_URL_`**: `https://query1.finance.yahoo.com` - Primary endpoint for crumb-based API calls [yfinance/const.py:1]().
*   **`_BASE_URL_`**: `https://query2.finance.yahoo.com` - Secondary/Alternative endpoint [yfinance/const.py:2]().
*   **`IndentLoggerAdapter`**: A custom logging adapter that adds visual indentation to debug logs based on function call depth [yfinance/utils.py:87-94]().
*   **`log_indent_decorator`**: A decorator used throughout the codebase to wrap functions and manage the indentation level of logs [yfinance/utils.py:116-128]().

**Sources**: [yfinance/const.py:1-3](), [yfinance/utils.py:87-128]()