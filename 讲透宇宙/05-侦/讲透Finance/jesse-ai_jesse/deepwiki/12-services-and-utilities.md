<!-- source: DeepWiki mcp.deepwiki.com · repo jesse-ai/jesse · page 12 Services and Utilities · fetched 2026-11-12 -->

# Services and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jesse/config.py](jesse/config.py)
- [jesse/helpers.py](jesse/helpers.py)
- [jesse/libs/custom_json/__init__.py](jesse/libs/custom_json/__init__.py)
- [jesse/modes/import_candles_mode/__init__.py](jesse/modes/import_candles_mode/__init__.py)
- [jesse/research/import_candles.py](jesse/research/import_candles.py)
- [jesse/services/cache.py](jesse/services/cache.py)
- [jesse/services/db.py](jesse/services/db.py)
- [jesse/services/failure.py](jesse/services/failure.py)
- [jesse/services/multiprocessing.py](jesse/services/multiprocessing.py)
- [jesse/services/redis.py](jesse/services/redis.py)
- [jesse/services/report.py](jesse/services/report.py)
- [jesse/utils.py](jesse/utils.py)
- [tests/test_helpers.py](tests/test_helpers.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides a high-level overview of the utility services, helper functions, reporting mechanisms, caching system, and process management within the Jesse trading framework. These components are crucial for the framework's operation, enabling efficient data handling, robust reporting, and scalable execution.

## Overview of Services and Utilities

The services and utilities in Jesse are designed to support various aspects of the trading framework, from low-level helper functions to complex multiprocessing management. They ensure that strategies can operate effectively, data is managed efficiently, and the application can scale and recover from failures.

```mermaid
graph TD
    A["Jesse Application"] --> B["Services and Utilities"]

    subgraph "Services and Utilities"
        B1["Helper Functions (jesse/helpers.py)"]
        B2["Reporting Services (jesse/services/report.py)"]
        B3["Caching System (jesse/services/cache.py)"]
        B4["Process Management (jesse/services/multiprocessing.py)"]
    end

    B1 --> C1["Time/Date Utilities"]
    B1 --> C2["Trading Math"]
    B1 --> C3["Symbol Handling"]
    B1 --> C4["App State Detection"]

    B2 --> D1["Live Trade Status"]
    B2 --> D2["Portfolio Metrics"]
    B2 --> D3["Trades & Orders"]
    B2 --> D4["Logs & Watchlists"]

    B3 --> E1["Data Persistence (Pickle)"]
    B3 --> E2["Expiration Logic"]
    B3 --> E3["Performance Optimization (lru_cache)"]

    B4 --> F1["Multiprocessing (mp.Process)"]
    B4 --> F2["Process Lifecycle Management"]
    B4 --> F3["Redis-based Tracking"]
    B4 --> F4["Cooperative Termination"]

    C1 & C2 & C3 & C4 & D1 & D2 & D3 & D4 & E1 & E2 & E3 & F1 & F2 & F3 & F4 --> G["Core Jesse Functionality"]
```
Sources: [jesse/helpers.py:1-1163](), [jesse/services/report.py:1-218](), [jesse/services/cache.py:1-119](), [jesse/services/multiprocessing.py:1-149]()

## Helper Functions

The `jesse/helpers.py` module contains a collection of general-purpose helper functions that are used throughout the Jesse framework. These functions cover a wide range of functionalities, including time and date conversions, trading-related mathematical calculations, string manipulations for symbols, application mode detection, and various data processing utilities. They aim to simplify common tasks and ensure consistency across the codebase.

For details on specific helper functions like `app_currency()`, `app_mode()`, `get_candle_source()`, and `estimate_PNL()`, see [Helper Functions](#12.1).

Sources: [jesse/helpers.py:1-1163]()

## Reporting Services

The `jesse/services/report.py` module provides functions for generating various reports and retrieving real-time data about the trading session. These services are essential for monitoring live trades, analyzing backtest results, and providing data to the web dashboard. They allow access to information about open positions, historical trades, current candle data, performance metrics, and application logs.

For a detailed explanation of functions for retrieving positions, candles, trades, metrics, watch lists, and logs, see [Reporting Services](#12.2).

Sources: [jesse/services/report.py:1-218]()

## Caching System

Jesse implements a caching system, primarily managed by the `Cache` class in `jesse/services/cache.py`, to improve performance by storing frequently accessed data. This system uses pickle for serialization and file-based storage, with mechanisms for setting expiration times and flushing cached data. It also leverages `functools.lru_cache` for method-level caching.

For an in-depth look at the `Cache` class, pickle-based storage, expiration logic, and performance optimizations, see [Caching System](#12.3).

Sources: [jesse/services/cache.py:1-119]()

## Process Management

The `jesse/services/multiprocessing.py` module handles the creation and management of multiple processes within the Jesse framework, especially critical for parallel execution in optimization and Monte Carlo modes. The `ProcessManager` class orchestrates the lifecycle of these processes, tracks their status using Redis, and ensures cooperative termination. This system is built upon Python's `multiprocessing` module, configured to use the 'spawn' start method for better compatibility across different operating systems.

For a comprehensive understanding of the `ProcessManager`, multiprocessing, process lifecycle, Redis-based tracking, and cooperative termination, see [Process Management](#12.4).

Sources: [jesse/services/multiprocessing.py:1-149]()

---

