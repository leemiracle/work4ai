<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easyquotation · extra page Mainland China Sources · fetched 2026-11-12 -->

# Mainland China Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/sina.py](easyquotation/sina.py)
- [easyquotation/tencent.py](easyquotation/tencent.py)
- [tests/test_sina.py](tests/test_sina.py)

</details>



## Purpose and Scope

This document provides detailed documentation for the Sina Finance and Tencent Finance data sources in the easyquotation library. These two sources allow users to fetch real-time stock quotes from mainland China's major financial data providers. For information about other specialized data sources like JSL, HKQuote, DayKline, and BOC, see [Specialized Sources](#2.2.2).

## Overview

Sina Finance and Tencent Finance are two primary free data sources for mainland China stock market information. The easyquotation library implements dedicated classes for each provider, following the same interface defined by the BaseQuotation abstract class.

```mermaid
classDiagram
    BaseQuotation <|-- Sina
    BaseQuotation <|-- Tencent
    
    class BaseQuotation {
        <<abstract>>
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
        +real(stock_codes, prefix): Dict
        +market_snapshot(prefix): Dict
    }
    
    class Sina {
        +max_num: int = 800
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
        +_get_headers(): Dict
    }
    
    class Tencent {
        +max_num: int = 60
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
        +_safe_float(s): Optional[float]
        +_safe_acquire_float(stock, idx): Optional[float]
    }
```

Sources: [easyquotation/sina.py:8-78](), [easyquotation/tencent.py:9-108]()

## Sina Finance Data Source

### Class Overview

The `Sina` class implements access to Sina Finance's free stock quote API. It inherits from `BaseQuotation` and provides mainland China stock data with up to 800 stocks per request.

Key features:
- Supports market snapshots and specific stock queries
- Returns detailed stock information including name, price, volume, and bid/ask data
- Handles missing or empty stock data gracefully

### API Details

The Sina Finance API is accessed via HTTP GET requests with a list of stock codes. The API accepts up to 800 stock codes per request, making it efficient for fetching large batches of stock data.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Sina as "Sina Class"
    participant API as "Sina Finance API"
    
    Client->>Sina: real(['sh000001', '162411'])
    Sina->>Sina: gen_stock_list(stock_codes)
    Sina->>Sina: _fetch_stock_data(stock_list)
    Sina->>API: HTTP GET http://hq.sinajs.cn/rn={timestamp}&list=sh000001,162411
    API-->>Sina: Raw text response
    Sina->>Sina: format_response_data(response)
    Sina-->>Client: Formatted dictionary of stock data
```

Sources: [easyquotation/sina.py:24-33]()

The Sina API endpoint is defined in the `stock_api` property:

```python
@property
def stock_api(self) -> str:
    return f"http://hq.sinajs.cn/rn={int(time.time() * 1000)}&list="
```

The endpoint includes a timestamp parameter (`rn`) to prevent caching. Additionally, the `_get_headers` method adds a required Referer header to the request:

```python
def _get_headers(self) -> dict:
    headers = super()._get_headers()
    return {
        **headers,
        'Referer': 'http://finance.sina.com.cn/'
    }
```

Sources: [easyquotation/sina.py:24-33]()

### Data Parsing

Sina responds with a text format that needs to be parsed using regular expressions. The class defines regex patterns to extract stock details:

```python
grep_detail = re.compile(
    r"(\d+)=[^\s]([^\s,]+?)%s%s"
    % (r",([\.\d]+)" * 29, r",([-\.\d:]+)" * 2)
)
grep_detail_with_prefix = re.compile(
    r"(\w{2}\d+)=[^\s]([^\s,]+?)%s%s"
    % (r",([\.\d]+)" * 29, r",([-\.\d:]+)" * 2)
)
del_null_data_stock = re.compile(
    r"(\w{2}\d+)=\"\";"
)
```

The `format_response_data` method handles the parsing of the raw API response and converts it into a structured dictionary.

Sources: [easyquotation/sina.py:11-22](), [easyquotation/sina.py:35-78]()

### Response Format

The Sina data source returns a dictionary with stock codes as keys and detailed stock information as values. Each stock entry contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| name | string | Stock name |
| open | float | Opening price |
| close | float | Previous closing price |
| now | float | Current price |
| high | float | Day high |
| low | float | Day low |
| buy | float | Current bid price |
| sell | float | Current ask price |
| turnover | int | Turnover rate |
| volume | float | Trading volume |
| bid1 to bid5 | float | Five levels of bid prices |
| bid1_volume to bid5_volume | int | Volumes at each bid price level |
| ask1 to ask5 | float | Five levels of ask prices |
| ask1_volume to ask5_volume | int | Volumes at each ask price level |
| date | string | Trading date (YYYY-MM-DD) |
| time | string | Trading time (HH:MM:SS) |

Sources: [easyquotation/sina.py:35-78]()

### Handling Empty Data

The Sina source includes special handling for empty stock data. When the API returns an empty string for a stock (e.g., `var hq_str_sz160923="";`), the implementation skips that stock to avoid parsing errors.

Sources: [tests/test_sina.py:22-100]()

## Tencent Finance Data Source

### Class Overview

The `Tencent` class provides access to Tencent Finance's free stock quote API. Similar to the Sina class, it inherits from `BaseQuotation` but has a lower limit of 60 stocks per request.

Key features:
- Returns more detailed stock information than Sina
- Includes PE ratio, PB ratio, market capitalization, and other metrics
- Handles missing values gracefully with safe float parsing

### API Details

The Tencent Finance API is accessed through HTTP GET requests with a list of stock codes. The API endpoint is:

```python
@property
def stock_api(self) -> str:
    return "http://qt.gtimg.cn/q="
```

Unlike Sina, Tencent doesn't require a timestamp parameter or special headers.

Sources: [easyquotation/tencent.py:15-17]()

```mermaid
flowchart TD
    A["Client Code"] --> |"use('tencent')"| B["Factory (api.py)"]
    B --> |"creates"| C["Tencent Class"]
    C --> |"real(['sh000001', '162411'])"| D["gen_stock_list()"]
    D --> E["_fetch_stock_data()"]
    E --> |"HTTP GET"| F["Tencent API\nhttp://qt.gtimg.cn/q=sh000001,162411"]
    F --> |"response"| G["format_response_data()"]
    G --> |"parsed data"| H["Stock Data Dictionary"]
    H --> A
```

Sources: [easyquotation/tencent.py:9-108]()

### Data Parsing

Tencent's API returns data in a different format than Sina. The `format_response_data` method splits the response by semicolons and then further splits each stock's data by tildes (`~`).

The class includes helper methods to safely handle missing or invalid numeric values:

```python
def _safe_float(self, s: str) -> Optional[float]:
    try:
        return float(s)
    except ValueError:
        return None

def _safe_acquire_float(self, stock: list, idx: int) -> Optional[float]:
    try:
        return self._safe_float(stock[idx])
    except IndexError:
        return None
```

These methods ensure that parsing won't fail if certain fields are missing or cannot be converted to floats.

Sources: [easyquotation/tencent.py:19-108]()

### Response Format

The Tencent data source returns a richer set of fields than Sina. In addition to basic price and volume data, it includes:

| Field | Type | Description |
|-------|------|-------------|
| name | string | Stock name |
| code | string | Stock code |
| now | float | Current price |
| close | float | Previous closing price |
| open | float | Opening price |
| volume | float | Trading volume (in shares) |
| bid_volume | int | Total bid volume |
| ask_volume | float | Total ask volume |
| bid1 to bid5 | float | Five levels of bid prices |
| bid1_volume to bid5_volume | int | Volumes at each bid price level |
| ask1 to ask5 | float | Five levels of ask prices |
| ask1_volume to ask5_volume | int | Volumes at each ask price level |
| datetime | datetime | Trading date and time as Python datetime object |
| high | float | Day high |
| low | float | Day low |
| turnover | float | Turnover rate |
| PE | float | Price-to-earnings ratio |
| PB | float | Price-to-book ratio |
| 涨停价 | float | Upper limit price |
| 跌停价 | float | Lower limit price |
| 流通市值 | float | Circulation market value |
| 总市值 | float | Total market value |

Sources: [easyquotation/tencent.py:32-86]()

## Comparison of Sina and Tencent Sources

### Feature Comparison

| Feature | Sina | Tencent |
|---------|------|---------|
| Max stocks per request | 800 | 60 |
| Data fields | Basic price, volume, bid/ask | Extended with PE, PB, market cap |
| Date/time format | Separate date and time strings | Python datetime object |
| Special requirements | Referer header required | None |
| Empty data handling | Regex filtering | Safe type conversion |

### Usage Considerations

- **Sina** is more efficient when fetching large numbers of stocks due to its higher limit of 800 stocks per request.
- **Tencent** provides more detailed financial metrics, making it better for fundamental analysis.
- **Sina** requires a Referer header to work correctly, which is handled automatically by the implementation.
- **Tencent** converts date and time to a Python datetime object, which is more convenient for further processing.

Choose the appropriate source based on your specific needs:
- For maximum performance with large watchlists, use Sina
- For detailed fundamental data, use Tencent

Sources: [easyquotation/sina.py:8-78](), [easyquotation/tencent.py:9-108]()

## Basic Usage Examples

Here are some basic examples of how to use the Sina and Tencent data sources:

### Fetch data from Sina

```python
import easyquotation

# Create a Sina quotation instance
quotation = easyquotation.use('sina')

# Get data for specific stocks
data = quotation.real(['sh000001', 'sz399001'])

# Get market snapshot with stock code prefixes
snapshot = quotation.market_snapshot(prefix=True)
```

### Fetch data from Tencent

```python
import easyquotation

# Create a Tencent quotation instance
quotation = easyquotation.use('tencent')

# Get data for specific stocks
data = quotation.real(['sh000001', 'sz399001'])

# Get market snapshot with stock code prefixes
snapshot = quotation.market_snapshot(prefix=True)
```

For more comprehensive usage examples, see [Basic Usage](#4.1).

Sources: [easyquotation/sina.py:8-78](), [easyquotation/tencent.py:9-108]()

---

