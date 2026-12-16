<!-- source: DeepWiki mcp.deepwiki.com · repo Micro-sheep/efinance · page 6 Futures Module · fetched 2026-11-12 -->

# Futures Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [efinance/futures/__init__.py](efinance/futures/__init__.py)
- [efinance/futures/getter.py](efinance/futures/getter.py)

</details>



## Overview

The Futures Module provides functionality for retrieving and analyzing futures market data from China's major futures exchanges. It enables users to access basic information about futures contracts, historical price data, real-time market quotes, and detailed transaction information.

This module is part of the broader efinance package, focusing specifically on futures markets. For information about other financial instruments, see [Stock Module](#3), [Fund Module](#4), or [Bond Module](#5).

## Module Structure and Functionality

The Futures Module exposes four primary functions for accessing futures market data:

```mermaid
flowchart TD
    Client([Client Code]) -->|"import efinance as ef"| efinance
    efinance -->|"ef.futures"| FuturesModule["Futures Module"]
    
    subgraph "Public API Functions"
        FuturesModule -->|"ef.futures.get_futures_base_info()"| GetBaseInfo["Get basic information\nabout all futures contracts"]
        FuturesModule -->|"ef.futures.get_quote_history()"| GetHistory["Get historical price data\nfor specific futures"]
        FuturesModule -->|"ef.futures.get_realtime_quotes()"| GetRealTime["Get real-time quotes\nfor all futures"]
        FuturesModule -->|"ef.futures.get_deal_detail()"| GetDeal["Get transaction details\nfor specific futures"]
    end
    
    GetBaseInfo -->|"Uses"| GetRealTime
    GetHistory -->|"Calls"| CommonHistory["common.get_quote_history_for_futures"]
    GetRealTime -->|"Calls"| CommonRealtime["common.get_realtime_quotes_by_fs"]
    GetDeal -->|"Calls"| CommonDeal["common.get_deal_detail_for_futures"]
    
    CommonHistory -->|"Requests"| Eastmoney[("Eastmoney API")]
    CommonRealtime -->|"Requests"| Eastmoney
    CommonDeal -->|"Requests"| Eastmoney
```

Sources: [efinance/futures/__init__.py:1-13](), [efinance/futures/getter.py:1-9]()

## Data Flow Architecture

The data flow in the Futures Module follows a consistent pattern:

```mermaid
flowchart LR
    Client([Client Code]) -->|"1. Function Call"| FuturesAPI["Futures API"]
    FuturesAPI -->|"2. Delegate Request"| CommonInfra["Common Infrastructure"]
    CommonInfra -->|"3. HTTP Request"| Eastmoney[("Eastmoney API")]
    Eastmoney -->|"4. JSON Response"| CommonInfra
    CommonInfra -->|"5. Process Data"| CommonDF["Common DataFrame"]
    CommonDF -->|"6. Futures-Specific Processing"| FuturesDF["Futures DataFrame"]
    FuturesDF -->|"7. Return Result"| Client
```

Sources: [efinance/futures/getter.py:1-231]()

## Function Reference

### get_futures_base_info()

Retrieves basic information about all futures contracts from four exchanges (ZCE, DCE, CFFEX, and SHFE).

**Signature:**
```python
def get_futures_base_info() -> pd.DataFrame:
```

**Returns:** DataFrame containing futures contract codes, names, market IDs, and market types.

**Implementation Details:**
- Internally calls `get_realtime_quotes()` and filters specific columns
- Returns a subset of columns: ["期货代码", "期货名称", "行情ID", "市场类型"]

**Example:**
```python
import efinance as ef
futures_info = ef.futures.get_futures_base_info()
```

**Sample Output:**
```
    期货代码   期货名称        行情ID    市场类型
0      ZCM  动力煤主力     115.ZCM     郑商所
1    ZC201 动力煤201   115.ZC201     郑商所
2       jm   焦炭主力      114.jm     大商所
...    ...    ...         ...     ...
```

Sources: [efinance/futures/getter.py:12-46]()

### get_quote_history()

Retrieves historical price data for one or more futures contracts.

**Signature:**
```python
def get_quote_history(
    quote_ids: Union[str, List[str]],
    beg: str = "19000101",
    end: str = "20500101",
    klt: int = 101,
    fqt: int = 1,
    **kwargs
) -> pd.DataFrame:
```

**Parameters:**
- `quote_ids`: Single or list of futures quote IDs (from `行情ID` column in `get_futures_base_info()`)
- `beg`: Start date (format: "YYYYMMDD")
- `end`: End date (format: "YYYYMMDD")
- `klt`: Time interval (1=minute, 5=5min, 15=15min, 30=30min, 60=60min, 101=daily, 102=weekly, 103=monthly)
- `fqt`: Adjustment method (0=no adjustment, 1=forward adjustment, 2=backward adjustment)

**Returns:** 
- For single quote ID: DataFrame with historical price data
- For multiple quote IDs: Dictionary of DataFrames, or single concatenated DataFrame if `return_df=True` in kwargs

**Implementation Details:**
- Delegates to `common.get_quote_history_for_futures` with `quote_id_mode=True`
- Renames general column names to futures-specific ones
- Offers extended functionality through kwargs (e.g., `return_df=True` to return a single DataFrame)

**Example:**
```python
import efinance as ef
# Get data for a single futures contract
quote_id = ef.futures.get_realtime_quotes()['行情ID'][0]
history = ef.futures.get_quote_history(quote_id)

# Get data for multiple contracts as a single DataFrame
quote_ids = ef.futures.get_realtime_quotes()['行情ID'][:3]
multiple_history = ef.futures.get_quote_history(quote_ids, return_df=True)
```

Sources: [efinance/futures/getter.py:49-156]()

### get_realtime_quotes()

Retrieves the latest market data for all futures contracts.

**Signature:**
```python
@process_dataframe_and_series(remove_columns_and_indexes=["市场编号"])
def get_realtime_quotes() -> pd.DataFrame:
```

**Returns:** DataFrame containing current market data for all futures contracts (prices, changes, volumes, etc.)

**Implementation Details:**
- Uses `common.get_realtime_quotes_by_fs` with futures-specific configuration from `FS_DICT["futures"]`
- Decorated with `process_dataframe_and_series` to remove certain columns and apply other processing
- Renames general column names to futures-specific ones ("代码" → "期货代码", "名称" → "期货名称")

**Example:**
```python
import efinance as ef
quotes = ef.futures.get_realtime_quotes()
```

**Sample Output:**
```
    期货代码   期货名称  涨跌幅    最新价    最高    最低    今开   涨跌额 换手率  量比 动态市盈率   成交量       成交额   昨日收盘  总市值 流通市值      行情ID    市场类型
0      ZCM  动力煤主力  6.28  836.6  843.8  796.8  796.8  49.4   -  2.82     -  82954  6850341376.0   793.0    -     -  115.ZCM     郑商所
...    ...    ...   ...    ...    ...    ...    ...   ...  ...   ...   ...    ...          ...     ...   ...   ...     ...     ...
```

Sources: [efinance/futures/getter.py:159-196]()

### get_deal_detail()

Retrieves detailed transaction information for a specific futures contract on the latest trading day.

**Signature:**
```python
def get_deal_detail(quote_id: str, max_count: int = 1000000) -> pd.DataFrame:
```

**Parameters:**
- `quote_id`: The quote ID of the futures contract (from `行情ID` column in `get_futures_base_info()`)
- `max_count`: The maximum number of transaction records to return (default: 1000000)

**Returns:** DataFrame containing transaction details (time, price, volume, etc.)

**Implementation Details:**
- Delegates to `common.get_deal_detail_for_futures`
- Renames general column names to futures-specific ones ("代码" → "期货代码", "名称" → "期货名称")

**Example:**
```python
import efinance as ef
quote_id = ef.futures.get_realtime_quotes()['行情ID'][0]
deals = ef.futures.get_deal_detail(quote_id, max_count=10)
```

**Sample Output:**
```
    期货名称 期货代码      时间   昨收   成交价 成交量    单数
0  动力煤主力  ZCM  21:00:00  0.0  879.0   23   0.0
1  动力煤主力  ZCM  21:00:00  0.0  879.0    0 -373.0
...
```

Sources: [efinance/futures/getter.py:199-231]()

## Integration with Common Infrastructure

The Futures Module relies heavily on the efinance common infrastructure, following a pattern where futures-specific functions delegate to common functions and then apply specialized processing.

```mermaid
flowchart TD
    subgraph "futures/getter.py"
        FGet1["get_futures_base_info()"]
        FGet2["get_quote_history()"]
        FGet3["get_realtime_quotes()"]
        FGet4["get_deal_detail()"]
    end
    
    subgraph "common Module"
        CGet1["get_quote_history_for_futures()"]
        CGet2["get_realtime_quotes_by_fs()"]
        CGet3["get_deal_detail_for_futures()"]
        CConfig["FS_DICT (from common.config)"]
    end
    
    subgraph "utils Module"
        UProc["process_dataframe_and_series() decorator"]
    end
    
    FGet1 -->|"Uses internally"| FGet3
    FGet2 -->|"Imports and calls"| CGet1
    FGet3 -->|"Imports and calls"| CGet2
    FGet3 -->|"Uses"| CConfig
    FGet3 -->|"Decorated by"| UProc
    FGet4 -->|"Imports and calls"| CGet3
```

Sources: [efinance/futures/getter.py:1-9]()

## Development History

The Futures Module has evolved through several versions with notable enhancements:

| Version | Date | Changes |
|---------|------|---------|
| v0.5.0 | 2023-01-08 | Added support for Guangzhou Futures Exchange (广期所) quotes |
| v0.4.6 | 2022-06-05 | Added functionality to get transaction details for futures (`get_deal_detail`) |
| v0.3.6 | 2021-08-21 | Added real-time quotes functionality for futures (`get_realtime_quotes`) |

Sources: [changelog.md:47-52](), [changelog.md:99-101](), [changelog.md:209-212]()

## Usage Examples

### Basic Usage Pattern

A typical workflow for working with futures data:

1. Get basic information about all futures contracts:
```python
import efinance as ef
futures_info = ef.futures.get_futures_base_info()
```

2. Extract quote IDs for specific contracts of interest:
```python
# Filter for specific futures (e.g., "动力煤主力")
coal_futures = futures_info[futures_info['期货名称'] == '动力煤主力']
quote_id = coal_futures['行情ID'].iloc[0]
```

3. Get historical price data:
```python
# Daily data for the past year
from datetime import datetime
end_date = datetime.now().strftime('%Y%m%d')
start_date = (datetime.now().replace(year=datetime.now().year-1)).strftime('%Y%m%d')
history = ef.futures.get_quote_history(quote_id, beg=start_date, end=end_date)
```

4. Get real-time quotes:
```python
real_time = ef.futures.get_realtime_quotes()
# Filter for contracts of interest
coal_real_time = real_time[real_time['期货名称'] == '动力煤主力']
```

5. Get transaction details:
```python
deals = ef.futures.get_deal_detail(quote_id, max_count=100)
```

Sources: [efinance/futures/getter.py:12-231]()

## Notes

- The `行情ID` parameter required by several functions follows a specific format (e.g., "115.ZCM") that combines a market code and the futures code.
- All data is sourced from Eastmoney's API and returned as Pandas DataFrames for easy analysis.
- The module supports various Chinese futures exchanges including ZCE (郑商所), DCE (大商所), CFFEX (中金所), SHFE (上期所), and Guangzhou Futures Exchange (广期所).

---

