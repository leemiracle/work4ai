<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Market Summaries and Rankings · fetched 2026-11-12 -->

# Market Summaries and Rankings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/stock/board/stock_board_concept_em.py](akshare/stock/board/stock_board_concept_em.py)
- [akshare/stock/board/stock_board_industry_em.py](akshare/stock/board/stock_board_industry_em.py)
- [docs/data/macro/macro_china.md](docs/data/macro/macro_china.md)
- [docs/data/macro/macro_global.md](docs/data/macro/macro_global.md)
- [docs/data/macro/macro_other.md](docs/data/macro/macro_other.md)
- [docs/data/macro/macro_usa.md](docs/data/macro/macro_usa.md)
- [docs/data/stock/stock_board.md](docs/data/stock/stock_board.md)
- [docs/data/stock/stock_finance.md](docs/data/stock/stock_finance.md)
- [docs/data/stock/stock_flow.md](docs/data/stock/stock_flow.md)
- [docs/data/stock/stock_holder.md](docs/data/stock/stock_holder.md)

</details>



## Purpose and Scope

This document covers the retrieval and standardization of market-level statistical data, stock popularity metrics, and transactional event summaries like Dragon-Tiger lists in AKShare. Market summaries provide aggregated views of entire exchanges (SSE/SZSE), including trading volumes, market capitalization, and sector performance. Rankings track individual stock popularity and significant institutional movements.

This page focuses on **aggregate market statistics, popularity rankings, and Dragon-Tiger lists**. For individual stock data retrieval, see [Real-time Market Quotes](). For fundamental analysis metrics, see [Financial Statements and Fundamentals]().

## System Architecture

Market summaries and rankings are organized into three primary data streams: **official exchange statistics** (SSE/SZSE), **investor sentiment metrics** (Eastmoney/Baidu), and **significant transaction reports** (Dragon-Tiger lists from Eastmoney).

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        SSE["SSE Official API<br/>query.sse.com.cn"]
        SZSE["SZSE Official API<br/>www.szse.cn/api"]
        EM_RANK["Eastmoney Ranking API<br/>emappdata.eastmoney.com"]
        EM_LHB["Eastmoney LHB API<br/>datacenter-web.eastmoney.com"]
        BAIDU["Baidu Gushitong<br/>finance.pae.baidu.com"]
    end
    
    subgraph "AKShare Module: stock_summary.py"
        SSE_SUMMARY["stock_sse_summary()"]
        SZSE_SUMMARY["stock_szse_summary()"]
        SZSE_AREA["stock_szse_area_summary()"]
        SZSE_SECTOR["stock_szse_sector_summary()"]
    end
    
    subgraph "AKShare Module: stock_hot_rank_em.py"
        RANK_LIST["stock_hot_rank_em()"]
        RANK_DETAIL["stock_hot_rank_detail_em()"]
        RANK_REALTIME["stock_hot_rank_detail_realtime_em()"]
    end

    subgraph "AKShare Module: stock_lhb_em.py"
        LHB_DETAIL["stock_lhb_detail_em()"]
        LHB_STAT["stock_lhb_stock_statistic_em()"]
    end
    
    subgraph "Output Format"
        DF["pandas.DataFrame<br/>Chinese column names"]
    end
    
    SSE --> SSE_SUMMARY
    SZSE --> SZSE_SUMMARY
    SZSE --> SZSE_AREA
    SZSE --> SZSE_SECTOR
    EM_RANK --> RANK_LIST
    EM_RANK --> RANK_DETAIL
    EM_RANK --> RANK_REALTIME
    EM_LHB --> LHB_DETAIL
    EM_LHB --> LHB_STAT
    BAIDU --> BAIDU_HOT["stock_hot_search_baidu()"]
    
    SSE_SUMMARY --> DF
    SZSE_SUMMARY --> DF
    RANK_LIST --> DF
    LHB_DETAIL --> DF
    BAIDU_HOT --> DF
```

Sources: [akshare/stock/stock_summary.py:1-9](), [akshare/stock/stock_hot_rank_em.py:1-7](), [akshare/stock_feature/stock_lhb_em.py:1-7](), [akshare/stock/stock_hot_search_baidu.py:1-7]()

## Market Summary Functions

### Shanghai Stock Exchange (SSE)

#### Overview Statistics

The `stock_sse_summary()` function retrieves the latest market overview from the Shanghai Stock Exchange, covering both main board and STAR Market (科创板).

**Function Signature:**
```python
def stock_sse_summary() -> pd.DataFrame
```

**Data Source:** `http://query.sse.com.cn/commonQuery.do` with `sqlId=COMMON_SSE_SJ_GPSJ_GPSJZM_TJSJ_L` [akshare/stock/stock_summary.py:205-207]().

**Key Metrics Returned:**
- 流通股本 (Circulating shares in 100M)
- 总市值 (Total market cap in 100M CNY)
- 平均市盈率 (Average P/E ratio)
- 上市公司 (Number of listed companies)
- 上市股票 (Number of listed stocks)
- 流通市值 (Circulating market cap in 100M CNY)
- 总股本 (Total shares in 100M)

Sources: [akshare/stock/stock_summary.py:198-237](), [docs/data/stock/stock.md:9-19]()

### Shenzhen Stock Exchange (SZSE)

#### Security Category Statistics

The `stock_szse_summary()` function retrieves categorized market statistics from SZSE via Excel report exports.

**Function Signature:**
```python
def stock_szse_summary(date: str = "20240830") -> pd.DataFrame
```

**Data Source:** `http://www.szse.cn/api/report/ShowReport` with `CATALOGID=1803_sczm` and `TABKEY=tab1` [akshare/stock/stock_summary.py:28-32]().

Sources: [akshare/stock/stock_summary.py:19-47](), [docs/data/stock/stock.md:19]()

#### Regional Trading Rankings

The `stock_szse_area_summary()` function provides provincial/regional trading volume rankings. Starting in 2025, the schema includes preferred stocks and options [akshare/stock/stock_summary.py:92-103]().

**Function Signature:**
```python
def stock_szse_area_summary(date: str = "202203") -> pd.DataFrame
```

Sources: [akshare/stock/stock_summary.py:50-104](), [docs/data/stock/stock.md:19]()

#### Sector Trading Statistics

The `stock_szse_sector_summary()` function retrieves industry sector performance data by scraping monthly periodical indexes [akshare/stock/stock_summary.py:120-144]().

**Function Signature:**
```python
def stock_szse_sector_summary(symbol: str = "当月", date: str = "202501") -> pd.DataFrame
```

Sources: [akshare/stock/stock_summary.py:107-195](), [docs/data/stock/stock.md:19]()

## Stock Popularity Rankings

### Eastmoney Popularity List

The `stock_hot_rank_em()` function retrieves the top 100 most popular stocks based on forum activity.

**Function Signature:**
```python
def stock_hot_rank_em() -> pd.DataFrame
```

**Implementation Detail:** It first calls `getAllCurrentList` to get rankings [akshare/stock/stock_hot_rank_em.py:20-30](), then maps SZ/SH prefixes to `secids` (e.g., `0.` for SZ, `1.` for SH) to fetch price data from the `ulist.np/get` API [akshare/stock/stock_hot_rank_em.py:32-45]().

Sources: [akshare/stock/stock_hot_rank_em.py:13-65]()

### Baidu Hot Search Stocks

The `stock_hot_search_baidu()` function retrieves trending stocks from Baidu Gushitong.

**Function Signature:**
```python
def stock_hot_search_baidu(symbol: str = "A股", date: str = "20250616", time: str = "今日") -> pd.DataFrame
```

**Parameters:**
- `symbol`: Choice of `{"全部", "A股", "港股", "美股"}` [akshare/stock/stock_hot_search_baidu.py:21]().
- `time`: Choice of `{"今日", "1小时"}` [akshare/stock/stock_hot_search_baidu.py:25]().

Sources: [akshare/stock/stock_hot_search_baidu.py:15-70]()

## Dragon-Tiger List (LHB)

Dragon-Tiger lists (龙虎榜) detail significant trading activity by institutional and high-net-worth "sales departments" (营业部).

### Detail Retrieval

The `stock_lhb_detail_em()` function fetches the comprehensive list of stocks appearing on the Dragon-Tiger list for a date range.

**Function Signature:**
```python
def stock_lhb_detail_em(start_date: str = "20230403", end_date: str = "20230417") -> pd.DataFrame
```

**Implementation:** It paginates through the `RPT_DAILYBILLBOARD_DETAILSNEW` report [akshare/stock_feature/stock_lhb_em.py:35-49]().

**Key Output Columns:**
- `龙虎榜净买额`: Net buy amount on the list.
- `机构买入净额`: Net institutional buy amount.
- `上榜原因`: The specific rule triggered for inclusion (e.g., 20% price deviation).

Sources: [akshare/stock_feature/stock_lhb_em.py:14-134]()

### Stock Statistics

The `stock_lhb_stock_statistic_em()` function aggregates how many times a stock has appeared on the list over a specific period.

**Function Signature:**
```python
def stock_lhb_stock_statistic_em(symbol: str = "近一月") -> pd.DataFrame
```

**Parameters:** `symbol` can be `{"近一月", "近三月", "近六月", "近一年"}` [akshare/stock_feature/stock_lhb_em.py:141-142]().

Sources: [akshare/stock_feature/stock_lhb_em.py:137-223]()

## Data Standardization

### Mapping Natural Language to Code Entities

```mermaid
graph LR
    subgraph "Market Concepts"
        S1["SSE Summary"]
        S2["SZSE Regional"]
        S3["Popularity Rank"]
        S4["LHB Details"]
    end

    subgraph "Code Entities (Functions)"
        F1["stock_sse_summary()"]
        F2["stock_szse_area_summary()"]
        F3["stock_hot_rank_em()"]
        F4["stock_lhb_detail_em()"]
    end

    subgraph "Data Structures"
        D1["pd.DataFrame<br/>(Columns: 项目, 股票, 主板)"]
        D2["pd.DataFrame<br/>(Columns: 地区, 总交易额)"]
        D3["pd.DataFrame<br/>(Columns: 当前排名, 股票名称)"]
        D4["pd.DataFrame<br/>(Columns: 龙虎榜净买额, 上榜原因)"]
    end

    S1 --> F1 --> D1
    S2 --> F2 --> D2
    S3 --> F3 --> D3
    S4 --> F4 --> D4
```

Sources: [akshare/stock/stock_summary.py:198](), [akshare/stock/stock_summary.py:50](), [akshare/stock/stock_hot_rank_em.py:13](), [akshare/stock_feature/stock_lhb_em.py:14]()

### Numeric and Date Processing Pipeline

Functions typically perform the following transformations:
1. **Request**: Use `requests.get` or `requests.post` with specific `params` or `json` payloads [akshare/stock/stock_hot_rank_em.py:28]().
2. **Parsing**: Use `pd.read_excel` for SZSE data [akshare/stock/stock_summary.py:39]() or `r.json()` for EM data [akshare/stock_feature/stock_lhb_em.py:45]().
3. **Cleaning**: Remove commas from numeric strings [akshare/stock/stock_summary.py:41]().
4. **Coercion**: Use `pd.to_numeric(..., errors="coerce")` to handle non-numeric data [akshare/stock/stock_summary.py:43-46]().
5. **Date Conversion**: Use `pd.to_datetime(...).dt.date` for report dates [akshare/stock_feature/stock_lhb_em.py:114]().

Sources: [akshare/stock/stock_summary.py:36-47](), [akshare/stock_feature/stock_lhb_em.py:114-133]()

## Usage Examples

### Fetching Market Totals
```python
import akshare as ak
# Shanghai Market Overview
sse_df = ak.stock_sse_summary()
# Shenzhen Regional Ranking for 2024
szse_area_df = ak.stock_szse_area_summary(date="202412")
```
Sources: [docs/data/stock/stock.md:19](), [docs/data/stock/stock.md:19]()

### Popularity and Dragon-Tiger Analysis
```python
# Top 100 Popular stocks
hot_df = ak.stock_hot_rank_em()
# Baidu Hot Search for A-shares
baidu_df = ak.stock_hot_search_baidu(symbol="A股")
# Dragon-Tiger list for specific period
lhb_df = ak.stock_lhb_detail_em(start_date="20230403", end_date="20230417")
```
Sources: [akshare/stock/stock_hot_rank_em.py:201-202](), [akshare/stock/stock_hot_search_baidu.py:74-77](), [akshare/stock_feature/stock_lhb_em.py:14-16]()

---

