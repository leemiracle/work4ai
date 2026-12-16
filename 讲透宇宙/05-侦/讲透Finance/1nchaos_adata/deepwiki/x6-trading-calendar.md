<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · extra page Trading Calendar · fetched 2026-11-12 -->

# Trading Calendar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/headers/ths_headers.py](adata/common/headers/ths_headers.py)
- [adata/stock/info/trade_calendar.py](adata/stock/info/trade_calendar.py)
- [tests/adata_test/adata_test.py](tests/adata_test/adata_test.py)
- [tests/adata_test/stock/info_test.py](tests/adata_test/stock/info_test.py)
- [tests/adata_test/stock/market_concept_test.py](tests/adata_test/stock/market_concept_test.py)
- [tests/adata_test/stock/trade_calendar_test.py](tests/adata_test/stock/trade_calendar_test.py)

</details>



## Introduction

The Trading Calendar module provides functionality to retrieve and work with stock market trading calendar data for the Chinese stock market. This module is essential for financial analysis that depends on knowing which days are trading days (open market days) versus non-trading days (weekends, holidays, and other market closures).

This documentation covers the implementation, usage, and data structure of the Trading Calendar functionality in the adata package.

Sources: [adata/stock/info/trade_calendar.py:1-83]()

## Usage

The Trading Calendar can be accessed through the `adata.stock.info.trade_calendar()` function, which returns a pandas DataFrame containing the trading calendar information for a specified year.

```python
import adata

# Get trading calendar for the current year (default)
calendar = adata.stock.info.trade_calendar()

# Get trading calendar for a specific year
calendar_2024 = adata.stock.info.trade_calendar(year=2024)
```

Sources: [tests/adata_test/stock/info_test.py:29-33]()

## Data Structure

The trading calendar data is returned as a pandas DataFrame with the following columns:

| Column | Data Type | Description |
|--------|-----------|-------------|
| `trade_date` | string | The date in format `YYYY-MM-DD` |
| `trade_status` | integer | Trading status: 1 for trading days, 0 for non-trading days |
| `day_week` | integer | Day of the week (1-7, with 1 being Sunday) |

Sources: [adata/stock/info/trade_calendar.py:21-26](), [tests/adata_test/stock/trade_calendar_test.py:22-30]()

## Implementation Architecture

### Component Overview

```mermaid
flowchart TD
    subgraph "Client Interface"
        clientCode["Client Code"]
        adataAPI["adata.stock.info.trade_calendar()"]
    end
    
    subgraph "Implementation"
        tradeCalendar["TradeCalendar class"]
        calendarMethod["trade_calendar() method"]
        dataTypeMethod["_ensure_d_type() method"]
        fetchMethod["__calendar_szse() method"]
    end
    
    subgraph "Data Sources"
        cacheSource["Local Cache (CSV files)"]
        szseAPI["SZSE API"]
    end
    
    clientCode --> adataAPI
    adataAPI --> tradeCalendar
    tradeCalendar --> calendarMethod
    calendarMethod --> cacheSource
    calendarMethod --> fetchMethod
    fetchMethod --> szseAPI
    fetchMethod --> dataTypeMethod
```

Sources: [adata/stock/info/trade_calendar.py:16-83]()

### Data Acquisition Flow

```mermaid
sequenceDiagram
    participant Client
    participant TradeCalendarClass as "TradeCalendar"
    participant Cache as "Cache System"
    participant SZSE as "SZSE API"
    
    Client->>TradeCalendarClass: trade_calendar(year)
    
    Note over TradeCalendarClass: Check if year is provided
    alt year not provided
        TradeCalendarClass->>TradeCalendarClass: Get current year
    end
    
    TradeCalendarClass->>Cache: Check if year in cache
    
    alt Year is cached
        Cache-->>TradeCalendarClass: Return cached data
        TradeCalendarClass->>TradeCalendarClass: _ensure_d_type(df)
    else Year is not cached
        TradeCalendarClass->>SZSE: Request data for each month
        loop For each month 1-12
            TradeCalendarClass->>SZSE: Request month data
            SZSE-->>TradeCalendarClass: Return monthly data
            TradeCalendarClass->>TradeCalendarClass: Append to results
        end
        TradeCalendarClass->>TradeCalendarClass: Process and format data
        TradeCalendarClass->>TradeCalendarClass: _ensure_d_type(df)
    end
    
    TradeCalendarClass-->>Client: Return DataFrame
```

Sources: [adata/stock/info/trade_calendar.py:31-77]()

## Cache Mechanism

The Trading Calendar module implements a cache mechanism to improve performance and reduce the number of API calls to the exchange. The cache works as follows:

1. The system stores previously retrieved calendar data in CSV files
2. When a calendar for a specific year is requested, the system first checks if the data exists in the cache
3. If available, it loads the data from the CSV file
4. If not available, it fetches the data from the SZSE API

The cache is referenced using the `years` variable and `get_csv_path()` function from the `adata.stock.cache.calendar` module.

Sources: [adata/stock/info/trade_calendar.py:13](), [adata/stock/info/trade_calendar.py:40-44]()

## Data Source

The trading calendar data is sourced from the Shenzhen Stock Exchange (SZSE) API. If data for a requested year is not available in the cache, the system makes HTTP requests to the SZSE API for each month of the year.

API endpoint format:
```
http://www.szse.cn/api/report/exchange/onepersistenthour/monthList?month={year}-{month}
```

The system processes the API responses, extracts the trading calendar information, and combines the monthly data into a single DataFrame.

Sources: [adata/stock/info/trade_calendar.py:51-77]()

## Implementation Details

### Class Structure

```mermaid
classDiagram
    class TradeCalendar {
        -__COLUMNS: list
        -__DTYPES: dict
        +__init__()
        +trade_calendar(year=None): DataFrame
        -_ensure_d_type(df): DataFrame
        -__calendar_szse(year=None): DataFrame
    }
```

The `TradeCalendar` class consists of:

1. **Constants**:
   - `__COLUMNS`: Defines the column names for the returned DataFrame
   - `__DTYPES`: Specifies the data types for each column

2. **Public Methods**:
   - `trade_calendar(year=None)`: Main method to retrieve trading calendar data

3. **Private Methods**:
   - `_ensure_d_type(df)`: Ensures the DataFrame has the correct data types
   - `__calendar_szse(year=None)`: Fetches trading calendar data from SZSE API

Sources: [adata/stock/info/trade_calendar.py:16-77]()

## Error Handling and Data Validation

The module includes several mechanisms to ensure data integrity:

1. The system checks for valid HTTP responses (status code 200) when fetching data from the SZSE API
2. If the API request fails for a specific month, the system continues with the next month
3. If the result is empty, the system breaks out of the loop
4. The `_ensure_d_type` method ensures consistent data types for all columns

The comprehensive test suite validates:
- Data structure (required columns and correct data types)
- Data values (valid ranges for trade_status and day_week)
- Date format and year consistency

Sources: [adata/stock/info/trade_calendar.py:46-77](), [tests/adata_test/stock/trade_calendar_test.py:13-47]()

## Integration with Other Modules

The Trading Calendar is part of the Stock Information module and is used by other modules in the adata package for date-aware analysis, including:

1. **Sentiment Analysis**: For north flow data processing that depends on trading dates
2. **Market Data**: For retrieving historical market data on valid trading days
3. **Financial Data**: For aligning financial reporting dates with trading days

Sources: [tests/adata_test/stock/info_test.py:29-33]()

---

