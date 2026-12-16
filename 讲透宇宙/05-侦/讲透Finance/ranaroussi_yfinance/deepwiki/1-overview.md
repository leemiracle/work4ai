<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/yfinance · page 1 Overview · fetched 2026-11-12 -->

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

