<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Fund Holdings and Portfolio Analysis · fetched 2026-11-12 -->

# Fund Holdings and Portfolio Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/alternative/alternative_fortune_forbes_500.py](akshare/alternative/alternative_fortune_forbes_500.py)
- [akshare/alternative/alternative_sunrise_tad.py](akshare/alternative/alternative_sunrise_tad.py)
- [akshare/bond/bond_convert.py](akshare/bond/bond_convert.py)
- [akshare/bond/bond_zh_sina.py](akshare/bond/bond_zh_sina.py)
- [akshare/energy/energy_carbon.py](akshare/energy/energy_carbon.py)
- [akshare/fund/fund_amac.py](akshare/fund/fund_amac.py)
- [akshare/fund/fund_init_em.py](akshare/fund/fund_init_em.py)
- [akshare/fund/fund_manager.py](akshare/fund/fund_manager.py)
- [akshare/fund/fund_portfolio_em.py](akshare/fund/fund_portfolio_em.py)
- [akshare/futures/futures_rule.py](akshare/futures/futures_rule.py)

</details>



## Purpose and Scope

This document details the architecture and implementation of AKShare's fund holdings and portfolio analysis module. These functions retrieve granular portfolio allocations, asset distributions, industry concentrations, fund manager track records, and Asset Management Association of China (AMAC) private fund / institutional data.

For basic fund NAV and pricing data, see [3.4.2](). For fund performance metrics and ratings, see [3.4.4](). For dividend and fee information, see [3.4.5]().

Sources: [akshare/fund/fund_portfolio_em.py:1-7](), [akshare/fund/fund_amac.py:1-7]()

## Overview of Fund Portfolio and Holdings Architecture

The fund portfolio and holdings module aggregates data across multiple financial portals, primarily East Money (`fundf10.eastmoney.com`) and the Asset Management Association of China (`gs.amac.org.cn`). 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_HOLD["Fund Stock/Bond Holdings"]
        NL_ALLOC["Industry Allocation"]
        NL_MAN["Fund Managers & AUM"]
        NL_AMAC["AMAC Private Funds & Members"]
    end
    
    subgraph "CodeEntitySpace"
        FN_HOLD[pi/akshare/fund/fund_portfolio_em.py::fund_portfolio_hold_em]
        FN_BOND[pi/akshare/fund/fund_portfolio_em.py::fund_portfolio_bond_hold_em]
        FN_ARCH[pi/akshare/fund/fund_portfolio_em.py::_get_fund_archives_data]
        FN_MAN[pi/akshare/fund/fund_manager.py::fund_manager_em]
        FN_AMAC[pi/akshare/fund/fund_amac.py::amac_member_info]
        FN_PERS[pi/akshare/fund/fund_amac.py::amac_person_fund_org_list]
    end
    
    NL_HOLD --> FN_ARCH
    FN_ARCH --> FN_HOLD
    FN_ARCH --> FN_BOND
    NL_ALLOC --> FN_HOLD
    NL_MAN --> FN_MAN
    NL_AMAC --> FN_AMAC
    NL_AMAC --> FN_PERS
```

Sources: [akshare/fund/fund_portfolio_em.py:23-180](), [akshare/fund/fund_manager.py:16-96](), [akshare/fund/fund_amac.py:47-196]()

## Portfolio Holdings and Asset Allocation

### Archive Data Retrieval Pattern

East Money exposes fund archive details via `FundArchivesDatas.aspx`. Because responses typically return JavaScript wrapper snippets (`var apidata = {...};`), AKShare implements a centralized request and text-slicing handler `_get_fund_archives_data` in [akshare/fund/fund_portfolio_em.py:23-81]().

```mermaid
graph LR
    subgraph "RequestExecution"
        REQ[pi/akshare/utils/http.py::http.get]
        PARAMS["Params: type, code, rt, topline, year"]
    end
    
    subgraph "ParsingPipeline"
        SLIC["Text Slicing & JavaScript Object Extraction"]
        JSON[pi/akshare/utils/jsonish.py::jsonish.loads]
        BS[bs4.BeautifulSoup]
    end
    
    subgraph "DataFrameOutput"
        DF[pandas.DataFrame]
    end
    
    REQ --> SLIC
    SLIC --> JSON
    JSON --> BS
    BS --> DF
```

Sources: [akshare/fund/fund_portfolio_em.py:23-81]()

### Stock and Bond Holding Interfaces

1.  **Fund Stock Holdings**: `fund_portfolio_hold_em(symbol, date)` queries historical quarterly stock positions [akshare/fund/fund_portfolio_em.py:84-159]().
2.  **Fund Bond Holdings**: `fund_portfolio_bond_hold_em(symbol, date)` parses fixed-income asset allocations [akshare/fund/fund_portfolio_em.py:162-210]().

| Field | Type | Description |
|-------|------|-------------|
| 序号 | int | Position index ranking |
| 股票代码 / 债券代码 | object | Security ticker code |
| 股票名称 / 债券名称 | object | Security display name |
| 占净值比例 | float64 | Percentage of fund NAV (%) |
| 持股数 | float64 | Number of shares / bonds held (in 10k units) |
| 持仓市值 | float64 | Total market value (in 10k CNY) |
| 季度 | object | Reporting period descriptor |

Sources: [akshare/fund/fund_portfolio_em.py:107-115](), [akshare/fund/fund_portfolio_em.py:196-205]()

## Fund Manager and Institutional Information

### Manager Analytics

The `fund_manager_em` function pulls fund manager profiles from East Money's portfolio interface, unpacking multi-fund mappings via Pandas `explode` [akshare/fund/fund_manager.py:16-96]().

```mermaid
graph TB
    subgraph "DataExtraction"
        REQ_MGR[pi/akshare/utils/http.py::http.get]
        PARSE_JSON[pi/akshare/utils/jsonish.py::jsonish.loads]
    end
    
    subgraph "TransformationPipeline"
        EXPLODE[pandas.DataFrame.explode]
        CONV[pandas.to_numeric]
    end
    
    subgraph "OutputSchema"
        MGR_DF[pandas.DataFrame: 姓名, 所属公司, 现任基金代码, 累计从业时间, 现任基金资产总规模, 现任基金最佳回报]
    end
    
    REQ_MGR --> PARSE_JSON
    PARSE_JSON --> EXPLODE
    EXPLODE --> CONV
    CONV --> MGR_DF
```

Sources: [akshare/fund/fund_manager.py:16-96]()

### AMAC Private Fund and Member Data

The module integrates with the Asset Management Association of China (AMAC) via `akshare/fund/fund_amac.py`. It features custom SSL adapter configurations (`_LegacySSLAdapter`) to negotiate handshakes with legacy endpoints lacking RFC 5746 support [akshare/fund/fund_amac.py:199-215]().

- `amac_member_info()`: Retrieves member institution information, membership codes, and primary investment types [akshare/fund/fund_amac.py:47-94]().
- `amac_person_fund_org_list(symbol)`: Queries qualification registrations across organization types (e.g., private fund managers `私募基金管理人`, securities companies `证券公司`) [akshare/fund/fund_amac.py:99-196]().

Sources: [akshare/fund/fund_amac.py:47-196](), [akshare/fund/fund_amac.py:199-215]()

## Data Standardization and Processing Pipeline

All functions in this module share a consistent data pipeline:

1.  **HTTP Request Layer**: Utilizes `akshare.utils.http.get` and `http.post` with robust headers [akshare/fund/fund_portfolio_em.py:66](), [akshare/fund/fund_amac.py:29]()
2.  **Decoding and Parsing**: Employs `jsonish.loads` for non-standard JSON and JS objects [akshare/fund/fund_portfolio_em.py:78](), `BeautifulSoup` for HTML parsing [akshare/fund/fund_portfolio_em.py:101]()
3.  **Data Cleaning**: Strips percentage symbols, removes commas from numeric strings, and enforces `pd.to_numeric` with `errors="coerce"` [akshare/fund/fund_portfolio_em.py:124-154]()
4.  **Standardized Output**: Returns a strictly typed `pandas.DataFrame` [akshare/fund/fund_portfolio_em.py:159]()

Sources: [akshare/fund/fund_portfolio_em.py:23-159](), [akshare/fund/fund_amac.py:24-94]()

---

