<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easyquotation · extra page Specialized Sources · fetched 2026-11-12 -->

# Specialized Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/boc.py](easyquotation/boc.py)
- [easyquotation/daykline.py](easyquotation/daykline.py)
- [easyquotation/jsl.py](easyquotation/jsl.py)

</details>



## Purpose and Scope

This document provides detailed documentation of the specialized data sources within the easyquotation library. These sources include JSL (集思录), DayKline, HKQuote, and BOC (Bank of China). Unlike the mainstream China A-share sources covered in [Mainland China Sources](#2.2.1), these specialized sources are designed to provide access to specific market segments and financial instruments such as ETFs, QDII funds, convertible bonds, Hong Kong stocks, and exchange rates.

## Overview of Specialized Sources

The easyquotation library includes several specialized data sources that cater to specific market segments and data needs beyond the main stock markets:

| Source | Primary Function | Base Class | Data Types |
|--------|-----------------|------------|------------|
| JSL (集思录) | Provides data on ETFs, QDIIs, and convertible bonds | Independent | ETF indexes, QDII funds, Convertible bonds |
| DayKline | Provides historical K-line data | BaseQuotation | Daily K-line data for stocks |
| HKQuote | Provides Hong Kong stock quotes | BaseQuotation | Real-time Hong Kong stock data |
| BOC | Provides exchange rate data | Independent | Currency exchange rates |

These specialized sources expand the capabilities of easyquotation beyond simply providing real-time stock quotes, allowing users to access a broader range of financial information.

Sources: [easyquotation/jsl.py:1-210](), [easyquotation/daykline.py:1-57](), [easyquotation/boc.py:1-19]()

## Specialized Sources Architecture

```mermaid
classDiagram
    BaseQuotation <|-- DayKline
    BaseQuotation <|-- HKQuote
    
    class Jsl {
        __jsl_login_url: str
        __etf_index_url: str
        __etf_gold_url: str
        __etf_money_url: str
        __qdii_url: str
        __cb_url: str
        _cookie: Optional[str]
        set_cookie(cookie: str)
        _get_headers() dict
        formatetfindexjson(fundbjson)
        formatjisilujson(data)
        percentage2float(per)
        etfindex(index_id, min_volume, max_discount, min_discount)
        qdii(min_volume)
        cb(min_volume, cookie)
    }
    
    class DayKline {
        max_num: int = 1
        stock_api: str
        _gen_stock_prefix(stock_codes, day)
        format_response_data(rep_data, **kwargs)
    }
    
    class HKQuote {
        stock_api: str
        format_response_data(rep_data, **kwargs)
    }
    
    class Boc {
        url: str
        get_exchange_rate(currency)
    }
    
    class BaseQuotation {
        <<abstract>>
        max_num: int
        _session: Session
        stock_list: List
        stock_api: str
        format_response_data(rep_data, **kwargs)
    }
```

Sources: [easyquotation/jsl.py:12-200](), [easyquotation/daykline.py:22-52](), [easyquotation/boc.py:7-18]()

## Data Flow Among Specialized Sources

```mermaid
flowchart TD
    A["Client Application"] --> B["easyquotation API"]
    
    B --> C["JSL"]
    B --> D["DayKline"]
    B --> E["HKQuote"]
    B --> F["BOC"]
    
    C --> G["JSL API"]
    C --> H["ETF Data"]
    C --> I["QDII Data"]
    C --> J["Convertible Bond Data"]
    
    D --> K["Tencent K-line API"]
    D --> L["Historical Price Data"]
    
    E --> M["HK Stock API"]
    E --> N["HK Stock Quotes"]
    
    F --> O["BOC Website"]
    F --> P["Currency Exchange Rates"]
```

Sources: [easyquotation/jsl.py:17-36](), [easyquotation/daykline.py:27-30](), [easyquotation/boc.py:10]()

## JSL (集思录) Data Source

The `Jsl` class provides access to data from 集思录 (JiSiLu), a financial data platform specializing in ETF, QDII funds, and convertible bonds. Unlike other data sources in easyquotation, `Jsl` is not derived from `BaseQuotation` and has its own unique implementation.

### Features

- ETF index data retrieval with filtering options
- QDII fund data retrieval
- Convertible bond data retrieval
- Support for authentication via cookies

### Key Methods

#### ETF Index

```python
def etfindex(self, index_id="", min_volume=0, max_discount=None, min_discount=None)
```

Retrieves ETF data with these filtering parameters:
- `index_id`: Filter by specific index ID
- `min_volume`: Minimum trading volume
- `max_discount`: Maximum discount rate (for discount arbitrage)
- `min_discount`: Minimum discount rate (for premium arbitrage)

#### QDII Funds

```python
def qdii(self, min_volume=0)
```

Retrieves QDII fund data with optional minimum volume filtering.

#### Convertible Bonds

```python
def cb(self, min_volume=0, cookie=None)
```

Retrieves convertible bond data with optional minimum volume filtering and authentication cookie.

### Authentication

The `set_cookie` method allows setting authentication cookies for requests requiring login:

```python
def set_cookie(self, cookie: str)
```

Sources: [easyquotation/jsl.py:12-200]()

## DayKline Data Source

The `DayKline` class provides historical K-line data primarily for Hong Kong stocks. It inherits from `BaseQuotation` and specializes in retrieving daily price histories.

### Features

- Historical daily K-line data retrieval
- Adjustable time range (number of days)
- Support for qfq (forward adjusted) data

### Implementation Details

The `DayKline` class uses Tencent's free quote service to retrieve historical price data. It has a `max_num` of 1, meaning it processes one stock code at a time.

Key methods include:

- `stock_api`: Returns the base URL for the Tencent K-line API
- `_gen_stock_prefix`: Generates request parameters with stock code and number of days
- `format_response_data`: Parses and formats the raw API response

Sample URL format:
```
http://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get?_var=kline_dayqfq&param=hk00001,day,,,660,qfq
```

Sources: [easyquotation/daykline.py:1-57]()

## BOC (Bank of China) Data Source

The `Boc` class provides access to exchange rate data from the Bank of China website. Unlike most other data sources, it is not derived from `BaseQuotation`.

### Features

- Exchange rate data retrieval
- Currently specialized for USD/CNY rates

### Implementation

The `Boc` class scrapes exchange rate data from the Bank of China website:

```python
url = "http://www.boc.cn/sourcedb/whpj/"
```

The `get_exchange_rate` method retrieves the buy and sell rates for specified currencies (default is USD):

```python
def get_exchange_rate(self, currency="usa")
```

Returns a dictionary with `buy` and `sell` rates.

Sources: [easyquotation/boc.py:1-19]()

## Usage Patterns Across Specialized Sources

```mermaid
sequenceDiagram
    participant Client
    participant JSL as "Jsl Class"
    participant DayKline as "DayKline Class"
    participant Boc as "Boc Class"
    participant APIs as "External APIs"
    
    note over Client: ETF Data Retrieval
    Client->>JSL: Create JSL instance
    Client->>JSL: Optional: set_cookie(cookie)
    Client->>JSL: etfindex(index_id, min_volume, max_discount, min_discount)
    JSL->>APIs: HTTP request to JiSiLu ETF API
    APIs-->>JSL: ETF data response
    JSL->>JSL: Format and filter data
    JSL-->>Client: Formatted ETF dictionary

    note over Client: Historical K-line Data Retrieval
    Client->>DayKline: quotation = use("day_kline")
    Client->>DayKline: real(['hk00001'], day=500)
    DayKline->>APIs: HTTP request to Tencent K-line API
    APIs-->>DayKline: K-line data response
    DayKline->>DayKline: format_response_data()
    DayKline-->>Client: Historical price dictionary
    
    note over Client: Exchange Rate Retrieval
    Client->>Boc: Create Boc instance
    Client->>Boc: get_exchange_rate("usa")
    Boc->>APIs: HTTP request to BOC website
    APIs-->>Boc: HTML response
    Boc->>Boc: Parse exchange rates
    Boc-->>Client: Exchange rate dictionary
```

Sources: [easyquotation/jsl.py:87-200](), [easyquotation/daykline.py:22-52](), [easyquotation/boc.py:12-18]()

## Data Structures

### JSL ETF Data Structure

The `etfindex` method returns a dictionary with ETF fund IDs as keys and data details as values:

```python
{
    "fund_id1": {
        "fund_id": "512880",
        "name": "证券ETF",
        "index_id": "399975",
        "price": "1.036",
        "volume": "11319.3",
        "discount_rt": "-0.29%",
        # Additional fields...
    },
    "fund_id2": {
        # Similar structure
    }
}
```

### DayKline Data Structure

The `DayKline` class returns a dictionary with stock codes as keys and lists of daily data points as values:

```python
{
    "00001": [
        ["2021-01-01", "open", "close", "high", "low", "volume", ...],
        ["2021-01-02", "open", "close", "high", "low", "volume", ...],
        # Additional days...
    ],
    "00700": [
        # Similar structure
    ]
}
```

### BOC Exchange Rate Structure

The `get_exchange_rate` method returns a simple dictionary with buy and sell rates:

```python
{
    "buy": "7.1234",
    "sell": "7.2345"
}
```

Sources: [easyquotation/jsl.py:60-76](), [easyquotation/daykline.py:35-52](), [easyquotation/boc.py:12-18]()

## Integration with Main System

The specialized sources integrate with the main easyquotation system in different ways:

1. `DayKline` inherits from `BaseQuotation`, making it accessible through the standard factory pattern with `quotation = easyquotation.use("day_kline")`.

2. `Jsl` and `Boc` are standalone classes that must be instantiated directly:
   ```python
   jsl = easyquotation.jsl.Jsl()
   boc = easyquotation.boc.Boc()
   ```

This mixed approach allows specialized sources to maintain their unique features while still providing a consistent interface where appropriate.

Sources: [easyquotation/jsl.py:12](), [easyquotation/daykline.py:22](), [easyquotation/boc.py:7]()

---

