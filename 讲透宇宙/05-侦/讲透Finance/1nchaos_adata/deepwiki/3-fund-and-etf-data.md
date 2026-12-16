<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · page 3 Fund and ETF Data · fetched 2026-11-12 -->

# Fund and ETF Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/exception/exception_msg.py](adata/common/exception/exception_msg.py)
- [adata/common/js/hexin.js](adata/common/js/hexin.js)
- [adata/fund/__init__.py](adata/fund/__init__.py)
- [adata/fund/cache/__init__.py](adata/fund/cache/__init__.py)
- [adata/fund/info/fund_info.py](adata/fund/info/fund_info.py)
- [adata/fund/market/__init__.py](adata/fund/market/__init__.py)
- [adata/fund/market/etf_market_template.py](adata/fund/market/etf_market_template.py)
- [adata/fund/market/etf_market_ths.py](adata/fund/market/etf_market_ths.py)
- [adata/stock/cache/calendar/2024.csv](adata/stock/cache/calendar/2024.csv)
- [tests/adata_test/fund/fund_test.py](tests/adata_test/fund/fund_test.py)
- [tests/adata_test/sentiment/sentiment_north_test.py](tests/adata_test/sentiment/sentiment_north_test.py)

</details>



The Fund and ETF Data module in the `adata` package provides comprehensive access to exchange-traded fund (ETF) information and market data from Chinese financial markets. This module enables users to retrieve both static fund information (such as fund codes and names) and dynamic market data (historical prices, intraday data, and real-time quotes).

## Module Structure and Architecture

The Fund and ETF Data functionality is organized into two main components:

```mermaid
graph TD
    Client["Client Code"] --> FundModule["adata.fund"]
    
    subgraph "Fund Module Components"
        FundModule --> InfoModule["adata.fund.info"]
        InfoModule --> InfoAPI["all_etf_exchange_traded_info()"]
        
        FundModule --> MarketModule["adata.fund.market"]
        MarketModule --> HistoricalAPI["get_market_etf()"]
        MarketModule --> MinuteAPI["get_market_etf_min()"]
        MarketModule --> CurrentAPI["get_market_etf_current()"]
    end
    
    subgraph "Internal Implementation"
        InfoAPI --> FundInfoClass["FundInfo Class"]
        HistoricalAPI --> ETFMarketClass["ETFMarket Class"]
        MinuteAPI --> ETFMarketClass
        CurrentAPI --> ETFMarketClass
        
        FundInfoClass --> EastmoneyImpl["Eastmoney Implementation"]
        FundInfoClass --> THSInfoImpl["Tonghuashun Implementation"]
        
        ETFMarketClass --> THSMarketImpl["ETFMarketThs Class"]
    end
    
    subgraph "Data Sources"
        EastmoneyImpl --> EastmoneyAPI["Eastmoney API"]
        THSInfoImpl --> THSAPI["Tonghuashun API"]
        THSMarketImpl --> THSAPI
    end
```

The module leverages multiple data sources for redundancy and reliability:
- Eastmoney (东方财富): Primary source for ETF information
- Tonghuashun (同花顺): Used for both ETF information and market data

Sources: [adata/fund/__init__.py:8-20](), [adata/fund/market/__init__.py:1-25]()

## Fund Information (adata.fund.info)

The Fund Information component provides access to static information about exchange-traded funds.

### API Reference

```python
adata.fund.info.all_etf_exchange_traded_info(wait_time=None)
```

**Parameters:**
- `wait_time`: Optional wait time between API requests (to avoid rate limiting)

**Returns:**
- DataFrame with ETF information containing:
  - `fund_code`: ETF code
  - `short_name`: ETF short name
  - `net_value`: Latest net value

### Implementation Details

The fund information component is implemented in the `FundInfo` class, which provides methods to retrieve ETF information from multiple sources:

```mermaid
classDiagram
    class FundInfo {
        +__ETF_INFO_COLUMNS
        +all_etf_exchange_traded_info(wait_time)
        -__all_etf_exchange_traded_info_ths(wait_time)
        -__all_etf_exchange_traded_info_east(wait_time)
    }
    
    FundInfo --> "EastmoneyAPI" : "Primary Data Source"
    FundInfo --> "TonghuashunAPI" : "Fallback Data Source"
```

The implementation primarily uses Eastmoney as the data source, with Tonghuashun available as a fallback option. The East implementation handles pagination to retrieve the complete list of available ETFs.

Sources: [adata/fund/info/fund_info.py:21-113]()

## ETF Market Data (adata.fund.market)

The ETF Market Data component provides access to dynamic market data for ETFs, including historical prices, intraday data, and real-time quotes.

### API Reference

#### Historical K-line Data

```python
adata.fund.market.get_market_etf(fund_code='512880', k_type=1, start_date='', end_date='')
```

**Parameters:**
- `fund_code`: ETF code (default: '512880' - 证券ETF)
- `k_type`: K-line type (1: daily, 2: weekly, 3: monthly)
- `start_date`: Start date (format: 'YYYY-MM-DD')
- `end_date`: End date (format: 'YYYY-MM-DD')

**Returns:**
- DataFrame with historical K-line data

#### Intraday Minute-level Data

```python
adata.fund.market.get_market_etf_min(fund_code='512880')
```

**Parameters:**
- `fund_code`: ETF code (default: '512880')

**Returns:**
- DataFrame with minute-level data for the current trading day

#### Current Market Data

```python
adata.fund.market.get_market_etf_current(fund_code='512880', k_type=1)
```

**Parameters:**
- `fund_code`: ETF code (default: '512880')
- `k_type`: K-line type (1: daily, 2: weekly, 3: monthly)

**Returns:**
- DataFrame with current market data

### Data Templates and Structures

The ETF market data module uses standardized template structures for different types of data:

```mermaid
classDiagram
    class ETFMarketTemplate {
        +_MARKET_COLUMNS
        +_MARKET_ETF_MIN_COLUMNS
        +_MARKET_ETF_CURRENT_COLUMNS
    }
    
    class ETFMarketThs {
        +get_market_etf_ths(fund_code, k_type, start_date, end_date)
        +get_market_etf_min_ths(fund_code)
        +get_market_etf_current_ths(fund_code, k_type)
    }
    
    ETFMarketTemplate <|-- ETFMarketThs
```

#### Historical K-line Data Columns (`_MARKET_COLUMNS`)

```
['fund_code', 'trade_time', 'trade_date', 'open', 'high', 'low', 'close', 'volume', 'amount', 'change', 'change_pct']
```

#### Minute-level Data Columns (`_MARKET_ETF_MIN_COLUMNS`)

```
['fund_code', 'trade_time', 'trade_date', 'price', 'avg_price', 'volume', 'amount', 'change', 'change_pct']
```

#### Current Market Data Columns (`_MARKET_ETF_CURRENT_COLUMNS`)

```
['fund_code', 'trade_time', 'trade_date', 'open', 'high', 'low', 'price', 'volume', 'amount', 'change', 'change_pct']
```

Sources: [adata/fund/market/etf_market_template.py:1-16](), [adata/fund/market/etf_market_ths.py:19-150]()

### Implementation Process

The ETF market data functionality is implemented using the Tonghuashun (同花顺) data source:

```mermaid
sequenceDiagram
    participant Client
    participant ETFMarket as "adata.fund.market"
    participant ETFMarketThs
    participant THS as "Tonghuashun API"
    
    Client->>ETFMarket: get_market_etf()
    ETFMarket->>ETFMarketThs: get_market_etf_ths()
    
    ETFMarketThs->>ETFMarketThs: Parameter Validation
    ETFMarketThs->>THS: HTTP Request
    
    THS-->>ETFMarketThs: Raw JSON Data
    
    ETFMarketThs->>ETFMarketThs: Parse JSON
    ETFMarketThs->>ETFMarketThs: Extract Data Points
    ETFMarketThs->>ETFMarketThs: Create DataFrame
    ETFMarketThs->>ETFMarketThs: Format Date/Time
    ETFMarketThs->>ETFMarketThs: Calculate Derived Metrics
    ETFMarketThs->>ETFMarketThs: Clean Data (Replace NaN)
    ETFMarketThs->>ETFMarketThs: Filter by Date Range
    
    ETFMarketThs-->>ETFMarket: Formatted DataFrame
    ETFMarket-->>Client: Final DataFrame
```

The implementation includes extensive data processing steps:
- JSON parsing and data extraction
- Date and time formatting
- Type conversion for numeric fields
- Calculation of derived metrics (change, change_pct)
- Data cleaning (replacing NaN values, etc.)
- Date range filtering

Sources: [adata/fund/market/etf_market_ths.py:24-71](), [adata/fund/market/etf_market_ths.py:73-110](), [adata/fund/market/etf_market_ths.py:112-150]()

## Error Handling

The module includes robust error handling, particularly for Tonghuashun API restrictions:

```python
if THS_IP_LIMIT_RES in text:
    return Exception(THS_IP_LIMIT_MSG)
```

Common errors include:
- IP rate limiting from data sources
- Server unavailability
- Invalid fund codes

Sources: [adata/fund/market/etf_market_ths.py:43-44](), [adata/common/exception/exception_msg.py:9-12]()

## Data Models

The following table summarizes the key data models used in the Fund and ETF Data module:

| Data Type | Key Columns | Description |
|-----------|-------------|-------------|
| ETF Information | `fund_code`, `short_name`, `net_value` | Static information about ETFs |
| Historical K-line | `fund_code`, `trade_date`, `open`, `high`, `low`, `close`, `volume`, `amount`, `change`, `change_pct` | Daily/weekly/monthly OHLC price data |
| Minute-level | `fund_code`, `trade_time`, `trade_date`, `price`, `avg_price`, `volume`, `amount`, `change`, `change_pct` | Intraday minute-by-minute price data |
| Current Data | `fund_code`, `trade_time`, `trade_date`, `open`, `high`, `low`, `price`, `volume`, `amount`, `change`, `change_pct` | Real-time current market data |

## Usage Examples

### Retrieving ETF Information

```python
import adata

# Get all ETF information
etf_info = adata.fund.info.all_etf_exchange_traded_info()
print(etf_info)
```

### Retrieving ETF Market Data

```python
import adata

# Get historical K-line data for an ETF
market_data = adata.fund.market.get_market_etf(
    fund_code='512880',  # 证券ETF
    start_date='2023-01-01'
)
print(market_data)

# Get minute-level data for an ETF
minute_data = adata.fund.market.get_market_etf_min(fund_code='512880')
print(minute_data)

# Get current market data for an ETF
current_data = adata.fund.market.get_market_etf_current(fund_code='512880')
print(current_data)
```

Sources: [tests/adata_test/fund/fund_test.py:22-44]()

---

