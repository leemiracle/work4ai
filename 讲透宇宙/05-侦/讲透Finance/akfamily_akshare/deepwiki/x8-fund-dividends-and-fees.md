<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Fund Dividends and Fees · fetched 2026-11-12 -->

# Fund Dividends and Fees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/bank/bank_cbirc_2020.py](akshare/bank/bank_cbirc_2020.py)
- [akshare/fund/fund_fee_em.py](akshare/fund/fund_fee_em.py)
- [akshare/fund/fund_fhsp_em.py](akshare/fund/fund_fhsp_em.py)
- [akshare/fund/fund_xq.py](akshare/fund/fund_xq.py)
- [akshare/registry.py](akshare/registry.py)
- [akshare/stock/quote/stock_basic_info_xq.py](akshare/stock/quote/stock_basic_info_xq.py)
- [akshare/stock/quote/stock_info_em.py](akshare/stock/quote/stock_info_em.py)
- [akshare/stock/quote/stock_xq.py](akshare/stock/quote/stock_xq.py)

</details>



## Purpose and Scope

This page documents the fund dividend distribution and fee structure data retrieval capabilities in AKShare. This module provides programmatic access to:

- **Dividend Distribution History**: Cash dividends paid by mutual funds and ETFs, including rights registration dates, ex-dividend dates, and payment dates [akshare/fund/fund_fhsp_em.py:18-109]().
- **Fund Splits and Conversions**: Share splits, downward/upward conversions that alter fund unit structures [akshare/fund/fund_fhsp_em.py:112-199]().
- **Dividend Rankings**: Cumulative dividend payout performance rankings across funds [akshare/fund/fund_fhsp_em.py:202-220]().
- **Transaction Fee Structures**: Front-end/back-end subscription fees, redemption fees, and operating expenses (management and custodian fees) with tiered rate discounts [akshare/fund/fund_fee_em.py:19-121]().

Sources: [akshare/fund/fund_fhsp_em.py:1-220](), [akshare/fund/fund_fee_em.py:1-121]()

## System Architecture

The fund dividends and fees module extracts and parses data primarily from Eastmoney (`fund.eastmoney.com` and `fundf10.eastmoney.com`). The architecture relies on robust string evaluations (`ast.literal_eval`) of embedded JavaScript data payloads and BeautifulSoup HTML table scraping.

### Logic Flow and Entity Mapping

The following diagram bridges natural language financial concepts to their corresponding code entities within `akshare/fund/`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        DIV_HIST["Dividend Distribution History"]
        SPLIT_HIST["Fund Split / Conversion"]
        DIV_RANK["Cumulative Dividend Ranking"]
        FEE_STRUCT["Subscription, Redemption & Operating Fees"]
    end

    subgraph "Code Entity Space (akshare/fund/)"
        F1["fund_fh_em()"]
        F2["fund_cf_em()"]
        F3["fund_fh_rank_em()"]
        F4["fund_fee_em()"]
    end

    subgraph "Upstream Data Sources"
        EM_API["Eastmoney Data Interface<br/>(fund.eastmoney.com/Data/funddataIndex_Interface.aspx)"]
        EM_F10["Eastmoney F10 Archive<br/>(fundf10.eastmoney.com/jjfl_symbol.html)"]
    end

    DIV_HIST -.-> F1
    SPLIT_HIST -.-> F2
    DIV_RANK -.-> F3
    FEE_STRUCT -.-> F4

    F1 & F2 & F3 --> EM_API
    F4 --> EM_F10
```

Sources: [akshare/fund/fund_fhsp_em.py:18-220](), [akshare/fund/fund_fee_em.py:19-121]()

## Fund Dividend Distribution

### Function: `fund_fh_em()`

The function `ak.fund_fh_em()` retrieves annual fund dividend distribution records from Eastmoney [akshare/fund/fund_fhsp_em.py:18-24]().

**Input Parameters**:
- `year` (`str`): Query year, e.g., `"2025"` [akshare/fund/fund_fhsp_em.py:19]()
- `typ` (`str`): Fund type filter (empty string for all, or choices like `"指数型-股票"`, `"混合型-偏股"`, `"债券型-长债"`, etc.) [akshare/fund/fund_fhsp_em.py:30-33]()
- `rank` (`str`): Sorting field, choice of `{"BZDM", "ABBNAME", "DJR", "FSRQ", "FHFCZ", "FFR"}` [akshare/fund/fund_fhsp_em.py:35-36]()
- `sort` (`str`): Sorting direction `{"asc", "desc"}` [akshare/fund/fund_fhsp_em.py:38]()
- `page` (`int`): Page number to query; `-1` requests all pages with automatic pagination and `tqdm` progress bars [akshare/fund/fund_fhsp_em.py:40]().

**Implementation Details**:
1. Issues an HTTP GET request to `https://fund.eastmoney.com/Data/funddataIndex_Interface.aspx` with `dt="8"` [akshare/fund/fund_fhsp_em.py:53-63]().
2. Parses the response text using `ast.literal_eval` to extract nested lists between `[[` and `;var jjfh_jjgs` [akshare/fund/fund_fhsp_em.py:47-51]().
3. Formats date columns (`权益登记日`, `除息日期`, `分红发放日`) into `datetime.date` objects and ensures numeric casting for dividend values (`分红`) [akshare/fund/fund_fhsp_em.py:105-108]().

### Dividend Timeline Workflow

```mermaid
graph LR
    REG["Rights Registration Date<br/>(权益登记日)"] --> EX["Ex-Dividend Date<br/>(除息日期)"]
    EX --> PAY["Payment Date<br/>(分红发放日)"]
    
    subgraph "Timeline Execution in fund_fh_em()"
        REG -->|"Parse str to datetime.date"| OUT1["Cleaned DataFrame"]
        EX -->|"Parse str to datetime.date"| OUT1
        PAY -->|"Parse str to datetime.date"| OUT1
    end
```

Sources: [akshare/fund/fund_fhsp_em.py:47-108]()

## Fund Splits and Conversions

### Function: `fund_cf_em()`

The function `ak.fund_cf_em()` retrieves fund split and conversion records (such as downward/upward conversions or unit splits) [akshare/fund/fund_fhsp_em.py:112-137]().

**Input Parameters**:
- `year` (`str`): Query year [akshare/fund/fund_fhsp_em.py:113]()
- `typ` (`str`): Fund type filter [akshare/fund/fund_fhsp_em.py:124-126]()
- `rank` (`str`): Sorting field `{"BZDM", "ABBNAME", "FSRQ", "FHFCZ"}` [akshare/fund/fund_fhsp_em.py:128-129]()
- `sort` (`str`): `{"asc", "desc"}` [akshare/fund/fund_fhsp_em.py:131]()
- `page` (`int`): Page index, `-1` for all pages [akshare/fund/fund_fhsp_em.py:133-134]()

**Implementation Details**:
- Requests data with `dt="9"` from the Eastmoney index interface [akshare/fund/fund_fhsp_em.py:147-156]().
- Extracts split conversion date, type, and conversion ratio per share [akshare/fund/fund_fhsp_em.py:189-191]().

Sources: [akshare/fund/fund_fhsp_em.py:112-199]()

## Fund Fee Structures

### Function: `fund_fee_em()`

The function `ak.fund_fee_em()` extracts detailed purchase, redemption, and operating cost schedules from Eastmoney Fund F10 profile pages (`https://fundf10.eastmoney.com/jjfl_{symbol}.html`) [akshare/fund/fund_fee_em.py:19-30]().

**Input Parameters**:
- `symbol` (`str`): 6-digit fund code, e.g., `"015641"` [akshare/fund/fund_fee_em.py:19]()
- `indicator` (`str`): Target fee or rule table, choice of `{"交易状态", "申购与赎回金额", "交易确认日", "运作费用", "认购费率（前端）", "认购费率（后端）", "申购费率（前端）", "赎回费率"}` [akshare/fund/fund_fee_em.py:25]()

### Fee Parsing Architecture

```mermaid
graph TD
    subgraph "HTTP & HTML Parsing"
        REQ["http.get(jjfl_symbol.html)"] --> BS["BeautifulSoup(html.parser)"]
        BS --> FIND["Find all 'h4' with class 't'"]
    end

    subgraph "Table Extraction & Normalization"
        FIND --> MATCH{Match Indicator}
        MATCH -->|申购与赎回金额| CONCAT["Concatenate table[0] and table[1]"]
        MATCH -->|认购/申购费率| SPLIT["Split '原费率|天天基金优惠费率'"]
        MATCH -->|运作费用/交易状态| RAW["Extract HTML table via StringIO"]
    end
```

Sources: [akshare/fund/fund_fee_em.py:30-121]()

## Data Update Frequency and Limitations

| Data Type | Source Endpoint | Update Frequency | Key Parsing Mechanism |
|-----------|----------------|------------------|------------------------|
| Fund Dividends (`fund_fh_em`) | Eastmoney Index Interface (`dt=8`) | Daily / Annual | `ast.literal_eval` on JS payload |
| Fund Splits (`fund_cf_em`) | Eastmoney Index Interface (`dt=9`) | As announced | `ast.literal_eval` on JS payload |
| Fund Fees (`fund_fee_em`) | Eastmoney F10 Archive | Static / Periodic | `BeautifulSoup` + `pd.read_html` |

**Limitations**:
- **DOM Dependencies**: `fund_fee_em` relies strictly on HTML tag structure (`h4.t` elements and adjacent tables) on Eastmoney F10 pages. Upstream web layout modifications can affect parsing stability [akshare/fund/fund_fee_em.py:34-40]().
- **Pagination Overhead**: Requesting `page=-1` for historical dividend or split datasets triggers sequential page iteration via `tqdm`, which may incur network latency for large multi-page queries [akshare/fund/fund_fhsp_em.py:65-74]().

Sources: [akshare/fund/fund_fhsp_em.py:1-220](), [akshare/fund/fund_fee_em.py:1-121]()

---

