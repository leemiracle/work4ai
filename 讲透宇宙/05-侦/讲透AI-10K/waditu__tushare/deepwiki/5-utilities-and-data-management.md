<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/tushare · page 5 Utilities and Data Management · fetched 2026-11-19 -->

# Utilities and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/boxoffice.rst](docs/boxoffice.rst)
- [docs/datayes.rst](docs/datayes.rst)
- [docs/macro.rst](docs/macro.rst)
- [docs/storing.rst](docs/storing.rst)
- [tushare/stock/billboard.py](tushare/stock/billboard.py)
- [tushare/stock/ref_vars.py](tushare/stock/ref_vars.py)
- [tushare/util/dateu.py](tushare/util/dateu.py)
- [tushare/util/netbase.py](tushare/util/netbase.py)

</details>



This page documents the utility functions and data management capabilities in TuShare. These components provide essential supporting functionality for the data acquisition and storage processes, offering tools for date manipulation, network operations, and data persistence.

For information about the main data acquisition systems, see [Stock Data System](#2) or [Alternative Markets](#3). For details on the API surface, see [API Surface](#1.2).

## Overview

The Utilities and Data Management system in TuShare consists of several key components that support the core data acquisition functionality:

```mermaid
graph TD
    subgraph "Utilities System"
        DateUtil["Date Utilities (dateu.py)"]
        NetUtil["Network Utilities (netbase.py)"]
        DataStorage["Data Storage Options"]
        RefVars["Reference Variables (ref_vars.py)"]
    end

    subgraph "Core TuShare Systems"
        API["TuShare API Surface"]
        StockData["Stock Data System"]
        AltMarkets["Alternative Markets"]
        MacroData["Macroeconomic Data"]
    end

    DateUtil --> StockData
    DateUtil --> AltMarkets
    DateUtil --> MacroData
    
    NetUtil --> StockData
    NetUtil --> AltMarkets
    NetUtil --> MacroData
    
    RefVars --> StockData
    
    API --> DataStorage
    StockData --> DataStorage
    AltMarkets --> DataStorage
    MacroData --> DataStorage
```

Sources: [tushare/util/dateu.py:1-129](), [tushare/util/netbase.py:1-29](), [tushare/stock/ref_vars.py:1-54](), [docs/storing.rst:1-227]()

## Date Utilities

The Date Utilities module (`dateu.py`) provides functions for working with dates, particularly in the context of financial data analysis. It includes functions for:

1. **Date Formatting and Conversion**
   - Converting between different date formats
   - Getting current date/time information
   - Converting between date and quarter representations

2. **Trading Calendar Management**
   - Determining if a date is a trading day or holiday
   - Finding previous trading days
   - Working with trading quarters

3. **Date Calculation**
   - Calculating differences between dates
   - Getting ranges of dates
   - Working with fiscal quarters

```mermaid
classDiagram
    class DateUtils {
        +year_qua(date) : List
        +today() : String
        +get_year() : Integer
        +get_month() : Integer
        +get_hour() : Integer
        +today_last_year() : String
        +day_last_week(days) : String
        +get_now() : String
        +int2time(timestamp) : String
        +diff_day(start, end) : Integer
        +get_quarts(start, end) : List
        +trade_cal() : DataFrame
        +is_holiday(date) : Boolean
        +last_tddate() : String
        +get_q_date(year, quarter) : String
    }
```

### Key Functions

- `year_qua(date)`: Converts a date string to a [year, quarter] list
- `is_holiday(date)`: Determines if a given date is a holiday or weekend (non-trading day)
- `trade_cal()`: Returns a DataFrame containing the trading calendar
- `last_tddate()`: Gets the previous trading date
- `get_q_date(year, quarter)`: Gets the end date of a specific fiscal quarter

Sources: [tushare/util/dateu.py:8-126]()

## Network Utilities

The Network Utilities module (`netbase.py`) provides a client for making HTTP requests to external data sources. It's a simple wrapper around Python's URL handling libraries, with methods for setting up requests with appropriate headers and fetching data.

```mermaid
classDiagram
    class Client {
        -_url : String
        -_ref : String
        -_cookie : String
        -_request : Request
        +__init__(url, ref, cookie)
        -_setOpener()
        +gvalue() : ByteString
    }
```

The `Client` class provides:

- Custom header management for HTTP requests
- User-agent setting to avoid request blocking
- Cookie handling for authenticated requests
- A simplified interface for retrieving values from URLs

This utility is used by various data acquisition modules to fetch data from external sources like financial websites and APIs.

Sources: [tushare/util/netbase.py:1-29]()

## Reference Variables

The Reference Variables module (`ref_vars.py`) contains constants and configuration values used across the TuShare system, particularly in the stock data modules. These include:

- URL patterns for various data sources
- Column definitions for returned DataFrames
- Parameter mappings and translations

This module centralizes configuration values, making it easier to maintain and update the system when external APIs change.

Sources: [tushare/stock/ref_vars.py:1-54]()

## Data Storage Options

TuShare provides multiple options for storing the data retrieved through its API. These options allow users to select the most appropriate storage format based on their specific use case.

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        API["TuShare API Call"]
        DataFrame["Pandas DataFrame"]
    end
    
    subgraph "Storage Options"
        CSV["CSV File"]
        Excel["Excel File"]
        HDF5["HDF5 File"]
        JSON["JSON File"]
        SQL["SQL Database"]
        MongoDB["MongoDB Database"]
    end
    
    API --> DataFrame
    DataFrame --> CSV
    DataFrame --> Excel
    DataFrame --> HDF5
    DataFrame --> JSON
    DataFrame --> SQL
    DataFrame --> MongoDB
```

### Storage Format Comparison

| Format | Advantages | Best Used For | TuShare Method |
|--------|------------|---------------|---------------|
| CSV | Simple, widely compatible | Small to medium datasets, sharing data | `to_csv()` |
| Excel | Interactive viewing, formatting | Small datasets, visual analysis | `to_excel()` |
| HDF5 | Fast I/O, compression, large datasets | Large datasets, time series | `to_hdf()` |
| JSON | Web compatibility, hierarchical data | API integration, web apps | `to_json()` |
| SQL DB | Queries, relational structure | Multi-table data, analytical queries | `to_sql()` |
| MongoDB | Schemaless, document-oriented | Diverse data structures, big data | Custom code via PyMongo |

### CSV Storage

CSV is the simplest storage option, using pandas DataFrame's built-in `to_csv()` method.

```python
# Store data to CSV
df = ts.get_hist_data('000875')
df.to_csv('c:/day/000875.csv')

# Store only specific columns
df.to_csv('c:/day/000875.csv', columns=['open', 'high', 'low', 'close'])

# Append to existing file
df.to_csv('c:/day/bigfile.csv', mode='a', header=None)
```

### Database Storage

For larger datasets or more complex data management needs, TuShare data can be stored in databases:

```python
# Store to MySQL
from sqlalchemy import create_engine
df = ts.get_tick_data('600848', date='2014-12-22')
engine = create_engine('mysql://user:passwd@127.0.0.1/db_name?charset=utf8')
df.to_sql('tick_data', engine)

# Store to MongoDB
import pymongo
import json
conn = pymongo.Connection('127.0.0.1', port=27017)
df = ts.get_tick_data('600848', date='2014-12-22')
conn.db.tickdata.insert(json.loads(df.to_json(orient='records')))
```

Sources: [docs/storing.rst:1-227]()

## Integration with Data Acquisition Systems

The utility modules integrate with TuShare's data acquisition systems, providing essential support services. Here's how these components work together:

```mermaid
sequenceDiagram
    participant User
    participant API as "TuShare API"
    participant DateUtil as "Date Utilities"
    participant NetUtil as "Network Utilities"
    participant DataFrame as "Pandas DataFrame"
    participant Storage as "Storage System"
    
    User->>API: Request data (e.g., get_hist_data)
    API->>DateUtil: Process date parameters
    DateUtil-->>API: Return formatted dates
    API->>NetUtil: Request data from external source
    NetUtil-->>API: Return raw data
    API->>DataFrame: Parse and format data
    API-->>User: Return DataFrame
    User->>Storage: Save data (e.g., to_csv, to_sql)
```

### Billboard Data Example

The Billboard module demonstrates how utility systems are integrated into data acquisition functions:

```python
def top_list(date = None, retry_count=3, pause=0.001):
    """Gets daily top list of stocks"""
    if date is None:
        if du.get_hour() < 18:  # Using date utils to determine time
            date = du.last_tddate()  # Get last trading date
        else:
            date = du.today()
    else:
        if(du.is_holiday(date)):  # Check if date is a holiday
            return None
    # ... rest of function ...
```

This example shows how the `dateu` utility module is used to handle date logic in the Billboard data acquisition function.

Sources: [tushare/stock/billboard.py:28-95]()

## Performance Considerations

When working with the utilities and data management functions, consider these performance implications:

1. **Storage Format Selection**: 
   - CSV is simple but slow for large datasets
   - HDF5 provides the best performance for large time series data
   - SQL databases work well for data that needs to be queried frequently

2. **Date Calculations**:
   - Trading calendar operations can be expensive as they load calendar files
   - Cache results when making repeated calls with the same parameters

3. **Network Operations**:
   - External API calls are the most common bottleneck
   - Use appropriate retry mechanisms for reliability
   - Consider implementing local caching for frequently accessed data

## Best Practices

1. **Data Storage**:
   - Store raw data in its original granularity
   - Use appropriate compression for large datasets
   - Document data transformations for reproducibility

2. **Date Handling**:
   - Use TuShare's date utilities for consistency with its data formats
   - Be aware of trading vs. calendar days when analyzing financial data

3. **Error Handling**:
   - Implement proper exception handling for network operations
   - Validate dates against the trading calendar to avoid requesting non-existent data

4. **Resource Management**:
   - Close database connections after use
   - Release file handles promptly when working with file storage

Sources: [docs/storing.rst:10-227](), [tushare/util/dateu.py:77-99](), [tushare/util/netbase.py:9-28]()

---

