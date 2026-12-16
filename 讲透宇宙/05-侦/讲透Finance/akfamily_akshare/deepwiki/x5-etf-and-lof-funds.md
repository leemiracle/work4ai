<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page ETF and LOF Funds · fetched 2026-11-12 -->

# ETF and LOF Funds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_fortune_500.py](akshare/alternative/alternative_fortune_500.py)
- [akshare/alternative/alternative_movie_yien.py](akshare/alternative/alternative_movie_yien.py)
- [akshare/alternative/alternative_taptap.py](akshare/alternative/alternative_taptap.py)
- [akshare/bond/bond_zh_cov.py](akshare/bond/bond_zh_cov.py)
- [akshare/fund/fund_em.py](akshare/fund/fund_em.py)
- [akshare/fund/fund_etf_em.py](akshare/fund/fund_etf_em.py)
- [akshare/fund/fund_etf_pcf.py](akshare/fund/fund_etf_pcf.py)
- [akshare/fund/fund_etf_sina.py](akshare/fund/fund_etf_sina.py)
- [akshare/fund/fund_etf_sse.py](akshare/fund/fund_etf_sse.py)
- [akshare/fund/fund_etf_szse.py](akshare/fund/fund_etf_szse.py)
- [akshare/fund/fund_etf_ths.py](akshare/fund/fund_etf_ths.py)
- [akshare/fund/fund_info_ths.py](akshare/fund/fund_info_ths.py)
- [akshare/fund/fund_init_ths.py](akshare/fund/fund_init_ths.py)
- [akshare/fund/fund_scale_szse.py](akshare/fund/fund_scale_szse.py)
- [akshare/futures/futures_hist_em.py](akshare/futures/futures_hist_em.py)
- [tests/test_fund_etf_pcf.py](tests/test_fund_etf_pcf.py)

</details>



## Purpose and Scope

This page documents the functions for retrieving Exchange-Traded Fund (ETF) and Listed Open-Ended Fund (LOF) market data. ETFs and LOFs are investment funds that trade on stock exchanges like regular stocks, distinguishing them from traditional open-ended funds that only trade at end-of-day net asset values (NAVs).

The functions covered here provide:
- Real-time market quotes (price, volume, turnover, premium/discount rates, and share scale).
- Historical daily price data with adjustment options.
- Intraday minute-level price data.
- Fund share scale, daily volume statistics, and Primary Market Creation/Redemption (PCF) lists from exchanges (SSE/SZSE).

For traditional open-ended fund NAV data, see [Open-ended and Money Market Funds](#4.4.2).

## System Overview

The ETF/LOF data retrieval system integrates multiple primary data sources (Eastmoney, Sina, SSE, SZSE, Tonghuashun) and provides unified pandas DataFrame outputs. Functions follow the naming convention `fund_{type}_{category}_{source}`.

### Code Entity Mapping

The following diagram maps the logical data categories to the specific implementation functions within the `akshare.fund` module.

```mermaid
graph TD
    subgraph "Real-time & Price Data"
        F_ETF_SPOT["fund_etf_spot_em()"]
        F_ETF_HIST["fund_etf_hist_sina()"]
        F_SINA_CAT["fund_etf_category_sina()"]
        F_THS_SPOT["fund_etf_spot_ths()"]
    end

    subgraph "PCF & Holdings Data"
        F_ETF_PCF["fund_etf_pcf()"]
        F_ETF_HOLD["fund_etf_holdings_tx()"]
    end

    subgraph "Exchange Scale Data"
        F_SSE_SCALE["fund_etf_scale_sse()"]
        F_SZSE_SCALE["fund_etf_scale_szse()"]
        F_SZSE_DAILY["fund_scale_daily_szse()"]
    end

    subgraph "Data Source APIs"
        EM_API["Eastmoney Push2 API"]
        SSE_API["SSE CommonQuery & ETFDown API"]
        SZSE_API["SZSE ShowReport & Static API"]
        SINA_API["Sina HQNode & hisdata_klc2 API"]
        TX_API["Tencent Quote API"]
    end

    F_ETF_SPOT --> EM_API
    F_SINA_CAT --> SINA_API
    F_ETF_HIST --> SINA_API
    F_THS_SPOT --> THS_API["THS Net Info API"]

    F_ETF_PCF --> SSE_API
    F_ETF_PCF --> SZSE_API
    F_ETF_HOLD --> F_ETF_PCF
    F_ETF_HOLD --> TX_API

    F_SSE_SCALE --> SSE_API
    F_SZSE_SCALE --> SZSE_API
    F_SZSE_DAILY --> SZSE_API
```

Sources: [akshare/fund/fund_etf_em.py:44-71](), [akshare/fund/fund_etf_sina.py:19-45](), [akshare/fund/fund_etf_pcf.py:100-141](), [akshare/fund/fund_scale_szse.py:28-83]()

## Real-time Market Data

### ETF Real-time Quotes (Eastmoney)
The function `fund_etf_spot_em` retrieves comprehensive real-time market data for all ETFs trading on Chinese exchanges using the Eastmoney `push2delay` API [akshare/fund/fund_etf_em.py:51-71]().

**Key Features:**
- **IOPV Tracking**: Includes `IOPV实时估值` (f441) and `基金折价率` (f402) [akshare/fund/fund_etf_em.py:108-109]().
- **Fund Flow**: Provides detailed order flow metrics like `主力净流入-净额` [akshare/fund/fund_etf_em.py:95-104]().
- **Pagination**: Uses `fetch_paginated_data` to handle large lists of fund results [akshare/fund/fund_etf_em.py:72]().

### Category-based Quotes (Sina & Tonghuashun)
- `fund_etf_category_sina`: Allows filtering by fund type: "封闭式基金" (Closed-end), "ETF基金", or "LOF基金" via Sina JSONP endpoints [akshare/fund/fund_etf_sina.py:17-45]().
- `fund_etf_spot_ths`: Retrieves daily net values and real-time ETF performance metrics from Tonghuashun financial data center [akshare/fund/fund_etf_ths.py:110-120]().

Sources: [akshare/fund/fund_etf_em.py:44-154](), [akshare/fund/fund_etf_sina.py:17-115](), [akshare/fund/fund_etf_ths.py:110-120]()

## Historical Price Data

Historical data functions support price adjustment for corporate actions. The adjustment logic typically handles splits and dividends to provide a continuous series.

### Adjustment Types
- **qfq (Forward)**: Adjusts historical prices relative to the current price.
- **hfq (Backward)**: Adjusts the current price relative to historical prices.

### ETF Historical Data (Sina)
The function `fund_etf_hist_sina` retrieves daily OHLCV data. It employs a specialized JavaScript decoder `hk_js_decode` to decrypt the response from Sina's servers (`klc_kl.js`) [akshare/fund/fund_etf_sina.py:118-136](). Additionally, `fund_etf_dividend_sina` extracts cumulative distributions from Sina hfq factor files [akshare/fund/fund_etf_sina.py:154-190]().

Sources: [akshare/fund/fund_etf_sina.py:118-190]()

## PCF Lists and Constituent Valuation

Primary Market Creation/Redemption (PCF) lists published daily by the Shanghai and Shenzhen stock exchanges detail the basket of securities required or permitted for subscription and redemption of ETFs.

### PCF Retrieval and Parsing (`fund_etf_pcf`)
The function `fund_etf_pcf(symbol)` automatically determines the exchange based on the ETF code prefix (`15` for SZSE, `5` for SSE), queries the respective exchange static documentation or reporting endpoint, and parses the XML structure via `_parse_pcf` [akshare/fund/fund_etf_pcf.py:109-141](). 
- Handles encoding fallbacks (`utf-8-sig` to `gb18030`).
- Normalizes XML namespaces and extracts metadata such as `NAVperCU` (申赎单位净值), `CashComponent` (现金差额), and component securities [akshare/fund/fund_etf_pcf.py:20-96]().

### Basket Valuation (`fund_etf_holdings_tx`)
The function `fund_etf_holdings_tx(symbol)` combines the PCF basket with batch Tencent real-time quotes (`_quote_prices`) and currency exchange rates to calculate the market value and percentage breakdown (`市值占比`) of each constituent security [akshare/fund/fund_etf_pcf.py:144-188]().

Sources: [akshare/fund/fund_etf_pcf.py:20-188](), [tests/test_fund_etf_pcf.py:1-210]()

## Fund Scale and Share Data

Tracking the "Scale" (number of shares) is critical for ETFs and LOFs to understand liquidity and capital flows.

### Exchange-Specific Scale Retrieval
1.  **SSE (Shanghai)**: `fund_etf_scale_sse(date)` queries the `COMMON_SSE_ZQPZ_ETFZL_XXPL_ETFGM_SEARCH_L` SQL ID via the SSE common query interface [akshare/fund/fund_etf_sse.py:13-33]().
2.  **SZSE (Shenzhen)**: `fund_etf_scale_szse()` retrieves the current ETF list and share counts in Excel format [akshare/fund/fund_etf_szse.py:16-38]().
3.  **SZSE Daily History**: `fund_scale_daily_szse(start_date, end_date, symbol)` provides historical share scale for ETF, LOF, or REITs by targeting the `scsj_fund_jjgm` catalog [akshare/fund/fund_scale_szse.py:28-83]().

### Data Flow: SZSE Scale Retrieval
The following diagram shows how AKShare interacts with the SZSE API to fetch and process fund scale Excel files.

```mermaid
sequenceDiagram
    participant U as User
    participant AK as fund_scale_daily_szse
    participant SZSE as fund.szse.cn (API)
    
    U->>AK: Call with start_date, end_date, symbol
    AK->>AK: Validate dates & map symbol ("ETF" -> "jjlb": "ETF")
    AK->>SZSE: GET /api/report/ShowReport?SHOWTYPE=xlsx&CATALOGID=scsj_fund_jjgm
    SZSE-->>AK: Binary Excel Content
    AK->>AK: pd.read_excel(io.BytesIO(r.content))
    AK->>AK: Clean column names ("基金规模(份)" -> "基金份额")
    AK->>AK: Format "基金代码" (zfill 6)
    AK-->>U: Return cleaned pd.DataFrame
```

Sources: [akshare/fund/fund_scale_szse.py:28-121](), [akshare/fund/fund_etf_szse.py:16-64]()

## Summary of Key Functions

| Function | Source | Type | Description |
| :--- | :--- | :--- | :--- |
| `fund_etf_spot_em` | Eastmoney | Real-time | 37 columns including IOPV and fund flow [akshare/fund/fund_etf_em.py:44]() |
| `fund_etf_hist_sina` | Sina | Historical | Daily OHLCV with JS decryption [akshare/fund/fund_etf_sina.py:118]() |
| `fund_etf_pcf` | SSE/SZSE | PCF | Daily creation/redemption component lists [akshare/fund/fund_etf_pcf.py:99]() |
| `fund_etf_holdings_tx` | Tencent | Valuation | Basket security valuation and weights [akshare/fund/fund_etf_pcf.py:163]() |
| `fund_etf_scale_sse` | SSE | Scale | Daily share counts for Shanghai ETFs [akshare/fund/fund_etf_sse.py:13]() |
| `fund_scale_daily_szse` | SZSE | Scale | Historical share scale for SZSE ETF/LOF/REITs [akshare/fund/fund_scale_szse.py:28]() |
| `fund_etf_spot_ths` | Tonghuashun | Real-time | ETF daily rates and quotes [akshare/fund/fund_etf_ths.py:110]() |

Sources: [akshare/fund/fund_etf_em.py:44](), [akshare/fund/fund_etf_sina.py:118](), [akshare/fund/fund_etf_pcf.py:99-163](), [akshare/fund/fund_etf_sse.py:13](), [akshare/fund/fund_scale_szse.py:28](), [akshare/fund/fund_etf_ths.py:110]()

## Implementation Details

### Data Cleaning and Validation Patterns
Most functions implement a standardized pipeline:
1.  **Renaming**: Mapping raw API keys to readable Chinese headers (`代码`, `名称`) [akshare/fund/fund_etf_em.py:73-113]().
2.  **Numeric Conversion**: Using `pd.to_numeric(..., errors='coerce')` to ensure mathematical compatibility [akshare/fund/fund_etf_em.py:155-177]().
3.  **Date Parsing**: Converting strings to `datetime.date` objects [akshare/fund/fund_scale_szse.py:105-107]().
4.  **XML/JSON Parsing Robustness**: `fund_etf_pcf` handles arbitrary namespace stripping via `node.tag = node.tag.rsplit('}', 1)[-1]` to ensure uniform parsing across exchange format shifts [akshare/fund/fund_etf_pcf.py:30-31]().

Sources: [akshare/fund/fund_etf_em.py:73-177](), [akshare/fund/fund_etf_pcf.py:20-96](), [akshare/fund/fund_scale_szse.py:88-121]()

---

