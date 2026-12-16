<!-- source: DeepWiki mcp.deepwiki.com · repo mootdx/mootdx · page 4 Supplementary Features · fetched 2026-11-12 -->

# Supplementary Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mootdx/tools/DownloadTDXCaiWu.py](mootdx/tools/DownloadTDXCaiWu.py)
- [mootdx/utils/demjson.py](mootdx/utils/demjson.py)
- [mootdx/utils/factor.py](mootdx/utils/factor.py)
- [mootdx/utils/holiday.py](mootdx/utils/holiday.py)
- [mootdx/utils/pandas_cache.py](mootdx/utils/pandas_cache.py)
- [mootdx/utils/timer.py](mootdx/utils/timer.py)
- [tests/quotes/test_quotes_std.py](tests/quotes/test_quotes_std.py)
- [tests/utils/test_holiday.py](tests/utils/test_holiday.py)

</details>



This page documents the additional utilities and helper components in mootdx that support the core functionality of accessing and processing TDX (通达信) financial data. These supplementary features enhance the system with capabilities like trading calendar management, data caching, adjustment factor processing, and performance measurement tools. For information about core components like Quotes and Reader modules, see [Core Components](#2).

## Trading Calendar Management

The holiday calendar subsystem provides functionality to check trading holidays in different markets, which is essential for financial data analysis and trading applications.

```mermaid
flowchart TD
    subgraph "Holiday Functions"
        holiday["holiday()"] --> _holiday["_holiday()"]
        holiday_["holiday_()"] --> holiday
        holiday2["holiday2()"] --> holidays["holidays()"]
    end
    
    subgraph "Data Sources"
        sina["Sina Finance API"]
        tdx["TDX Website"]
    end
    
    subgraph "Caching"
        file_cache["@file_cache decorator"]
    end
    
    _holiday --> tdx
    holidays --> sina
    _holiday --> file_cache
    holidays --> file_cache
```

The holiday calendar system offers several functions:

- `holiday(date, format_, country, result)`: Checks if a date is a holiday in the specified country
- `holidays()`: Returns a DataFrame with all holiday dates retrieved from Sina Finance API
- `holiday2(date)`: Alternative implementation focusing on historical trading data

The system implements caching with a default 24-hour refresh time to avoid repeatedly fetching data from external sources. It requires the optional `py_mini_racer` package to parse JavaScript responses from the Sina Finance API.

Sources: [mootdx/utils/holiday.py:1-141]()

## Adjustment Factor System

The factor module provides functionality for retrieving stock adjustment factors (复权因子) necessary for calculating adjusted historical prices that account for stock splits, dividends, and other corporate actions.

```mermaid
flowchart LR
    subgraph "User Interface"
        client["Client Code"]
    end

    subgraph "Factor Processing"
        fq_factor["fq_factor(symbol, method)"]
    end

    subgraph "Caching System"
        file_cache["@file_cache decorator"]
    end

    subgraph "Data Source"
        sina["Sina Finance API"]
    end

    client --> fq_factor
    fq_factor --> file_cache
    file_cache -->|"Cache Miss"| sina
    file_cache -->|"Cache Hit"| client
```

The adjustment factor system:

1. Takes a stock symbol and adjustment method (`qfq` for forward adjustment or `hfq` for backward adjustment)
2. Cleans the symbol and determines the market (SH/SZ/BJ)
3. Checks if data is already cached locally
4. If needed, retrieves data from Sina Finance API
5. Returns a pandas DataFrame with dates and adjustment factors

The results are cached for 24 hours by default to improve performance for repeated queries.

Sources: [mootdx/utils/factor.py:1-41]()

## Data Caching System

Mootdx implements multiple caching strategies to improve performance, especially for expensive pandas DataFrame operations that are common in financial data analysis.

```mermaid
flowchart TD
    subgraph "Caching Decorators"
        file_cache["@file_cache\n(Core caching)"]
        pd_cache["@pd_cache\n(DataFrame-specific)"]
    end

    subgraph "Cache Management"
        file_expired["file_expired()\nChecks expiration"]
        pd_cached_delete["pd_cached_delete()\nClears cache"]
    end

    subgraph "Cache Storage"
        disk["Local Disk Cache"]
    end

    file_cache --> file_expired
    pd_cache --> file_expired
    file_expired --> disk
    pd_cached_delete --> disk
```

The caching system includes:

- `file_cache`: A general-purpose decorator used throughout mootdx for caching results to disk
- `pd_cache`: A specialized decorator for pandas DataFrames that hashes function code and arguments
- `file_expired`: Determines if cached files have expired based on creation time
- `pd_cached_delete`: Utility to clear cached DataFrame files

This caching system significantly improves performance when repeatedly accessing the same financial data, which is common in backtesting and analysis scenarios.

Sources: [mootdx/utils/pandas_cache.py:1-96]()

## Performance Measurement

Mootdx includes tools for measuring function execution time, which is valuable for performance optimization and identifying bottlenecks.

```mermaid
flowchart LR
    subgraph "Timer Utilities"
        timeit["@timeit decorator"]
    end

    subgraph "Execution Flow"
        start["Record Start Time"] --> execute["Execute Function"]
        execute --> end["Record End Time"]
        end --> calc["Calculate Duration"]
        calc --> format["Format Output"]
        format --> display["Display Results"]
    end

    timeit --> start
    display --> return["Return Original Result"]
```

The `timeit` decorator:

1. Records function start time
2. Executes the original function
3. Measures execution duration
4. Automatically formats results in milliseconds or seconds
5. Displays performance information
6. Returns the original function result

This simple utility helps monitor the performance of critical functions and identify areas for optimization.

Sources: [mootdx/utils/timer.py:1-34]()

## Financial Data Downloader

The TDX Financial Data Downloader provides a way to efficiently download and manage financial data files from TDX servers.

```mermaid
flowchart TD
    subgraph "Download Process"
        run["run()"] --> download_hash["download_cw_hashlist()"]
        download_hash --> download_due["download_due_cw()"]
        download_due --> |"Updates needed"| download_items["download_cw_items()"]
        download_items --> copy_right["copy_right_cw_to_tdx()"]
    end

    subgraph "Verification"
        check_hashlist["check_hashlist()"]
        checksum["checksum()"]
    end

    subgraph "Sources and Destinations"
        tdx_servers["TDX Servers"]
        temp_dir["Temporary Directory"]
        tdx_dir["TDX Main Directory"]
    end

    download_hash --> tdx_servers
    download_due --> check_hashlist
    check_hashlist --> checksum
    download_items --> tdx_servers
    download_items --> temp_dir
    copy_right --> tdx_dir
```

The TDX Financial Data Downloader features:

- Downloads hash lists to determine which files need updating
- Uses multithreading for parallel downloads (10 worker threads by default)
- Validates downloaded files using MD5 checksums
- Only copies verified files to the TDX directory structure
- Provides progress reporting during downloads

This tool helps maintain an up-to-date local copy of TDX financial data files for offline analysis.

Sources: [mootdx/tools/DownloadTDXCaiWu.py:1-216]()

## Integration with Core Components

The supplementary features integrate with mootdx's core components to create a complete financial data processing pipeline.

```mermaid
flowchart TD
    subgraph "Core Components"
        quotes["Quotes Module"]
        reader["Reader Module"]
        financial["Financial Module"]
        server["Server Module"]
    end
    
    subgraph "Supplementary Features"
        holiday["Holiday Calendar"]
        cache["Caching System"]
        timer["Performance Measurement"]
        factor["Adjustment Factors"]
        downloader["Data Downloader"]
    end
    
    quotes --> factor
    quotes --> cache
    quotes --> holiday
    reader --> cache
    financial --> cache
    financial --> downloader
    server --> timer
    factor --> cache
    holiday --> cache
```

Key integration points:

- **Quotes Module**: Uses adjustment factors and holiday calendar to provide accurate price data
- **Reader Module**: Employs caching for optimized file reading
- **Financial Module**: Uses the data downloader and caching system
- **Server Module**: Leverages performance measurement to select fastest TDX servers

Sources: [mootdx/utils/holiday.py:1-141](), [mootdx/utils/factor.py:1-41](), [mootdx/utils/pandas_cache.py:1-96](), [mootdx/utils/timer.py:1-34](), [tests/quotes/test_quotes_std.py:1-133]()

## Usage Examples

### Holiday Calendar

```python
from mootdx.utils.holiday import holiday, holidays

# Check if a specific date is a trading holiday in China
is_holiday = holiday('2022-01-31')
print(f"Is 2022-01-31 a holiday? {is_holiday}")

# Check with custom date format and different country
is_holiday = holiday('20220131', '%Y%m%d', country='美国')
print(f"Is 2022-01-31 a holiday in US? {is_holiday}")

# Get all trading holidays as a DataFrame
all_holidays = holidays()
```

### Adjustment Factors

```python
from mootdx.utils.factor import fq_factor

# Get forward adjustment factors for a stock
factors = fq_factor('600036', 'qfq')
print(factors.head())

# Get backward adjustment factors
factors_hfq = fq_factor('000001', 'hfq')
```

### Caching System

```python
from mootdx.utils.pandas_cache import pd_cache, pd_cached_delete
import pandas as pd

@pd_cache(expired=3600)  # Cache for 1 hour
def load_large_dataset():
    # This operation will only execute when cache is expired
    return pd.read_csv('large_file.csv')

# First call executes the function
data = load_large_dataset()

# Subsequent calls within the hour will use cached result
data = load_large_dataset()

# Clear the cache when needed
pd_cached_delete()
```

### Performance Measurement

```python
from mootdx.utils.timer import timeit

@timeit
def process_data():
    # Some time-consuming operation
    import time
    time.sleep(1.5)
    return "Data processed"

# The execution time will be automatically printed
result = process_data()
```

## Summary

The supplementary features of mootdx provide essential utilities that support the system's main functionality of accessing and processing TDX financial data:

| Feature | Purpose | Key Components |
|---------|---------|----------------|
| Holiday Calendar | Identify trading/non-trading days | `holiday()`, `holidays()` |
| Adjustment Factors | Price adjustment for corporate actions | `fq_factor()` |
| Caching System | Performance optimization | `file_cache`, `pd_cache` |
| Performance Measurement | Execution time monitoring | `timeit` decorator |
| Financial Data Downloader | TDX data file management | `DownloadTDXCaiWu` class |

These features create a robust framework for financial data analysis that handles real-world requirements such as accurate historical pricing, performance optimization, and efficient data management.

---

