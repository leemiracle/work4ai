<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Daily Bar Data · fetched 2026-11-12 -->

# Daily Bar Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fund/fund_rank_em.py](akshare/fund/fund_rank_em.py)
- [akshare/futures/futures_daily_bar.py](akshare/futures/futures_daily_bar.py)
- [akshare/futures/futures_index_sina.py](akshare/futures/futures_index_sina.py)
- [akshare/futures/futures_settle.py](akshare/futures/futures_settle.py)
- [akshare/futures/futures_zh_sina.py](akshare/futures/futures_zh_sina.py)
- [akshare/futures/requests_fun.py](akshare/futures/requests_fun.py)
- [akshare/futures/symbol_var.py](akshare/futures/symbol_var.py)
- [akshare/research/research_fred_md.py](akshare/research/research_fred_md.py)
- [akshare/stock/board/stock_board_concept_ths.py](akshare/stock/board/stock_board_concept_ths.py)
- [akshare/stock/board/stock_board_industry_ths.py](akshare/stock/board/stock_board_industry_ths.py)
- [akshare/stock/quote/stock_zh_ah_tx.py](akshare/stock/quote/stock_zh_ah_tx.py)
- [tests/test_http_retry.py](tests/test_http_retry.py)

</details>



## Purpose and Scope

This document describes the daily bar data retrieval system for Chinese futures contracts. Daily bar data includes open, high, low, close (OHLC) prices, volume, open interest, turnover, and settlement prices for futures contracts across six Chinese exchanges: SHFE, DCE, CZCE, CFFEX, INE, and GFEX. This data forms the foundation for quantitative analysis, backtesting, and trading strategy development in the futures market.

For warehouse receipt data, see [Warehouse Receipts](#4.2.2). For member position rankings, see [Position Rankings and Member Data](#4.2.3). For contract specifications, see [Contract Specifications and Trading Rules](#4.2.4).

Sources: [akshare/futures/futures_daily_bar.py:1-6]()

## System Overview

The daily bar data system provides a unified interface to retrieve OHLC data from six Chinese futures exchanges, each with distinct data formats, URL structures, and historical data availability. The system abstracts these differences behind exchange-specific retrieval functions and a central orchestrator.

### Natural Language to Code Entity Space Mapping

The following diagram maps exchange concepts to specific implementation functions and data structures.

```mermaid
graph TB
    subgraph "Exchanges (Natural Language Space)"
        EX_CFFEX["China Financial Futures Exchange<br/>(CFFEX)"]
        EX_SHFE["Shanghai Futures Exchange<br/>(SHFE)"]
        EX_DCE["Dalian Commodity Exchange<br/>(DCE)"]
        EX_CZCE["Zhengzhou Commodity Exchange<br/>(CZCE)"]
        EX_INE["Shanghai International Energy Exchange<br/>(INE)"]
        EX_GFEX["Guangzhou Futures Exchange<br/>(GFEX)"]
    end
    
    subgraph "Retrieval Entities (Code Entity Space)"
        FN_CFFEX["get_cffex_daily()"]
        FN_SHFE["get_shfe_daily()"]
        FN_DCE["get_dce_daily()"]
        FN_CZCE["get_czce_daily()"]
        FN_INE["get_ine_daily()"]
        FN_GFEX["get_gfex_daily()"]
    end

    subgraph "Configuration Entities"
        CFG_CONS["akshare/futures/cons.py"]
        CFG_MAP["market_exchange_symbols"]
        CFG_SETTLE["SETTLE_OUTPUT_COLUMNS"]
    end

    EX_CFFEX --> FN_CFFEX
    EX_SHFE --> FN_SHFE
    EX_DCE --> FN_DCE
    EX_CZCE --> FN_CZCE
    EX_INE --> FN_INE
    EX_GFEX --> FN_GFEX

    FN_CFFEX -.uses.-> CFG_CONS
    FN_SHFE -.uses.-> CFG_CONS
    FN_DCE -.uses.-> CFG_CONS
    FN_CZCE -.uses.-> CFG_CONS
    FN_INE -.uses.-> CFG_CONS
    FN_GFEX -.uses.-> CFG_CONS
    
    CFG_MAP -.defines.-> EX_CFFEX
    CFG_MAP -.defines.-> EX_DCE
    CFG_MAP -.defines.-> EX_CZCE
```

Sources: [akshare/futures/futures_daily_bar.py:1-779](), [akshare/futures/symbol_var.py:10-36]()

## Exchange-Specific Retrieval Functions

### CFFEX - China Financial Futures Exchange
**Function:** `get_cffex_daily(date: str) -> pd.DataFrame` [akshare/futures/futures_daily_bar.py:110]()

CFFEX provides data via monthly ZIP archives containing daily CSV files.
*   **Source URL:** `http://www.cffex.com.cn/sj/historysj/{date[:-2]}/zip/{date[:-2]}.zip` [akshare/futures/futures_daily_bar.py:123]().
*   **Variety Extraction:** Uses regex `[a-zA-Z_]+` to extract variety from contract codes [akshare/futures/futures_daily_bar.py:144]().
*   **Filters:** Removes subtotal rows and option contracts (IO, MO, HO) [akshare/futures/futures_daily_bar.py:136-140]().

Sources: [akshare/futures/futures_daily_bar.py:110-198]()

### CZCE - Zhengzhou Commodity Exchange
**Function:** `_futures_daily_czce(date: str, dataset: str) -> pd.DataFrame` [akshare/futures/futures_daily_bar.py:26]()

CZCE handles data in multiple historical formats (pipe-separated or comma-separated TXT).
*   **Source URL:** `http://www.czce.com.cn/cn/exchange/{dataset}.zip` [akshare/futures/futures_daily_bar.py:39]().
*   **Encoding:** Decodes data using `gb2312` [akshare/futures/futures_daily_bar.py:43]().

Sources: [akshare/futures/futures_daily_bar.py:26-107]()

### GFEX - Guangzhou Futures Exchange
**Function:** `get_gfex_daily(date: str) -> pd.DataFrame` [akshare/futures/futures_daily_bar.py:201]()

GFEX provides green economy futures (Industrial Silicon, Lithium Carbonate).
*   **Source URL:** `http://www.gfex.com.cn/u/interfacesWebTiDayQuotes/loadList` [akshare/futures/futures_daily_bar.py:215]().

Sources: [akshare/futures/futures_daily_bar.py:201-220]()

## Data Transformation Pipeline

The following diagram illustrates the data flow from raw exchange responses to standardized DataFrames.

```mermaid
graph LR
    subgraph "Source Data"
        RAW_JSON["JSON Response<br/>(SHFE, DCE, GFEX, INE)"]
        RAW_ZIP["ZIP Archive<br/>(CFFEX, CZCE Legacy)"]
        RAW_TXT["TXT/CSV File<br/>(CZCE, CFFEX)"]
    end

    subgraph "Processing Logic"
        EXTRACT["akshare/futures/futures_daily_bar.py<br/>Parsing Logic"]
        VAR_MAP["akshare/futures/symbol_var.py<br/>Variety Mapping"]
        STD_COL["akshare/futures/futures_settle.py<br/>SETTLE_OUTPUT_COLUMNS"]
    end

    subgraph "Standard Output"
        DF_FINAL["Standardized DataFrame<br/>symbol, date, open, high,<br/>low, close, volume, settle..."]
    end

    RAW_JSON --> EXTRACT
    RAW_ZIP --> EXTRACT
    RAW_TXT --> EXTRACT
    
    EXTRACT --> VAR_MAP
    VAR_MAP --> STD_COL
    STD_COL --> DF_FINAL
```

Sources: [akshare/futures/futures_daily_bar.py:1-779](), [akshare/futures/symbol_var.py:13-22](), [akshare/futures/futures_settle.py:36-57]()

## Data Standardization

All daily bar data is transformed into a consistent schema regardless of the source exchange.

| Column | Description | Type |
| :--- | :--- | :--- |
| `symbol` | Full contract code (e.g., "rb2405") | object |
| `date` | Trading date (YYYYMMDD) | object |
| `open` | Opening price | float64 |
| `high` | Highest price | float64 |
| `low` | Lowest price | float64 |
| `close` | Closing price | float64 |
| `volume` | Trading volume (lots) | float64 |
| `open_interest` | Open interest | float64 |
| `turnover` | Trading amount (RMB) | float64 |
| `settle` | Settlement price | float64 |
| `pre_settle` | Previous day settlement price | float64 |
| `variety` | Commodity variety code (e.g., "RB") | object |

Sources: [akshare/futures/futures_daily_bar.py:67-103](), [akshare/futures/futures_settle.py:36-57]()

## Settlement and Commission Parameters

In addition to OHLCV data, AKShare provides settlement parameters including margin ratios and transaction fees.

### futures_settle_cffex()
Retrieves CFFEX settlement parameters (margin ratios and fees) [akshare/futures/futures_settle.py:176]().
*   **Source URL:** `http://www.cffex.com.cn/sj/jscs/{date[:4]}{date[4:6]}/{date[6:8]}/{date}_1.csv` [akshare/futures/futures_settle.py:187]().

Sources: [akshare/futures/futures_settle.py:176-218]()

## Utility and Mapping Logic

### Variety Extraction
The function `symbol_varieties` in `akshare/futures/symbol_var.py` uses regex to strip numeric delivery months from contract codes to identify the underlying commodity [akshare/futures/symbol_var.py:13-22]().

### Market Mapping
The function `symbol_market` maps a commodity variety (e.g., "SC") to its respective exchange (e.g., "ine") using the `market_exchange_symbols` configuration in `cons.py` [akshare/futures/symbol_var.py:25-36]().

Sources: [akshare/futures/symbol_var.py:13-36]()

---

