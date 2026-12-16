<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Financial Statements and Fundamentals · fetched 2026-11-12 -->

# Financial Statements and Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fx/fx_c_swap_cm.py](akshare/fx/fx_c_swap_cm.py)
- [akshare/fx/fx_quote_baidu.py](akshare/fx/fx_quote_baidu.py)
- [akshare/interest_rate/interest_rate_central_bank.py](akshare/interest_rate/interest_rate_central_bank.py)
- [akshare/stock/finance/stock_three_report_em.py](akshare/stock/finance/stock_three_report_em.py)
- [docs/data/bond/bond.md](docs/data/bond/bond.md)
- [docs/data/fund/fund_private.md](docs/data/fund/fund_private.md)
- [docs/data/fx/fx.md](docs/data/fx/fx.md)
- [docs/data/macro/macro_china.md](docs/data/macro/macro_china.md)
- [docs/data/macro/macro_global.md](docs/data/macro/macro_global.md)
- [docs/data/macro/macro_other.md](docs/data/macro/macro_other.md)
- [docs/data/macro/macro_usa.md](docs/data/macro/macro_usa.md)
- [docs/data/stock/stock_board.md](docs/data/stock/stock_board.md)
- [docs/data/stock/stock_finance.md](docs/data/stock/stock_finance.md)
- [docs/data/stock/stock_flow.md](docs/data/stock/stock_flow.md)
- [docs/data/stock/stock_holder.md](docs/data/stock/stock_holder.md)
- [docs/data/stock/stock_valuation.md](docs/data/stock/stock_valuation.md)

</details>



## Overview and Scope

This document covers the retrieval of financial statements and fundamental analysis data for stocks through AKShare. Financial fundamentals include balance sheets, income statements, cash flow statements, financial ratios, dividend histories, shareholder information, and IPO details.

The fundamental data system supports:
- **A-shares**: Complete financial statements and indicators from Sina Finance, Eastmoney, and Xueqiu.
- **HK stocks**: Financial statements and indicators from Eastmoney and basic information from Xueqiu.
- **US stocks**: Financial statements and indicators from Eastmoney and basic information from Xueqiu.

For real-time market quotes, see Real-time Market Quotes. For historical price data, see Historical Price Data.

Sources: [akshare/stock_fundamental/stock_finance_sina.py:1-12](), [akshare/stock_fundamental/stock_finance_us_em.py:1-7](), [akshare/stock_fundamental/stock_finance_hk_em.py:1-7]()

## System Architecture

### Data Source Integration

Financial fundamental data in AKShare is retrieved from three primary sources, each specializing in different data types and markets. The routing from natural language concepts to concrete code entities is managed across specialized modules.

**Diagram: Fundamental Data Source and Code Entity Architecture**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SINA[""Sina Finance 新浪财经""]
        EM[""Eastmoney 东方财富""]
        XQ[""Xueqiu 雪球""]
    end
    
    subgraph "CodeEntitySpace"
        FINANCE_SINA[""stock_finance_sina.py<br/>stock_financial_report_sina()<br/>stock_financial_abstract()""]
        FINANCE_EM[""stock_three_report_em.py<br/>stock_balance_sheet_by_report_em()<br/>stock_profit_sheet_by_report_em()""]
        FINANCE_HK[""stock_finance_hk_em.py<br/>stock_financial_hk_report_em()""]
        FINANCE_US[""stock_finance_us_em.py<br/>stock_financial_us_report_em()""]
    end
    
    subgraph "DataOutputSpace"
        STMT[""Financial Statements<br/>资产负债表/利润表/现金流量表""]
        IND[""Financial Indicators<br/>财务指标/主要指标""]
        DIV[""Dividend & Distribution<br/>分红配股/增发""]
    end
    
    SINA --> FINANCE_SINA
    EM --> FINANCE_EM
    EM --> FINANCE_HK
    EM --> FINANCE_US
    XQ --> FINANCE_SINA
    
    FINANCE_SINA --> STMT
    FINANCE_SINA --> IND
    FINANCE_SINA --> DIV
    
    FINANCE_EM --> STMT
    FINANCE_EM --> IND
    
    FINANCE_HK --> STMT
    FINANCE_US --> STMT
```

Sources: [akshare/stock_fundamental/stock_finance_sina.py:24-103](), [akshare/stock_feature/stock_three_report_em.py:35-188](), [akshare/stock_fundamental/stock_finance_hk_em.py:13-106](), [akshare/stock_fundamental/stock_finance_us_em.py:110-155]()

### Module Organization

The fundamental data system is organized into specialized modules based on source and market:

| Module | Primary Source | Coverage | Key Functions |
|--------|---------------|----------|---------------|
| `stock_finance_sina.py` | Sina Finance | A-shares Fundamentals | `stock_financial_report_sina`, `stock_financial_abstract` |
| `stock_three_report_em.py` | Eastmoney | A-shares Statements | `stock_balance_sheet_by_report_em`, `stock_profit_sheet_by_report_em` |
| `stock_finance_hk_em.py` | Eastmoney | HK stocks Fundamentals | `stock_financial_hk_report_em`, `stock_financial_hk_analysis_indicator_em` |
| `stock_finance_us_em.py` | Eastmoney | US stocks Fundamentals | `stock_financial_us_report_em`, `stock_financial_us_analysis_indicator_em` |

Sources: [akshare/stock_fundamental/stock_finance_sina.py:1-12](), [akshare/stock_feature/stock_three_report_em.py:1-6](), [akshare/stock_fundamental/stock_finance_hk_em.py:1-7](), [akshare/stock_fundamental/stock_finance_us_em.py:1-7]()

## Financial Statements (三大报表)

### A-Share Financial Statements

A-share statements are available from both Sina Finance and Eastmoney. The Sina implementation `stock_financial_report_sina()` is optimized for quick retrieval of historical periods in a transposed format.

**Function: stock_financial_report_sina**

```python
def stock_financial_report_sina(
    stock: str = "sh600600", 
    symbol: str = "资产负债表"
) -> pd.DataFrame
```

**Implementation Details:**
- Maps statement names to internal codes: `{"资产负债表": "fzb", "利润表": "lrb", "现金流量表": "llb"}` [akshare/stock_fundamental/stock_finance_sina.py:37]().
- Fetches data from `CompanyFinanceService.getFinanceReport2022` API [akshare/stock_fundamental/stock_finance_sina.py:38]().
- Appends audit status, currency, and update time as metadata rows [akshare/stock_fundamental/stock_finance_sina.py:59-79]().

**Eastmoney Alternative:**
The `stock_three_report_em.py` module provides functions like `stock_balance_sheet_by_report_em()` which dynamically determine company types (e.g., General, Bank, Insurance) via `_stock_balance_sheet_by_report_ctype_em()` before fetching data [akshare/stock_feature/stock_three_report_em.py:18-44]().

Sources: [akshare/stock_fundamental/stock_finance_sina.py:24-91](), [akshare/stock_feature/stock_three_report_em.py:35-81]()

### HK Stock Financial Statements

HK stock statements are retrieved via `stock_financial_hk_report_em()`.

**Function: stock_financial_hk_report_em**

```python
def stock_financial_hk_report_em(
    stock: str = "00700", 
    symbol: str = "资产负债表", 
    indicator: str = "年度"
) -> pd.DataFrame
```

**Implementation:**
- Filters report types based on `indicator`: `"年度"` (Annual) or `"报告期"` (Report Period) [akshare/stock_fundamental/stock_finance_hk_em.py:42-45]().
- Uses `RPT_HKF10_FN_BALANCE_PC`, `RPT_HKF10_FN_INCOME_PC`, and `RPT_HKF10_FN_CASHFLOW_PC` endpoints [akshare/stock_fundamental/stock_finance_hk_em.py:49-103]().

Sources: [akshare/stock_fundamental/stock_finance_hk_em.py:13-106]()

### US Stock Financial Statements

US stock statements are retrieved via `stock_financial_us_report_em()`.

**Function: stock_financial_us_report_em**

```python
def stock_financial_us_report_em(
    stock: str = "TSLA", 
    symbol: str = "资产负债表", 
    indicator: str = "年报"
) -> pd.DataFrame
```

**Implementation:**
- First calls `__stock_financial_us_report_query_market_em()` to resolve the internal `SECUCODE` [akshare/stock_fundamental/stock_finance_us_em.py:129]().
- Filters report periods by string matching (e.g., "FY" for annual, "Q1-Q4" for single quarter) [akshare/stock_fundamental/stock_finance_us_em.py:88-101]().

Sources: [akshare/stock_fundamental/stock_finance_us_em.py:110-155]()

## Financial Indicators and Analysis

### Key Financial Indicators (关键指标)

The `stock_financial_abstract()` function provides a summary of performance metrics categorized into seven logical groups.

**Function: stock_financial_abstract**

| Category | Indicator Group (选项) | Implementation Logic |
|----------|----------------------|----------------------|
| Common | 常用指标 | `big_df.loc["常用指标":"每股指标"]` |
| Per Share | 每股指标 | `big_df.loc["每股指标":"盈利能力"]` |
| Profitability | 盈利能力 | `big_df.loc["盈利能力":"成长能力"]` |
| Growth | 成长能力 | `big_df.loc["成长能力":"收益质量"]` |
| Quality | 收益质量 | `big_df.loc["收益质量":"财务风险"]` |
| Risk | 财务风险 | `big_df.loc["财务风险":"营运能力"]` |
| Operating | 营运能力 | `big_df.loc["营运能力":]` |

Sources: [akshare/stock_fundamental/stock_finance_sina.py:94-178]()

### Detailed Analysis Indicators

Detailed time-series indicators are available via:
- `stock_financial_analysis_indicator_em()`: A-shares [akshare/stock_fundamental/stock_finance_sina.py:181-225]().
- `stock_financial_hk_analysis_indicator_em()`: HK stocks [akshare/stock_fundamental/stock_finance_hk_em.py:108-141]().
- `stock_financial_us_analysis_indicator_em()`: US stocks [akshare/stock_fundamental/stock_finance_us_em.py:158-206]().

**Diagram: Analysis Indicator Data Flow and Code Mapping**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        USER_INPUT[""User Query Symbol & Indicator""]
    end
    
    subgraph "CodeEntitySpace"
        FUNC[""stock_financial_hk_analysis_indicator_em()""]
        PARAM[""params['filter'] = SECUCODE + DATE_TYPE_CODE""]
    end
    
    subgraph "ExternalAPI"
        URL[""datacenter.eastmoney.com/securities/api/data/v1/get""]
        RN[""reportName: RPT_HKF10_FN_MAININDICATOR""]
    end
    
    USER_INPUT --> FUNC
    FUNC --> PARAM
    PARAM --> URL
    URL --> RN
```

Sources: [akshare/stock_fundamental/stock_finance_hk_em.py:121-137]()

## Shareholder and Ownership Information

### Circulating Shareholders

**Function: stock_circulate_stock_holder**

Retrieves top 10 circulating shareholders from Sina Finance. It parses complex HTML tables where reporting periods are delimited by "截止日期" (Cut-off Date) rows.

**Implementation Details:**
- Uses `iloc[:, 0].str.find("截止日期") == 0` to identify period boundaries [akshare/stock_fundamental/stock_finance_sina.py:560]().
- Performs a loop to slice the table into period-specific DataFrames [akshare/stock_fundamental/stock_finance_sina.py:562-588]().
- Forward-fills the date column to associate each shareholder with a specific report date [akshare/stock_fundamental/stock_finance_sina.py:589]().

Sources: [akshare/stock_fundamental/stock_finance_sina.py:543-593]()

## Data Processing Standards

### Numeric and Date Standardization

All fundamental modules follow a strict cleaning pipeline:

1.  **Type Coercion**: Values are converted using `pd.to_numeric(..., errors="coerce")` to ensure mathematical consistency [akshare/stock_fundamental/stock_finance_sina.py:58](), [akshare/stock_feature/stock_three_report_em.py:76]().
2.  **Date Normalization**: Timestamps and strings are converted to ISO format or `datetime.date` [akshare/stock_fundamental/stock_finance_sina.py:74-76](), [akshare/stock_feature/stock_three_report_em.py:54]().
3.  **Deduplication**: Duplicate columns arising from API structure are removed via `~df.columns.duplicated()` [akshare/stock_fundamental/stock_finance_sina.py:90]().

Sources: [akshare/stock_fundamental/stock_finance_sina.py:58-90](), [akshare/stock_feature/stock_three_report_em.py:54-76]()

---

