<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · page 5 Sentiment Analysis · fetched 2026-11-12 -->

# Sentiment Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/sentiment/__init__.py](adata/sentiment/__init__.py)
- [adata/sentiment/alist.py](adata/sentiment/alist.py)
- [adata/sentiment/hot.py](adata/sentiment/hot.py)
- [adata/sentiment/north_flow.py](adata/sentiment/north_flow.py)
- [adata/sentiment/securities_margin.py](adata/sentiment/securities_margin.py)
- [adata/sentiment/stock_lifting.py](adata/sentiment/stock_lifting.py)
- [pylintrc](pylintrc)

</details>



## Overview

The Sentiment Analysis module provides tools to analyze market sentiment through various financial indicators. This module enables users to gather and analyze data that helps gauge market psychology, investor behavior, and capital movement patterns in the Chinese financial markets.

The module covers five primary types of sentiment data:

- Northbound Flow (北向资金) - Capital flowing from Hong Kong into mainland China's stock markets
- Hot Rankings (热榜) - Trending stocks and market sectors
- Stock Lifting (股票解禁) - End of lock-up periods for restricted shares
- Securities Margin (融资融券) - Margin trading data
- A-List (龙虎榜) - Stocks with unusual trading activity

For information about general market data, see [Stock Data](#2).

Sources: [adata/sentiment/__init__.py:1-25]()

## Module Architecture

The Sentiment Analysis module follows a composite design pattern:

```mermaid
classDiagram
    class Sentiment {
        +north: NorthFlow
        +hot: Hot
        +mine: MineClearance
        +stock_lifting_last_month()
        +securities_margin()
    }
    
    class StockLifting {
        +stock_lifting_last_month()
    }
    
    class SecuritiesMargin {
        +securities_margin()
    }
    
    class NorthFlow {
        +north_flow()
        +north_flow_min()
        +north_flow_current()
    }
    
    class Hot {
        +pop_rank_100_east()
        +hot_rank_100_ths()
        +hot_concept_20_ths()
    }
    
    class MineClearance {
        // Risk assessment methods
    }
    
    class AList {
        +list_a_list_daily()
        +get_a_list_info()
    }
    
    Sentiment --|> StockLifting : inherits
    Sentiment --|> SecuritiesMargin : inherits
    Sentiment *-- NorthFlow : composes
    Sentiment *-- Hot : composes
    Sentiment *-- MineClearance : composes
    Hot --|> AList : inherits
```

The main `Sentiment` class inherits from `StockLifting` and `SecuritiesMargin` to directly expose their methods, while composing other specialized classes as properties.

Sources: [adata/sentiment/__init__.py:15-24]()

## Data Flow Architecture

The module implements multi-source data retrieval with fallback mechanisms to ensure reliability:

```mermaid
flowchart TD
    Client["Client Code"] --> Sentiment["sentiment Instance"]
    
    Sentiment --> NorthFlow["north (NorthFlow)"]
    Sentiment --> Hot["hot (Hot Rankings)"]
    Sentiment --> StockLift["stock_lifting_last_month()"]
    Sentiment --> SecMargin["securities_margin()"]
    
    NorthFlow --> NF_East["__north_flow_east()"]
    NorthFlow -.-> NF_THS["__north_flow_min_ths()"]
    
    Hot --> HR_East["pop_rank_100_east()"]
    Hot --> HR_THS["hot_rank_100_ths()"]
    Hot --> HC_THS["hot_concept_20_ths()"]
    
    StockLift --> SL_THS["THS API"]
    
    SecMargin --> SM_East["__securities_margin_east()"]
    
    NF_East --> EMoney1["Eastmoney API"]
    NF_THS --> THS1["THS API"]
    HR_East --> EMoney2["Eastmoney API"]
    HR_THS --> THS2["THS API"]
    SL_THS --> THS3["THS API"]
    SM_East --> EMoney3["Eastmoney API"]
    
    subgraph "Data Providers"
        EMoney1
        EMoney2
        EMoney3
        THS1
        THS2
        THS3
    end
```

The dashed line indicates a fallback pathway used when the primary data source fails.

Sources: [adata/sentiment/__init__.py:17-21](), [adata/sentiment/north_flow.py:131-147]()

## Northbound Flow Analysis

Northbound Flow (北向资金) tracks capital flowing from Hong Kong into mainland China's stock markets through the Stock Connect programs. This serves as a key indicator of foreign investor sentiment toward Chinese equities.

### Available Functions

| Function | Description | Return Columns |
|----------|-------------|----------------|
| `north_flow(start_date=None)` | Historical data from start_date to present | trade_date, net_hgt, buy_hgt, sell_hgt, net_sgt, buy_sgt, sell_sgt, net_tgt, buy_tgt, sell_tgt |
| `north_flow_min()` | Minute-level data for current trading day | trade_time, net_hgt, net_sgt, net_tgt |
| `north_flow_current()` | Latest northbound flow data | trade_time, net_hgt, net_sgt, net_tgt |

The column prefixes have the following meanings:
- `hgt`: Shanghai-Hong Kong Stock Connect
- `sgt`: Shenzhen-Hong Kong Stock Connect
- `tgt`: Total for both connects

### Example Usage

```python
from adata.sentiment import sentiment

# Get historical northbound flow since Jan 1, 2023
north_flow_history = sentiment.north.north_flow(start_date="2023-01-01")

# Get intraday minute-level northbound flow
north_flow_intraday = sentiment.north.north_flow_min()

# Get most recent northbound flow data point
current_flow = sentiment.north.north_flow_current()
```

Sources: [adata/sentiment/north_flow.py:29-225]()

## Hot Rankings

Hot Rankings provide information about the most popular or trending stocks and market sectors, offering insights into market interest and emerging themes.

### Available Functions

| Function | Description | Key Return Columns |
|----------|-------------|----------------|
| `pop_rank_100_east()` | Top 100 popular stocks from Eastmoney | rank, stock_code, short_name, price, change, change_pct |
| `hot_rank_100_ths()` | Top 100 hot stocks from Tonghuashun | rank, stock_code, short_name, change_pct, hot_value, concept_tag |
| `hot_concept_20_ths(plate_type=1)` | Top 20 hot concepts (plate_type=1) or industries (plate_type=2) | rank, concept_code, concept_name, change_pct, hot_value |

### Example Usage

```python
from adata.sentiment import sentiment

# Get top 100 popular stocks from Eastmoney
popular_stocks = sentiment.hot.pop_rank_100_east()

# Get top 100 hot stocks from THS with concept tags
hot_stocks = sentiment.hot.hot_rank_100_ths()

# Get top 20 hot industry sectors
hot_industries = sentiment.hot.hot_concept_20_ths(plate_type=2)
```

Sources: [adata/sentiment/hot.py:19-124]()

## Stock Lifting

Stock Lifting (股票解禁) refers to the end of lock-up periods for restricted shares, which can increase the supply of tradable shares and potentially impact stock prices.

### Available Functions

| Function | Description | Return Columns |
|----------|-------------|----------------|
| `stock_lifting_last_month()` | List of stock liftings in the last month | stock_code, short_name, lift_date, volume, amount, ratio, price |

The return data includes:
- `volume`: Number of shares being lifted (in shares)
- `amount`: Value of shares being lifted (in yuan)
- `ratio`: Percentage of total outstanding shares

### Example Usage

```python
from adata.sentiment import sentiment

# Get recent stock lifting events
recent_liftings = sentiment.stock_lifting_last_month()
```

Sources: [adata/sentiment/stock_lifting.py:23-99]()

## Securities Margin

Securities Margin (融资融券) data reflects margin trading activity in the market, providing insights into investor leverage and risk appetite.

### Available Functions

| Function | Description | Return Columns |
|----------|-------------|----------------|
| `securities_margin(start_date=None)` | Historical margin trading data from start_date | trade_date, rzye, rqye, rzrqye, rzrqyecz |

The column meanings are:
- `rzye`: Financing balance (in yuan)
- `rqye`: Securities lending balance (in yuan)
- `rzrqye`: Total margin balance (in yuan)
- `rzrqyecz`: Difference between financing and securities lending balances

### Example Usage

```python
from adata.sentiment import sentiment

# Get margin trading data since Jan 1, 2022
margin_data = sentiment.securities_margin(start_date="2022-01-01")
```

Sources: [adata/sentiment/securities_margin.py:24-94]()

## A-List (Dragon & Tiger List)

The A-List (龙虎榜) tracks stocks with unusual trading activity, providing insights into institutional trading patterns and market anomalies.

### Available Functions

| Function | Description | Key Return Columns |
|----------|-------------|----------------|
| `list_a_list_daily(report_date=None)` | Daily A-List for specified date | trade_date, stock_code, short_name, close, a_net_amount, a_buy_amount, a_sell_amount, reason |
| `get_a_list_info(stock_code, report_date=None)` | Detailed information for a specific stock | trade_date, stock_code, operate_code, operate_name, a_buy_amount, a_sell_amount, a_net_amount, reason |

### Example Usage

```python
from adata.sentiment import sentiment

# Get the A-List for July 4, 2024
a_list = sentiment.hot.list_a_list_daily(report_date="2024-07-04")

# Get detailed information for a specific stock on the A-List
stock_details = sentiment.hot.get_a_list_info(stock_code="600297", report_date="2024-07-12")
```

Sources: [adata/sentiment/alist.py:20-129]()

## Technical Implementation Details

### Multi-Source Data Strategy

The module implements a failover mechanism to improve data availability. For example, in `north_flow_min()`:

```python
def north_flow_min(self):
    """
    获取北向的分时数据，最新交易日的
    https://data.hexin.cn/market/hsgtApi/method/dayChart/
    """
    res = self.__north_flow_min_east()
    # res = pd.DataFrame()
    if res.empty:
        res = self.__north_flow_min_ths()
    return res
```

This attempts to retrieve data from Eastmoney first, falling back to THS if necessary.

Sources: [adata/sentiment/north_flow.py:131-140]()

### Data Transformation

The module standardizes data from different sources to provide consistent outputs:

1. Date formatting: Converting various date formats to 'YYYY-MM-DD'
2. Unit conversion: Converting financial amounts to standard units (yuan)
3. Data cleaning: Handling null values and formatting issues
4. Column standardization: Mapping source-specific column names to standardized names

Sources: [adata/sentiment/north_flow.py:107-119](), [adata/sentiment/stock_lifting.py:89-98]()

## Related Pages

- For more details on Northbound Flow analysis, see [Northbound Flow](#5.1)
- For more details on Hot Rankings, see [Hot Rankings](#5.2)
- For more details on Risk Assessment, see [Risk Assessment and Stock Lifting](#5.3)
- For information about the data source integration, see [Data Source Integration](#6.1)

---

