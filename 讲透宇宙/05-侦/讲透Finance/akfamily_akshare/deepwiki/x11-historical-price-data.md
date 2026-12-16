<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Historical Price Data · fetched 2026-11-12 -->

# Historical Price Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/futures/futures_receipt.py](akshare/futures/futures_receipt.py)
- [akshare/index/index_stock_zh.py](akshare/index/index_stock_zh.py)
- [akshare/macro/macro_china.py](akshare/macro/macro_china.py)
- [akshare/stock/issue/stock_finance_sina.py](akshare/stock/issue/stock_finance_sina.py)
- [akshare/stock/quote/stock_hist_tx.py](akshare/stock/quote/stock_hist_tx.py)
- [akshare/stock/quote/stock_us_sina.py](akshare/stock/quote/stock_us_sina.py)
- [akshare/stock/quote/stock_zh_a_sina.py](akshare/stock/quote/stock_zh_a_sina.py)
- [akshare/stock/quote/stock_zh_kcb_sina.py](akshare/stock/quote/stock_zh_kcb_sina.py)
- [docs/data/stock/stock_quote.md](docs/data/stock/stock_quote.md)
- [tests/test_index_stock_zh.py](tests/test_index_stock_zh.py)
- [tests/test_stock_hist_tx.py](tests/test_stock_hist_tx.py)
- [tests/test_stock_zh_a_daily.py](tests/test_stock_zh_a_daily.py)

</details>



## Purpose and Scope

This document describes AKShare's technical architecture and implementation for retrieving historical OHLCV (Open, High, Low, Close, Volume) price data across asset classes, focusing on Chinese A-shares, Sci-Tech Innovation Board (KCB) stocks, and US equities. Historical price data supports quantitative backtesting, technical analysis, and econometric research. This page details multi-provider failovers, frequency handling, corporate action adjustments (forward/backward adjustment factors), date parsing, and robust edge-case management (such as delisted equities).

For real-time market quotes, see [Real-time Market Quotes](#4.1.1). For company fundamentals, see [Financial Statements and Fundamentals](#4.1.3).

Sources: [akshare/stock/quote/stock_zh_a_sina.py:1-7](), [akshare/stock/quote/stock_hist_tx.py:1-7]()

## Overview and Multi-Provider Strategy

AKShare implements historical price data retrieval through multiple upstream financial portals to maximize availability and resilience:
- **Sina Finance**: Provides primary A-share daily bars (`stock_zh_a_daily`), KCB daily bars (`stock_zh_kcb_daily`), and US stock daily bars (`stock_us_daily`), complete with JSON-decoded payloads and adjustment factors (`qfq`, `hfq`) [akshare/stock/quote/stock_zh_a_sina.py:134-150](), [akshare/stock/quote/stock_zh_kcb_sina.py:124-134](), [akshare/stock/quote/stock_us_sina.py:118-131]().
- **Tencent Securities**: Serves as a robust alternative data source for A-shares (`stock_zh_a_hist_tx`), utilizing multi-year window chunking (`_TX_YEARS_PER_REQUEST = 2`) and symbol normalization (`_normalize_tx_symbol`) [akshare/stock/quote/stock_hist_tx.py:19-75]().

Sources: [akshare/stock/quote/stock_zh_a_sina.py:134-180](), [akshare/stock/quote/stock_hist_tx.py:19-75]()

## Data Source Architecture and Entity Mapping

The following diagram bridges natural language data requirements with the specific Python functions and modules responsible for execution.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AShareDaily["AShare Daily History"]
        KcbDaily["Sci-Tech Board History"]
        UsStockHist["US Stock History"]
        TencentHist["Tencent A-Share History"]
    end
    
    subgraph "CodeEntitySpace"
        SinaDailyFunc["stock_zh_a_daily()<br/>akshare/stock/quote/stock_zh_a_sina.py"]
        KcbDailyFunc["stock_zh_kcb_daily()<br/>akshare/stock/quote/stock_zh_kcb_sina.py"]
        UsDailyFunc["stock_us_daily()<br/>akshare/stock/quote/stock_us_sina.py"]
        TxDailyFunc["stock_zh_a_hist_tx()<br/>akshare/stock/quote/stock_hist_tx.py"]
        NormSymFunc["_normalize_tx_symbol()<br/>akshare/stock/quote/stock_hist_tx.py"]
    end

    AShareDaily --> SinaDailyFunc
    KcbDaily --> KcbDailyFunc
    UsStockHist --> UsDailyFunc
    TencentHist --> TxDailyFunc
    TxDailyFunc --> NormSymFunc
```
Sources: [akshare/stock/quote/stock_zh_a_sina.py:134-150](), [akshare/stock/quote/stock_hist_tx.py:54-96](), [akshare/stock/quote/stock_zh_kcb_sina.py:124-134](), [akshare/stock/quote/stock_us_sina.py:118-131]()

## Core Functions and Implementation Details

### A-Share Historical Data (`stock_zh_a_daily`)
Defined in `akshare/stock/quote/stock_zh_a_sina.py`, `stock_zh_a_daily` queries Sina's historical endpoint, executes JS payload decryption via `py_mini_racer` and `hk_js_decode`, and joins outstanding share and turnover data [akshare/stock/quote/stock_zh_a_sina.py:184-215](). 

- **Parameters**: `symbol` (str), `start_date` (str), `end_date` (str), `adjust` (str: `""`, `"qfq"`, `"hfq"`, `"hfq-factor"`, `"qfq-factor"`).
- **Factor Handling**: When `adjust` specifies factor endpoints, `_fq_factor()` parses JSON-wrapped factor arrays from Sina [akshare/stock/quote/stock_zh_a_sina.py:155-180]().

Sources: [akshare/stock/quote/stock_zh_a_sina.py:134-215]()

### Tencent Historical Data (`stock_zh_a_hist_tx`)
Defined in `akshare/stock/quote/stock_hist_tx.py`, this function normalizes symbols using `_normalize_tx_symbol()` and validates date bounds with `_parse_tx_date()` [akshare/stock/quote/stock_hist_tx.py:32-75]().

- **Time-Window Chunking**: Requests are split into 2-year increments (`_TX_YEARS_PER_REQUEST = 2`) to prevent response truncation [akshare/stock/quote/stock_hist_tx.py:19-118]().
- **Unit Normalization**: Volume values are scaled to shares (multiplying by 100 for non-SSE688/index symbols), turnover is divided by 100, and amounts are scaled to RMB Yuan [akshare/stock/quote/stock_hist_tx.py:141-145]().

Sources: [akshare/stock/quote/stock_hist_tx.py:32-151]()

### Sci-Tech Innovation Board (`stock_zh_kcb_daily`)
Retrieved via `akshare/stock/quote/stock_zh_kcb_sina.py`, KCB historical bars combine K-line JSON data with equity amount endpoints, computing turnover and applying forward/backward adjustment factors [akshare/stock/quote/stock_zh_kcb_sina.py:124-212]().

Sources: [akshare/stock/quote/stock_zh_kcb_sina.py:124-212]()

### US Equities Historical Data (`stock_us_daily`)
Retrieved via `akshare/stock/quote/stock_us_sina.py`, US historical data extracts static data wrappers, decodes payloads via `zh_js_decode`, and applies forward adjustment (`qfq`) factors [akshare/stock/quote/stock_us_sina.py:118-192]().

Sources: [akshare/stock/quote/stock_us_sina.py:118-192]()

## Robustness and Edge Case Handling

AKShare includes robust test coverage in `tests/` for abnormal market conditions, verified via offline monkeypatching:

- **Delisted Equities**: Delisted stocks (e.g., `sh600001`) return valid historical price bars, but their share amount endpoints return `(null)`. AKShare catches this condition, emits a warning, and returns price data with `NaN` for outstanding shares and turnover rather than throwing a `JSONDecodeError` [akshare/stock/quote/stock_zh_a_sina.py:215-220](), [tests/test_stock_zh_a_daily.py:86-97]().
- **Unknown Symbols**: If an API request results in a `404` status code, an `InvalidParameterError` is raised with a descriptive message [akshare/stock/quote/stock_zh_a_sina.py:184-188](), [tests/test_stock_zh_a_daily.py:99-102]().
- **Date Validation**: Invalid date formats or start dates occurring after end dates trigger explicit `InvalidParameterError` exceptions [akshare/stock/quote/stock_hist_tx.py:97-103](), [tests/test_stock_hist_tx.py:97-111]().

Sources: [akshare/stock/quote/stock_zh_a_sina.py:184-220](), [tests/test_stock_zh_a_daily.py:76-102](), [tests/test_stock_hist_tx.py:97-111]()

## Data Flow and Normalization Pipeline

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Module as "stock_zh_a_daily()<br/>stock_zh_a_sina.py"
    participant HTTP as "http.get()"
    participant Parser as "jsonish / py_mini_racer"
    
    Client->>Module: "stock_zh_a_daily(symbol, start_date, end_date, adjust)"
    Module->>HTTP: "GET historical payload URL"
    HTTP-->>Module: "Raw response text"
    Module->>Parser: "Decrypt JS & parse JSON"
    Parser-->>Module: "Dict list of bars"
    Module->>Module: "Merge outstanding shares & compute turnover"
    Module->>Module: "Apply qfq / hfq adjustment factors if requested"
    Module-->>Client: "Standardized pandas.DataFrame"
```
Sources: [akshare/stock/quote/stock_zh_a_sina.py:184-212](), [tests/test_stock_zh_a_daily.py:62-84]()

---

