<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Real-time Market Quotes · fetched 2026-11-12 -->

# Real-time Market Quotes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_roll_yield.py](akshare/futures/futures_roll_yield.py)
- [akshare/stock/board/stock_pankou_em.py](akshare/stock/board/stock_pankou_em.py)
- [akshare/stock/finance/stock_finance_us_em.py](akshare/stock/finance/stock_finance_us_em.py)
- [akshare/stock/quote/stock_hist_em.py](akshare/stock/quote/stock_hist_em.py)
- [akshare/stock/quote/stock_us_famous.py](akshare/stock/quote/stock_us_famous.py)
- [akshare/stock/quote/stock_zh_a_tick_tx.py](akshare/stock/quote/stock_zh_a_tick_tx.py)
- [akshare/stock/valuation/stock_a_pe_and_pb.py](akshare/stock/valuation/stock_a_pe_and_pb.py)
- [tests/test_iteration_order.py](tests/test_iteration_order.py)
- [tests/test_params.py](tests/test_params.py)

</details>



## Purpose and Scope

This section documents AKShare's real-time market quote retrieval functions for Chinese and global stock markets. Real-time quotes provide current trading information including latest price, volume, bid-ask spreads, tick-by-tick records, market depth, and intraday market statistics for stocks, updated during trading hours.

This page covers:
- Market-wide and exchange-specific real-time quote functions (`akshare/stock/quote/stock_hist_em.py`, `akshare/stock/quote/stock_us_famous.py`)
- Individual stock tick-by-tick and depth retrieval (`akshare/stock/quote/stock_zh_a_tick_tx.py`)
- Intraday board changes and volume anomalies (`akshare/stock/board/stock_pankou_em.py`)
- Exchange-level market summaries and statistics

For historical price data, see section 3.1.2. For financial fundamentals, see section 3.1.3.

---

## Data Source Architecture

AKShare aggregates real-time quote data from several primary API endpoints, using centralized HTTP wrappers and pagination utilities.

**Natural Language to Code Entity Space: Data Flow**
```mermaid
graph TB
    subgraph "External Data Sources"
        EM["East Money API<br/>82.push2.eastmoney.com"]
        EM_EX["East Money Push2Ex<br/>push2ex.eastmoney.com"]
        TX_API["Tencent Finance API<br/>stock.gtimg.cn"]
    end
    
    subgraph "AKShare Core Functions"
        EM_SPOT["stock_zh_a_spot_em()<br/>akshare/stock/quote/stock_hist_em.py"]
        SH_SPOT["stock_sh_a_spot_em()<br/>akshare/stock/quote/stock_hist_em.py"]
        US_FAMOUS["stock_us_famous_spot_em()<br/>akshare/stock/quote/stock_us_famous.py"]
        CHANGES["stock_changes_em()<br/>akshare/stock/board/stock_pankou_em.py"]
        TICK["stock_zh_a_tick_tx_js()<br/>akshare/stock/quote/stock_zh_a_tick_tx.py"]
    end
    
    subgraph "Data Transformation"
        DF["pandas.DataFrame<br/>Standardized Types and Columns"]
    end
    
    EM --> EM_SPOT
    EM --> SH_SPOT
    EM --> US_FAMOUS
    EM_EX --> CHANGES
    TX_API --> TICK
    
    EM_SPOT --> DF
    SH_SPOT --> DF
    US_FAMOUS --> DF
    CHANGES --> DF
    TICK --> DF
```

**East Money (Primary Source)**: Handles comprehensive market-wide spot quotes via paginated API requests (`fetch_paginated_data`) [akshare/stock/quote/stock_hist_em.py:11-36](). Also provides specialized feeds like famous US stock quotes and board changes [akshare/stock/quote/stock_us_famous.py:31-45](), [akshare/stock/board/stock_pankou_em.py:25-58]().

**Tencent Finance (Tick Data)**: Provides raw tick-by-tick trade records and transaction details via text/JavaScript string parsing [akshare/stock/quote/stock_zh_a_tick_tx.py:32-47]().

Sources: [akshare/stock/quote/stock_hist_em.py:11-146](), [akshare/stock/quote/stock_us_famous.py:31-47](), [akshare/stock/board/stock_pankou_em.py:25-60](), [akshare/stock/quote/stock_zh_a_tick_tx.py:32-47]()

---

## Market-Wide Real-Time Quote Functions

### Function: stock_zh_a_spot_em()

**Purpose**: Retrieve real-time quotes for all Shanghai, Shenzhen, and Beijing A-shares in a single call using East Money's clustering endpoint.

**Implementation Details**:
- **Target URL**: `https://82.push2.eastmoney.com/api/qt/clist/get` [akshare/stock/quote/stock_hist_em.py:22]()
- **Pagination**: Uses `fetch_paginated_data` to automatically iterate through pages [akshare/stock/quote/stock_hist_em.py:36]()
- **Data Casting**: Converts fields such as latest price, volume, turnover, P/E ratios, and market cap to numeric types via `pd.to_numeric(..., errors="coerce")` [akshare/stock/quote/stock_hist_em.py:99-120]()

### Function: stock_sh_a_spot_em()

**Purpose**: Retrieve real-time quotes restricted specifically to the Shanghai A-share market.

**Implementation Details**:
- **Target URL**: `https://82.push2.eastmoney.com/api/qt/clist/get` [akshare/stock/quote/stock_hist_em.py:131]()
- **Filter Parameters**: Uses `fs: "m:1 t:2,m:1 t:23"` to target Shanghai-only boards [akshare/stock/quote/stock_hist_em.py:141]()

### Function: stock_us_famous_spot_em()

**Purpose**: Retrieve real-time spot quotes for famous US stocks categorized by sectors (technology, finance, medical, etc.).

**Implementation Details**:
- **Target URL**: `https://69.push2.eastmoney.com/api/qt/clist/get` [akshare/stock/quote/stock_us_famous.py:31]()
- **Parameters**: Maps sector names like `"科技类"` to market identifiers (`0216`) using `market_map` [akshare/stock/quote/stock_hist_em.py:23-30](), [akshare/stock/quote/stock_us_famous.py:23-30]()

Sources: [akshare/stock/quote/stock_hist_em.py:15-146](), [akshare/stock/quote/stock_us_famous.py:14-112]()

---

## Individual Stock Tick and Depth Functions

### Function: stock_zh_a_tick_tx_js()

**Purpose**: Fetch historical tick-by-tick trade details for a given stock code from Tencent Finance.

**Implementation Details**:
- **Target URL**: `http://stock.gtimg.cn/data/index.php` [akshare/stock/quote/stock_zh_a_tick_tx.py:32]()
- **Parsing Logic**: Iterates through page indices, parses the response text using string slicing and `ast.literal_eval`, and maps transaction properties (`S` to 卖盘, `B` to 买盘, `M` to 中性盘) [akshare/stock/quote/stock_zh_a_tick_tx.py:30-68]()

Sources: [akshare/stock/quote/stock_zh_a_tick_tx.py:18-79]()

---

## Popularity, Board Changes, and Sentiment Rankings

AKShare provides real-time tracking of trading anomalies and board-level movements.

**Code Entity Space: Board Changes and Anomalies**
```mermaid
graph LR
    subgraph "Board and Changes Module"
        CHANGES["stock_changes_em(symbol)<br/>akshare/stock/board/stock_pankou_em.py"]
        BK_CHANGES["stock_board_change_em()<br/>akshare/stock/board/stock_pankou_em.py"]
    end
    
    subgraph "API Endpoints"
        URL1["push2ex.eastmoney.com/getAllStockChanges"]
        URL2["push2ex.eastmoney.com/getAllBKChanges"]
    end
    
    CHANGES --> |"GET"| URL1
    BK_CHANGES --> |"GET"| URL2
```

### Function: stock_changes_em()

**Purpose**: Monitor intraday stock anomaly events such as rocket launches (`火箭发射`), rapid rebounds (`快速反弹`), large buy orders (`大笔买入`), and hitting limit-up/down boards (`封涨停板`, `封跌停板`).

**Implementation Details**:
- **Target URL**: `https://push2ex.eastmoney.com/getAllStockChanges` [akshare/stock/board/stock_pankou_em.py:25]()
- **Mapping**: Translates natural language event names (e.g., `"大笔买入"`) to numeric type codes (`"8193"`) using `symbol_map` [akshare/stock/board/stock_pankou_em.py:26-49]()

### Function: stock_board_change_em()

**Purpose**: Retrieve real-time board/sector anomaly change summaries and active stock leaders.

**Implementation Details**:
- **Target URL**: `https://push2ex.eastmoney.com/getAllBKChanges` [akshare/stock/board/stock_pankou_em.py:91]()
- **Data Transformation**: Extracts nested dictionaries (`ms`) to map the most active stocks, direction of trade, and total occurrence counts [akshare/stock/board/stock_pankou_em.py:100-139]()

Sources: [akshare/stock/board/stock_pankou_em.py:14-140]()

---

## Data Processing Pipeline

All real-time quote functions adhere to the library's data normalization pipeline:
1. **Request Execution**: Centralized HTTP request handling via `akshare.utils.http.get()` [akshare/stock/quote/stock_hist_em.py:11]().
2. **Parsing**: JSON responses or raw string blocks are unpacked and converted into initial `pd.DataFrame` structures [akshare/stock/quote/stock_hist_em.py:36](), [akshare/stock/quote/stock_zh_a_tick_tx.py:40]().
3. **Type Coercion**: Numeric columns undergo explicit conversion using `pd.to_numeric(..., errors="coerce")` to ensure downstream analytical safety [akshare/stock/quote/stock_hist_em.py:99-120]().

Sources: [akshare/stock/quote/stock_hist_em.py:11-121](), [akshare/stock/quote/stock_zh_a_tick_tx.py:15-79]()

---

