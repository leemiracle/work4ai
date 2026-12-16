<!-- source: DeepWiki mcp.deepwiki.com · repo mootdx/mootdx · page 6 Roadmap and Changes · fetched 2026-11-12 -->

# Roadmap and Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/extras.md](docs/api/extras.md)
- [docs/api/quote1.md](docs/api/quote1.md)
- [docs/chlog.md](docs/chlog.md)
- [docs/img/todo.md](docs/img/todo.md)

</details>



## Purpose and Scope

This document outlines the historical evolution of the MooTDX project and its planned future developments. It provides a comprehensive view of how the library has grown through various versions and what features to expect in upcoming releases. For information about specific components like the Quotes module, Reader module, or Financial Data Handling, please refer to their respective documentation pages in this wiki.

## Version History

MooTDX has undergone significant development since its early versions. Below is a summary of key changes in recent releases, organized by major version series.

### v0.10.x Series (Current)

```mermaid
timeline
    title MooTDX v0.10.x Series
    section 2023 Q2
        May 9 : v0.10.0 - Optional dependencies
        May 10 : v0.10.1 - Holiday caching
        May 11 : v0.10.3 - Forward adjustment support
        May 22 : v0.10.4 - XDXR acceleration
        May 26 : v0.10.5 - Bug fixes
        May 29 : v0.10.6 - Bug fixes
    section 2023 Q3
        June 6 : v0.10.7 - Fixed adjustment issues
        June 30 : v0.10.8 - Minute line adjustments
        June 30 : v0.10.9 - ETF fund adjustment fixes
```

#### Key Changes in v0.10.x

- **v0.10.9**: Fixed ETF fund forward and backward adjustment issues
- **v0.10.8**: Fixed convertible bond and fund minute line multiplier issues, adjusted default offset to 800 for all interfaces
- **v0.10.7**: Fixed price adjustment calculations
- **v0.10.4**: Optimized stock XDXR (dividend and rights) data retrieval, fixed holiday cache exceptions
- **v0.10.3**: Added forward adjustment support for k-line and OHLC interfaces, extended Python version support to 3.8-3.11
- **v0.10.1**: Added caching for holiday data, fixed minute interface data anomalies and local TDX data adjustment issues
- **v0.10.0**: Implemented optional dependencies for lighter installation, fixed forward adjustment calculation issues

Sources: [docs/chlog.md:1-75]()

### v0.9.x Series

- **v0.9.10 (2022-12-05)**: Fixed dependency upgrade issues, added caching for adjustment data to avoid redundant XDXR API calls
- **v0.9.0 (2022-05-13)**: Redesigned custom block functions with CRUD operations, made log levels configurable, changed K-line frequency parameters from numeric to string format, added server IP customization

Sources: [docs/chlog.md:76-92]()

### v0.8.x Series

- **v0.8.13 (2022-05-07)**: Enhanced custom block management
- **v0.8.7 (2021-01-28)**: Added support for North Exchange market stocks
- **v0.8.6 (2021-01-26)**: Fixed holiday function logic, optimized DataFrame returns with automatic time indexing
- **v0.8.4 (2021-12-04)**: Changed API failure handling to return empty DataFrame instead of exceptions
- **v0.8.0 (2021-10-25)**: Fixed server selection issues, improved connection timeout handling, enhanced Python compatibility

Sources: [docs/chlog.md:93-130]()

### v0.7.x Series

- **v0.7.21 & v0.7.20 (September 2021)**: Fixed configuration file location issues
- **v0.7.19 (2021-09-18)**: Added TDX-exported txt to standard CSV conversion utility
- **v0.7.18 (2021-09-14)**: Implemented asynchronous financial data download with 6x performance improvement
- **v0.7.17 (2021-09-12)**: Switched to asynchronous download for financial data

Sources: [docs/chlog.md:131-207]()

## Major Feature Areas and Improvements

### Performance Optimizations

The MooTDX project has continuously focused on improving performance across multiple releases:

| Feature | Version | Description |
|---------|---------|-------------|
| Async Financial Data | v0.7.17 | Financial data download made asynchronous with ~6x speed improvement |
| XDXR Caching | v0.9.10 | Implemented caching for adjustment data to avoid redundant API calls |
| Holiday Data Caching | v0.10.1 | Added caching for holiday calendar lookups |
| XDXR Acceleration | v0.10.4 | Optimized stock adjustment data retrieval process |
| Auto-reconnection | v0.7.18 | Implemented automatic reconnection mechanism for dropped connections |

Sources: [docs/chlog.md:165-174](), [docs/chlog.md:38-40]()

### API and Functionality Enhancements

```mermaid
graph TD
    subgraph "API Evolution"
        v7["v0.7.x"]
        v8["v0.8.x"]
        v9["v0.9.x"]
        v10["v0.10.x"]
    end
    
    subgraph "Feature Development"
        af["Adjustment Functions"]
        config["Configuration System"]
        blocks["Custom Block Management"]
        market["Market Support"]
        data["Data Conversion"]
    end
    
    v7 --> data
    v7 --> af
    
    v8 --> market
    v8 --> af
    
    v9 --> blocks
    v9 --> config
    
    v10 --> af
    
    af --> qfq["Forward Adjustment (qfq)"]
    af --> hfq["Backward Adjustment (hfq)"]
    af --> etf["ETF Fund Adjustment"]
    af --> bond["Convertible Bond Support"]
    
    config --> log["Configurable Logging"]
    config --> server["Custom Server Support"]
    config --> freq["String-based Frequency"]
    
    blocks --> create["Block Creation"]
    blocks --> update["Block Updates"]
    blocks --> remove["Block Deletion"]
    blocks --> search["Block Search"]
    
    market --> north["North Exchange Support"]
    
    data --> csv["TDX to CSV Conversion"]
```

Key API enhancements include:

- Forward and backward price adjustment support (v0.10.3)
- Custom server IP configuration (v0.9.0)
- String-based frequency parameters (v0.9.0)
- North Exchange market support (v0.8.7)
- ETF fund and convertible bond fixes (v0.10.8, v0.10.9)
- Custom block management with CRUD operations (v0.9.0)

Sources: [docs/api/quote1.md:82-85](), [docs/api/extras.md:123-157]()

## Current Development Focus

The diagram below illustrates the current development priorities based on recent changes and planned improvements:

```mermaid
graph TD
    subgraph "Active Development Areas"
        adjust["Price Adjustment System"]
        perf["Performance Optimization"]
        compat["Compatibility Enhancements"]
        data["Data Format Standardization"]
    end
    
    subgraph "Core Components"
        quotes["Quotes Module"]
        reader["Reader Module"]
        financial["Financial Module"]
        utils["Utilities"]
    end
    
    adjust --> quotes
    adjust --> reader
    perf --> quotes
    perf --> financial
    perf --> utils
    compat --> quotes
    compat --> reader
    compat --> financial
    data --> reader
    data --> financial
```

Sources: [docs/img/todo.md:20-28]()

## Planned Improvements

Based on the project's TODO list and recent development patterns, the following improvements are planned:

### Short-term (Next Release)

- Fix ETF fund price representation (currently 10x the actual value)
- Fix offline reading of convertible bond data (price display issue)
- Improve cache management with expiration handling

### Medium-term

- Fix extended market offline data reading problems
- Transition from pytdx to tdxpy
- Improve pandas time parsing

### Long-term

- Reorganize test code structure
- Standardize data formats across the system
- Implement historical quote time filtering
- Enhance connection error handling

Sources: [docs/img/todo.md:20-72]()

## Feature Implementation Status

The following table shows the status of various feature implementations:

| Feature | Status | Version |
|---------|--------|---------|
| Forward Price Adjustment | ✅ Completed | v0.10.3 |
| Backward Price Adjustment | ✅ Completed | v0.10.3 |
| ETF Fund Adjustment | ✅ Completed | v0.10.9 |
| Convertible Bond Minute Line | ✅ Completed | v0.10.8 |
| Custom Block Management | ✅ Completed | v0.9.0 |
| Holiday Calendar Caching | ✅ Completed | v0.10.1 |
| North Exchange Support | ✅ Completed | v0.8.7 |
| Server IP Customization | ✅ Completed | v0.9.0 |
| Extended Market Data Reading | 🔄 In Progress | - |
| Transition to tdxpy | 🔄 In Progress | - |
| Cache Expiration Management | 📅 Planned | - |
| Historical Quote Time Filtering | 📅 Planned | - |

Sources: [docs/img/todo.md:12-28]()

## Component Evolution Diagram

The following diagram illustrates how key components have evolved and will continue to develop:

```mermaid
graph TD
    subgraph "Original Architecture"
        orig_quotes["BasicQuotes"]
        orig_reader["SimpleReader"]
        orig_financial["ManualFinancial"]
        orig_config["StaticConfig"]
    end
    
    subgraph "Current Architecture (v0.10.x)"
        quotes["Quotes.factory()"]
        reader["Reader.factory()"]
        financial["Financial/FinancialList"]
        config["Configuration System"]
        adjust["AdjustData"]
        cache["Caching System"]
        custom["Customize"]
    end
    
    subgraph "Future Architecture"
        fut_quotes["UniversalQuotes"]
        fut_reader["UniversalReader"]
        fut_financial["CompleteFinancial"]
        fut_config["ContextConfig"]
        fut_adjust["UniversalAdjustment"]
        fut_cache["AdvancedCache"]
        fut_custom["ExtendedBlockManagement"]
    end
    
    orig_quotes --> quotes --> fut_quotes
    orig_reader --> reader --> fut_reader
    orig_financial --> financial --> fut_financial
    orig_config --> config --> fut_config
    
    %% New components
    adjust --> fut_adjust
    cache --> fut_cache
    custom --> fut_custom
```

Sources: [docs/api/quote1.md:11-30](), [docs/api/extras.md:137-158]()

## Implementation Progress Timeline

The following timeline shows the projected implementation schedule for upcoming features:

```mermaid
gantt
    title MooTDX Development Roadmap
    dateFormat  YYYY-MM-DD
    section Short-term
    Fix ETF Fund Pricing           :active, 2023-07-01, 30d
    Fix Convertible Bond Data      :active, 2023-07-01, 45d
    Improve Cache Management       :2023-08-01, 60d
    section Medium-term
    Fix Extended Market Reading    :2023-09-01, 90d
    Transition to tdxpy            :2023-09-15, 120d
    Improve Time Parsing           :2023-10-01, 60d
    section Long-term
    Reorganize Test Code           :2024-01-01, 90d
    Standardize Data Formats       :2024-02-01, 120d
    Historical Quote Time Filtering:2024-03-01, 90d
```

This document reflects the current state of the MooTDX project and its planned developments. The roadmap is subject to change based on user feedback and project priorities.

Sources: [docs/img/todo.md:60-72]()