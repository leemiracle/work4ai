<!-- source: DeepWiki mcp.deepwiki.com · repo ranaroussi/yfinance · page 7 Testing and Quality Assurance · fetched 2026-11-12 -->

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

