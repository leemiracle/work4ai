<!-- source: DeepWiki mcp.deepwiki.com · repo Micro-sheep/efinance · page 7 API Evolution · fetched 2026-11-12 -->

# API Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This document provides a detailed history of the efinance API development from version 0.3.0 (August 2021) to version 0.5.5 (March 2025). It covers additions, changes, improvements, and deprecations across all modules of the efinance system. For information about the overall system architecture, see [System Architecture](#1.2).

## Version Timeline

The following diagram illustrates the chronological evolution of the efinance API through its major versions:

```mermaid
timeline
    title efinance API Major Version Timeline
    section v0.3.x Series
        Aug 2021 : v0.3.0 : "Session mechanism & caching"
        Aug 2021 : v0.3.5 : "Common module introduction" 
        Aug 2021 : v0.3.6 : "Futures real-time quotes"
        Sep 2021 : v0.3.8 : "ETF/LOF support"
        Oct 2021 : v0.3.9 : "Index components & optimizations"
    section v0.4.x Series
        Dec 2021 : v0.4.0 : "North Exchange A-share support"
        Mar 2022 : v0.4.2 : "Quote snapshot"
        Apr 2022 : v0.4.4 : "Python 3.10+ support"
        Jun 2022 : v0.4.6 : "Common module enhancement"
        Jul 2022 : v0.4.9 : "Quote history options"
    section v0.5.x Series
        Jan 2023 : v0.5.0 : "Market extensions"
        Feb 2024 : v0.5.1 : "Stock market parameters"
        Mar 2025 : v0.5.5 : "Performance optimizations"
```

Sources: [changelog.md:1-274]()

## API Function Evolution

This diagram maps the key API functions to their implementation components, showing the relationship between the user-facing API and the internal code structure:

```mermaid
graph LR
    subgraph "Public API Functions"
        get_quote_history["get_quote_history()
        Historical price data"]
        
        get_realtime_quotes["get_realtime_quotes()
        Current market data"]
        
        get_base_info["get_base_info()
        Security fundamentals"]
        
        get_deal_detail["get_deal_detail()
        Transaction details"]
    end
    
    subgraph "Implementation Components"
        common_getter["common.getter
        Core data retrieval"]
        
        asset_modules["Asset-specific modules
        (stock/fund/bond/futures)"]
        
        utils["utils module
        Data processing"]
    end
    
    get_quote_history --> common_getter
    get_realtime_quotes --> common_getter
    get_base_info --> asset_modules
    get_deal_detail --> asset_modules
    
    asset_modules --> common_getter
    common_getter --> utils
```

Sources: [changelog.md:127-135](), [changelog.md:93-101]()

## Module-Specific Evolution

### Stock Module Evolution

The stock module has undergone significant expansion since its initial release:

```mermaid
graph TD
    stock_v3["Stock Module v0.3.x (2021)
    - Company performance data
    - Quarterly results
    - IPO information
    - Index members
    - Shareholder data
    - Top trader data"]
    
    stock_v4["Stock Module v0.4.x (2022)
    - get_quote_snapshot (3s snapshots)
    - get_deal_detail (transaction details)
    - get_belong_board (board information)
    - 1-minute K-line data
    - Extended quote history options"]
    
    stock_v5["Stock Module v0.5.x (2023-2025)
    - Market retrieval parameters
    - Optimized realtime_quotes pagination
    - Performance improvements for:
      - get_all_company_performance
      - get_latest_holder_number"]
    
    stock_v3 --> stock_v4 --> stock_v5
```

Sources: [changelog.md:27-28](), [changelog.md:76-77](), [changelog.md:121-122](), [changelog.md:134-135](), [changelog.md:159-161]()

### Fund, Bond, and Futures Modules Evolution

```mermaid
graph TD
    subgraph "Fund Module"
        fund_v3["Fund v0.3.x (2021)
        - ETF/LOF real-time quotes
        - Enhanced rate estimation
        - Optimized fund list retrieval"]
        
        fund_v4["Fund v0.4.x (2022)
        - Bug fixes in code retrieval
        - Bug fixes in rate estimation"]
    end
    
    subgraph "Bond Module"
        bond_v3["Bond v0.3.x (2021)
        - Historical order flow data"]
        
        bond_v4["Bond v0.4.x (2022)
        - Deal details functionality
        - Fixed stock code conversion in get_base_info"]
    end
    
    subgraph "Futures Module"
        futures_v3["Futures v0.3.x (2021)
        - Real-time quotes"]
        
        futures_v4["Futures v0.4.x (2022)
        - Deal details functionality"]
        
        futures_v5["Futures v0.5.x (2023)
        - Guangzhou Futures Exchange support"]
    end
    
    fund_v3 --> fund_v4
    bond_v3 --> bond_v4
    futures_v3 --> futures_v4 --> futures_v5
```

Sources: [changelog.md:175-176](), [changelog.md:97-101](), [changelog.md:51-52](), [changelog.md:210-212]()

## Common Infrastructure Evolution

The common infrastructure underlying all asset-specific modules has evolved as follows:

```mermaid
graph TD
    infra_v3["v0.3.x Infrastructure (2021)
    - Session mechanism
    - Search result caching
    - Cache expiration
    - Common module creation
    - JsonPath data parsing"]
    
    infra_v4["v0.4.x Infrastructure (2022)
    - North Exchange support
    - Python 3.10+ compatibility
    - Enhanced common module
    - Functions moved from stock to common"]
    
    infra_v5["v0.5.x Infrastructure (2023-2025)
    - Market extension functions
    - Improved pagination logic
    - Performance optimizations"]
    
    infra_v3 --> infra_v4 --> infra_v5
```

Sources: [changelog.md:219-222](), [changelog.md:86-90](), [changelog.md:52-53]()

## Breaking Changes and Deprecations

```mermaid
graph TD
    subgraph "Breaking Changes & API Deprecations"
        bc1["v0.4.4 (Apr 2022)
        Renamed function:
        get_belong_plate → get_belong_board"]
        
        bc2["v0.4.6 (Jun 2022)
        Structural change:
        Moved functions from stock module
        to common module"]
        
        bc3["v0.4.7 (Jun 2022)
        Fixed:
        Function name spelling errors"]
    end
    
    bc1 --> bc2 --> bc3
```

Sources: [changelog.md:112-114](), [changelog.md:86-90](), [changelog.md:80-81]()

## Performance Optimization Timeline

Performance improvements have been a key focus throughout the API's evolution:

| Version | Date | Performance Optimization |
|---------|------|--------------------------|
| v0.3.0 | Aug 2021 | Search result caching mechanism |
| v0.3.1 | Aug 2021 | Session mechanism for HTTP requests |
| v0.3.9 | Oct 2021 | Cache expiration time; Optimized fund list retrieval |
| v0.4.6 | Jun 2022 | Enhanced common module configuration |
| v0.5.3 | Feb 2025 | Automatic pagination for complete data retrieval |
| v0.5.4 | Mar 2025 | Enhanced smart pagination for real-time quotes |
| v0.5.5 | Mar 2025 | Optimized company performance and holder number retrieval |

Sources: [changelog.md:3-12](), [changelog.md:268-274](), [changelog.md:257-262]()

## API Function Growth by Version

The following table shows the expansion of key API functions across major versions:

| Function Category | v0.3.x | v0.4.x | v0.5.x | Description |
|-------------------|:------:|:------:|:------:|-------------|
| Historical Data   | ✓      | ✓+     | ✓+     | Enhanced with more options in v0.4.9 |
| Real-time Quotes  | ✓      | ✓      | ✓+     | Improved pagination in v0.5.3-v0.5.5 |
| Company Data      | ✓      | ✓      | ✓+     | Optimized in v0.5.5 |
| Board/Index Data  | ✓      | ✓+     | ✓+     | Added in v0.4.3, renamed in v0.4.4 |
| Shareholder Data  | ✓      | ✓      | ✓+     | Optimized in v0.5.5 |
| Transaction Details | -    | ✓      | ✓      | Added in v0.4.3 for stocks, v0.4.5 for others |
| Market Types      | ✓      | ✓+     | ✓++    | North Exchange in v0.4.0, extensible in v0.5.0 |
| Fund Features     | ✓      | ✓      | ✓      | ETF/LOF support added in v0.3.8 |
| Futures Markets   | ✓      | ✓      | ✓+     | Guangzhou Exchange added in v0.5.0 |

Sources: [changelog.md:1-274]()

## Detailed Version Changelog

### v0.5.x Series (2023-2025)

#### v0.5.5 (March 2025)
- **Fixed**: Eliminated duplicate data in `get_realtime_quotes` during trading hours
- **Changed**: Optimized speed for `get_all_company_performance` and `get_latest_holder_number`

#### v0.5.4 (March 2025)
- **Fixed**: Enhanced smart pagination for `get_realtime_quotes`

#### v0.5.3 (February 2025)
- **Fixed**: Implemented automatic pagination for `get_realtime_quotes` to retrieve complete data

#### v0.5.2 (April 2024)
- **Fixed**: Added missing dependencies in setup.py

#### v0.5.1 (February 2024)
- **Added**: Parameters for retrieving stock market data

#### v0.5.0 (January 2023)
- **Added**: Support for Guangzhou Futures Exchange quotes
- **Added**: Functions for extending market types

### v0.4.x Series (2021-2022)

#### v0.4.9 (July 2022)
- **Added**: More options for `get_quote_history`

#### v0.4.8 (June 2022)
- **Fixed**: Bug in stock module's `get_base_info` function

#### v0.4.7 (June 2022)
- **Added**: Functionality to get 1-minute K-lines for recent days
- **Fixed**: Function name spelling errors

#### v0.4.6 (June 2022)
- **Changed**: Extracted functions from `stock` module to `common` module
- **Changed**: Enhanced `common` module configuration to support custom attribute retrieval

#### v0.4.5 (June 2022)
- **Fixed**: Issues with stock code conversion in bond module's `get_base_info`
- **Added**: Deal detail functionality for `futures` and `bond` modules

#### v0.4.4 (April 2022)
- **Added**: Support for Python 3.10 and above
- **Changed**: Renamed `get_belong_plate` to `get_belong_board` in `stock` module

#### v0.4.3 (April 2022)
- **Added**: `get_belong_plate` function in `stock` module for retrieving board information
- **Added**: `get_deal_detail` function in `stock` module for retrieving latest trading day transaction details

#### v0.4.2 (March 2022)
- **Changed**: Extended `get_quote_history` to support return type specification via kwargs
- **Added**: `get_quote_snapshot` function in `stock` module for 3-second market snapshots

#### v0.4.0 (December 2021)
- **Fixed**: Naming errors and bugs in fund module
- **Added**: Support for North Exchange A-share market quotes

### v0.3.x Series (2021)

Key developments in the v0.3.x series included the establishment of the core infrastructure, introduction of the common module, and implementation of fundamental functionality across all asset modules.

Sources: [changelog.md:3-274]()

## Future API Direction

Based on the evolutionary trends observed in the changelog, future development of the efinance API is likely to focus on:

1. Further performance optimizations for high-volume data requests
2. Enhanced pagination and data retrieval mechanisms
3. Support for additional market types and exchanges
4. More granular data retrieval options
5. Continued modularization and code reuse through common infrastructure

Sources: [changelog.md:3-12](), [changelog.md:51-53]()

---

