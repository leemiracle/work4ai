<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · extra page Financial Options and Greeks · fetched 2026-11-12 -->

# Financial Options and Greeks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [akshare/fx/fx_quote.py](akshare/fx/fx_quote.py)
- [akshare/fx/fx_safe.py](akshare/fx/fx_safe.py)
- [akshare/high_freq/high_freq_sp500.py](akshare/high_freq/high_freq_sp500.py)
- [akshare/index/index_option_qvix.py](akshare/index/index_option_qvix.py)
- [akshare/index/index_stock_zh_csindex.py](akshare/index/index_stock_zh_csindex.py)
- [akshare/interest_rate/interest_rate_repo.py](akshare/interest_rate/interest_rate_repo.py)
- [akshare/option/option_current_sse.py](akshare/option/option_current_sse.py)
- [akshare/option/option_current_szse.py](akshare/option/option_current_szse.py)
- [akshare/option/option_finance.py](akshare/option/option_finance.py)
- [akshare/option/option_finance_sina.py](akshare/option/option_finance_sina.py)
- [akshare/option/option_margin.py](akshare/option/option_margin.py)
- [akshare/option/option_risk_indicator_sse.py](akshare/option/option_risk_indicator_sse.py)

</details>



## Purpose and Scope

This document details AKShare's financial options data retrieval and Greeks calculation system (Section 3.3.2). It covers interfaces for accessing options market data from Chinese stock exchanges (SSE, SZSE) and financial futures exchanges (CFFEX). This includes contract specifications, real-time and daily trading quotes, comprehensive risk indicators (Greeks: Delta, Gamma, Theta, Vega, Rho), implied volatility, margin requirements, and volatility indices (QVIX) for major ETF and index options.

For underlying futures data, refer to [Quantitative Analysis Integration](#4.2). For general stock market data, see [Stock Market Data](#3.1). For underlying ETF fund data, see [ETF and LOF Funds](#3.4.1).

## System Architecture

The financial options subsystem interfaces with stock and financial futures exchange query endpoints and third-party data providers. It relies on centralized HTTP utilities (`akshare.utils.http`) and modular parsing scripts for SSE, SZSE, and CFFEX datasets.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N_USER["QuantitativeAnalyst"]
        N_SSE["ShanghaiStockExchange"]
        N_SZSE["ShenzhenStockExchange"]
        N_CFFEX["ChinaFinancialFuturesExchange"]
    end
    
    subgraph "CodeEntitySpace"
        C_FIN["option_finance.py"]
        C_SSE_CURR["option_current_sse.py"]
        C_SZSE_CURR["option_current_szse.py"]
        C_GREEKS["option_risk_indicator_sse.py"]
        C_QVIX["index_option_qvix.py"]
        C_MARGIN["option_margin.py"]
        C_HTTP["akshare.utils.http"]
    end
    
    N_USER --> C_FIN
    N_USER --> C_GREEKS
    N_USER --> C_QVIX
    N_USER --> C_MARGIN
    
    C_FIN --> C_HTTP
    C_GREEKS --> C_HTTP
    C_SSE_CURR --> C_HTTP
    C_SZSE_CURR --> C_HTTP
    
    C_SSE_CURR --> N_SSE
    C_SZSE_CURR --> N_SZSE
    C_FIN --> N_CFFEX
```

**Sources:** [akshare/option/option_finance.py:1-32](), [akshare/option/option_risk_indicator_sse.py:1-12](), [akshare/option/option_current_sse.py:1-12](), [akshare/option/option_current_szse.py:1-15]()

## Financial Options and Greeks Data

### ETF and Index Options Board
The `option_finance_board` function serves as the primary entry point for fetching current trading day quotes for financial options across exchanges [akshare/option/option_finance.py:72-90]().

| Symbol Category | Exchange | Underlying Assets supported | Code Entity |
| :--- | :--- | :--- | :--- |
| **ETF Options** | SSE | 50ETF, 300ETF, 500ETF, STAR50 ETF | `option_finance_board()` [akshare/option/option_finance.py:72]() |
| **ETF Options** | SZSE | 300ETF, 500ETF, ChiNext ETF, SZSE 100 ETF | `option_finance_board()` [akshare/option/option_finance.py:207]() |
| **Index Options** | CFFEX | HS300 Index, CSI 1000 Index, SSE 50 Index | `option_finance_board()` [akshare/option/option_finance.py:81]() |

**Sources:** [akshare/option/option_finance.py:72-90](), [akshare/option/option_finance.py:207-215]()

### Greeks and Risk Indicators
The Shanghai Stock Exchange provides historical Greeks and implied volatility data via `option_risk_indicator_sse` [akshare/option/option_risk_indicator_sse.py:13-21]().

| Code Entity Field | Greek Name | Symbol | Description |
| :--- | :--- | :--- | :--- |
| `DELTA_VALUE` | Delta | $\Delta$ | Sensitivity of option price to underlying price changes [akshare/option/option_risk_indicator_sse.py:50]() |
| `GAMMA_VALUE` | Gamma | $\Gamma$ | Rate of change in Delta relative to underlying price changes [akshare/option/option_risk_indicator_sse.py:52]() |
| `THETA_VALUE` | Theta | $\Theta$ | Time decay of the option's value per day [akshare/option/option_risk_indicator_sse.py:51]() |
| `VEGA_VALUE` | Vega | $\nu$ | Sensitivity to a 1% change in implied volatility [akshare/option/option_risk_indicator_sse.py:53]() |
| `RHO_VALUE` | Rho | $\rho$ | Sensitivity to changes in risk-free interest rates [akshare/option/option_risk_indicator_sse.py:54]() |
| `IMPLC_VOLATLTY` | Implied Volatility | $\sigma$ | Market-implied volatility calculated via pricing models [akshare/option/option_risk_indicator_sse.py:55]() |

**Sources:** [akshare/option/option_risk_indicator_sse.py:13-69]()

### Volatility Indices (QVIX)
AKShare extracts volatility index series (QVIX) via `index_option_qvix.py`, covering daily OHLC and intraday minute-level tracking for major exchange options [akshare/index/index_option_qvix.py:30-108]().

| Function Name | Underlying Option Index | Frequency |
| :--- | :--- | :--- |
| `index_option_50etf_qvix` / `index_option_50etf_min_qvix` | SSE 50 ETF | Daily / Minute [akshare/index/index_option_qvix.py:30-67]() |
| `index_option_300etf_qvix` / `index_option_300etf_min_qvix` | HS 300 ETF | Daily / Minute [akshare/index/index_option_qvix.py:70-107]() |
| `index_option_500etf_qvix` / `index_option_500etf_min_qvix` | CSI 500 ETF | Daily / Minute [akshare/index/index_option_qvix.py:110-147]() |
| `index_option_cyb_qvix` / `index_option_cyb_min_qvix` | ChiNext ETF | Daily / Minute [akshare/index/index_option_qvix.py:150-187]() |
| `index_option_kcb_qvix` / `index_option_kcb_min_qvix` | STAR 50 ETF | Daily / Minute [akshare/index/index_option_qvix.py:190-220]() |

**Sources:** [akshare/index/index_option_qvix.py:30-220]()

## Data Flow and Implementation

### Request and Parsing Pipeline
The retrieval of risk metrics and current option listings follows a structured pipeline using `akshare.utils.http` to execute backend SQL queries or fetch structured report payloads.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_QUERY["UserRequestsRiskIndicators"]
        NL_PARSE["DataFrameTypeCasting"]
    end
    
    subgraph "CodeEntitySpace"
        CE_FUNC["option_risk_indicator_sse()"]
        CE_HTTP["http.get()"]
        CE_JSON["r.json()"]
        CE_DF["pd.DataFrame()"]
    end
    
    NL_QUERY --> CE_FUNC
    CE_FUNC --> CE_HTTP
    CE_HTTP --> CE_JSON
    CE_JSON --> CE_DF
    CE_DF --> NL_PARSE
```

**Sources:** [akshare/option/option_risk_indicator_sse.py:13-69]()

### Contract Listing and Standardization
SSE and SZSE current contract functions (`option_current_day_sse` and `option_current_day_szse`) handle raw JSON or Excel binary streams, mapping raw exchange keys into standardized Chinese DataFrame headers [akshare/option/option_current_sse.py:43-56](), [akshare/option/option_current_szse.py:34-96]().

**Sources:** [akshare/option/option_current_sse.py:43-56](), [akshare/option/option_current_szse.py:34-96]()

## Margin and Trading Costs
The `option_margin.py` module exposes trading margin levels and commission structures for commodity and financial options [akshare/option/option_margin.py:39-67]().

- **Symbol Discovery:** `option_margin_symbol()` scrapes contract categories and URL paths [akshare/option/option_margin.py:19-36]().
- **Margin Retrieval:** `option_margin(symbol)` parses table structures via `pandas.read_html`, extracting settlement prices, buyer premiums, seller margins, and tiered commission charges [akshare/option/option_margin.py:39-67]().

**Sources:** [akshare/option/option_margin.py:19-67]()

## Key Constants and URLs
Constants and base endpoints for option endpoints are maintained centrally in `akshare/option/cons.py` and imported by `option_finance.py` [akshare/option/option_finance.py:16-31]().

| Constant Name | Description / Target Endpoint |
| :--- | :--- |
| `SH_OPTION_PAYLOAD` | Default query parameters for SSE underlying quotes [akshare/option/option_finance.py:17]() |
| `SH_OPTION_URL_50` | SSE 50ETF underlying quote endpoint [akshare/option/option_finance.py:19]() |
| `SH_OPTION_URL_KING_300` | SSE 300ETF option chain template endpoint [akshare/option/option_finance.py:21]() |
| `CFFEX_OPTION_URL_300` | CFFEX HS300 index option endpoint [akshare/option/option_finance.py:29]() |

**Sources:** [akshare/option/option_finance.py:16-31]()

## Usage Examples

### Fetching SSE Option Greeks
```python
import akshare as ak

# Retrieve Delta, Gamma, Theta, Vega, Rho, and Implied Volatility for SSE options
greeks_df = ak.option_risk_indicator_sse(date="20240626")
print(greeks_df.head())
```
**Sources:** [akshare/option/option_risk_indicator_sse.py:13-74]()

### Fetching Volatility Index (QVIX)
```python
import akshare as ak

# Retrieve 50ETF Volatility Index daily history
qvix_50 = ak.index_option_50etf_qvix()
print(qvix_50.tail())
```
**Sources:** [akshare/index/index_option_qvix.py:30-50]()

---

