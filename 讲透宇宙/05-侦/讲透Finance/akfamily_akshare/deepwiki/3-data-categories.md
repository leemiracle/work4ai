<!-- source: DeepWiki mcp.deepwiki.com · repo akfamily/akshare · page 3 Data Categories · fetched 2026-11-12 -->

# Data Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/data/calendar/calendar.md](docs/data/calendar/calendar.md)
- [docs/data/crypto/crypto.md](docs/data/crypto/crypto.md)
- [docs/data/high_freq/high_freq.md](docs/data/high_freq/high_freq.md)
- [docs/data/index.rst](docs/data/index.rst)
- [docs/data/interest_rate/interest_rate.md](docs/data/interest_rate/interest_rate.md)
- [docs/data/macro/macro.md](docs/data/macro/macro.md)
- [docs/data/migration/migration.md](docs/data/migration/migration.md)
- [docs/data/stock/stock.md](docs/data/stock/stock.md)

</details>



## Purpose and Scope

This page provides an overview of all financial data categories available through AKShare. It describes the organizational structure of data domains, their relative priorities, and how they map to code modules and interface functions. AKShare functions as a comprehensive data aggregation library, primarily returning standardized `pandas.DataFrame` objects with Chinese column names [akshare/__init__.py:1-7]().

For detailed information about specific data categories, see:
- Stock market data interfaces: [Stock Market Data](#3.1)
- Futures and commodities interfaces: [Futures and Commodities](#3.2)
- Options data interfaces: [Options Data](#3.3)
- Fund data interfaces: [Fund Data](#3.4)
- Foreign exchange interfaces: [Foreign Exchange](#3.5)
- Bond and fixed income interfaces: [Bonds and Fixed Income](#3.6)
- Index data interfaces: [Indices](#3.7)
- Macroeconomic indicators: [Macroeconomic Data](#3.8)
- News and Alternative Data: [News and Alternative Data](#3.9)
- Research, QDII and Migration Datasets: [Research, QDII and Migration Datasets](#3.10)

## Data Category Hierarchy

AKShare organizes financial data into several primary domains. The library's evolution has expanded from basic futures data to a full-spectrum financial data suite including stocks, bonds, and alternative data like carbon emissions and sentiment [akshare/__init__.py:12-450]().

```mermaid
graph TB
    subgraph Priority["Data Categories by Priority"]
        STOCK["Stock Data<br/>★★★ Highest Priority<br/>Functions: 200+<br/>Coverage: A-shares, HK, US"]
        FUTURES["Futures Data<br/>★★★ High Priority<br/>Functions: 50+<br/>Coverage: 6 CN Exchanges"]
        FUND["Fund Data<br/>★★ Medium Priority<br/>Functions: 40+<br/>Coverage: ETF, Open-end, Money Market"]
        OPTION["Options Data<br/>★★ Medium Priority<br/>Functions: 20+<br/>Coverage: Commodity & Financial"]
        FOREX["Foreign Exchange<br/>★ Standard Priority<br/>Functions: 10+<br/>Coverage: Spot, Swap, Sentiment"]
        BOND["Bond Data<br/>★ Standard Priority<br/>Functions: 30+<br/>Coverage: Interbank, Exchange"]
        MACRO["Macro & Alternative<br/>★ Standard Priority<br/>Functions: 100+<br/>Coverage: CN, US, EU, Global"]
    end
    
    STOCK --> OUTPUT["Unified Output:<br/>pandas.DataFrame<br/>Chinese column names"]
    FUTURES --> OUTPUT
    FUND --> OUTPUT
    OPTION --> OUTPUT
    FOREX --> OUTPUT
    BOND --> OUTPUT
    MACRO --> OUTPUT
```

**Data Category Priority Breakdown**

| Category | Priority | Key Modules / Scopes | Primary Sources |
|----------|----------|----------------------|-----------------|
| Stock | ★★★ | `stock_zh_a`, `stock_hk`, `stock_us` | Eastmoney, Sina, Tencent |
| Futures | ★★★ | `futures_zh`, `futures_foreign` | 6 CN Exchanges, Sina |
| Fund | ★★ | `fund_etf`, `fund_open` | Eastmoney, Sina |
| Options | ★★ | `option_hist`, `option_finance` | DCE, CZCE, SHFE, GFEX, CFFEX |
| Forex | ★ | `fx_spot`, `fx_swap` | CFETS, Eastmoney |
| Bond | ★ | `bond_zh`, `bond_china` | CFETS, SSE, SZSE |
| Macro | ★ | `macro_china`, `macro_usa` | Jin10, Official Statistics |

Sources: [docs/tutorial.md:10-103](), [akshare/__init__.py:1-450]()

## Code Module Organization

AKShare data categories map to Python module structures. The library uses a flat namespace for public functions while maintaining organized internal modules.

```mermaid
graph LR
    subgraph Modules["AKShare Internal Logic"]
        STOCK_MOD["akshare/stock_feature/<br/>stock_zh_a_hist_em<br/>stock_finance_sina<br/>stock_info"]
        
        FUTURES_MOD["akshare/futures/<br/>futures_daily_bar<br/>cot<br/>receipt"]
        
        FUND_MOD["akshare/fund/<br/>fund_em<br/>fund_public"]
        
        OPTION_MOD["akshare/option/<br/>option_dce<br/>option_cffex"]
        
        MACRO_MOD["akshare/economic/<br/>macro_china<br/>macro_usa"]
    end
    
    subgraph Functions["Public API Entities"]
        STOCK_FUNC["stock_zh_a_spot_em()<br/>stock_zh_a_hist()<br/>stock_financial_abstract()"]
        
        FUTURES_FUNC["get_futures_daily()<br/>get_receipt()<br/>get_rank_sum_daily()"]
        
        FUND_FUNC["fund_etf_spot_em()<br/>fund_open_fund_daily_em()"]
        
        OPTION_FUNC["option_hist_dce()<br/>option_finance_board()"]
        
        MACRO_FUNC["macro_china_gdp_yearly()<br/>macro_usa_non_farm()"]
    end
    
    STOCK_MOD -.-> STOCK_FUNC
    FUTURES_MOD -.-> FUTURES_FUNC
    FUND_MOD -.-> FUND_FUNC
    OPTION_MOD -.-> OPTION_FUNC
    MACRO_MOD -.-> MACRO_FUNC
```

Sources: [docs/tutorial.md:10-103](), [akshare/__init__.py:1-450]()

## 3.1. Stock Market Data

The stock data category covers A-shares, Hong Kong, and US markets, including real-time quotes, historical data, financial statements, market summaries, and company information [docs/data/stock/stock.md:1-19](). For details, see [Stock Market Data](#3.1).

### Key Interfaces
- **Real-time Quotes:** Real-time stock prices, trading volume, and market depth from multiple sources.
- **Historical Price Data:** OHLCV data with support for different frequencies, adjustment types (QFQ/HFQ), and date ranges [docs/tutorial.md:103]().
- **Financial Statements and Fundamentals:** Access to balance sheets, income statements, cash flow statements, and financial ratios [docs/tutorial.md:103]().
- **Market Summaries and Rankings:** Market overviews, sector/board summaries, hot stock rankings, and dragon-tiger lists.
- **Company Information and Special Events:** Company profiles, shareholder data, margin trading, restricted stock releases, research reports, and corporate actions.

Sources: [docs/data/stock/stock.md:1-19](), [docs/tutorial.md:85-103](), [akshare/__init__.py:230-260]()

## 3.2. Futures and Commodities

The futures category handles data from the six Chinese exchanges (SHFE, DCE, CZCE, CFFEX, INE, and GFEX), covering daily trading, warehouse receipts, position rankings, contract specifications, and spot prices [docs/data/index.rst:10](). For details, see [Futures and Commodities](#3.2).

### Key Interfaces
- **Daily Bar Data:** OHLCV data, settlement prices, and trading volumes [docs/tutorial.md:21]().
- **Warehouse Receipts:** Inventory and warehouse receipt data from exchange warehouses [docs/tutorial.md:25-37]().
- **Position Rankings and Member Data:** Position rankings, member holdings, and COT (Commitment of Traders) data [docs/tutorial.md:23]().
- **Contract Specifications and Trading Rules:** Contract details, trading hours, margin requirements, commission rates, and continuous contract / roll yield definitions.
- **Inventory and Spot Prices:** Spot-futures basis data, inventory levels from multiple sources, commodity indices, and foreign futures quotes.

Sources: [docs/data/index.rst:10](), [docs/tutorial.md:10-38](), [akshare/__init__.py:12-93]()

## 3.3. Options Data

Covers commodity options from DCE, CZCE, SHFE, and GFEX, as well as financial options from SSE, SZSE, and CFFEX [docs/data/index.rst:12](). For details, see [Options Data](#3.3).

### Key Interfaces
- **Commodity Options:** Commodity options data including OHLC, Greeks, and trading volume.
- **Financial Options and Greeks:** Stock index and stock options including risk indicators (Delta, Gamma, Theta, Vega, Rho), margins, and QVIX [docs/tutorial.md:81,103]().

Sources: [docs/data/index.rst:12](), [docs/tutorial.md:50-57](), [akshare/__init__.py:141-150]()

## 3.4. Fund Data

Includes mutual fund, ETF, LOF, open-ended, and money market fund data [docs/data/index.rst:17-18](). For details, see [Fund Data](#3.4).

### Key Interfaces
- **ETF and LOF Funds:** Real-time quotes, historical prices, PCF lists, and share scale data [docs/tutorial.md:103]().
- **Open-ended and Money Market Funds:** NAV data, money market fund yields, AUM, and announcements.
- **Fund Holdings and Portfolio Analysis:** Portfolio holdings, asset allocation, industry concentration, manager information, and AMAC private fund data [docs/tutorial.md:103]().
- **Fund Ratings and Performance Analysis:** Fund ratings, rankings, risk-adjusted returns, and performance comparisons.
- **Fund Dividends and Fees:** Dividend distribution history, fund fees, and subscription/redemption status.

Sources: [docs/data/index.rst:17-18](), [docs/tutorial.md:103](), [akshare/__init__.py:95-96]()

## 3.5. Foreign Exchange

Provides spot rates, forward rates, swap curves, SAFE data, and currency pair data for major currencies [docs/data/index.rst:13-14](). For details, see [Foreign Exchange](#3.5).

### Key Interfaces
- `fx_spot_quote`: CFETS RMB spot quotes [docs/tutorial.md:62,103]().
- `fx_swap_quote`: RMB forward/swap quotes [docs/tutorial.md:63,103]().
- `fx_pair_quote`: Global currency pair spot quotes [docs/tutorial.md:64,103]().

Sources: [docs/data/index.rst:13-14](), [docs/tutorial.md:61-64](), [akshare/__init__.py:153-154]()

## 3.6. Bonds and Fixed Income

Covers government bonds, corporate bonds, convertible bonds, repo rates, interbank rates, and yield curve data [docs/data/index.rst:11](). For details, see [Bonds and Fixed Income](#3.6).

### Key Interfaces
- **Spot Bonds:** Interbank market quotes [docs/tutorial.md:59]().
- **Convertible Bonds:** `bond_zh_cov` and `bond_cb_jsl` for detailed CB data [docs/tutorial.md:103,103]().
- **Yield Curves:** Government bond yield curves and close return data [docs/tutorial.md:103]().

Sources: [docs/data/index.rst:11](), [docs/tutorial.md:49, 58-60](), [akshare/__init__.py:68-70, 424-425]()

## 3.7. Indices

Provides stock indices including CNI, CSI, SW, and global indices with constituent data and adjustment history [docs/data/index.rst:19](). For details, see [Indices](#3.7).

### Key Interfaces
- **Stock Indices:** `stock_zh_index_spot_em` and `stock_zh_index_daily` [docs/tutorial.md:103]().
- **Commodity Indices:** `futures_index_ccidx` and Nanhua indices [docs/tutorial.md:103,103]().
- **Constituents:** `index_stock_cons_csindex` for index member data [docs/tutorial.md:103]().

Sources: [docs/data/index.rst:19](), [docs/tutorial.md:103](), [akshare/__init__.py:298-300, 329-330]()

## 3.8. Macroeconomic Data

Global macroeconomic indicators for China, US, EU, and other countries including GDP, CPI, PMI, trade data, and central bank interest rate decisions [docs/data/macro/macro.md:1-14](). For details, see [Macroeconomic Data](#3.8).

### Key Interfaces
- **China Macro:** `macro_china_gdp_yearly`, `macro_china_cpi_yearly` [docs/tutorial.md:103,103]().
- **US Macro:** `macro_usa_non_farm`, `macro_usa_unemployment_rate` [docs/tutorial.md:103,103]().
- **Interest Rates:** `macro_bank_usa_interest_rate`, `macro_bank_euro_interest_rate` [docs/data/interest_rate/interest_rate.md:5-64]().

Sources: [docs/data/macro/macro.md:1-14](), [docs/data/interest_rate/interest_rate.md:1-115](), [akshare/__init__.py:159-198]()

## 3.9. News and Alternative Data

Includes financial news, stock comments, sentiment/NLP interfaces, air quality, movie box office, Fortune rankings, crypto, energy/carbon, and other alternative datasets [docs/data/index.rst:21, 27, 29](). For details, see [News and Alternative Data](#3.9).

### Key Interfaces
- **Crypto:** `crypto_js_spot` and `crypto_bitcoin_hold_report` [docs/data/crypto/crypto.md:1-96]().
- **Sentiment & News:** `stock_js_weibo_report`, `js_news` (Jin10 real-time news) [docs/tutorial.md:103,103]().
- **Alternative:** `energy_carbon_domestic` (Carbon emissions), `air_quality_hist` (Environmental data) [docs/tutorial.md:103,103]().

Sources: [docs/data/index.rst:21, 27, 29](), [docs/data/crypto/crypto.md:1-100](), [docs/tutorial.md:103,103]()

## 3.10. Research, QDII and Migration Datasets

Covers research datasets (FRED-MD/QD, realized volatility), QDII fund data, high-frequency series, calendar, and population migration interfaces [docs/data/index.rst:23, 26, 30](). For details, see [Research, QDII and Migration Datasets](#3.10).

### Key Interfaces
- **Migration:** `migration_area_baidu` and `migration_scale_baidu` for population movement tracking [docs/data/migration/migration.md:1-110]().
- **High-Frequency:** Minute-level datasets like `hf_sp_500` [docs/data/high_freq/high_freq.md:1-35]().
- **Calendar:** `tool_trade_date_hist_sina` for trading calendar lookup [docs/data/calendar/calendar.md:1-33]().

Sources: [docs/data/index.rst:23, 26, 30](), [docs/data/migration/migration.md:1-112](), [docs/data/high_freq/high_freq.md:1-52](), [docs/data/calendar/calendar.md:1-51]()

---

