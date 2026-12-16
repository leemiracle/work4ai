<!-- source: DeepWiki mcp.deepwiki.com · repo edtechre/pybroker · page 4 Data Sources · fetched 2026-11-12 -->

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pybroker/cache.py](src/pybroker/cache.py)
- [src/pybroker/data.py](src/pybroker/data.py)
- [src/pybroker/ext/__init__.py](src/pybroker/ext/__init__.py)
- [src/pybroker/ext/data.py](src/pybroker/ext/data.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_data.py](tests/test_data.py)

</details>



The data source system provides a unified interface for fetching market data from external providers, standardizing schemas into OHLCV structures, and integrating with persistent caching layers.

## Overview and Architecture

Data sources act as the entry point for market data in PyBroker, bridging external financial APIs with the strategy execution engine. The core abstraction is defined by the `DataSource` class [src/pybroker/data.py:163-168](), which handles validation, querying, and caching integration via `DataSourceCacheMixin` [src/pybroker/data.py:36-39]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_Source["External Provider API"]
        NS_Base["Base Data Class"]
        NS_Cache["Caching Layer"]
    end
    
    subgraph "CodeEntitySpace"
        CE_Fetch["DataSource._fetch_data() src/pybroker/data.py:163-168"]
        CE_Mixin["DataSourceCacheMixin src/pybroker/data.py:36-39"]
        CE_Key["DataSourceCacheKey src/pybroker/cache.py:178-207"]
    end
    
    NS_Source --> CE_Fetch
    NS_Base --> CE_Mixin
    NS_Cache --> CE_Key
```
Sources: [src/pybroker/data.py:36-168](), [src/pybroker/cache.py:178-207]()

---

## Built-in Data Sources

PyBroker includes built-in and extension data sources supporting multiple providers such as Alpaca, Yahoo Finance, and AKShare. These providers handle format conversion, timezone handling, and API rate limits to deliver standard DataFrames.

For detailed documentation, usage examples, and configuration options, see [Built-in Data Sources](#4.1).

Sources: [src/pybroker/data.py:1-660](), [src/pybroker/ext/data.py:1-236]()

---

## Custom Data Sources

Users can implement custom data sources by inheriting from the `DataSource` abstract base class [src/pybroker/data.py:163-168]() and overriding the `_fetch_data` method to return standardized pandas DataFrames containing required columns like `date`, `symbol`, `open`, `high`, `low`, `close`, and `volume`.

For a complete step-by-step guide on building custom providers and integrating DataFrames, see [Custom Data Sources](#4.2).

Sources: [src/pybroker/data.py:163-186]()

---

## Data Caching

To prevent redundant network requests and accelerate walkforward backtesting, PyBroker features a multi-tiered caching system combining an in-memory LRU cache (`_L1Cache`) [src/pybroker/cache.py:35-46]() with persistent disk storage (`diskcache`) [src/pybroker/cache.py:16]() keyed by `DataSourceCacheKey` [src/pybroker/cache.py:178-189]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_L1["In-Process LRU Cache"]
        NL_Disk["Disk Storage Cache"]
        NL_Key["Cache Key Structure"]
    end
    
    subgraph "CodeEntitySpace"
        CE_L1["_L1Cache src/pybroker/cache.py:35-46"]
        CE_Disk["diskcache.Cache src/pybroker/cache.py:16"]
        CE_Key["DataSourceCacheKey src/pybroker/cache.py:178-189"]
    end
    
    NL_L1 --> CE_L1
    NL_Disk --> CE_Disk
    NL_Key --> CE_Key
```
Sources: [src/pybroker/cache.py:16-189]()

For comprehensive details on enabling, disabling, and invalidating caches, see [Data Caching](#4.3).

Sources: [src/pybroker/cache.py:1-473]()

---

