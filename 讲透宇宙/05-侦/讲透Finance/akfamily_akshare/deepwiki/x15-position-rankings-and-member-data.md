<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Position Rankings and Member Data · fetched 2026-11-12 -->

# Position Rankings and Member Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_news_cctv.py](akshare/alternative/alternative_news_cctv.py)
- [akshare/futures/futures_cot.py](akshare/futures/futures_cot.py)
- [akshare/stock/research/stock_news_stock.py](akshare/stock/research/stock_news_stock.py)
- [docs/data/bank/bank.md](docs/data/bank/bank.md)
- [docs/data/currency/currency.md](docs/data/currency/currency.md)
- [docs/data/energy/energy.md](docs/data/energy/energy.md)
- [docs/data/futures/futures.md](docs/data/futures/futures.md)
- [docs/data/option/option.md](docs/data/option/option.md)
- [tests/test_news_cctv.py](tests/test_news_cctv.py)

</details>



## Purpose and Scope

This page documents the position rankings and member data retrieval system in AKShare's futures module, implemented primarily in `akshare/futures/cot.py`. Position rankings (持仓排名) are daily reports published by Chinese futures exchanges showing the trading volume and open interest holdings of the top 20 member firms for each contract or commodity variety. This data is critical for understanding market structure, institutional positioning, and market sentiment.

For futures price data, see [Daily Bar Data](#3.2.1). For warehouse receipt data, see [Warehouse Receipts](#3.2.2).

Sources: `[akshare/futures/cot.py:1-25]()`, `[docs/data/futures/futures.md:1-17]()`

## Overview

Member position rankings provide transparency into futures market activity by disclosing trading volume rankings, long position rankings, and short position rankings. Each of the six Chinese futures exchanges publishes this data daily around 16:30 after market close. AKShare aggregates these rankings to show cumulative positions for the top 5, 10, 15, and 20 members.

**Standard Column Schema**: The module defines `rank_columns` at `[akshare/futures/cot.py:34-44]()` with nine standard fields used across all exchanges:

| Column | Description |
|--------|-------------|
| `vol_party_name` | Member name in volume ranking |
| `vol` | Trading volume |
| `vol_chg` | Volume change from previous day |
| `long_party_name` | Member name in long position ranking |
| `long_open_interest` | Long open interest (contracts held) |
| `long_open_interest_chg` | Long position change |
| `short_party_name` | Member name in short position ranking |
| `short_open_interest` | Short open interest |
| `short_open_interest_chg` | Short position change |

The `intColumns` list at `[akshare/futures/cot.py:45-52]()` specifies which columns should be converted to integer type during processing.

Title: "Position Ranking System Architecture"
```mermaid
graph TB
    subgraph "SixFuturesExchanges"
        CFFEX["CFFEX<br/>Financial Futures"]
        SHFE["SHFE<br/>Metals and Energy"]
        DCE["DCE<br/>Agricultural"]
        CZCE["CZCE<br/>Agricultural"]
        INE["INE<br/>Energy"]
        GFEX["GFEX<br/>Green Economy"]
    end
    
    subgraph "ExchangeSpecificRetrievers"
        SHFE_FUNC["get_shfe_rank_table()<br/>SHFE Member Rankings"]
        CZCE_FUNC["get_rank_table_czce()<br/>CZCE Member Rankings"]
        DCE_FUNC["futures_dce_position_rank()<br/>DCE Member Rankings"]
        CFFEX_FUNC["get_cffex_rank_table()<br/>CFFEX Member Rankings"]
        GFEX_FUNC["futures_gfex_position_rank()<br/>GFEX Member Rankings"]
    end
    
    subgraph "AggregationLayer"
        GET_RANK["get_rank_sum()<br/>Single Date Aggregator"]
        GET_RANK_DAILY["get_rank_sum_daily()<br/>Date Range Aggregator"]
    end
    
    subgraph "OutputSchema"
        OUTPUT["StandardizedDataFrame<br/>symbol, variety, date<br/>vol_top5/10/15/20<br/>long_open_interest_top5/10/15/20<br/>short_open_interest_top5/10/15/20"]
    end
    
    SHFE --> SHFE_FUNC
    DCE --> DCE_FUNC
    CZCE --> CZCE_FUNC
    CFFEX --> CFFEX_FUNC
    GFEX --> GFEX_FUNC
    INE --> SHFE_FUNC
    
    SHFE_FUNC --> GET_RANK
    DCE_FUNC --> GET_RANK
    CZCE_FUNC --> GET_RANK
    CFFEX_FUNC --> GET_RANK
    GFEX_FUNC --> GET_RANK
    
    GET_RANK --> GET_RANK_DAILY
    GET_RANK --> OUTPUT
    GET_RANK_DAILY --> OUTPUT
```

Sources: `[akshare/futures/cot.py:34-53]()`, `[docs/data/futures/futures.md:7-17]()`

## Main Interface Functions

### get_rank_sum_daily

The primary function defined at `[akshare/futures/cot.py:55-105]()` for retrieving position rankings over a date range.

**Function Signature**: `get_rank_sum_daily(start_day, end_day, vars_list)`

**Parameters**:
- `start_day`: Start date (format: `YYYYMMDD` or `YYYY-MM-DD`)
- `end_day`: End date (format: `YYYYMMDD` or `YYYY-MM-DD`)
- `vars_list`: List of commodity symbols (e.g., `['RB', 'AL']`), defaults to all commodities

**Returns**: `pandas.DataFrame` with aggregated top 5/10/15/20 member positions.

Title: "get_rank_sum_daily Control Flow"
```mermaid
graph LR
    subgraph "get_rank_sum_dailyFlow"
        START["start_day, end_day, vars_list"]
        CONVERT["cons.convert_date()"]
        LOOP["WhileLoop<br/>start_day <= end_day"]
        CHECK["CheckTradingCalendar<br/>calendar list"]
        FETCH["get_rank_sum()"]
        CONCAT["pd.concat()"]
        INCREMENT["start_day += 1 day"]
        RETURN["Return DataFrame"]
        
        START --> CONVERT
        CONVERT --> LOOP
        LOOP --> CHECK
        CHECK -->|TradingDay| FETCH
        CHECK -->|NonTradingDay| INCREMENT
        FETCH --> CONCAT
        CONCAT --> INCREMENT
        INCREMENT --> LOOP
        LOOP -->|Done| RETURN
    end
```

Sources: `[akshare/futures/cot.py:55-105]()`

### get_rank_sum

Retrieves position rankings for a single trading date, aggregating across exchanges as implemented at `[akshare/futures/cot.py:108-273]()`.

**Internal Process**:
1. Splits `vars_list` by exchange using `cons.market_exchange_symbols` `[akshare/futures/cot.py:134-138]()`.
2. Calls exchange-specific functions based on commodity assignments `[akshare/futures/cot.py:140-164]()`.
3. Aggregates individual contract rankings into variety-level summaries `[akshare/futures/cot.py:167-184]()`.
4. Computes top 5/10/15/20 cumulative positions.

Sources: `[akshare/futures/cot.py:108-273]()`

## Exchange-Specific Implementations

### Shanghai Futures Exchange (SHFE)

**Function**: `get_shfe_rank_table(date, vars_list)` defined at `[akshare/futures/cot.py:275-362]()`.

**Data Source**: `https://www.shfe.com.cn/`  
**Update Time**: Daily at 16:30

**Implementation Details**:
- Fetches JSON data from SHFE API endpoints.
- Returns a dictionary keyed by contract symbol.
- Uses `symbol_varieties()` to extract commodity types `[akshare/futures/cot.py:341]()`.

Title: "SHFE Data Extraction Pipeline"
```mermaid
graph TB
    subgraph "get_shfe_rank_tableImplementation"
        INPUT["date, vars_list"]
        VALIDATE["ValidateDate<br/>>= 20020107"]
        URL["BuildURL<br/>SHFE API Endpoint"]
        REQUEST["requests_link()"]
        PARSE["json.loads()"]
        DF["pd.DataFrame()"]
        RENAME["RenameColumns<br/>CJ1 -> vol"]
        FILTER["FilterVarieties"]
        DICT["BuildDict<br/>Key: symbol"]
        
        INPUT --> VALIDATE
        VALIDATE --> URL
        URL --> REQUEST
        REQUEST --> PARSE
        PARSE --> DF
        DF --> RENAME
        RENAME --> FILTER
        FILTER --> DICT
    end
```

Sources: `[akshare/futures/cot.py:275-362]()`

### Zhengzhou Commodity Exchange (CZCE)

**Function**: `get_rank_table_czce(date)` defined at `[akshare/futures/cot.py:408-512]()`.

**Implementation Challenges**:
- Format parsing for text or Excel files depending on historical dates `[akshare/futures/cot.py:441-450]()`.
- Variety sections separated by subtotal rows requiring regex symbol extraction `[akshare/futures/cot.py:483-487]()`.
- Numeric values contain comma separators which are cleaned via custom transformations `[akshare/futures/cot.py:175-184]()`.

Sources: `[akshare/futures/cot.py:175-184]()`, `[akshare/futures/cot.py:408-512]()`

### Dalian Commodity Exchange (DCE)

**Function**: `futures_dce_position_rank(date, vars_list)` defined at `[akshare/futures/cot.py:515-713]()`.

**Implementation Approach**:
- For each variety, fetches contract lists using `_get_dce_contract_list()` `[akshare/futures/cot.py:515-579]()`.
- Retrieves position rankings per contract via HTML table scraping or Excel parsing `[akshare/futures/cot.py:614-633]()`.

Sources: `[akshare/futures/cot.py:515-713]()`

### China Financial Futures Exchange (CFFEX)

**Function**: `get_cffex_rank_table(date, vars_list)` defined at `[akshare/futures/cot.py:716-881]()`.

**Parsing Strategy**:
- Downloads CSV files `[akshare/futures/cot.py:756-758]()`.
- Detects format markers and parses tables with GBK encoding `[akshare/futures/cot.py:766-778]()`.

Sources: `[akshare/futures/cot.py:716-881]()`

### Guangzhou Futures Exchange (GFEX)

**Function**: `futures_gfex_position_rank(date, vars_list)` defined at `[akshare/futures/cot.py:1034-1138]()`.

**Implementation**:
- Integrates with modern JSON REST API endpoints via POST requests `[akshare/futures/cot.py:1086-1095]()`.

Sources: `[akshare/futures/cot.py:1034-1138]()`

## Data Schema and Aggregation

### Aggregation Process

The `get_rank_sum()` function performs cumulative summation for Top 5, 10, 15, and 20 members across trading volume and open interest metrics.

Title: "Position Aggregation Logic"
```mermaid
graph TB
    subgraph "PositionAggregationAlgorithm"
        RAW["RawExchangeDict"]
        LOOP["ForEverySymbol"]
        FILTER_TOP5["FilterRank <= 5"]
        SUM_TOP5["SumMetricsTop5"]
        FILTER_TOP10["FilterRank <= 10"]
        SUM_TOP10["SumMetricsTop10"]
        FILTER_TOP15["FilterRank <= 15"]
        SUM_TOP15["SumMetricsTop15"]
        FILTER_TOP20["FilterRank <= 20"]
        SUM_TOP20["SumMetricsTop20"]
        COMBINE["CreateAggregatedRecord"]
        CONCAT["pd.concat()"]
        
        RAW --> LOOP
        LOOP --> FILTER_TOP5
        FILTER_TOP5 --> SUM_TOP5
        SUM_TOP5 --> FILTER_TOP10
        FILTER_TOP10 --> SUM_TOP10
        SUM_TOP10 --> FILTER_TOP15
        FILTER_TOP15 --> SUM_TOP15
        SUM_TOP15 --> FILTER_TOP20
        FILTER_TOP20 --> SUM_TOP20
        SUM_TOP20 --> COMBINE
        COMBINE --> CONCAT
    end
```

Sources: `[akshare/futures/cot.py:186-271]()`

## Data Availability Summary

| Exchange | Function | Data Start Date | Update Time | Notes |
|----------|----------|-----------------|-------------|-------|
| SHFE | `get_shfe_rank_table()` | 2002-01-07 | 16:30 | Contract-level `[akshare/futures/cot.py:305]()` |
| CZCE | `get_rank_table_czce()` | 2015-10-08 | 16:30 | Both contract and variety `[akshare/futures/cot.py:437]()` |
| DCE | `futures_dce_position_rank()` | 2006-01-04 | 16:30 | Contract-level `[akshare/futures/cot.py:596]()` |
| CFFEX | `get_cffex_rank_table()` | 2010-04-16 | 16:30 | Both contract and variety `[akshare/futures/cot.py:734]()` |
| GFEX | `futures_gfex_position_rank()` | 2022-12-22 | 16:30 | Contract-level `[akshare/futures/cot.py:1052]()` |

Sources: `[akshare/futures/cot.py:275-1138]()`

---

