<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · extra page Capital Flow · fetched 2026-11-12 -->

# Capital Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/utils/unit_conver.py](adata/common/utils/unit_conver.py)
- [adata/sentiment/mine_clearance.py](adata/sentiment/mine_clearance.py)
- [adata/stock/cache/calendar/2025.csv](adata/stock/cache/calendar/2025.csv)
- [adata/stock/cache/calendar/__init__.py](adata/stock/cache/calendar/__init__.py)
- [adata/stock/market/capital_flow/__init__.py](adata/stock/market/capital_flow/__init__.py)
- [adata/stock/market/capital_flow/stock_capital_flow.py](adata/stock/market/capital_flow/stock_capital_flow.py)
- [adata/stock/market/capital_flow/stock_capital_flow_east.py](adata/stock/market/capital_flow/stock_capital_flow_east.py)
- [adata/stock/market/capital_flow/stock_capital_flow_template.py](adata/stock/market/capital_flow/stock_capital_flow_template.py)
- [adata/stock/market/concept_capital_flow/capital_flow_east.py](adata/stock/market/concept_capital_flow/capital_flow_east.py)
- [adata/stock/market/concept_capital_flow/concept_flow.py](adata/stock/market/concept_capital_flow/concept_flow.py)
- [adata/stock/market/index_market/__init__.py](adata/stock/market/index_market/__init__.py)
- [tests/adata_test/sentiment/sentiment_mine_test.py](tests/adata_test/sentiment/sentiment_mine_test.py)
- [tests/adata_test/stock/capital_flow_test.py](tests/adata_test/stock/capital_flow_test.py)
- [tests/utils/2025.csv](tests/utils/2025.csv)

</details>



## Overview

Capital Flow functionality in the adata package provides tools for retrieving and analyzing capital flow data for individual stocks and market concepts. Capital flow data represents the movement of funds in and out of stocks, indicating buying and selling pressure from different types of investors (small, medium, large, and super-large funds).

This module is part of the Stock Market Data subsystem within adata. For related market data functionality, see [Individual Stock Market Data](#2.1.1) and [Market Indices](#2.1.2).

## Data Types and Structure

The Capital Flow module provides two main types of data:

1. **Individual Stock Capital Flow** - Tracks capital movements for specific stocks
   - Daily capital flow (historical data)
   - Minute-level intraday capital flow

2. **Market/Concept Capital Flow** - Aggregated capital movements across market segments
   - Data available for different time periods (1, 5, or 10 days)

### Capital Flow Data Structure

The returned data contains detailed information about fund flows categorized by investor size:

| Field | Description |
|-------|-------------|
| stock_code | Stock identifier code |
| trade_date/trade_time | Date or timestamp of the capital flow data |
| main_net_inflow | Net fund inflow from main investors (sum of all categories) |
| sm_net_inflow | Net fund inflow from small investors |
| mid_net_inflow | Net fund inflow from medium investors |
| lg_net_inflow | Net fund inflow from large investors |
| max_net_inflow | Net fund inflow from super-large investors |

For concept/market flows, additional fields include percentage rates and concept identifiers.

Sources: [adata/stock/market/capital_flow/stock_capital_flow_template.py:17-25]()

## Capital Flow Architecture

The Capital Flow module follows the Template Method pattern used throughout the adata package, with a consistent interface for accessing data from different sources.

### Capital Flow Class Structure

```mermaid
classDiagram
    class StockCapitalFlowTemplate {
        <<abstract>>
        +_FLOW_MIN_COLUMNS
        +_FLOW_COLUMNS
        +get_capital_flow_min(stock_code)
        +get_capital_flow(stock_code, start_date, end_date)
    }
    
    class StockCapitalFlowEast {
        +get_capital_flow_min(stock_code)
        +get_capital_flow(stock_code, start_date, end_date)
    }
    
    class StockCapitalFlowBaidu {
        +get_capital_flow_min(stock_code)
        +get_capital_flow(stock_code, start_date, end_date)
    }
    
    class StockCapitalFlow {
        -east_capital_flow
        -baidu_capital_flow
        +get_capital_flow_min(stock_code)
        +get_capital_flow(stock_code, start_date, end_date)
    }
    
    class CapitalFlowEast {
        +_FLOW_COLUMNS
        +all_capital_flow_east(days_type)
    }
    
    class ConceptCapitalFlow {
        +all_capital_flow_east(days_type)
    }
    
    StockCapitalFlowTemplate <|-- StockCapitalFlowEast
    StockCapitalFlowTemplate <|-- StockCapitalFlowBaidu
    
    StockCapitalFlow o-- StockCapitalFlowEast
    StockCapitalFlow o-- StockCapitalFlowBaidu
    
    CapitalFlowEast <|-- ConceptCapitalFlow
```

Sources: [adata/stock/market/capital_flow/stock_capital_flow.py:18-44](), [adata/stock/market/capital_flow/stock_capital_flow_template.py:15-45](), [adata/stock/market/concept_capital_flow/concept_flow.py:14-18]()

### Data Flow Process

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant API as "adata.stock.market"
    participant CapitalFlow as "StockCapitalFlow"
    participant EastImpl as "StockCapitalFlowEast"
    participant EastAPI as "East Money API"
    
    Client->>API: get_capital_flow(stock_code='000001')
    API->>CapitalFlow: get_capital_flow(stock_code='000001')
    CapitalFlow->>EastImpl: get_capital_flow(stock_code='000001')
    EastImpl->>EastAPI: HTTP Request
    Note over EastImpl,EastAPI: URL with secid parameter
    EastAPI-->>EastImpl: JSON Response
    EastImpl->>EastImpl: Parse data
    EastImpl->>EastImpl: Format DataFrame
    EastImpl-->>CapitalFlow: Formatted DataFrame
    CapitalFlow-->>API: Formatted DataFrame
    API-->>Client: Formatted DataFrame
```

Sources: [adata/stock/market/capital_flow/stock_capital_flow.py:34-43](), [adata/stock/market/capital_flow/stock_capital_flow_east.py:48-88]()

## Using Capital Flow Data

### Individual Stock Capital Flow

#### Retrieving Daily Capital Flow

To get the daily capital flow data for an individual stock:

```python
import adata
# Get daily capital flow for a specific stock
df = adata.stock.market.get_capital_flow(stock_code='000001')
# Optional date filtering
df = adata.stock.market.get_capital_flow(stock_code='000001', 
                                         start_date='2023-01-01', 
                                         end_date='2023-12-31')
```

The returned DataFrame contains historical daily capital flow data, showing how funds have moved in and out of the stock over time.

Sources: [adata/stock/market/capital_flow/stock_capital_flow.py:34-43](), [tests/adata_test/stock/capital_flow_test.py:35-39]()

#### Retrieving Intraday Minute-Level Capital Flow

To get minute-by-minute capital flow data for the current trading day:

```python
import adata
# Get minute-level intraday capital flow
df = adata.stock.market.get_capital_flow_min(stock_code='000001')
```

The returned DataFrame contains intraday capital flow data at minute intervals, useful for analyzing intraday fund movements.

Sources: [adata/stock/market/capital_flow/stock_capital_flow.py:26-32](), [tests/adata_test/stock/capital_flow_test.py:29-33]()

### Market/Concept Capital Flow

To get aggregated capital flow data across the market or for specific concepts:

```python
import adata
# Get market-wide capital flow for the last 5 days
df = adata.stock.market.all_capital_flow_east(days_type=5)
```

The `days_type` parameter can be:
- 1: Current day's data
- 5: Last 5 days of data
- 10: Last 10 days of data

Sources: [adata/stock/market/concept_capital_flow/capital_flow_east.py:26-76](), [tests/adata_test/stock/capital_flow_test.py:41-45]()

## Implementation Details

### Data Sources

The capital flow functionality primarily uses East Money (东方财富) as its data source, with some functionality also available through Baidu Finance. The data is fetched via REST API calls to these services:

1. **East Money APIs**:
   - Daily capital flow: `https://push2his.eastmoney.com/api/qt/stock/fflow/daykline/get`
   - Minute-level capital flow: `https://push2.eastmoney.com/api/qt/stock/fflow/kline/get`
   - Market-wide capital flow: `https://push2.eastmoney.com/api/qt/clist/get`

2. **Baidu Finance** (implementation available but not detailed in the provided files)

Sources: [adata/stock/market/capital_flow/stock_capital_flow_east.py:28-31](), [adata/stock/market/capital_flow/stock_capital_flow_east.py:58-62]()

### URL Structure and Parameters

When making requests to East Money's API, the system constructs URLs with specific parameters:

- `secid` parameter designates the stock with a market prefix (0 or 1)
- `klt` parameter determines data granularity (e.g., 1 for minute-level, 101 for daily)
- `fields1` and `fields2` parameters specify which data fields to retrieve

The API returns JSON data that is then parsed, cleaned, and converted into pandas DataFrames with consistent column naming.

Sources: [adata/stock/market/capital_flow/stock_capital_flow_east.py:28-31](), [adata/stock/market/capital_flow/stock_capital_flow_east.py:58-62]()

### Data Processing

Once raw data is retrieved from the APIs, the following processing steps occur:

1. JSON parsing
2. Extraction of relevant data fields
3. Construction of pandas DataFrame
4. Type conversion (converting string data to appropriate types like float or datetime)
5. Optional date range filtering
6. Final format standardization

This ensures that clients receive consistent, clean data regardless of the source or any peculiarities in the raw API responses.

Sources: [adata/stock/market/capital_flow/stock_capital_flow_east.py:41-46](), [adata/stock/market/capital_flow/stock_capital_flow_east.py:69-87]()

## Interpretation and Usage

Capital flow data is particularly useful for:

1. **Identifying investor sentiment** - Large positive main_net_inflow indicates buying pressure
2. **Understanding market participation** - Distribution across sm/mid/lg/max categories shows which investor types are active
3. **Spotting divergences** - When price moves in one direction but capital flows in the opposite direction
4. **Sector rotation analysis** - Using concept capital flow to identify where money is moving across the market

The granular breakdown by investor size allows for more sophisticated analysis than simple volume metrics.

## Limitations

1. **Historical data limitation** - Daily stock capital flow data is typically limited to approximately 120 days
2. **Data source dependence** - Functionality depends on continued access to third-party APIs which may change
3. **Intraday data only for current day** - Previous trading days' intraday data is not available

Sources: [adata/stock/market/capital_flow/stock_capital_flow_east.py:50-51]()

---

