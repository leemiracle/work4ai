<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easyquotation · page 6 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/__init__.py](easyquotation/__init__.py)
- [easyquotation/api.py](easyquotation/api.py)
- [easyquotation/basequotation.py](easyquotation/basequotation.py)

</details>



This document provides a comprehensive reference for the easyquotation API, covering the core components that enable retrieving stock market data from various sources. It details the factory function, base class, and common interfaces that all data source implementations share. For specific information about individual data sources, please refer to [Data Sources](#2.2) and its subpages.

## Core API Components

The easyquotation API consists of three main components:

1. **Factory Function**: Creates instances of specific quotation sources
2. **BaseQuotation Class**: Abstract base class defining the common interface
3. **Helper Functions**: Utility functions for working with stock codes

```mermaid
classDiagram
    class use {
        +function(source: str): BaseQuotation
    }
    
    class BaseQuotation {
        <<abstract>>
        +stock_api: str
        +max_num: int
        +market_snapshot(prefix): dict
        +real(stock_codes, prefix): dict
        +format_response_data(): dict
    }
    
    class Sina {
        +stock_api: str
        +format_response_data(): dict
    }
    
    class Tencent {
        +stock_api: str
        +format_response_data(): dict
    }
    
    class JSL {
        +etfindex()
        +qdii()
        +cb()
    }
    
    class HKQuote {
        +stock_api: str
        +format_response_data(): dict
    }
    
    class DayKline {
        +stock_api: str
        +format_response_data(): dict
    }
    
    class Boc {
        +get_exchange_rate(): dict
    }
    
    class Helpers {
        +get_stock_codes(): dict
        +update_stock_codes(): None
    }
    
    use --> BaseQuotation: creates
    BaseQuotation <|-- Sina: inherits
    BaseQuotation <|-- Tencent: inherits
    BaseQuotation <|-- JSL: inherits
    BaseQuotation <|-- HKQuote: inherits
    BaseQuotation <|-- DayKline: inherits
    BaseQuotation <|-- Boc: inherits
    BaseQuotation --> Helpers: uses
```

Sources: [easyquotation/api.py:1-20](), [easyquotation/basequotation.py:1-122](), [easyquotation/__init__.py:1-7]()

## Factory Function

The `use()` function is the primary entry point for creating quotation source instances.

```mermaid
flowchart LR
    A["use(source)"] --> B{Source Type}
    B -->|"sina"| C[Sina]
    B -->|"qq" or "tencent"| D[Tencent]
    B -->|"jsl"| E[Jsl]
    B -->|"boc"| F[Boc]
    B -->|"daykline"| G[DayKline]
    B -->|"hkquote"| H[HKQuote]
    B -->|unsupported| I[NotImplementedError]
```

### API: `easyquotation.use(source)`

Creates and returns an instance of the specified quotation source.

**Parameters:**
- `source` (str): Identifier of the quotation source to use. Valid values include:
  - `"sina"`: Sina Finance
  - `"qq"` or `"tencent"`: Tencent Finance
  - `"jsl"`: 集思录 (JSL)
  - `"boc"`: Bank of China
  - `"daykline"`: Daily K-line data
  - `"hkquote"`: Hong Kong stock quotes

**Returns:**
- An instance of the corresponding quotation class

**Raises:**
- `NotImplementedError`: If an unsupported source is specified

**Example:**
```python
import easyquotation

# Get a Sina Finance quotation instance
quotation = easyquotation.use('sina')
```

Sources: [easyquotation/api.py:7-20]()

## BaseQuotation Class

`BaseQuotation` is an abstract base class that defines the common interface for all quotation sources. It provides methods for fetching and formatting stock market data.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `stock_api` | str | Abstract property that must be implemented by subclasses to provide the API endpoint URL |
| `all` | dict | *Deprecated*. Use `market_snapshot()` instead. Returns data for all stocks |
| `all_market` | dict | Returns quotation data for all stocks with market prefix |

### Methods

#### Constructor

```python
def __init__(self)
```

Initializes the quotation object by creating an HTTP session and loading stock codes.

#### Stock List Generation

```python
def gen_stock_list(self, stock_codes)
```

Generates a list of comma-separated stock codes, respecting the `max_num` limit for batch requests.

**Parameters:**
- `stock_codes` (list): List of stock codes to include

**Returns:**
- List of comma-separated stock code strings suitable for API requests

#### Stock Code Management

```python
def _gen_stock_prefix(self, stock_codes)
```

Adds market prefixes (sh/sz/bj) to stock codes.

```python
@staticmethod
def load_stock_codes()
```

Loads stock codes from the configuration file.

#### Data Retrieval

```python
def real(self, stock_codes, prefix=False)
```

Returns real-time quotation for specified stock codes.

**Parameters:**
- `stock_codes` (str or list): Stock code(s) to query (e.g., '000001', 'sh000001', or ['000001', '000002'])
- `prefix` (bool): Whether to include market prefixes (sh/sz/bj) in the output keys

**Returns:**
- Dictionary with stock codes as keys and quotation data as values

```python
def market_snapshot(self, prefix=False)
```

Returns quotation data for all stocks in the market.

**Parameters:**
- `prefix` (bool): Whether to include market prefixes in the output keys

**Returns:**
- Dictionary with stock codes as keys and quotation data as values

```python
def get_stock_data(self, stock_list, **kwargs)
```

Fetches and formats stock data for the given stock list.

**Parameters:**
- `stock_list` (list): List of comma-separated stock code strings
- `**kwargs`: Additional parameters passed to `format_response_data`

```python
def _fetch_stock_data(self, stock_list)
```

Fetches raw stock data using parallel HTTP requests.

```python
def get_stocks_by_range(self, params)
```

Makes an HTTP request to the stock API for a range of stocks.

```python
def format_response_data(self, rep_data, **kwargs)
```

Abstract method that must be implemented by subclasses to parse and format the API response.

Sources: [easyquotation/basequotation.py:12-122]()

## Typical Data Flow

The following diagram illustrates the typical flow of method calls when retrieving stock data:

```mermaid
sequenceDiagram
    participant Client
    participant QuotationObj as BaseQuotation Instance
    
    Client->>QuotationObj: real(['000001', '600001'])
    QuotationObj->>QuotationObj: gen_stock_list(stock_codes)
    QuotationObj->>QuotationObj: _gen_stock_prefix(stock_codes)
    QuotationObj->>QuotationObj: get_stock_data(stock_list, prefix=False)
    QuotationObj->>QuotationObj: _fetch_stock_data(stock_list)
    
    activate QuotationObj
    loop For each batch in stock_list
        QuotationObj->>QuotationObj: get_stocks_by_range(batch)
        QuotationObj-->>+External API: HTTP Request
        External API-->>-QuotationObj: Raw Response Data
    end
    deactivate QuotationObj
    
    QuotationObj->>QuotationObj: format_response_data(responses, prefix=False)
    QuotationObj-->>Client: Formatted Market Data Dictionary
```

Sources: [easyquotation/basequotation.py:70-82](), [easyquotation/basequotation.py:106-121]()

## Response Data Structure

The data returned by `real()` and `market_snapshot()` methods has the following structure:

```mermaid
graph TD
    Root[Response Dictionary] --> StockA["stock_code → Detail Object"]
    Root --> StockB["stock_code → Detail Object"]
    Root --> StockC["stock_code → Detail Object"]
    
    StockA --> A1["name: Company Name"]
    StockA --> A2["open: Opening Price"]
    StockA --> A3["close: Previous Close"]
    StockA --> A4["now: Current Price"]
    StockA --> A5["high: Daily High"]
    StockA --> A6["low: Daily Low"]
    StockA --> A7["buy: Bid Price"]
    StockA --> A8["sell: Ask Price"]
    StockA --> A9["volume: Trading Volume"]
    StockA --> A10["turnover: Turnover Value"]
    StockA --> A11["bid_ask: Bid/Ask Price Levels"]
    StockA --> A12["date: Trading Date"]
    StockA --> A13["time: Last Update Time"]
```

The exact fields available in each stock detail object may vary depending on the data source, but most sources include at least the basic fields shown above.

Example response format:
```python
{
    "sh000001": {
        "name": "上证指数",
        "open": 3050.47,
        "close": 3056.30,
        "now": 3061.50,
        "high": 3065.21,
        "low": 3050.09,
        "buy": 0.0,
        "sell": 0.0,
        "volume": 84203196.0,
        "turnover": 9251159552.0,
        "bid1_volume": 0,
        "bid1": 0.0,
        "bid2_volume": 0,
        "bid2": 0.0,
        # ... additional bid/ask levels
        "date": "2023-08-01",
        "time": "15:01:03"
    },
    # ... additional stocks
}
```

Sources: [easyquotation/basequotation.py:70-82]()

## Available Data Source Implementations

The following data source classes are implemented in easyquotation:

| Source ID | Class | Description | Specific Features |
|-----------|-------|-------------|-------------------|
| `"sina"` | `Sina` | Sina Finance | Supports up to 800 stocks per request |
| `"qq"`, `"tencent"` | `Tencent` | Tencent Finance | Supports up to 60 stocks per request |
| `"jsl"` | `Jsl` | 集思录 (JSL) | ETF index, QDII, convertible bonds |
| `"boc"` | `Boc` | Bank of China | Exchange rates |
| `"daykline"` | `DayKline` | Daily K-line data | Historical daily K-line data |
| `"hkquote"` | `HKQuote` | Hong Kong Stock Exchange | Hong Kong stock quotes |

For detailed information about specific data source implementations, refer to the [Mainland China Sources](#2.2.1) and [Specialized Sources](#2.2.2) documentation.

Sources: [easyquotation/api.py:7-20]()

## Helper Functions

easyquotation provides two helper functions for managing stock codes:

### `get_stock_codes()`

Retrieves the dictionary of stock codes from the configuration file.

**Returns:**
- Dictionary with stock codes as keys and stock names as values

### `update_stock_codes()`

Updates the stock code configuration file with the latest codes from data sources.

**Returns:**
- None

Sources: [easyquotation/__init__.py:3-3]()

## Common Usage Patterns

### Getting Market Snapshot

```python
import easyquotation

# Create a quotation object using Sina as data source
quotation = easyquotation.use('sina')

# Get market snapshot without market prefixes
data = quotation.market_snapshot()

# Get market snapshot with market prefixes (sh/sz/bj)
data_with_prefix = quotation.market_snapshot(prefix=True)
```

### Getting Specific Stocks

```python
import easyquotation

quotation = easyquotation.use('sina')

# Get a single stock
data = quotation.real('000001')

# Get multiple stocks
data = quotation.real(['000001', '600001', '300001'])

# Get stocks with market prefixes in the response
data = quotation.real(['000001', '600001'], prefix=True)
```

For more detailed usage examples, refer to the [Usage Guide](#4) documentation.

Sources: [easyquotation/basequotation.py:70-82](), [easyquotation/basequotation.py:84-89]()

---

