<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · extra page Individual Stock Market Data · fetched 2026-11-12 -->

# Individual Stock Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/__init__.py](adata/stock/__init__.py)
- [adata/stock/finance/__init__.py](adata/stock/finance/__init__.py)
- [adata/stock/finance/balance.py](adata/stock/finance/balance.py)
- [adata/stock/finance/cash_flow.py](adata/stock/finance/cash_flow.py)
- [adata/stock/finance/profit.py](adata/stock/finance/profit.py)
- [adata/stock/market/stock_market/stock_market.py](adata/stock/market/stock_market/stock_market.py)
- [adata/stock/market/stock_market/stock_market_baidu.py](adata/stock/market/stock_market/stock_market_baidu.py)
- [adata/stock/market/stock_market/stock_market_qq.py](adata/stock/market/stock_market/stock_market_qq.py)
- [tests/adata_test/stock/finance_test.py](tests/adata_test/stock/finance_test.py)
- [tests/adata_test/stock/makert_test.py](tests/adata_test/stock/makert_test.py)

</details>



## Introduction

This document details the functionality for retrieving market data for individual stocks within the `adata` package. The system provides comprehensive access to various types of stock market data including historical daily/weekly/monthly prices, intraday minute-level data, real-time quotes, order book data, and time & sales information. For information about market indices, see [Market Indices](#2.1.2), and for capital flow data, see [Capital Flow](#2.1.3).

Sources: [adata/stock/market/stock_market/stock_market.py:3-10]()

## Architecture Overview

The Individual Stock Market Data system employs a facade design pattern with multi-source fallback capabilities. The system aggregates data from multiple Chinese financial data providers and presents a unified interface to clients.

```mermaid
classDiagram
    class StockMarket {
        -east_market: StockMarketEast
        -baidu_market: StockMarketBaiDu
        -qq_market: StockMarketQQ
        -sina_market: StockMarketSina
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketTemplate {
        <<abstract>>
        +_MARKET_COLUMNS
        +_MARKET_MIN_COLUMNS
        +_MARKET_CURRENT_COLUMNS
        +_MARKET_FIVE_COLUMNS
        +_MARKET_BAR_COLUMNS
    }
    
    class StockMarketEast {
        +get_market()
        +get_market_min()
    }
    
    class StockMarketBaiDu {
        +get_market()
        +get_market_min()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketQQ {
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketSina {
        +list_market_current()
    }
    
    StockMarketTemplate <|-- StockMarketEast
    StockMarketTemplate <|-- StockMarketBaiDu
    StockMarketTemplate <|-- StockMarketQQ
    StockMarketTemplate <|-- StockMarketSina
    
    StockMarket o-- StockMarketEast
    StockMarket o-- StockMarketBaiDu
    StockMarket o-- StockMarketQQ
    StockMarket o-- StockMarketSina
```

Sources: [adata/stock/market/stock_market/stock_market.py:18-29](), [adata/stock/market/stock_market/stock_market_baidu.py:21-27](), [adata/stock/market/stock_market/stock_market_qq.py:18-24]()

## Data Source Fallback Mechanism

The system implements a fallback mechanism to ensure data availability. When the primary data source fails to return valid data, the system automatically tries alternative sources.

```mermaid
sequenceDiagram
    participant Client
    participant StockMarket as StockMarket Facade
    participant EastMoney as EastMoney API
    participant Baidu as Baidu Finance API
    participant QQ as Tencent/QQ API
    participant Sina as Sina Finance API
    
    Client->>StockMarket: get_market_min(stock_code)
    StockMarket->>EastMoney: get_market_min(stock_code)
    alt EastMoney returns data
        EastMoney-->>StockMarket: Return minute data
    else EastMoney fails or returns empty
        StockMarket->>Baidu: get_market_min(stock_code)
        Baidu-->>StockMarket: Return minute data
    end
    StockMarket-->>Client: Return dataframe
    
    Client->>StockMarket: list_market_current(code_list)
    StockMarket->>Sina: list_market_current(code_list)
    alt Sina returns data
        Sina-->>StockMarket: Return current prices
    else Sina fails or returns empty
        StockMarket->>QQ: list_market_current(code_list)
        QQ-->>StockMarket: Return current prices
    end
    StockMarket-->>Client: Return dataframe
```

Sources: [adata/stock/market/stock_market/stock_market.py:45-54](), [adata/stock/market/stock_market/stock_market.py:71-76]()

## API Reference

### Historical Market Data

#### `get_market()`

Retrieves historical price data for a single stock with various timeframes (daily, weekly, monthly) and adjustment options.

```python
def get_market(stock_code: str = '000001', start_date='1990-01-01', end_date=None, k_type=1, adjust_type: int = 1):
    """
    Retrieves historical price data for a single stock
    """
```

Parameters:
- `stock_code`: String - 6-digit stock code (e.g., '000001')
- `start_date`: String - Start date in 'YYYY-MM-DD' format (default: '1990-01-01')
- `end_date`: String - End date in 'YYYY-MM-DD' format (default: current date)
- `k_type`: Integer - K-line type:
  - 1: Daily (default)
  - 2: Weekly
  - 3: Monthly
  - 4: Quarterly
  - 5: 5-minute
  - 15: 15-minute
  - 30: 30-minute
  - 60: 60-minute
- `adjust_type`: Integer - Price adjustment type:
  - 0: No adjustment
  - 1: Forward adjustment (default)
  - 2: Backward adjustment

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `trade_date`: Trading date (YYYY-MM-DD)
- `trade_time`: Trading timestamp (YYYY-MM-DD HH:MM:SS)
- `open`: Opening price
- `close`: Closing price
- `high`: Highest price
- `low`: Lowest price
- `volume`: Trading volume (shares)
- `amount`: Trading amount (yuan)
- `change`: Price change
- `change_pct`: Percentage price change
- `turnover_ratio`: Turnover ratio
- `pre_close`: Previous closing price

Sources: [adata/stock/market/stock_market/stock_market.py:30-43](), [adata/stock/market/stock_market/stock_market_baidu.py:30-96]()

### Intraday Data

#### `get_market_min()`

Retrieves minute-level intraday data for the current trading day.

```python
def get_market_min(stock_code: str = '000001'):
    """
    Retrieves minute-level intraday data for the current trading day
    """
```

Parameters:
- `stock_code`: String - 6-digit stock code (e.g., '000001')

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `trade_date`: Trading date (YYYY-MM-DD)
- `trade_time`: Trading timestamp (YYYY-MM-DD HH:MM:SS)
- `price`: Price at this minute
- `avg_price`: Average price of this minute
- `volume`: Trading volume (shares) in this minute
- `amount`: Trading amount (yuan) in this minute
- `change`: Price change from previous close
- `change_pct`: Percentage price change from previous close

Sources: [adata/stock/market/stock_market/stock_market.py:45-54](), [adata/stock/market/stock_market/stock_market_baidu.py:99-147]()

#### `get_market_bar()`

Retrieves time and sales data (individual transactions) for the current trading day.

```python
def get_market_bar(stock_code: str = '000001'):
    """
    Retrieves time and sales data for the current trading day
    """
```

Parameters:
- `stock_code`: String - 6-digit stock code (e.g., '000001')

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `trade_time`: Transaction timestamp (YYYY-MM-DD HH:MM:SS)
- `price`: Transaction price
- `volume`: Transaction volume (shares)
- `type`: Transaction type
- `bs_type`: Buy/Sell flag

Sources: [adata/stock/market/stock_market/stock_market.py:90-99](), [adata/stock/market/stock_market/stock_market_baidu.py:189-224](), [adata/stock/market/stock_market/stock_market_qq.py:136-173]()

### Real-time Data

#### `list_market_current()`

Retrieves current market data for multiple stocks simultaneously.

```python
def list_market_current(code_list=None):
    """
    Retrieves current market data for multiple stocks
    """
```

Parameters:
- `code_list`: List - List of stock codes (e.g., ['000001', '600001'])

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `short_name`: Stock short name
- `price`: Current price
- `change`: Absolute price change from previous close
- `change_pct`: Percentage price change from previous close
- `volume`: Trading volume (shares)
- `amount`: Trading amount (yuan)

Sources: [adata/stock/market/stock_market/stock_market.py:56-76](), [adata/stock/market/stock_market/stock_market_qq.py:27-68]()

#### `get_market_five()`

Retrieves 5-level order book data (bid/ask) for a stock.

```python
def get_market_five(stock_code: str = '000001'):
    """
    Retrieves 5-level order book data for a stock
    """
```

Parameters:
- `stock_code`: String - 6-digit stock code (e.g., '000001')

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `short_name`: Stock short name
- `s1`-`s5`: Ask prices (levels 1-5)
- `sv1`-`sv5`: Ask volumes (levels 1-5)
- `b1`-`b5`: Bid prices (levels 1-5)
- `bv1`-`bv5`: Bid volumes (levels 1-5)

Sources: [adata/stock/market/stock_market/stock_market.py:78-88](), [adata/stock/market/stock_market/stock_market_baidu.py:150-186](), [adata/stock/market/stock_market/stock_market_qq.py:71-133]()

## Data Source Comparison

Each data source has different strengths and is used for specific types of data:

| Data Type | Primary Source | Fallback Source | Notes |
|-----------|---------------|-----------------|-------|
| Historical K-line | EastMoney | - | Used for daily/weekly/monthly data |
| Intraday Minute | EastMoney | Baidu Finance | Provides minute-by-minute data for current day |
| Current Prices | Sina Finance | Tencent (QQ) | Can retrieve data for multiple stocks at once |
| Order Book (L5) | Tencent (QQ) | Baidu Finance | Baidu provides more precise volume data (to share level) |
| Time & Sales | Baidu Finance | Tencent (QQ) | Individual transaction details |

Sources: [adata/stock/market/stock_market/stock_market.py:41-99]()

## Usage Examples

Here are some examples of how to use the Individual Stock Market Data API:

```python
import adata

# Get historical daily K-line data
df_history = adata.stock.market.get_market(
    stock_code='000001',    # Ping An Bank
    start_date='2023-01-01',
    k_type=1                # Daily K-line
)

# Get intraday minute data for current trading day
df_min = adata.stock.market.get_market_min(stock_code='000001')

# Get real-time quotes for multiple stocks
df_current = adata.stock.market.list_market_current(
    code_list=['000001', '600001', '000795', '872925']
)

# Get order book data (bid/ask levels)
df_five = adata.stock.market.get_market_five(stock_code='000001')

# Get time & sales data (individual transactions)
df_bar = adata.stock.market.get_market_bar(stock_code='000001')
```

Sources: [tests/adata_test/stock/makert_test.py:28-74]()

## Implementation Details

The individual stock market data functionality uses the Template Method design pattern combined with the Facade pattern. The `StockMarket` class acts as a facade, delegating to specialized data source implementations while providing a unified interface.

Each data source implementation (EastMoney, Baidu, Tencent, Sina) inherits from the `StockMarketTemplate` abstract class, which defines standard column structures and interfaces. The concrete implementations handle the specific logic for interacting with each data source's API.

The system includes error handling and retry mechanisms to ensure reliability, and normalizes data into consistent formats regardless of the source.

Sources: [adata/stock/market/stock_market/stock_market.py:18-99](), [adata/stock/market/stock_market/stock_market_baidu.py:21-224](), [adata/stock/market/stock_market/stock_market_qq.py:18-173]()

---

