# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.rst](CHANGELOG.rst)
- [README.md](README.md)
- [meta.yaml](meta.yaml)
- [yfinance/__init__.py](yfinance/__init__.py)
- [yfinance/ticker.py](yfinance/ticker.py)
- [yfinance/version.py](yfinance/version.py)

</details>



This document provides an overview of the yfinance library, explaining its purpose, architecture, and main components. For detailed information about specific components, see [Core Architecture](#3), [User Interface Components](#4), and [Data Scrapers](#5).

## Purpose and Scope

yfinance is a Python library that provides programmatic access to Yahoo Finance's market data and financial information. It offers a comprehensive suite of tools for retrieving historical prices, real-time quotes, financial statements, analyst data, and market information for stocks, ETFs, mutual funds, and other financial instruments.

The library serves as an unofficial interface to Yahoo Finance's APIs and is designed for research, educational, and personal use. It handles the complexities of data retrieval, parsing, caching, and error handling while providing a clean, Pythonic interface for financial data analysis.

**Sources:** [README.md:1-85](), [meta.yaml:54-63]()

## System Architecture

The yfinance library follows a layered architecture with clear separation of concerns between user-facing APIs, core data management, specialized scrapers, and infrastructure components.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "User APIs"
        Ticker["Ticker (yfinance/ticker.py)"]
        Tickers["Tickers (yfinance/tickers.py)"]
        download["download() (yfinance/multi.py)"]
        Market["Market (yfinance/domain/market.py)"]
        Search["Search (yfinance/search.py)"]
        WebSocket["WebSocket/AsyncWebSocket (yfinance/live.py)"]
        Screener["screen() (yfinance/screener/screener.py)"]
        Lookup["Lookup (yfinance/lookup.py)"]
        Sector["Sector (yfinance/domain/sector.py)"]
        Industry["Industry (yfinance/domain/industry.py)"]
        Auth["Auth (yfinance/data.py)"]
        Calendars["Calendars (yfinance/calendars.py)"]
    end
    
    subgraph "Core Layer"
        TickerBase["TickerBase (yfinance/base.py)"]
        YfData["YfData (yfinance/data.py)"]
    end
    
    subgraph "Data Scrapers"
        PriceHistory["PriceHistory (yfinance/scrapers/history.py)"]
        Quote["Quote (yfinance/scrapers/quote.py)"]
        FastInfo["FastInfo (yfinance/scrapers/quote.py)"]
        Fundamentals["Fundamentals (yfinance/scrapers/fundamentals.py)"]
        Holders["Holders (yfinance/scrapers/holders.py)"]
        Analysis["Analysis (yfinance/scrapers/analysis.py)"]
        FundsData["FundsData (yfinance/scrapers/funds.py)"]
    end
    
    subgraph "Infrastructure"
        Cache["Cache System (yfinance/cache.py)"]
        Utils["Utils (yfinance/utils.py)"]
        Exceptions["Exceptions (yfinance/exceptions.py)"]
        Config["YfConfig (yfinance/config.py)"]
    end
    
    Ticker --> TickerBase
    Tickers --> TickerBase
    download --> YfData
    Market --> YfData
    Search --> YfData
    WebSocket --> YfData
    Screener --> YfData
    Lookup --> YfData
    Sector --> YfData
    Industry --> YfData
    Auth --> YfData
    Calendars --> YfData
    
    TickerBase --> YfData
    TickerBase --> PriceHistory
    TickerBase --> Quote
    TickerBase --> FastInfo
    TickerBase --> Fundamentals
    TickerBase --> Holders
    TickerBase --> Analysis
    TickerBase --> FundsData
    
    YfData --> Cache
    YfData --> Utils
    YfData --> Exceptions
    YfData --> Config
```

**Sources:** [yfinance/__init__.py:22-39](), [yfinance/ticker.py:33-35](), [yfinance/ticker.py:230-244]()

### Data Flow and Request Processing

```mermaid
sequenceDiagram
    participant User
    participant "Ticker"
    participant "TickerBase"
    participant "Scrapers"
    participant "YfData"
    participant "Cache"
    participant "Yahoo Finance"

    User->>Ticker: "Request data (e.g., .history())"
    Ticker->>TickerBase: "Delegate to base method"
    TickerBase->>Scrapers: "Lazy load appropriate scraper"
    Scrapers->>YfData: "Request data via .get() or .cache_get()"
    YfData->>Cache: "Check SQLite/Memory cache"
    
    alt Cache Hit
        Cache-->>YfData: "Return cached data"
    else Cache Miss
        YfData->>Yahoo Finance: "HTTP request (curl_cffi)"
        Yahoo Finance-->>YfData: "Raw JSON/HTML/Protobuf"
        YfData->>Cache: "Store in persistent cache"
    end
    
    YfData-->>Scrapers: "Raw data response"
    Scrapers->>Scrapers: "Parse (BS4/LXML) & clean"
    Scrapers-->>TickerBase: "Structured Pandas Entity"
    TickerBase-->>Ticker: "Processed Property/DataFrame"
    Ticker-->>User: "Final result"
```

This diagram illustrates how user requests flow through the system, highlighting the caching layer, lazy loading of scrapers, and the transition from raw HTTP responses to structured Pandas objects.

**Sources:** [yfinance/ticker.py:42-58](), [yfinance/ticker.py:83-105]()

## Main User Interface Components

The library provides several user-facing classes and functions that serve as entry points to different types of financial data:

| Component | Purpose | Primary Use Case |
|-----------|---------|------------------|
| `Ticker` | Single ticker operations | Detailed analysis of individual stocks/funds |
| `Tickers` | Multiple ticker operations | Batch processing of related symbols |
| `download()` | Bulk historical data | Large-scale data downloads with `multitasking` |
| `Market` | Market-wide information | Market summaries and status |
| `Search` | Discovery and lookup | Finding tickers and getting quotes/news |
| `Lookup` | Type-filtered symbol discovery | Discovering specific types of instruments (equity, ETF, etc.) |
| `WebSocket`/`AsyncWebSocket` | Real-time streaming | Live market data updates via protobuf |
| `Screener` | Filtering and screening | Finding stocks matching `EquityQuery` or `FundQuery` |
| `Sector` | Sector-specific data | Aggregate data for specific market sectors |
| `Industry` | Industry-specific data | Aggregate data for specific industries |
| `Auth` | User authentication | Logging into Yahoo Finance |
| `Calendars` | Financial calendars | Accessing earnings, dividend, and other event calendars |

For detailed documentation of these components, see [User Interface Components](#4).

**Sources:** [README.md:37-46](), [yfinance/__init__.py:46-48]()

## Core Infrastructure Components

### TickerBase and YfData System

The core of yfinance is built around two foundational classes:

- **`TickerBase`**: Located in `yfinance/base.py`, it provides the base functionality for all ticker operations, managing lazy loading of scrapers and coordinating data requests.
- **`YfData`**: Acts as a singleton HTTP client in `yfinance/data.py` that handles sessions, persistent caching, crumb/cookie authentication, and communication with Yahoo Finance APIs.

### Specialized Data Scrapers

The library uses specialized scraper classes to handle different types of financial data:

```mermaid
graph LR
    subgraph "Data Types"
        A["Price Data"]
        B["Company Info"]
        C["Financial Statements"]
        D["Ownership Data"]
        E["Analyst Data"]
        F["Fund Data"]
    end
    
    subgraph "Code Entities"
        G["PriceHistory (yfinance/scrapers/history.py)"]
        H["Quote (yfinance/scrapers/quote.py)"]
        I["Fundamentals (yfinance/scrapers/fundamentals.py)"]
        J["Holders (yfinance/scrapers/holders.py)"]
        K["Analysis (yfinance/scrapers/analysis.py)"]
        L["FundsData (yfinance/scrapers/funds.py)"]
    end
    
    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L
```

Each scraper specializes in parsing specific Yahoo Finance API endpoints (e.g., `/v8/finance/chart`, `/v10/finance/quoteSummary`) and transforming raw data into structured pandas DataFrames.

**Sources:** [yfinance/ticker.py:28-30](), [yfinance/ticker.py:109-235]()

## Library Evolution and Current Status

yfinance has evolved significantly, with the current stable version being 1.4.1 [yfinance/version.py:1]().

### Major Version History

| Version | Key Features Added |
|---------|-------------------|
| 0.2.59 | Added `WebSocket` and `AsyncWebSocket` for live price data [CHANGELOG.rst:155]() |
| 0.2.65 | Enhanced price repair and timezone fetching [CHANGELOG.rst:114]() |
| 1.0.0 | Introduced `YfConfig` and improved exception handling [CHANGELOG.rst:88]() |
| 1.1.0 | New price repair for capital gains double-counting [CHANGELOG.rst:71]() |
| 1.3.0 | Added `Valuations Measures` table and `ETFQuery` [CHANGELOG.rst:34]() |
| 1.4.0 | Added `Auth` class for logging in, optional `curl_cffi` fallback, region scoping for `Sector` and `Industry` [CHANGELOG.rst:11-14]() |
| 1.4.1 | Preserved Date/Datetime index name in `yf.download()` output [CHANGELOG.rst:7]() |

### Current Capabilities (v1.4.1)

The latest version includes:
- **Live Streaming**: Real-time WebSocket data with protobuf decoding [CHANGELOG.rst:155]().
- **Advanced Screening**: `EquityQuery`, `FundQuery`, and `ETFQuery` builders [CHANGELOG.rst:35]().
- **Robust Repair**: Automated fixing of stock splits, dividends, and unit mixups [CHANGELOG.rst:71]().
- **Discovery**: Full-text `Search` and symbol `Lookup` functionality [CHANGELOG.rst:169]().
- **Domain Data**: Dedicated classes for `Market`, `Sector`, and `Industry` [CHANGELOG.rst:215]().
- **Authentication**: `Auth` class for logging into Yahoo Finance [CHANGELOG.rst:12]().
- **Improved `download()`**: Preserves index name and is reentrant [CHANGELOG.rst:7, 22]().

**Sources:** [CHANGELOG.rst:4-71](), [yfinance/version.py:1]()

## Dependencies and Requirements

yfinance relies on several key dependencies for its functionality:

### Core Dependencies
- **pandas** (≥1.3.0): Data manipulation and DataFrame operations [meta.yaml:20, 36]().
- **numpy** (≥1.16.5): Numerical computing support [meta.yaml:21, 37]().
- **requests** (≥2.31): Standard HTTP client [meta.yaml:22, 38]().
- **curl_cffi** (≥0.15): Advanced HTTP client to handle modern web protections [meta.yaml:30, 46]().
- **multitasking** (≥0.0.7): Non-blocking concurrent downloads [meta.yaml:23, 39]().
- **peewee** (≥3.16.2): SQLite ORM for persistent caching of timezones and ISINs [meta.yaml:31, 47]().

### Optional Dependencies
- **protobuf**: Binary message parsing for live data.
- **websockets**: Real-time communication layer.

For installation and configuration details, see [Installation and Configuration](#2).

**Sources:** [meta.yaml:19-48]()

---

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/advanced/config.rst](doc/source/advanced/config.rst)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_ticker_locale.py](tests/test_ticker_locale.py)
- [yfinance/__init__.py](yfinance/__init__.py)
- [yfinance/config.py](yfinance/config.py)

</details>



This document covers the installation process, dependency management, and the `yf.config` system for the yfinance library. It provides technical detail on the package requirements, optional extras, and the global configuration object used to manage network, locale, and debug settings.

## Installation Methods

### Standard Installation

The yfinance library is distributed via PyPI and can be installed using standard Python package managers. The current version is tracked in `yfinance/version.py` [yfinance/version.py:1-1]().

```bash
pip install yfinance
```

### Installation with Optional Extras

yfinance defines two optional dependency sets in its `setup.py` to support advanced features without bloating the core installation [setup.py:68-71]().

*   **`nospam`**: Installs `requests_cache` and `requests_ratelimiter` to enable local caching of HTTP responses and prevent API rate-limiting [setup.py:69]().
*   **`repair`**: Installs `scipy`, which is required by the reconstruction engine for advanced price repair algorithms (e.g., fixing unit mixups or bad dividend adjustments) [setup.py:70]().

```bash
# Install with specific extras
pip install yfinance[nospam,repair]
```

For details on the specific version constraints and rationale for each dependency, see [Dependencies and Package Setup](#2.1).

### Dependency Graph

The following diagram maps the installation requirements to their functional roles within the codebase.

**Installation Dependency Mapping**

```mermaid
graph TD
    subgraph "PyPI Package: yfinance"
        YF["yfinance (Package)"]
    end

    subgraph "Core Dependencies (install_requires)"
        PD["pandas >= 1.3.0"]
        NP["numpy >= 1.16.5"]
        RQ["requests >= 2.31"]
        CC["curl_cffi >= 0.15"]
        PW["peewee >= 3.16.2"]
        PB["protobuf >= 3.19.0"]
        WS["websockets >= 13.0"]
        MT["multitasking >= 0.0.7"]
    end

    subgraph "Optional Extras (extras_require)"
        subgraph "nospam"
            RC["requests_cache >= 1.0"]
            RL["requests_ratelimiter >= 0.3.1"]
        end
        subgraph "repair"
            SC["scipy >= 1.6.3"]
        end
    end

    YF --> PD
    YF --> CC
    YF --> PW
    YF --> PB
    YF --> WS
    YF --> MT
    
    YF -.-> RC
    YF -.-> RL
    YF -.-> SC

    CC -- "Used by" --> YfData["YfData (Data Retrieval)"]
    PW -- "Used by" --> TZ["Timezone/ISIN Cache"]
    PB -- "Used by" --> PBP["pricing_pb2.py"]
    WS -- "Used by" --> LVD["Live Data Streaming"]
```

Sources: [setup.py:62-71](), [requirements.txt:1-16]()

## Configuration System

yfinance utilizes a centralized configuration management system via the `YfConfig` singleton, which is an instance of the `ConfigMgr` class [yfinance/config.py:61](). This object allows users to set global parameters for networking, locale, and debugging.

### The ConfigMgr Implementation

The `ConfigMgr` class manages configuration options using a nested dictionary structure wrapped in `NestedConfig` objects to allow attribute-style access (e.g., `yf.config.network.proxy`) [yfinance/config.py:4-20]().

**Configuration Data Flow**

```mermaid
graph LR
    subgraph "Code Entity Space"
        CM["ConfigMgr (YfConfig)"]
        NC["NestedConfig"]
        YFD["YfData (Singleton)"]
    end

    subgraph "Configuration Attributes"
        PRX["network.proxy"]
        RTR["network.retries"]
        HEX["debug.hide_exceptions"]
        LOC["locale.lang / locale.region"]
    end

    CM -- "creates" --> NC
    NC -- "stores" --> PRX
    NC -- "stores" --> RTR
    NC -- "stores" --> HEX
    NC -- "stores" --> LOC

    PRX -- "Informs" --> YFD
    RTR -- "Informs" --> YFD
    LOC -- "Appended to" --> URLS["API Query Params"]
```

Sources: [yfinance/config.py:21-61](), [doc/source/advanced/config.rst:5-20]()

### Global Configuration Options

The `yf.config` object supports several categories of settings. For a deep dive into the configuration hierarchy and the `set_config` shim, see [Configuration System](#2.2).

| Category | Key | Default | Description |
| :--- | :--- | :--- | :--- |
| **network** | `proxy` | `None` | Global proxy server for all data fetches [yfinance/config.py:31](). |
| **network** | `retries` | `0` | Number of automatic retries for transient errors [yfinance/config.py:32](). |
| **debug** | `hide_exceptions` | `True` | If `True`, yfinance catches and logs errors internally [yfinance/config.py:34](). |
| **debug** | `logging` | `False` | Enables verbose debug logging [yfinance/config.py:35](). |
| **locale** | `lang` | `"en-US"` | BCP-47 language tag for Yahoo v7/v10 endpoints [yfinance/config.py:37](). |
| **locale** | `region` | `"US"` | ISO 3166-1 alpha-2 country code [yfinance/config.py:38](). |

Example usage:
```python
import yfinance as yf

# Configure network and locale
yf.config.network.proxy = "http://127.0.0.1:8080"
yf.config.locale.lang = "ja-JP"
yf.config.locale.region = "JP"

# Backward compatibility shim
yf.set_config(proxy="http://127.0.0.1:8080", retries=3)
```

Sources: [yfinance/config.py:25-38](), [yfinance/__init__.py:54-61](), [doc/source/advanced/config.rst:28-81]()

## Utilities and Path Configuration

### Timezone Cache Location
yfinance caches exchange timezones and ISIN mappings in a local SQLite database using `peewee` [setup.py:65](). Users can modify the storage location of this cache using the `set_tz_cache_location` utility [yfinance/__init__.py:31]().

### Security and Versioning
*   **curl_cffi**: The library requires `curl_cffi >= 0.15` to ensure secure TLS impersonation and address known vulnerabilities [requirements.txt:13-14]().
*   **Protobuf**: Binary serialization files (`pricing.proto` and `pricing_pb2.py`) are included as package data to support the high-performance WebSocket interface [setup.py:72-76]().

Sources: [setup.py:66-67](), [requirements.txt:13-16](), [yfinance/__init__.py:30-31]()

## Licensing and Usage Notice
Upon installation, the package explicitly notes that it is not affiliated with or endorsed by Yahoo, Inc. Users are responsible for complying with Yahoo's Terms of Use regarding the data downloaded via the library [setup.py:85-89]().

---

# Page: Dependencies and Package Setup

# Dependencies and Package Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CHANGELOG.rst](CHANGELOG.rst)
- [meta.yaml](meta.yaml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [yfinance/version.py](yfinance/version.py)

</details>



This document provides a detailed technical breakdown of the yfinance dependency stack, the package configuration via `setup.py`, and the global configuration system. It explains the rationale for specific version constraints and the implementation of optional feature sets.

## Dependency Stack and Package Configuration

The yfinance library is built on a stack that emphasizes high-performance data manipulation (`pandas`, `numpy`), robust network communication (`curl_cffi`, `requests`), and persistent local storage (`peewee`). The current version is `1.4.1` [yfinance/version.py:1]().

### Core Dependencies

The library defines its core requirements in `setup.py` [setup.py:62-67]() and `meta.yaml` [meta.yaml:35-49]().

| Dependency | Version | Role in Codebase |
| :--- | :--- | :--- |
| `pandas` | `>=1.3.0` | Primary data structure for historical prices and financials. |
| `numpy` | `>=1.16.5` | Numerical operations and array handling for price calculations. |
| `curl_cffi` | `>=0.15` | **Critical**: Used for TLS impersonation to bypass bot detection. Version constraint is forced due to security vulnerabilities [CHANGELOG.rst:57](). |
| `requests` | `>=2.31` | Standard HTTP library, now often used as a fallback for `curl_cffi` [CHANGELOG.rst:14](). |
| `peewee` | `>=3.16.2` | ORM for the SQLite-backed timezone and ISIN caches [setup.py:65](). |
| `protobuf` | `>=3.19.0` | Decoding binary WebSocket messages for live pricing [setup.py:67](). |
| `websockets` | `>=13.0` | Real-time data streaming interface [setup.py:67](). |
| `multitasking` | `>=0.0.7` | Non-blocking concurrent downloads in the `download()` function [setup.py:63](). |

### Optional Extras

To minimize the default footprint, yfinance utilizes `extras_require` for specialized functionality [setup.py:68-71]().

*   **`nospam`**: Installs `requests_cache` (>=1.0) and `requests_ratelimiter` (>=0.3.1). This is recommended for users performing heavy scraping to avoid IP blocks [setup.py:69]().
*   **`repair`**: Installs `scipy` (>=1.6.3). This is mandatory if using the `repair=True` flag in `history()`, as `scipy` is used for the reconstruction algorithms that fix Yahoo's data inconsistencies [setup.py:70]().

**Code Entity to Dependency Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        HPR["Historical Price Repair"]
        LVS["Live Price Streaming"]
        DBC["Local Metadata Caching"]
        NET["Network Layer"]
    end

    subgraph "Code Entity Space (yfinance)"
        PR["PriceHistory.py"]
        WS["yfinance/scrapers/recorder.py"]
        CH["yfinance/cache.py"]
        YD["yfinance/data.py (YfData)"]
    end

    subgraph "Dependency Space"
        SC["scipy (extra: repair)"]
        WB["websockets"]
        PB["protobuf"]
        PW["peewee"]
        CC["curl_cffi"]
    end

    HPR -- "implements" --> PR
    PR -- "requires" --> SC

    LVS -- "implements" --> WS
    WS -- "requires" --> WB
    WS -- "requires" --> PB

    DBC -- "implements" --> CH
    CH -- "requires" --> PW

    NET -- "implements" --> YD
    YD -- "requires" --> CC
```

Sources: [setup.py:62-71](), [yfinance/data.py:1-50](), [CHANGELOG.rst:14-16]()

## Setup and Installation

### Requirements Configuration
The library maintains consistency across `setup.py`, `requirements.txt`, and `meta.yaml`. Note that `lxml`, `beautifulsoup4`, and `html5lib` are explicitly required for `pandas.read_html()` operations when parsing fundamental data [meta.yaml:24-29]().

### Package Data
yfinance includes non-Python files required for runtime operations [setup.py:73-75]():
*   `pricing.proto`: The protocol buffer definition for Yahoo Finance live data.
*   `pricing_pb2.py`: The compiled Python interface for the protobuf definition.

**Package Structure Diagram**

```mermaid
graph TD
    subgraph "Distribution: yfinance-1.4.1"
        direction TB
        S["setup.py"]
        V["yfinance/version.py"]
        M["meta.yaml"]
        R["requirements.txt"]
    end

    subgraph "Internal Components"
        direction LR
        CORE["Core Logic (.py)"]
        DATA["Package Data (.proto, _pb2.py)"]
    end

    S -- "reads version from" --> V
    S -- "defines dependencies for" --> CORE
    S -- "includes" --> DATA
```

Sources: [setup.py:15-18](), [setup.py:73-76](), [yfinance/version.py:1]()

## Configuration System (`yf.config`)

The configuration system is managed by the `ConfigMgr` class in `yfinance/config.py`. It provides a hierarchical, singleton-based approach to managing global state.

### Implementation Detail
The configuration is structured into two primary branches: `network` and `debug` [yfinance/config.py:25-36]().

*   **`yf.config.network`**: Controls `proxy`, `retries`, and `timeout`.
*   **`yf.config.debug`**: Controls `logging` and `hide_exceptions`.

When `hide_exceptions` is set to `True` (default), yfinance utilizes a custom logging adapter to swallow errors while providing trace details in debug mode [yfinance/config.py:34]().

### Global Settings Table

| Setting | Default | Impact |
| :--- | :--- | :--- |
| `network.proxy` | `None` | Applied to all `YfData` sessions [yfinance/config.py:31](). |
| `network.retries` | `0` | Configures exponential backoff for HTTP 5xx errors [yfinance/config.py:32](). |
| `debug.logging` | `False` | Enables verbose output to `stdout` [yfinance/config.py:35](). |
| `debug.hide_exceptions` | `True` | Determines if `YFException` is raised or logged [yfinance/config.py:34](). |

### Utility Functions
*   **`set_tz_cache_location(path)`**: Configures the directory where `peewee` initializes the `yfinance.db` SQLite file for timezone and ISIN caching.
*   **`enable_debug_mode()`**: A helper that sets `logging=True` and `hide_exceptions=False` simultaneously for troubleshooting.

Sources: [yfinance/config.py:4-58](), [CHANGELOG.rst:88](), [setup.py:65]()

## Security and Compliance

### TLS Impersonation
Yahoo Finance employs sophisticated anti-bot measures. yfinance addresses this by using `curl_cffi`, which allows the library to mimic browser TLS fingerprints. Version `0.15` or higher is strictly enforced to mitigate known security risks [CHANGELOG.rst:57]().

### Disclaimer
The package installation includes a mandatory notice: yfinance is not affiliated with Yahoo, Inc. and users must adhere to Yahoo's Terms of Service [setup.py:85-89]().

Sources: [setup.py:85-89](), [CHANGELOG.rst:30](), [meta.yaml:18-30]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/advanced/config.rst](doc/source/advanced/config.rst)
- [tests/test_ticker_locale.py](tests/test_ticker_locale.py)
- [yfinance/__init__.py](yfinance/__init__.py)
- [yfinance/config.py](yfinance/config.py)

</details>



The yfinance configuration system provides a centralized mechanism for managing global settings across the library. It is built around a nested, attribute-accessible object hierarchy that controls network behavior, debug logging, and localization.

## The YfConfig Object

The `yf.config` object is a singleton instance of the `ConfigMgr` class [yfinance/config.py:61](). It serves as the primary interface for users to adjust the library's global state.

### Implementation Details
The system utilizes two primary classes to manage configuration:
1.  **`ConfigMgr`**: The root manager that handles initialization and lazy-loading of configuration sections [yfinance/config.py:21-61]().
2.  **`NestedConfig`**: A wrapper class that provides attribute-style access (dot notation) to underlying dictionary data, enabling syntax like `yf.config.network.proxy` [yfinance/config.py:4-20]().

**Configuration Hierarchy Mapping**

```mermaid
graph TD
    subgraph "Code Entity Space"
        YFC["yf.config (ConfigMgr)"]
        NC["NestedConfig Instance"]
        INIT["_load_option()"]
    end

    subgraph "Configuration Categories"
        NET["network"]
        DBG["debug"]
        LOC["locale"]
    end

    YFC -- "initializes via" --> INIT
    YFC -- "creates" --> NET
    YFC -- "creates" --> DBG
    YFC -- "creates" --> LOC
    
    NET -- "contains" --> P["proxy"]
    NET -- "contains" --> R["retries"]
    DBG -- "contains" --> HE["hide_exceptions"]
    DBG -- "contains" --> L["logging"]
    LOC -- "contains" --> LA["lang"]
    LOC -- "contains" --> RE["region"]

    style YFC stroke-width:2px
```
Sources: [yfinance/config.py:4-61](), [yfinance/__init__.py:35]()

## Global Settings Reference

The configuration is divided into three main namespaces: `network`, `debug`, and `locale`.

### 1. Network Configuration
These settings influence how `YfData` and other networking components interact with Yahoo Finance endpoints.

| Attribute | Default | Description |
| :--- | :--- | :--- |
| `network.proxy` | `None` | A string representing the proxy server URL for all requests [yfinance/config.py:31](). |
| `network.retries` | `0` | Number of automatic retries for transient network errors using exponential backoff [yfinance/config.py:32](). |

### 2. Debugging and Error Handling
Controls the verbosity of the library and how it handles internal failures.

| Attribute | Default | Description |
| :--- | :--- | :--- |
| `debug.hide_exceptions` | `True` | When `True`, yfinance catches most internal errors and logs them instead of crashing [yfinance/config.py:34](). |
| `debug.logging` | `False` | Enables verbose debug logging [yfinance/config.py:35](). |

### 3. Localization
Configures the language and region headers sent to Yahoo v7/v10 endpoints (e.g., `Ticker.info`).

| Attribute | Default | Description |
| :--- | :--- | :--- |
| `locale.lang` | `"en-US"` | BCP-47 language tag [yfinance/config.py:37](). |
| `locale.region` | `"US"` | ISO 3166-1 alpha-2 country code [yfinance/config.py:38](). |

Sources: [yfinance/config.py:25-39](), [doc/source/advanced/config.rst:28-81]()

## Compatibility Shims and Utilities

To support legacy code and provide quick access to common debug tasks, yfinance exposes several top-level functions.

### Backward Compatibility: `set_config()`
The `set_config()` function is a shim for older versions of yfinance. It updates the new `yf.config` object while issuing a `DeprecationWarning` [yfinance/__init__.py:54-61]().

```python
import yfinance as yf
# Legacy way
yf.set_config(proxy="127.0.0.1:8080", retries=2)

# Modern way (preferred)
yf.config.network.proxy = "127.0.0.1:8080"
```
Sources: [yfinance/__init__.py:54-61]()

### Debug and Cache Utilities
*   **`enable_debug_mode()`**: A convenience function imported from `utils.py` that likely toggles the `yf.config.debug` flags [yfinance/__init__.py:30, 47]().
*   **`set_tz_cache_location()`**: Configures the file system path for the `peewee`-managed SQLite database that stores exchange timezone and ISIN mappings [yfinance/__init__.py:31]().

**Configuration Interaction Flow**

```mermaid
sequenceDiagram
    participant U as User Code
    participant C as yf.config (ConfigMgr)
    participant N as NestedConfig (network)
    participant D as YfData (HTTP Layer)

    U->>C: yf.config.network.proxy = "..."
    C->>N: __setattr__("proxy", "...")
    Note over N: Updates internal data dict
    
    U->>D: Ticker("AAPL").history()
    D->>C: getattr("network")
    C->>N: getattr("proxy")
    N-->>D: returns "..."
    D->>D: Apply proxy to Session/curl_cffi
```
Sources: [yfinance/config.py:9-13](), [yfinance/__init__.py:54-60](), [doc/source/advanced/config.rst:31-35]()

## Locale Impact on Data
The `locale` configuration directly affects the `longName`, `shortName`, and other descriptive fields returned by Yahoo Finance. This is particularly useful for tickers listed on international exchanges [doc/source/advanced/config.rst:61-81]().

```python
yf.config.locale.lang = "ja-JP"
yf.config.locale.region = "JP"
# Returns 'トヨタ自動車' instead of 'Toyota Motor Corporation'
name = yf.Ticker("7203.T").info["longName"] 
```
Sources: [tests/test_ticker_locale.py:30-35](), [doc/source/advanced/config.rst:74-77]()

---

# Page: Core Architecture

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

# Page: TickerBase Class

# TickerBase Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_ticker.py](tests/test_ticker.py)
- [yfinance/base.py](yfinance/base.py)
- [yfinance/exceptions.py](yfinance/exceptions.py)
- [yfinance/scrapers/history.py](yfinance/scrapers/history.py)
- [yfinance/utils.py](yfinance/utils.py)

</details>



## Purpose and Scope

The `TickerBase` class serves as the foundational layer for all ticker operations in `yfinance`. It acts as a coordinator that manages specialized data scrapers, handles session management, and provides a unified interface for retrieving various types of financial data. This class implements lazy loading patterns and delegates specific data retrieval tasks to specialized scraper components.

For information about the user-facing `Ticker` class that extends `TickerBase`, see [Ticker Class](4.1). For details about the underlying HTTP client and data management, see [YfData System](3.2).

## Class Architecture Overview

The `TickerBase` class follows a delegation pattern where it coordinates multiple specialized scraper objects, each responsible for different types of financial data.

### System Architecture Diagram
The following diagram associates system components with their corresponding code entities.

```mermaid
classDiagram
    class TickerBase {
        +str ticker
        +Session session
        +YfData _data
        +PriceHistory _price_history
        +Analysis _analysis
        +Holders _holders
        +Quote _quote
        +Fundamentals _fundamentals
        +FundsData _funds_data
        +FastInfo _fast_info
        +WebSocket ws
        +str _tz
        +str _isin
        +__init__(ticker, session)
        +history() DataFrame
        +_lazy_load_price_history() PriceHistory
        +_get_ticker_tz(timeout) str
    }
    
    class YfData {
        +cache_get()
        +get_raw_json()
    }
    
    class PriceHistory {
        +history()
    }
    
    class Analysis {
        +analyst_price_targets
    }
    
    class Holders {
        +major
        +institutional
    }
    
    class Quote {
        +info
        +recommendations
    }
    
    class Fundamentals {
        +financials
        +balance_sheet
    }
    
    TickerBase --> YfData : "yfinance/base.py:100"
    TickerBase --> PriceHistory : "yfinance/base.py:135"
    TickerBase --> Analysis : "yfinance/base.py:116"
    TickerBase --> Holders : "yfinance/base.py:117"
    TickerBase --> Quote : "yfinance/base.py:118"
    TickerBase --> Fundamentals : "yfinance/base.py:119"
```

Sources: [yfinance/base.py:54-126]()

## Initialization and Configuration

The `TickerBase` constructor handles critical setup tasks including ticker validation, MIC (Market Identifier Code) resolution, session management, ISIN conversion, and scraper initialization.

### MIC and Symbol Resolution
`TickerBase` supports initialization via a tuple of `(symbol, MIC)`. It uses a mapping in `const.py` to append the correct Yahoo Finance suffix based on the provided MIC code.

```mermaid
flowchart TD
    A["__init__(ticker, session)"] --> B{Is ticker tuple?}
    B -- "Yes" --> C["Extract (symbol, mic_code)"]
    C --> D["Lookup mic_code in _MIC_TO_YAHOO_SUFFIX"]
    D --> E["Construct ticker with suffix (e.g., .PA)"]
    B -- "No" --> F["ticker = ticker.upper()"]
    E --> G["Validate ticker not empty"]
    F --> G
    G --> H["Initialize YfData and Scrapers"]
    
    subgraph "Entities"
        D1["_MIC_TO_YAHOO_SUFFIX"]
    end
    D -.-> D1
```

Sources: [yfinance/base.py:55-98](), [yfinance/const.py:34]()

### ISIN Handling
The class automatically detects and converts ISIN codes to ticker symbols using a caching mechanism. If the ticker string matches the ISIN regex pattern, it performs a lookup via the ISIN cache or external utility.

```mermaid
sequenceDiagram
    participant Client
    participant TickerBase
    participant ISINCache
    participant Utils
    
    Client->>TickerBase: __init__("US0378331005")
    TickerBase->>Utils: is_isin("US0378331005")
    Note over Utils: [yfinance/utils.py:196-197]
    Utils-->>TickerBase: True
    TickerBase->>ISINCache: lookup("US0378331005")
    ISINCache-->>TickerBase: "AAPL" or None
    alt Cache hit
        TickerBase->>TickerBase: self.ticker = "AAPL"
    else Cache miss
        TickerBase->>Utils: get_ticker_by_isin("US0378331005")
        Utils-->>TickerBase: "AAPL"
        TickerBase->>ISINCache: store("US0378331005", "AAPL")
    end
```

Sources: [yfinance/base.py:103-113](), [yfinance/utils.py:196-197]()

## Scraper Coordination

The `TickerBase` class initializes and coordinates multiple specialized scraper objects. Most are initialized eagerly, while `PriceHistory` and `FastInfo` are lazy-loaded.

### Scraper Initialization Table

| Scraper Property | Purpose | Initialization | Source |
|:---|:---|:---|:---|
| `_analysis` | Analyst estimates and price targets | Eager | [yfinance/base.py:116]() |
| `_holders` | Major and institutional ownership | Eager | [yfinance/base.py:117]() |
| `_quote` | Current quotes and metadata | Eager | [yfinance/base.py:118]() |
| `_fundamentals` | Financial statements (Income, Balance) | Eager | [yfinance/base.py:119]() |
| `_price_history` | Historical OHLCV and actions | Lazy | [yfinance/base.py:115]() |
| `_fast_info` | Lightweight company metadata | Lazy | [yfinance/base.py:122]() |

## Lazy Loading and Timezone Management

`TickerBase` implements a lazy-loading strategy for historical data to ensure that the ticker's exchange timezone is correctly identified before fetching prices.

### Timezone Resolution Flow
The method `_get_ticker_tz` attempts to resolve the timezone through a hierarchy of sources to ensure `PriceHistory` can correctly localize timestamps.

```mermaid
flowchart TD
    A["_get_ticker_tz(timeout)"] --> B{Check self._tz}
    B -- "Set" --> C["Return self._tz"]
    B -- "None" --> D["Check TzCache.lookup()"]
    D -- "Found" --> E{Is Valid TZ?}
    E -- "No" --> F["Clear Cache"] --> G["_fetch_ticker_tz()"]
    E -- "Yes" --> C
    D -- "Not Found" --> G
    G -- "Success" --> H["Store in TzCache"] --> C
    G -- "Fail" --> I{Retry < 2?}
    I -- "Yes" --> J["Fetch from self.info"]
    J --> H
```

Sources: [yfinance/base.py:138-170]()

### Network Fallback for Timezone
The `_fetch_ticker_tz` method queries the `/v8/finance/chart/` endpoint with a minimal range (`1d`) specifically to extract the `exchangeTimezoneName` from the metadata.

Sources: [yfinance/base.py:172-208]()

## Data Normalization Utilities

`TickerBase` and its scrapers rely on `utils.py` for data cleaning, logging, and normalization.

### Key Utility Functions
*   **`log_indent_decorator`**: Manages hierarchical debug logging by tracking indentation levels in thread-local storage (`_indentation_level`). [yfinance/utils.py:116-128]()
*   **`IndentLoggerAdapter`**: A custom `LoggerAdapter` that prepends spaces to log messages based on the current call depth. [yfinance/utils.py:87-94]()
*   **`is_isin`**: Validates ISIN strings using a regular expression check. [yfinance/utils.py:196-197]()
*   **`frozendict`**: A hashable, read-only dictionary used as an `lru_cache` key for immutable metadata structures. [yfinance/utils.py:51-72]()

Sources: [yfinance/utils.py:51-128](), [yfinance/utils.py:196-197]()

## Live Data Integration

`TickerBase` provides a bridge to the WebSocket streaming system. It allows for the management of real-time price updates for the initialized ticker via the `ws` attribute.

```python
# Implementation detail from yfinance/base.py:124-125
self._message_handler = None
self.ws = None
```

The `WebSocket` class handles the actual connection and protobuf decoding, while `TickerBase` maintains the reference for the specific ticker instance.

Sources: [yfinance/base.py:124-125](), [yfinance/live.py:38]()

---

# Page: YfData System

# YfData System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yfinance/cache.py](yfinance/cache.py)
- [yfinance/data.py](yfinance/data.py)
- [yfinance/scrapers/analysis.py](yfinance/scrapers/analysis.py)
- [yfinance/scrapers/holders.py](yfinance/scrapers/holders.py)
- [yfinance/screener/screener.py](yfinance/screener/screener.py)

</details>



## Purpose

The `YfData` system is the central HTTP client and caching layer in `yfinance` that manages all communication with Yahoo Finance APIs. It implements a singleton pattern to ensure consistent session management, handles complex cookie and crumb authentication via browser impersonation, and provides caching mechanisms to optimize performance across all scraper components.

This page focuses on the internal architecture of the `YfData` class and its role as the core data retrieval system.

## YfData System Architecture

The following diagram illustrates how the `YfData` singleton acts as the gateway between high-level scrapers and the Yahoo Finance API endpoints.

**YfData Flow and Entity Association**
```mermaid
flowchart TB
    subgraph "Scraper Space"
        Quote["Quote Class"]
        PriceHistory["PriceHistory Class"]
        Fundamentals["Fundamentals Class"]
        Holders["Holders Class"]
    end
    
    subgraph "Code Entity: YfData (Singleton)"
        YfDataInst["YfData Instance"]
        Session["curl_cffi.requests.Session"]
        CookieLock["_cookie_lock: threading.Lock"]
        Strategies["_cookie_strategy: 'basic' | 'csrf'"]
    end
    
    subgraph "Storage & Cache"
        CookieCache["_CookieCacheManager"]
        SQLite["tkr-tz.db / cookies.db"]
        LRU["lru_cache_freezeargs"]
    end
    
    subgraph "Yahoo Finance Endpoints"
        FC["fc.yahoo.com"]
        Crumbs["/v1/test/getcrumb"]
        Consent["consent.yahoo.com"]
    end
    
    Quote -->|"get_raw_json()"| YfDataInst
    PriceHistory -->|"cache_get()"| YfDataInst
    Fundamentals -->|"get()"| YfDataInst
    Holders -->|"get_raw_json()"| YfDataInst
    
    YfDataInst --> Session
    YfDataInst --> CookieLock
    YfDataInst --> Strategies
    
    YfDataInst <-- "lookup / store" --> CookieCache
    CookieCache <--> SQLite
    YfDataInst -.-> LRU
    
    Session -->|"Authentication"| FC
    Session -->|"Token Retrieval"| Crumbs
    Session -->|"Consent Handling"| Consent
```
Sources: [yfinance/data.py:75-94](), [yfinance/scrapers/holders.py:64-69](), [yfinance/cache.py:232-245]()

## Core Design Patterns

### Singleton Pattern Implementation
`YfData` uses a custom `SingletonMeta` metaclass to ensure only one instance exists. This ensures that a single session and cookie set are shared by all threads, which is critical for staying within Yahoo's rate limits and maintaining valid authentication state. If a new session is provided during a subsequent call to the constructor, the existing instance is updated via `_set_session`.

**Singleton Management Logic**
```mermaid
classDiagram
    class SingletonMeta {
        -_instances : dict
        -_lock : threading.Lock
        +__call__()
    }
    class YfData {
        -_session : Session
        -_crumb : str
        -_cookie_strategy : str
        +get()
        +post()
        +cache_get()
        +_set_session()
    }
    SingletonMeta <|-- YfData : metaclass
```
Sources: [yfinance/data.py:55-72](), [yfinance/data.py:75-94]()

### Browser Impersonation via curl_cffi
Yahoo Finance employs sophisticated anti-bot measures. `yfinance` uses the `curl_cffi` library to impersonate a real browser (defaulting to Chrome).
- **Session Initialization**: The session is initialized with `new_session()` which utilizes `curl_cffi` [yfinance/data.py:93]().
- **Compatibility**: Standard `requests` or `requests_cache` sessions are explicitly blocked or unsupported because they lack the necessary TLS fingerprinting capabilities required by Yahoo [yfinance/data.py:107-122]().

## Cookie and Crumb Authentication System

Yahoo Finance APIs require a pair of authentication tokens: a session cookie and a CSRF "crumb". `YfData` manages these through a multi-stage fallback system.

### Authentication Strategies
The system supports two primary strategies defined in `_cookie_strategy` [yfinance/data.py:86-88]():

| Strategy | Logic | Target Endpoints |
| :--- | :--- | :--- |
| **Basic** | Direct cookie/crumb fetch | `fc.yahoo.com`, `query1.finance.yahoo.com/v1/test/getcrumb` |
| **CSRF** | Consent form interaction | `guce.yahoo.com`, `consent.yahoo.com/v2/collectConsent` |

### Cookie Persistence (CookieCache)
To avoid repeated authentication cycles, cookies are persisted to a local SQLite database via the `_CookieCache` class [yfinance/cache.py:328-360]().
- **Storage**: Cookies are stored in the `curlCffi` namespace within the cache [yfinance/data.py:170]().
- **Validation**: Before use, `YfData` checks the `expires` timestamp of the cached cookie [yfinance/data.py:182-189](). If expired, it triggers a fresh authentication flow.

### Authentication Flow
```mermaid
sequenceDiagram
    participant D as YfData
    participant C as CookieCache
    participant Y as Yahoo API
    
    D->>C: _load_cookie_curlCffi()
    alt Cache Hit & Valid
        C-->>D: Return Cookie
    else Cache Miss / Expired
        D->>Y: _get_cookie_basic() OR _get_cookie_csrf()
        Y-->>D: Set-Cookie + Crumb
        D->>C: _save_cookie_curlCffi()
    end
    D->>Y: Request Data with Cookie + Crumb
```
Sources: [yfinance/data.py:153-195](), [yfinance/data.py:346-375]()

## HTTP Request Interface

`YfData` provides a wrapped interface for HTTP methods that automatically injects the necessary authentication parameters.

### Request Processing
All requests (`get`, `post`, `cache_get`) pass through `_get_cookie_and_crumb(timeout)` [yfinance/data.py:346](). This function ensures the session has a valid cookie and retrieves the `crumb` string. The `crumb` is then appended to the request parameters [yfinance/data.py:387]().

### LRU Caching Layer
The `cache_get` method provides a memoized GET request [yfinance/data.py:425-428]().
- **Problem**: Python's standard `lru_cache` cannot handle mutable arguments like `dict` or `list`.
- **Solution**: The `lru_cache_freezeargs` decorator [yfinance/data.py:34-52]() recursively converts `dict` to `frozendict` and `list` to `tuple` before calling the cached function.

### Error Handling and Retries
- **Transient Errors**: `_is_transient_error` identifies network-level failures (Timeout, ConnectionError, ChunkedEncodingError) that justify a retry [yfinance/data.py:20-29]().
- **Rate Limiting**: If an HTTP `429` is received, `YfData` raises a `YFRateLimitError` [yfinance/data.py:410-412]().
- **Strategy Switching**: If a request fails with a status code `>= 400`, `YfData` automatically toggles the cookie strategy (e.g., from `basic` to `csrf`) and retries the request [yfinance/data.py:396-408]().

## Key Functions Summary

| Function | Role |
| :--- | :--- |
| `_set_session(session)` | Configures the `curl_cffi` session and applies global proxy settings from `YfConfig` [yfinance/data.py:103-128](). |
| `_set_cookie_strategy(strategy)` | Thread-safe toggle between 'basic' and 'csrf' authentication modes [yfinance/data.py:129-151](). |
| `_get_cookie_and_crumb(timeout)` | Orchestrates the retrieval of authentication tokens, utilizing the cache where possible [yfinance/data.py:346-375](). |
| `get_raw_json(url, ...)` | Helper that performs a `get()` request and immediately parses the JSON response [yfinance/data.py:430-434](). |

Sources: [yfinance/data.py:1-434](), [yfinance/cache.py:214-360]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [yfinance/__init__.py](yfinance/__init__.py)
- [yfinance/ticker.py](yfinance/ticker.py)

</details>



This page documents the primary interface components of the yfinance library that users interact with directly. These are the main entry points that provide access to Yahoo Finance data, including financial market data, company information, and discovery tools.

## 1. Overview of Interface Components

The yfinance library provides several user-facing components that serve different purposes in accessing and manipulating financial data. The main components are exported in the package root `__init__.py`.

**User Interface Component Architecture**

```mermaid
graph TD
    User(("User"))
    User -->|"yf.Ticker('MSFT')"| Ticker["Ticker"]
    User -->|"yf.Tickers('MSFT AAPL')"| Tickers["Tickers"]
    User -->|"yf.download('MSFT AAPL')"| download["download()"]
    User -->|"yf.Search('apple')"| Search["Search"]
    User -->|"yf.Lookup('MSFT')"| Lookup["Lookup"]
    User -->|"yf.Sector('technology')"| Sector["Sector"]
    User -->|"yf.screen(query)"| screen["screen()"]
    
    Tickers -->|"Contains dict of"| Ticker
    Tickers -->|"Delegates to"| download
    download -->|"Creates"| Ticker
    
    subgraph "Primary Components"
        Ticker
        Tickers  
        download
    end
    
    subgraph "Discovery & Analysis"
        Search
        Lookup
        Sector
        screen
    end
    
    subgraph "Core Infrastructure"
        TickerBase["TickerBase"]
        YfData["YfData"]
    end
    
    Ticker --> TickerBase
    Tickers --> YfData
    download --> YfData
```
Sources: [yfinance/__init__.py:23-40](), [yfinance/ticker.py:33-35](), [yfinance/tickers.py:27-35]()

## 2. Single Ticker Analysis: The Ticker Class

The `Ticker` class is the primary interface for accessing data about a single stock, ETF, or mutual fund. It inherits from `TickerBase` and adds specialized methods for options and fund-specific data. It provides properties for fundamentals, corporate actions, and analyst data through a lazy-loading mechanism.

For details, see [Ticker Class](#4.1).

| Feature | Code Entity | Source |
| :--- | :--- | :--- |
| Historical Prices | `Ticker.history()` | Inherited from `TickerBase` |
| Options Chain | `Ticker.option_chain()` | [yfinance/ticker.py:83-105]() |
| Financials | `Ticker.income_stmt`, `Ticker.balance_sheet` | [yfinance/ticker.py:201-242]() |
| Corporate Actions | `Ticker.actions`, `Ticker.dividends` | [yfinance/ticker.py:138-151]() |
| Fund Data | `Ticker.funds_data` | [yfinance/ticker.py:297-300]() |

Sources: [yfinance/ticker.py:33-300]()

## 3. Working with Multiple Tickers

yfinance provides two primary ways to handle bulk data: the `Tickers` container class and the `download()` function.

For details, see [Working with Multiple Tickers](#4.2).

### 3.1 The Tickers Class
The `Tickers` class allows you to manage a collection of `Ticker` objects. It is initialized with a string of space-separated symbols or a list of symbols and stores them in a `tickers` attribute as a dictionary-like object.
Sources: [yfinance/tickers.py:27-116]()

### 3.2 The download() Function
The `download()` function is a high-level utility for retrieving historical OHLCV data for multiple symbols simultaneously. It returns a `pandas.DataFrame` and supports threading for performance.
Sources: [yfinance/multi.py:28-235]()

## 4. Discovery: Search and Lookup

These classes are used to discover symbols and find information about financial instruments when the exact ticker symbol might not be known.

For details, see [Search and Lookup Functionality](#4.3).

*   **`Search`**: Performs full-text queries against Yahoo Finance, returning matching quotes and related news articles.
*   **`Lookup`**: Provides a targeted search filtered by asset type (e.g., Equity, ETF, Mutual Fund).

Sources: [yfinance/search.py:23-30](), [yfinance/lookup.py:24-30]()

## 5. Market, Sector, and Industry Data

These components provide aggregate data beyond individual tickers, allowing for top-down market analysis. They are defined in the `domain` sub-package.

For details, see [Market, Sector, and Industry Data](#4.4).

```mermaid
classDiagram
    class DomainBase {
        +name: str
        +get_info()
        +get_key_statistics()
    }
    class Market {
        +get_summary()
    }
    class Sector {
        +get_top_companies()
    }
    class Industry {
        +get_top_companies()
    }
    Market --|> DomainBase
    Sector --|> DomainBase
    Industry --|> DomainBase
```
Sources: [yfinance/domain/market.py:34-40](), [yfinance/domain/sector.py:32-35](), [yfinance/domain/industry.py:33-35]()

## 6. Screener System

The Screener system allows users to filter the market using complex queries. It includes builder classes for different instrument types and a central execution function.

For details, see [Screener System](#4.5).

*   **`EquityQuery`**, **`FundQuery`**, **`ETFQuery`**: Specialized query builders.
*   **`screen()`**: The execution function that processes queries and returns results.
*   **`PREDEFINED_SCREENER_QUERIES`**: A set of constant query strings for common market filters.

Sources: [yfinance/screener/screener.py:39-40](), [yfinance/screener/query.py:38-40]()

## 7. Live Data Streaming

For real-time updates, yfinance exposes WebSocket interfaces that decode Yahoo's protobuf-encoded pricing messages into Python dictionaries.

For details, see [Live Data Streaming](#4.6).

*   **`WebSocket`**: Standard synchronous WebSocket client.
*   **`AsyncWebSocket`**: `asyncio`-compatible client for high-concurrency applications.
*   **`Tickers.proxy.live()`**: An interface to start a stream for a specific set of symbols.

Sources: [yfinance/live.py:29-30](), [yfinance/tickers.py:110-115]()

## 8. Data Flow: UI to Scrapers

This diagram illustrates how the UI components bridge the gap between user requests and the internal scraping logic and data retrieval layer.

**UI to Code Entity Mapping**

```mermaid
flowchart LR
    subgraph "User Interface (UI) Space"
        T["yf.Ticker"]
        D["yf.download"]
        S["yf.screen"]
    end

    subgraph "Internal Code Entities"
        TB["TickerBase"]
        PH["PriceHistory"]
        QS["QuoteSummary"]
        YFD["YfData singleton"]
    end

    T --> TB
    TB --> PH
    TB --> QS
    D --> YFD
    S --> YFD
    PH --> YFD
    QS --> YFD
```
Sources: [yfinance/ticker.py:33-40](), [yfinance/base.py:28-35](), [yfinance/data.py:36-40]()

---

# Page: Ticker Class

# Ticker Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/test_ticker.py](tests/test_ticker.py)
- [yfinance/base.py](yfinance/base.py)
- [yfinance/exceptions.py](yfinance/exceptions.py)
- [yfinance/scrapers/history.py](yfinance/scrapers/history.py)
- [yfinance/ticker.py](yfinance/ticker.py)
- [yfinance/utils.py](yfinance/utils.py)

</details>



## Purpose and Scope

The `Ticker` class is the primary user-facing interface for accessing financial data for individual securities in `yfinance`. It provides a comprehensive API for retrieving historical prices, financial statements, company information, analyst data, and options chains for any tradeable symbol supported by Yahoo Finance.

Inheriting from `TickerBase` [yfinance/ticker.py:33](), it extends the base functionality with specialized options trading methods and an extensive suite of properties that wrap scraper-delegated methods.

## Class Overview and Architecture

The `Ticker` class acts as a high-level orchestrator. While `TickerBase` manages the initialization of scrapers like `Quote`, `Fundamentals`, and `PriceHistory` [yfinance/base.py:115-120](), the `Ticker` class provides the Pythonic property interface (`.info`, `.history`, `.calendar`) that users interact with.

### Class Hierarchy

The following diagram illustrates the relationship between the user-facing `Ticker` and its internal base class.

**Diagram: Ticker Class Hierarchy**
```mermaid
classDiagram
    class TickerBase {
        +ticker: str
        +session: Session
        +_data: YfData
        +history()
        +get_info()
        +get_fundamentals()
        +get_mutualfund_holders()
    }
    
    class Ticker {
        +_expirations: dict
        +_underlying: dict
        +__init__(ticker, session)
        +option_chain(date, tz)
        +_download_options(date)
        +_options2df(opt, tz)
        +info: dict
        +calendar: dict
        +fast_info: FastInfo
        +income_stmt: DataFrame
    }
    
    TickerBase <|-- Ticker
    
    note for Ticker "Adds options chain logic\nand 50+ convenience properties"
    note for TickerBase "Handles scraper initialization\nand timezone/ISIN lookups"
```
Sources: [yfinance/ticker.py:33-37](), [yfinance/base.py:54-125]()

### Natural Language to Code Entity Space: Data Flow
This diagram maps common financial queries to the specific code entities responsible for fulfilling them.

**Diagram: Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Q1["'What is the P/E ratio?'"]
        Q2["'Show me the Balance Sheet'"]
        Q3["'When is the next earnings?'"]
        Q4["'Get Apple's call options'"]
    end

    subgraph "Code Entity Space"
        E1["Ticker.info"]
        E2["Ticker.get_balance_sheet()"]
        E3["Ticker.calendar"]
        E4["Ticker.option_chain()"]
        
        S1["Quote Scraper"]
        S2["Fundamentals Scraper"]
        S3["Ticker.get_calendar()"]
    end

    Q1 --> E1 --> S1
    Q2 --> E2 --> S2
    Q3 --> E3 --> S3
    Q4 --> E4
```
Sources: [yfinance/ticker.py:158-174](), [yfinance/base.py:118-119]()

## Initialization

The `Ticker` constructor accepts a ticker symbol and an optional session.

```python
def __init__(self, ticker, session=None):
    super(Ticker, self).__init__(ticker, session=session)
    self._expirations = {}
    self._underlying  = {}
```
Sources: [yfinance/ticker.py:34-37]()

### Ticker Input Handling
The class supports multiple input formats via `TickerBase`:
1.  **Standard Symbol**: e.g., `"AAPL"`.
2.  **MIC Tuple**: e.g., `('OR', 'XPAR')`, which is converted to a Yahoo-compatible suffix (e.g., `OR.PA`) using `_MIC_TO_YAHOO_SUFFIX` [yfinance/base.py:68-81]().
3.  **ISIN**: If an ISIN is provided, the class performs a lookup via `cache.get_isin_cache()` or `utils.get_ticker_by_isin()` to resolve the symbol [yfinance/base.py:103-112]().

## Options Trading Functionality

Unlike fundamental data which is delegated to `TickerBase`, options logic resides directly in the `Ticker` class.

### Options Chain Retrieval
The `option_chain(date, tz)` method returns a `namedtuple` containing `calls`, `puts`, and `underlying` data [yfinance/ticker.py:83-105]().

1.  **Discovery**: If `date` is `None`, it fetches the first available expiration [yfinance/ticker.py:85]().
2.  **Validation**: If a specific `date` is requested, it ensures the date exists in the `_expirations` cache [yfinance/ticker.py:89-92]().
3.  **Parsing**: Data is fetched from the `/v7/finance/options/` endpoint [yfinance/ticker.py:44-46]() and converted to DataFrames via `_options2df()` [yfinance/ticker.py:60-81]().

### Options DataFrame Schema
The `_options2df` method enforces a standard set of columns including `contractSymbol`, `strike`, `lastPrice`, `impliedVolatility`, and `inTheMoney` [yfinance/ticker.py:61-75]().

## Financial Data and Analyst Properties

The `Ticker` class exposes dozens of properties. These are thin wrappers around `TickerBase` methods to provide a "lazy-loading" attribute-based API.

### Key Property Categories

| Category | Properties | Source Method |
| :--- | :--- | :--- |
| **Corporate Actions** | `dividends`, `splits`, `actions`, `capital_gains` | `get_dividends()`, etc. [yfinance/ticker.py:138-151]() |
| **Holders** | `major_holders`, `institutional_holders`, `mutualfund_holders` | `get_major_holders()`, etc. [yfinance/ticker.py:114-123]() |
| **Fundamentals** | `income_stmt`, `balance_sheet`, `cash_flow` | `get_income_stmt()`, etc. [yfinance/ticker.py:201-255]() |
| **Analyst Data** | `recommendations`, `upgrades_downgrades`, `analyst_price_targets` | `get_recommendations()`, etc. [yfinance/ticker.py:181-190]() |
| **Metadata** | `info`, `fast_info`, `calendar`, `news` | `get_info()`, etc. [yfinance/ticker.py:158-174]() |

### Backward Compatibility (Aliases)
To maintain support for older versions of the library, `yfinance` includes several alias properties:
*   `financials` and `incomestmt` both point to `income_stmt` [yfinance/ticker.py:213-228]().
*   `balancesheet` points to `balance_sheet` [yfinance/ticker.py:241]().
*   `cashflow` points to `cash_flow` [yfinance/ticker.py:255]().

## Fund-Specific Data

For ETFs and Mutual Funds, the `funds_data` property provides access to a `FundsData` object [yfinance/ticker.py:328](). This object handles fund-specific scrapers for holdings, sector weights, and asset allocation, which are initialized in `TickerBase` as `_funds_data` [yfinance/base.py:120]().

## Implementation Details: Lazy Loading

The `Ticker` class utilizes a lazy-loading strategy to minimize network overhead. Scrapers are initialized in the constructor but do not fetch data until a property is accessed.

**Diagram: Lazy Loading Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant T as Ticker Instance
    participant S as Scraper (Quote/Fundamentals)
    participant D as YfData (Network)

    U->>T: ticker.info
    T->>T: get_info()
    T->>S: scraper.get_info()
    alt Data not in cache
        S->>D: cache_get(url)
        D->>D: Fetch from Yahoo API
        D-->>S: JSON Response
    else Data in cache
        S-->>T: Cached Dictionary
    end
    T-->>U: dict
```
Sources: [yfinance/base.py:133-136](), [yfinance/ticker.py:159](), [yfinance/scrapers/quote.py]() (implied by delegation).

## Summary of Methods

| Method | Description |
| :--- | :--- |
| `history(*args, **kwargs)` | Fetches historical OHLCV data. Delegates to `PriceHistory` [yfinance/base.py:128-129](). |
| `option_chain(date)` | Retrieves the options chain for a specific expiration [yfinance/ticker.py:83](). |
| `get_isin()` | Returns the ISIN for the ticker [yfinance/ticker.py:111](). |
| `get_news()` | Returns a list of recent news items [yfinance/base.py:88](). |

Sources: [yfinance/ticker.py:33-329](), [yfinance/base.py:54-130]()

---

# Page: Working with Multiple Tickers

# Working with Multiple Tickers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_download_concurrency.py](tests/test_download_concurrency.py)
- [tests/test_multi.py](tests/test_multi.py)
- [yfinance/multi.py](yfinance/multi.py)
- [yfinance/shared.py](yfinance/shared.py)
- [yfinance/tickers.py](yfinance/tickers.py)

</details>



## Purpose and Scope

This document covers yfinance's multi-ticker functionality, which enables efficient downloading and processing of historical price data for multiple securities simultaneously. The system provides both concurrent and sequential processing modes, automatic data alignment, and comprehensive error handling for bulk operations. 

Recent updates have improved thread safety by moving from global shared state to a per-call context object `_DownloadCtx`, ensuring that concurrent calls to `download()` do not leak data between one another.

For single ticker operations, see [Ticker Class](4.1). For live streaming of multiple tickers, see [Live Data Streaming](4.6). For underlying historical data mechanics, see [Historical Price Data](5.1).

## Core Components

The multi-ticker system consists of two primary interfaces: the standalone `download()` function and the `Tickers` class wrapper.

### The download() Function

The `download()` function in `yfinance/multi.py` serves as the main entry point for multi-ticker operations. It initializes a `_DownloadCtx` to manage state for the duration of the call. [yfinance/multi.py:55-59]().

**Natural Language to Code Entity Space: download() Logic**
```mermaid
graph TB
    A["download() yfinance/multi.py:55"] --> B["_DownloadCtx yfinance/multi.py:41"]
    B --> C["_download_impl() yfinance/multi.py:120"]
    C --> D["ISIN Handling yfinance/multi.py:145"]
    D --> E{"Threading Enabled? yfinance/multi.py:157"}
    E -->|Yes| F["_download_one_threaded() yfinance/multi.py:274"]
    E -->|No| G["_download_one() yfinance/multi.py:262"]
    F --> H["ctx.dfs yfinance/multi.py:47"]
    G --> H
    H --> I["_realign_dfs() yfinance/multi.py:238"]
    I --> J["pandas.concat() yfinance/multi.py:217"]
    J --> K["Final DataFrame"]
    
    L["ProgressBar yfinance/utils.py"] --> F
    L --> G
```

The function accepts ticker symbols as strings, lists, or comma-separated values and processes them through a standardized pipeline. Key parameters include threading control, data alignment options, and various Yahoo Finance API settings.

*Sources: [yfinance/multi.py:41-117](), [yfinance/multi.py:120-152]()*

### The Tickers Class

The `Tickers` class in `yfinance/tickers.py` provides an object-oriented interface for working with multiple tickers, maintaining individual `Ticker` objects while offering batch operations. [yfinance/tickers.py:30-40]().

**Natural Language to Code Entity Space: Tickers Class**
```mermaid
graph LR
    A["Tickers.__init__() yfinance/tickers.py:35"] --> B["Individual Ticker Objects yfinance/ticker.py"]
    B --> C["self.tickers Dictionary yfinance/tickers.py:39"]
    C --> D["YfData Session yfinance/data.py"]
    
    E["Tickers.history() yfinance/tickers.py:50"] --> F["multi.download() yfinance/multi.py:55"]
    G["Tickers.download() yfinance/tickers.py:63"] --> F
    H["Tickers.news() yfinance/tickers.py:92"] --> I["Aggregated News"]
    J["Tickers.live() yfinance/tickers.py:95"] --> K["WebSocket Instance yfinance/live.py"]
```

The class maintains a dictionary of `Ticker` objects indexed by symbol, enabling both batch operations and individual ticker access. It also supports live data streaming through WebSocket integration. [yfinance/tickers.py:83-85]().

*Sources: [yfinance/tickers.py:30-101]()*

## Processing Modes

### Concurrent Processing

When `threads=True`, the system uses the `multitasking` library to download multiple tickers simultaneously. The number of threads is capped at `cpu_count() * 2`. [yfinance/multi.py:157-160]().

```mermaid
sequenceDiagram
    participant Main as "_download_impl (multi.py)"
    participant Pool as "multitasking Pool"
    participant T1 as "_download_one_threaded (Thread 1)"
    participant T2 as "_download_one_threaded (Thread 2)"
    participant Ctx as "_DownloadCtx (multi.py)"

    Main->>Pool: "set_max_threads() yfinance/multi.py:160"
    Main->>T1: "Invoke Ticker 1"
    Main->>T2: "Invoke Ticker 2"
    
    T1->>Ctx: "Update ctx.dfs yfinance/multi.py:285"
    T2->>Ctx: "Update ctx.dfs yfinance/multi.py:285"
    
    Main->>Main: "Wait loop yfinance/multi.py:168"
    Main->>Ctx: "Retrieve all results"
```

Debug logging automatically disables threading to prevent interleaved log messages and ensure sequential execution for easier troubleshooting. [yfinance/multi.py:130-134]().

*Sources: [yfinance/multi.py:130-134](), [yfinance/multi.py:157-172]()*

### Sequential Processing

Sequential mode processes tickers one at a time using `_download_one`. This is used when `threads=False` or when debug logging is active. [yfinance/multi.py:174-181]().

*Sources: [yfinance/multi.py:174-181]()*

## Thread Safety and Context Management

To prevent data contamination between concurrent `download()` calls, the library uses the `_DownloadCtx` class. This class encapsulates all state for a single download operation, including DataFrames, errors, and progress bars. [yfinance/multi.py:41-52]().

| Attribute | Purpose |
|-----------|---------|
| `dfs` | Stores downloaded DataFrames for the current call |
| `errors` | Tracks download errors for specific tickers |
| `tracebacks` | Stores exception tracebacks for debugging |
| `isins` | ISIN to ticker mapping for the current call |
| `lock` | `threading.Lock` to protect internal dict mutation |

*Sources: [yfinance/multi.py:41-52](), [tests/test_multi.py:13-60]()*

## Data Alignment and Merging

### Data Realignment

When DataFrames have misaligned indices (e.g., different timezones or trading holidays), `_realign_dfs()` standardizes them to a common index. [yfinance/multi.py:238-259]().

```mermaid
graph TB
    A["Identify Longest Index yfinance/multi.py:244"] --> B["Create Common Index yfinance/multi.py:247"]
    B --> C["Realign Each DataFrame yfinance/multi.py:252"]
    C --> D["Remove Duplicates yfinance/multi.py:254"]
    D --> E["Drop NaN Rows yfinance/multi.py:257"]
```

*Sources: [yfinance/multi.py:238-259]()*

### Final Data Assembly

After downloads complete, the system concatenates all DataFrames. If `group_by='column'`, the index levels are swapped to prioritize the OHLCV columns over the ticker names. [yfinance/multi.py:217-235]().

*Sources: [yfinance/multi.py:217-235]()*

## Error Handling and Logging

The system aggregates errors by message to avoid log spam. If multiple tickers fail for the same reason (e.g., "Data not found"), they are reported as a single block. [yfinance/multi.py:182-198]().

*   **Error Aggregation**: Groups tickers by error string. [yfinance/multi.py:188-191]().
*   **Traceback Logging**: Stores full tracebacks in `ctx.tracebacks` and logs them at the DEBUG level. [yfinance/multi.py:202-210]().

*Sources: [yfinance/multi.py:182-210]()*

## Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tickers` | `str, list` | Required | Ticker symbols or space/comma separated string |
| `threads` | `bool, int` | `True` | Enable threading or specify thread count |
| `group_by` | `str` | `'column'` | Group result by 'ticker' or 'column' |
| `actions` | `bool` | `False` | Download dividends and stock splits |
| `repair` | `bool` | `False` | Detect and fix currency unit mixups |
| `multi_level_index` | `bool` | `True` | Return MultiIndex DataFrame |

*Sources: [yfinance/multi.py:55-109]()*

## ISIN Support

The system automatically detects ISIN codes and converts them to Yahoo Tickers. [yfinance/multi.py:145-149]().

```mermaid
graph LR
    A["Input: ISIN"] --> B["utils.is_isin()"]
    B --> C["utils.get_ticker_by_isin()"]
    C --> D["Store in ctx.isins"]
    D --> E["Process as Ticker"]
    E --> F["Rename in Final Output yfinance/multi.py:228"]
```

*Sources: [yfinance/multi.py:145-150](), [yfinance/multi.py:228-230]()*

---

# Page: Search and Lookup Functionality

# Search and Lookup Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/examples/lookup.py](doc/source/reference/examples/lookup.py)
- [doc/source/reference/examples/search.py](doc/source/reference/examples/search.py)
- [doc/source/reference/yfinance.search.rst](doc/source/reference/yfinance.search.rst)
- [tests/test_lookup.py](tests/test_lookup.py)
- [tests/test_search.py](tests/test_search.py)
- [yfinance/lookup.py](yfinance/lookup.py)
- [yfinance/search.py](yfinance/search.py)

</details>



This document covers the search and discovery capabilities in `yfinance`, which allow users to find financial instruments and related information without knowing exact ticker symbols. The functionality is provided through two main classes: `Search` for general full-text queries and `Lookup` for structured ticker discovery by instrument type.

## Overview

The search and lookup system provides two complementary approaches to financial instrument discovery:

- **Search**: General-purpose search that returns quotes, news articles, research reports, and navigation links. It is designed for full-text queries like company names [yfinance/search.py:31-52]().
- **Lookup**: Structured lookup that filters results by specific instrument types (stocks, ETFs, mutual funds, etc.) and returns results as `pandas.DataFrame` objects [yfinance/lookup.py:34-43]().

Both classes leverage Yahoo Finance's search APIs and integrate with the core `YfData` system for caching and session management [yfinance/search.py:54-55](), [yfinance/lookup.py:47-48]().

Sources: [yfinance/search.py:31-55](), [yfinance/lookup.py:34-48]()

## Architecture and Data Flow

### Class Relationships

The following diagram maps the relationship between the UI classes and the underlying data infrastructure.

```mermaid
graph TB
    subgraph "User Interface (UI) Space"
        Search["Search Class"]
        Lookup["Lookup Class"]
    end
    
    subgraph "Code Entity Space"
        YfData["YfData Singleton"]
        SearchAPI["_BASE_URL_/v1/finance/search"]
        LookupAPI["_QUERY1_URL_/v1/finance/lookup"]
    end
    
    subgraph "Data Structures"
        SearchResults["Lists: _quotes, _news, _research"]
        LookupResults["pandas.DataFrame"]
    end
    
    Search --> YfData
    Lookup --> YfData
    YfData --> SearchAPI
    YfData --> LookupAPI
    SearchAPI --> SearchResults
    LookupAPI --> LookupResults
    
    Search -.-> SearchResults
    Lookup -.-> LookupResults
```

Sources: [yfinance/search.py:54-55](), [yfinance/lookup.py:47-48](), [yfinance/const.py:26-27](), [yfinance/data.py:1-20]()

### Request Processing Flow

The following diagram illustrates how a search request moves from the high-level class through the data layer to the Yahoo Finance endpoints.

```mermaid
sequenceDiagram
    participant User
    participant Entity["Search or Lookup Instance"]
    participant YfData["YfData (Data Layer)"]
    participant YahooAPI["Yahoo Finance Endpoint"]
    
    User->>Entity: Initialize(query, session)
    Entity->>YfData: cache_get() or get()
    
    alt Data in Cache
        YfData-->>Entity: Return Cached Response
    else Cache Miss
        YfData->>YahooAPI: HTTP GET (with params)
        YahooAPI-->>YfData: JSON Data
        YfData-->>Entity: Return JSON Response
    end
    
    Entity->>Entity: _parse_response() or data.json()
    Entity-->>User: Return List or DataFrame
```

Sources: [yfinance/search.py:80-113](), [yfinance/lookup.py:58-94]()

## Search Class

The `Search` class provides comprehensive search functionality that returns multiple types of results from a single query.

### Initialization and Configuration

The `Search` class accepts extensive configuration options to tune the breadth of the search:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | str | Required | Search query (ticker symbol or company name) |
| `max_results` | int | 8 | Maximum stock quotes to return |
| `news_count` | int | 8 | Number of news articles to include |
| `lists_count` | int | 8 | Number of lists to include |
| `include_cb` | bool | True | Include the company breakdown |
| `include_nav_links` | bool | False | Include the navigation links |
| `include_research` | bool | False | Include the research reports |
| `enable_fuzzy_query` | bool | False | Enable fuzzy search for typos |

Sources: [yfinance/search.py:32-52]()

### API Parameters and Endpoints

The `search()` method maps internal attributes to Yahoo Finance API parameters.

```mermaid
graph LR
    subgraph "Search Object Attributes"
        Q["self.query"]
        MC["self.max_results"]
        NC["self.news_count"]
        FZ["self.enable_fuzzy_query"]
    end
    
    subgraph "Yahoo API GET Parameters"
        ParamQ["q"]
        ParamQC["quotesCount"]
        ParamNC["newsCount"]
        ParamFZ["enableFuzzyQuery"]
        ParamQID["quotesQueryId: tss_match_phrase_query"]
    end
    
    Q --> ParamQ
    MC --> ParamQC
    NC --> ParamNC
    FZ --> ParamFZ
    
    ParamQ --> API["v1/finance/search"]
    ParamQC --> API
    ParamNC --> API
    ParamFZ --> API
    ParamQID --> API
```

Sources: [yfinance/search.py:84-98]()

### Result Access Patterns

Results are stored as internal lists and exposed via properties:

- `quotes`: Filtered list containing only results with a `"symbol"` key [yfinance/search.py:115-115]().
- `news`: List of news articles from the `news` key [yfinance/search.py:116-116]().
- `research`: List of research reports [yfinance/search.py:118-118]().
- `all`: A dictionary aggregating `quotes`, `news`, `lists`, `research`, and `nav` [yfinance/search.py:121-122]().

Sources: [yfinance/search.py:127-159]()

## Lookup Class

The `Lookup` class provides specialized discovery of financial instruments by type, returning `pandas.DataFrame` objects.

### Supported Instrument Types

The class supports several types defined in `LOOKUP_TYPES` [yfinance/lookup.py:31-31]():

- `equity` (Stock)
- `mutualfund`
- `etf`
- `index`
- `future`
- `currency`
- `cryptocurrency`

### API Integration and Caching

The `Lookup` class implements an internal cache `self._cache` [yfinance/lookup.py:56-56]() keyed by a tuple of `(lookup_type, count)` [yfinance/lookup.py:59-61](). This prevents redundant network calls if the user requests the same lookup type multiple times for the same query.

The primary endpoint used is `_QUERY1_URL_/v1/finance/lookup` [yfinance/lookup.py:63-63]().

### Response Processing

The `_parse_response` method handles the conversion of nested JSON into a flat DataFrame:

1. Navigates to `finance -> result[0] -> documents` [yfinance/lookup.py:98-101]().
2. Converts the list of documents to a `pd.DataFrame` [yfinance/lookup.py:102-102]().
3. Sets the `"symbol"` column as the index [yfinance/lookup.py:105-105]().

Sources: [yfinance/lookup.py:97-105]()

## Implementation Details

### Error Handling

Both classes utilize `YfData` to fetch content and perform validation on the response:

- **Service Downtime**: If the response contains "Will be right back", a `YFDataException` is raised [yfinance/search.py:103-104](), [yfinance/lookup.py:78-79]().
- **JSON Parsing**: Faulty JSON data is logged, and an empty dictionary is returned if `hide_exceptions` is enabled [yfinance/search.py:107-111](), [yfinance/lookup.py:81-86]().
- **API Errors**: The `Lookup` class specifically checks for an `error` key within the `finance` object and raises a `YFDataException` if found [yfinance/lookup.py:89-91]().

Sources: [yfinance/search.py:102-111](), [yfinance/lookup.py:77-91]()

### Data Access Methods (Lookup)

The `Lookup` class provides two ways to access data for each instrument type:

1. **Methods**: `get_stock(count=25)`, `get_etf(count=25)`, etc., allowing for custom result counts [yfinance/lookup.py:119-180]().
2. **Properties**: `stock`, `etf`, etc., which default to 25 results [yfinance/lookup.py:188-212]().

Sources: [yfinance/lookup.py:107-225]()

## Usage Examples

### Search Usage
```python
import yfinance as yf
# Search for Apple, including research reports
search = yf.Search("Apple", max_results=10, include_research=True)
quotes = search.quotes
news = search.news
research = search.research
```
Sources: [doc/source/reference/examples/search.py:1-10](), [tests/test_search.py:29-43]()

### Lookup Usage
```python
import yfinance as yf
lookup = yf.Lookup("Gold")
# Get up to 100 stocks matching "Gold"
stocks = lookup.get_stock(count=100)
# Use property for default count (25) of ETFs
etfs = lookup.etf
```
Sources: [doc/source/reference/examples/lookup.py:1-17](), [tests/test_lookup.py:19-36]()

---

# Page: Market, Sector, and Industry Data

# Market, Sector, and Industry Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/examples/market.py](doc/source/reference/examples/market.py)
- [doc/source/reference/yfinance.market.rst](doc/source/reference/yfinance.market.rst)
- [doc/source/reference/yfinance.sector_industry.rst](doc/source/reference/yfinance.sector_industry.rst)
- [tests/test_market.py](tests/test_market.py)
- [tests/test_sector_region.py](tests/test_sector_region.py)
- [yfinance/domain/domain.py](yfinance/domain/domain.py)
- [yfinance/domain/industry.py](yfinance/domain/industry.py)
- [yfinance/domain/market.py](yfinance/domain/market.py)
- [yfinance/domain/sector.py](yfinance/domain/sector.py)
- [yfinance/scrapers/funds.py](yfinance/scrapers/funds.py)

</details>



This document details the `Market`, `Sector`, and `Industry` classes in `yfinance`, which provide functionality for accessing market-level data, sector information, and industry-specific information from Yahoo Finance. These components allow users to check market status, get market summaries, analyze sector performance, examine industry trends, and access related financial data across different markets worldwide.

## Overview

The Market, Sector, and Industry components provide a hierarchical approach to examining financial markets at different levels of granularity:

- **Market**: Examines entire financial markets (e.g., US, Europe) with trading status and summary data.
- **Sector**: Analyzes specific economic sectors with top companies, ETFs, mutual funds, and industry breakdowns.
- **Industry**: Focuses on particular industries within sectors, including top performing and growth companies.

All three classes interact with the `YfData` singleton for network requests. `Sector` and `Industry` inherit from a common `Domain` base class [yfinance/domain/domain.py:11-15]() that provides shared functionality for data fetching and parsing.

### Code Entity Relationship
The following diagram maps the natural language concepts to the specific code entities implemented in the `yfinance/domain/` directory.

```mermaid
classDiagram
    class Domain {
        <<abstract>>
        +String _key
        +YfData _data
        +_fetch(url)
        +_ensure_fetched(attr)
        +_parse_and_assign_common(data)
    }
    
    class Market {
        +String market
        +status() property
        +summary() property
        -_fetch_json(url, params)
        -_parse_data()
    }
    
    class Sector {
        +top_etfs() property
        +top_mutual_funds() property
        +industries() property
        -_fetch_and_parse()
    }
    
    class Industry {
        +sector_key() property
        +top_performing_companies() property
        +top_growth_companies() property
        -_fetch_and_parse()
    }
    
    Domain <|-- Sector
    Domain <|-- Industry
    Market ..> YfData : "uses cache_get"
    Domain ..> YfData : "uses get_raw_json"
```
Sources: [yfinance/domain/market.py:28-42](), [yfinance/domain/sector.py:12-36](), [yfinance/domain/industry.py:12-34](), [yfinance/domain/domain.py:11-31]()

## Domain Base Class Architecture

The `Domain` class implements a lazy-loading strategy. It uses `_ensure_fetched()` to check if data has been populated before returning property values [yfinance/domain/domain.py:191-200](). If the internal attribute is `None`, it triggers the abstract method `_fetch_and_parse()`, which must be implemented by children [yfinance/domain/domain.py:184-189]().

### Common Domain Attributes
The base class provides several properties common to both Sectors and Industries:
- `name`: The display name of the entity [yfinance/domain/domain.py:50-58]().
- `symbol`: The ticker symbol representing the aggregate entity [yfinance/domain/domain.py:61-69]().
- `ticker`: Returns a `Ticker` object for the entity's symbol [yfinance/domain/domain.py:72-80]().
- `top_companies`: A `pandas.DataFrame` of leading companies in that domain [yfinance/domain/domain.py:94-102]().

Sources: [yfinance/domain/domain.py:11-200]()

## Market Class

The `Market` class serves as the primary interface for accessing market-level trading status and summary data. Unlike `Sector` and `Industry`, it does not inherit from `Domain`.

### Implementation Details
- **Initialization**: Validates the input against the `MarketRegion` enum [yfinance/domain/market.py:30-36]().
- **Data Fetching**: The `_parse_data()` method fetches from two distinct v6 endpoints: `marketSummary` and `markettime` [yfinance/domain/market.py:68-86]().
- **Caching**: Uses `self._data.cache_get` to retrieve data, respecting the configured timeout [yfinance/domain/market.py:48-48]().

### Available Markets
Yahoo Finance categorizes data into several major market identifiers defined in `MarketRegion` [yfinance/domain/market.py:11-25]():
- **Geographic**: `US`, `GB`, `ASIA`, `EUROPE`.
- **Asset Class**: `RATES`, `COMMODITIES`, `CURRENCIES`, `CRYPTOCURRENCIES`.

Sources: [yfinance/domain/market.py:11-86](), [doc/source/reference/yfinance.market.rst:26-41]()

### Market Data Flow
This diagram illustrates the flow from a user request to the specific Yahoo Finance API endpoints.

```mermaid
sequenceDiagram
    participant App as "User Script"
    participant M as "Market('US')"
    participant D as "YfData.cache_get()"
    participant API as "query1.finance.yahoo.com"

    App->>M: .status
    M->>M: _parse_data()
    M->>D: fetch v6/finance/quote/marketSummary
    D->>API: GET request
    API-->>D: JSON Response
    M->>D: fetch v6/finance/markettime
    D->>API: GET request
    API-->>D: JSON Response
    M->>M: Parse ISO dates & timezone
    M-->>App: Dict (open, close, tz, etc.)
```
Sources: [yfinance/domain/market.py:59-130](), [yfinance/domain/market.py:135-137]()

## Sector Class

The `Sector` class provides analysis for broad economic categories. It targets the `v1/finance/sectors` endpoint [yfinance/domain/sector.py:33-33]().

### Key Features
- **Top Funds**: Exposes `top_etfs` and `top_mutual_funds` as dictionaries of `{symbol: name}` [yfinance/domain/sector.py:48-67]().
- **Industries**: The `industries` property returns a `pandas.DataFrame` containing the key, name, symbol, and market weight for all industries within that sector [yfinance/domain/sector.py:71-81]().
- **Region Scoping**: Supports a `region` parameter (e.g., "GB", "DE") to filter top companies and funds by geography [yfinance/domain/sector.py:18-25]().

Sources: [yfinance/domain/sector.py:12-156]()

## Industry Class

The `Industry` class focuses on specific niches (e.g., "software-infrastructure"). It targets the `v1/finance/industries` endpoint [yfinance/domain/industry.py:28-28]().

### Key Features
- **Hierarchical Links**: Provides `sector_key` and `sector_name` to navigate back to the parent sector [yfinance/domain/industry.py:45-64]().
- **Company Performance**: Returns DataFrames for `top_performing_companies` (ranked by YTD return) and `top_growth_companies` (ranked by growth estimates) [yfinance/domain/industry.py:67-86]().
- **Data Parsing**: Internal methods `_parse_top_performing_companies` and `_parse_top_growth_companies` handle the transformation of raw JSON into Pandas DataFrames [yfinance/domain/industry.py:88-129]().

Sources: [yfinance/domain/industry.py:12-157]()

## ETF and Mutual Fund Integration

While `Sector` provides high-level lists of top funds, the `FundsData` scraper (found in `yfinance/scrapers/funds.py`) provides the deep-dive analysis for those specific symbols.

### FundsData Capabilities
When a sector returns a list of top ETFs, those tickers can be analyzed for:
- **Sector Weightings**: Allocation of the fund across different sectors [yfinance/scrapers/funds.py:155-163]().
- **Holdings**: Access to `top_holdings`, `equity_holdings`, and `bond_holdings` [yfinance/scrapers/funds.py:107-141]().
- **Operations**: Expense ratios and fund strategy [yfinance/scrapers/funds.py:83-92]().

Sources: [yfinance/scrapers/funds.py:12-163]()

## Error Handling

- **Market Down**: If the API returns "Will be right back", `Market` raises `YFDataException` [yfinance/domain/market.py:49-50]().
- **Market Status Mismatch**: Yahoo's `markettime` endpoint often ignores the `market` parameter and returns U.S. data. `Market` detects this and returns `None` for non-US status to avoid misleading users [yfinance/domain/market.py:103-111]().
- **Missing Data**: If data parsing fails, the classes log errors via `get_yf_logger()` and suppress exceptions unless `YfConfig.debug.hide_exceptions` is set to `False` [yfinance/domain/sector.py:148-151](), [yfinance/domain/industry.py:149-152]().

Sources: [yfinance/domain/market.py:47-58](), [yfinance/domain/sector.py:138-156](), [yfinance/domain/industry.py:137-157]()

---

# Page: Screener System

# Screener System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/yfinance.functions.rst](doc/source/reference/yfinance.functions.rst)
- [doc/source/reference/yfinance.screener.rst](doc/source/reference/yfinance.screener.rst)
- [tests/test_screener.py](tests/test_screener.py)
- [yfinance/const.py](yfinance/const.py)
- [yfinance/data.py](yfinance/data.py)
- [yfinance/scrapers/analysis.py](yfinance/scrapers/analysis.py)
- [yfinance/scrapers/holders.py](yfinance/scrapers/holders.py)
- [yfinance/screener/__init__.py](yfinance/screener/__init__.py)
- [yfinance/screener/query.py](yfinance/screener/query.py)
- [yfinance/screener/screener.py](yfinance/screener/screener.py)

</details>



The Screener System provides equity and fund filtering capabilities through Yahoo Finance's screening APIs. It supports both predefined screening queries and custom query building using structured filters for market cap, price ratios, performance metrics, and other financial criteria.

For search and discovery of instruments, see [Search and Lookup Functionality](yfinance/search.py). For fundamental data accessed by individual tickers, see [Ticker Class](yfinance/base.py).

## Architecture Overview

The screener system operates through two distinct API pathways and uses a query builder pattern for constructing filters.

### Core Components

```mermaid
graph TB
    subgraph "User Interface"
        A["screen()"] --> B{"Query Type?"}
    end
    
    subgraph "Query Builders"
        C["EquityQuery"]
        D["FundQuery"] 
        E["ETFQuery"]
        QB["QueryBase"]
        C --> QB
        D --> QB
        E --> QB
    end
    
    subgraph "Predefined Queries"
        F["PREDEFINED_SCREENER_QUERIES"]
        G["aggressive_small_caps"]
        H["day_gainers"]
        I["most_actives"]
        F --> G
        F --> H
        F --> I
    end
    
    subgraph "API Endpoints"
        J["_PREDEFINED_URL_"]
        K["_SCREENER_URL_"]
    end
    
    subgraph "Data Layer"
        L["YfData"]
    end
    
    B -->|"String"| F
    B -->|"Query Object"| C
    B -->|"Query Object"| D
    B -->|"Query Object"| E
    
    F --> J
    C --> K
    D --> K
    E --> K
    
    J --> L
    K --> L
```

**System Architecture Diagram**

The screener system uses a dual-path architecture where predefined queries route through Yahoo's predefined screener API while custom queries use the general screener API with structured query payloads.

Sources: [yfinance/screener/screener.py:15-52](), [yfinance/screener/query.py:15-45]()

### Query Construction Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base"
        A["QueryBase"]
    end
    
    subgraph "Concrete Implementations" 
        B["EquityQuery"]
        C["FundQuery"]
        D["ETFQuery"]
    end
    
    subgraph "Operators"
        OP1["'EQ' (equals)"]
        OP2["'IS-IN' (in list)"]
        OP3["'BTWN' (between)"]
        OP4["'GT'/'LT' (comparison)"]
        OP5["'AND'/'OR' (logical)"]
    end
    
    subgraph "Validation Constants"
        I["EQUITY_SCREENER_FIELDS"]
        J["FUND_SCREENER_FIELDS"]
        K["ETF_SCREENER_FIELDS"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> OP1
    B --> OP2
    C --> OP3
    D --> OP4
    
    B --> I
    C --> J
    D --> K
```

**Query Builder Class Hierarchy**

The query system uses inheritance where `EquityQuery`, `FundQuery`, and `ETFQuery` extend `QueryBase` with asset-specific field validation and operator support.

Sources: [yfinance/screener/query.py:12-45](), [yfinance/screener/query.py:141-160](), [yfinance/screener/query.py:178-197]()

## Query Building System

### QueryBase Operations

The `QueryBase` class [yfinance/screener/query.py:15-139]() defines the core query operations and handles validation logic:

| Operator | Purpose | Example |
|----------|---------|---------|
| `EQ` | Exact match | `['region', 'us']` |
| `IS-IN` | List membership | `['exchange', 'NMS', 'NYQ']` |
| `BTWN` | Range filter | `['peratio.lasttwelvemonths', 0, 20]` |
| `GT`/`LT` | Comparison | `['percentchange', 3]` |
| `GTE`/`LTE` | Inclusive comparison | `['intradaymarketcap', 2000000000]` |
| `AND`/`OR` | Logical combination | `[query1, query2]` |

### Specific Query Classes

1.  **EquityQuery**: Constructs filters for stocks based on criteria like region, sector, and exchange [yfinance/screener/query.py:141-176]().
2.  **FundQuery**: Enables mutual fund filtering using performance ratings and category names [yfinance/screener/query.py:178-213]().
3.  **ETFQuery**: Specialized for Exchange Traded Funds, validating against `ETF_SCREENER_FIELDS` [yfinance/screener/query.py:215-250]().

Sources: [yfinance/screener/query.py:141-250]()

## Screen Function

### Function Signature and Parameters

The `screen()` function [yfinance/screener/screener.py:64-112]() serves as the main entry point for executing queries:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `query` | `str \| EquityQuery \| FundQuery \| ETFQuery` | Query to execute | Required |
| `offset` | `int` | Results offset | `0` |
| `size` | `int` | Results count (custom queries) | `100` |
| `count` | `int` | Results count (predefined queries) | `25` |
| `sortField` | `str` | Sort field | `"ticker"` |
| `sortAsc` | `bool` | Sort ascending | `False` |

### API Routing Logic

```mermaid
flowchart TD
    A["screen() called"] --> B{"query type?"}
    
    B -->|"String"| C["lookup PREDEFINED_SCREENER_QUERIES"]
    B -->|"QueryBase"| D["custom query path"]
    
    C --> E{"offset specified?"}
    E -->|"Yes"| F["convert to custom query"]
    E -->|"No"| G["use predefined API"]
    
    F --> H["_SCREENER_URL_"]
    G --> I["_PREDEFINED_URL_"]
    D --> H
    
    H --> J["POST request"]
    I --> K["GET request"]
    
    J --> L["YfData.post"]
    K --> M["YfData.get"]
```

**API Routing Decision Flow**

Predefined queries use a specialized `GET` endpoint [yfinance/screener/screener.py:16](), while custom queries (or predefined queries with an offset) use the `POST` screener endpoint [yfinance/screener/screener.py:15]().

Sources: [yfinance/screener/screener.py:154-207]()

## Predefined Screeners

The `PREDEFINED_SCREENER_QUERIES` dictionary [yfinance/screener/screener.py:22-61]() contains ready-to-use screening strategies.

### Selection of Equity Screeners
- `aggressive_small_caps`: Small cap growth stocks [yfinance/screener/screener.py:23]().
- `day_gainers`: Strong daily performers [yfinance/screener/screener.py:25]().
- `most_actives`: High volume stocks [yfinance/screener/screener.py:31]().

### Selection of Fund/ETF Screeners
- `top_mutual_funds`: Best performing mutual funds [yfinance/screener/screener.py:51]().
- `top_etfs_us`: High performing US ETFs [yfinance/screener/screener.py:53]().
- `technology_etfs`: Sector-specific ETF screening [yfinance/screener/screener.py:57]().

Sources: [yfinance/screener/screener.py:22-61]()

## Error Handling and Validation

The system implements validation at the object construction level:

- **Operator Validation**: `QueryBase` ensures the operator is supported (e.g., `EQ`, `BTWN`, `AND`) [yfinance/screener/query.py:24-35]().
- **Field Validation**: Concrete classes validate fields against asset-specific constants [yfinance/screener/query.py:60-61]().
- **Size Limits**: The `screen()` function enforces a maximum result size of 250 [yfinance/screener/screener.py:132-136]().

Sources: [yfinance/screener/query.py:24-35](), [yfinance/screener/screener.py:132-136](), [tests/test_screener.py:15-17]()

---

# Page: Live Data Streaming

# Live Data Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [doc/source/reference/examples/live_async.py](doc/source/reference/examples/live_async.py)
- [doc/source/reference/examples/live_sync.py](doc/source/reference/examples/live_sync.py)
- [doc/source/reference/examples/ticker.py](doc/source/reference/examples/ticker.py)
- [doc/source/reference/examples/tickers.py](doc/source/reference/examples/tickers.py)
- [doc/source/reference/yfinance.websocket.rst](doc/source/reference/yfinance.websocket.rst)
- [tests/test_live.py](tests/test_live.py)
- [yfinance/live.py](yfinance/live.py)
- [yfinance/pricing.proto](yfinance/pricing.proto)
- [yfinance/pricing_pb2.py](yfinance/pricing_pb2.py)

</details>



## Purpose and Scope

This document covers the live data streaming capabilities in `yfinance`, which provide real-time market data through WebSocket connections to Yahoo Finance's streaming service. The live streaming system allows users to subscribe to specific stock symbols and receive real-time price updates and market data as they occur.

This functionality is separate from historical data retrieval (see [Historical Price Data](#5.1)) and current snapshot data (see [Quote and Fast Info System](#5.2)). For batch processing of multiple tickers, see [Working with Multiple Tickers](#4.2).

## System Architecture

The live data streaming system is built around WebSocket connections to Yahoo Finance's streaming endpoint. The architecture provides both synchronous and asynchronous implementations to accommodate different programming paradigms and use cases.

```mermaid
classDiagram
    class BaseWebSocket {
        +url: str
        +verbose: bool
        +logger: Logger
        +_ws: WebSocket
        +_subscriptions: set
        +_subscription_interval: int
        +_decode_message(base64_message: str) dict
    }
    
    class AsyncWebSocket {
        +_message_handler: Callable
        +_heartbeat_task: Task
        +subscribe(symbols: Union[str, List[str]]) async
        +unsubscribe(symbols: Union[str, List[str]]) async
        +listen(message_handler: Callable) async
        +close() async
        +_connect() async
        +_periodic_subscribe() async
    }
    
    class WebSocket {
        +subscribe(symbols: Union[str, List[str]])
        +unsubscribe(symbols: Union[str, List[str]])
        +listen(message_handler: Callable)
        +close()
        +_connect()
    }
    
    BaseWebSocket <|-- AsyncWebSocket
    BaseWebSocket <|-- WebSocket
    
    AsyncWebSocket --|> PricingData : uses
    WebSocket --|> PricingData : uses
```

**WebSocket Class Hierarchy**

Sources: [yfinance/live.py:15-15](), [yfinance/live.py:42-42](), [yfinance/live.py:209-209]()

## Core Components

### BaseWebSocket Class

The `BaseWebSocket` class provides the foundation for both synchronous and asynchronous WebSocket implementations. It handles common functionality including message decoding, logging, and subscription management.

| Property | Type | Purpose |
|----------|------|---------|
| `url` | str | WebSocket endpoint URL (default: `wss://streamer.finance.yahoo.com/?version=2`) |
| `verbose` | bool | Controls console output for debugging |
| `_subscriptions` | set | Tracks currently subscribed symbols |
| `_subscription_interval` | int | Heartbeat interval for async connections (15 seconds) |

The base class implements the `_decode_message` method which converts base64-encoded protobuf messages into Python dictionaries using the `PricingData` message format defined in `pricing_pb2.py`.

Sources: [yfinance/live.py:15-39](), [yfinance/pricing_pb2.py:22-26]()

### AsyncWebSocket Class

The `AsyncWebSocket` class provides asynchronous WebSocket functionality using `websockets.asyncio.client`. It features advanced capabilities including automatic heartbeat management and connection resilience.

Key features:
- **Heartbeat Management**: Automatically sends periodic subscription renewals every 15 seconds via `_periodic_subscribe`.
- **Automatic Reconnection**: Handles connection drops with retry logic in the `listen` loop.
- **Context Manager Support**: Implements `__aenter__` and `__aexit__` for `async with` syntax.
- **Flexible Message Handling**: Supports both sync and async message handler functions.

```mermaid
sequenceDiagram
    participant User
    participant AsyncWebSocket
    participant HeartbeatTask
    participant YahooWS as "Yahoo Finance WebSocket"
    
    User->>AsyncWebSocket: "subscribe(['AAPL', 'BTC-USD'])"
    AsyncWebSocket->>YahooWS: "Connect to wss://streamer.finance.yahoo.com"
    YahooWS-->>AsyncWebSocket: "Connection established"
    AsyncWebSocket->>YahooWS: "Send subscribe message"
    AsyncWebSocket->>HeartbeatTask: "Start _periodic_subscribe task"
    
    loop "Every 15 seconds"
        HeartbeatTask->>YahooWS: "Send heartbeat subscription"
    end
    
    User->>AsyncWebSocket: "listen(message_handler)"
    loop "Message receiving"
        YahooWS->>AsyncWebSocket: "Base64 encoded protobuf message"
        AsyncWebSocket->>AsyncWebSocket: "_decode_message()"
        AsyncWebSocket->>User: "Decoded message via message_handler"
    end
```

**Async WebSocket Message Flow**

Sources: [yfinance/live.py:42-207](), [yfinance/live.py:75-92]()

### WebSocket Class (Synchronous)

The synchronous `WebSocket` class uses `websockets.sync.client` for applications that don't require asynchronous programming patterns. It offers the same core subscription and message handling capabilities but in a blocking fashion.

Key characteristics:
- **Blocking Operations**: All methods are synchronous and blocking.
- **Simple Message Loop**: Straightforward receive loop in the `listen()` method.
- **Manual Connection Management**: Users control connection lifecycle via `_connect()` and `close()`.
- **Context Manager Support**: Implements `__enter__` and `__exit__` for resource cleanup.

Sources: [yfinance/live.py:209-335]()

## Message Protocol and Data Format

### WebSocket Message Structure

The Yahoo Finance WebSocket API uses a JSON message format with base64-encoded protobuf payloads. The incoming message is parsed, and the `message` field is extracted for decoding.

### Protobuf Decoding Process

```mermaid
flowchart TD
    A["Raw WebSocket Message"] --> B["json.loads()"]
    B --> C["Extract 'message' field"]
    C --> D["base64.b64decode()"]
    D --> E["PricingData.ParseFromString()"]
    E --> F["MessageToDict()"]
    F --> G["Python Dictionary"]
    
    E -- "Exception" --> H["Return Error Dict"]
    H --> I["Include raw_base64 for debugging"]
```

**Message Decoding Pipeline**

The `_decode_message` method handles the conversion from binary protobuf to usable Python data structures. It uses the `PricingData` message class generated from `pricing.proto`.

Sources: [yfinance/live.py:24-39](), [yfinance/pricing.proto:3-37]()

## Subscription Management

### Symbol Subscription

Both WebSocket classes maintain a set of subscribed symbols and support dynamic subscription changes:

| Operation | Synchronous | Asynchronous |
|-----------|-------------|--------------|
| Subscribe | `subscribe(symbols)` | `await subscribe(symbols)` |
| Unsubscribe | `unsubscribe(symbols)` | `await unsubscribe(symbols)` |
| Listen | `listen(handler)` | `await listen(handler)` |

### Subscription Messages

Subscription requests are sent as JSON messages to the WebSocket server. The `subscribe` method updates the internal `_subscriptions` set and sends the full list to the server.

```json
{
    "subscribe": ["AAPL", "BTC-USD"]
}
```

Sources: [yfinance/live.py:94-118](), [yfinance/live.py:238-257]()

## Integration with Tickers.live()

The `Ticker` and `Tickers` classes provide a convenient `live()` method as a high-level interface to the WebSocket system.

- **Single Ticker**: `yf.Ticker("MSFT").live()` initializes a WebSocket connection for that specific symbol.
- **Multiple Tickers**: `yf.Tickers("AAPL MSFT").live()` initializes a connection for the group.

Sources: [doc/source/reference/examples/ticker.py:25-25](), [doc/source/reference/examples/tickers.py:11-11]()

## Connection Management

### Heartbeat Mechanism (AsyncWebSocket Only)

The `AsyncWebSocket` includes a `_periodic_subscribe` task that prevents connection timeouts by re-sending the subscription list every 15 seconds.

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: "_connect()"
    Connecting --> Connected: "Connection successful"
    Connected --> HeartbeatActive: "Start _heartbeat_task"
    
    HeartbeatActive --> HeartbeatActive: "Send subscribe every 15s"
    HeartbeatActive --> Reconnecting: "Connection lost"
    Reconnecting --> Connected: "Backoff (3s) and retry"
    
    Connected --> [*]: "close()"
```

**Connection State Management**

Sources: [yfinance/live.py:75-92](), [yfinance/live.py:112-113]()

### Error Handling

The system is designed to be resilient:
1. **Decoding Errors**: If `_decode_message` fails, it returns a dictionary with the error and the raw base64 string unless `YfConfig.debug.hide_exceptions` is false.
2. **Handler Errors**: Exceptions in the user-provided `message_handler` are caught and logged to prevent the entire listening loop from crashing.
3. **Reconnection**: The `listen` method in `AsyncWebSocket` includes a `while True` loop that attempts to reconnect after a 3-second delay if an unexpected exception occurs.

Sources: [yfinance/live.py:30-39](), [yfinance/live.py:171-177](), [yfinance/live.py:187-200]()

## Context Manager Support

Both WebSocket classes implement context manager protocols for automatic resource management:

### Synchronous Context Manager
```python
with yf.WebSocket() as ws:
    ws.subscribe(["AAPL", "BTC-USD"])
    ws.listen(message_handler)
# Automatically calls close()
```

### Asynchronous Context Manager
```python
async with yf.AsyncWebSocket() as ws:
    await ws.subscribe(["AAPL", "BTC-USD"])
    await ws.listen(message_handler)
# Automatically calls close() and cancels heartbeat task
```

Sources: [yfinance/live.py:201-206](), [yfinance/live.py:330-335](), [doc/source/reference/examples/live_sync.py:10-12]()

## Data Schema (PricingData)

The streamed data is structured according to the `PricingData` protobuf message. Key fields include:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | The ticker symbol (e.g., "AAPL") |
| `price` | float | Current market price |
| `time` | sint64 | Timestamp of the update |
| `day_volume` | sint64 | Cumulative volume for the day |
| `change` | float | Absolute price change |
| `change_percent`| float | Percentage price change |

Sources: [yfinance/pricing.proto:4-36](), [tests/test_live.py:15-20]()

---

# Page: Data Scrapers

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

# Page: Historical Price Data

# Historical Price Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_price_repair.py](tests/test_price_repair.py)
- [tests/test_prices.py](tests/test_prices.py)
- [tests/test_ticker.py](tests/test_ticker.py)
- [tests/test_utils.py](tests/test_utils.py)
- [yfinance/exceptions.py](yfinance/exceptions.py)
- [yfinance/scrapers/history.py](yfinance/scrapers/history.py)

</details>



## Purpose and Scope

This document covers the `PriceHistory` class, which is the core scraper responsible for fetching, processing, and repairing historical price data from Yahoo Finance. The `PriceHistory` class handles OHLCV (Open, High, Low, Close, Volume) data along with corporate actions like dividends, stock splits, and capital gains. It serves as the engine behind the `history()` method in the `Ticker` class.

Sources: [yfinance/scrapers/history.py:17-30](), [yfinance/base.py:128-130]()

## PriceHistory Class Architecture

The `PriceHistory` class is initialized by `TickerBase` using a lazy-loading strategy. It requires a `YfData` instance for HTTP operations and the ticker's exchange timezone for accurate timestamp alignment.

### Code Entity Relationship
The following diagram illustrates how the `PriceHistory` class interacts with the core data fetching and configuration entities.

```mermaid
classDiagram
    class "TickerBase" as TickerBase {
        -ticker: str
        -_data: YfData
        -_price_history: PriceHistory
        +history() DataFrame
        -_lazy_load_price_history() PriceHistory
    }

    class "PriceHistory" as PriceHistory {
        -_data: YfData
        -ticker: str
        -tz: str
        -session: Session
        -_history_cache: dict
        -_history_metadata: dict
        -_reconstruct_start_interval: str
        +history(period, interval, start, end, ...) DataFrame
        +get_dividends() Series
        +get_splits() Series
        +get_actions() DataFrame
        -_get_history_cache() DataFrame
    }
    
    class "YfData" as YfData {
        +cache_get(url, params, timeout)
        +get(url, params, timeout)
    }
    
    TickerBase --> PriceHistory : "instantiates"
    PriceHistory --> YfData : "uses for requests"
```

**Key Attributes:**

| Attribute | Role | Source |
|-----------|------|--------|
| `_data` | Reference to the `YfData` singleton for network requests. | [yfinance/scrapers/history.py:19]() |
| `tz` | The exchange timezone string (e.g., "America/New_York"). | [yfinance/scrapers/history.py:21]() |
| `_history_cache` | Internal dictionary to store results of previous `history()` calls to avoid redundant processing. | [yfinance/scrapers/history.py:24]() |
| `_reconstruct_start_interval` | State variable used to prevent infinite recursion during price repair/reconstruction. | [yfinance/scrapers/history.py:33]() |

Sources: [yfinance/scrapers/history.py:17-36](), [yfinance/base.py:133-136]()

## Data Fetching and history() Method

The `history()` method is the primary entry point for retrieving price data. It supports a variety of parameters to control the scope and adjustment of the returned `pandas.DataFrame`.

### Parameter Logic and Flow

The method performs complex normalization, especially when the `repair=True` flag is used. If repair is requested for multi-day intervals (e.g., `1wk`, `1mo`), `yfinance` fetches `1d` data first, repairs it, and then resamples it to the requested interval because Yahoo's own multi-day adjustments are often inconsistent [yfinance/scrapers/history.py:98-102]().

```mermaid
flowchart TD
    Start["history() called"] --> Val["Validate period/interval"]
    Val --> TZCheck{"TZ available?"}
    TZCheck -- "No" --> ErrTZ["Raise YFTzMissingError"]
    TZCheck -- "Yes" --> RepairCheck{"repair=True & interval > 1d?"}
    
    RepairCheck -- "Yes" --> Force1D["Set interval='1d' for repair pipeline"]
    RepairCheck -- "No" --> BuildParams["Build Yahoo API params"]
    
    Force1D --> BuildParams
    BuildParams --> Req["YfData.cache_get(v8/finance/chart)"]
    Req --> Parse["Parse JSON: OHLCV + Actions"]
    Parse --> Clean["Timezone & DST adjustment"]
    
    Clean --> RepairFlow{"Repair requested?"}
    RepairFlow -- "Yes" --> RepairEngine["Execute Price Repair Pipeline"]
    RepairFlow -- "No" --> Adjust["Apply Auto/Back Adjustments"]
    
    RepairEngine --> ResampleCheck{"Was interval forced to 1d?"}
    ResampleCheck -- "Yes" --> Resample["_resample() to original interval"]
    ResampleCheck -- "No" --> Adjust
    
    Resample --> Adjust
    Adjust --> Final["Return DataFrame"]
```

**Endpoint Details:**
- **URL**: `https://query1.finance.yahoo.com/v8/finance/chart/{ticker}` [yfinance/const.py:12]()
- **Parameters**: `period1` (start), `period2` (end), `interval`, `includePrePost` (prepost), `events` (div, split, capitalGains).

Sources: [yfinance/scrapers/history.py:38-124](), [yfinance/scrapers/history.py:149-171](), [yfinance/base.py:179-180]()

## Interval Repair and Reconstruction

When `repair=True`, the `PriceHistory` class can trigger a reconstruction engine. This is particularly important for fixing "holes" or zero-values in data.

### Reconstruction Logic
If the initial data fetch reveals missing points or known errors (like 100x price spikes), the system attempts to reconstruct the missing segments by making targeted sub-requests.

1. **Detection**: Identifying zero prices or missing timestamps in the primary response.
2. **Batching**: The `_reconstruct_intervals_batch` method is used to fetch granular data (e.g., fetching `1m` data to repair `2m` or `1h` intervals) for specific problematic time ranges [yfinance/scrapers/history.py:1040-1050]().
3. **Integration**: The reconstructed data is merged back into the main dataset before adjustments are applied.

Sources: [yfinance/scrapers/history.py:98-124](), [tests/test_price_repair.py:115-118]()

## Corporate Actions and Metadata

Beyond OHLCV, the `PriceHistory` class manages secondary data streams:

### Corporate Action Accessors
The class provides specific methods to extract actions from the historical record:
- `get_dividends()`: Filters the "Dividends" column for non-zero entries. [yfinance/scrapers/history.py:950-960]()
- `get_splits()`: Filters the "Stock Splits" column. [yfinance/scrapers/history.py:965-975]()
- `get_capital_gains()`: Specifically for funds/ETFs. [yfinance/scrapers/history.py:980-990]()
- `get_actions()`: Returns a combined DataFrame of all three. [yfinance/scrapers/history.py:995-1005]()

### Metadata Access
The `get_history_metadata()` method returns a dictionary containing:
- `chartPreviousClose`: The previous day's closing price.
- `currency`: The trading currency.
- `exchangeTimezoneName`: The official exchange timezone.
- `instrumentType`: (e.g., EQUITY, ETF).

Sources: [yfinance/scrapers/history.py:910-930]()

## Error Handling

The historical data retrieval process is wrapped in robust error handling to manage Yahoo Finance API idiosyncrasies.

| Exception | Trigger Condition | Source |
|-----------|-------------------|--------|
| `YFTzMissingError` | Triggered when a ticker's timezone cannot be resolved, often indicating a delisted or invalid symbol. | [yfinance/exceptions.py:22-24]() |
| `YFPricesMissingError` | Raised when the API returns a successful response but the `timestamp` or `indicators` fields are empty. | [yfinance/exceptions.py:27-33]() |
| `YFInvalidPeriodError` | Raised when a user provides a `period` string not recognized by Yahoo (e.g., "2wks"). | [yfinance/exceptions.py:42-49]() |
| `YFRateLimitError` | Propagated when Yahoo returns an HTTP 429 status code. | [yfinance/exceptions.py:51-53]() |

Sources: [yfinance/scrapers/history.py:108-115](), [yfinance/scrapers/history.py:133-140](), [tests/test_ticker.py:143-150]()

## Resampling Logic

When `repair=True` forces a `1d` interval fetch for a higher interval (like `1wk`), the `_resample` method is invoked. This custom logic ensures that:
- **Open**: Taken from the first available sub-period.
- **High**: Maximum of all sub-periods.
- **Low**: Minimum of all sub-periods.
- **Close**: Taken from the last available sub-period.
- **Volume**: Summed across all sub-periods.

Sources: [yfinance/scrapers/history.py:1210-1230](), [tests/test_price_repair.py:25-42]()

---

# Page: Quote and Fast Info System

# Quote and Fast Info System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yfinance/scrapers/fundamentals.py](yfinance/scrapers/fundamentals.py)
- [yfinance/scrapers/quote.py](yfinance/scrapers/quote.py)
- [yfinance/scrapers/yahoo-keys.txt](yfinance/scrapers/yahoo-keys.txt)

</details>



This document details the Quote and FastInfo system in yfinance, which provides access to ticker information, price data, and company fundamentals. These components are responsible for retrieving and processing financial data from Yahoo Finance and making it accessible through a simple interface. For information about historical price data retrieval, see [Historical Price Data](5.1).

## System Purpose and Architecture

The Quote and FastInfo system serves two main purposes:

1.  **Full Data Retrieval**: The `Quote` class provides comprehensive ticker information by fetching data from multiple Yahoo Finance modules via the `quoteSummary` endpoint.
2.  **Fast Access to Common Data**: The `FastInfo` class provides quick access to frequently used ticker information through a dictionary-like interface and lazy loading pattern, often deriving values from 1-year historical price data to avoid redundant API calls.

Title: Quote and Fast Info Architecture
```mermaid
flowchart TD
    User["User"] -->|"ticker.info"| TB["TickerBase"]
    User -->|"ticker.fast_info"| TB
    
    TB["TickerBase [yfinance/base.py]"] -->|"creates Quote()"| Q["Quote"]
    TB -->|"creates FastInfo(tickerBaseObject)"| FI["FastInfo"]
    
    Q["Quote [yfinance/scrapers/quote.py]"] -->|"get_raw_json()"| YD["YfData"]
    FI["FastInfo [yfinance/scrapers/quote.py]"] -->|"_tkr.history()"| TB
    FI -->|"_tkr.get_history_metadata()"| TB
    
    YD["YfData [yfinance/data.py]"] -->|"_QUOTE_SUMMARY_URL_"| YF1["Yahoo Finance quoteSummary API"]
    YD -->|"_QUERY1_URL_"| YF2["Yahoo Finance quote API"]
    TB -->|"via YfData"| YF3["Yahoo Finance chart API"]
    
    subgraph "User Interface Layer"
        User
    end
    
    subgraph "Core Components Layer"
        TB
    end
    
    subgraph "Data Scrapers Layer"
        Q
        FI
    end
    
    subgraph "Data Access Layer"
        YD
    end
```

Sources: [yfinance/scrapers/quote.py:27-31](), [yfinance/scrapers/quote.py:488-494]()

## Quote Class

The `Quote` class is responsible for fetching comprehensive ticker information. It is used by `TickerBase` to provide data for properties like `.info`, `.sustainability`, `.recommendations`, and `.calendar`.

### Data Retrieval Process

The `Quote` class fetches data from Yahoo Finance's `quoteSummary` API endpoint [yfinance/scrapers/quote.py:24](). It uses a set of valid modules defined in `const.py` to request specific data subsets [yfinance/scrapers/quote.py:10]().

Title: Data Retrieval Flow
```mermaid
sequenceDiagram
    participant User
    participant TickerBase
    participant Quote
    participant YfData
    participant YahooAPI
    
    User->>TickerBase: "ticker.info"
    TickerBase->>Quote: "info property"
    Quote->>Quote: "_fetch_info()"
    Quote->>Quote: "_fetch(modules=['financialData', 'quoteType', ...])"
    Quote->>YfData: "get_raw_json(_QUOTE_SUMMARY_URL_)"
    YfData->>YahooAPI: "HTTP Request with modules param"
    YahooAPI-->>YfData: "JSON Response"
    YfData-->>Quote: "Raw JSON data"
    Quote->>Quote: "_fetch_additional_info()"
    Quote->>YfData: "get_raw_json(_QUERY1_URL_)"
    YfData-->>Quote: "Additional data"
    Quote-->>TickerBase: "Formatted info dict"
```

Sources: [yfinance/scrapers/quote.py:605-717](), [yfinance/scrapers/quote.py:24]()

### Quote Properties

The `Quote` class provides several properties that fetch specific data:

| Property | Description | Data Source Module |
|----------|-------------|-------------|
| `info` | General ticker information | `financialData`, `quoteType`, `defaultKeyStatistics`, `assetProfile`, `summaryDetail` |
| `sustainability` | ESG scores and sustainability data | `esgScores` |
| `recommendations` | Analyst recommendations | `recommendationTrend` |
| `upgrades_downgrades` | History of analyst rating changes | `upgradeDowngradeHistory` |
| `calendar` | Important dates (earnings, dividends) | `calendarEvents` |

Sources: [yfinance/scrapers/quote.py:505-745](), [yfinance/scrapers/quote.py:611-615]()

## FastInfo System

The `FastInfo` class provides quick access to common ticker information. It is designed to be more efficient than the full `info` dictionary by implementing lazy loading—only calculating values when requested—and caching results [yfinance/scrapers/quote.py:27-36]().

### Data Sources and Lazy Loading

`FastInfo` often avoids the heavy `quoteSummary` endpoint by deriving data from 1-year historical prices or metadata [yfinance/scrapers/quote.py:130-132]().

Title: FastInfo Data Sources
```mermaid
flowchart LR
    FI["FastInfo [yfinance/scrapers/quote.py]"]
    
    FI -->|"_get_1y_prices()"| PH1["_tkr.history(period='1y')"]
    FI -->|"_get_exchange_metadata()"| MD["_tkr.get_history_metadata()"]
    
    PH1 -->|"Used for"| PriceProps["Daily price properties:
    - last_price
    - open  
    - day_high
    - day_low
    - last_volume"]
    
    PH1 -->|"Used for"| AverageProps["Moving averages:
    - fifty_day_average
    - two_hundred_day_average
    - ten_day_average_volume"]
    
    MD -->|"Used for"| ExchangeProps["Exchange metadata:
    - currency
    - quote_type
    - exchange
    - timezone"]
```

Sources: [yfinance/scrapers/quote.py:130-163](), [yfinance/scrapers/quote.py:165-172]()

### Dictionary-Like Interface

`FastInfo` implements dictionary-like behavior, supporting both `snake_case` and `camelCase` keys for backward compatibility [yfinance/scrapers/quote.py:82-86]().

*   **Methods**: `keys()`, `items()`, `values()`, `get(key, default=None)` [yfinance/scrapers/quote.py:89-103]().
*   **Access**: Supports subscript access `fi['lastPrice']` via `__getitem__` [yfinance/scrapers/quote.py:105-112]().

## Retired Keys Handling

To improve performance, several keys previously found in the `info` dictionary have been "retired" to `FastInfo`. The system defines these keys to maintain awareness of where data should now be sourced [yfinance/scrapers/quote.py:14-21]().

| Category | Retired Keys Examples |
|----------|--------------|
| **Price** | `currentPrice`, `dayHigh`, `open`, `previousClose`, `volume` |
| **Averages** | `fiftyDayAverage`, `twoHundredDayAverage`, `averageVolume` |
| **Exchange** | `currency`, `exchange`, `quoteType`, `timezone` |
| **Market Cap**| `marketCap` |

Sources: [yfinance/scrapers/quote.py:14-21]()

## Fundamentals Integration

While `Quote` handles summary data, the `Fundamentals` and `Financials` classes handle deep time-series data like Income Statements and Balance Sheets [yfinance/scrapers/fundamentals.py:12-43](). These classes use the `fundamentals-timeseries` endpoint, fetching up to 4 years of annual or 5 quarters of data [yfinance/scrapers/fundamentals.py:116-122]().

Title: Fundamentals Data Flow
```mermaid
flowchart TD
    F["Fundamentals [yfinance/scrapers/fundamentals.py]"] --> Fin["Financials"]
    Fin -->|"_fetch_time_series()"| TS["fundamentals-timeseries API"]
    TS -->|"Data Types"| D["income, balance-sheet, cash-flow"]
```

Sources: [yfinance/scrapers/fundamentals.py:25](), [yfinance/scrapers/fundamentals.py:70-85](), [yfinance/scrapers/fundamentals.py:116-117]()

---

# Page: Fundamentals and Financial Statements

# Fundamentals and Financial Statements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/yfinance.financials.rst](doc/source/reference/yfinance.financials.rst)
- [yfinance/scrapers/fundamentals.py](yfinance/scrapers/fundamentals.py)
- [yfinance/scrapers/quote.py](yfinance/scrapers/quote.py)

</details>



## Purpose and Scope

This page documents the subsystem in `yfinance` responsible for retrieving fundamental financial data, including income statements, balance sheets, and cash flow statements. It explains the implementation of the `Fundamentals` and `Financials` classes, the interaction with the `fundamentals-timeseries` API endpoint, and how data is reshaped into pandas DataFrames.

## System Overview

The fundamentals system provides a structured interface to Yahoo Finance's time-series financial data. It is initialized within `TickerBase` and exposed via properties in the `Ticker` class. The system prioritizes the `fundamentals-timeseries` endpoint over the older `QuoteSummaryStore` scraping method because it more accurately reflects the data presented on the Yahoo Finance website.

### Entity Mapping

The following diagram maps the high-level user interface properties to the underlying scraper classes and API endpoints.

```mermaid
graph TD
    subgraph "User Interface Space (Ticker Properties)"
        Ticker["Ticker (yfinance/base.py)"]
        IncomeStmt["Ticker.income_stmt"]
        BalanceSheet["Ticker.balance_sheet"]
        Cashflow["Ticker.cashflow"]
    end
    
    subgraph "Code Entity Space (Scrapers)"
        Fundamentals["Fundamentals Class (yfinance/scrapers/fundamentals.py)"]
        Financials["Financials Class (yfinance/scrapers/fundamentals.py)"]
        YfData["YfData (yfinance/data.py)"]
    end
    
    subgraph "Network Space (External API)"
        YahooAPI["/ws/fundamentals-timeseries/v1"]
    end
    
    Ticker --> Fundamentals
    IncomeStmt --> Financials
    BalanceSheet --> Financials
    Cashflow --> Financials
    Financials --> YfData
    YfData --> YahooAPI
```

Sources: [yfinance/scrapers/fundamentals.py:12-25](), [yfinance/scrapers/fundamentals.py:71-73]().

## Architecture Components

### Fundamentals Class
The `Fundamentals` class acts as a primary container for financial statement scrapers. It is instantiated during the initialization of the ticker object.

*   **Financials Object**: Holds an instance of the `Financials` class which manages the actual API calls and data caching [yfinance/scrapers/fundamentals.py:25-29]().
*   **Deprecated Earnings**: The `.earnings` property is deprecated and returns `None`. Users are directed to use "Net Income" from the income statement instead [yfinance/scrapers/fundamentals.py:32-34]().
*   **Shares**: Intended for historical share count data, though currently raises `YFNotImplementedError` if accessed directly via this class [yfinance/scrapers/fundamentals.py:37-40]().

### Financials Class
The `Financials` class handles the heavy lifting for fetching and formatting time-series data. It maintains internal dictionaries to cache data for different frequencies to avoid redundant network requests [yfinance/scrapers/fundamentals.py:47-49]().

Sources: [yfinance/scrapers/fundamentals.py:12-50]().

## Data Retrieval Process

The retrieval process follows a template-based system using predefined keys located in `yfinance/const.py`.

### Frequency and Timescale Handling
The system supports three frequencies: `yearly`, `quarterly`, and `trailing`. These are translated to Yahoo's internal timescale nomenclature before the API request is constructed:
*   `yearly` -> `annual`
*   `quarterly` -> `quarterly`
*   `trailing` -> `trailing` (Note: `trailing` is restricted to income and cash-flow statements)

Sources: [yfinance/scrapers/fundamentals.py:76-84](), [yfinance/scrapers/fundamentals.py:112-113]().

### API Interaction
The core data is fetched from the `fundamentals-timeseries` endpoint using a URL constructed from the ticker symbol and the relevant financial keys.

```mermaid
sequenceDiagram
    participant F as Financials (yfinance/scrapers/fundamentals.py)
    participant D as YfData (yfinance/data.py)
    participant Y as Yahoo API (query2.finance.yahoo.com)
    
    F->>F: _fetch_time_series(name, timescale)
    F->>F: _get_financials_time_series()
    F->>F: Construct URL with keys from const.fundamentals_keys
    F->>D: cache_get(url)
    D->>Y: GET /ws/fundamentals-timeseries/v1/...
    Y-->>D: JSON Response
    D-->>F: Raw JSON String
    F->>F: JSON Parsing and Reshaping
    F-->>F: Return pd.DataFrame
```

Sources: [yfinance/scrapers/fundamentals.py:70-125]().

## Implementation Details

### Data Reshaping and Formatting
The raw JSON response from Yahoo is a flat list of time-series objects containing metadata and raw values. `yfinance` reshapes this into a tabular format:

1.  **Timestamp Extraction**: All unique `asOfDate` values are collected from the response to form the DataFrame columns [yfinance/scrapers/fundamentals.py:133-142]().
2.  **Data Unpacking**: Values are mapped to their respective dates. If multiple keys exist, they are aligned by timestamp [yfinance/scrapers/fundamentals.py:144-147]().
3.  **Key Normalization**: Row indices (the financial labels) are stripped of the timescale prefix (e.g., "annualTotalRevenue" becomes "TotalRevenue") using regex [yfinance/scrapers/fundamentals.py:149]().
4.  **Type Conversion**: All values are explicitly cast to `float` to ensure numerical consistency [yfinance/scrapers/fundamentals.py:152-153]().
5.  **Ordering**: The DataFrame is reindexed based on the order of keys in `const.fundamentals_keys` to match the visual order on the Yahoo Finance website [yfinance/scrapers/fundamentals.py:156]().

### Trailing Twelve Months (TTM)
When `timescale="trailing"` is requested (for income or cash flow), the system fetches the data but only returns the first column. This is because TTM data represents the sum of the last four quarters and is treated as a single data point in the resulting DataFrame [yfinance/scrapers/fundamentals.py:160-161]().

Sources: [yfinance/scrapers/fundamentals.py:111-163]().

## Integration and Accessors

The `Financials` class provides specific methods for each statement type, which are utilized by the main `Ticker` object.

| Method | statement type | Supported Frequencies |
| :--- | :--- | :--- |
| `get_income_time_series` | `income` | yearly, quarterly, trailing |
| `get_balance_sheet_time_series` | `balance-sheet` | yearly, quarterly |
| `get_cash_flow_time_series` | `cash-flow` | yearly, quarterly, trailing |

Sources: [yfinance/scrapers/fundamentals.py:51-67](), [yfinance/scrapers/fundamentals.py:75-84]().

## Error Handling
The system uses the `YfConfig.debug.hide_exceptions` flag to determine whether to propagate errors during the scraping process. 

*   If an error occurs during the fetching or reshaping process, and `hide_exceptions` is `False`, the exception is raised [yfinance/scrapers/fundamentals.py:91-93]().
*   Otherwise, it logs the error via `utils.get_yf_logger()` and returns an empty `pd.DataFrame()` to allow the program to continue execution [yfinance/scrapers/fundamentals.py:94-95]().

Sources: [yfinance/scrapers/fundamentals.py:86-95]().

---

# Page: Holders and Analysis Data

# Holders and Analysis Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/reference/yfinance.analysis.rst](doc/source/reference/yfinance.analysis.rst)
- [yfinance/data.py](yfinance/data.py)
- [yfinance/scrapers/analysis.py](yfinance/scrapers/analysis.py)
- [yfinance/scrapers/holders.py](yfinance/scrapers/holders.py)
- [yfinance/screener/screener.py](yfinance/screener/screener.py)

</details>



This document covers the ownership and analyst analysis data scrapers in yfinance. The `Holders` class provides comprehensive ownership information including institutional holdings, insider transactions, and major shareholder breakdowns. The `Analysis` class delivers analyst estimates, price targets, and growth projections. For fundamental financial statements like income statements and balance sheets, see [Fundamentals and Financial Statements](#5.3).

## Overview

The holders and analysis data functionality is implemented through two specialized scraper classes that fetch ownership and analyst data from Yahoo Finance's `quoteSummary` API endpoints:

| Class | Purpose | Primary Data Types |
|-------|---------|-------------------|
| `Holders` | Ownership and insider activity | Institutional holdings, mutual fund ownership, insider transactions, insider roster |
| `Analysis` | Analyst estimates and projections | Earnings/revenue estimates, price targets, growth comparisons, EPS trends |

Both classes follow the lazy loading pattern established by other scrapers, fetching data only when properties are accessed and caching results for subsequent requests.

Sources: [yfinance/scrapers/holders.py:12-27](), [yfinance/scrapers/analysis.py:11-28]()

## Holders Class Architecture

### Core Structure and Properties

The `Holders` class manages distinct categories of ownership data through cached properties. It targets the `v10/finance/quoteSummary` endpoint.

```mermaid
graph TB
    subgraph "Holders Class Properties"
        A["major"] --> B["Major holders breakdown"]
        C["institutional"] --> D["Institutional ownership list"]
        E["mutualfund"] --> F["Mutual fund holdings"]
        G["insider_transactions"] --> H["Insider trading activity"]
        I["insider_purchases"] --> J["Net insider purchase summary"]
        K["insider_roster"] --> L["Current insider roster"]
    end
    
    subgraph "Data Source (Code Entity Space)"
        M["yfinance.data.YfData.get_raw_json"]
        N["Modules: institutionOwnership, fundOwnership, majorHoldersBreakdown, insiderTransactions, insiderHolders, netSharePurchaseActivity"]
    end
    
    A --> M
    C --> M
    E --> M
    G --> M
    I --> M
    K --> M
    
    M --> N
```

The class implements a single fetch operation in `_fetch()` that retrieves all required modules simultaneously, then parses them into separate DataFrames through dedicated parsing methods called by `_fetch_and_parse()`.

Sources: [yfinance/scrapers/holders.py:29-62](), [yfinance/scrapers/holders.py:64-69](), [yfinance/scrapers/holders.py:10-10]()

### Data Fetching and Parsing Pipeline

The `_fetch_and_parse` method serves as the central hub for populating all internal holder attributes.

```mermaid
sequenceDiagram
    participant User
    participant Holders as yfinance.scrapers.holders.Holders
    participant YfData as yfinance.data.YfData
    participant Yahoo_API as "v10/finance/quoteSummary"
    
    User->>Holders: Access property (e.g., .institutional)
    Holders->>Holders: Check if _institutional is None
    
    alt Data not cached
        Holders->>Holders: _fetch_and_parse()
        Holders->>Holders: _fetch()
        Holders->>YfData: get_raw_json(quoteSummary URL)
        YfData->>Yahoo_API: HTTP request with modules
        Yahoo_API-->>YfData: JSON response
        YfData-->>Holders: Parsed JSON data
        Holders->>Holders: _parse_institution_ownership(data)
        Holders->>Holders: _parse_fund_ownership(data)
        Holders->>Holders: _parse_major_holders_breakdown(data)
        Holders->>Holders: _parse_insider_transactions(data)
        Holders->>Holders: _parse_insider_holders(data)
        Holders->>Holders: _parse_net_share_purchase_activity(data)
    end
    
    Holders-->>User: pandas.DataFrame
```

Each parsing method handles the specific data structure and column naming conventions for its ownership category, converting raw API data into user-friendly DataFrames with standardized column names.

Sources: [yfinance/scrapers/holders.py:71-102](), [yfinance/scrapers/holders.py:110-175]()

### Data Transformation Details

The `Holders` class performs several data transformations to normalize the raw JSON response:

| Transformation Type | Implementation | Example |
|-------------------|----------------|---------|
| Raw value extraction | `_parse_raw_values()` | Extract `{"raw": 12345}` → `12345` [yfinance/scrapers/holders.py:104-108]() |
| Date conversion | `pd.to_datetime(unit="s")` | Unix timestamp → pandas datetime [yfinance/scrapers/holders.py:118-118]() |
| Column standardization | `rename(columns=...)` | `"organization"` → `"Holder"`, `"filerName"` → `"Insider"` [yfinance/scrapers/holders.py:119-119](), [yfinance/scrapers/holders.py:164-174]() |
| Indexing | `set_index()` | Breakdown labels as index for `major` holders [yfinance/scrapers/holders.py:149-153]() |

Sources: [yfinance/scrapers/holders.py:104-108](), [yfinance/scrapers/holders.py:118-119](), [yfinance/scrapers/holders.py:163-174](), [yfinance/scrapers/holders.py:149-153]()

## Analysis Class Architecture

### Analyst Data Categories

The `Analysis` class provides seven categories of analyst and growth data, primarily derived from the `earningsTrend` module.

```mermaid
graph TB
    subgraph "Analysis Class Properties"
        A["earnings_estimate"] --> B["Quarterly/annual earnings projections"]
        C["revenue_estimate"] --> D["Revenue forecasts by period"]
        E["eps_trend"] --> F["EPS trend analysis"]
        G["eps_revisions"] --> H["Estimate revision tracking"]
        I["analyst_price_targets"] --> J["Price target ranges"]
        K["earnings_history"] --> L["Historical earnings vs estimates"]
        M["growth_estimates"] --> N["Growth rate comparisons"]
    end
    
    subgraph "Data Sources (Code Entity Space)"
        O["quoteSummary.earningsTrend"]
        P["quoteSummary.financialData"]
        Q["quoteSummary.earningsHistory"]
        R["quoteSummary.industryTrend, sectorTrend, indexTrend"]
    end
    
    A --> O
    C --> O
    E --> O
    G --> O
    I --> P
    K --> Q
    M --> O
    M --> R
```

The class uses a shared caching mechanism for the `earningsTrend` data since multiple properties derive from the same API response.

Sources: [yfinance/scrapers/analysis.py:20-28](), [yfinance/scrapers/analysis.py:31-32]()

### Earnings Trend Data Processing

Most analysis properties use the `_get_periodic_df()` method to extract period-based data. This method iterates through the first four items in `_earnings_trend` (typically current quarter, next quarter, current year, next year).

```mermaid
graph LR
    A["earningsTrend API response"] --> B["_get_periodic_df(key, currency_key)"]
    B --> C["Extract first 4 periods"]
    C --> D["Parse nested raw values"]
    D --> E["Create DataFrame with period index"]
    E --> F["Attach currency column if available"]
    
    subgraph "Supported Keys"
        G["earningsEstimate"]
        H["revenueEstimate"] 
        I["epsTrend"]
        J["epsRevisions"]
    end
    
    B --> G
    B --> H
    B --> I
    B --> J
```

Sources: [yfinance/scrapers/analysis.py:30-50](), [yfinance/scrapers/analysis.py:53-78]()

### Growth Estimates Integration

The `growth_estimates` property combines stock-specific growth data with industry, sector, and index benchmarks:

```mermaid
graph TB
    subgraph "Data Sources"
        A["earningsTrend: growth (raw)"]
        B["industryTrend: estimates"]
        C["sectorTrend: estimates"]
        D["indexTrend: estimates"]
    end
    
    subgraph "Processing"
        E["Merge by period"]
        F["Map trend names to periods"]
        G["Drop rows where all data is NaN"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
```

Sources: [yfinance/scrapers/analysis.py:141-177]()

## Error Handling and Data Validation

Both `Holders` and `Analysis` implement error handling to manage Yahoo Finance's API inconsistencies:

| Error Type | Handling Strategy | Implementation |
|------------|------------------|----------------|
| HTTP errors | Log error and return empty DataFrames | `yfinance._http.HTTPError` [yfinance/scrapers/holders.py:74-87]() |
| Parsing errors | Raise `YFDataException` or return empty if debug is off | `(KeyError, IndexError)` [yfinance/scrapers/holders.py:99-102](), [yfinance/scrapers/analysis.py:88-92]() |
| Missing data modules | Return empty results | Graceful degradation for specific missing modules like `earningsHistory` [yfinance/scrapers/analysis.py:113-117]() |

Sources: [yfinance/scrapers/holders.py:74-102](), [yfinance/scrapers/analysis.py:85-92]()

---

# Page: Advanced Features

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

# Page: Price Repair System

# Price Repair System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [doc/source/_static/images/repair-prices-100x.png](doc/source/_static/images/repair-prices-100x.png)
- [doc/source/_static/images/repair-prices-missing-div-adjust.png](doc/source/_static/images/repair-prices-missing-div-adjust.png)
- [doc/source/_static/images/repair-prices-missing-row.png](doc/source/_static/images/repair-prices-missing-row.png)
- [doc/source/advanced/price_repair.rst](doc/source/advanced/price_repair.rst)
- [tests/data/NVT-L-1d-bad-div-fixed.csv](tests/data/NVT-L-1d-bad-div-fixed.csv)
- [tests/data/NVT-L-1d-bad-div.csv](tests/data/NVT-L-1d-bad-div.csv)
- [tests/data/SCR-TO-1d-bad-div-fixed.csv](tests/data/SCR-TO-1d-bad-div-fixed.csv)
- [tests/data/SCR-TO-1d-bad-div.csv](tests/data/SCR-TO-1d-bad-div.csv)
- [tests/test_price_repair.py](tests/test_price_repair.py)
- [tests/test_prices.py](tests/test_prices.py)
- [tests/test_ticker.py](tests/test_ticker.py)
- [tests/test_utils.py](tests/test_utils.py)
- [yfinance/exceptions.py](yfinance/exceptions.py)
- [yfinance/scrapers/history.py](yfinance/scrapers/history.py)

</details>



The Price Repair System is a specialized data-integrity layer within `yfinance` designed to detect and correct inconsistencies in Yahoo Finance's historical data. While Yahoo Finance is a primary source for market data, it frequently suffers from decimal errors (100x mixups), missing dividend adjustments, duplicate corporate actions, and "dead" data points (zeroes). The repair system provides an automated pipeline to normalize this data before it reaches the user.

Sources: [yfinance/scrapers/history.py:68-71](), [doc/source/advanced/price_repair.rst:5-10]()

## Architecture and Pipeline

The system is integrated into the `PriceHistory.history()` method. When `repair=True` is passed, the internal logic orchestrates a multi-stage pipeline within the `PriceHistory` class.

### Natural Language to Code Mapping: Repair Pipeline

This diagram maps the logical repair stages to the specific private methods in `PriceHistory` that implement them.

```mermaid
graph TD
    A["Start: history(repair=True)"] --> B["_standardise_currency()"]
    B --> C["_fix_bad_div_adjust()"]
    C --> D["_fix_zeroes() - Last Row Only"]
    D --> E["_fix_unit_mixups()"]
    E --> F["_fix_bad_stock_splits()"]
    F --> G["_fix_zeroes() - Full Scan"]
    G --> H["End: Return Clean DataFrame"]

    subgraph "PriceHistory Class (yfinance/scrapers/history.py)"
        B["_standardise_currency()"]
        C["_fix_bad_div_adjust()"]
        D["_fix_zeroes()"]
        E["_fix_unit_mixups()"]
        F["_fix_bad_stock_splits()"]
        G["_fix_zeroes()"]
    end
```

Sources: [yfinance/scrapers/history.py:38-42](), [yfinance/scrapers/history.py:392-414]()

## Core Repair Stages

### 1. Currency Standardization (`_standardise_currency`)
Yahoo Finance often reports prices in the primary currency (e.g., GBP) but dividends in subunits (e.g., GBp/pence). This stage standardizes "subunit" currencies (GBp, ZAc, ILA) to their main units to ensure dividend-adjustment math is consistent.

Sources: [yfinance/scrapers/history.py:399](), [doc/source/advanced/price_repair.rst:87-96]()

### 2. Dividend Repair (`_fix_bad_div_adjust`)
This stage addresses several dividend-related inconsistencies:
*   **Double-counting Capital Gains:** Specifically handles cases where capital gains are erroneously included in dividend totals.
*   **100x Errors:** Detects if a dividend is 100x too large or small relative to the price drop on the ex-dividend date.
*   **Missing Adjustments:** If a dividend exists but `Adj Close` equals `Close`, the system manually calculates and applies the adjustment.
*   **Duplicates:** Removes duplicate dividend entries occurring within a 7-day window.

Sources: [yfinance/scrapers/history.py:401](), [doc/source/advanced/price_repair.rst:105-115]()

### 3. Unit Mixups (`_fix_unit_mixups`)
Commonly referred to as "100x errors," these occur when Yahoo mixes up dollars/cents or pounds/pence.
*   **Isolated Errors**: Uses statistical analysis to find isolated outliers that are exactly 100x or 0.01x the surrounding price action.
*   **Unit Switches**: Detects "regime changes" where Yahoo permanently switches the reporting unit at a specific date.

Sources: [yfinance/scrapers/history.py:410](), [doc/source/advanced/price_repair.rst:84-90]()

### 4. Zero and Missing Data (`_fix_zeroes`)
If a row contains zero volume or zero price despite market activity, the system attempts to fill it.
*   **Intraday Reconstruction:** If a daily (1d) bar is missing or zero, the system fetches 1h or 1m data to reconstruct the OHLCV values.
*   **Interpolation:** If reconstruction is impossible (e.g., data is too old for finer intervals), it uses adjacent values.

Sources: [yfinance/scrapers/history.py:404-412](), [doc/source/advanced/price_repair.rst:46-56]()

### 5. Stock Split Repair (`_fix_bad_stock_splits`)
Detects cases where a split is recorded in the metadata but the historical price series was not back-adjusted by Yahoo. It calibrates the split ratio by comparing prices immediately before and after the split date.

Sources: [yfinance/scrapers/history.py:411](), [doc/source/advanced/price_repair.rst:29-34]()

## The Reconstruction Engine

When the system detects a "bad" data point that cannot be fixed by simple scaling, it triggers the reconstruction engine. This engine fetches data at a smaller interval to rebuild the target interval.

### Data Flow: Reconstruction Logic

```mermaid
sequenceDiagram
    participant PH as PriceHistory._fix_zeroes()
    participant RE as _reconstruct_intervals_batch()
    participant API as Yahoo Finance API (v8/chart)

    PH->>RE: Identify indices with zeroes
    RE->>RE: Determine best sub-interval (e.g., 1d -> 1h)
    RE->>API: Fetch sub-interval data for gap periods
    API-->>RE: Return granular OHLCV
    RE->>RE: Aggregate granular data to target interval
    RE->>RE: Calibrate (Adjust for splits/dividends)
    RE-->>PH: Return reconstructed rows
```

Sources: [yfinance/scrapers/history.py:558-850]()

## Interval Constraints and Resampling

Yahoo's data adjustment for multi-day intervals (weekly, monthly) is often flawed. To solve this, `yfinance` changes the fetch strategy when `repair=True`:

| Requested Interval | Internal Action | Reason |
| :--- | :--- | :--- |
| `1wk`, `1mo`, `3mo` | Fetch `1d` -> Repair -> Resample | Yahoo's multi-day dividend adjustment is "fundamentally broken". |
| `5d` | **Error** | Not supported with repair due to Yahoo's nonsensical 5d interval logic. |

Sources: [yfinance/scrapers/history.py:98-124](), [doc/source/advanced/price_repair.rst:121-124]()

## Technical Limitations

*   **Recursion Depth:** To prevent infinite loops during reconstruction (e.g., 1h repairing 1d, then 1m repairing 1h), the system tracks depth using the `_reconstruct_start_interval` attribute.
*   **Data Retention:** Reconstruction is limited by Yahoo's lookback windows for granular data:
    *   `1m`: 7 days.
    *   `2m-90m`: 60 days.
    *   `1h`: 730 days.
*   **False Positives:** Fixing dividends based on price action (the "drop") can occasionally mistake high volatility for a dividend error. This risk is minimized by establishing a volatility baseline from a larger window of data.

Sources: [yfinance/scrapers/history.py:33](), [yfinance/scrapers/history.py:163-170](), [doc/source/advanced/price_repair.rst:121-125]()

## Repaired Metadata

When a repair occurs, the resulting `pandas.DataFrame` includes a metadata column:
*   **`Repaired?`**: A boolean column indicating if the OHLCV data for that row was modified.
*   *Note:* Changes to `Adj Close` only (from `_fix_bad_div_adjust`) do not trigger the `Repaired?` flag as the underlying trade data (Close) remained valid.

Sources: [doc/source/advanced/price_repair.rst:7-16](), [tests/data/SCR-TO-1d-bad-div-fixed.csv:1]()

---

# Page: Caching and Performance

# Caching and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_cache_noperms.py](tests/test_cache_noperms.py)
- [tests/test_calendars.py](tests/test_calendars.py)
- [yfinance/cache.py](yfinance/cache.py)
- [yfinance/data.py](yfinance/data.py)
- [yfinance/scrapers/analysis.py](yfinance/scrapers/analysis.py)
- [yfinance/scrapers/holders.py](yfinance/scrapers/holders.py)
- [yfinance/screener/screener.py](yfinance/screener/screener.py)

</details>



This document covers the comprehensive caching system in yfinance that optimizes performance by reducing redundant API calls to Yahoo Finance. The caching architecture includes specialized caches for timezone data, authentication cookies, and security identifier mappings, all backed by persistent SQLite databases.

For information about data repair and validation, see [6.1](). For details about the HTTP client and data retrieval system, see [3.2]().

## Cache Architecture Overview

The yfinance caching system consists of three specialized cache subsystems, each designed to optimize different aspects of data retrieval and persistence. All caches share a common architecture pattern with lazy initialization, graceful degradation, and persistent storage.

Title: Cache Subsystem Relationships
```mermaid
graph TB
    subgraph "Cache Types"
        TzCache["_TzCache<br/>Timezone Data"]
        CookieCache["_CookieCache<br/>Authentication Cookies"]
        ISINCache["_ISINCache<br/>ISIN→Ticker Mappings"]
    end
    
    subgraph "Manager Layer"
        TzManager["_TzCacheManager"]
        CookieManager["_CookieCacheManager"]
        ISINManager["_ISINCacheManager"]
    end
    
    subgraph "Database Layer"
        TzDB["_TzDBManager<br/>tkr-tz.db"]
        CookieDB["_CookieDBManager<br/>cookies.db"]
        ISINDB["_ISINDBManager<br/>isin-tkr.db"]
    end
    
    subgraph "Storage Location"
        CacheDir["user_cache_dir()/py-yfinance"]
    end
    
    TzManager --> TzCache
    CookieManager --> CookieCache
    ISINManager --> ISINCache
    
    TzCache --> TzDB
    CookieCache --> CookieDB
    ISINCache --> ISINDB
    
    TzDB --> CacheDir
    CookieDB --> CacheDir
    ISINDB --> CacheDir
```

**Cache Architecture Components**

| Component | Purpose | Database File | Schema |
|-----------|---------|---------------|---------|
| `_TzCache` | Timezone mappings for tickers | `tkr-tz.db` | `_TZ_KV` (key-value) |
| `_CookieCache` | Authentication cookies by strategy | `cookies.db` | `_CookieSchema` (strategy, timestamp, blob) |
| `_ISINCache` | ISIN to ticker mappings | `isin-tkr.db` | `_ISIN_KV` (key-value with timestamp) |

Sources: [yfinance/cache.py:11-120](), [yfinance/cache.py:211-322](), [yfinance/cache.py:421-518]()

## Cache Initialization and Management

Each cache follows a consistent initialization pattern with thread-safe lazy loading and graceful degradation when cache operations fail. The system uses a global `_cache_init_lock` to prevent race conditions during startup.

Title: Thread-Safe Cache Initialization Flow
```mermaid
sequenceDiagram
    participant App as "Application"
    participant Manager as "_TzCacheManager"
    participant Cache as "_TzCache"
    participant DBManager as "_TzDBManager"
    participant SQLite as "SQLite Database"
    
    App->>Manager: "get_tz_cache()"
    Manager->>Manager: "Check _tz_cache is None"
    Manager->>Manager: "Acquire _cache_init_lock"
    Manager->>Cache: "Create _TzCache()"
    Cache->>Cache: "initialised = -1"
    App->>Cache: "lookup(key)"
    Cache->>Cache: "Check initialised == -1"
    Cache->>Cache: "Call initialise()"
    Cache->>DBManager: "get_database()"
    DBManager->>DBManager: "Create cache directory"
    DBManager->>SQLite: "Create SQLite connection"
    SQLite-->>DBManager: "Database handle"
    DBManager-->>Cache: "Database instance"
    Cache->>SQLite: "Connect and create tables"
    Cache->>Cache: "initialised = 1 (success)"
    Cache->>SQLite: "Execute lookup query"
    SQLite-->>Cache: "Query result"
    Cache-->>App: "Cached value or None"
```

**Initialization States**

| State | Value | Meaning |
|-------|-------|---------|
| Uninitialized | `-1` | Cache not yet initialized |
| Failed | `0` | Initialization failed, use dummy mode |
| Success | `1` | Cache successfully initialized |

Sources: [yfinance/cache.py:11-12](), [yfinance/cache.py:41-45](), [yfinance/cache.py:120-158]()

## SQLite Database Configuration

All caches use SQLite databases via the `peewee` ORM, configured with optimized pragmas for performance and reliability. The databases are configured with Write-Ahead Logging (WAL) mode for better concurrent access and a negative `cache_size` for memory-based caching.

Title: Database Persistence Configuration
```mermaid
graph LR
    subgraph "SQLite Configuration"
        WAL["journal_mode: wal"]
        Cache["cache_size: -64"]
        WithoutRowid["without_rowid: True"]
    end
    
    subgraph "Database Files"
        TzDB["tkr-tz.db"]
        CookieDB["cookies.db"]
        ISINDB["isin-tkr.db"]
    end
    
    subgraph "Cache Directory"
        UserCache["platformdirs.user_cache_dir()"]
        PyYfinance["py-yfinance/"]
    end
    
    WAL --> TzDB
    WAL --> CookieDB
    WAL --> ISINDB
    
    Cache --> TzDB
    Cache --> CookieDB
    Cache --> ISINDB
    
    WithoutRowid --> TzDB
    WithoutRowid --> ISINDB
    
    UserCache --> PyYfinance
    PyYfinance --> TzDB
    PyYfinance --> CookieDB
    PyYfinance --> ISINDB
```

**SQLite Pragma Settings**

| Setting | Value | Purpose |
|---------|-------|---------|
| `journal_mode` | `wal` | Write-Ahead Logging for concurrent access |
| `cache_size` | `-64` | 64KB of memory-based page cache |
| `without_rowid` | `True` | Optimization for key-value tables (supported by `_TZ_KV` and `_ISIN_KV`) |

Sources: [yfinance/cache.py:85-88](), [yfinance/cache.py:280-283](), [yfinance/cache.py:490-493](), [yfinance/cache.py:116-116]()

## HTTP Call Memoization

To optimize repetitive network calls within a single execution session, `yfinance` utilizes a custom memoization decorator `lru_cache_freezeargs`.

### lru_cache_freezeargs Decorator
Since standard `functools.lru_cache` requires arguments to be hashable, this decorator transforms mutable dictionary and list arguments into immutable `frozendict` and `tuple` types before passing them to the cached function.

Title: Argument Freezing for Memoization
```mermaid
graph LR
    Input["Function Call (dict/list)"] --> Decorator["lru_cache_freezeargs"]
    Decorator --> Freeze["Convert to frozendict/tuple"]
    Freeze --> LRU["functools.lru_cache"]
    LRU --> Result["Cached Response"]
```

Sources: [yfinance/data.py:34-52]()

## Cookie Cache System

The cookie cache (`_CookieCache`) stores authentication cookies by strategy to maintain session state across requests. Cookies are serialized using `pickle` and stored with timestamps for age tracking.

### Cookie Storage Schema

Title: Cookie Serialization and Persistence
```mermaid
graph TB
    subgraph "CookieCache Schema"
        CookieSchema["_CookieSchema Model"]
        Strategy["strategy: CharField (Primary)"]
        FetchDate["fetch_date: ISODateTimeField"]
        CookieBytes["cookie_bytes: BlobField"]
    end
    
    subgraph "Cookie Serialization"
        Pickle["pickle.dumps()"]
        Unpickle["pickle.loads()"]
        Protocol["HIGHEST_PROTOCOL"]
    end
    
    subgraph "Age Tracking"
        CurrentTime["datetime.now()"]
        Age["age = now - fetch_date"]
        Return["{'cookie': cookie, 'age': age}"]
    end
    
    Strategy --> CookieSchema
    FetchDate --> CookieSchema
    CookieBytes --> CookieSchema
    
    Pickle --> CookieBytes
    CookieBytes --> Unpickle
    Protocol --> Pickle
    
    CurrentTime --> Age
    FetchDate --> Age
    Age --> Return
```

**Cookie Cache Features**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Serialization | `pickle.dumps()` with `HIGHEST_PROTOCOL` | Efficient binary storage of `curl_cffi` cookie jars |
| Timestamps | `ISODateTimeField` | Track cookie age for expiration checks |
| Strategy-based | Primary key on strategy string | Supports both 'basic' and 'csrf' auth methods |

Sources: [yfinance/cache.py:301-322](), [yfinance/cache.py:366-382](), [yfinance/cache.py:396-403](), [yfinance/data.py:165-185]()

## ISIN Cache System

The ISIN cache (`_ISINCache`) maps International Securities Identification Numbers to ticker symbols. This cache includes automatic cleanup of old entries to ensure data freshness.

### ISIN Cache Lifecycle

Title: ISIN Data Freshness Logic
```mermaid
graph TB
    subgraph "ISIN Storage"
        ISINKV["_ISIN_KV Model"]
        Key["key: CharField (Primary)"]
        Value["value: CharField (Nullable)"]
        CreatedAt["created_at: DateTimeField"]
    end
    
    subgraph "Cleanup Logic"
        OneWeek["1 week threshold"]
        OldRows["Old rows with same value"]
        Delete["Automatic deletion"]
    end
    
    subgraph "Conflict Resolution"
        IntegrityError["IntegrityError"]
        Update["Update existing record"]
        NewTimestamp["created_at = now()"]
    end
    
    ISINKV --> Key
    ISINKV --> Value
    ISINKV --> CreatedAt
    
    OneWeek --> OldRows
    OldRows --> Delete
    
    IntegrityError --> Update
    Update --> NewTimestamp
```

**ISIN Cache Cleanup Process**
The ISIN cache automatically removes duplicate mappings older than one week when storing new entries to prevent stale identifier mappings.

Sources: [yfinance/cache.py:511-518](), [yfinance/cache.py:596-602](), [yfinance/cache.py:607-614]()

## Performance Optimizations

The caching system implements several performance optimizations to minimize latency and resource usage.

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| Thread Safety | `_cache_init_lock` and `db.atomic()` | Safe concurrent access from multiple `Ticker` objects |
| Lazy Loading | Initialization on first `lookup()` or `store()` | Zero overhead if caching features are not used |
| Resource Cleanup | `atexit.register(_TzDBManager.close_db)` | Graceful closure of SQLite handles on process exit |
| Dummy Mode | `_TzCacheDummy` / `_CookieCacheDummy` | Fallback if file system access is denied |

Sources: [yfinance/cache.py:11](), [yfinance/cache.py:106](), [yfinance/cache.py:132-136](), [yfinance/cache.py:193-194]()

## Cache Configuration and Management

The caching system provides utilities for configuring cache location. This is useful for environments with restricted write access (e.g., AWS Lambda, read-only containers).

### Cache Location Management

Title: Cache Path Configuration
```mermaid
graph LR
    subgraph "Default Location"
        PlatformDirs["platformdirs.user_cache_dir()"]
        PyYfinanceDir["py-yfinance/"]
    end
    
    subgraph "Custom Location"
        SetLocation["set_tz_cache_location(cache_dir)"]
        TzLocation["_TzDBManager.set_location()"]
        CookieLocation["_CookieDBManager.set_location()"]
        ISINLocation["_ISINDBManager.set_location()"]
    end
    
    subgraph "Validation"
        CreateDir["os.makedirs()"]
        CheckAccess["R_OK and W_OK"]
        CacheException["*CacheException"]
    end
    
    PlatformDirs --> PyYfinanceDir
    
    SetLocation --> TzLocation
    SetLocation --> CookieLocation
    SetLocation --> ISINLocation
    
    CreateDir --> CheckAccess
    CheckAccess --> CacheException
```

**Cache Management Functions**

| Function | Purpose |
|----------|---------|
| `set_tz_cache_location(cache_dir)` | Global override for the SQLite cache directory. |
| `get_tz_cache()` | Retrieves the active `_TzCache` instance. |
| `get_cookie_cache()` | Retrieves the active `_CookieCache` instance. |

Sources: [yfinance/cache.py:72-83](), [yfinance/cache.py:95-103](), [yfinance/cache.py:625-639]()

---

# Page: Exception Handling and Debugging

# Exception Handling and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/advanced/config.rst](doc/source/advanced/config.rst)
- [tests/test_ticker.py](tests/test_ticker.py)
- [tests/test_ticker_locale.py](tests/test_ticker_locale.py)
- [yfinance/base.py](yfinance/base.py)
- [yfinance/config.py](yfinance/config.py)
- [yfinance/exceptions.py](yfinance/exceptions.py)
- [yfinance/scrapers/history.py](yfinance/scrapers/history.py)
- [yfinance/utils.py](yfinance/utils.py)

</details>



This document covers the comprehensive exception handling and debugging infrastructure in yfinance. This includes the custom exception hierarchy, the `IndentLoggerAdapter` for hierarchical logging, global configuration settings like `yf.config.debug.hide_exceptions`, and the internal mechanisms for tracking errors across ticker operations.

## Exception Hierarchy

The yfinance library defines a structured hierarchy of custom exceptions that provide specific error contexts for different failure scenarios. All custom exceptions inherit from `YFException`.

### Exception Class Diagram

```mermaid
classDiagram
    class Exception {
        <<built-in>>
    }
    class NotImplementedError {
        <<built-in>>
    }
    class YFException {
        +__init__(description)
    }
    class YFDataException {
    }
    class YFNotImplementedError {
        +__init__(method_name)
    }
    class YFTickerMissingError {
        +ticker: str
        +rationale: str
        +__init__(ticker, rationale)
    }
    class YFTzMissingError {
        +__init__(ticker)
    }
    class YFPricesMissingError {
        +debug_info: str
        +__init__(ticker, debug_info)
    }
    class YFEarningsDateMissing {
        +__init__(ticker)
    }
    class YFInvalidPeriodError {
        +ticker: str
        +invalid_period: str
        +valid_ranges: str
        +__init__(ticker, invalid_period, valid_ranges)
    }
    class YFRateLimitError {
        +__init__()
    }

    Exception <|-- YFException
    NotImplementedError <|-- YFNotImplementedError
    YFException <|-- YFDataException
    YFException <|-- YFTickerMissingError
    YFException <|-- YFInvalidPeriodError
    YFException <|-- YFRateLimitError
    YFTickerMissingError <|-- YFTzMissingError
    YFTickerMissingError <|-- YFPricesMissingError
    YFTickerMissingError <|-- YFEarningsDateMissing
```

**Exception Categories**

| Exception Class | Purpose | Usage Context |
|-----------------|---------|---------------|
| `YFException` | Base exception for all yfinance errors | Generic yfinance failures [yfinance/exceptions.py:1-3]() |
| `YFDataException` | Data-related errors | Data processing failures [yfinance/exceptions.py:6-7]() |
| `YFNotImplementedError` | Unimplemented features | Missing API functionality [yfinance/exceptions.py:10-13]() |
| `YFTickerMissingError` | Ticker-specific failures | Delisted or invalid tickers [yfinance/exceptions.py:15-20]() |
| `YFTzMissingError` | Missing timezone data | Timezone resolution failures [yfinance/exceptions.py:22-25]() |
| `YFPricesMissingError` | Price data unavailable | Historical data fetch failures [yfinance/exceptions.py:27-34]() |
| `YFInvalidPeriodError` | Invalid period parameters | Period validation failures [yfinance/exceptions.py:42-49]() |
| `YFRateLimitError` | Rate limiting by Yahoo | API throttling responses [yfinance/exceptions.py:51-54]() |

Sources: [yfinance/exceptions.py:1-54]()

## Debugging Configuration

The library uses a global configuration object `YfConfig` (exposed as `yf.config`) to manage debugging behavior. This is implemented via a `ConfigMgr` and `NestedConfig` structure.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `yf.config.debug.hide_exceptions` | `bool` | `True` | If `True`, exceptions are caught and logged as errors instead of crashing the program. [yfinance/config.py:34]() |
| `yf.config.debug.logging` | `bool` | `False` | Enables verbose, hierarchical debug logging. [yfinance/config.py:35]() |

### Exception Suppression Logic
In many core methods, such as `_fetch_ticker_tz`, the library checks `YfConfig.debug.hide_exceptions` before deciding whether to re-raise an error or simply log it and return `None`.

```python
except Exception as e:
    if not YfConfig.debug.hide_exceptions:
        raise
    logger.error(f"Failed to get ticker '{self.ticker}' reason: {e}")
    return None
```
Sources: [yfinance/base.py:187-191](), [yfinance/config.py:21-61](), [doc/source/advanced/config.rst:43-57]()

## Hierarchical Logging System

yfinance implements a specialized logging system to make complex, nested operations (like price repair) readable in the console.

### Logging Components

| Entity | Role | File Reference |
|--------|------|----------------|
| `IndentLoggerAdapter` | Prepends indentation spaces to log messages based on current depth. | [yfinance/utils.py:87-94]() |
| `IndentationContext` | Context manager that increments/decrements `_indentation_level`. | [yfinance/utils.py:100-109]() |
| `log_indent_decorator` | Decorator that wraps functions to provide entry/exit logs and indentation. | [yfinance/utils.py:116-128]() |
| `MultiLineFormatter` | Ensures that multi-line log messages maintain proper indentation and padding. | [yfinance/utils.py:131-156]() |
| `YFLogFormatter` | Appends metadata like `yf_symbol` or `yf_interval` to log records. | [yfinance/utils.py:163-174]() |

### Indentation Data Flow

```mermaid
sequenceDiagram
    participant App
    participant "TickerBase.history()" as History
    participant "PriceHistory.history()" as PH_History
    participant "IndentLoggerAdapter" as Logger

    App->>History: Call history()
    Note over History: @log_indent_decorator
    History->>Logger: DEBUG: Entering history()
    History->>PH_History: Internal call
    Note over PH_History: @log_indent_decorator
    PH_History->>Logger: DEBUG:   Entering history()
    PH_History->>Logger: DEBUG:   "Querying Yahoo..."
    PH_History->>History: Return DataFrame
    History->>Logger: DEBUG: Exiting history()
```

Sources: [yfinance/utils.py:87-128](), [yfinance/base.py:127-129](), [yfinance/scrapers/history.py:37-42]()

## Error Handling Patterns

### Error State Management
Errors encountered during data fetching are often stored locally within the scraper instance to allow the parent `Ticker` object or `download()` function to report them without immediate crashes.

| Storage Location | Purpose |
|------------------|---------|
| `PriceHistory._last_error` | Stores the last error message string encountered during price fetching. [yfinance/scrapers/history.py:35]() |
| `YfConfig.debug.hide_exceptions` | Global gatekeeper for whether to raise or log errors. [yfinance/config.py:34]() |

### Rate Limit Handling
`YFRateLimitError` is treated as a critical exception and is typically propagated immediately, bypassing the standard exception hiding logic to ensure the user is aware of API throttling.

```python
try:
    data = self._data.cache_get(url=url, params=params, timeout=timeout)
    data = data.json()
except YFRateLimitError:
    # Must propagate this
    raise
```
Sources: [yfinance/base.py:184-186](), [yfinance/scrapers/history.py:15-16]()

### Timezone Missing Errors
In `history()`, if a timezone cannot be resolved for a ticker (often indicating it is delisted or invalid), a `YFTzMissingError` is raised or logged. This is critical because yfinance requires a timezone to correctly parse date-based queries.

```python
if tz is None:
    # Every valid ticker has a timezone. A missing timezone is a problem.
    _exception = YFTzMissingError(self.ticker)
    err_msg = str(_exception)
    self._last_error = err_msg.split(': ', 1)[1]
    if raise_errors or (not YfConfig.debug.hide_exceptions):
        raise _exception
    else:
        logger.error(err_msg)
    return utils.empty_df()
```
Sources: [yfinance/scrapers/history.py:108-115](), [yfinance/scrapers/history.py:133-140]()

## Debug Mode Utility
While `yf.config.debug.logging = True` is the preferred method, the library maintains `enable_debug_mode()` for backward compatibility. This utility configures a `StreamHandler` with the `MultiLineFormatter` and sets the `yfinance` logger to `DEBUG` level.

Sources: [yfinance/utils.py:194-213]()

---

# Page: Protocol Buffers and Data Serialization

# Protocol Buffers and Data Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [yfinance/live.py](yfinance/live.py)
- [yfinance/pricing.proto](yfinance/pricing.proto)
- [yfinance/pricing_pb2.py](yfinance/pricing_pb2.py)

</details>



This document covers the Protocol Buffer (protobuf) schema definitions and data serialization mechanisms used within yfinance. The primary purpose is to define the data structures for real-time market data received via WebSocket connections and internal data serialization formats.

For information about WebSocket-based live data streaming that utilizes these protobuf definitions, see [4.6 Live Data Streaming](). For details about general caching and performance optimizations, see [6.2 Caching and Performance]().

## Protocol Buffer Schema Overview

The yfinance library uses Protocol Buffers for efficient serialization and deserialization of financial market data, particularly for real-time data streams. The schema is defined in a single protobuf file that generates Python bindings for structured data handling.

**Protocol Buffer Schema Architecture**
```mermaid
graph TB
    A["pricing.proto"] --> B["protoc compiler"]
    B --> C["pricing_pb2.py"]
    C --> D["PricingData class"]
    D --> E["BaseWebSocket._decode_message"]
    D --> F["Live data serialization"]
    
    G["Yahoo Finance WebSocket"] --> H["Base64 Encoded Protobuf"]
    H --> I["base64.b64decode"]
    I --> D
    D --> J["MessageToDict"]
    J --> K["User Application Callback"]
```

Sources: [yfinance/pricing.proto:1-37](), [yfinance/pricing_pb2.py:1-34](), [yfinance/live.py:24-39]()

## PricingData Message Structure

The core data structure is the `PricingData` message, defined in `pricing.proto` [yfinance/pricing.proto:3](), which encompasses comprehensive financial market data for various asset types including stocks, options, and cryptocurrencies.

### Field Categories

The `PricingData` message contains 33 fields organized into logical categories:

| Category | Fields | Purpose |
|----------|--------|---------|
| **Identity** | `id`, `short_name`, `underlying_symbol` | Asset identification |
| **Pricing** | `price`, `open_price`, `previous_close`, `change`, `change_percent` | Core price data |
| **Market Data** | `bid`, `ask`, `bid_size`, `ask_size`, `last_size` | Order book information |
| **Volume** | `day_volume`, `vol_24hr`, `vol_all_currencies` | Trading volume metrics |
| **Daily Range** | `day_high`, `day_low` | Intraday price bounds |
| **Options** | `strike_price`, `expire_date`, `options_type`, `mini_option`, `open_interest` | Derivatives data |
| **Metadata** | `currency`, `exchange`, `quote_type`, `market_hours`, `from_currency`, `last_market` | Market context |
| **Crypto** | `circulating_supply`, `market_cap` | Cryptocurrency metrics |
| **Technical** | `time`, `price_hint` | Technical fields |

### Field Definitions

**Core Message Structure**
```mermaid
classDiagram
    class PricingData {
        +string id
        +float price
        +sint64 time
        +string currency
        +string exchange
        +int32 quote_type
        +int32 market_hours
        +float change_percent
        +sint64 day_volume
        +float day_high
        +float day_low
        +float change
        +string short_name
        +sint64 expire_date
        +float open_price
        +float previous_close
        +float strike_price
        +string underlying_symbol
        +sint64 open_interest
        +sint64 options_type
        +sint64 mini_option
        +sint64 last_size
        +float bid
        +sint64 bid_size
        +float ask
        +sint64 ask_size
        +sint64 price_hint
        +sint64 vol_24hr
        +sint64 vol_all_currencies
        +string from_currency
        +string last_market
        +double circulating_supply
        +double market_cap
    }
```

Sources: [yfinance/pricing.proto:3-37]()

## Decoding and Data Flow

The `yfinance` library handles the conversion of raw binary data from the WebSocket into Python-native dictionaries.

### Binary Decoding Process

The decoding logic is encapsulated in the `BaseWebSocket._decode_message` method [yfinance/live.py:24](). The process follows these steps:
1.  **Base64 Decoding**: The WebSocket message payload (a base64 string) is decoded into raw bytes [yfinance/live.py:26]().
2.  **Protobuf Parsing**: An instance of `PricingData` is created [yfinance/live.py:27](), and the bytes are parsed using `ParseFromString` [yfinance/live.py:28]().
3.  **Dictionary Conversion**: The protobuf object is converted to a Python dictionary using `MessageToDict` from `google.protobuf.json_format`, preserving the original field names as defined in the `.proto` file [yfinance/live.py:29]().

### Error Handling

If decoding fails, the system checks `YfConfig.debug.hide_exceptions` [yfinance/live.py:31](). If exceptions are not hidden, it re-raises; otherwise, it logs the error via `self.logger.error` [yfinance/live.py:33]() and returns a dictionary containing the error message and the raw base64 data [yfinance/live.py:36-39]().

**Live Data Decoding Flow**
```mermaid
sequenceDiagram
    participant WS as "AsyncWebSocket"
    participant BW as "BaseWebSocket"
    participant PB as "pricing_pb2.PricingData"
    participant UI as "User Callback"

    WS->>WS: "listen() receives JSON"
    WS->>BW: "_decode_message(base64_str)"
    BW->>BW: "base64.b64decode()"
    BW->>PB: "ParseFromString(bytes)"
    PB-->>BW: "PricingData Object"
    BW->>BW: "MessageToDict()"
    BW-->>WS: "dict (decoded_message)"
    WS->>UI: "message_handler(decoded_message)"
```

Sources: [yfinance/live.py:160-171](), [yfinance/live.py:24-39](), [yfinance/pricing_pb2.py:22-26]()

## Data Type Specifications

The protobuf schema uses specific data types optimized for financial data:

### Numeric Types

| Proto Type | Python Type | Usage | Fields |
|------------|-------------|-------|--------|
| `float` | `float` | Price values, percentages | `price`, `change_percent`, `day_high`, `day_low`, `change`, `open_price`, `previous_close`, `strike_price`, `bid`, `ask` |
| `double` | `float` | Large numeric values | `circulating_supply`, `market_cap` |
| `sint64` | `int` | Signed integers, timestamps | `time`, `day_volume`, `expire_date`, `open_interest`, `options_type`, `mini_option`, `last_size`, `bid_size`, `ask_size`, `price_hint`, `vol_24hr`, `vol_all_currencies` |
| `int32` | `int` | Enumerated values | `quote_type`, `market_hours` |

### String Types

String fields handle textual data and identifiers:
- **Asset Identifiers**: `id`, `short_name`, `underlying_symbol`
- **Market Context**: `currency`, `exchange`, `from_currency`, `last_market`

Sources: [yfinance/pricing.proto:4-36]()

## Serialization Performance

Protocol Buffers provide several advantages for financial data serialization:

1.  **Compact Binary Format**: Significantly smaller than JSON for numeric-heavy financial data, which is critical for the high-frequency updates in `AsyncWebSocket` [yfinance/live.py:160-163]().
2.  **Fast Parsing**: Optimized implementation with Python bindings in `pricing_pb2.py` [yfinance/pricing_pb2.py:17-32]().
3.  **Type Safety**: The `PricingData` class ensures that data received from Yahoo Finance adheres to the expected schema before it reaches the user-defined `message_handler` [yfinance/live.py:165-171]().

Sources: [yfinance/pricing_pb2.py:17-33](), [yfinance/live.py:24-39](), [.github/workflows/ruff.yml:21]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/context.py](tests/context.py)
- [tests/data/AV-L-1wk-bad-stock-split-fixed.csv](tests/data/AV-L-1wk-bad-stock-split-fixed.csv)
- [tests/test_download_concurrency.py](tests/test_download_concurrency.py)
- [tests/test_multi.py](tests/test_multi.py)
- [tests/test_price_repair.py](tests/test_price_repair.py)
- [tests/test_prices.py](tests/test_prices.py)
- [tests/test_ticker.py](tests/test_ticker.py)
- [tests/test_utils.py](tests/test_utils.py)
- [yfinance/exceptions.py](yfinance/exceptions.py)
- [yfinance/scrapers/history.py](yfinance/scrapers/history.py)
- [yfinance/shared.py](yfinance/shared.py)

</details>



This document covers the comprehensive testing framework and quality assurance practices implemented in `yfinance`. The testing system ensures data integrity, validates API functionality, and maintains reliability across different market conditions and data scenarios.

For information about the core data retrieval mechanisms being tested, see [Core Architecture](#3). For details about the price repair system that many tests validate, see [Price Repair System](#6.1).

## Test Architecture Overview

The `yfinance` testing framework follows a multi-layered approach that validates both individual components and end-to-end functionality using real market data and local fixtures.

```mermaid
graph TB
    subgraph "Test Organization"
        A["test_ticker.py"] --> B["TestTicker"]
        H["test_prices.py"] --> I["TestPriceHistory"]
        J["test_utils.py"] --> L["TestDateIntervalCheck"]
        M["test_price_repair.py"] --> O["TestPriceRepair"]
        P["test_multi.py"] --> Q["TestDownloadThreadSafety"]
        R["test_download_concurrency.py"] --> S["TestDownloadConcurrency"]
    end
    
    subgraph "Test Infrastructure"
        T["context.py"] --> U["session_gbl"]
        T --> V["testing_cache_dirpath"]
        T --> W["set_tz_cache_location"]
    end
    
    subgraph "Test Data"
        X["tests/data/*.csv"] --> Y["Raw Error Data"]
        X --> Z["Fixed Truth Data"]
    end
    
    B --> U
    I --> U
    O --> X
    Q --> U
    S --> U
```

**Test Architecture Components**

Sources: [tests/test_ticker.py:1-77](), [tests/test_prices.py:1-13](), [tests/test_price_repair.py:1-12](), [tests/test_multi.py:1-12](), [tests/context.py:1-29](), [tests/test_download_concurrency.py:1-14]()

## Test Categories and Organization

The testing framework is organized into distinct categories, each focusing on specific aspects of the library's functionality. For details, see [Test Suite Organization](#7.1).

### Core Functionality Tests

The primary test suite in `test_ticker.py` validates essential ticker operations and data retrieval:

| Test Class | Purpose | Key Validations |
|------------|---------|-----------------|
| `TestTicker` | Basic ticker functionality | Data types, error handling, attribute validation |
| `test_getTz` | Timezone management | Cache storage and `_get_ticker_tz` resolution |
| `test_badTicker` | Resilience | Behavior with delisted or invalid symbols |

```mermaid
graph LR
    A["ticker_attributes"] --> B["assert_attribute_type"]
    B --> C["Type Validation"]
    
    D["TestTicker.test_getTz"] --> E["yf.cache.get_tz_cache"]
    D --> F["_get_ticker_tz"]
    
    G["TestTicker.test_badTicker"] --> H["Error Handling"]
    G --> I["YFNotImplementedError"]
    
    J["session_gbl"] --> D
    J --> G
```

The `ticker_attributes` tuple at [tests/test_ticker.py:26-60]() defines expected data types (e.g., `pd.DataFrame`, `pd.Series`, `dict`) for all ticker properties, enabling systematic validation via the `assert_attribute_type` helper [tests/test_ticker.py:62-75]().

Sources: [tests/test_ticker.py:26-60](), [tests/test_ticker.py:62-75](), [tests/test_ticker.py:93-132]()

### Price Data Validation Tests

Price history testing in `test_prices.py` focuses on data integrity and temporal consistency:

- **Daily Index Validation**: Ensuring daily, weekly, and monthly intervals align to time 00:00 [tests/test_prices.py:23-34]().
- **Multi-Ticker Alignment**: Validating that `yf.download` returns consistent ticker columns and indices [tests/test_prices.py:35-47]().
- **Event Merging**: Testing `yf.utils.safe_merge_dfs` to ensure dividends and splits merge correctly with intraday or future price rows [tests/test_prices.py:136-171]().
- **Duplicate Prevention**: Specific tests for hourly, daily, and weekly intervals to ensure no overlapping rows are returned [tests/test_prices.py:66-135]().

Sources: [tests/test_prices.py:23-171]()

### Data Repair Quality Assurance

The price repair system has extensive testing in `test_price_repair.py` to ensure data quality improvements. For details, see [Fixture Data and Repair Test Cases](#7.2).

- **100x Error Detection**: Tests like `test_repair_100x_random_weekly` validate the detection and correction of price scaling issues [tests/test_price_repair.py:138-167]().
- **Resampling Assumptions**: `TestPriceRepairAssumptions` verifies that resampled data (e.g., 1wk from 1d) matches Yahoo's native resampled output [tests/test_price_repair.py:25-90]().
- **Interval Reconstruction**: Validates `_reconstruct_intervals_batch` for complex repairs like 2m intervals which require 1m data [tests/test_price_repair.py:119-136]().

Sources: [tests/test_price_repair.py:25-167]()

### Concurrency and Thread Safety

Testing ensures that concurrent downloads do not leak data between threads via shared state:

- **Shared State Isolation**: `TestDownloadThreadSafety` mocks `_download_one` to verify that `shared._DFS` does not mix results from different calls [tests/test_multi.py:14-59]().
- **Global State Removal**: `TestDownloadConcurrency` asserts that `download()` no longer relies on module-level dicts in `yfinance.shared` as scratch space [tests/test_download_concurrency.py:43-54]().

Sources: [tests/test_multi.py:14-59](), [tests/test_download_concurrency.py:14-54](), [yfinance/shared.py:24-29]()

## Test Execution and Infrastructure

### The context.py Test Harness

The `tests/context.py` file sets up the environment for all tests:
- **Path Injection**: It adds the source directory to `sys.path` to ensure tests run against the local version of `yfinance` [tests/context.py:11-13]().
- **Cache Isolation**: It creates a dedicated testing cache directory `py-yfinance-testing` and configures `yfinance` to use it via `yf.set_tz_cache_location` [tests/context.py:20-21]().
- **Session Management**: Defines `session_gbl` for shared HTTP session management across test classes [tests/context.py:29-48]().

Sources: [tests/context.py:11-48]()

### Utility and Interval Testing

`test_utils.py` validates internal logic used for data alignment:
- **Interval Checks**: `TestDateIntervalCheck` validates `_dts_in_same_interval` across days, weeks (including year boundaries), months, and quarters [tests/test_utils.py:64-146]().
- **Period Parsing**: `TestUtils` checks `is_valid_period_format` for valid (e.g., "1d", "5wk") and invalid strings [tests/test_utils.py:44-62]().
- **Pandas Compatibility**: `TestPandas` ensures timezone-aware `pd.to_datetime` conversions behave as expected [tests/test_utils.py:21-42]().

Sources: [tests/test_utils.py:21-146]()

## Test Data Fixtures

The `tests/data/` directory contains CSV files representing "ground truth" or "known bad" data for offline testing. These are primarily used by `test_price_repair.py`.

| File Pattern | Description |
|--------------|-------------|
| `*-bad-stock-split.csv` | Data containing erroneous stock split adjustments. |
| `*-bad-div.csv` | Historical data containing dividend errors. |
| `*-fixed.csv` | The expected output after `yfinance` repair logic is applied (e.g., `AV-L-1wk-bad-stock-split-fixed.csv` [tests/data/AV-L-1wk-bad-stock-split-fixed.csv:1-24]()). |

Sources: [tests/data/AV-L-1wk-bad-stock-split-fixed.csv:1-24](), [tests/test_price_repair.py:100-102]()

---

# Page: Test Suite Organization

# Test Suite Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/context.py](tests/context.py)
- [tests/data/AV-L-1wk-bad-stock-split-fixed.csv](tests/data/AV-L-1wk-bad-stock-split-fixed.csv)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_cache_noperms.py](tests/test_cache_noperms.py)
- [tests/test_calendars.py](tests/test_calendars.py)
- [tests/test_download_concurrency.py](tests/test_download_concurrency.py)
- [tests/test_multi.py](tests/test_multi.py)
- [tests/test_price_repair.py](tests/test_price_repair.py)
- [tests/test_prices.py](tests/test_prices.py)
- [tests/test_utils.py](tests/test_utils.py)
- [yfinance/shared.py](yfinance/shared.py)

</details>



This document describes the layout of the `yfinance` test suite, the `context.py` harness, fixture data for offline repair testing, and the methodology for running tests. The test suite is designed to ensure data integrity, validate API interactions, and maintain the reliability of the price repair system across various financial instruments.

## Test Architecture Overview

The `yfinance` testing framework follows a multi-layered approach that validates individual utility functions, core ticker attributes, and end-to-end multi-ticker downloads.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Harness["Test Harness"]
        Fixtures["Data Fixtures"]
        Concurrency["Concurrency Tests"]
        RepairTests["Repair Validation"]
    end

    subgraph "Code Entity Space"
        Context["tests/context.py"]
        CSV["tests/data/*.csv"]
        Multi["tests/test_multi.py"]
        Concurrency2["tests/test_download_concurrency.py"]
        Repair["tests/test_price_repair.py"]
        Shared["yfinance/shared.py"]
    end

    Harness -.-> Context
    Fixtures -.-> CSV
    Concurrency -.-> Multi
    Concurrency -.-> Concurrency2
    RepairTests -.-> Repair
    
    Context -->|"Sets up"| Shared
    Repair -->|"Loads"| CSV
    Multi -->|"Mocks"| Shared
```

**Test Infrastructure Components**

Sources: [tests/context.py:1-48](), [tests/test_multi.py:11-61](), [tests/test_price_repair.py:1-136](), [yfinance/shared.py:22-29]()

## Test Suite Organization

The test suite is partitioned into specialized files, each targeting a specific subsystem of the library.

### Core Ticker and Price Tests
*   **`test_ticker.py`**: Validates the `Ticker` class, ensuring that attributes (history, financials, analyst data) return the correct data types and handle errors gracefully.
*   **`test_prices.py`**: Focuses on historical data retrieval. It includes checks for daily index alignment [tests/test_prices.py:23-34](), multi-ticker download consistency [tests/test_prices.py:35-52](), and logic for merging price data with corporate actions via `yf.utils.safe_merge_dfs` [tests/test_prices.py:136-171]().
*   **`test_price_repair.py`**: Validates the price repair engine. It tests resampling assumptions [tests/test_price_repair.py:25-90](), 100x unit mixup corrections [tests/test_price_repair.py:138-167](), and interval reconstruction for high-frequency data [tests/test_price_repair.py:119-136]().

### Specialized Subsystem Tests
*   **`test_utils.py`**: Tests internal logic such as date interval checks (`_dts_in_same_interval`) and period format validation [tests/test_utils.py:44-146]().
*   **`test_multi.py`** & **`test_download_concurrency.py`**: These files ensure that concurrent calls to `yf.download()` do not contaminate each other's data through shared state or module globals [tests/test_multi.py:13-61](), [tests/test_download_concurrency.py:22-54]().
*   **`test_cache.py`** & **`test_cache_noperms.py`**: Validate the `TzCacheManager` and other caching layers, including edge cases where the filesystem is read-only [tests/test_cache.py:18-52](), [tests/test_cache_noperms.py:17-53]().
*   **`test_calendars.py`**: Validates the `Calendars` scraper for earnings, IPOs, and economic events [tests/test_calendars.py:9-52]().

Sources: [tests/test_prices.py:1-171](), [tests/test_price_repair.py:1-167](), [tests/test_utils.py:1-146](), [tests/test_multi.py:1-61](), [tests/test_download_concurrency.py:1-58](), [tests/test_cache.py:1-56](), [tests/test_calendars.py:1-55]()

## The context.py Harness

The `tests/context.py` file acts as a central configuration hub for the test suite. It performs several critical setup tasks:

1.  **Path Management**: It modifies `sys.path` to ensure the local version of `yfinance` is tested rather than an installed package [tests/context.py:11-13]().
2.  **Cache Isolation**: It configures a dedicated testing cache directory (`py-yfinance-testing`) and uses `yf.set_tz_cache_location` to redirect timezone lookups there [tests/context.py:20-21]().
3.  **Automatic Cleanup**: If the testing cache is older than the current day, it is automatically purged to ensure fresh test runs [tests/context.py:22-26]().
4.  **Global Session**: It defines `session_gbl`, which allows for shared HTTP sessions (potentially with rate limiting or caching) across test classes [tests/context.py:29-48]().

Sources: [tests/context.py:1-48]()

## Fixture CSV Data Files

For offline validation of the price repair system, `yfinance` uses a set of CSV fixtures located in `tests/data/`. These files allow the test suite to verify that the library can correctly identify and fix known historical data errors without relying on live API responses.

### Naming Convention and Structure
The files follow a naming pattern: `TICKER-EXCHANGE-INTERVAL-ERROR_TYPE.csv` and a corresponding `*-fixed.csv` version.

| Fixture Type | Example File | Description |
| :--- | :--- | :--- |
| **Stock Split** | `AV-L-1wk-bad-stock-split-fixed.csv` | Validates reconstruction of weekly OHLCV data after a stock split [tests/data/AV-L-1wk-bad-stock-split-fixed.csv:1-24](). |
| **Dividend Repair** | `SCR-TO-1d-bad-div-fixed.csv` | Contains daily data where dividends were improperly accounted for in adjusted prices. |
| **100x Errors** | (Simulated in code) | `test_price_repair.py` generates synthetic 100x errors to test detection logic [tests/test_price_repair.py:138-167](). |

```mermaid
graph LR
    subgraph "Repair Test Flow"
        Raw["Raw CSV (Bad Data)"] --> RepairEngine["yfinance Repair Logic"]
        RepairEngine --> Result["Processed DataFrame"]
        Fixed["Fixed CSV (Truth)"] --> Comparison["Assert Equality"]
        Result --> Comparison
    end
```

Sources: [tests/data/AV-L-1wk-bad-stock-split-fixed.csv:1-30](), [tests/test_price_repair.py:138-167]()

## Running Tests Locally

Tests are written using the standard `unittest` framework. They can be executed from the root of the repository.

### Execution Commands
*   **Run all tests**: `python -m unittest discover tests`
*   **Run a specific file**: `python -m unittest tests/test_prices.py`
*   **Run a specific test class**: `python -m unittest tests.test_utils.TestDateIntervalCheck`

### Concurrency Considerations
When running tests, `yfinance` uses `threading.Lock` in `yfinance.shared` to manage access to internal data structures like `_DFS` and `_ERRORS` [yfinance/shared.py:24-29](). Tests in `test_multi.py` and `test_download_concurrency.py` specifically verify that these locks and thread-local contexts prevent data leakage during parallel `download()` calls [tests/test_multi.py:13-61](), [tests/test_download_concurrency.py:22-54]().

Sources: [tests/test_utils.py:1-10](), [yfinance/shared.py:22-29](), [tests/test_multi.py:13-61](), [tests/test_download_concurrency.py:1-58]()

---

# Page: Fixture Data and Repair Test Cases

# Fixture Data and Repair Test Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/__init__.py](tests/__init__.py)
- [tests/context.py](tests/context.py)
- [tests/data/4063-T-1d-bad-div-fixed.csv](tests/data/4063-T-1d-bad-div-fixed.csv)
- [tests/data/4063-T-1d-bad-div.csv](tests/data/4063-T-1d-bad-div.csv)
- [tests/data/AET-L-1d-100x-error-fixed.csv](tests/data/AET-L-1d-100x-error-fixed.csv)
- [tests/data/AV-L-1wk-bad-stock-split-fixed.csv](tests/data/AV-L-1wk-bad-stock-split-fixed.csv)
- [tests/data/DODFX-1d-cg-double-count-fixed.csv](tests/data/DODFX-1d-cg-double-count-fixed.csv)
- [tests/data/DODFX-1d-cg-double-count.csv](tests/data/DODFX-1d-cg-double-count.csv)
- [tests/data/JENYX-1d-cg-double-count-fixed.csv](tests/data/JENYX-1d-cg-double-count-fixed.csv)
- [tests/data/JENYX-1d-cg-double-count.csv](tests/data/JENYX-1d-cg-double-count.csv)
- [tests/data/NVT-L-1d-bad-div-fixed.csv](tests/data/NVT-L-1d-bad-div-fixed.csv)
- [tests/data/NVT-L-1d-bad-div.csv](tests/data/NVT-L-1d-bad-div.csv)
- [tests/data/SCR-TO-1d-bad-div-fixed.csv](tests/data/SCR-TO-1d-bad-div-fixed.csv)
- [tests/data/SCR-TO-1d-bad-div.csv](tests/data/SCR-TO-1d-bad-div.csv)
- [tests/data/VWILX-1d-cg-double-count-fixed.csv](tests/data/VWILX-1d-cg-double-count-fixed.csv)
- [tests/data/VWILX-1d-cg-double-count.csv](tests/data/VWILX-1d-cg-double-count.csv)

</details>



The `yfinance` library utilizes a suite of offline CSV fixture files located in `tests/data/` to validate its price repair logic. These fixtures provide a deterministic environment for testing the complex reconstruction and correction algorithms without relying on live Yahoo Finance API responses, which can be inconsistent or change over time.

## Purpose and Scope

The primary purpose of these fixtures is to support `test_price_repair.py` in verifying that the `PriceHistory` repair pipeline correctly identifies and fixes specific data anomalies. By providing both a "raw" (erroneous) file and a "fixed" (expected) file, the test suite can perform granular assertions on each stage of the repair process, including unit mixups (100x errors), dividend adjustment errors, and bad stock splits.

## Naming Convention

Fixture files follow a strict naming convention that allows the test runner to automatically associate data with specific test cases and error types:

`TICKER-EXCHANGE-INTERVAL-ERROR-TYPE[-fixed].csv`

| Component | Description | Examples |
| :--- | :--- | :--- |
| **TICKER** | The stock symbol used in the data. | `NVT`, `SCR`, `VWILX` |
| **EXCHANGE** | The exchange suffix (optional for US stocks). | `L` (London), `TO` (Toronto), `T` (Tokyo) |
| **INTERVAL** | The data resolution. | `1d`, `1wk` |
| **ERROR-TYPE** | The specific anomaly the fixture targets. | `bad-div`, `100x-error`, `cg-double-count` |
| **[-fixed]** | Optional suffix indicating the expected "correct" output. | `-fixed` |

**Examples:**
- `NVT-L-1d-bad-div.csv`: Raw daily data for NVT.L containing dividend errors. [tests/data/NVT-L-1d-bad-div.csv:1-1]()
- `NVT-L-1d-bad-div-fixed.csv`: The expected daily data for NVT.L after repair. [tests/data/NVT-L-1d-bad-div-fixed.csv:1-1]()

## Fixture Structure and Data Flow

The fixture files are standard CSVs containing OHLCV data along with corporate actions (`Dividends`, `Stock Splits`, `Capital Gains`). Files marked as `-fixed` often include a `Repaired?` boolean column to verify the metadata flag set by the repair engine.

### Implementation Diagram: Fixture-Driven Testing

The following diagram illustrates how `test_price_repair.py` consumes these fixtures to validate the `PriceHistory` repair logic.

**Fixture Consumption Logic**
```mermaid
graph TD
    subgraph "Test Data Storage (tests/data/)"
        RAW["RAW_CSV: TICKER-EXC-1d-ERR.csv"]
        FIXED["FIXED_CSV: TICKER-EXC-1d-ERR-fixed.csv"]
    end

    subgraph "Test Execution (test_price_repair.py)"
        LOAD_RAW["Load RAW into Pandas DataFrame"]
        MOCK["Mock Ticker.history() return value"]
        RUN_REPAIR["Invoke repair=True logic"]
        COMPARE["Compare Result vs FIXED_CSV"]
    end

    subgraph "Core Logic (price_history.py)"
        RECON["_reconstruct_intervals_from_v8()"]
        FIX_DIV["_fix_bad_div_adjust()"]
        FIX_100X["_fix_unit_mixups()"]
    end

    RAW --> LOAD_RAW
    LOAD_RAW --> MOCK
    MOCK --> RUN_REPAIR
    RUN_REPAIR --> RECON
    RECON --> FIX_DIV
    FIX_DIV --> FIX_100X
    FIX_100X --> COMPARE
    FIXED --> COMPARE
```
**Sources:** [tests/data/NVT-L-1d-bad-div.csv:1-85](), [tests/data/NVT-L-1d-bad-div-fixed.csv:1-85]()

## Documented Error Types

### 1. Dividend Adjustment Errors (`bad-div`)
These fixtures target cases where Yahoo Finance has incorrectly adjusted the `Adj Close` or `Close` prices relative to dividend events, often leading to "double-counting" of the dividend impact.
- **Raw File:** `SCR-TO-1d-bad-div.csv` [tests/data/SCR-TO-1d-bad-div.csv:1-61]()
- **Fixed File:** `SCR-TO-1d-bad-div-fixed.csv` [tests/data/SCR-TO-1d-bad-div-fixed.csv:1-61]()

### 2. Unit Mixups (`100x-error`)
Common in UK (GBp vs GBP) and South African (ZAc vs ZAR) markets where prices are occasionally reported in subunits (pence/cents) instead of the primary currency, or vice versa, resulting in 100x magnitude jumps.
- **Fixture:** `AET-L-1d-100x-error-fixed.csv` [tests/data/AET-L-1d-100x-error-fixed.csv:1-25]()

### 3. Capital Gains Double Counting (`cg-double-count`)
Specifically for Mutual Funds where Capital Gains distributions are treated similarly to dividends but require distinct reconstruction logic.
- **Fixtures:** `VWILX-1d-cg-double-count.csv` [tests/data/VWILX-1d-cg-double-count.csv:1-66]() and `DODFX-1d-cg-double-count-fixed.csv` [tests/data/DODFX-1d-cg-double-count-fixed.csv:1-66]()

## Integration with Test Harness

The `tests/context.py` file ensures that the testing environment is isolated from the user's local configuration. It redirects the timezone cache to a temporary directory `py-yfinance-testing` to prevent interference during repair tests that rely on accurate timezone-to-exchange mapping.

**Test Environment Setup**
```mermaid
graph LR
    subgraph "tests/context.py"
        INIT["Initialize Test Context"]
        CACHE_DIR["testing_cache_dirpath"]
        SET_TZ["yfinance.set_tz_cache_location()"]
    end

    subgraph "System Paths"
        SRC["Add src to sys.path"]
        AD["platformdirs.user_cache_dir()"]
    end

    INIT --> SRC
    AD --> CACHE_DIR
    CACHE_DIR --> SET_TZ
```
**Sources:** [tests/context.py:11-27]()

### Key Fixture Data Points
| File | Key Feature | Lines |
| :--- | :--- | :--- |
| `JENYX-1d-cg-double-count.csv` | Mutual Fund CG data | [tests/data/JENYX-1d-cg-double-count.csv:1-60]() |
| `NVT-L-1d-bad-div-fixed.csv` | Repaired? flag validation | [tests/data/NVT-L-1d-bad-div-fixed.csv:1-85]() |
| `VWILX-1d-cg-double-count-fixed.csv` | Adjusted Close verification | [tests/data/VWILX-1d-cg-double-count-fixed.csv:1-66]() |

**Sources:** [tests/data/JENYX-1d-cg-double-count.csv:1-60](), [tests/data/NVT-L-1d-bad-div-fixed.csv:1-85](), [tests/data/VWILX-1d-cg-double-count-fixed.csv:1-66]()

---

# Page: Contributing to yfinance

# Contributing to yfinance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/auto_close_default_issues.yml](.github/workflows/auto_close_default_issues.yml)
- [.github/workflows/deploy_doc.yml](.github/workflows/deploy_doc.yml)
- [.github/workflows/pyright.yml](.github/workflows/pyright.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/source/development/code.rst](doc/source/development/code.rst)
- [doc/source/development/documentation.rst](doc/source/development/documentation.rst)
- [doc/source/development/index.rst](doc/source/development/index.rst)
- [doc/source/development/running.rst](doc/source/development/running.rst)
- [doc/source/development/testing.rst](doc/source/development/testing.rst)

</details>



This document provides a high-level guide for contributing to the yfinance project, covering the development workflow, branching model, and code quality standards. It serves as the entry point for all contribution-related information.

For detailed development environment setup instructions and local testing, see [Development Environment Setup](#8.1). For information about the automated CI/CD pipeline, linting, and deployment, see [CI/CD and Automation](#8.2).

## Contribution Workflow Overview

yfinance relies on the community to investigate bugs and contribute code [CONTRIBUTING.md:3-3](). The project follows a structured process that emphasizes community collaboration and thorough testing.

### Contribution Workflow Process

```mermaid
flowchart TD
    A["Community Contributor"] --> B["Fork yfinance Repository"]
    B --> C["Create Feature Branch"]
    C --> D["Implement Changes"]
    D --> E["Run unittest Locally"]
    E --> F["Update rst Documentation"]
    F --> G["Commit with Descriptive Messages"]
    G --> H["Push to Fork"]
    H --> I["Create Pull Request"]
    I --> J["GitHub Actions: Pyright/Linting"]
    J --> K{"Checks Pass?"}
    K -->|No| L["Fix Code Entities"]
    L --> D
    K -->|Yes| M["Merge to dev Branch"]
    M --> N["Collective Testing"]
    N --> O["Merge to main Branch"]
    O --> P["python-publish.yml Workflow"]
    P --> Q["PyPI Release"]
    
    style A fill:#e1f5fe
    style M fill:#e8f5e8
    style O fill:#fff3e0
    style P fill:#f3e5f5
```

**Key Workflow Components:**
- **Fork-based development**: Contributors work in their own forks and are encouraged to use `Sync fork` before starting [CONTRIBUTING.md:24-24]().
- **Feature branch workflow**: Each contribution uses dedicated branches created from the appropriate base (usually `dev`) [doc/source/development/code.rst:35-41]().
- **Automated Validation**: Pull requests trigger automated type checking via Pyright [/.github/workflows/pyright.yml:1-33]().
- **Automated Release**: Successful merges to `main` trigger automated PyPI publishing via `setup.py sdist bdist_wheel` [/.github/workflows/python-publish.yml:31-37]().

Sources: [CONTRIBUTING.md:1-61](), [doc/source/development/code.rst:1-51]()

## Branch Model and Git Workflow

yfinance uses a two-layer branch model to separate rapid development from stable releases [doc/source/development/code.rst:5-13]().

### Branch Architecture

```mermaid
gitgraph
    commit id: "Initial"
    branch dev
    checkout dev
    commit id: "Feature_A"
    commit id: "Bug_Fix_B"
    checkout main
    merge dev
    commit id: "Release_v1.x"
    checkout dev
    commit id: "Feature_C"
    checkout main
    merge dev
```

**Branch Responsibilities:**

| Branch | Purpose | Release Process |
|--------|---------|-----------------|
| `main` | Stable branch for PIP releases [CONTRIBUTING.md:12-12]() | Triggered by GitHub Release [/.github/workflows/python-publish.yml:7-8]() |
| `dev` | New features & most bug-fixes merged here for collective testing [CONTRIBUTING.md:11-11]() | Integration area for PRs [doc/source/development/code.rst:12-12]() |

**Git Best Practices:**
- **Commit Messages**: Use a short summary followed by a full message using `git commit -m "summary" -m "message"` [CONTRIBUTING.md:44-44]().
- **History Management**: Use `git squash` to combine successive related commits [doc/source/development/code.rst:85-85]() and `git rebase` to keep the network graph compact [CONTRIBUTING.md:48-48]().
- **Rebasing**: Contributors may be asked to rebase branches from `main` onto `dev` using `git rebase --onto dev main {branch}` [doc/source/development/code.rst:60-73]().

Sources: [CONTRIBUTING.md:7-50](), [doc/source/development/code.rst:5-23]()

## Automated Quality Assurance

The project maintains code health through several automated GitHub Actions. For a deep dive into these workflows, see [CI/CD and Automation](#8.2).

### Automation Components

| Tool | Workflow File | Purpose |
|------|---------------|---------|
| **Pyright** | `pyright.yml` | Static type checking at the `error` level [/.github/workflows/pyright.yml:33-33]() |
| **Sphinx Build** | `deploy_doc.yml` | Builds HTML docs and deploys to GitHub Pages [/.github/workflows/deploy_doc.yml:35-50]() |
| **Auto-Close** | `auto_close_default_issues.yml` | Closes bug reports that do not use the custom bug template [/.github/workflows/auto_close_default_issues.yml:31-45]() |
| **Dependabot** | `dependabot.yml` | Manages weekly `github-actions` dependency updates [/.github/dependabot.yml:1-8]() |

Sources: [/.github/workflows/pyright.yml:1-33](), [/.github/workflows/auto_close_default_issues.yml:1-46](), [/.github/dependabot.yml:1-8]()

## Documentation Requirements

Documentation is written in reStructuredText (`.rst`) and built using Sphinx [doc/source/development/documentation.rst:10-10]().

- **Source Location**: Primary files are in `doc/source/` [doc/source/development/documentation.rst:11-11]().
- **API References**: Autogenerated by Sphinx from class and method docstrings; these are not tracked in git [doc/source/development/documentation.rst:12-12]().
- **Deployment**: Merges into `main` trigger `deploy_doc.yml`, which publishes the generated HTML into the `documentation` branch [doc/source/development/documentation.rst:48-49]().

For instructions on building and viewing docs locally, see [Development Environment Setup](#8.1).

Sources: [doc/source/development/documentation.rst:1-54](), [/.github/workflows/deploy_doc.yml:1-52]()

## Testing Standards

yfinance uses the built-in Python `unittest` module for all validation [CONTRIBUTING.md:54-54]().

- **Discovery**: Run the full suite using `python -m unittest discover -s tests` [CONTRIBUTING.md:56-56]().
- **Local Execution**: Contributors should run tests locally, such as `python -m unittest tests.test_prices`, before submission [doc/source/development/testing.rst:10-10]().

For a detailed list of test files and how to run specific test suites, see [Development Environment Setup](#8.1).

Sources: [CONTRIBUTING.md:52-58](), [doc/source/development/testing.rst:1-35]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [doc/Makefile](doc/Makefile)
- [doc/make.bat](doc/make.bat)
- [doc/source/_static/yfinance.css](doc/source/_static/yfinance.css)
- [doc/source/advanced/caching.rst](doc/source/advanced/caching.rst)
- [doc/source/advanced/logging.rst](doc/source/advanced/logging.rst)
- [doc/source/advanced/multi_level_columns.rst](doc/source/advanced/multi_level_columns.rst)
- [doc/source/conf.py](doc/source/conf.py)
- [doc/source/development/assets/branches.png](doc/source/development/assets/branches.png)
- [doc/source/development/code.rst](doc/source/development/code.rst)
- [doc/source/development/documentation.rst](doc/source/development/documentation.rst)
- [doc/source/development/index.rst](doc/source/development/index.rst)
- [doc/source/development/running.rst](doc/source/development/running.rst)
- [doc/source/development/testing.rst](doc/source/development/testing.rst)
- [doc/source/reference/index.rst](doc/source/reference/index.rst)

</details>



This document covers the setup process for developing and contributing to the `yfinance` library, including repository configuration, dependency management, local testing, and documentation building.

## Prerequisites and Dependencies

The `yfinance` development environment requires specific tools for code execution, testing, and documentation generation.

### Core Development Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| Python 3.x | Runtime environment | Required for all development |
| Git | Version control | Essential for repository management and branching [CONTRIBUTING.md:40-50]() |
| Sphinx | Documentation generation | Version 8.0.2 recommended [doc/source/development/documentation.rst:25]() |
| unittest | Testing framework | Built-in Python module used for the suite [CONTRIBUTING.md:54]() |

### Documentation Build Dependencies

The documentation system is built using Sphinx with the `pydata_sphinx_theme`. Specific versions are required to ensure build consistency [doc/source/development/documentation.rst:25](). The configuration is managed via `doc/source/conf.py`, which adds the project root to the path to enable `autodoc` to extract docstrings [doc/source/conf.py:1-3]().

**Documentation Dependency Map**

```mermaid
graph TD
    subgraph "Python Package Space"
        Sphinx["Sphinx==8.0.2"]
        Theme["pydata-sphinx-theme==0.15.4"]
        Jinja["Jinja2==3.1.4"]
        CopyBtn["sphinx-copybutton==0.5.2"]
    end

    subgraph "Sphinx Extension Space"
        ext_autodoc["sphinx.ext.autodoc"]
        ext_napoleon["sphinx.ext.napoleon"]
        ext_github["sphinx.ext.githubpages"]
        ext_section["sphinx.ext.autosectionlabel"]
        ext_summary["sphinx.ext.autosummary"]
    end

    Sphinx --> Theme
    Sphinx --> Jinja
    Sphinx --> CopyBtn
    
    Sphinx -.-> ext_autodoc
    Sphinx -.-> ext_napoleon
    Sphinx -.-> ext_github
    Sphinx -.-> ext_section
    Sphinx -.-> ext_summary
```

Sources: [doc/source/conf.py:20-25](), [doc/source/development/documentation.rst:25]()

## Repository Setup and Branching Model

### Two-Layer Branching Model

`yfinance` employs a structured branching strategy to separate experimental features from stable releases [CONTRIBUTING.md:9-12]().

*   **`dev`**: The integration branch. New features and most bug fixes are merged here first for collective testing and conflict resolution [doc/source/development/code.rst:12]().
*   **`main`**: The stable branch. This branch is used exclusively for creating PIP releases [doc/source/development/code.rst:13]().

**Branching Data Flow**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Feature["New Feature"]
        BugFix["Bug Fix"]
        Release["Stable Release"]
    end

    subgraph "Code Entity Space"
        branch_feat["feature/* branch"]
        branch_dev["dev branch"]
        branch_main["main branch"]
        PyPI["PyPI / PIP"]
    end

    Feature --> branch_feat
    BugFix --> branch_feat
    branch_feat -- "Pull Request" --> branch_dev
    branch_dev -- "Merge/Stabilize" --> branch_main
    branch_main --> Release
    branch_main --> PyPI
```

Sources: [CONTRIBUTING.md:9-12](), [doc/source/development/code.rst:5-15]()

### Initial Setup Workflow

1.  **Fork and Clone**: Fork the repository on GitHub and clone your fork locally [doc/source/development/code.rst:27-33]().
2.  **Install Dependencies**: Install core requirements [doc/source/development/running.rst:24]().
    ```bash
    pip install -r ./yfinance/requirements.txt
    ```
3.  **Branch Creation**: Always base new work on the `dev` branch unless it is a critical emergency fix for `main` [doc/source/development/code.rst:15-22]().
    ```bash
    git checkout dev
    git pull
    git checkout -b feature/your-feature-name
    ```

Sources: [doc/source/development/code.rst:27-41](), [doc/source/development/running.rst:20-30]()

## Running and Testing Locally

### Execution Environment

To run a specific branch version of `yfinance` without installing it globally, you can manipulate the Python search path [doc/source/development/running.rst:38-48]().

```python
import sys
sys.path.insert(0, "path/to/downloaded/yfinance")
import yfinance
print(yfinance) # Verify path points to local source
```

### Local Test Execution

Tests use the `unittest` module. You can run the entire suite or specific modules [CONTRIBUTING.md:56-57]().

| Scope | Command |
|-------|---------|
| All Tests | `python -m unittest discover -s tests` |
| Price Tests | `python -m unittest tests.test_prices` |
| Specific Class | `python -m unittest tests.test_prices.TestPriceRepair` |

Note: Some tests may currently fail in certain environments due to Yahoo Finance's dynamic nature; current standard results show significant errors/failures in some test environments [doc/source/development/testing.rst:38-47]().

Sources: [CONTRIBUTING.md:54-57](), [doc/source/development/testing.rst:4-47]()

## Documentation Building

### Sphinx Build Process

Documentation is written in reStructuredText (`.rst`) and located in `doc/source/` [doc/source/development/documentation.rst:10-11](). API references are autogenerated from docstrings in the code via `sphinx.ext.autodoc` [doc/source/development/documentation.rst:12]().

**Documentation Generation Pipeline**

```mermaid
graph TD
    subgraph "Input Sources"
        RST["rst files (doc/source/*.rst)"]
        Docstrings["Python Docstrings (yfinance/*.py)"]
        Config["conf.py (doc/source/conf.py)"]
    end

    subgraph "Build Tools"
        SphinxBuild["sphinx-build command"]
        BuildHTML["-b html"]
    end

    subgraph "Output Entities"
        HTML["doc/_build/html/"]
        LocalServer["python -m http.server"]
    end

    RST --> SphinxBuild
    Docstrings --> SphinxBuild
    Config --> SphinxBuild
    SphinxBuild --> BuildHTML
    BuildHTML --> HTML
    HTML --> LocalServer
```

### Build Commands

To build and view the documentation locally [doc/source/development/documentation.rst:34-40]():

1.  **Generate HTML**:
    ```bash
    sphinx-build -b html doc/source doc/_build/html
    ```
2.  **Serve Locally**:
    ```bash
    python -m http.server -d ./doc/_build/html
    ```

Sources: [doc/source/development/documentation.rst:10-42](), [doc/source/conf.py:1-25]()

## Contribution Best Practices

### Git Maintenance

*   **Commit Messages**: Use a short summary followed by a full message [CONTRIBUTING.md:44]().
    ```bash
    git commit -m "short sentence summary" -m "full commit message"
    ```
*   **Squashing**: Combine multiple minor commits into one meaningful commit before PR submission [doc/source/development/code.rst:85-89]().
*   **Rebasing**: Use `git rebase` to keep your branch updated with `dev` or to move a branch from `main` to `dev` [doc/source/development/code.rst:60-83]().

### Bug Reporting
When contributing bug fixes, use the `yf.config.debug.logging = True` setting to capture detailed logs for the issue [doc/source/advanced/logging.rst:11](), [.github/ISSUE_TEMPLATE/bug_report.yaml:70]().

### Verification
Before submitting a Pull Request:
1.  Verify the code follows the existing style.
2.  Ensure documentation is updated if code logic changed [CONTRIBUTING.md:36]().
3.  Run the test suite to check for regressions [doc/source/development/testing.rst:30-35]().

Sources: [CONTRIBUTING.md:36-50](), [doc/source/development/code.rst:43-91](), [doc/source/advanced/logging.rst:1-12]()

---

# Page: CI/CD and Automation

# CI/CD and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/auto_close_default_issues.yml](.github/workflows/auto_close_default_issues.yml)
- [.github/workflows/deploy_doc.yml](.github/workflows/deploy_doc.yml)
- [.github/workflows/pyright.yml](.github/workflows/pyright.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [pyrightconfig.json](pyrightconfig.json)
- [yfinance/pricing.proto](yfinance/pricing.proto)
- [yfinance/pricing_pb2.py](yfinance/pricing_pb2.py)

</details>



This document covers the continuous integration and continuous deployment (CI/CD) infrastructure for the `yfinance` project. The automation suite includes linting, type checking, security scanning, documentation deployment, dependency management, and automated publishing to PyPI.

## Overview

The `yfinance` project utilizes GitHub Actions as its primary automation platform. The workflows are designed to ensure code quality, type safety, and secure delivery of the package to end-users.

## CI/CD Pipeline Architecture

The automation infrastructure is partitioned into specialized workflows that trigger on specific repository events (pushes, pull requests, or releases).

```mermaid
graph TD
    subgraph "Event_Triggers"
        PR["Pull Request (main/master/dev)"]
        PUSH["Push to main"]
        REL["Release Created"]
        SCHED["Schedule (Weekly)"]
    end

    subgraph "Quality_Assurance_Workflows"
        RUFF["Ruff (Linting)"]
        PYRIGHT["Pyright (Type Checking)"]
        ZIZMOR["Zizmor (GitHub Actions Security)"]
    end

    subgraph "Deployment_Workflows"
        DOCS["Sphinx Docs Deployment"]
        PYPI["PyPI Publishing"]
    end

    subgraph "Maintenance_Workflows"
        DEP["Dependabot (Updates)"]
        AUTO_CLOSE["Auto-close Default Issues"]
    end

    PR --> RUFF
    PR --> PYRIGHT
    PR --> ZIZMOR
    PUSH --> DOCS
    PUSH --> ZIZMOR
    REL --> PYPI
    SCHED --> DEP
```

**High-Level Automation Workflow Mapping**

Sources: [.github/workflows/ruff.yml:2-7](), [.github/workflows/pyright.yml:3-8](), [.github/workflows/deploy_doc.yml:3-8](), [.github/workflows/python-publish.yml:6-8](), [.github/dependabot.yml:4-8](), [.github/workflows/auto_close_default_issues.yml:2-4]()

## Code Quality and Static Analysis

### Linting with Ruff
The project uses `ruff` for extremely fast Python linting. The workflow runs on every pull request to `master`, `main`, or `dev` branches [.github/workflows/ruff.yml:3-7]().

- **Configuration**: It executes `check` while ignoring error `E702` (multiple statements on one line) and explicitly excludes the auto-generated `yfinance/pricing_pb2.py` file [.github/workflows/ruff.yml:21]().
- **Permissions**: Operates with `contents: read` permissions [.github/workflows/ruff.yml:11-12]().

Sources: [.github/workflows/ruff.yml:1-22](), [yfinance/pricing_pb2.py:1-33]()

### Type Checking with Pyright
Static type validation is performed using `pyright` to ensure type hint consistency across the codebase [.github/workflows/pyright.yml:1-34]().

- **Configuration**: Behavior is governed by `pyrightconfig.json`, which sets `typeCheckingMode` to `basic` and treats various issues (e.g., `reportMissingImports`, `reportReturnType`, `reportAssignmentType`) as warnings [pyrightconfig.json:1-15]().
- **Execution**: The workflow runs `pyright . --level error` to fail the build on any type mismatches that reach the error threshold [.github/workflows/pyright.yml:33]().
- **Environment**: Uses the `ubuntu-latest` runner and installs `pyright` via `pip` [.github/workflows/pyright.yml:12-30]().

Sources: [.github/workflows/pyright.yml:1-34](), [pyrightconfig.json:1-15]()

### Security Scanning
The `zizmor` security scanner is employed to audit GitHub Actions workflows for security vulnerabilities, such as script injection or insecure configurations [.github/workflows/zizmor.yml:1-26]().

- **Reporting**: It has `security-events: write` permissions to upload findings to the GitHub Security tab [.github/workflows/zizmor.yml:13]().
- **Trigger**: Runs on both pushes and pull requests to the `main` branch [.github/workflows/zizmor.yml:3-7]().

Sources: [.github/workflows/zizmor.yml:1-26]()

## Documentation and Publishing

### Sphinx Documentation Deployment
The project documentation is automatically built and deployed to GitHub Pages whenever changes are pushed to the `main` branch [.github/workflows/deploy_doc.yml:3-6]().

```mermaid
sequenceDiagram
    participant GH as GitHub Actions (deploy_doc.yml)
    participant Sphinx as Sphinx Build (sphinx-build)
    participant GHP as GitHub Pages (branch: documentation)

    GH->>GH: Checkout code
    GH->>GH: Install requirements.txt
    GH->>GH: Install Sphinx==8.0.2, pydata-sphinx-theme==0.15.4
    GH->>Sphinx: sphinx-build -b html doc/source doc/_build/html
    Sphinx-->>GH: Generated HTML in doc/_build/html
    GH->>GHP: Deploy to /docs directory via peaceiris/actions-gh-pages
```

**Documentation Build and Deploy Sequence**

- **Dependencies**: Specifically pins `Sphinx==8.0.2`, `pydata-sphinx-theme==0.15.4`, `Jinja2==3.1.4`, and `sphinx-copybutton==0.5.2` for build reproducibility [.github/workflows/deploy_doc.yml:33]().
- **Target**: Deploys the content of `doc/_build/html` to the `documentation` branch in the `docs` directory [.github/workflows/deploy_doc.yml:48-50]().

Sources: [.github/workflows/deploy_doc.yml:1-52]()

### PyPI Publishing
Automated publishing to the Python Package Index (PyPI) occurs when a new release is created [.github/workflows/python-publish.yml:6-8]().

- **Build Process**: Uses `setuptools` and `wheel` to create distribution packages (`sdist` and `bdist_wheel`) [.github/workflows/python-publish.yml:30-36]().
- **Upload**: Utilizes `twine` for secure uploading using repository secrets (`PYPI_USERNAME`, `PYPI_PASSWORD`) for authentication [.github/workflows/python-publish.yml:32-37]().

Sources: [.github/workflows/python-publish.yml:1-38]()

## Repository Maintenance

### Automated Issue Management
To maintain high-quality bug reports, an automated workflow closes issues that do not follow the required templates [.github/workflows/auto_close_default_issues.yml:1-46]().

- **Logic**: A `github-script` checks if the issue body contains specific fields from the custom form, such as `### Describe bug` or `### Simple code that reproduces` [.github/workflows/auto_close_default_issues.yml:23-24]().
- **Keyword Check**: It also scans for bug-related keywords like `bug`, `problem`, or `broken` [.github/workflows/auto_close_default_issues.yml:27-28]().
- **Action**: If an issue looks like a bug report but lacks the custom fields (`!hasCustomFields && looksBugReport`), the bot leaves a comment and updates the issue state to `closed` [.github/workflows/auto_close_default_issues.yml:31-45]().

Sources: [.github/workflows/auto_close_default_issues.yml:14-45]()

### Dependency Updates (Dependabot)
`dependabot` is configured to keep GitHub Action versions up to date [.github/dependabot.yml:1-8]().

| Ecosystem | Directory | Schedule |
|-----------|-----------|----------|
| `github-actions` | `/` | Weekly |

Sources: [.github/dependabot.yml:4-8]()

---

# Page: Glossary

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