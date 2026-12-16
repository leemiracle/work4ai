<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easyquotation · page 4 Usage Guide · fetched 2026-11-12 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [easyquotation/__init__.py](easyquotation/__init__.py)
- [easyquotation/api.py](easyquotation/api.py)

</details>



This guide provides a comprehensive overview of how to use the `easyquotation` library to retrieve stock market data from various sources. The library offers a unified interface to access real-time quotes from Sina Finance, Tencent Finance, JSL (集思录), Hong Kong stock markets, daily K-line data, and Bank of China exchange rates.

For information about installation, see [Installation Guide](#3). For details about the system architecture, see [Architecture](#2).

## Data Source Selection

The first step in using `easyquotation` is selecting the appropriate data source for your needs.

```python
import easyquotation

# Select a data source
quotation = easyquotation.use('sina')  # Options: 'sina', 'tencent'/'qq', 'jsl', 'hkquote', 'daykline', 'boc'
```

The `use()` function acts as a factory that creates and returns an instance of the appropriate quotation class based on the source name provided.

Sources: [easyquotation/api.py:7-20]()

```mermaid
flowchart TD
    A["Client Code"] -->|"import easyquotation"| B["easyquotation"]
    B -->|"use('sina')"| C["Factory (api.py)"]
    C -->|"Returns Sina instance"| D["Sina Quotation Object"]
    C -->|"Returns Tencent instance"| E["Tencent Quotation Object"]
    C -->|"Returns JSL instance"| F["JSL Quotation Object"]
    C -->|"Returns HKQuote instance"| G["HKQuote Object"]
    C -->|"Returns DayKline instance"| H["DayKline Object"]
    C -->|"Returns Boc instance"| I["Boc Object"]
```

Sources: [easyquotation/api.py:1-20]()

## Retrieving Mainland China Stock Data

### Market Snapshot

To get real-time data for all stocks in the market:

```python
# Get market snapshot with market prefixes (sz/sh/bj)
data = quotation.market_snapshot(prefix=True)
```

The `prefix` parameter determines whether stock codes in the returned data include market prefixes (e.g., 'sh000001' vs '000001').

### Retrieving Data for Specific Stocks

```python
# Single stock
single_stock = quotation.real('162411')

# Multiple stocks
multiple_stocks = quotation.real(['000001', '162411'])

# With market prefixes
prefixed_stocks = quotation.real(['sh000001', 'sz000001'], prefix=True)
```

Sources: [README.md:71-123]()

### Understanding the Returned Data

The data returned by both `market_snapshot()` and `real()` methods is a dictionary with stock codes as keys and detailed stock information as values.

```mermaid
graph TD
    subgraph "Data Structure"
        A["Dictionary<br/>stock_code → stock_details"] --> B["'sh000001': {...}"]
        A --> C["'sz162411': {...}"]
        A --> D["Other stocks..."]
        
        B --> E["Stock Details Dictionary"]
        
        E --> F["name: Stock name (string)"]
        E --> G["now: Current price (float)"]
        E --> H["open: Opening price (float)"]
        E --> I["close: Previous close (float)"]
        E --> J["high: Day high (float)"]
        E --> K["low: Day low (float)"]
        E --> L["buy/bid1: Buy price (float)"]
        E --> M["sell/ask1: Sell price (float)"]
        E --> N["turnover: Volume (integer)"]
        E --> O["volume: Traded value (float)"]
        E --> P["bid/ask levels (multiple)"]
        E --> Q["date: Date (string)"]
        E --> R["time: Time (string)"]
    end
```

Sources: [README.md:80-104]()

## Working with Specialized Data Sources

### JSL (集思录) Data

JSL (集思录) provides specialized financial data including ETFs, bonds, and other financial products.

```python
# Select JSL data source
jsl_quotation = easyquotation.use('jsl')

# Optional: Set cookie for extended access
jsl_quotation.set_cookie('your_jsl_cookie_from_browser')

# Query ETF indices
etf_data = jsl_quotation.etfindex()

# Filter ETF data
filtered_etf = jsl_quotation.etfindex(
    index_id="000016",  # Filter by index ID
    min_volume=100,     # Minimum volume (万元)
    max_discount=-0.5,  # Maximum discount rate (%)
    min_discount=-1.5   # Minimum discount rate (%)
)

# Query QDII funds
qdii_data = jsl_quotation.qdii()

# Query convertible bonds
cb_data = jsl_quotation.cb()
```

Sources: [README.md:197-248]()

### Hong Kong Stock Data

#### Hong Kong Real-time Quotes

```python
# Select HK quote data source
hk_quotation = easyquotation.use('hkquote')

# Get real-time quotes for HK stocks
hk_data = hk_quotation.real(['00001', '00700'])
```

The returned data includes stock code, name, current price, last price, open price, volume, time, high, and low.

Sources: [README.md:156-195]()

#### Hong Kong Daily K-line Data

```python
# Select daily K-line data source
kline_quotation = easyquotation.use('daykline')

# Get daily K-line data for HK stocks
kline_data = kline_quotation.real(['00001', '00700'])
```

The returned data contains an array of daily records with date, open, close, high, low, and volume.

Sources: [README.md:132-154]()

### Bank of China Exchange Rates

```python
# Select BOC data source
boc_quotation = easyquotation.use('boc')

# Get exchange rate data
exchange_rate = boc_quotation.get_exchange_rate('USD')  # For USD exchange rate
```

Sources: [easyquotation/api.py:14-15]()

## Advanced Usage

### Updating Stock Code List

The library maintains an internal list of stock codes. To update this list to the latest version:

```python
easyquotation.update_stock_codes()
```

This function fetches the latest stock codes from the market and updates the internal configuration.

Sources: [README.md:125-129](), [easyquotation/__init__.py:3]()

## Usage Flow Diagram

The following sequence diagram illustrates the typical flow when using the `easyquotation` library:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Factory as "easyquotation.use()"
    participant Quotation as "Quotation Object"
    participant API as "External API"
    
    Client->>Factory: use('sina')
    Factory-->>Client: Return Sina instance
    
    alt Get market snapshot
        Client->>Quotation: market_snapshot(prefix=True)
        Quotation->>API: HTTP Request (parallel)
        API-->>Quotation: JSON/Text Response
        Quotation->>Quotation: Format data
        Quotation-->>Client: Return formatted data
    else Get specific stocks
        Client->>Quotation: real(['000001', '162411'])
        Quotation->>API: HTTP Request
        API-->>Quotation: JSON/Text Response
        Quotation->>Quotation: Format data
        Quotation-->>Client: Return formatted data
    end
```

Sources: [easyquotation/api.py:7-20](), [README.md:71-123]()

## Complete Example

Here's a complete example that demonstrates how to use multiple data sources:

```python
import easyquotation
import time

# Get Sina quotes
sina = easyquotation.use('sina')
print("Getting market snapshot from Sina...")
sina_data = sina.market_snapshot(prefix=True)
print(f"Received data for {len(sina_data)} stocks")

# Get data for specific stocks
print("\nGetting data for specific stocks...")
stock_data = sina.real(['000001', '601398', '601857'])
for code, data in stock_data.items():
    print(f"{code} ({data['name']}): ¥{data['now']}")

# Get Hong Kong quotes
hkquote = easyquotation.use('hkquote')
print("\nGetting Hong Kong stock data...")
hk_data = hkquote.real(['00001', '00700'])
for code, data in hk_data.items():
    print(f"{code} ({data['name']}): ${data['price']}")

# Get ETF data from JSL
jsl = easyquotation.use('jsl')
print("\nGetting ETF data from JSL...")
etf_data = jsl.etfindex(min_volume=100)
for fund_id, data in list(etf_data.items())[:5]:  # Show first 5 items
    print(f"{fund_id} ({data['fund_nm']}): {data['price']} ({data['discount_rt']})")
```

Sources: [README.md:59-248]()

## Data Source Mapping

The following table summarizes the available data sources and their supported features:

| Source Name | Class | Description | Main Methods |
|-------------|-------|-------------|-------------|
| 'sina' | Sina | Sina Finance quotes | market_snapshot(), real() |
| 'tencent', 'qq' | Tencent | Tencent Finance quotes | market_snapshot(), real() |
| 'jsl' | Jsl | 集思录 specialized data | set_cookie(), etfindex(), qdii(), cb() |
| 'hkquote' | HKQuote | Hong Kong stock quotes | real() |
| 'daykline' | DayKline | Daily K-line data | real() |
| 'boc' | Boc | Bank of China exchange rates | get_exchange_rate() |

Sources: [easyquotation/api.py:7-20]()

---

