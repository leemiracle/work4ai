<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · page 7 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [adata/__version__.py](adata/__version__.py)
- [adata/sentiment/__init__.py](adata/sentiment/__init__.py)
- [tests/utils/csv_utils.py](tests/utils/csv_utils.py)

</details>



This document provides a comprehensive reference of all public APIs in the `adata` package. It covers the core APIs, stock data APIs, fund and ETF APIs, bond APIs, and sentiment analysis APIs. For installation and setup instructions, please refer to [Installation and Setup](#1.1).

## Core API

The core API provides fundamental functionality used across all modules, such as version information, proxy configuration, and global settings.

### Version Information

```python
import adata

# Get version information
print(adata.__version__)
```

### Proxy Configuration

```python
import adata

# Configure proxy
adata.proxy(is_proxy=True, ip='127.0.0.1:7890')

# Alternative: configure proxy using URL to proxy service
adata.proxy(is_proxy=True, proxy_url='http://proxy-service.com/get-proxy')
```

Sources: [adata/__version__.py:3-24](), [README.md:112-123]()

## API Structure Overview

Below is a diagram showing the main components of the `adata` API:

```mermaid
graph TD
    subgraph "adata API"
        adata["adata"] --> stock["adata.stock"]
        adata --> fund["adata.fund"]
        adata --> bond["adata.bond"]
        adata --> sentiment["adata.sentiment"]
        adata --> proxy["adata.proxy()"]
        
        stock --> stock_info["stock.info"]
        stock --> stock_market["stock.market"]
        stock --> stock_finance["stock.finance"]
        
        fund --> fund_info["fund.info"]
        fund --> fund_market["fund.market"]
        
        bond --> bond_info["bond.info"]
        bond --> bond_market["bond.market"]
        
        sentiment --> north["sentiment.north"]
        sentiment --> hot["sentiment.hot"]
        sentiment --> mine["sentiment.mine"]
        sentiment --> margin["securities_margin()"]
        sentiment --> lifting["stock_lifting_last_month()"]
    end
```

Sources: [README.md:126-228](), [adata/sentiment/__init__.py:1-24]()

## Data Source Architecture

The following diagram illustrates how data is acquired from various external sources:

```mermaid
flowchart TD
    Client["Client Code"] --> API["adata Public API"]
    API --> Facades["Data Access Facades"]
    
    Facades --> THS["THS Adapter"]
    Facades --> East["Eastmoney Adapter"]
    Facades --> Baidu["Baidu Adapter"]
    Facades --> Sina["Sina Adapter"]
    Facades --> QQ["Tencent Adapter"]
    
    THS --> DataCleaning["Data Cleaning"]
    East --> DataCleaning
    Baidu --> DataCleaning
    Sina --> DataCleaning
    QQ --> DataCleaning
    
    DataCleaning --> DataFrameOut["Standardized\nPandas DataFrame"]
```

Sources: [README.md:231-239]()

## Stock API

The stock API provides access to market data, stock information, and financial data for A-share stocks.

### Stock Information API

#### All Stock Codes

Retrieve all A-share stock codes:

```python
import adata

# Get all stock codes
all_stocks = adata.stock.info.all_code()
```

Returns a DataFrame with columns: `stock_code`, `short_name`, `exchange`

#### Stock Concept Information

```python
import adata

# Get all concept codes (Tonghuashun source)
concepts_ths = adata.stock.info.all_concept_code_ths()

# Get all concept codes (Eastmoney source)
concepts_east = adata.stock.info.all_concept_code_east()

# Get constituent stocks of a concept (Tonghuashun)
constituents_ths = adata.stock.info.concept_constituent_ths(concept_name="人工智能")

# Get concepts a stock belongs to (Tonghuashun)
stock_concepts_ths = adata.stock.info.get_concept_ths(stock_code="000001")

# Get all plates a stock belongs to (industry, region, concept)
stock_plates = adata.stock.info.get_plate_east(stock_code="000001")
```

#### Industry Classification

```python
import adata

# Get Shenwan industry classification
industry_sw = adata.stock.info.get_industry_sw(stock_code="000001")
```

#### Index Information

```python
import adata

# Get all index codes
indices = adata.stock.info.all_index_code()

# Get constituent stocks of an index
index_constituents = adata.stock.info.index_constituent(index_code="000001")
```

#### Trading Calendar

```python
import adata

# Get trading calendar for a specific year
calendar_2023 = adata.stock.info.trade_calendar(year=2023)
```

Sources: [README.md:135-156](), [tests/utils/csv_utils.py:13-17]()

### Stock Market Data API

#### Historical Market Data

```python
import adata

# Get daily K-line data for a stock
daily_data = adata.stock.market.get_market(
    stock_code="000001", 
    k_type=1,  # 1=daily, 2=weekly, 3=monthly
    start_date="2023-01-01"
)

# Get minute-level data for a stock
min_data = adata.stock.market.get_market_min(stock_code="000001")

# Get 5-level order book data
level5_data = adata.stock.market.get_market_five(stock_code="000001")
```

#### Real-time Market Data

```python
import adata

# Get real-time quotes for multiple stocks
current_quotes = adata.stock.market.list_market_current(stock_codes=["000001", "600000"])

# Get tick-by-tick transaction data
tick_data = adata.stock.market.get_market_bar(stock_code="000001")
```

#### Dividend Information

```python
import adata

# Get dividend history for a stock
dividends = adata.stock.market.get_dividend(stock_code="000001")
```

#### Capital Flow

```python
import adata

# Get real-time capital flow for a stock
minute_flow = adata.stock.market.get_capital_flow_min(stock_code="000001")

# Get historical capital flow
historical_flow = adata.stock.market.get_capital_flow(stock_code="000001")

# Get capital flow for all concepts
concept_flow = adata.stock.market.all_capital_flow_east(days=1)  # 1, 5, or 10 days
```

Sources: [README.md:158-180]()

### Stock Financial Data API

```python
import adata

# Get core financial metrics for a stock
financials = adata.stock.finance.get_core_index(stock_code="000001")
```

Sources: [README.md:186-187]()

## Fund and ETF API

The fund and ETF API provides access to fund information and market data.

### Fund Information API

```python
import adata

# Get all exchange-traded ETF information
etfs = adata.fund.info.all_etf_exchange_traded_info()
```

### Fund Market Data API

```python
import adata

# Get historical ETF market data
etf_market = adata.fund.market.get_market_etf(
    stock_code="510300", 
    k_type=1,  # 1=daily, 2=weekly, 3=monthly
    start_date="2023-01-01"
)

# Get intraday minute-level ETF data
etf_min = adata.fund.market.get_market_etf_min(stock_code="510300")

# Get real-time ETF quotes
etf_current = adata.fund.market.get_market_etf_current(stock_code="510300")
```

Sources: [README.md:193-204]()

## Bond API

The bond API provides access to convertible bond information and market data.

### Bond Information API

```python
import adata

# Get all convertible bond codes
convert_bonds = adata.bond.info.all_convert_code()
```

### Bond Market Data API

```python
import adata

# Get real-time market data for convertible bonds
bond_quotes = adata.bond.market.list_market_current()
```

Sources: [README.md:207-211]()

## Sentiment API

The sentiment API provides various market sentiment indicators, including northbound capital flow, stock lifting information, hot rankings, and risk assessment.

### Northbound Flow API

```python
import adata

# Get real-time northbound capital flow
north_current = adata.sentiment.north.north_flow_current()

# Get intraday northbound flow
north_min = adata.sentiment.north.north_flow_min()

# Get historical northbound flow
north_history = adata.sentiment.north.north_flow(start_date="2023-01-01")
```

### Hot Rankings API

```python
import adata

# Get Eastmoney popularity top 100
pop_rank = adata.sentiment.hot.pop_rank_100_east()

# Get Tonghuashun hot stocks top 100
hot_rank = adata.sentiment.hot.hot_rank_100_ths()

# Get Tonghuashun hot concepts top 20
hot_concepts = adata.sentiment.hot.hot_concept_20_ths()

# Get A-shares "Dragon-Tiger" list (unusual trading activity)
dragon_tiger = adata.sentiment.hot.list_a_list_daily()

# Get detailed "Dragon-Tiger" information for a specific stock
dt_details = adata.sentiment.get_a_list_info(stock_code="000001")
```

### Securities Margin API

```python
import adata

# Get market-wide margin trading data
margin_data = adata.sentiment.securities_margin()
```

### Stock Lifting API

```python
import adata

# Get stock lifting information for the last month
lifting_info = adata.sentiment.stock_lifting_last_month()
```

### Risk Assessment API

```python
import adata

# Get "mine clearance" risk assessment data for a stock
risk_data = adata.sentiment.mine.mine_clearance_tdx(stock_code="000001")
```

Sources: [README.md:214-228](), [adata/sentiment/__init__.py:1-24](), [HISTORY.md:12-16]()

## Multi-Source Data Access Pattern

The `adata` package uses a multi-source data access pattern to ensure high availability and reliability. The following diagram illustrates this pattern:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant API as "adata API"
    participant Primary as "Primary Source"
    participant Secondary as "Secondary Source"
    
    Client->>API: Request data
    API->>Primary: Try primary source
    alt Primary source successful
        Primary-->>API: Return data
        API-->>Client: Return standardized data
    else Primary source fails
        API->>Secondary: Try secondary source
        Secondary-->>API: Return data
        API-->>Client: Return standardized data
    end
```

This pattern is used throughout the package to ensure data availability even when some sources are unavailable.

Sources: [README.md:12-18]()

## Data Return Format

All APIs in the `adata` package return data as pandas DataFrames with standardized column names. The specific columns returned depend on the type of data being requested, but generally include:

### Stock Market Data Columns

- `trade_time`: Trading timestamp
- `open`, `high`, `low`, `close`: OHLC prices
- `volume`, `amount`: Trading volume and amount
- `change`, `percent`: Price change and percentage
- `turnover`: Turnover rate
- `stock_code`: Stock code
- `trade_date`: Trading date (date part of trade_time)

### Concept and Index Market Data Columns

Similar to stock market data, with additional columns specific to concepts or indices.

### Information Data Columns

- `stock_code`: Stock code
- `short_name`: Stock short name
- `exchange`: Exchange code (SH or SZ)
- Additional metadata specific to the type of information

Sources: [README.md:50-99]()