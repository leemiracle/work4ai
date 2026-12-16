<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Fund Ratings and Performance Analysis · fetched 2026-11-12 -->

# Fund Ratings and Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fund/fund_rank_em.py](akshare/fund/fund_rank_em.py)
- [akshare/fund/fund_rating.py](akshare/fund/fund_rating.py)
- [akshare/futures/futures_index_sina.py](akshare/futures/futures_index_sina.py)
- [akshare/futures/futures_zh_sina.py](akshare/futures/futures_zh_sina.py)
- [akshare/stock/board/stock_board_concept_ths.py](akshare/stock/board/stock_board_concept_ths.py)
- [akshare/stock/board/stock_board_industry_ths.py](akshare/stock/board/stock_board_industry_ths.py)
- [akshare/stock/quote/stock_zh_ah_tx.py](akshare/stock/quote/stock_zh_ah_tx.py)

</details>



## Purpose and Scope

This page documents the fund rating and performance analysis data retrieval modules in AKShare. It covers functions that fetch multi-agency performance ratings, risk-adjusted returns, rankings, and historical evaluation metrics for mutual funds and open-ended funds from portals like Eastmoney.

For general fund net asset values and money market fund yields, see [Open-ended and Money Market Funds](#4.4.2). For asset allocation and portfolio holdings, see [Fund Holdings and Portfolio Analysis](#4.4.3).

## Rating Agency System Architecture

The fund rating and ranking system integrates evaluation models from multiple financial rating agencies and data providers, fetching raw data via HTTP requests handled by `akshare.utils.http` [akshare/fund/fund_rating.py:12]().

```mermaid
graph TB
    subgraph "External Data Providers"
        PortalAll["fund.eastmoney.com/data/fundrating.html"]
        PortalSH["fund.eastmoney.com/data/fundrating_3.html"]
        PortalZS["fund.eastmoney.com/data/fundrating_2.html"]
        RankEndpoint["fund.eastmoney.com/data/rankhandler.aspx"]
    end

    subgraph "Code Entity Space - akshare.fund"
        HttpCall["akshare.utils.http.get()"]
        FuncAll["akshare.fund.fund_rating.fund_rating_all()"]
        FuncSH["akshare.fund.fund_rating.fund_rating_sh()"]
        FuncZS["akshare.fund.fund_rating.fund_rating_zs()"]
        FuncRank["akshare.fund.fund_rank_em.fund_open_fund_rank_em()"]
    end

    subgraph "Standardized Output DataFrames"
        OutAll["Consolidated Ratings DataFrame"]
        OutSH["Shanghai Securities 3Y/5Y DataFrame"]
        OutZS["China Merchants 3Y DataFrame"]
        OutRank["Open Fund Ranking DataFrame"]
    end

    PortalAll --> HttpCall
    PortalSH --> HttpCall
    PortalZS --> HttpCall
    RankEndpoint --> HttpCall

    HttpCall --> FuncAll
    HttpCall --> FuncSH
    HttpCall --> FuncZS
    HttpCall --> FuncRank

    FuncAll --> OutAll
    FuncSH --> OutSH
    FuncZS --> OutZS
    FuncRank --> OutRank

    style HttpCall fill:#f9f9f9
    style FuncAll fill:#f9f9f9
    style FuncSH fill:#f9f9f9
    style FuncZS fill:#f9f9f9
    style FuncRank fill:#f9f9f9
```

**Sources:** [akshare/fund/fund_rating.py:1-376](), [akshare/fund/fund_rank_em.py:33-149]()

## Data Retrieval Functions

### fund_rating_all

The `fund_rating_all()` function retrieves a consolidated summary of fund ratings across all reporting agencies [akshare/fund/fund_rating.py:15-21]().

* **File Location:** `akshare/fund/fund_rating.py` [akshare/fund/fund_rating.py:15]()
* **Target URL:** `https://fund.eastmoney.com/data/fundrating.html` [akshare/fund/fund_rating.py:22]()
* **Implementation Details:** Utilizes `BeautifulSoup` to locate the script tag embedded inside the `div` with `id="fundinfo"`. It parses the JavaScript variable string containing pipe-delimited records (`|_`), constructs a raw `pandas.DataFrame`, assigns explicit column headers, and converts rating and fee metrics to numeric types [akshare/fund/fund_rating.py:23-88]().

**Sources:** [akshare/fund/fund_rating.py:15-89]()

### fund_rating_sh

The `fund_rating_sh()` function retrieves Shanghai Securities 3-year and 5-year fund ratings for a specific date [akshare/fund/fund_rating.py:91-100]().

* **File Location:** `akshare/fund/fund_rating.py` [akshare/fund/fund_rating.py:91]()
* **Parameters:** `date` (`str`, default `"20230630"`): Evaluation date in `YYYYMMDD` format [akshare/fund/fund_rating.py:92]().
* **Implementation Details:** Validates the requested date against available option values in the HTML `<select id="rqoptions">` dropdown element [akshare/fund/fund_rating.py:103-108](). Constructs the date-specific URL endpoint `https://fund.eastmoney.com/data/fundrating_3_{date}.html`, scrapes the script payload, and parses pipe-separated rating metrics [akshare/fund/fund_rating.py:110-123]().

**Sources:** [akshare/fund/fund_rating.py:91-187]()

### fund_rating_zs

The `fund_rating_zs()` function fetches China Merchants Securities fund evaluation ratings [akshare/fund/fund_rating.py:190-198]().

* **File Location:** `akshare/fund/fund_rating.py` [akshare/fund/fund_rating.py:190]()
* **Parameters:** `date` (`str`, default `"20230331"`): Target evaluation date [akshare/fund/fund_rating.py:194]().
* **Implementation Details:** Follows a validation and parsing pattern parallel to `fund_rating_sh()`, connecting to `https://fund.eastmoney.com/data/fundrating_2.html` to check valid dates before querying `https://fund.eastmoney.com/data/fundrating_2_{date}.html` [akshare/fund/fund_rating.py:199-210]().

**Sources:** [akshare/fund/fund_rating.py:190-376]()

### fund_open_fund_rank_em

The `fund_open_fund_rank_em()` function retrieves comprehensive open-ended fund rankings, multi-period returns, and net asset values from Eastmoney Data Center [akshare/fund/fund_rank_em.py:33-41]().

* **File Location:** `akshare/fund/fund_rank_em.py` [akshare/fund/fund_rank_em.py:33]()
* **Parameters:** `symbol` (`str`, default `"全部"`): Fund category choice among `{"全部", "股票型", "混合型", "债券型", "指数型", "QDII", "FOF"}` [akshare/fund/fund_rank_em.py:37]().
* **Implementation Details:** Sends GET requests to `https://fund.eastmoney.com/data/rankhandler.aspx` with parameters mapping fund types and sorting filters [akshare/fund/fund_rank_em.py:44-71](). Parses JSON response text containing comma-separated row arrays via `jsonish.loads()`, returning a structured performance ranking DataFrame [akshare/fund/fund_rank_em.py:78-148]().

**Sources:** [akshare/fund/fund_rank_em.py:33-149]()

## Data Processing Pipeline and JavaScript Decoding

Fund rating data is embedded inside JavaScript initialization blocks rather than clean HTML tables. AKShare employs a structured extraction pipeline to parse, clean, and cast these payloads into analysis-ready `pandas.DataFrame` objects.

```mermaid
graph LR
    subgraph "Data Extraction Pipeline"
        HTTP["http.get(url)<br/>[akshare/fund/fund_rating.py:23]()"]
        BS["BeautifulSoup(r.text)<br/>[akshare/fund/fund_rating.py:24]()"]
        Script["soup.find(div, id=fundinfo).find(script).string<br/>[akshare/fund/fund_rating.py:25]()"]
    end

    subgraph "String Parsing & Cleaning"
        SplitScript[".split('var')[N].split('=')[1]<br/>[akshare/fund/fund_rating.py:27-29]()"]
        Strip[".strip(';').strip('\"').strip('|')<br/>[akshare/fund/fund_rating.py:30-33]()"]
        SplitRows["[item.split('|') for item in ... split('|_')]<br/>[akshare/fund/fund_rating.py:26-34]()"]
    end

    subgraph "DataFrame Casting"
        DF["pd.DataFrame(data_content)<br/>[akshare/fund/fund_rating.py:36]()"]
        Numeric["pd.to_numeric(..., errors='coerce')<br/>[akshare/fund/fund_rating.py:81-88]()"]
    end

    HTTP --> BS
    BS --> Script
    Script --> SplitScript
    SplitScript --> Strip
    Strip --> SplitRows
    SplitRows --> DF
    DF --> Numeric

    style HTTP fill:#f9f9f9
    style BS fill:#f9f9f9
    style Script fill:#f9f9f9
    style SplitScript fill:#f9f9f9
    style Strip fill:#f9f9f9
    style SplitRows fill:#f9f9f9
    style DF fill:#f9f9f9
    style Numeric fill:#f9f9f9
```

**Sources:** [akshare/fund/fund_rating.py:23-88]()

## Summary of Performance and Rating Interfaces

| Function Name | Source Portal | Primary Target | Key Parameters | Output Metrics |
| :--- | :--- | :--- | :--- | :--- |
| `fund_rating_all()` [akshare/fund/fund_rating.py:15]() | Eastmoney | Consolidated Ratings | None | Multi-agency stars, 5-star count, fees [akshare/fund/fund_rating.py:37-65]() |
| `fund_rating_sh()` [akshare/fund/fund_rating.py:91]() | Eastmoney | Shanghai Securities | `date` [akshare/fund/fund_rating.py:92]() | 3Y/5Y ratings, period change, returns [akshare/fund/fund_rating.py:133-142]() |
| `fund_rating_zs()` [akshare/fund/fund_rating.py:190]() | Eastmoney | China Merchants | `date` [akshare/fund/fund_rating.py:194]() | 3Y ratings, unit NAV, period returns [akshare/fund/fund_rating.py:231-238]() |
| `fund_open_fund_rank_em()` [akshare/fund/fund_rank_em.py:33]() | Eastmoney | Open Fund Ranks | `symbol` [akshare/fund/fund_rank_em.py:37]() | NAV, daily growth, 1w/1m/3m/1y returns [akshare/fund/fund_rank_em.py:90-101]() |
| `fund_exchange_rank_em()` [akshare/fund/fund_rank_em.py:151]() | Eastmoney | Exchange-traded Funds | None | ETF/LOF NAV, accumulation, returns [akshare/fund/fund_rank_em.py:189-200]() |

**Sources:** [akshare/fund/fund_rating.py:15-376](), [akshare/fund/fund_rank_em.py:33-232]()

---

