<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · extra page Market Indices · fetched 2026-11-12 -->

# Market Indices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/info/concept/__init__.py](adata/stock/info/concept/__init__.py)
- [adata/stock/info/stock_index.py](adata/stock/info/stock_index.py)
- [adata/stock/market/concepth_market/__init__.py](adata/stock/market/concepth_market/__init__.py)
- [adata/stock/market/concepth_market/concept_market_east.py](adata/stock/market/concepth_market/concept_market_east.py)
- [adata/stock/market/concepth_market/concept_market_template.py](adata/stock/market/concepth_market/concept_market_template.py)
- [adata/stock/market/concepth_market/concept_market_ths.py](adata/stock/market/concepth_market/concept_market_ths.py)
- [adata/stock/market/index_market/market_index.py](adata/stock/market/index_market/market_index.py)
- [adata/stock/market/index_market/market_index_baidu.py](adata/stock/market/index_market/market_index_baidu.py)
- [adata/stock/market/index_market/market_index_east.py](adata/stock/market/index_market/market_index_east.py)
- [adata/stock/market/index_market/market_index_template.py](adata/stock/market/index_market/market_index_template.py)
- [adata/stock/market/index_market/market_index_ths.py](adata/stock/market/index_market/market_index_ths.py)
- [adata/stock/market/stock_market/stock_market_east.py](adata/stock/market/stock_market/stock_market_east.py)
- [tests/other/cid_test.py](tests/other/cid_test.py)

</details>



This page documents the Market Indices component of the `adata` package, which provides functionality for retrieving and analyzing market index data from various Chinese financial data sources. Market indices (such as the Shanghai Composite Index or the Shenzhen Component Index) are statistical measures that represent the value of a specific section of the stock market.

For information about individual stock market data, see [Individual Stock Market Data](#2.1.1). For capital flow data, see [Capital Flow](#2.1.3).

## Architecture Overview

The Market Indices module follows the Template Method design pattern and uses a multi-source fallback mechanism to ensure data availability and reliability.

### Class Structure

```mermaid
classDiagram
    class StockMarketIndexTemplate {
        <<abstract>>
        +_MARKET_INDEX_COLUMNS
        +_MARKET_INDEX_MIN_COLUMNS
        +_MARKET_INDEX_CURRENT_COLUMNS
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }

    class StockMarketIndexEast {
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }

    class StockMarketIndexThs {
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }

    class StockMarketIndexBaidu {
        +get_market_index()
    }

    class StockMarketIndex {
        -ths_index
        -east_index
        -baidu_index
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }

    StockMarketIndexTemplate <|-- StockMarketIndexEast
    StockMarketIndexTemplate <|-- StockMarketIndexThs
    StockMarketIndexTemplate <|-- StockMarketIndexBaidu
    
    StockMarketIndex o-- StockMarketIndexEast
    StockMarketIndex o-- StockMarketIndexThs
    StockMarketIndex o-- StockMarketIndexBaidu
```

Sources: [adata/stock/market/index_market/market_index_template.py](), [adata/stock/market/index_market/market_index.py](), [adata/stock/market/index_market/market_index_east.py](), [adata/stock/market/index_market/market_index_ths.py](), [adata/stock/market/index_market/market_index_baidu.py]()

### Data Flow

```mermaid
flowchart TD
    Client["Client Code"] --> StockMarketIndex["StockMarketIndex Class"]
    
    subgraph "Data Source Adapters"
        direction LR
        EastSource["StockMarketIndexEast"]
        ThsSource["StockMarketIndexThs"]
        BaiduSource["StockMarketIndexBaidu"]
    end
    
    StockMarketIndex --> EastSource
    StockMarketIndex --> ThsSource
    StockMarketIndex --> BaiduSource
    
    EastSource --> EastAPI["Eastmoney API\nHTTP Endpoints"]
    ThsSource --> ThsAPI["Tonghuashun (THS) API\nHTTP Endpoints"]
    BaiduSource --> BaiduAPI["Baidu Finance API\nHTTP Endpoints"]
    
    EastAPI --> DataProcessing["Data Processing\n- JSON Parsing\n- DataFrame Construction\n- Data Cleaning"]
    ThsAPI --> DataProcessing
    BaiduAPI --> DataProcessing
    
    DataProcessing --> ReturnData["Standardized DataFrame\nwith Index Data"]
    
    ReturnData --> Client
```

Sources: [adata/stock/market/index_market/market_index.py](), [adata/stock/market/index_market/market_index_east.py](), [adata/stock/market/index_market/market_index_ths.py](), [adata/stock/market/index_market/market_index_baidu.py]()

## Core Functionality

The Market Indices module provides three main functions for retrieving index data:

### Historical Index Data

The `get_market_index()` function retrieves historical K-line data for a specified market index:

```python
StockMarketIndex().get_market_index(
    index_code='000001',  # Index code
    start_date='2020-01-01',  # Start date
    k_type=1  # K-line type: 1=daily, 2=weekly, 3=monthly
)
```

This returns a DataFrame with the following columns:
- `index_code`: The code of the index
- `trade_date`: The trading date
- `trade_time`: The trading time with timestamp
- `open`: Opening price
- `high`: Highest price during the period
- `low`: Lowest price during the period
- `close`: Closing price
- `volume`: Trading volume
- `amount`: Trading amount (in CNY)
- `change`: Price change compared to the previous period
- `change_pct`: Percentage change compared to the previous period

Sources: [adata/stock/market/index_market/market_index.py:22-31](), [adata/stock/market/index_market/market_index_east.py:20-62](), [adata/stock/market/index_market/market_index_template.py:25-29]()

### Intraday Minute-Level Data

The `get_market_index_min()` function retrieves minute-level data for the current trading day:

```python
StockMarketIndex().get_market_index_min(index_code='000001')
```

This returns a DataFrame with the following columns:
- `index_code`: The code of the index
- `trade_time`: The trading time with timestamp
- `trade_date`: The trading date
- `price`: Current price
- `avg_price`: Average price
- `volume`: Trading volume
- `amount`: Trading amount (in CNY)
- `change`: Price change compared to previous close
- `change_pct`: Percentage change compared to previous close

Sources: [adata/stock/market/index_market/market_index.py:33-43](), [adata/stock/market/index_market/market_index_east.py:64-104](), [adata/stock/market/index_market/market_index_template.py:31-37]()

### Real-Time Current Data

The `get_market_index_current()` function retrieves the most current real-time data for an index:

```python
StockMarketIndex().get_market_index_current(index_code='000001')
```

This returns a DataFrame with similar columns to the minute-level data but represents the very latest data point.

Sources: [adata/stock/market/index_market/market_index.py:45-53](), [adata/stock/market/index_market/market_index_east.py:106-144](), [adata/stock/market/index_market/market_index_template.py:40-46]()

## Data Sources and Fallback Mechanism

The module implements a fallback mechanism to ensure data availability. If one data source fails, it automatically tries the next available source in this order:

1. Eastmoney (primary source)
2. Tonghuashun (THS) (secondary source)
3. Baidu Finance (tertiary source, limited functionality)

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant StockMarketIndex as "StockMarketIndex"
    participant East as "StockMarketIndexEast"
    participant THS as "StockMarketIndexThs"
    
    Client->>StockMarketIndex: get_market_index(index_code)
    StockMarketIndex->>East: get_market_index(index_code)
    
    alt East Source Succeeds
        East-->>StockMarketIndex: Return data
        StockMarketIndex-->>Client: Return data
    else East Source Fails (Empty DataFrame)
        StockMarketIndex->>THS: get_market_index(index_code)
        alt THS Source Succeeds
            THS-->>StockMarketIndex: Return data
            StockMarketIndex-->>Client: Return data
        else THS Source Fails
            THS-->>StockMarketIndex: Empty DataFrame
            StockMarketIndex-->>Client: Empty DataFrame
        end
    end
```

Sources: [adata/stock/market/index_market/market_index.py:22-31](), [adata/stock/market/index_market/market_index.py:33-43]()

## Index Information

The package also provides functionality to retrieve information about market indices.

### Available Indices

The `all_index_code()` function in the `StockIndex` class retrieves a list of all available market indices:

```python
from adata.stock.info.stock_index import StockIndex
StockIndex().all_index_code()
```

This returns a DataFrame with information about all available indices including their codes, names, and source.

Sources: [adata/stock/info/stock_index.py:39-46](), [adata/stock/info/stock_index.py:48-77]()

### Index Constituents

The `index_constituent()` function retrieves the constituent stocks of a specified index:

```python
StockIndex().index_constituent(index_code='000001')
```

This returns a DataFrame with the following columns:
- `index_code`: The code of the index
- `stock_code`: The code of the constituent stock
- `short_name`: The name of the constituent stock

Sources: [adata/stock/info/stock_index.py:79-87](), [adata/stock/info/stock_index.py:89-128]()

## Index Code System

Market indices in China are identified by specific code patterns:

| Prefix | Market | Example | Description |
|--------|--------|---------|-------------|
| 000xxx | Shanghai Exchange | 000001 | Shanghai Composite Index |
| 399xxx | Shenzhen Exchange | 399001 | Shenzhen Component Index |
| 93xxxx | Special Indices | 932000 | Other special indices |
| 8xxxxx | Concept Indices (THS) | 886013 | THS concept indices |
| BKxxxx | Concept Indices (East) | BK0612 | Eastmoney concept indices |

Sources: [adata/stock/info/stock_index.py:48-77](), [adata/stock/market/index_market/market_index_east.py:35-40](), [adata/stock/market/index_market/market_index_east.py:73-77](), [adata/stock/market/index_market/market_index_east.py:114-117]()

## Implementation Details

### Data Request Mechanism

The module makes HTTP requests to various financial data APIs. For example, the Eastmoney implementation uses URLs like:

```
https://push2his.eastmoney.com/api/qt/stock/kline/get?secid=1.000001&fields1=...
```

The data is then parsed from JSON responses and transformed into standardized pandas DataFrames.

Sources: [adata/stock/market/index_market/market_index_east.py:40-41](), [adata/stock/market/index_market/market_index_ths.py:43-45](), [adata/stock/market/index_market/market_index_baidu.py:39-41]()

### Error Handling

The implementation includes error handling through the `@handler_null` decorator, which ensures that functions don't raise exceptions even when data retrieval fails, but instead return empty DataFrames.

Sources: [adata/stock/market/index_market/market_index_east.py:20](), [adata/stock/market/index_market/market_index_east.py:64](), [adata/stock/market/index_market/market_index_east.py:106]()

## Usage Examples

Here are some practical examples of using the Market Indices module:

### Get Historical Data for Shanghai Composite Index

```python
from adata.stock.market.index_market.market_index import StockMarketIndex

# Get daily K-line data for Shanghai Composite Index (000001) for past 3 years
df = StockMarketIndex().get_market_index(
    index_code='000001', 
    start_date='2021-01-01', 
    k_type=1
)
print(df.head())
```

### Get Current Market Index Status

```python
from adata.stock.market.index_market.market_index import StockMarketIndex

# Get current status of Shenzhen Component Index
df = StockMarketIndex().get_market_index_current(index_code='399001')
print(df)
```

### Get Constituent Stocks of an Index

```python
from adata.stock.info.stock_index import StockIndex

# Get constituent stocks of CSI 300 Index
df = StockIndex().index_constituent(index_code='000300')
print(df.head())
```

Sources: [adata/stock/market/index_market/market_index.py:56-59](), [adata/stock/info/stock_index.py:178-179]()

---

