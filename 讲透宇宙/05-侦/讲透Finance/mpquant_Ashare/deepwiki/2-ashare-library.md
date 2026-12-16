<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/Ashare · page 2 Ashare Library · fetched 2026-11-12 -->

# Ashare Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)

</details>



## Purpose and Scope

The Ashare Library is the core data retrieval component of the mpquant/Ashare system, providing a unified interface for accessing Chinese stock market data from multiple financial data sources. This document covers the design, structure, and functionality of the Ashare.py module, which serves as the foundation for all stock data operations within the system.

For information about technical analysis capabilities, see [Technical Analysis with MyTT](#3).
For practical usage examples, see [Practical Examples](#4).

Sources: [Ashare.py:1-1]()

## Overview

The Ashare Library is designed to fetch stock market data from Chinese financial data providers (primarily Sina Finance and Tencent Finance) and return it in a standardized pandas DataFrame format. It supports multiple time frames ranging from 1-minute data to monthly data and handles different stock code formats automatically.

```mermaid
graph TD
    User["User Application"] -->|"Calls get_price()"| Ashare["Ashare Library"]
    
    Ashare -->|"Primary Source"| Sina["Sina Finance API"]
    Ashare -->|"Backup/Alternative Source"| Tencent["Tencent Finance API"]
    
    Sina -->|"JSON Response"| DataProcessing["Data Processing"]
    Tencent -->|"JSON Response"| DataProcessing
    
    DataProcessing -->|"Pandas DataFrame"| User
    
    subgraph "Ashare.py Module"
        Ashare
        DataProcessing
    end
```

**Diagram: Ashare Library Component Overview**

Sources: [Ashare.py:1-2](), [Ashare.py:49-61]()

## Core Architecture

The Ashare Library is built around a layered architecture with a single unified entry point function (`get_price`) that delegates to specialized data retrieval functions based on the requested data frequency and availability of data sources.

```mermaid
graph TD
    get_price["get_price()\nMain Entry Point"] -->|"Daily/Weekly/Monthly"| get_price_sina["get_price_sina()\nSina Finance API"]
    get_price -->|"Daily/Weekly/Monthly\n(Fallback)"| get_price_day_tx["get_price_day_tx()\nTencent Daily API"]
    get_price -->|"1-minute data"| get_price_min_tx["get_price_min_tx()\nTencent Minutes API"]
    get_price -->|"5m/15m/30m/60m\ndata"| get_price_sina
    get_price -->|"5m/15m/30m/60m\n(Fallback)"| get_price_min_tx
    
    get_price_sina -->|"Returns"| DataFrame1["Pandas DataFrame"]
    get_price_day_tx -->|"Returns"| DataFrame2["Pandas DataFrame"]
    get_price_min_tx -->|"Returns"| DataFrame3["Pandas DataFrame"]
    
    DataFrame1 -->|"Standardized Format"| FinalOutput["Final Output"]
    DataFrame2 -->|"Standardized Format"| FinalOutput
    DataFrame3 -->|"Standardized Format"| FinalOutput
```

**Diagram: Function Call Hierarchy in Ashare Library**

Sources: [Ashare.py:4-61]()

## Key Components and Functions

### Main Interface Function

The `get_price()` function serves as the primary interface for retrieving stock data, handling various stock code formats and time frequencies.

```
get_price(code, end_date='', count=10, frequency='1d', fields=[])
```

**Parameters:**
- `code`: Stock code in either format (e.g., 'sh000001' or '000001.XSHG')
- `end_date`: End date for data retrieval (optional)
- `count`: Number of data points to retrieve (default: 10)
- `frequency`: Time frame for data ('1m', '5m', '15m', '30m', '60m', '1d', '1w', '1M')
- `fields`: Fields to retrieve (not currently used in implementation)

**Returns:**
- A pandas DataFrame with columns: open, high, low, close, volume

Sources: [Ashare.py:49-61]()

### Data Source Functions

#### Sina Finance Data Retrieval

```
get_price_sina(code, end_date='', count=10, frequency='60m')
```
Retrieves stock data from Sina Finance API, supporting multiple time frames including minute-level and daily/weekly/monthly data.

Sources: [Ashare.py:30-47]()

#### Tencent Finance Daily Data Retrieval

```
get_price_day_tx(code, end_date='', count=10, frequency='1d')
```
Retrieves daily, weekly, or monthly stock data from Tencent Finance API.

Sources: [Ashare.py:4-14]()

#### Tencent Finance Minute Data Retrieval

```
get_price_min_tx(code, end_date=None, count=10, frequency='1d')
```
Retrieves minute-level stock data from Tencent Finance API.

Sources: [Ashare.py:16-27]()

## Data Flow Process

The following diagram illustrates how data flows through the Ashare Library system:

```mermaid
sequenceDiagram
    participant User as "User Application"
    participant get_price as "get_price()"
    participant get_price_sina as "get_price_sina()"
    participant get_price_day_tx as "get_price_day_tx()"
    participant get_price_min_tx as "get_price_min_tx()"
    participant SinaAPI as "Sina Finance API"
    participant TencentAPI as "Tencent Finance API"
    
    User->>get_price: Request stock data
    
    alt Daily/Weekly/Monthly Data
        get_price->>get_price_sina: Try primary source
        get_price_sina->>SinaAPI: HTTP request
        
        alt Sina API Success
            SinaAPI-->>get_price_sina: JSON response
            get_price_sina-->>get_price: Pandas DataFrame
        else Sina API Failure
            get_price->>get_price_day_tx: Try fallback source
            get_price_day_tx->>TencentAPI: HTTP request
            TencentAPI-->>get_price_day_tx: JSON response
            get_price_day_tx-->>get_price: Pandas DataFrame
        end
    else 1-minute Data
        get_price->>get_price_min_tx: Direct request (only source)
        get_price_min_tx->>TencentAPI: HTTP request
        TencentAPI-->>get_price_min_tx: JSON response
        get_price_min_tx-->>get_price: Pandas DataFrame
    else 5m/15m/30m/60m Data
        get_price->>get_price_sina: Try primary source
        get_price_sina->>SinaAPI: HTTP request
        
        alt Sina API Success
            SinaAPI-->>get_price_sina: JSON response
            get_price_sina-->>get_price: Pandas DataFrame
        else Sina API Failure
            get_price->>get_price_min_tx: Try fallback source
            get_price_min_tx->>TencentAPI: HTTP request
            TencentAPI-->>get_price_min_tx: JSON response
            get_price_min_tx-->>get_price: Pandas DataFrame
        end
    end
    
    get_price-->>User: Final DataFrame result
```

**Diagram: Data Flow and Fallback Mechanism in Ashare Library**

Sources: [Ashare.py:49-61]()

## Stock Code Format Handling

The Ashare Library supports multiple stock code formats and automatically converts between them:

| Format Example | Description | Internal Conversion |
|----------------|-------------|---------------------|
| `sh000001` | Shanghai Stock Exchange, direct format | Used directly |
| `sz399001` | Shenzhen Stock Exchange, direct format | Used directly |
| `000001.XSHG` | Shanghai Stock Exchange, alternate format | Converted to `sh000001` |
| `399001.XSHE` | Shenzhen Stock Exchange, alternate format | Converted to `sz399001` |

The conversion is handled automatically in the `get_price()` function, providing flexibility for users.

Sources: [Ashare.py:50-51]()

## Supported Time Frames

The Ashare Library supports retrieving data in various time frames:

| Frequency Code | Description | Data Source Priority |
|----------------|-------------|----------------------|
| `1m` | 1-minute data | Tencent only |
| `5m` | 5-minute data | Sina (primary), Tencent (fallback) |
| `15m` | 15-minute data | Sina (primary), Tencent (fallback) |
| `30m` | 30-minute data | Sina (primary), Tencent (fallback) |
| `60m` | 60-minute data | Sina (primary), Tencent (fallback) |
| `1d` | Daily data | Sina (primary), Tencent (fallback) |
| `1w` | Weekly data | Sina (primary), Tencent (fallback) |
| `1M` | Monthly data | Sina (primary), Tencent (fallback) |

Sources: [Ashare.py:53-60]()

## Data Source Fallback Mechanism

The Ashare Library implements a robust fallback mechanism to ensure data availability:

1. For daily, weekly, and monthly data:
   - Try Sina Finance API first
   - Fall back to Tencent Finance API if Sina fails

2. For 1-minute data:
   - Use Tencent Finance API exclusively (only available source)

3. For other minute-level data (5m, 15m, 30m, 60m):
   - Try Sina Finance API first
   - Fall back to Tencent Finance API if Sina fails

This approach maximizes data availability while prioritizing the most reliable source for each data frequency.

```mermaid
flowchart TD
    start["get_price()"] --> freqCheck{"Check\nfrequency"}
    
    freqCheck -->|"1d/1w/1M"| dailyRoute["Try get_price_sina()"]
    freqCheck -->|"1m"| minuteRoute["Use get_price_min_tx()"]
    freqCheck -->|"5m/15m/30m/60m"| otherMinRoute["Try get_price_sina()"]
    
    dailyRoute --> dailyTry{"Sina\nSuccess?"}
    dailyTry -->|"Yes"| returnSina["Return Sina Data"]
    dailyTry -->|"No"| dailyFallback["Use get_price_day_tx()"]
    dailyFallback --> returnTX1["Return Tencent Data"]
    
    minuteRoute --> returnTX2["Return Tencent Data"]
    
    otherMinRoute --> otherMinTry{"Sina\nSuccess?"}
    otherMinTry -->|"Yes"| returnSina
    otherMinTry -->|"No"| otherMinFallback["Use get_price_min_tx()"]
    otherMinFallback --> returnTX3["Return Tencent Data"]
    
    returnSina --> endPoint["Return DataFrame to User"]
    returnTX1 --> endPoint
    returnTX2 --> endPoint
    returnTX3 --> endPoint
```

**Diagram: Fallback Logic in Ashare Library**

Sources: [Ashare.py:53-60]()

## Output Data Structure

All data retrieval functions in the Ashare Library return pandas DataFrames with a consistent structure:

| Column | Description | Data Type |
|--------|-------------|-----------|
| `open` | Opening price | float |
| `close` | Closing price | float |
| `high` | Highest price | float |
| `low` | Lowest price | float |
| `volume` | Trading volume | float |

The DataFrame is indexed by a datetime index representing the time period for each data point.

Sources: [Ashare.py:12-14](), [Ashare.py:22-26](), [Ashare.py:41-46]()

## Basic Usage Example

Here's a simple example of how to use the Ashare Library to retrieve stock data:

```python
from Ashare import get_price

# Get daily data for Shanghai Stock Index
df = get_price('sh000001', frequency='1d', count=10)
print(df)

# Get 15-minute data for Shanghai Stock Index using alternate code format
df = get_price('000001.XSHG', frequency='15m', count=10)
print(df)
```

For more detailed examples, see [Practical Examples](#4).

Sources: [Ashare.py:62-67]()

## Implementation Notes

- The library makes HTTP requests to public financial APIs and parses the JSON responses.
- No authentication is required for the data sources used.
- All date values are converted to pandas datetime objects for easy manipulation.
- The library automatically handles the formatting differences between different data sources.
- For real-time or near-real-time data, the most recent data point is updated with the latest available quote.

Sources: [Ashare.py:26](), [Ashare.py:1-3]()

---

