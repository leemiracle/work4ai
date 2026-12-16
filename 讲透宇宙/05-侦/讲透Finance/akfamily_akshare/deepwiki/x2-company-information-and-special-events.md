<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Company Information and Special Events · fetched 2026-11-12 -->

# Company Information and Special Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/bank/bank_cbirc_2020.py](akshare/bank/bank_cbirc_2020.py)
- [akshare/fund/fund_fhsp_em.py](akshare/fund/fund_fhsp_em.py)
- [akshare/fund/fund_xq.py](akshare/fund/fund_xq.py)
- [akshare/registry.py](akshare/registry.py)
- [akshare/stock/quote/stock_basic_info_xq.py](akshare/stock/quote/stock_basic_info_xq.py)
- [akshare/stock/quote/stock_info_em.py](akshare/stock/quote/stock_info_em.py)
- [akshare/stock/quote/stock_xq.py](akshare/stock/quote/stock_xq.py)
- [docs/data/stock/stock_issue.md](docs/data/stock/stock_issue.md)
- [docs/data/stock/stock_other.md](docs/data/stock/stock_other.md)
- [docs/data/stock/stock_research.md](docs/data/stock/stock_research.md)

</details>



## Purpose and Scope

This document covers the retrieval of company-level information and special corporate events for publicly traded stocks. This includes:

- **Company Profiles**: Basic information, industry classification, management details across multiple markets (A-shares, US, HK).
- **Shareholder Data**: Top shareholder lists, ownership structure changes.
- **Margin Trading**: Financing and securities lending data, margin ratios, and exchange-specific summaries (SSE, SZSE).
- **Restricted Share Releases**: Lock-up expirations, unlock schedules, and shareholder participation.
- **Corporate Actions**: IPO details, additional issuances, rights issues, and announcements.
- **Dividend Distributions**: Cash dividends, stock dividends, distribution history for CN, HK, and US markets.
- **Market Evaluations**: Stock comments, comprehensive scores, and institutional participation.
- **Industry Comparisons**: Peer analysis, growth metrics, valuation comparisons.

For real-time stock quotes and historical price data, see [Real-time Market Quotes](#4.1.1) and [Historical Price Data](#4.1.2). For financial statement data, see [Financial Statements and Fundamentals](#4.1.3).

## System Architecture

The company information and special events subsystem integrates data from multiple primary sources: Eastmoney (东方财富), Sina Finance (新浪财经), Xueqiu (雪球), CNINFO (巨潮资讯), and the Shanghai/Shenzhen Stock Exchanges (上交所/深交所).

### Data Source Integration

```mermaid
graph TB
    subgraph "User Access Layer"
        USER["User Application"]
    end
    
    subgraph "Company Information Functions"
        EM_INFO["stock_individual_info_em()"]
        XQ_INFO_CN["stock_individual_basic_info_xq()"]
        XQ_INFO_US["stock_individual_basic_info_us_xq()"]
        XQ_INFO_HK["stock_individual_basic_info_hk_xq()"]
    end
    
    subgraph "Corporate Events & Dividends"
        CNINFO_DIV["stock_dividend_cninfo()"]
        EM_NOTICE["stock_notice_report()"]
    end
    
    subgraph "Margin & Restricted Functions"
        MARGIN_SZ["stock_margin_szse()"]
        GPZY_EM["stock_gpzy_profile_em()"]
    end
    
    subgraph "External Data Sources"
        EM["Eastmoney API<br/>datacenter-web.eastmoney.com"]
        XQ["Xueqiu API<br/>stock.xueqiu.com"]
        SZSE["Shenzhen Stock Exchange<br/>szse.cn"]
        CNINFO["CNINFO API<br/>webapi.cninfo.com.cn"]
    end
    
    USER --> XQ_INFO_CN
    USER --> CNINFO_DIV
    USER --> MARGIN_SZ
    USER --> EM_NOTICE
    
    XQ_INFO_CN --> XQ
    CNINFO_DIV --> CNINFO
    MARGIN_SZ --> SZSE
    EM_NOTICE --> EM
    EM_INFO --> EM
    GPZY_EM --> EM
```

**Sources:** [akshare/stock/quote/stock_basic_info_xq.py:19-140](), [akshare/stock/quote/stock_info_em.py:14-64]()

### Function-to-Data Entity Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        F1["stock_individual_basic_info_xq"]
        F2["stock_individual_info_em"]
        F3["stock_notice_report"]
        F4["stock_gpzy_profile_em"]
    end
    
    subgraph "Natural Language Space"
        D1["Company Profile<br/>(Management, Business Scope)"]
        D2["Stock Basic Info<br/>(Industry, Total Shares, Market Cap)"]
        D3["Corporate Notices<br/>(Financial Reports, Risk)"]
        D4["Equity Pledge Profile<br/>(Pledge Ratio, Market Cap)"]
    end
    
    F1 --- D1
    F2 --- D2
    F3 --- D3
    F4 --- D4
```

**Sources:** [akshare/stock/quote/stock_basic_info_xq.py:82-140](), [akshare/stock/quote/stock_info_em.py:14-64]()

## Company Basic Information

### Xueqiu Source (Global)

Xueqiu provides comprehensive profiles including organizational details, business scope, and management information across multiple exchanges.

**Functions:**
- `stock_individual_basic_info_xq(symbol, token=None)`: A-Shares [akshare/stock/quote/stock_basic_info_xq.py:82-99]()
- `stock_individual_basic_info_us_xq(symbol, token=None)`: US Stocks [akshare/stock/quote/stock_basic_info_xq.py:102-120]()
- `stock_individual_basic_info_hk_xq(symbol, token=None)`: HK Stocks [akshare/stock/quote/stock_basic_info_xq.py:122-140]()

**Authentication:** Uses the `xq_a_token` constant from `akshare.stock.cons`. The token is injected into the request cookie [akshare/stock/quote/stock_basic_info_xq.py:36-41]().

**Returns:** A DataFrame with `item` and `value` columns [akshare/stock/quote/stock_basic_info_xq.py:65-79]().

### Eastmoney Source

**Function:**
- `stock_individual_info_em(symbol)`: Retrieves individual stock basic metrics including industry, total shares, float shares, and listing date from Eastmoney `push2.eastmoney.com/api/qt/stock/get` [akshare/stock/quote/stock_info_em.py:14-37]().

**Sources:** [akshare/stock/quote/stock_info_em.py:1-64](), [akshare/stock/quote/stock_basic_info_xq.py:1-156]()

## Corporate Actions and Notices

### Corporate Notices

The notice report functions retrieve announcements categorized by type (e.g., Financial Reports, Risk Warnings) from data centers.

**Report Types Supported:**
- Major events, financial reports, financing announcements, risk warnings, asset restructuring, information changes, shareholding changes.

### Dividend Distributions

Comprehensive dividend records and bonus distributions are fetched via specialized interfaces such as `fund_fh_em` for funds [akshare/fund/fund_fh_em.py:18-109]() and dedicated CNINFO/Eastmoney equity endpoints.

**Sources:** [akshare/fund/fund_fh_em.py:1-110]()

## Margin Trading and Equity Pledges

### Regulatory Enforcement and Disclosures

Detailed regulatory actions and administrative penalties (such as those from the NFRA / CBIRC) track special governance events and disciplinary actions against corporate and financial entities [akshare/bank/bank_cbirc_2020.py:114-187]().

**Functions:**
- `bank_fjcf_table_detail(page, item, begin)`: Retrieves regulatory enforcement details and public disclosure tables [akshare/bank/bank_cbirc_2020.py:114-187]().

**Sources:** [akshare/bank/bank_cbirc_2020.py:23-189]()

## Data Processing Standards

Functions in this module follow a standardized transformation pipeline:

1.  **Request Construction**: Dynamic parameter mapping and URL formatting for endpoint queries.
2.  **Pagination**: Automated page looping using `total_page` calculations or `tqdm` progress bars [akshare/fund/fund_fh_em.py:65-74](), [akshare/bank/bank_cbirc_2020.py:101-108]().
3.  **Type Conversion**:
    - Dates: Converted via `pd.to_datetime(...).dt.date` [akshare/fund/fund_fh_em.py:105-107]().
    - Numeric: Safely coercing string metrics with `pd.to_numeric` [akshare/fund/fund_fh_em.py:108]().

**Sources:** [akshare/fund/fund_fh_em.py:45-109](), [akshare/bank/bank_cbirc_2020.py:91-187]()

---

