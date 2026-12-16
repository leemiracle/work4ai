<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Open-ended and Money Market Funds · fetched 2026-11-12 -->

# Open-ended and Money Market Funds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/crypto/crypto_bitcoin_cme.py](akshare/crypto/crypto_bitcoin_cme.py)
- [akshare/fund/fund_announcement_em.py](akshare/fund/fund_announcement_em.py)
- [akshare/fund/fund_aum_em.py](akshare/fund/fund_aum_em.py)
- [akshare/fund/fund_em.py](akshare/fund/fund_em.py)
- [akshare/fund/fund_etf_em.py](akshare/fund/fund_etf_em.py)
- [akshare/fund/fund_etf_sse.py](akshare/fund/fund_etf_sse.py)
- [akshare/fund/fund_etf_szse.py](akshare/fund/fund_etf_szse.py)
- [akshare/fund/fund_overview_em.py](akshare/fund/fund_overview_em.py)
- [akshare/futures/futures_hist_em.py](akshare/futures/futures_hist_em.py)

</details>



## Purpose and Scope

This page documents the retrieval of net asset value (NAV) data for open-ended funds, money market funds, asset under management (AUM), announcements, and financial management funds from Eastmoney (东方财富网) and other providers. These functions provide both real-time snapshots and complete historical data for fund performance analysis, subscriptions, and corporate actions.

For exchange-traded fund data (ETFs and LOFs), see [ETF and LOF Funds](#4.4.1). For fund holdings and portfolio data, see [Fund Holdings and Portfolio Analysis](#4.4.3).

## System Overview

AKShare provides primary interfaces for accessing open-ended and money market fund data, primarily sourced from Eastmoney's Tiantian Fund platform. The system distinguishes between fund categories, each with real-time and historical data endpoints.

### Natural Language to Code Entity Mapping: Fund Types

The following diagram maps the natural language concepts of fund categories to the specific code entities and data sources used in the library.

```mermaid
graph TB
    subgraph "Data Source Space"
        EM_WEB["fund.eastmoney.com<br/>Web Interface"]
        EM_API["api.fund.eastmoney.com<br/>API Backend"]
        EM_F10["fundf10.eastmoney.com<br/>Fund Archive"]
    end
    
    subgraph "Code Entity Space (akshare/fund/)"
        NAME_EM["fund_name_em()<br/>Basic fund list"]
        PURCHASE_EM["fund_purchase_em()<br/>Purchase/Redemption status"]
        OVERVIEW_EM["fund_overview_em()<br/>Fund profile / basic info"]
        AUM_EM["fund_aum_em()<br/>Fund AUM ranking"]
        ANNOUNCE_EM["fund_announcement_dividend_em()<br/>Fund dividends & reports"]
    end
    
    subgraph "Natural Language Space"
        CONCEPT1["'All Funds List'"]
        CONCEPT2["'Fund Purchase Status'"]
        CONCEPT3["'Fund Overview Profile'"]
        CONCEPT4["'Fund Company AUM'"]
        CONCEPT5["'Fund Announcements'"]
    end

    EM_WEB --> NAME_EM
    EM_WEB --> PURCHASE_EM
    EM_F10 --> OVERVIEW_EM
    EM_WEB --> AUM_EM
    EM_API --> ANNOUNCE_EM
    
    CONCEPT1 --- NAME_EM
    CONCEPT2 --- PURCHASE_EM
    CONCEPT3 --- OVERVIEW_EM
    CONCEPT4 --- AUM_EM
    CONCEPT5 --- ANNOUNCE_EM
```

Sources: [akshare/fund/fund_em.py:151-215](), [akshare/fund/fund_overview_em.py:16-39](), [akshare/fund/fund_aum_em.py:15-43](), [akshare/fund/fund_announcement_em.py:16-54]()

## Fund Basic Information and Purchase Status

Retrieving fund metadata and purchase/redemption operational constraints is essential for processing fund series.

### Purchase and Redemption Status
The `fund_purchase_em` function retrieves subscription, redemption status, and daily limits for open-ended and money market funds from Eastmoney `Data/Fund_JJJZ_Data.aspx` [akshare/fund/fund_em.py:158-165]().

- **Function**: `fund_purchase_em()` [akshare/fund/fund_em.py:151-157]()
- **Implementation**: It issues an HTTP GET request with parameters `t=8`, `page=1,50000`, `js=reData` [akshare/fund/fund_em.py:158-164](), parses the JSON-like text response [akshare/fund/fund_em.py:167](), and maps properties to a structured DataFrame containing columns like `基金代码`, `申购状态`, `赎回状态`, `购买起点`, and `日累计限定金额` [akshare/fund/fund_em.py:171-214]().

### Individual Fund Profile
The `fund_overview_em` function fetches the "Fund Archive" (基金档案) basic profile details for a specific fund code [akshare/fund/fund_overview_em.py:16-38]().

```mermaid
graph LR
    subgraph "Execution Flow"
        START["fund_overview_em(symbol)"] --> REQ["http.get(url)"]
        REQ --> PARSE["pd.read_html(StringIO(r.text))"]
        PARSE --> EXTRACT["Extract row[0]:row[1]<br/>from last HTML table"]
        EXTRACT --> OUT["DataFrame (Single Row Key-Value)"]
    end
```

Sources: [akshare/fund/fund_overview_em.py:16-39]()

## Open-ended Funds Data Retrieval

### Real-time Net Asset Values and Estimations
Open-ended fund values are tracked via daily index estimations and net asset value endpoints.

- **Data Updates**: Valuation data and announcements typically update between **16:00-23:00 Beijing time**.
- **Key Columns**: `基金代码`, `基金名称`, `单位净值`, `累计净值`, `日增长率`, `申购状态`, `赎回状态`.

Sources: [akshare/fund/fund_em.py:34-148]()

## Money Market Funds and Asset Under Management (AUM)

### Money Market Funds (MMF) Metrics
Money market funds report **万份收益** (income per 10,000 shares) and **7日年化收益率** (7-day annualized return), which are captured within the broader fund data grid interfaces like `fund_purchase_em()` [akshare/fund/fund_em.py:176]().

### Fund Company AUM and Market Scale
The library provides comprehensive scale and Asset Under Management (AUM) data via `akshare/fund/fund_aum_em.py` [akshare/fund/fund_aum_em.py:1-107]():
- `fund_aum_em()`: Fetches fund company AUM rankings, total management scale, total fund counts, and manager counts [akshare/fund/fund_aum_em.py:15-43]().
- `fund_aum_trend_em()`: Retrieves historical fund market total scale trend time-series charts [akshare/fund/fund_aum_trend_em.py:46-62]().
- `fund_aum_hist_em(year)`: Extracts historical AUM rankings broken down by fund types (股票型, 混合型, 债券型, 指数型, QDII, 货币型) [akshare/fund/fund_aum_em.py:65-96]().

Sources: [akshare/fund/fund_aum_em.py:15-96]()

## Fund Announcements and Corporate Actions

The library tracks fund announcements, dividends, regular reports, and personnel adjustments via `akshare/fund/fund_announcement_em.py` [akshare/fund/fund_announcement_em.py:1-146]().

### Data Flow: Fund Announcement Retrieval

```mermaid
sequenceDiagram
    participant U as User
    participant AK as fund_announcement_dividend_em / report_em
    participant EM as api.fund.eastmoney.com/f10/JJGG
    
    U->>AK: call(symbol="000001")
    AK->>EM: HTTP GET with fundcode, pageIndex=1, type=2/3/4
    EM-->>AK: JSON response containing Data array
    Note over AK: Parse DataFrame, sort by Announcement Date
    AK-->>U: Standardized announcement list DataFrame
```

Available announcement functions include:
- `fund_announcement_dividend_em(symbol)`: Retrieves dividend distribution and bonus share announcements (`type="2"`) [akshare/fund/fund_announcement_em.py:16-54]().
- `fund_announcement_report_em(symbol)`: Fetches regular periodic reports (`type="3"`) [akshare/fund/fund_announcement_em.py:57-95]().
- `fund_announcement_personnel_em(symbol)`: Accesses fund manager personnel adjustment announcements (`type="4"`) [akshare/fund/fund_announcement_em.py:98-136]().

Sources: [akshare/fund/fund_announcement_em.py:16-136]()

## Implementation Details: Data Standardization

AKShare applies standard transformations to raw fund data to ensure consistency across sources:

1.  **Type Conversion**: Columns such as `购买起点`, `日累计限定金额`, and `手续费` are normalized using `pd.to_numeric(..., errors="coerce")` [akshare/fund/fund_em.py:209-214]().
2.  **Date Parsing**: Fields like `下一开放日`, `成立时间`, and `公告日期` are converted to standard `datetime.date` objects via `.dt.date` [akshare/fund/fund_em.py:203-205](), [akshare/fund/fund_aum_em.py:42](), [akshare/fund/fund_announcement_em.py:53]().
3.  **JSON / JSONish Text Decoding**: For custom JavaScript payload responses, helper modules like `akshare/utils/jsonish.py` parse dictionaries stripped from wrapper variables [akshare/fund/fund_em.py:167]().

Sources: [akshare/fund/fund_em.py:167-214](), [akshare/fund/fund_aum_em.py:36-42](), [akshare/fund/fund_announcement_em.py:53]()

---

