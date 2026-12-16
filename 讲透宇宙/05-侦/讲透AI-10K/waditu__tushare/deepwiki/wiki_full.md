# Page: Overview of TuShare

# Overview of TuShare

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/fundamental.rst](docs/fundamental.rst)
- [docs/index.rst](docs/index.rst)
- [setup.py](setup.py)
- [tushare/__init__.py](tushare/__init__.py)
- [tushare/coins/market.py](tushare/coins/market.py)
- [whats_new.md](whats_new.md)

</details>



TuShare is an open-source Python library that provides a unified interface for accessing financial market data, with a particular focus on Chinese markets. It streamlines the process of collecting, cleaning, and storing financial data, enabling analysts, researchers, and traders to focus on analysis rather than data acquisition.

This document provides an overview of the TuShare system, including its architecture, key features, and basic usage patterns. For detailed installation instructions, see [Installation and Setup](#1.1). For a comprehensive guide to the API surface, see [API Surface](#1.2).

## Purpose and Key Features

TuShare acts as a bridge between users and various financial data sources, providing a consistent and easy-to-use interface. Key features include:

- Comprehensive financial data coverage (stocks, futures, funds, cryptocurrencies)
- Data returned as pandas DataFrame objects for seamless integration with data analysis workflows
- Support for both historical and real-time data
- Simple API for accessing complex financial information
- Multiple data storage options (CSV, SQL databases, HDF5, MongoDB)
- Free and open-source codebase

Sources: [README.md:5-6](), [setup.py:80-88]()

## System Architecture

TuShare employs a modular architecture with a central API surface that exposes functionality from various specialized data modules.

### High-Level Architecture

```mermaid
graph TD
    User["User Application"] --> TuShareAPI["TuShare API Surface"]
    
    TuShareAPI --> StockModule["Stock Data Module"]
    TuShareAPI --> FuturesModule["Futures & Fund Module"]
    TuShareAPI --> MacroModule["Macroeconomic Module"]
    TuShareAPI --> ReferenceModule["Reference Data Module"]
    TuShareAPI --> ClassificationModule["Stock Classification Module"]
    TuShareAPI --> NewsModule["News & Events Module"]
    TuShareAPI --> CoinsModule["Cryptocurrency Module"]
    TuShareAPI --> ProAPI["TuShare Pro API"]
    
    StockModule --> DataSources["External Data Sources"]
    FuturesModule --> DataSources
    MacroModule --> DataSources
    ReferenceModule --> DataSources
    ClassificationModule --> DataSources
    NewsModule --> DataSources
    CoinsModule --> DataSources
    ProAPI --> ProServers["TuShare Pro Servers"]
    
    DataSources --> SinaFinance["Sina Finance"]
    DataSources --> StockExchanges["Stock Exchanges"]
    DataSources --> NetEase["NetEase Finance"]
    DataSources --> EastMoney["East Money"]
    
    TuShareAPI --> StorageOptions["Data Storage Options"]
    StorageOptions --> CSV["CSV Files"]
    StorageOptions --> SQL["SQL Databases"]
    StorageOptions --> HDF5["HDF5 Files"]
    StorageOptions --> MongoDB["MongoDB"]
```

Sources: [tushare/__init__.py:1-140](), [README.md:6-8]()

### Module Organization

TuShare is organized into specialized modules, each focused on a specific type of financial data:

```mermaid
graph TD
    subgraph "API Surface"
        Init["__init__.py"]
    end

    subgraph "Core Stock Data"
        Trading["trading.py"]
        Fundamental["fundamental.py"] 
        Reference["reference.py"]
        Classifying["classifying.py"]
    end

    subgraph "Economic Context"
        Macro["macro.py"]
        News["newsevent.py"]
        Billboard["billboard.py"]
        Shibor["shibor.py"]
    end

    subgraph "Alternative Markets"
        Futures["domestic.py/intlfutures.py"]
        Fund["nav.py"]
        Coins["market.py"]
    end

    subgraph "Pro Services"
        Pro["data_pro.py"]
    end

    Init --> Trading
    Init --> Fundamental
    Init --> Reference
    Init --> Classifying
    Init --> Macro
    Init --> News
    Init --> Billboard
    Init --> Shibor
    Init --> Futures
    Init --> Fund
    Init --> Coins
    Init --> Pro
```

Sources: [tushare/__init__.py:11-136]()

## Data Flow Process

The data flow within TuShare follows a consistent pattern across all modules:

```mermaid
flowchart LR
    subgraph "User Input"
        Parameters["Function Parameters"]
        Tokens["API Tokens (if required)"]
    end
    
    subgraph "TuShare Processing"
        APIFunction["TuShare API Function"]
        Request["HTTP Request"]
        Response["Raw Data Response"]
        Parsing["Data Parsing"]
        Transformation["DataFrame Transformation"]
    end
    
    subgraph "Output"
        DataFrame["pandas DataFrame"]
        Storage["Optional Storage"]
        Analysis["User Analysis"]
    end
    
    Parameters --> APIFunction
    Tokens --> APIFunction
    
    APIFunction --> Request
    Request --> ExternalSource["External Data Source"]
    ExternalSource --> Response
    Response --> Parsing
    Parsing --> Transformation
    Transformation --> DataFrame
    
    DataFrame --> Storage
    DataFrame --> Analysis
```

Sources: [tushare/__init__.py:11-139](), [tushare/coins/market.py:86-267]()

## Main Data Categories

TuShare provides access to a wide range of financial data categories:

| Category | Description | Main Functions |
|----------|-------------|----------------|
| Stock Trading | Historical and real-time stock price data | `get_hist_data()`, `get_realtime_quotes()` |
| Fundamental | Company financial data and reports | `get_stock_basics()`, `get_report_data()` |
| Macroeconomic | Economic indicators like GDP, CPI | `get_gdp_year()`, `get_cpi()` |
| Stock Classification | Industry, concept, and area classification | `get_industry_classified()`, `get_concept_classified()` |
| News & Events | Financial news and company announcements | `get_latest_news()`, `get_notices()` |
| Reference Data | IPO, margins, holdings data | `profit_data()`, `xsg_data()` |
| SHIBOR | Shanghai Interbank Offered Rate data | `shibor_data()`, `shibor_quote_data()` |
| Fund Data | Fund NAV and information | `get_nav_open()`, `get_fund_info()` |
| Futures | Domestic and international futures data | `get_future_daily()`, `get_intlfuture()` |
| Cryptocurrency | Data from various crypto exchanges | `coins_tick()`, `coins_bar()` |
| TuShare Pro | Enhanced data services (premium) | `pro_api()`, `pro_bar()` |

Sources: [tushare/__init__.py:11-135](), [README.md:44-163]()

## Data Sources Integration

TuShare abstracts away the complexity of connecting to multiple data sources by providing a unified API. For example, the cryptocurrency module connects to several exchanges:

```mermaid
graph LR
    CoinsModule["coins.market Module"]
    
    CoinsModule --> HuobiAPI["Huobi API"]
    CoinsModule --> OKCoinAPI["OKCoin API"]
    CoinsModule --> CHBTCAPI["China Bitcoin API"]
    
    HuobiAPI --> HuobiData["Huobi Data"]
    OKCoinAPI --> OKCoinData["OKCoin Data"]
    CHBTCAPI --> CHBTCData["CHBTC Data"]
    
    CoinsModule --> ApiFunction["coins_tick()"]
    CoinsModule --> BarFunction["coins_bar()"]
    CoinsModule --> SnapshotFunction["coins_snapshot()"]
    CoinsModule --> TradeFunction["coins_trade()"]
```

Sources: [tushare/coins/market.py:1-267]()

## Getting Started

To use TuShare, you first need to install the package and its dependencies:

```
pip install tushare
```

Basic usage example:

```python
import tushare as ts

# Get historical stock data
df = ts.get_hist_data('600848')

# Get real-time quotes
df = ts.get_realtime_quotes('000001')

# Access macroeconomic data
df = ts.get_gdp_year()
```

For premium features, you need to set up a token:

```python
import tushare as ts

# Set your token (only needed once)
ts.set_token('your_token_here')

# Create a pro API instance
pro = ts.pro_api()
```

Sources: [README.md:33-35](), [README.md:45-50](), [tushare/__init__.py:138-139]()

## Version History

TuShare has evolved significantly since its initial release in 2014, with continuous improvements and expansion of data sources:

| Version | Release Date | Key Features Added |
|---------|--------------|-------------------|
| 1.2.17 | 2018/11/24 | Pro version futures data, A-shares weekly/monthly data |
| 1.2.12 | 2018/08/10 | First release of Pro API |
| 1.0.5 | 2017/11/12 | Convertible bond data, connection management |
| 0.9.2 | 2017/09/13 | Cryptocurrency market data |
| 0.8.0 | 2017/06/05 | Futures market data |
| 0.5.1 | 2016/10/16 | Real-time trading interface |
| 0.4.3 | 2015/12/24 | Box office data |
| 0.3.4 | 2015/06/15 | 'Dragon Tiger List' (top traders) module |
| 0.2.0 | 2015/03/17 | Historical adjusted price data, real-time news |
| 0.1.0 | 2014/12/01 | Initial version with historical stock data |

Sources: [README.md:192-411](), [whats_new.md:1-162]()

## System Requirements

TuShare works with both Python 2.x and Python 3.x and has the following dependencies:

- pandas >= 0.18.0
- requests >= 2.0.0
- lxml >= 3.8.0
- simplejson >= 3.16.0
- msgpack >= 0.5.6
- pyzmq >= 16.0.0

Sources: [setup.py:65-73]()

## Conclusion

TuShare offers a comprehensive toolkit for financial data acquisition in Python, with particular strength in Chinese market data. Its modular design, consistent API, and integration with pandas make it an ideal tool for financial analysts, researchers, and algorithmic traders. For more detailed information on specific components, refer to the relevant wiki pages linked throughout this document.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [setup.py](setup.py)
- [test_unittest.py](test_unittest.py)
- [tushare/coins/market.py](tushare/coins/market.py)
- [whats_new.md](whats_new.md)

</details>



This document provides detailed instructions for installing and configuring TuShare, a tool for financial data acquisition, cleaning, and storage focused on Chinese financial markets. It covers basic installation methods, dependency requirements, configuration steps, and initial verification procedures.

For information about using the API once installed, see [API Surface](#1.2).

## Prerequisites

Before installing TuShare, ensure your system meets these requirements:

| Requirement | Details |
|-------------|---------|
| Python | Version 2.x or 3.x |
| Internet Access | Required for downloading packages and accessing financial data |
| Pandas | Will be installed automatically as a dependency |

Sources: [README.md:23-27](), [setup.py:65-74]()

## Installation Methods

TuShare can be installed using any of the following three methods:

### Method 1: Pip Installation (Recommended)

```bash
pip install tushare
```

### Method 2: Source Installation

```bash
python setup.py install
```

### Method 3: Manual Download

Visit the PyPI repository for TuShare and download the package manually.

To upgrade an existing TuShare installation:

```bash
pip install tushare --upgrade
```

Sources: [README.md:30-41](), [setup.py:77-99]()

## Installation Environment Diagram

```mermaid
flowchart LR
    subgraph "Installation Process"
        Prerequisite["Prerequisites"]
        Install["Installation Method"]
        Verify["Verification"]
    end
    
    subgraph "Prerequisites"
        Python["Python 2.x/3.x"]
        Internet["Internet Access"]
    end
    
    subgraph "Dependencies"
        pandas["pandas>=0.18.0"]
        requests["requests>=2.0.0"]
        lxml["lxml>=3.8.0"]
        json["simplejson>=3.16.0"]
        msgpack["msgpack>=0.5.6"]
        pyzmq["pyzmq>=16.0.0"]
    end
    
    Python --> Install
    Internet --> Install
    Install --> Dependencies
    Dependencies --> Verify
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [setup.py:65-74](), [.travis.yml:26-28]()

## Dependencies

TuShare requires several Python packages that will be automatically installed during the installation process:

| Dependency | Minimum Version |
|------------|-----------------|
| pandas | 0.18.0 |
| requests | 2.0.0 |
| lxml | 3.8.0 |
| simplejson | 3.16.0 |
| msgpack | 0.5.6 |
| pyzmq | 16.0.0 |

Sources: [setup.py:65-74]()

## Verifying Installation

After installation, verify that TuShare is properly installed by running a simple test:

```python
import tushare as ts

# Fetch historical data for a sample stock
df = ts.get_hist_data('600848')
print(df.head())
```

The output should display historical trading data for the specified stock code, including columns for date, opening price, highest price, closing price, lowest price, volume, and other metrics.

Sources: [README.md:43-46](), [test_unittest.py:15-17]()

## System Configuration

### Basic Configuration

For basic functionality accessing free data sources, no additional configuration is required after installation.

### Pro API Configuration

For accessing premium data services, you'll need to configure the TuShare Pro API:

1. Register an account at https://tushare.pro
2. Obtain your API token from the user center
3. Configure your token in your code:

```python
import tushare as ts
ts.set_token('YOUR_TOKEN_HERE')
pro = ts.pro_api()
```

Sources: [README.md:4](), [README.md:185-189]()

## TuShare Architecture and Data Flow

```mermaid
graph TD
    subgraph "Client Environment"
        User["User Code"]
        Config["Configuration"]
    end
    
    subgraph "TuShare Package"
        API["TuShare API Surface<br>__init__.py"]
        Basic["Basic Modules"]
        Pro["Pro API Module"]
    end
    
    subgraph "Data Modules"
        Stock["Stock Data"]
        Futures["Futures Data"]
        Fund["Fund Data"]
        Macro["Macroeconomic Data"]
        Coins["Cryptocurrency Data"]
    end
    
    subgraph "External Sources"
        Sources["Financial Data Sources"]
        ProServer["TuShare Pro Server"]
    end
    
    User --> API
    Config --> API
    API --> Basic
    API --> Pro
    
    Basic --> Stock
    Basic --> Futures
    Basic --> Fund
    Basic --> Macro
    Basic --> Coins
    
    Stock --> Sources
    Futures --> Sources
    Fund --> Sources
    Macro --> Sources
    Coins --> Sources
    
    Pro --> ProServer
    
    Sources --> DataFrame["Pandas DataFrame"]
    ProServer --> DataFrame
    DataFrame --> User
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:6-8]()

## Additional Module Configuration

### Cryptocurrency Data Module

TuShare provides access to cryptocurrency data through various exchanges. This module requires no additional configuration but uses the following parameters:

- `broker`: Exchange identifier ('hb' for Huobi, 'ok' for OKCoin, 'chbtc' for China Bitcoin)
- `code`: Cryptocurrency code ('btc', 'ltc', 'eth', etc.)

Example usage:

```python
import tushare as ts

# Get Bitcoin real-time tick data from Huobi
btc_data = ts.coins_tick(broker='hb', code='btc')
print(btc_data)

# Get historical K-line data
kline_data = ts.coins_bar(broker='hb', code='btc', ktype='D', size='100')
print(kline_data.head())
```

Sources: [tushare/coins/market.py:86-149](), [tushare/coins/market.py:152-182]()

## Common Installation Issues and Troubleshooting

### Dependency Conflicts

If you encounter dependency-related errors, try installing dependencies manually:

```bash
pip install pandas>=0.18.0 requests>=2.0.0 lxml>=3.8.0 simplejson>=3.16.0 msgpack>=0.5.6 pyzmq>=16.0.0
```

### Python Version Compatibility

TuShare supports both Python 2.x and 3.x, but if you encounter version-specific issues, ensure you're using a supported Python version as listed in the setup.py file.

Sources: [setup.py:89-95](), [.travis.yml:3-7]()

## Next Steps

After successful installation and configuration:

1. Explore the [API Surface](#1.2) documentation to understand available functions
2. Learn about specific data systems:
   - [Stock Data System](#2) for market trading information
   - [Alternative Markets](#3) for futures, funds, and cryptocurrency data
   - [Premium Services](#4) for TuShare Pro API capabilities

## Module Import Structure

```mermaid
graph TD
    subgraph "User Application"
        UserCode["User Python Code"]
    end
    
    subgraph "TuShare Package Structure"
        TuShare["import tushare as ts"]
        Basic["Basic Functions<br>ts.get_hist_data()"]
        TS_Pro["Pro API<br>ts.pro_api()"]
        Coins["Cryptocurrency<br>ts.coins_tick()"]
    end
    
    subgraph "Data Output"
        DataFrame["Pandas DataFrame"]
        CSV["CSV Export"]
        DB["Database Storage"]
    end
    
    UserCode --> TuShare
    TuShare --> Basic
    TuShare --> TS_Pro
    TuShare --> Coins
    
    Basic --> DataFrame
    TS_Pro --> DataFrame
    Coins --> DataFrame
    
    DataFrame --> CSV
    DataFrame --> DB
    DataFrame --> UserCode
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:47-50](), [README.md:145-147](), [tushare/coins/market.py:86-149]()

---

# Page: API Surface

# API Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/fundamental.rst](docs/fundamental.rst)
- [docs/index.rst](docs/index.rst)
- [tushare/__init__.py](tushare/__init__.py)

</details>



## Purpose and Scope

The API Surface in TuShare provides the primary interface through which users access all financial data capabilities. This page documents the structure of the TuShare API, showing how functions are organized by data category and explaining the overall architecture of the system's public interface.

For information about installing TuShare and setting up required tokens, see [Installation and Setup](#1.1).

## Overall API Structure

TuShare's API is organized by data category, with functions grouped according to the type of financial information they provide. All public API functions are exposed through the main package, allowing users to access them directly after importing TuShare.

### API Architecture Diagram

```mermaid
graph TD
    User["User Application"] -->|"import tushare as ts"| TuShareAPI["TuShare API Surface"]
    
    TuShareAPI --> StockData["Stock Data Functions"]
    TuShareAPI --> FundamentalData["Fundamental Data Functions"]
    TuShareAPI --> MacroData["Macroeconomic Functions"]
    TuShareAPI --> ClassifyData["Classification Functions"]
    TuShareAPI --> NewsData["News & Events Functions"]
    TuShareAPI --> ReferenceData["Reference Functions"]
    TuShareAPI --> BillboardData["Billboard Functions"]
    TuShareAPI --> ShiborData["SHIBOR Functions"]
    TuShareAPI --> UtilityFuncs["Utility Functions"]
    TuShareAPI --> PremiumAPI["Pro API Functions"]
    TuShareAPI --> AlternativeMarkets["Alternative Markets"]
    
    AlternativeMarkets --> FuturesAPI["Futures Functions"]
    AlternativeMarkets --> FundAPI["Fund NAV Functions"]
    AlternativeMarkets --> CryptoAPI["Cryptocurrency Functions"]
    AlternativeMarkets --> BoxOfficeAPI["Box Office Functions"]
    
    PremiumAPI --> ProAPI["pro_api()"]
    PremiumAPI --> ProBar["pro_bar()"]
    
    UtilityFuncs --> DateUtils["Date Utilities"]
    UtilityFuncs --> TokenFuncs["Token Management"]
    UtilityFuncs --> ConnFuncs["Connection Management"]
```

Sources: [tushare/__init__.py:1-140]()

## Core API Categories

The TuShare API is divided into several core categories, each focusing on a specific type of financial data. Below are the main API categories and their key functions.

### Trading Data Functions

Functions for retrieving stock trading data, including historical prices, real-time quotes, and tick data.

```mermaid
graph LR
    TradingAPI["Trading Data API"] --> HistData["get_hist_data()"]
    TradingAPI --> TickData["get_tick_data()"]
    TradingAPI --> TodayAll["get_today_all()"]
    TradingAPI --> RealQuotes["get_realtime_quotes()"]
    TradingAPI --> HData["get_h_data()"]
    TradingAPI --> TodayTicks["get_today_ticks()"]
    TradingAPI --> IndexData["get_index()"]
    TradingAPI --> KData["get_k_data()"]
    TradingAPI --> SinaDD["get_sina_dd()"]
    TradingAPI --> Bar["bar()"]
    TradingAPI --> Tick["tick()"]
```

Sources: [tushare/__init__.py:11-18]()

### Fundamental Data Functions

Functions for retrieving company financial data, including balance sheets, income statements, and cash flow statements.

```mermaid
graph LR
    FundamentalAPI["Fundamental Data API"] --> StockBasics["get_stock_basics()"]
    FundamentalAPI --> ReportData["get_report_data()"]
    FundamentalAPI --> ProfitData["get_profit_data()"]
    FundamentalAPI --> OperationData["get_operation_data()"]
    FundamentalAPI --> GrowthData["get_growth_data()"]
    FundamentalAPI --> DebtData["get_debtpaying_data()"]
    FundamentalAPI --> CashflowData["get_cashflow_data()"]
    FundamentalAPI --> BalanceSheet["get_balance_sheet()"]
    FundamentalAPI --> ProfitStatement["get_profit_statement()"]
    FundamentalAPI --> CashFlow["get_cash_flow()"]
```

Sources: [tushare/__init__.py:23-27](), [docs/fundamental.rst:11-319]()

### Macroeconomic Functions

Functions for retrieving macroeconomic indicators such as GDP, CPI, and interest rates.

```mermaid
graph LR
    MacroAPI["Macroeconomic API"] --> GDPYear["get_gdp_year()"]
    MacroAPI --> GDPQuarter["get_gdp_quarter()"]
    MacroAPI --> GDPFor["get_gdp_for()"]
    MacroAPI --> GDPPull["get_gdp_pull()"]
    MacroAPI --> GDPContrib["get_gdp_contrib()"]
    MacroAPI --> CPI["get_cpi()"]
    MacroAPI --> PPI["get_ppi()"]
    MacroAPI --> DepositRate["get_deposit_rate()"]
    MacroAPI --> LoanRate["get_loan_rate()"]
    MacroAPI --> RRR["get_rrr()"]
    MacroAPI --> MoneySupply["get_money_supply()"]
    MacroAPI --> MoneySupplyBal["get_money_supply_bal()"]
    MacroAPI --> GoldReserves["get_gold_and_foreign_reserves()"]
```

Sources: [tushare/__init__.py:32-38]()

### Stock Classification Functions

Functions for classifying stocks by industry, concept, area, and special categories.

```mermaid
graph LR
    ClassifyAPI["Classification API"] --> IndustryClass["get_industry_classified()"]
    ClassifyAPI --> ConceptClass["get_concept_classified()"]
    ClassifyAPI --> AreaClass["get_area_classified()"]
    ClassifyAPI --> GEMClass["get_gem_classified()"]
    ClassifyAPI --> SMEClass["get_sme_classified()"]
    ClassifyAPI --> STClass["get_st_classified()"]
    ClassifyAPI --> HS300["get_hs300s()"]
    ClassifyAPI --> SZ50["get_sz50s()"]
    ClassifyAPI --> ZZ500["get_zz500s()"]
    ClassifyAPI --> Terminated["get_terminated()"]
    ClassifyAPI --> Suspended["get_suspended()"]
```

Sources: [tushare/__init__.py:43-47]()

### News and Events Functions

Functions for retrieving financial news, company announcements, and market events.

```mermaid
graph LR
    NewsAPI["News & Events API"] --> LatestNews["get_latest_news()"]
    NewsAPI --> NewsContent["latest_content()"]
    NewsAPI --> Notices["get_notices()"]
    NewsAPI --> NoticeContent["notice_content()"]
    NewsAPI --> GubaSina["guba_sina()"]
```

Sources: [tushare/__init__.py:52-54]()

### Reference Data Functions

Functions for retrieving supplementary data for investment research, including profit forecasts, fund holdings, and margin trading.

```mermaid
graph LR
    ReferenceAPI["Reference Data API"] --> ProfitData["profit_data()"]
    ReferenceAPI --> ForecastData["forecast_data()"]
    ReferenceAPI --> XSGData["xsg_data()"]
    ReferenceAPI --> FundHoldings["fund_holdings()"]
    ReferenceAPI --> NewStocks["new_stocks()"]
    ReferenceAPI --> NewCBonds["new_cbonds()"]
    ReferenceAPI --> SHMargins["sh_margins()"]
    ReferenceAPI --> SHMarginDetails["sh_margin_details()"]
    ReferenceAPI --> SZMargins["sz_margins()"]
    ReferenceAPI --> SZMarginDetails["sz_margin_details()"]
    ReferenceAPI --> Top10Holders["top10_holders()"]
    ReferenceAPI --> ProfitDivis["profit_divis()"]
    ReferenceAPI --> MoneyflowHSGT["moneyflow_hsgt()"]
```

Sources: [tushare/__init__.py:60-69]()

### SHIBOR Functions

Functions for retrieving Shanghai Interbank Offered Rate data.

```mermaid
graph LR
    ShiborAPI["SHIBOR API"] --> ShiborData["shibor_data()"]
    ShiborAPI --> ShiborQuote["shibor_quote_data()"]
    ShiborAPI --> ShiborMA["shibor_ma_data()"]
    ShiborAPI --> LPRData["lpr_data()"]
    ShiborAPI --> LPRMA["lpr_ma_data()"]
```

Sources: [tushare/__init__.py:74-76]()

### Billboard (LHB) Functions

Functions for retrieving "Long Hu Bang" data, which shows stocks with significant trading activity.

```mermaid
graph LR
    BillboardAPI["Billboard API"] --> TopList["top_list()"]
    BillboardAPI --> CapTops["cap_tops()"]
    BillboardAPI --> BrokerTops["broker_tops()"]
    BillboardAPI --> InstTops["inst_tops()"]
    BillboardAPI --> InstDetail["inst_detail()"]
```

Sources: [tushare/__init__.py:87-88]()

## Premium Services

### TuShare Pro API

Enhanced data services available through premium subscription.

```mermaid
graph LR
    ProAPI["TuShare Pro API"] --> ProApiFunc["pro_api()"]
    ProAPI --> ProBarFunc["pro_bar()"]
```

Sources: [tushare/__init__.py:82]()

### Trader API

API for executing actual trading operations.

```mermaid
graph LR
    TraderAPI["Trader API"] --> TraderClass["TraderAPI class"]
```

Sources: [tushare/__init__.py:112]()

## Alternative Markets

### Futures Data Functions

Functions for retrieving data on domestic and international futures markets.

```mermaid
graph LR
    FuturesAPI["Futures API"] --> IntlFutures["get_intlfuture()"]
    FuturesAPI --> CFFEXDaily["get_cffex_daily()"]
    FuturesAPI --> CZCEDaily["get_czce_daily()"]
    FuturesAPI --> DCEDaily["get_dce_daily()"]
    FuturesAPI --> FutureDaily["get_future_daily()"]
    FuturesAPI --> SHFEDaily["get_shfe_daily()"]
    FuturesAPI --> SHFEVWAP["get_shfe_vwap()"]
```

Sources: [tushare/__init__.py:117](), [tushare/__init__.py:129-131]()

### Fund NAV Functions

Functions for retrieving fund Net Asset Value data.

```mermaid
graph LR
    FundAPI["Fund NAV API"] --> NavOpen["get_nav_open()"]
    FundAPI --> NavClose["get_nav_close()"]
    FundAPI --> NavGrading["get_nav_grading()"]
    FundAPI --> NavHistory["get_nav_history()"]
    FundAPI --> FundInfo["get_fund_info()"]
```

Sources: [tushare/__init__.py:106-107]()

### Cryptocurrency Functions

Functions for retrieving cryptocurrency market data.

```mermaid
graph LR
    CryptoAPI["Cryptocurrency API"] --> CoinsTick["coins_tick()"]
    CryptoAPI --> CoinsBar["coins_bar()"]
    CryptoAPI --> CoinsSnapshot["coins_snapshot()"]
    CryptoAPI --> CoinsTrade["coins_trade()"]
```

Sources: [tushare/__init__.py:134-135]()

### Internet Data Functions

Functions for retrieving internet-related data, including box office statistics.

```mermaid
graph LR
    InternetAPI["Internet Data API"] --> RealtimeBox["realtime_boxoffice()"]
    InternetAPI --> DayBox["day_boxoffice()"]
    InternetAPI --> DayCinema["day_cinema()"]
    InternetAPI --> MonthBox["month_boxoffice()"]
    InternetAPI --> BDI["bdi()"]
```

Sources: [tushare/__init__.py:98-101]()

## Utility Functions

Functions for supporting operations like date handling, token management, and connection management.

```mermaid
graph LR
    UtilsAPI["Utilities API"] --> TradeCal["trade_cal()"]
    UtilsAPI --> IsHoliday["is_holiday()"]
    UtilsAPI --> MailMerge["MailMerge()"]
    UtilsAPI --> GetAPIs["get_apis()"]
    UtilsAPI --> CloseAPIs["close_apis()"]
    UtilsAPI --> GetToken["get_token()"]
    UtilsAPI --> SetToken["set_token()"]
```

Sources: [tushare/__init__.py:94](), [tushare/__init__.py:123](), [tushare/__init__.py:137](), [tushare/__init__.py:139]()

## Typical API Usage Pattern

The standard flow for using TuShare's API follows this pattern:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant TuShare as "TuShare API"
    participant External as "External Data Sources"
    
    User->>TuShare: Import package - import tushare as ts
    User->>TuShare: Call API function with parameters
    TuShare->>External: Request data from external source
    External->>TuShare: Return raw data response
    TuShare->>TuShare: Process and transform data
    TuShare->>User: Return pandas DataFrame
    User->>User: Analyze or store data
```

Sources: [tushare/__init__.py:1-140]()

## Common Return Data Format

Most TuShare API functions return data as pandas DataFrames, with standardized column names specific to each data category. This allows for easy integration with pandas data analysis pipelines and other Python data science tools.

| API Category | Common Return Format | Example Columns |
|--------------|----------------------|----------------|
| Trading Data | DataFrame | open, high, low, close, volume, turnover |
| Fundamental Data | DataFrame | eps, bvps, net_profits, roe, gross_profit_rate |
| Macroeconomic Data | DataFrame | quarter, gdp, gdp_yoy, pi, si, ti |
| Classification Data | DataFrame | code, name, industry/concept/area |
| Reference Data | DataFrame | code, name, various category-specific metrics |

Sources: [docs/fundamental.rst:60-319]()

## API Token Management

For certain API categories, particularly the TuShare Pro API, authentication is required. Token management functions are provided to set and retrieve authentication tokens.

```mermaid
graph TD
    User["User"] -->|"set_token(token)"| TokenSystem["Token Management System"]
    TokenSystem -->|"Store token"| TokenStorage["Token Storage"]
    User -->|"get_token()"| TokenSystem
    TokenSystem -->|"Retrieve token"| TokenStorage
    TokenSystem -->|"Provide token for API calls"| APIRequests["API Request Functions"]
    APIRequests -->|"Authenticated requests"| ExternalAPIs["External Data Sources"]
```

Sources: [tushare/__init__.py:139]()

## Conclusion

The TuShare API Surface provides a comprehensive interface for accessing a wide variety of financial data. By organizing functions into logical categories and maintaining a consistent return format (pandas DataFrames), TuShare makes it easy for users to retrieve, analyze, and store financial data for research and analysis purposes.

The API is designed with extensibility in mind, allowing for new data sources to be added while maintaining backward compatibility. For more advanced data needs, the TuShare Pro API offers enhanced capabilities through a subscription model.

---

# Page: Stock Data System

# Stock Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/main_pic_min.png](docs/_static/main_pic_min.png)
- [docs/classifying.rst](docs/classifying.rst)
- [docs/donate.rst](docs/donate.rst)
- [docs/preface.rst](docs/preface.rst)
- [docs/trading.rst](docs/trading.rst)
- [tushare/stock/cons.py](tushare/stock/cons.py)
- [tushare/stock/trading.py](tushare/stock/trading.py)

</details>



The Stock Data System is the core component of TuShare that provides comprehensive access to Chinese stock market data. This system offers functionality for retrieving historical and real-time trading data, fundamental financial data, reference information, and various stock classifications. It serves as the foundation for financial analysis and quantitative research within the TuShare ecosystem.

For information about alternative markets like futures or funds, see [Alternative Markets](#3). For macroeconomic indicators, see [Macroeconomic Indicators](#2.7).

## System Architecture

The Stock Data System consists of multiple interconnected components designed to efficiently retrieve, process, and deliver stock market data to users.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Stock Data System"
        Trading["Trading Module"]
        Fundamental["Fundamental Module"]
        Reference["Reference Module"]
        Classification["Classification Module"]
        Billboard["Billboard Module"]
        
        Constants["Constants and Configuration"]
        Utils["Utility Functions"]
    end
    
    User["User Application"] --> |"API Calls"| Trading
    User --> |"API Calls"| Fundamental
    User --> |"API Calls"| Reference
    User --> |"API Calls"| Classification
    User --> |"API Calls"| Billboard
    
    Trading --> |"Uses"| Constants
    Trading --> |"Uses"| Utils
    Fundamental --> |"Uses"| Constants
    Reference --> |"Uses"| Constants
    Classification --> |"Uses"| Constants
    Billboard --> |"Uses"| Constants
    
    subgraph "External Data Sources"
        Sina["Sina Finance"]
        NetEase["NetEase Finance"]
        EastMoney["East Money"]
        Exchanges["Stock Exchanges"]
        ifeng["ifeng Finance"]
    end
    
    Trading --> |"Retrieves Data"| Sina
    Trading --> |"Retrieves Data"| NetEase
    Trading --> |"Retrieves Data"| ifeng
    Trading --> |"Retrieves Data"| Exchanges
    Fundamental --> |"Retrieves Data"| Sina
    Reference --> |"Retrieves Data"| Sina
    Classification --> |"Retrieves Data"| Sina
    
    subgraph "Data Storage"
        DataFrame["Pandas DataFrame"]
        Storage["Optional Storage\n(CSV, SQL, etc.)"]
    end
    
    Trading --> |"Returns"| DataFrame
    Fundamental --> |"Returns"| DataFrame
    Reference --> |"Returns"| DataFrame
    Classification --> |"Returns"| DataFrame
    Billboard --> |"Returns"| DataFrame
    
    DataFrame --> |"Can be saved to"| Storage
```

Sources: [tushare/stock/trading.py:1-27](), [tushare/stock/cons.py:1-50]()

## Main Components

The Stock Data System consists of several key modules that work together to provide comprehensive stock market data access:

### 1. Trading Data Module

This core component provides historical and real-time trading data for stocks, including:
- Daily, weekly, and monthly K-line data
- Minute-level data (5min, 15min, 30min, 60min)
- Real-time quotes and tick data
- Transaction details (tick-by-tick)
- Market indices

Key functions include:
- `get_hist_data()`: Retrieves historical trading data with various time frequencies
- `get_realtime_quotes()`: Gets real-time stock quotes
- `get_today_all()`: Retrieves current trading data for all stocks
- `get_tick_data()`: Gets historical transaction details
- `get_index()`: Retrieves market index data

Sources: [tushare/stock/trading.py:32-611]()

### 2. Fundamental Data Module

Provides financial and fundamental information about companies:
- Financial statements
- Performance indicators
- Profit data
- Growth metrics
- Cash flow information

### 3. Reference Data Module

Provides supplementary stock market information:
- Stock basics (listing date, industry, etc.)
- IPO information
- Dividend data
- Rights issue information

### 4. Classification Module

Organizes stocks into various classifications:
- Industry classifications
- Concept classifications 
- Regional classifications
- Special board classifications (SME board, ChiNext board)
- Index constituent stocks (e.g., CSI 300, SSE 50)

### 5. Constants and Configuration

Centralized storage for system configuration, including:
- API URLs
- Data column definitions
- Market codes
- Data source mappings

Sources: [tushare/stock/cons.py:9-348]()

## Data Flow and Processing

### Data Acquisition Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant API as "TuShare API"
    participant Trading as "Trading Module"
    participant Network as "Network Utilities"
    participant DataSource as "External Data Source"
    participant DataFrame as "DataFrame Processing"
    
    User->>API: Call function (e.g., get_hist_data)
    API->>Trading: Forward request with parameters
    Trading->>Network: Create HTTP request
    Network->>DataSource: Send request
    DataSource->>Network: Return raw data
    Network->>Trading: Return response
    Trading->>DataFrame: Parse & transform data
    DataFrame->>Trading: Structured DataFrame
    Trading->>API: Return processed DataFrame
    API->>User: Return final result
```

Sources: [tushare/stock/trading.py:32-100](), [tushare/stock/trading.py:324-394]()

### Data Source Integration

The Stock Data System integrates with multiple external data sources to provide comprehensive market information:

| Data Source | Data Types | Integration Method |
|-------------|------------|-------------------|
| Sina Finance | Real-time quotes, Historical data, Stock info | HTTP API |
| ifeng Finance | K-line data, Historical data | HTTP API |
| NetEase Finance | Tick data, Transaction details | HTTP API |
| Stock Exchanges | Index data, Official listings | HTTP API |
| East Money | Large transaction data | HTTP API |

The system dynamically selects appropriate data sources based on:
- Data type requested
- Time period
- Data availability
- Source reliability

Sources: [tushare/stock/cons.py:19-33](), [tushare/stock/cons.py:79-87]()

## Key Data Types

The Stock Data System provides access to various types of stock market data through specialized functions:

### Historical Trading Data

```mermaid
graph TD
    subgraph "Historical Data Types"
        D["Daily Data"]
        W["Weekly Data"]
        M["Monthly Data"]
        Min5["5-Minute Data"]
        Min15["15-Minute Data"]
        Min30["30-Minute Data"]
        Min60["60-Minute Data"]
    end
    
    subgraph "Access Functions"
        get_hist_data["get_hist_data()"]
        get_k_data["get_k_data()"]
        get_h_data["get_h_data()"]
    end
    
    get_hist_data --> D
    get_hist_data --> W
    get_hist_data --> M
    get_hist_data --> Min5
    get_hist_data --> Min15
    get_hist_data --> Min30
    get_hist_data --> Min60
    
    get_k_data --> D
    get_k_data --> W
    get_k_data --> M
    get_k_data --> Min5
    get_k_data --> Min15
    get_k_data --> Min30
    get_k_data --> Min60
    
    get_h_data --> |"Historical with adjustments"| D
    
    subgraph "Adjustment Types"
        qfq["Forward Adjustment"]
        hfq["Backward Adjustment"]
        none["No Adjustment"]
    end
    
    get_h_data --> qfq
    get_h_data --> hfq
    get_h_data --> none
```

Sources: [tushare/stock/trading.py:32-100](), [tushare/stock/trading.py:397-509](), [tushare/stock/trading.py:624-707]()

### DataFrame Structure Example

The system returns data in pandas DataFrame format. For example, the historical data function returns:

| Column | Description |
|--------|-------------|
| date | Trading date (index) |
| open | Opening price |
| high | Highest price |
| low | Lowest price |
| close | Closing price |
| volume | Trading volume |
| price_change | Price change |
| p_change | Price change percentage |
| ma5, ma10, ma20 | Moving averages (5, 10, 20 days) |
| v_ma5, v_ma10, v_ma20 | Volume moving averages |
| turnover | Turnover rate |

Sources: [tushare/stock/trading.py:53-57](), [tushare/stock/cons.py:63-66]()

### Real-time Data

Real-time data functions like `get_realtime_quotes()` and `get_today_all()` provide current market information with minimal delay:

| Function | Purpose | Update Frequency |
|----------|---------|------------------|
| `get_today_all()` | Current trading data for all stocks | Daily |
| `get_realtime_quotes()` | Real-time quotes for specified stocks | Real-time (seconds) |
| `get_today_ticks()` | Intraday transaction details | Real-time (minutes) |
| `get_index()` | Current market index data | Real-time (minutes) |

Sources: [tushare/stock/trading.py:305-321](), [tushare/stock/trading.py:324-394](), [tushare/stock/trading.py:232-302](), [tushare/stock/trading.py:578-611]()

## Implementation Details

### URL Pattern Mechanism

The system uses a structured approach to manage API endpoints:

```mermaid
graph TD
    subgraph "URL Component Management"
        PT["P_TYPE - Protocol types"]
        DOMAINS["DOMAINS - Domain names"]
        PAGES["PAGES - Page paths"]
        KTYPES["K_TYPE - K-line types"]
    end
    
    subgraph "URL Construction"
        ConstructURL["URL Construction Logic"]
    end
    
    PT --> ConstructURL
    DOMAINS --> ConstructURL
    PAGES --> ConstructURL
    KTYPES --> ConstructURL
    
    ConstructURL --> |"e.g."| ExampleURL["http://api.finance.ifeng.com/akdaily?code=sh600848&type=last"]
    
    subgraph "Request Handling"
        RequestObj["Request Object"]
        Response["Response Data"]
        DataParsing["Data Parsing"]
    end
    
    ConstructURL --> RequestObj
    RequestObj --> Response
    Response --> DataParsing
    DataParsing --> |"Return"| DataFrame["pandas DataFrame"]
```

Sources: [tushare/stock/cons.py:19-45](), [tushare/stock/trading.py:57-66]()

### Error Handling and Retry Mechanism

The system implements robust error handling with automatic retries for network failures:

```mermaid
flowchart TD
    Start["Function Call"] --> InitRetry["Initialize retry_count"]
    InitRetry --> TryRequest["Attempt HTTP Request"]
    TryRequest --> CheckSuccess{"Success?"}
    
    CheckSuccess -->|"Yes"| ParseData["Parse Data"]
    CheckSuccess -->|"No"| CheckRetries{"Retries left?"}
    
    CheckRetries -->|"Yes"| DecrementRetry["Decrement retry_count\nPause for specified time"]
    CheckRetries -->|"No"| RaiseError["Raise IO Error"]
    
    DecrementRetry --> TryRequest
    ParseData --> ReturnData["Return DataFrame"]
    
    RaiseError --> End["End"]
    ReturnData --> End
```

Sources: [tushare/stock/trading.py:67-99](), [tushare/stock/cons.py:191-196]()

## Code to Function Mapping

The following table maps key functions to their implementations:

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `get_hist_data()` | Historical trading data | [tushare/stock/trading.py:32-100]() |
| `get_tick_data()` | Historical tick data | [tushare/stock/trading.py:135-187]() |
| `get_today_ticks()` | Current day's tick data | [tushare/stock/trading.py:232-302]() |
| `get_realtime_quotes()` | Real-time market data | [tushare/stock/trading.py:324-394]() |
| `get_h_data()` | Historical data with adjustments | [tushare/stock/trading.py:397-509]() |
| `get_index()` | Market index data | [tushare/stock/trading.py:578-611]() |
| `get_k_data()` | K-line data with options | [tushare/stock/trading.py:624-707]() |
| `get_today_all()` | Current trading data for all stocks | [tushare/stock/trading.py:305-321]() |
| `get_sina_dd()` | Large transaction details | [tushare/stock/trading.py:190-229]() |

## Constants and Configuration

The system uses constants for configuration, making it easy to adapt to changes in external data sources:

| Constant Type | Purpose | Examples |
|--------------|---------|----------|
| Time Periods | Define data frequencies | `K_LABELS` (D/W/M), `K_MIN_LABELS` (5/15/30/60) |
| URL Components | Build API request URLs | `P_TYPE`, `DOMAINS`, `PAGES` |
| Column Definitions | Define DataFrame structure | `DAY_PRICE_COLUMNS`, `TICK_COLUMNS`, `LIVE_DATA_COLS` |
| Market Codes | Identify markets/exchanges | `INDEX_LIST`, `INDEX_LABELS` |
| Retry Settings | Configure error handling | `retry_count`, `pause` parameters |

Sources: [tushare/stock/cons.py:10-16](), [tushare/stock/cons.py:19-45](), [tushare/stock/cons.py:46-73]()

## Integration with Other Systems

The Stock Data System integrates with other components of TuShare:

```mermaid
graph TD
    subgraph "Stock Data System"
        Trading["Trading Module"]
        Fundamental["Fundamental Module"]
        Reference["Reference Module"]
        Classification["Classification Module"]
    end
    
    subgraph "Related TuShare Systems"
        Macro["Macroeconomic Data"]
        Futures["Futures & Fund System"]
        Shibor["SHIBOR Data"]
        Utility["Utility Modules"]
        Pro["TuShare Pro API"]
    end
    
    Trading --> |"Uses"| Utility
    Fundamental --> |"Uses"| Utility
    Trading --> |"Complements"| Macro
    Trading --> |"Complements"| Futures
    Trading --> |"Related to"| Shibor
    Trading --> |"Enhanced by"| Pro
    Fundamental --> |"Enhanced by"| Pro
    Reference --> |"Enhanced by"| Pro
    
    subgraph "External Systems Integration"
        UserApp["User Applications"]
        DataAnalysis["Data Analysis Tools"]
        Storage["Storage Systems"]
    end
    
    Trading --> UserApp
    Trading --> DataAnalysis
    Trading --> Storage
```

Sources: [tushare/stock/trading.py:11-29]()

## Summary

The Stock Data System forms the core of TuShare's functionality, providing comprehensive access to Chinese stock market data through a clean, Pythonic API. It handles the complexities of interacting with multiple data sources, data cleaning, and transformation, allowing users to focus on analysis rather than data acquisition. The system returns data in pandas DataFrame format, making it highly compatible with the broader Python data analysis ecosystem.

The modular design with centralized configuration enables easy maintenance and adaptation to changes in external data sources, ensuring the long-term reliability of the system.

---

# Page: Trading Data

# Trading Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/main_pic_min.png](docs/_static/main_pic_min.png)
- [docs/classifying.rst](docs/classifying.rst)
- [docs/donate.rst](docs/donate.rst)
- [docs/preface.rst](docs/preface.rst)
- [docs/trading.rst](docs/trading.rst)
- [tushare/stock/cons.py](tushare/stock/cons.py)
- [tushare/stock/trading.py](tushare/stock/trading.py)

</details>



The Trading Data module provides a comprehensive set of functions for accessing stock market trading data through TuShare. It serves as a core component of the TuShare system, enabling users to retrieve various types of market data including historical price data, real-time quotes, tick-level data, and index information. This module focuses specifically on market trading data - for information about fundamental company data, see [Fundamental Data](#2.2), and for reference data like stock listings, see [Reference Data](#2.3).

## Overview of Trading Data Functions

The Trading Data module offers several categories of data retrieval functions:

```mermaid
flowchart TD
    User["User Application"] --> TuShare["TuShare API"]
    TuShare --> HistoricalData["Historical Data Functions"]
    TuShare --> RealtimeData["Real-time Data Functions"]
    TuShare --> TickData["Tick-level Data Functions"]
    TuShare --> IndexData["Index Data Functions"]
    TuShare --> BatchData["Batch Data Functions"]
    
    HistoricalData --> get_hist_data["get_hist_data()"]
    HistoricalData --> get_h_data["get_h_data()"]
    HistoricalData --> get_k_data["get_k_data()"]
    
    RealtimeData --> get_today_all["get_today_all()"]
    RealtimeData --> get_realtime_quotes["get_realtime_quotes()"]
    
    TickData --> get_tick_data["get_tick_data()"]
    TickData --> get_today_ticks["get_today_ticks()"]
    TickData --> get_sina_dd["get_sina_dd()"]
    
    IndexData --> get_index["get_index()"]
    
    BatchData --> get_hists["get_hists()"]
    BatchData --> get_day_all["get_day_all()"]
```

Sources: [tushare/stock/trading.py:1-767]()

## Data Flow Architecture

The Trading Data module retrieves market data from various external sources, processes it, and returns standardized pandas DataFrames to the user:

```mermaid
flowchart LR
    User["User Application"] <-- DataFrame --> TuShare["TuShare Trading Module"]
    
    TuShare <--> DataSources["External Data Sources"]
    
    DataSources --> SinaFinance["Sina Finance"]
    DataSources --> Tencent["Tencent Finance"]
    DataSources --> NetEase["NetEase Finance"]
    DataSources --> ExchangeData["Stock Exchanges"]
    DataSources --> IFeng["IFeng Finance"]
    
    TuShare --> Parsing["Data Parsing"]
    TuShare --> Formatting["Data Formatting"]
    TuShare --> TypeConversion["Type Conversion"]
    
    subgraph "Data Processing"
        Parsing
        Formatting
        TypeConversion
    end
```

Sources: [tushare/stock/trading.py:32-767](), [tushare/stock/cons.py:20-33]()

## Historical Trading Data

### Daily, Weekly, and Minute-level Data

The `get_hist_data()` function retrieves historical trading data for individual stocks or market indices at various time intervals.

```python
get_hist_data(code=None, start=None, end=None, ktype='D', retry_count=3, pause=0.001)
```

**Parameters:**
- `code`: Stock code (e.g., '600848') or index code (e.g., 'sh' for Shanghai Composite)
- `start`: Start date in 'YYYY-MM-DD' format
- `end`: End date in 'YYYY-MM-DD' format
- `ktype`: Data type - 'D' (daily), 'W' (weekly), 'M' (monthly), '5' (5min), '15' (15min), '30' (30min), '60' (60min)
- `retry_count`: Number of retry attempts if network issues occur
- `pause`: Pause between retries in seconds

**Return DataFrame Columns:**
- `date`: Trading date (index)
- `open`: Opening price
- `high`: Highest price
- `close`: Closing price
- `low`: Lowest price
- `volume`: Trading volume
- `price_change`: Price change
- `p_change`: Percentage change
- `ma5/10/20`: 5/10/20-day moving averages
- `v_ma5/10/20`: 5/10/20-day volume moving averages
- `turnover`: Turnover rate (not available for indices)

Example usage:
```python
import tushare as ts
df = ts.get_hist_data('600848')  # All daily data
df = ts.get_hist_data('600848', start='2015-01-05', end='2015-01-09')  # Specific date range
df = ts.get_hist_data('600848', ktype='W')  # Weekly data
df = ts.get_hist_data('sh')  # Shanghai Composite index
```

Sources: [tushare/stock/trading.py:32-100]()

### Adjusted Historical Data

The `get_h_data()` function retrieves historical data with price adjustments for dividends and splits:

```python
get_h_data(code, start=None, end=None, autype='qfq', index=False, retry_count=3, pause=0.001, drop_factor=True)
```

**Parameters:**
- `code`: Stock code
- `start`: Start date (defaults to one year ago)
- `end`: End date (defaults to today)
- `autype`: Adjustment type - 'qfq' (forward), 'hfq' (backward), None (no adjustment)
- `index`: Whether the code is an index
- `drop_factor`: Whether to drop the adjustment factor column

**Return DataFrame Columns:**
- `date`: Trading date (index)
- `open`: Opening price
- `high`: Highest price
- `close`: Closing price
- `low`: Lowest price
- `volume`: Trading volume
- `amount`: Trading amount

Sources: [tushare/stock/trading.py:397-509]()

### K-line Data

The `get_k_data()` function provides a more flexible way to retrieve K-line data:

```python
get_k_data(code=None, start='', end='', ktype='D', autype='qfq', index=False, retry_count=3, pause=0.001)
```

**Return DataFrame Columns:**
- `date`: Trading date
- `open`: Opening price
- `high`: Highest price
- `close`: Closing price
- `low`: Lowest price
- `volume`: Trading volume
- `amount`: Trading amount
- `turnoverratio`: Turnover ratio
- `code`: Stock code

Sources: [tushare/stock/trading.py:624-707]()

## Real-time Trading Data

### All Stocks' Current Data

The `get_today_all()` function retrieves trading data for all stocks for the most recent trading day:

```python
get_today_all()
```

**Return DataFrame Columns:**
- `code`: Stock code
- `name`: Stock name
- `changepercent`: Change percentage
- `trade`: Current price
- `open`: Opening price
- `high`: Highest price
- `low`: Lowest price
- `settlement`: Previous closing price
- `volume`: Trading volume
- `turnoverratio`: Turnover ratio
- Additional columns: `amount`, `per` (P/E ratio), `pb` (P/B ratio), `mktcap` (market cap), `nmc` (negotiable market cap)

Sources: [tushare/stock/trading.py:305-321](), [tushare/stock/cons.py:48-50]()

### Real-time Quotes

The `get_realtime_quotes()` function provides real-time quotes for specified stocks:

```python
get_realtime_quotes(symbols=None)
```

**Parameters:**
- `symbols`: Stock code(s) or index code(s), can be a single code, a list, or a pandas Series

**Return DataFrame Columns:**
The function returns a comprehensive DataFrame with 30+ columns including name, open, pre_close, price, high, low, bid/ask prices, volumes, and more.

Example usage:
```python
# Single stock
df = ts.get_realtime_quotes('000581')
# Multiple stocks
df = ts.get_realtime_quotes(['600848', '000980', '000981'])
# Major indices
df = ts.get_realtime_quotes(['sh', 'sz', 'hs300'])
```

Sources: [tushare/stock/trading.py:324-394](), [tushare/stock/cons.py:67-69]()

## Tick-level Data

### Historical Tick Data

The `get_tick_data()` function retrieves tick-by-tick historical trading data:

```python
get_tick_data(code=None, date=None, retry_count=3, pause=0.001, src='sn')
```

**Parameters:**
- `code`: Stock code
- `date`: Date in 'YYYY-MM-DD' format
- `src`: Data source ('sn' for Sina, 'tt' for Tencent, 'nt' for NetEase)

**Return DataFrame Columns:**
- `time`: Trading time
- `price`: Trading price
- `change`: Price change
- `volume`: Trading volume (in lots)
- `amount`: Trading amount (in CNY)
- `type`: Trade type (buy, sell, neutral)

Sources: [tushare/stock/trading.py:135-187](), [tushare/stock/cons.py:46]()

### Same-day Tick Data

The `get_today_ticks()` function retrieves tick data for the current trading day:

```python
get_today_ticks(code=None, retry_count=3, pause=0.001)
```

**Return DataFrame Columns:**
Similar to `get_tick_data()` but includes `pchange` (percentage change).

Sources: [tushare/stock/trading.py:232-302](), [tushare/stock/cons.py:47]()

## Large Trading Data

The `get_sina_dd()` function retrieves data on large trading orders from Sina:

```python
get_sina_dd(code=None, date=None, vol=400, retry_count=3, pause=0.001)
```

**Parameters:**
- `code`: Stock code
- `date`: Date in 'YYYY-MM-DD' format
- `vol`: Minimum volume threshold (in hundreds of shares), default is 400

**Return DataFrame Columns:**
- `code`: Stock code
- `name`: Stock name
- `time`: Trading time
- `price`: Trading price
- `volume`: Trading volume
- `preprice`: Previous price
- `type`: Trade type (buy, sell, neutral)

Sources: [tushare/stock/trading.py:190-229](), [tushare/stock/cons.py:173]()

## Index and Batch Data

### Market Indices

The `get_index()` function retrieves real-time data for major market indices:

```python
get_index()
```

**Return DataFrame Columns:**
- `code`: Index code
- `name`: Index name
- `change`: Change percentage
- `open`: Opening points
- `preclose`: Previous closing points
- `close`: Closing points
- `high`: Highest points
- `low`: Lowest points
- `volume`: Trading volume (in lots)
- `amount`: Trading amount (in 100 million CNY)

Sources: [tushare/stock/trading.py:578-611](), [tushare/stock/cons.py:171]()

### Batch Historical Data

The `get_hists()` function retrieves historical data for multiple stocks:

```python
get_hists(symbols, start=None, end=None, ktype='D', retry_count=3, pause=0.001)
```

This function is a convenience wrapper around `get_hist_data()` that supports batch processing of multiple stock symbols.

Sources: [tushare/stock/trading.py:750-766]()

## Code Organization and Dependencies

```mermaid
graph TD
    subgraph "TuShare Trading Data Module"
        Trading["trading.py"]
        Constants["cons.py"]
        DateUtil["dateu.py"]
        Formula["formula.py"]
        Connection["conns.py"]
    end
    
    Trading --> Constants
    Trading --> DateUtil
    Trading --> Formula
    Trading --> Connection
    
    Constants --> URLs["API URLs and Endpoints"]
    Constants --> ColumnDefs["DataFrame Column Definitions"]
    Constants --> Configs["Configuration Parameters"]
    
    DateUtil --> CalendarFuncs["Trading Calendar Functions"]
    DateUtil --> DateConversion["Date Format Conversion"]
    
    Formula --> MA["Moving Average Calculation"]
    
    Connection --> APIConnections["External API Connection Management"]
    
    ExternalDeps["External Dependencies"] --> Pandas["pandas"]
    ExternalDeps --> Numpy["numpy"]
    ExternalDeps --> Requests["requests/urllib"]
    ExternalDeps --> JSON["json"]
    ExternalDeps --> LXML["lxml"]
```

Sources: [tushare/stock/trading.py:11-25](), [tushare/stock/cons.py:1-356]()

## Time Interval and Data Type Support

The Trading Data module supports various time intervals and data types:

| Time Interval | K-line Code | Description |
|---------------|-------------|-------------|
| Daily | 'D' | Daily K-line data |
| Weekly | 'W' | Weekly K-line data |
| Monthly | 'M' | Monthly K-line data |
| 5-minute | '5' | 5-minute interval data |
| 15-minute | '15' | 15-minute interval data |
| 30-minute | '30' | 30-minute interval data |
| 60-minute | '60' | 60-minute interval data |

| Adjustment Type | Code | Description |
|-----------------|------|-------------|
| Forward Adjustment | 'qfq' | Prices adjusted based on future events (default) |
| Backward Adjustment | 'hfq' | Prices adjusted based on historical events |
| No Adjustment | None | Raw prices without adjustment |

Sources: [tushare/stock/cons.py:10-14](), [tushare/stock/trading.py:397-415]()

## Data Sources

The Trading Data module retrieves data from multiple external sources:

1. **Sina Finance**: Used for real-time quotes, tick data, and large order data
2. **Tencent Finance**: Used as an alternative source for tick data
3. **NetEase Finance**: Used as an alternative source for tick data
4. **IFeng Finance**: Used for historical K-line data
5. **Stock Exchanges**: Used for official market data

The module abstracts away the complexities of interacting with these sources, providing a unified API for accessing trading data.

Sources: [tushare/stock/cons.py:23-32](), [tushare/stock/trading.py:135-168]()

---

# Page: Fundamental Data

# Fundamental Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tushare/stock/fundamental.py](tushare/stock/fundamental.py)

</details>



## Purpose and Scope

The Fundamental Data module provides a comprehensive set of functions for accessing financial fundamentals of listed companies in China's stock markets. This module allows users to retrieve company financial metrics, performance reports, and detailed financial statements that are essential for fundamental analysis of stocks.

This document covers the functionality provided in the `fundamental.py` module, which focuses purely on financial data. For market trading data, please see [Trading Data](#2.1). For other reference information like IPO details and suspended stocks, refer to [Reference Data](#2.3).

Sources: [tushare/stock/fundamental.py:1-3]()

## Module Overview

The Fundamental Data module is a core component of TuShare's stock data system, offering access to different types of fundamental financial data. It contains functions that scrape data from various Chinese financial websites, process it, and return standardized pandas DataFrames.

```mermaid
graph TD
    subgraph "Fundamental Data Types"
        A["Basic Information"] --> H["get_stock_basics()"]
        B["Performance Reports"] --> I["get_report_data()"]
        C["Profitability"] --> J["get_profit_data()"]
        D["Operational Efficiency"] --> K["get_operation_data()"]
        E["Growth"] --> L["get_growth_data()"]
        F["Debt Paying Ability"] --> M["get_debtpaying_data()"]
        G["Cash Flow"] --> N["get_cashflow_data()"]
        O["Financial Statements"] --> P["get_balance_sheet()"]
        O --> Q["get_profit_statement()"]
        O --> R["get_cash_flow()"]
    end
```

Sources: [tushare/stock/fundamental.py:22-510]()

## Data Acquisition Process

All functions in the Fundamental Data module follow a similar pattern for retrieving data from web sources:

```mermaid
flowchart LR
    subgraph "Data Acquisition Process"
        A["User Input"] --> B["Input Validation"]
        B --> C["Web Request"]
        C --> D["HTML Parsing"]
        D --> E["Data Extraction"]
        E --> F["DataFrame Creation"]
        F --> G["Pagination Handling"]
        G --> H["Return DataFrame"]
    end
```

Sources: [tushare/stock/fundamental.py:62-445]()

## Available Functions

### Basic Company Information

The `get_stock_basics()` function retrieves basic information about all listed companies on a given date:

```python
# Example usage
import tushare as ts
basics = ts.get_stock_basics()  # Default is the last trading day
```

This function returns a DataFrame with the following key metrics:

| Field            | Description                         |
|------------------|-------------------------------------|
| code             | Stock code                          |
| name             | Company name                        |
| industry         | Industry classification             |
| area             | Geographic region                   |
| pe               | Price-to-earnings ratio             |
| outstanding      | Floating shares (in millions)       |
| totals           | Total shares (in millions)          |
| totalAssets      | Total assets (in millions CNY)      |
| liquidAssets     | Liquid assets (in millions CNY)     |
| fixedAssets      | Fixed assets (in millions CNY)      |
| reserved         | Capital reserves (in millions CNY)  |
| reservedPerShare | Capital reserves per share (CNY)    |
| eps              | Earnings per share (CNY)            |
| bvps             | Book value per share (CNY)          |
| pb               | Price-to-book ratio                 |
| timeToMarket     | IPO date                            |

Sources: [tushare/stock/fundamental.py:22-59]()

### Financial Performance Reports

The `get_report_data()` function retrieves key performance metrics for all companies in a specified period:

```python
# Example usage
import tushare as ts
reports = ts.get_report_data(2019, 4)  # Get Q4 2019 reports
```

This function returns metrics such as EPS, ROE, and net profits with their year-over-year comparisons.

Sources: [tushare/stock/fundamental.py:62-126]()

### Financial Analysis Metrics

The module provides several functions to retrieve different categories of financial analysis metrics:

1. **Profitability Metrics** via `get_profit_data()`
2. **Operational Efficiency Metrics** via `get_operation_data()`
3. **Growth Metrics** via `get_growth_data()`
4. **Debt-Paying Capability Metrics** via `get_debtpaying_data()`
5. **Cash Flow Metrics** via `get_cashflow_data()`

Each function takes a year and quarter parameter and returns relevant metrics for all listed companies during that period.

```python
# Example usage for profitability metrics
profit_data = ts.get_profit_data(2019, 3)  # Q3 2019
```

Sources: [tushare/stock/fundamental.py:129-445]()

### Financial Statements

For detailed financial analysis, the module provides functions to retrieve complete financial statements for individual companies:

1. **Balance Sheet** via `get_balance_sheet(code)`
2. **Profit Statement** via `get_profit_statement(code)`
3. **Cash Flow Statement** via `get_cash_flow(code)`

These functions retrieve historical data for all reporting periods:

```python
# Example usage for balance sheet
balance_data = ts.get_balance_sheet('600518')
```

Sources: [tushare/stock/fundamental.py:456-518]()

## Data Structures and Metrics

The following diagram shows the main categories of fundamental metrics available through the module:

```mermaid
graph TD
    subgraph "Financial Metrics Hierarchy"
        A["Fundamental Data"] --> B["Company Basics"]
        A --> C["Performance Reports"]
        A --> D["Financial Ratios"]
        A --> E["Financial Statements"]
        
        D --> F["Profitability<br>Ratios"]
        D --> G["Operational<br>Ratios"]
        D --> H["Growth<br>Ratios"]
        D --> I["Solvency<br>Ratios"]
        D --> J["Cash Flow<br>Ratios"]
        
        E --> K["Balance<br>Sheet"]
        E --> L["Income<br>Statement"]
        E --> M["Cash Flow<br>Statement"]
        
        F --> F1["ROE"]
        F --> F2["Net Profit Margin"]
        F --> F3["Gross Profit Margin"]
        
        G --> G1["Receivables Turnover"]
        G --> G2["Inventory Turnover"]
        G --> G3["Asset Turnover"]
        
        H --> H1["Revenue Growth"]
        H --> H2["Profit Growth"]
        H --> H3["Asset Growth"]
        
        I --> I1["Current Ratio"]
        I --> I2["Quick Ratio"]
        I --> I3["Debt-to-Equity"]
        
        J --> J1["Operating Cash Flow Ratio"]
        J --> J2["Cash Flow to Sales"]
        J --> J3["Cash Flow to Net Income"]
    end
```

Sources: [tushare/stock/fundamental.py:22-510]()

## Implementation Details

### Data Source and Processing

```mermaid
flowchart LR
    subgraph "Data Source and Processing Flow"
        A["TuShare User"] --> B["get_xxx_data()"]
        B --> C["URL Construction"]
        C --> D["HTTP Request"]
        D --> E["External Financial Website"]
        E --> F["HTML Response"]
        F --> G["HTML Parsing<br>lxml.html"]
        G --> H["Data Extraction"]
        H --> I["DataFrame Construction"]
        I --> J["Data Cleaning"]
        J --> K["Return to User"]
    end
```

The module retrieves data from Chinese financial websites by:
1. Constructing appropriate URLs based on the requested data type
2. Making HTTP requests to these URLs
3. Parsing the HTML responses using lxml.html
4. Extracting the relevant data tables
5. Converting the tables to pandas DataFrames
6. Cleaning the data (handling missing values, formatting columns)
7. Returning the processed DataFrame to the user

Sources: [tushare/stock/fundamental.py:94-126](), [tushare/stock/fundamental.py:159-191]()

### Pagination Handling

Most of the fundamental data is retrieved using pagination to handle large datasets:

```python
nextPage = html.xpath('//div[@class=\"pages\"]/a[last()]/@onclick')
if len(nextPage)>0:
    pageNo = re.findall(r'\d+', nextPage[0])[0]
    return _get_report_data(year, quarter, pageNo, dataArr)
else:
    return dataArr
```

This recursive approach allows the module to retrieve all available data by following the pagination links in the source website.

Sources: [tushare/stock/fundamental.py:118-123]()

## Usage Examples

### Retrieving Basic Information

```python
import tushare as ts

# Get basic information for all listed companies
basics = ts.get_stock_basics()

# Filter companies by industry
electronics_companies = basics[basics['industry'] == '电子器件']

# Sort companies by PE ratio
low_pe_companies = basics.sort_values('pe')[:20]  # Top 20 lowest PE ratio
```

### Analyzing Financial Performance

```python
import tushare as ts
import matplotlib.pyplot as plt

# Get profitability data for a certain period
q4_2019 = ts.get_profit_data(2019, 4)

# Get top 10 companies by ROE
top_roe = q4_2019.sort_values('roe', ascending=False)[:10]

# Get detailed profit statement for a specific company
company_profit = ts.get_profit_statement('600518')
```

## Error Handling

The module implements retry mechanisms for handling network issues:

```python
def _get_report_data(year, quarter, pageNo, dataArr, 
                    retry_count=3, pause=0.001):
    for _ in range(retry_count):
        time.sleep(pause)
        try:
            # Request and data processing
            # ...
        except Exception as e:
            pass
    raise IOError(ct.NETWORK_URL_ERROR_MSG)
```

All data retrieval functions attempt multiple retries before failing, with a configurable retry count and pause duration between attempts.

Sources: [tushare/stock/fundamental.py:95-126]()

## Limitations

1. **Historical Data Availability**: For basic company information, data is only available from 2016-08-09 onwards.
2. **Network Dependency**: All functions require active internet connections as they scrape data from web sources.
3. **Performance**: Data retrieval may be slower for quarterly data that spans multiple pages.
4. **Data Freshness**: Data is only as current as the source websites, which may have delays in updating.

Sources: [tushare/stock/fundamental.py:26-27](), [tushare/stock/fundamental.py:49-51]()

---

# Page: Reference Data

# Reference Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/billboard_test.py](test/billboard_test.py)
- [test/ref_test.py](test/ref_test.py)
- [tushare/stock/reference.py](tushare/stock/reference.py)

</details>



## Overview

The Reference Data module in TuShare provides a collection of supplementary financial information essential for comprehensive investment research and analysis. These functions allow users to access various types of reference data including profit distribution plans, earnings forecasts, restricted stock data, fund holdings, margin trading information, and more from Chinese financial markets.

This module primarily focuses on auxiliary market data that complements the core trading and fundamental data systems. For fundamental financial data, see [Fundamental Data](#2.2).

Sources: [tushare/stock/reference.py:1-7]()

## Module Architecture

Reference Data is organized as a collection of functions within the TuShare stock data system. Each function targets a specific type of market reference information from various data sources.

```mermaid
graph TD
    User["User Application"] --> RefModule["Reference Data Module"]
    
    subgraph "Reference Data Functions"
        CorpFinance["Corporate Finance Functions"]
        MarketStruct["Market Structure Functions"] 
        NewIssues["New Issues Functions"]
        MarginTrade["Margin Trading Functions"]
        CapitalFlow["Capital Flow Functions"]
        Pledges["Stock Pledge Functions"]
    end
    
    RefModule --> CorpFinance
    RefModule --> MarketStruct
    RefModule --> NewIssues
    RefModule --> MarginTrade
    RefModule --> CapitalFlow
    RefModule --> Pledges
    
    CorpFinance --> |"profit_data()"| ProfitData["Profit Distribution Plans"]
    CorpFinance --> |"forecast_data()"| Forecast["Earnings Forecasts"]
    CorpFinance --> |"stock_issuance()"| Issuance["Stock Issuance Data"]
    
    MarketStruct --> |"xsg_data()"| XSG["Restricted Stock Data"]
    MarketStruct --> |"fund_holdings()"| Fund["Fund Holdings"]
    MarketStruct --> |"top10_holders()"| Top10["Top 10 Shareholders"]
    
    NewIssues --> |"new_stocks()"| IPO["IPO Data"]
    NewIssues --> |"new_cbonds()"| CBonds["Convertible Bonds"]
    
    MarginTrade --> |"sh_margins()"| SHMargin["Shanghai Margin"]
    MarginTrade --> |"sz_margins()"| SZMargin["Shenzhen Margin"]
    MarginTrade --> |"margin_detail()"| MarginDetail["Margin Details"]
    
    CapitalFlow --> |"moneyflow_hsgt()"| HSGT["HK-SH-SZ Connect"]
    
    Pledges --> |"stock_pledged()"| PledgeSummary["Pledge Summary"]
    Pledges --> |"pledged_detail()"| PledgeDetail["Pledge Details"]
    
    subgraph "External Data Sources"
        NetEase["NetEase Finance"]
        Exchanges["Stock Exchanges"]
        SZSE["Shenzhen Exchange"]
        SSE["Shanghai Exchange"]
        OSS["OSS Data Service"]
        EastMoney["East Money"]
    end
    
    ProfitData --> NetEase
    Forecast --> Exchanges
    XSG --> EastMoney
    Fund --> NetEase
    IPO --> Exchanges
    CBonds --> Exchanges
    SHMargin --> SSE
    SZMargin --> SZSE
    MarginDetail --> OSS
    HSGT --> EastMoney
    PledgeSummary --> OSS
    PledgeDetail --> OSS
    Issuance --> OSS
    Top10 --> Exchanges
```

Sources: [tushare/stock/reference.py:1-1093]()

## Data Flow and Implementation

The Reference Data module follows a consistent pattern for data retrieval, processing, and return:

```mermaid
flowchart LR
    subgraph "Input Parameters"
        Date["Date/Period Selection"]
        Codes["Stock Codes"]
        Filters["Filter Parameters"]
    end
    
    subgraph "Data Retrieval & Processing"
        Request["HTTP Request to Source"]
        Parse["HTML/JSON Parsing"]
        Transform["Data Transformation"]
        Formatting["Formatting & Cleaning"]
    end
    
    subgraph "Output"
        DataFrame["Pandas DataFrame"]
    end
    
    Date --> Request
    Codes --> Request
    Filters --> Request
    
    Request --> Parse
    Parse --> Transform
    Transform --> Formatting
    Formatting --> DataFrame
    
    subgraph "Implementation Details"
        Retries["Retry Mechanism"]
        ErrorHandling["Error Handling"]
        Pagination["Pagination Support"]
    end
    
    Retries --> Request
    ErrorHandling --> Request
    Pagination --> Parse
```

Sources: [tushare/stock/reference.py:27-152](), [tushare/stock/reference.py:205-261]()

## Corporate Finance Functions

### Profit Distribution Plans

Retrieves information about company profit distribution plans, including dividends and stock splits.

```python
profit_data(year=2017, top=25, retry_count=3, pause=0.001)
```

#### Parameters:
- **year**: The year of distribution plans
- **top**: Number of records to return (or 'all' for all records)
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns DataFrame with columns:
- **code**: Stock code
- **name**: Stock name
- **year**: Distribution year
- **report_date**: Announcement date
- **divi**: Dividend amount (per 10 shares)
- **shares**: Total bonus and transferred shares (per 10 shares)

Sources: [tushare/stock/reference.py:28-74]()

### Earnings Forecasts

Retrieves company earnings forecast data.

```python
forecast_data(year, quarter)
```

#### Parameters:
- **year**: Year (e.g., 2014)
- **quarter**: Quarter (1, 2, 3, or 4)

#### Returns DataFrame with columns:
- **code**: Stock code
- **name**: Stock name
- **type**: Type of forecast (increase, decrease, etc.)
- **report_date**: Release date
- **pre_eps**: Previous period EPS
- **range**: Forecasted range of change

Sources: [tushare/stock/reference.py:205-261]()

### Stock Issuance

Retrieves information about additional stock issuance.

```python
stock_issuance(start_date='', end_date='')
```

#### Parameters:
- **start_date**: Start date (YYYY-MM-DD)
- **end_date**: End date (YYYY-MM-DD)

#### Returns DataFrame with columns:
- **code**: Stock code
- **name**: Stock name
- **type**: Issuance type (private placement/public offering)
- **count**: Quantity
- **price**: Issuance price
- **close**: Recent closing price
- **issue_date**: Issuance date
- **list_date**: Listing date
- **locked_year**: Lock-up period (years)
- **prem**: Current premium (%)

Sources: [tushare/stock/reference.py:1050-1082]()

## Market Structure Functions

### Restricted Stock Lifting

Retrieves data on the lifting of trading restrictions on stocks.

```python
xsg_data(year=None, month=None, retry_count=3, pause=0.001)
```

#### Parameters:
- **year**: Year (defaults to current year)
- **month**: Month (defaults to current month)
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns DataFrame with columns:
- **code**: Stock code
- **name**: Stock name
- **date**: Lifting date
- **count**: Number of shares being unlocked (10,000 shares)
- **ratio**: Percentage of total shares

Sources: [tushare/stock/reference.py:263-311]()

### Fund Holdings

Retrieves data on institutional fund holdings of stocks.

```python
fund_holdings(year, quarter, retry_count=3, pause=0.001)
```

#### Parameters:
- **year**: Year (e.g., 2014)
- **quarter**: Quarter (1, 2, 3, or 4)
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns DataFrame with columns:
- **code**: Stock code
- **name**: Stock name
- **date**: Reporting date
- **nums**: Number of funds holding the stock
- **nlast**: Change from previous period
- **count**: Fund holdings (10,000 shares)
- **clast**: Change from previous period
- **amount**: Market value of holdings
- **ratio**: Percentage of floating shares

Sources: [tushare/stock/reference.py:314-391]()

### Top 10 Shareholders

Retrieves data on the top 10 shareholders of a stock.

```python
top10_holders(code=None, year=None, quarter=None, gdtype='0', retry_count=3, pause=0.001)
```

#### Parameters:
- **code**: Stock code
- **year**: Year (can be None)
- **quarter**: Quarter (can be None)
- **gdtype**: Shareholder type ('0' for all, '1' for major shareholders)
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns:
Two DataFrames:
1. Summary data with total holdings
2. Detailed data on each holder

Sources: [tushare/stock/reference.py:823-871]()

## New Issues Functions

### IPO Data

Retrieves information on new stock listings (IPOs).

```python
new_stocks(retry_count=3, pause=0.001)
```

#### Parameters:
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns DataFrame with columns:
- **code**: Stock code
- **xcode**: Subscription code
- **name**: Stock name
- **ipo_date**: Online issuance date
- **issue_date**: Listing date
- **amount**: Issue quantity (10,000 shares)
- **markets**: Online issue quantity (10,000 shares)
- **price**: Issue price (yuan)
- **pe**: Issuance P/E ratio
- **limit**: Individual subscription limit (10,000 shares)
- **funds**: Raised funds (100 million yuan)
- **ballot**: Online lottery rate (%)

Sources: [tushare/stock/reference.py:394-460]()

### Convertible Bonds

Retrieves information on new convertible bond issuances.

```python
new_cbonds(default=1, retry_count=3, pause=0.001)
```

#### Parameters:
- **default**: Return latest data if 1, otherwise return all historical data
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns DataFrame with columns:
- **bcode**: Bond code
- **bname**: Bond name
- **scode**: Stock code
- **sname**: Stock name
- **xcode**: Subscription code
- **amount**: Total issuance (100 million yuan)
- **marketprice**: Latest market price
- **convprice**: Conversion price
- **firstdayprice**: First day closing price
- **ipo_date**: Online issuance date
- **issue_date**: Listing date
- **ballot**: Winning rate (%)
- **return**: New issue return rate (%)
- **perreturn**: Return per winning share (10,000 yuan)

Sources: [tushare/stock/reference.py:462-534]()

## Margin Trading Functions

### Shanghai Margin Trading

Retrieves margin trading data for the Shanghai Stock Exchange.

```python
sh_margins(start=None, end=None, retry_count=3, pause=0.001)
```

#### Parameters:
- **start**: Start date (defaults to one year ago)
- **end**: End date (defaults to today)
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns DataFrame with columns:
- **opDate**: Trading date
- **rzye**: Financing balance (yuan)
- **rzmre**: Financing buying amount (yuan)
- **rqyl**: Securities lending balance (shares)
- **rqylje**: Securities lending balance amount (yuan)
- **rqmcl**: Securities lending selling volume
- **rzrqjyzl**: Total margin trading balance (yuan)

Sources: [tushare/stock/reference.py:538-616]()

### Shanghai Margin Details

Retrieves detailed margin trading data for specific stocks on the Shanghai Stock Exchange.

```python
sh_margin_details(date='', symbol='', start='', end='', retry_count=3, pause=0.001)
```

#### Parameters:
- **date**: Data date (YYYY-MM-DD, default '')
- **symbol**: Stock code (6-digit, default '')
- **start**: Start date (YYYY-MM-DD, default '')
- **end**: End date (YYYY-MM-DD, default '')
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns DataFrame with columns:
- **opDate**: Trading date
- **stockCode**: Stock code
- **securityAbbr**: Stock name
- **rzye**: Financing balance (yuan)
- **rzmre**: Financing buying amount (yuan)
- **rzche**: Financing repayment amount (yuan)
- **rqyl**: Securities lending balance (shares)
- **rqmcl**: Securities lending selling volume
- **rqchl**: Securities lending repayment volume

Sources: [tushare/stock/reference.py:619-710]()

### Shenzhen Margin Trading

Retrieves margin trading data for the Shenzhen Stock Exchange.

```python
sz_margins(start=None, end=None, retry_count=3, pause=0.001)
```

#### Parameters:
- **start**: Start date (defaults to last week)
- **end**: End date (defaults to today)
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns DataFrame with columns:
- **opDate**: Trading date (index)
- **rzmre**: Financing buying amount (yuan)
- **rzye**: Financing balance (yuan)
- **rqmcl**: Securities lending selling volume
- **rqyl**: Securities lending balance
- **rqye**: Securities lending balance (yuan)
- **rzrqye**: Total margin trading balance (yuan)

Sources: [tushare/stock/reference.py:713-776]()

### Shenzhen Margin Details

Retrieves detailed margin trading data for specific stocks on the Shenzhen Stock Exchange.

```python
sz_margin_details(date='', retry_count=3, pause=0.001)
```

#### Parameters:
- **date**: Data date (YYYY-MM-DD, default '')
- **retry_count**: Number of retries if connection fails
- **pause**: Pause between retries in seconds

#### Returns DataFrame with columns:
- **opDate**: Trading date
- **stockCode**: Stock code
- **securityAbbr**: Stock name
- **rzmre**: Financing buying amount (yuan)
- **rzye**: Financing balance (yuan)
- **rqmcl**: Securities lending selling volume
- **rqyl**: Securities lending balance
- **rqye**: Securities lending balance (yuan)
- **rzrqye**: Total margin trading balance (yuan)

Sources: [tushare/stock/reference.py:779-820]()

### Comprehensive Margin Data

Functions to retrieve consolidated margin trading data:

```python
margin_detail(date='')       # Comprehensive margin details for all stocks on a given date
margin_target(date='')       # Stocks eligible for margin trading on a given date
margin_offset(date)          # Securities eligible as collateral for margin trading
margin_zsl(date='', broker='')  # Margin trading collateral conversion rates by broker
```

Sources: [tushare/stock/reference.py:902-1047]()

## Capital Flow Functions

### Hong Kong-Shanghai-Shenzhen Connect Money Flow

Retrieves data on capital flows between Hong Kong, Shanghai and Shenzhen markets.

```python
moneyflow_hsgt()
```

#### Returns DataFrame with columns:
- **date**: Trading date
- **ggt_ss**: Hong Kong Stock Connect (Shanghai)
- **ggt_sz**: Hong Kong Stock Connect (Shenzhen)
- **hgt**: Shanghai-Hong Kong Connect
- **sgt**: Shenzhen-Hong Kong Connect
- **north_money**: Northbound capital flow
- **south_money**: Southbound capital flow

Sources: [tushare/stock/reference.py:874-899]()

## Stock Pledge Functions

### Stock Pledge Summary

Retrieves summary data on stock pledges.

```python
stock_pledged()
```

#### Returns DataFrame with columns:
- **code**: Stock code
- **name**: Stock name
- **deals**: Number of pledges
- **unrest_pledged**: Unrestricted shares pledged (10,000 shares)
- **rest_pledged**: Restricted shares pledged (10,000 shares)
- **totals**: Total shares
- **p_ratio**: Pledge ratio (%)

Sources: [tushare/stock/reference.py:975-992]()

### Stock Pledge Details

Retrieves detailed information on stock pledges.

```python
pledged_detail()
```

#### Returns DataFrame with columns:
- **code**: Stock code
- **name**: Stock name
- **ann_date**: Announcement date
- **pledgor**: Pledgor
- **pledgee**: Pledgee
- **volume**: Pledged volume
- **from_date**: Pledge date
- **end_date**: Release date

Sources: [tushare/stock/reference.py:995-1015]()

## Usage Examples

Below are some examples demonstrating how to use the Reference Data functions:

### Getting Profit Distribution Plans

```python
import tushare as ts

# Get the latest 20 profit distribution plans for 2021
df = ts.profit_data(year=2021, top=20)
print(df.head())
```

### Retrieving New Stock (IPO) Data

```python
import tushare as ts

# Get data on new stock listings
df = ts.new_stocks()
print(df.head())
```

### Checking Top 10 Shareholders

```python
import tushare as ts

# Get top 10 shareholders for a specific stock
summary, detail = ts.top10_holders(code='600036', year=2021, quarter=1)
print(summary.head())
print(detail.head())
```

### Monitoring Cross-border Capital Flows

```python
import tushare as ts

# Get Hong Kong-Shanghai-Shenzhen Connect money flow data
df = ts.moneyflow_hsgt()
print(df.head())
```

Sources: [test/ref_test.py:10-56]()

## Integration with TuShare System

The Reference Data module is an integral part of the TuShare data ecosystem, complementing other modules to provide a comprehensive financial data platform.

```mermaid
graph TD
    subgraph "TuShare API Surface"
        MainAPI["Main API Interface"]
    end
    
    subgraph "Core Data Modules"
        Trading["Trading Data"]
        Fundamental["Fundamental Data"]
        Reference["Reference Data"]
        Classification["Stock Classification"]
        Macro["Macroeconomic Data"]
    end
    
    MainAPI --> Trading
    MainAPI --> Fundamental
    MainAPI --> Reference
    MainAPI --> Classification
    MainAPI --> Macro
    
    Reference --> ProfitData["profit_data()"]
    Reference --> Forecast["forecast_data()"]
    Reference --> XSG["xsg_data()"]
    Reference --> FundHoldings["fund_holdings()"]
    Reference --> NewStocks["new_stocks()"]
    Reference --> NewCBonds["new_cbonds()"]
    Reference --> Margins["sh/sz_margins()"]
    Reference --> TopHolders["top10_holders()"]
    Reference --> HSGT["moneyflow_hsgt()"]
    Reference --> StockPledged["stock_pledged()"]
    
    Trading --> |"Used with"| ProfitData
    Trading --> |"Used with"| XSG
    
    Fundamental --> |"Enhances"| Forecast
    Fundamental --> |"Enhances"| TopHolders
    
    Classification --> |"Categorizes"| StockPledged
    Classification --> |"Categorizes"| FundHoldings
    
    Macro --> |"Provides context for"| HSGT
    Macro --> |"Provides context for"| Margins
```

Sources: [tushare/stock/reference.py:1-1093]()

---

# Page: Stock Classification

# Stock Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tushare/stock/classifying.py](tushare/stock/classifying.py)

</details>



## Purpose and Scope

The Stock Classification system in TuShare provides functionality to categorize stocks based on various classification schemes. This subsystem allows users to retrieve stocks organized by industry, concept, geographic region, board type, index membership, and special stock statuses.

Stock classification data is essential for portfolio analysis, sector rotation strategies, and understanding market segments. This document covers the implementation, data sources, and usage of the TuShare stock classification subsystem.

For information about reference data that complements classification information, see [Reference Data](#2.3).

Sources: [tushare/stock/classifying.py:3-9]()

## Classification System Overview

The Stock Classification system provides multiple ways to categorize Chinese stocks based on different criteria. It fetches data from various sources and presents it in a standardized pandas DataFrame format.

```mermaid
graph TB
    subgraph "TuShare Stock Classification System"
        classSys["Stock Classification API"]
        
        subgraph "Classification Categories"
            industry["Industry Classification"]
            concept["Concept Classification"]
            area["Geographic Classification"]
            board["Board Classification"]
            index["Index Membership"]
            status["Special Status"]
        end
        
        classSys --> industry
        classSys --> concept
        classSys --> area
        classSys --> board
        classSys --> index
        classSys --> status
        
        industry --> sina["Sina Industry Standard"]
        industry --> sw["SW Industry Standard"]
        
        board --> gem["GEM Board"]
        board --> sme["SME Board"]
        board --> st["ST Stocks"]
        
        index --> hs300["CSI 300 Index"]
        index --> sz50["SSE 50 Index"]
        index --> zz500["CSI 500 Index"]
        
        status --> suspended["Suspended Stocks"]
        status --> terminated["Terminated Stocks"]
    end
```

Sources: [tushare/stock/classifying.py:27-348]()

## Classification Categories

### Industry Classification

The system provides industry classification based on either Sina Finance or SW (申万, Shenwan) standards through the `get_industry_classified()` function. These standards categorize stocks based on their business activities and sectors.

```python
# Get industry classification data using Sina standard
df = ts.get_industry_classified()

# Get industry classification data using SW standard
df = ts.get_industry_classified(standard='sw')
```

Return DataFrame contains:
- `code`: Stock code 
- `name`: Stock name
- `c_name`: Industry name

Sources: [tushare/stock/classifying.py:27-59]()

### Concept Classification

Concept classification groups stocks by investment themes or concepts (such as 5G, blockchain, etc.) through the `get_concept_classified()` function.

```python
# Get concept classification data
df = ts.get_concept_classified()
```

Return DataFrame contains:
- `code`: Stock code
- `name`: Stock name
- `c_name`: Concept name

Additionally, `get_concepts()` provides concept board market data including price changes and top performers.

Sources: [tushare/stock/classifying.py:62-115]()

### Geographic Classification

The `get_area_classified()` function retrieves stocks grouped by geographic region based on company registration location.

```python
# Get geographic classification data
df = ts.get_area_classified()
```

Return DataFrame contains:
- `code`: Stock code
- `name`: Stock name
- `area`: Region name

Sources: [tushare/stock/classifying.py:118-132]()

### Board Classification

TuShare provides functions to retrieve stocks based on their listing board:

1. **GEM Board (创业板)**: Growth Enterprise Market, similar to NASDAQ
   ```python
   # Get GEM stocks (code starting with '3')
   df = ts.get_gem_classified()
   ```

2. **SME Board (中小板)**: Small and Medium Enterprise Board
   ```python
   # Get SME stocks (code starting with '002')
   df = ts.get_sme_classified()
   ```

3. **ST Stocks (Special Treatment)**: Stocks under financial distress or regulatory issues
   ```python
   # Get ST stocks
   df = ts.get_st_classified()
   ```

Sources: [tushare/stock/classifying.py:135-182]()

### Index Constituent Classification

Functions to get stocks that are members of major Chinese indices:

1. **CSI 300 Index (沪深300)**: Top 300 stocks from Shanghai and Shenzhen exchanges
   ```python
   # Get CSI 300 constituents and weights
   df = ts.get_hs300s()
   ```

2. **SSE 50 Index (上证50)**: Top 50 stocks from Shanghai exchange
   ```python
   # Get SSE 50 constituents
   df = ts.get_sz50s()
   ```

3. **CSI 500 Index (中证500)**: 500 mid-cap stocks from Chinese market
   ```python
   # Get CSI 500 constituents and weights
   df = ts.get_zz500s()
   ```

Return DataFrames include constituent stocks and their weights in the respective indices.

Sources: [tushare/stock/classifying.py:233-292]()

### Special Status Classification

Functions to identify stocks with special trading status:

1. **Terminated Stocks**: Delisted stocks
   ```python
   # Get delisted stocks
   df = ts.get_terminated()
   ```

2. **Suspended Stocks**: Stocks with suspended trading
   ```python
   # Get suspended stocks
   df = ts.get_suspended()
   ```

Return DataFrames include:
- `code`: Stock code
- `name`: Stock name
- `oDate`: Original listing date
- `tDate`: Termination/suspension date

Sources: [tushare/stock/classifying.py:295-348]()

## Implementation Details

### Data Retrieval Flow

The classification system follows a consistent pattern for retrieving and processing classification data:

```mermaid
flowchart LR
    subgraph "Data Retrieval Flow"
        start["Function Call"]
        api["External API/Source"]
        parse["Parse Response"]
        transform["Transform Data"]
        df["Return DataFrame"]
        
        start --> api
        api --> parse
        parse --> transform
        transform --> df
    end
```

Sources: [tushare/stock/classifying.py:27-348]()

### Data Sources

The classification system retrieves data from multiple sources:

| Classification Type | Primary Data Source | Secondary Source |
|---------------------|---------------------|------------------|
| Industry | Sina Finance, SW | Local CSV cache |
| Concept | OSS stored data | East Money (DFCF) |
| Area | Stock basics | N/A |
| Board | Stock basics | N/A |
| Index Membership | SSE, Index providers | Excel files via FTP |
| Special Status | Shanghai Stock Exchange | JSON API |

Sources: [tushare/stock/classifying.py:27-348]()

### Internal Utility Functions

The module uses several internal utility functions to support the classification data retrieval:

1. `_get_detail()`: Gets detailed stock data for a classification tag
2. `_get_type_data()`: Retrieves classification type data from a URL
3. `_random()`: Generates random numbers for API request parameters

These functions handle network requests, error handling, and data parsing.

Sources: [tushare/stock/classifying.py:185-356]()

## Classification Relationships

The following diagram shows the relationship between different classification systems and how they overlap:

```mermaid
graph TD
    stock["Stock"]
    
    subgraph "Primary Classifications"
        industry["Industry Classification"]
        concept["Concept Classification"]
        area["Geographic Classification"]
    end
    
    subgraph "Board Classifications"
        gem["GEM Board"]
        sme["SME Board"]
        main["Main Board"]
    end
    
    subgraph "Index Membership"
        hs300["CSI 300 Index"]
        sz50["SSE 50 Index"]
        zz500["CSI 500 Index"]
    end
    
    subgraph "Special Status"
        st["ST Status"]
        suspended["Suspended"]
        terminated["Terminated"]
    end
    
    stock --> industry
    stock --> concept
    stock --> area
    stock --> |"Board Type"| gem
    stock --> |"Board Type"| sme
    stock --> |"Board Type"| main
    stock --> |"Can be member of"| hs300
    stock --> |"Can be member of"| sz50
    stock --> |"Can be member of"| zz500
    stock --> |"May have"| st
    stock --> |"May be"| suspended
    stock --> |"May be"| terminated
```

Sources: [tushare/stock/classifying.py:27-348]()

## Integration with Other TuShare Subsystems

The Stock Classification system integrates with other TuShare subsystems, particularly the Fundamental Data subsystem (for accessing stock basics) and Reference Data.

```mermaid
graph TD
    subgraph "TuShare API"
        classSys["Stock Classification<br>classifying.py"]
        fundSys["Fundamental Data<br>fundamental.py"]
        refSys["Reference Data<br>reference.py"]
        tradingSys["Trading Data<br>trading.py"]
    end
    
    classSys --> |"Uses"| fundSys
    classSys --> |"Complements"| refSys
    
    subgraph "External Data Sources"
        sina["Sina Finance API"]
        dfcf["East Money API"]
        sse["Stock Exchange APIs"]
        oss["OSS Data Storage"]
    end
    
    classSys --> sina
    classSys --> dfcf
    classSys --> sse
    classSys --> oss
    
    subgraph "User Applications"
        sector["Sector Analysis"]
        theme["Thematic Investing"]
        screen["Stock Screening"]
    end
    
    classSys --> sector
    classSys --> theme
    classSys --> screen
```

Sources: [tushare/stock/classifying.py:11-18](), [tushare/stock/classifying.py:118-132]()

## Usage Examples

### Getting Industry Classification

```python
import tushare as ts

# Get industry classification using Sina standard
industry_df = ts.get_industry_classified()
print(industry_df.head())

# Get industry classification using SW standard
sw_industry_df = ts.get_industry_classified(standard='sw')
print(sw_industry_df.head())
```

### Getting Stocks by Concept

```python
import tushare as ts

# Get concept classification
concept_df = ts.get_concept_classified()
print(concept_df.head())

# Get concept board market data
concepts_market = ts.get_concepts()
print(concepts_market.head())
```

### Getting Index Constituents

```python
import tushare as ts

# Get CSI 300 constituents and weights
hs300_df = ts.get_hs300s()
print(hs300_df.head())

# Get SSE 50 constituents
sz50_df = ts.get_sz50s()
print(sz50_df.head())
```

### Filtering Stocks by Classification

```python
import tushare as ts

# Get all stocks
all_stocks = ts.get_stock_basics()

# Get industry classification
industry_df = ts.get_industry_classified()

# Filter for a specific industry
target_industry = "银行"
bank_stocks = industry_df[industry_df.c_name == target_industry]
print(bank_stocks)
```

Sources: [tushare/stock/classifying.py:27-348]()

---

# Page: LHB (Long Hu Bang) and Billboard Data

# LHB (Long Hu Bang) and Billboard Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tushare/stock/billboard.py](tushare/stock/billboard.py)
- [tushare/stock/ref_vars.py](tushare/stock/ref_vars.py)
- [tushare/util/dateu.py](tushare/util/dateu.py)
- [tushare/util/netbase.py](tushare/util/netbase.py)

</details>



## Purpose and Scope

This document covers the functionality for retrieving and analyzing "Long Hu Bang" (龙虎榜) data within TuShare. Long Hu Bang, which translates to "Dragon Tiger List," is a daily record published by Chinese stock exchanges that highlights stocks with unusual trading patterns and significant price movements. The TuShare billboard module provides functions to retrieve this data in structured format, including information about top trading stocks, active brokers, and institutional investors.

## Overview of LHB Data System

The LHB data system in TuShare provides access to five main types of data:

1. Daily top trading lists
2. Stock appearance statistics
3. Broker activity statistics
4. Institutional investor tracking
5. Institutional trading details

This data is primarily sourced from Eastern Money (东方财富) and Sina Finance (新浪财经), with the module handling data retrieval, parsing, and formatting.

### System Architecture

**Data Flow in LHB Module**

```mermaid
flowchart TD
    User["User Application"] -->|"Function Call"| BillboardModule["billboard.py Functions"]
    BillboardModule -->|"HTTP Request"| ExternalSources["External Data Sources"]
    ExternalSources -->|"HTML/JSON Response"| BillboardModule
    BillboardModule -->|"Parse & Transform"| DataFrames["Pandas DataFrames"]
    DataFrames -->|"Return Data"| User
    
    subgraph "External Data Sources"
        EastMoney["EastMoney (东方财富)"]
        SinaFinance["Sina Finance (新浪财经)"]
    end
    
    subgraph "Utility Support"
        DateUtils["dateu.py Date Utilities"]
        RefVars["ref_vars.py URLs & Constants"]
    end
    
    BillboardModule --> DateUtils
    BillboardModule --> RefVars
```

Sources: [tushare/stock/billboard.py:1-347](), [tushare/stock/ref_vars.py:1-53](), [tushare/util/dateu.py:1-129]()

**Function Relationships**

```mermaid
flowchart TD
    subgraph "Public API Functions"
        top_list["top_list()"] 
        cap_tops["cap_tops()"]
        broker_tops["broker_tops()"]
        inst_tops["inst_tops()"]
        inst_detail["inst_detail()"]
    end
    
    subgraph "Internal Implementation"
        _cap_tops["_cap_tops()"]
        _broker_tops["_broker_tops()"]
        _inst_tops["_inst_tops()"]
        _inst_detail["_inst_detail()"]
    end
    
    cap_tops -->|"Calls"| _cap_tops
    broker_tops -->|"Calls"| _broker_tops
    inst_tops -->|"Calls"| _inst_tops
    inst_detail -->|"Calls"| _inst_detail
    
    top_list -->|"Uses"| LHB_URL["LHB_URL"]
    _cap_tops -->|"Uses"| LHB_SINA_URL["LHB_SINA_URL"]
    _broker_tops -->|"Uses"| LHB_SINA_URL
    _inst_tops -->|"Uses"| LHB_SINA_URL
    _inst_detail -->|"Uses"| LHB_SINA_URL
```

Sources: [tushare/stock/billboard.py:28-96](), [tushare/stock/billboard.py:98-130](), [tushare/stock/billboard.py:162-187](), [tushare/stock/billboard.py:220-247](), [tushare/stock/billboard.py:281-305]()

## Core Functions

### 1. top_list

```python
top_list(date=None, retry_count=3, pause=0.001)
```

Retrieves daily LHB data showing stocks with unusual trading activities.

#### Parameters:
- `date`: String in 'YYYY-MM-DD' format. If None, uses the last trading day
- `retry_count`: Number of retries for failed requests
- `pause`: Pause time between retries in seconds

#### Return Value:
A pandas DataFrame with columns:

| Column | Description |
|--------|-------------|
| code | Stock code |
| name | Stock name |
| pchange | Price change percentage |
| amount | Trading amount (万元) |
| buy | Buy amount (万元) |
| bratio | Buy ratio (buy/turnover) |
| sell | Sell amount (万元) |
| sratio | Sell ratio (sell/turnover) |
| reason | Reason for appearing on the list |
| date | Trading date |

#### Implementation Details:
- Uses the East Money API endpoint defined in `LHB_URL` [tushare/stock/ref_vars.py:8]()
- Determines current date using `dateu.py` utilities when no date is provided
- Formats monetary values as 万元 (10,000 CNY)

Sources: [tushare/stock/billboard.py:28-96](), [tushare/stock/ref_vars.py:8-11]()

### 2. cap_tops

```python
cap_tops(days=5, retry_count=3, pause=0.001)
```

Retrieves statistics about individual stocks that have appeared on the LHB list multiple times within a specified period.

#### Parameters:
- `days`: Lookback period (5, 10, 30, or 60 days)
- `retry_count`: Number of retries for failed requests
- `pause`: Pause time between retries in seconds

#### Return Value:
A pandas DataFrame with columns:

| Column | Description |
|--------|-------------|
| code | Stock code |
| name | Stock name |
| count | Number of appearances on the list |
| bamount | Cumulative buy amount (万元) |
| samount | Cumulative sell amount (万元) |
| net | Net amount (bamount - samount) |
| bcount | Number of buying seats |
| scount | Number of selling seats |

#### Implementation Details:
- Uses the Sina Finance API endpoint with `ggtj` parameter
- Internally calls `_cap_tops()` for implementation
- Supports pagination for retrieving large datasets

Sources: [tushare/stock/billboard.py:98-130](), [tushare/stock/billboard.py:132-160](), [tushare/stock/ref_vars.py:26-27]()

### 3. broker_tops

```python
broker_tops(days=5, retry_count=3, pause=0.001)
```

Retrieves statistics about brokerage firms (trading departments) that have appeared on the LHB list multiple times.

#### Parameters:
- `days`: Lookback period (5, 10, 30, or 60 days)
- `retry_count`: Number of retries for failed requests
- `pause`: Pause time between retries in seconds

#### Return Value:
A pandas DataFrame with columns:

| Column | Description |
|--------|-------------|
| broker | Brokerage firm name |
| count | Number of appearances on the list |
| bamount | Cumulative buy amount (万元) |
| bcount | Number of buying seats |
| samount | Cumulative sell amount (万元) |
| scount | Number of selling seats |
| top3 | Top 3 stocks bought |

#### Implementation Details:
- Uses the Sina Finance API endpoint with `yytj` parameter
- Internally calls `_broker_tops()` for implementation
- Returns data with column names defined in `LHB_YYTJ_COLS`

Sources: [tushare/stock/billboard.py:162-187](), [tushare/stock/billboard.py:190-217](), [tushare/stock/ref_vars.py:26-28]()

### 4. inst_tops

```python
inst_tops(days=5, retry_count=3, pause=0.001)
```

Retrieves statistics about institutional investors that have appeared on the LHB list.

#### Parameters:
- `days`: Lookback period (5, 10, 30, or 60 days)
- `retry_count`: Number of retries for failed requests
- `pause`: Pause time between retries in seconds

#### Return Value:
A pandas DataFrame with columns:

| Column | Description |
|--------|-------------|
| code | Stock code |
| name | Stock name |
| bamount | Cumulative buy amount (万元) |
| bcount | Number of buying occurrences |
| samount | Cumulative sell amount (万元) |
| scount | Number of selling occurrences |
| net | Net amount (bamount - samount) |

#### Implementation Details:
- Uses the Sina Finance API endpoint with `jgzz` parameter
- Internally calls `_inst_tops()` for implementation
- Pads stock codes with leading zeros to ensure 6-digit formatting

Sources: [tushare/stock/billboard.py:220-247](), [tushare/stock/billboard.py:250-278](), [tushare/stock/ref_vars.py:26-30]()

### 5. inst_detail

```python
inst_detail(retry_count=3, pause=0.001)
```

Retrieves detailed information about institutional investor transactions for the most recent trading day.

#### Parameters:
- `retry_count`: Number of retries for failed requests
- `pause`: Pause time between retries in seconds

#### Return Value:
A pandas DataFrame with columns:

| Column | Description |
|--------|-------------|
| code | Stock code |
| name | Stock name |
| date | Trading date |
| bamount | Buy amount by institutions (万元) |
| samount | Sell amount by institutions (万元) |
| type | Type of institution/transaction |

#### Implementation Details:
- Uses the Sina Finance API endpoint with `jgmx` parameter
- Internally calls `_inst_detail()` for implementation
- Unlike other functions, this only retrieves the most recent data (no date parameter)

Sources: [tushare/stock/billboard.py:281-305](), [tushare/stock/billboard.py:308-335](), [tushare/stock/ref_vars.py:26-30]()

## Data Models and Constants

The billboard module relies on several predefined constants and column definitions in the `ref_vars.py` file:

### URL Constants

```python
LHB_URL = '%sdata.%s/DataCenter_V3/stock2016/TradeDetail/pagesize=200,page=1,sortRule=-1,sortType=,startDate=%s,endDate=%s,gpfw=0,js=vardata_tab_1.html'
LHB_SINA_URL = '%s%s/q/go.php/vLHBData/kind/%s/%s?last=%s&p=%s'
```

These URLs define the endpoints for accessing LHB data from East Money and Sina Finance respectively.

### Column Definitions

- `LHB_TMP_COLS`: Temporary column names from raw data
- `LHB_COLS`: Standardized column names for daily LHB data
- `LHB_GGTJ_COLS`: Column names for individual stock statistics
- `LHB_YYTJ_COLS`: Column names for brokerage firm statistics
- `LHB_JGZZ_COLS`: Column names for institutional investor statistics
- `LHB_JGMX_COLS`: Column names for detailed institutional investor transactions

### Category Constants

`LHB_KINDS`: List of categories for LHB data:
- `ggtj`: Individual stock statistics
- `yytj`: Brokerage firm statistics
- `jgzz`: Institutional investor statistics
- `jgmx`: Detailed institutional investor transactions

Sources: [tushare/stock/ref_vars.py:8-30]()

## Data Structure Relationships

```mermaid
erDiagram
    DailyLHB ||--o{ StockStats : "aggregated into"
    DailyLHB ||--o{ BrokerStats : "aggregated into"
    DailyLHB ||--o{ InstitutionStats : "aggregated into"
    
    DailyLHB {
        string code
        string name
        float pchange
        float amount
        float buy
        float sell
        string reason
        string date
    }
    
    StockStats {
        string code
        string name
        int count
        float bamount
        float samount
        float net
        int bcount
        int scount
    }
    
    BrokerStats {
        string broker
        int count
        float bamount
        float samount
        int bcount
        int scount
        string top3
    }
    
    InstitutionStats {
        string code
        string name
        float bamount
        float samount
        int bcount
        int scount
        float net
    }
    
    InstitutionDetail {
        string code
        string name
        string date
        float bamount
        float samount
        string type
    }
    
    InstitutionStats ||--o{ InstitutionDetail : "detailed in"
```

Sources: [tushare/stock/billboard.py:28-347](), [tushare/stock/ref_vars.py:10-30]()

## Usage Examples

### 1. Getting Daily LHB Data

```python
import tushare as ts

# Get the most recent LHB data
df = ts.top_list()
print(df.head())

# Get LHB data for a specific date
df = ts.top_list('2022-12-30')
print(df.head())
```

### 2. Analyzing Stock Appearance Statistics

```python
import tushare as ts

# Get stocks that appeared most frequently in the last 5 days
df = ts.cap_tops()
print(df.sort_values('count', ascending=False).head())

# Get stocks with the highest net buying in the last 30 days
df = ts.cap_tops(days=30)
print(df.sort_values('net', ascending=False).head())
```

### 3. Identifying Active Brokers

```python
import tushare as ts

# Get most active brokers in the last 10 days
df = ts.broker_tops(days=10)
print(df.sort_values('count', ascending=False).head())
```

### 4. Tracking Institutional Activity

```python
import tushare as ts

# Get stocks with highest institutional buying in the last 60 days
df = ts.inst_tops(days=60)
print(df.sort_values('bamount', ascending=False).head())

# Get detailed institutional transactions for the most recent day
df = ts.inst_detail()
print(df.head())
```

## Integration with Other TuShare Modules

The LHB data can be combined with other TuShare modules for comprehensive analysis:

- **Stock Trading Data** [Stock Trading Data](#2.1): Analyze price and volume patterns before and after a stock appears on the LHB list
- **Fundamental Data** [Fundamental Data](#2.2): Investigate relationships between financial metrics and institutional interest
- **Reference Data** [Reference Data](#2.3): Provide context about the companies appearing on the LHB list
- **Stock Classification** [Stock Classification](#2.4): Analyze sector trends in LHB appearances

## Technical Implementation Notes

1. **Date Handling**: The module uses utility functions from `dateu.py` to manage trading dates and automatically determine the most recent trading date when none is specified.

2. **Error Handling**: All functions implement retry mechanisms to handle temporary network issues, with configurable retry counts and pause durations.

3. **Data Formatting**: Monetary values are standardized to units of 10,000 CNY (万元) and displayed with consistent decimal precision.

4. **Pagination**: For functions that may return large datasets, the implementation handles pagination automatically through recursive function calls (e.g., `_cap_tops()`, `_broker_tops()`).

5. **Data Parsing**: The module handles different data formats from different sources:
   - JSON data from East Money API (used by `top_list()`)
   - HTML tables from Sina Finance (used by other functions)

Sources: [tushare/stock/billboard.py:28-347](), [tushare/util/dateu.py:27-29](), [tushare/util/dateu.py:102-108]()

## Limitations

1. Data availability depends on external sources that may change their APIs or structures.
2. Historical data may be limited, especially for older dates.
3. The LHB criteria are determined by stock exchanges and may change over time.
4. The module currently doesn't provide explanations for the specific reasons stocks appear on the LHB list.

---

# Page: News and Events

# News and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/classifying_test.py](test/classifying_test.py)
- [test/macro_test.py](test/macro_test.py)
- [test/news_test.py](test/news_test.py)
- [test/storing_test.py](test/storing_test.py)
- [test/trading_test.py](test/trading_test.py)
- [tushare/stock/news_vars.py](tushare/stock/news_vars.py)
- [tushare/stock/newsevent.py](tushare/stock/newsevent.py)

</details>



## Purpose and Scope

This document describes the News and Events system in TuShare, which provides functions for retrieving financial news, company announcements, and stock forum discussions. These capabilities help financial analysts stay informed about market events that may impact investment decisions. The system extracts data from various Chinese financial news sources, primarily Sina Finance.

For information about macroeconomic indicators, see [Macroeconomic Indicators](#2.7).

## System Overview

The News and Events system consists of three main components:
1. Financial news retrieval
2. Company announcements/notices
3. Stock forum discussions

Each component provides functions to fetch data and optionally retrieve content details.

```mermaid
graph TD
    User["User"] --> TuShare["TuShare API"]
    TuShare --> NewsSystem["News and Events System"]
    
    NewsSystem --> LatestNews["get_latest_news()"]
    NewsSystem --> CompanyNotices["get_notices()"]
    NewsSystem --> ForumMessages["guba_sina()"]
    
    LatestNews --> SinaNews["Sina Finance News API"]
    CompanyNotices --> ExchangeNotices["Stock Exchange Announcements"]
    ForumMessages --> SinaForums["Sina Finance Stock Forums"]
    
    LatestNews --> ContentFunc1["latest_content()"]
    CompanyNotices --> ContentFunc2["notice_content()"] 
    ForumMessages --> ContentFunc3["_guba_content()"]
    
    ContentFunc1 --> HTMLParsing["lxml HTML Parsing"]
    ContentFunc2 --> HTMLParsing
    ContentFunc3 --> HTMLParsing
    
    SinaNews --> NewsDF["pandas DataFrame"]
    ExchangeNotices --> NoticesDF["pandas DataFrame"]
    SinaForums --> ForumDF["pandas DataFrame"]
```

Sources: [tushare/stock/newsevent.py:1-221]()

## Data Acquisition Process

The News and Events system follows a consistent pattern for data acquisition:

```mermaid
flowchart LR
    Params["User Parameters"] --> Functions["News Functions"]
    Functions --> HTTPReq["HTTP Requests"]
    HTTPReq --> ExtSources["External Data Sources"]
    ExtSources --> RawData["Raw HTML/JSON Data"]
    RawData --> Parsing["HTML/JSON Parsing"]
    Parsing --> Cleaning["Data Cleaning"]
    Cleaning --> DataFrame["pandas DataFrame"]
    
    subgraph "News Functions"
        get_latest_news["get_latest_news()"]
        get_notices["get_notices()"]
        guba_sina["guba_sina()"]
    end
    
    subgraph "External Sources"
        SinaFinance["Sina Finance"]
        StockExchanges["Stock Exchanges"]
    end
```

Sources: [tushare/stock/newsevent.py:26-192]()

## Function Details

### Latest Financial News

The `get_latest_news` function retrieves the most recent financial news from Sina Finance.

```python
# Example usage
import tushare as ts
# Get latest 50 news items with content
news_df = ts.get_latest_news(top=50, show_content=True)
```

#### Parameters:
- `top`: Number of news items to retrieve (default is 80)
- `show_content`: Whether to include news content (default is False)

#### Return DataFrame Columns:
| Column | Description |
|--------|-------------|
| classify | News category |
| title | News headline |
| time | Publication time |
| url | News link |
| content | News content (only if show_content=True) |

Sources: [tushare/stock/newsevent.py:26-68](), [tushare/stock/news_vars.py:3-5]()

### Company Announcements

The `get_notices` function retrieves company announcements for a specific stock.

```python
# Example usage
import tushare as ts
# Get announcements for stock code 600848
notices_df = ts.get_notices(code='600848')
# Get content of first announcement
notice_text = ts.notice_content(notices_df.iloc[0]['url'])
```

#### Parameters:
- `code`: Stock code (required)
- `date`: Announcement date (optional)

#### Return DataFrame Columns:
| Column | Description |
|--------|-------------|
| title | Announcement title |
| type | Announcement type |
| date | Publication date |
| url | Announcement link |

Sources: [tushare/stock/newsevent.py:97-148](), [tushare/stock/news_vars.py:6-7]()

### Stock Forum Messages

The `guba_sina` function retrieves important messages from Sina Finance stock forums.

```python
# Example usage
import tushare as ts
# Get forum messages with content
forum_df = ts.guba_sina(show_content=True)
```

#### Parameters:
- `show_content`: Whether to include message content (default is False)

#### Return DataFrame Columns:
| Column | Description |
|--------|-------------|
| title | Message title |
| content | Message content (only if show_content=True) |
| ptime | Publication time |
| rcounts | Read count |

Sources: [tushare/stock/newsevent.py:151-192](), [tushare/stock/news_vars.py:8-9]()

## Implementation Details

### Function Relationships

```mermaid
graph TD
    get_latest_news["get_latest_news()"] --> latest_content["latest_content()"]
    get_latest_news --> _random["_random()"]
    get_notices["get_notices()"] --> notice_content["notice_content()"]
    guba_sina["guba_sina()"] --> _guba_content["_guba_content()"]
    
    latest_content --> html_parse1["lxml.html.parse()"]
    notice_content --> html_parse2["lxml.html.parse()"]
    _guba_content --> html_parse3["lxml.html.parse()"]
    
    get_latest_news --> LATEST_URL["news_vars.LATEST_URL"]
    get_latest_news --> LATEST_COLS["news_vars.LATEST_COLS"]
    get_notices --> NOTICE_INFO_URL["news_vars.NOTICE_INFO_URL"]
    get_notices --> NOTICE_INFO_CLS["news_vars.NOTICE_INFO_CLS"]
    guba_sina --> GUBA_SINA_URL["news_vars.GUBA_SINA_URL"]
    guba_sina --> GUBA_SINA_COLS["news_vars.GUBA_SINA_COLS"]
```

Sources: [tushare/stock/newsevent.py:26-221](), [tushare/stock/news_vars.py:1-9]()

### Content Retrieval Process

All three main functions can optionally retrieve the full content of news articles, announcements, or forum posts. The content retrieval process follows a similar pattern:

1. Make an HTTP request to the URL of the content
2. Parse the HTML response using lxml
3. Extract the relevant content using XPath expressions
4. Clean and format the content
5. Return the content as text or include it in the DataFrame

Sources: [tushare/stock/newsevent.py:71-94](), [tushare/stock/newsevent.py:132-148](), [tushare/stock/newsevent.py:195-212]()

## Common Usage Patterns

### Fetching Latest News with Content

```python
import tushare as ts

# Get the 50 latest news articles with full content
news = ts.get_latest_news(top=50, show_content=True)

# Display news titles and publication times
print(news[['title', 'time']])

# Access full content of first news item
first_news_content = news.iloc[0]['content']
```

### Monitoring Company Announcements

```python
import tushare as ts

# Get recent announcements for a specific stock
notices = ts.get_notices(code='600848')

# Sort by date (most recent first)
notices = notices.sort_values(by='date', ascending=False)

# Get full content of most recent announcement
latest_notice_url = notices.iloc[0]['url']
notice_content = ts.notice_content(latest_notice_url)
```

### Tracking Hot Topics in Stock Forums

```python
import tushare as ts

# Get popular forum posts with content
forum_posts = ts.guba_sina(show_content=True)

# Sort by read count (most popular first)
forum_posts = forum_posts.sort_values(by='rcounts', ascending=False)

# Display top 5 most-read posts
print(forum_posts.head(5)[['title', 'ptime', 'rcounts']])
```

Sources: [test/news_test.py:1-38]()

## Limitations and Considerations

1. **External Dependencies**: The system relies on external websites (primarily Sina Finance) which may change their structure or API, potentially breaking functionality.

2. **Encoding Issues**: The system handles Chinese characters, which may require proper encoding settings in your environment.

3. **Content Parsing**: HTML parsing may occasionally fail if the structure of news articles or announcements changes.

4. **Rate Limiting**: Excessive requests may result in IP blocking by the data sources.

5. **Chinese Focus**: The news and announcements are primarily in Chinese and focused on the Chinese financial markets.

Sources: [tushare/stock/newsevent.py:45-68](), [tushare/stock/newsevent.py:82-94](), [tushare/stock/newsevent.py:143-148](), [tushare/stock/newsevent.py:211-212]()

---

# Page: Macroeconomic Indicators

# Macroeconomic Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tushare/stock/macro.py](tushare/stock/macro.py)
- [tushare/stock/macro_vars.py](tushare/stock/macro_vars.py)

</details>



## Overview

The Macroeconomic Indicators module provides access to key economic data for China, including GDP metrics, price indices, interest rates, monetary supply figures, and foreign reserves. These functions allow users to retrieve historical macroeconomic data for economic analysis and financial modeling.

This page documents the macroeconomic data retrieval functions in the `macro.py` module of TuShare. For market-specific indicators like SHIBOR, see [SHIBOR and Interest Rate Data](#3.3).

Sources: [tushare/stock/macro.py:1-10]()

## System Architecture

The Macroeconomic Indicators module retrieves data from financial data providers (primarily Sina Finance) and returns standardized pandas DataFrames. The module uses a consistent pattern for data retrieval and processing.

```mermaid
flowchart TB
    subgraph "User Interface"
        UserCode["User Code"]
    end
    
    subgraph "TuShare Macroeconomic Module"
        direction LR
        MacroFunctions["Macro Functions
        (get_gdp_year, get_cpi, etc.)"]
        MacroVars["Macro Variables
        (URLs, Column Definitions)"]
    end
    
    subgraph "External Data Sources"
        SinaFinance["Sina Finance API"]
    end
    
    UserCode --> MacroFunctions
    MacroFunctions --> MacroVars
    MacroFunctions --> SinaFinance
    SinaFinance --> MacroFunctions
    MacroFunctions --> UserCode
```

Sources: [tushare/stock/macro.py:11-21](), [tushare/stock/macro_vars.py:1-19]()

## Available Indicators

The module provides the following categories of macroeconomic indicators:

1. **GDP Metrics** - Annual and quarterly GDP data, industry contributions
2. **Price Indices** - CPI and PPI data
3. **Monetary Indicators** - Money supply, reserve ratios
4. **Interest Rates** - Deposit and loan interest rates
5. **Foreign Reserves** - Gold and foreign currency reserves

```mermaid
graph TD
    MacroModule["Macroeconomic Indicators Module"]
    
    subgraph "GDP Metrics"
        GDPYear["get_gdp_year()"]
        GDPQuarter["get_gdp_quarter()"]
        GDPFor["get_gdp_for()"]
        GDPPull["get_gdp_pull()"]
        GDPContrib["get_gdp_contrib()"]
    end
    
    subgraph "Price Indices"
        CPI["get_cpi()"]
        PPI["get_ppi()"]
    end
    
    subgraph "Monetary Policy"
        DepositRate["get_deposit_rate()"]
        LoanRate["get_loan_rate()"]
        RRR["get_rrr()"]
    end
    
    subgraph "Money Supply"
        MoneySupply["get_money_supply()"]
        MoneySupplyBal["get_money_supply_bal()"]
    end
    
    subgraph "Reserves"
        Reserves["get_gold_and_foreign_reserves()"]
    end
    
    MacroModule --> GDPYear
    MacroModule --> GDPQuarter
    MacroModule --> GDPFor
    MacroModule --> GDPPull
    MacroModule --> GDPContrib
    MacroModule --> CPI
    MacroModule --> PPI
    MacroModule --> DepositRate
    MacroModule --> LoanRate
    MacroModule --> RRR
    MacroModule --> MoneySupply
    MacroModule --> MoneySupplyBal
    MacroModule --> Reserves
```

Sources: [tushare/stock/macro.py:23-421]()

## GDP Indicators

The module provides several functions to access different aspects of GDP data.

### Annual GDP Data

```python
get_gdp_year()
```

Retrieves annual GDP data including total GDP, per capita GDP, GNP, and contributions from primary, secondary, and tertiary industries.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| year | Statistical year |
| gdp | GDP (100 million yuan) |
| pc_gdp | Per capita GDP (yuan) |
| gnp | GNP (100 million yuan) |
| pi | Primary industry (100 million yuan) |
| si | Secondary industry (100 million yuan) |
| industry | Industrial output (100 million yuan) |
| cons_industry | Construction industry (100 million yuan) |
| ti | Tertiary industry (100 million yuan) |
| trans_industry | Transportation, storage, postal & telecommunications (100 million yuan) |
| lbdy | Wholesale, retail trade & catering (100 million yuan) |

Sources: [tushare/stock/macro.py:23-55](), [tushare/stock/macro_vars.py:7]()

### Quarterly GDP Data

```python
get_gdp_quarter()
```

Retrieves quarterly GDP data including total GDP and contributions from each industry with year-over-year growth rates.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| quarter | Statistical quarter |
| gdp | GDP (100 million yuan) |
| gdp_yoy | GDP year-over-year growth (%) |
| pi | Primary industry added value (100 million yuan) |
| pi_yoy | Primary industry year-over-year growth (%) |
| si | Secondary industry added value (100 million yuan) |
| si_yoy | Secondary industry year-over-year growth (%) |
| ti | Tertiary industry added value (100 million yuan) |
| ti_yoy | Tertiary industry year-over-year growth (%) |

Sources: [tushare/stock/macro.py:58-89](), [tushare/stock/macro_vars.py:8]()

### Three Major Demands' Contribution to GDP

```python
get_gdp_for()
```

Retrieves data on how final consumption, capital formation, and net exports contribute to GDP.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| year | Statistical year |
| end_for | Final consumption expenditure contribution rate (%) |
| for_rate | Final consumption expenditure pull (percentage points) |
| asset_for | Gross capital formation contribution rate (%) |
| asset_rate | Gross capital formation pull (percentage points) |
| goods_for | Net exports of goods and services contribution rate (%) |
| goods_rate | Net exports of goods and services pull (percentage points) |

Sources: [tushare/stock/macro.py:92-119](), [tushare/stock/macro_vars.py:9]()

### Three Major Industries' Pull on GDP

```python
get_gdp_pull()
```

Retrieves data on how the three major industries pull GDP growth.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| year | Statistical year |
| gdp_yoy | GDP year-over-year growth (%) |
| pi | Primary industry pull rate (%) |
| si | Secondary industry pull rate (%) |
| industry | Of which: Industry pull (%) |
| ti | Tertiary industry pull rate (%) |

Sources: [tushare/stock/macro.py:122-148](), [tushare/stock/macro_vars.py:10]()

### Three Major Industries' Contribution to GDP

```python
get_gdp_contrib()
```

Retrieves data on how the three major industries contribute to GDP.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| year | Statistical year |
| gdp_yoy | GDP year-over-year growth |
| pi | Primary industry contribution rate (%) |
| si | Secondary industry contribution rate (%) |
| industry | Of which: Industry contribution rate (%) |
| ti | Tertiary industry contribution rate (%) |

Sources: [tushare/stock/macro.py:151-177](), [tushare/stock/macro_vars.py:11]()

## Price Indices

### Consumer Price Index (CPI)

```python
get_cpi()
```

Retrieves the Consumer Price Index data, which measures changes in the price level of a market basket of consumer goods and services.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| month | Statistical month |
| cpi | Consumer Price Index |

Sources: [tushare/stock/macro.py:179-201](), [tushare/stock/macro_vars.py:12]()

### Producer Price Index (PPI)

```python
get_ppi()
```

Retrieves the Producer Price Index data, which measures the average changes in prices received by domestic producers for their output.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| month | Statistical month |
| ppiip | Industrial Producer Price Index |
| ppi | Producer Price Index for production materials |
| qm | Mining industry price index |
| rmi | Raw material industry price index |
| pi | Processing industry price index |
| cg | Consumer goods price index |
| food | Food price index |
| clothing | Clothing price index |
| roeu | General daily necessities price index |
| dcg | Durable consumer goods price index |

Sources: [tushare/stock/macro.py:204-238](), [tushare/stock/macro_vars.py:13]()

## Interest Rates and Monetary Policy

### Deposit Interest Rates

```python
get_deposit_rate()
```

Retrieves the deposit interest rates set by the central bank.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| date | Effective date |
| deposit_type | Type of deposit |
| rate | Interest rate (%) |

Sources: [tushare/stock/macro.py:241-265](), [tushare/stock/macro_vars.py:14]()

### Loan Interest Rates

```python
get_loan_rate()
```

Retrieves the loan interest rates set by the central bank.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| date | Effective date |
| loan_type | Type of loan |
| rate | Interest rate (%) |

Sources: [tushare/stock/macro.py:268-292](), [tushare/stock/macro_vars.py:15]()

### Reserve Requirement Ratio (RRR)

```python
get_rrr()
```

Retrieves the reserve requirement ratio data, which is the minimum fraction of customer deposits that banks must hold as reserves.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| date | Effective date |
| before | RRR before adjustment (%) |
| now | RRR after adjustment (%) |
| changed | Adjustment magnitude (%) |

Sources: [tushare/stock/macro.py:295-320](), [tushare/stock/macro_vars.py:16]()

## Money Supply

### Money Supply (Monthly)

```python
get_money_supply()
```

Retrieves monthly money supply data, including M0, M1, M2, and other indicators.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| month | Statistical month |
| m2 | M2 (money and quasi-money) (100 million yuan) |
| m2_yoy | M2 year-over-year growth (%) |
| m1 | M1 (narrow money) (100 million yuan) |
| m1_yoy | M1 year-over-year growth (%) |
| m0 | M0 (currency in circulation) (100 million yuan) |
| m0_yoy | M0 year-over-year growth (%) |
| cd | Demand deposits (100 million yuan) |
| cd_yoy | Demand deposits year-over-year growth (%) |
| qm | Quasi-money (100 million yuan) |
| qm_yoy | Quasi-money year-over-year growth (%) |
| ftd | Time deposits (100 million yuan) |
| ftd_yoy | Time deposits year-over-year growth (%) |
| sd | Savings deposits (100 million yuan) |
| sd_yoy | Savings deposits year-over-year growth (%) |
| rests | Other deposits (100 million yuan) |
| rests_yoy | Other deposits year-over-year growth (%) |

Sources: [tushare/stock/macro.py:323-361](), [tushare/stock/macro_vars.py:17]()

### Money Supply (Year-End Balance)

```python
get_money_supply_bal()
```

Retrieves year-end balance data for money supply indicators.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| year | Statistical year |
| m2 | M2 (money and quasi-money) (100 million yuan) |
| m1 | M1 (narrow money) (100 million yuan) |
| m0 | M0 (currency in circulation) (100 million yuan) |
| cd | Demand deposits (100 million yuan) |
| qm | Quasi-money (100 million yuan) |
| ftd | Time deposits (100 million yuan) |
| sd | Savings deposits (100 million yuan) |
| rests | Other deposits (100 million yuan) |

Sources: [tushare/stock/macro.py:364-394](), [tushare/stock/macro_vars.py:18]()

## Foreign Reserves

### Gold and Foreign Currency Reserves

```python
get_gold_and_foreign_reserves()
```

Retrieves data on China's gold and foreign currency reserves.

**Return DataFrame Columns:**
| Column | Description |
|--------|-------------|
| month | Statistical month |
| gold | Gold reserves (10,000 ounces) |
| foreign_reserves | Foreign exchange reserves (100 million USD) |

Sources: [tushare/stock/macro.py:397-421](), [tushare/stock/macro_vars.py:19]()

## Implementation Details

All macroeconomic functions follow a similar pattern:

1. Generate a random number for the API request
2. Construct a URL to query the Sina Finance API
3. Retrieve and parse the JSON data from the API
4. Convert the data into a pandas DataFrame with properly typed columns
5. Return the DataFrame to the user

```mermaid
sequenceDiagram
    participant User as "User"
    participant MacroFunction as "Macro Function"
    participant MacroVars as "Macro Variables"
    participant SinaFinance as "Sina Finance API"
    
    User->>MacroFunction: Call function (e.g., get_gdp_year())
    MacroFunction->>MacroVars: Get URL template and column definitions
    MacroFunction->>MacroVars: Generate random number
    MacroFunction->>SinaFinance: Construct URL and send request
    SinaFinance-->>MacroFunction: Return JSON data
    MacroFunction->>MacroFunction: Parse JSON response
    MacroFunction->>MacroFunction: Create DataFrame with defined columns
    MacroFunction->>MacroFunction: Apply data type conversions and handling
    MacroFunction-->>User: Return formatted DataFrame
```

Sources: [tushare/stock/macro.py:23-55](), [tushare/stock/macro_vars.py:3-6](), [tushare/stock/macro_vars.py:21-25]()

## Usage Example

Here's a simple example of how to use the macroeconomic indicators module:

```python
import tushare as ts

# Get annual GDP data
gdp_annual = ts.get_gdp_year()
print(gdp_annual.head())

# Get CPI data
cpi_data = ts.get_cpi()
print(cpi_data.head())

# Get money supply data
money_supply = ts.get_money_supply()
print(money_supply.head())
```

For time-series analysis, it's common to combine macroeconomic indicators with market data:

```python
import tushare as ts
import pandas as pd
import matplotlib.pyplot as plt

# Get quarterly GDP growth and SSE Composite Index data
gdp = ts.get_gdp_quarter()
sse = ts.get_k_data('000001', index=True, start='2006-01-01')

# Prepare data for comparison
gdp['quarter'] = pd.to_datetime(gdp['quarter'])
gdp.set_index('quarter', inplace=True)
sse['date'] = pd.to_datetime(sse['date'])
sse.set_index('date', inplace=True)

# Resample SSE data to quarterly frequency
sse_quarterly = sse['close'].resample('Q').last()

# Plot GDP growth vs market performance
fig, ax1 = plt.subplots(figsize=(12, 6))
ax2 = ax1.twinx()
gdp['gdp_yoy'].plot(ax=ax1, color='black', label='GDP YoY (%)')
sse_quarterly.plot(ax=ax2, color='gray', label='SSE Composite')
plt.title('China GDP Growth vs SSE Composite Index')
plt.legend()
plt.show()
```

Sources: [tushare/stock/macro.py:23-55](), [tushare/stock/macro.py:58-89]()

---

# Page: Alternative Markets

# Alternative Markets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)
- [test/nav_test.py](test/nav_test.py)
- [tushare/coins/market.py](tushare/coins/market.py)
- [tushare/fund/cons.py](tushare/fund/cons.py)
- [tushare/fund/nav.py](tushare/fund/nav.py)
- [tushare/futures/__init__.py](tushare/futures/__init__.py)
- [tushare/futures/cons.py](tushare/futures/cons.py)
- [tushare/futures/domestic.py](tushare/futures/domestic.py)

</details>



The Alternative Markets module in TuShare provides access to financial market data beyond traditional stock markets. This includes futures contracts, investment funds, interbank offered rates, and cryptocurrency markets. These alternative markets offer different investment vehicles, risk profiles, and trading opportunities compared to standard equity markets.

For information about the main stock market data, see [Stock Data System](#2).

## Overview

The Alternative Markets module comprises several subsystems that connect to different data sources to retrieve market information for various non-equity financial instruments. The system allows users to obtain historical and real-time data for analysis, research, and trading purposes.

```mermaid
graph TD
    subgraph "Alternative Markets"
        Futures["Futures Markets Module"]
        Funds["Fund NAV Module"]
        Shibor["SHIBOR Module"]
        Crypto["Cryptocurrency Module"]
    end
    
    Futures --> FuturesExchanges["Exchange Data Sources"]
    FuturesExchanges --> CFFEX["China Financial\nFutures Exchange"]
    FuturesExchanges --> SHFE["Shanghai Futures\nExchange"]
    FuturesExchanges --> CZCE["Zhengzhou Commodity\nExchange"]
    FuturesExchanges --> DCE["Dalian Commodity\nExchange"]
    
    Funds --> SinaFunds["Sina Finance Fund Data"]
    
    Shibor --> ShiborOrg["SHIBOR.org"]
    
    Crypto --> CryptoExchanges["Cryptocurrency Exchanges"]
    CryptoExchanges --> Huobi["Huobi Exchange"]
    CryptoExchanges --> OKCoin["OKCoin Exchange"]
    CryptoExchanges --> CHBTC["CHBTC Exchange"]
    
    User[/"User Application"/] --> |"import tushare as ts"| TuShare["TuShare API"]
    TuShare --> Futures
    TuShare --> Funds
    TuShare --> Shibor
    TuShare --> Crypto
```

Sources: `tushare/futures/domestic.py`, `tushare/fund/nav.py`, `tushare/coins/market.py`

## Futures Market Data

The futures market data subsystem provides access to trading information from Chinese futures exchanges. It covers various commodity and financial futures contracts, offering daily trading data including prices, volumes, and open interest.

### Available Exchanges

TuShare supports the following Chinese futures exchanges:

| Exchange Code | Full Name | Description |
|--------------|-----------|-------------|
| CFFEX | China Financial Futures Exchange | Offers financial futures like stock index futures |
| SHFE | Shanghai Futures Exchange | Offers commodity futures like metals and energy |
| CZCE | Zhengzhou Commodity Exchange | Offers agricultural and commodity futures |
| DCE | Dalian Commodity Exchange | Offers agricultural and industrial futures |

### Function Interface

The main function for retrieving futures data is `get_future_daily`, which serves as a unified interface to all supported exchanges:

```mermaid
sequenceDiagram
    participant User
    participant get_future_daily
    participant ExchangeSpecificFunctions
    participant ExchangeAPI
    participant DataFrame
    
    User->>get_future_daily: "Call with market, start, end"
    Note over get_future_daily: "Select appropriate exchange function"
    
    alt market = "CFFEX"
        get_future_daily->>ExchangeSpecificFunctions: "get_cffex_daily"
    else market = "CZCE"
        get_future_daily->>ExchangeSpecificFunctions: "get_czce_daily"
    else market = "SHFE"
        get_future_daily->>ExchangeSpecificFunctions: "get_shfe_daily"
    else market = "DCE"
        get_future_daily->>ExchangeSpecificFunctions: "get_dce_daily"
    end
    
    ExchangeSpecificFunctions->>ExchangeAPI: "HTTP requests with date parameters"
    ExchangeAPI-->>ExchangeSpecificFunctions: "Raw JSON/HTML data"
    ExchangeSpecificFunctions->>ExchangeSpecificFunctions: "Parse and process data"
    ExchangeSpecificFunctions-->>DataFrame: "Convert to DataFrame"
    DataFrame-->>get_future_daily: "Return processed data"
    get_future_daily-->>User: "Return futures DataFrame"
```

Sources: `tushare/futures/domestic.py:401-450`

### Data Fields

The futures data is returned as a pandas DataFrame with the following columns:

| Field | Description |
|-------|-------------|
| symbol | Contract code |
| date | Trading date |
| open | Opening price |
| high | Highest price |
| low | Lowest price |
| close | Closing price |
| volume | Trading volume |
| open_interest | Open interest |
| turnover | Trading value |
| settle | Settlement price |
| pre_settle | Previous settlement price |
| variety | Contract type |

### Usage Example

```python
import tushare as ts

# Get daily data for a specific date range from CFFEX
df = ts.get_future_daily(start='2021-01-01', end='2021-01-10', market='CFFEX')

# Get daily data from SHFE for the current day
df = ts.get_future_daily(market='SHFE')
```

Sources: `tushare/futures/domestic.py`

## Fund NAV Data

The Fund NAV module provides access to Net Asset Value (NAV) data for various types of investment funds in China. This includes open-ended funds, closed-ended funds, and graded subfunds.

### Fund Types

TuShare supports the following types of funds:

| Function | Fund Type | Description |
|----------|-----------|-------------|
| get_nav_open | Open-ended funds | Includes equity, mixed, bond, monetary, and QDII funds |
| get_nav_close | Closed-ended funds | Includes equity and bond funds |
| get_nav_grading | Graded subfunds | Includes fixed income, leveraged, and index funds |

### Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Fund NAV Data System"
        get_nav_open["get_nav_open()"]
        get_nav_close["get_nav_close()"]
        get_nav_grading["get_nav_grading()"]
        get_nav_history["get_nav_history()"]
        get_fund_info["get_fund_info()"]
    end
    
    SinaAPI["Sina Finance Fund API"]
    DataProcessing["Data Processing Functions"]
    
    User[/"User Application"/]-->get_nav_open
    User-->get_nav_close
    User-->get_nav_grading
    User-->get_nav_history
    User-->get_fund_info
    
    get_nav_open-->|"Request fund count"|SinaAPI
    get_nav_close-->|"Request fund count"|SinaAPI
    get_nav_grading-->|"Request fund count"|SinaAPI
    get_nav_history-->|"Request historical data"|SinaAPI
    get_fund_info-->|"Request fund info"|SinaAPI
    
    SinaAPI-->|"Raw JSON data"|DataProcessing
    DataProcessing-->|"_parse_fund_data()"|PandasDF["Pandas DataFrame"]
    DataProcessing-->|"_parse_nav_history_data()"|PandasDF
    
    PandasDF-->User
    
    style SinaAPI fill:#f9f,stroke:#333
    style DataProcessing fill:#f9f,stroke:#333
```

Sources: `tushare/fund/nav.py:25-419`

### Data Fields

The fund NAV data is returned as a pandas DataFrame with fields including:

#### Open-ended Funds
- symbol: Fund code
- sname: Fund name
- per_nav: Unit NAV
- total_nav: Accumulated NAV
- nav_rate: Growth rate (%)
- nav_date: NAV date
- fund_manager: Fund manager
- jjlx: Fund type
- jjzfe: Fund total shares

#### Historical NAV Data
- date: Publication date
- value: Fund NAV (for equity/mixed/QDII funds) or annual yield (for monetary/bond funds)
- total: Accumulated NAV (for equity/mixed/QDII funds) or 10,000-unit yield (for monetary/bond funds)
- change: NAV growth rate (for equity/mixed/QDII funds)

### Usage Example

```python
import tushare as ts

# Get NAV data for all open-ended funds
open_funds = ts.get_nav_open()

# Get NAV data for equity funds only
equity_funds = ts.get_nav_open('equity')

# Get historical NAV data for a specific fund
hist_data = ts.get_nav_history('000001', start='2020-01-01', end='2020-12-31')

# Get fund information
fund_info = ts.get_fund_info('000001')
```

Sources: `tushare/fund/nav.py`, `tushare/fund/cons.py`

## Cryptocurrency Market Data

The cryptocurrency module provides access to data from major Chinese cryptocurrency exchanges, offering real-time market data for various digital currencies.

### Supported Exchanges

TuShare supports the following cryptocurrency exchanges:

| Code | Exchange | Description |
|------|----------|-------------|
| hb | Huobi | Major Chinese cryptocurrency exchange |
| ok | OKCoin | Large cryptocurrency exchange |
| chbtc | CHBTC | Chinese Bitcoin exchange platform |

### Data Types and Functions

```mermaid
graph LR
    subgraph "Cryptocurrency Data Module"
        coins_tick["coins_tick()"]
        coins_bar["coins_bar()"]
        coins_snapshot["coins_snapshot()"]
        coins_trade["coins_trade()"]
    end
    
    coins_tick -->|"Real-time price data"| TickData["Tick Data\n- Open/High/Low/Close\n- Volume\n- Buy/Sell prices"]
    coins_bar -->|"K-line data"| KlineData["Candlestick Data\n- Date\n- Open/High/Low/Close\n- Volume"]
    coins_snapshot -->|"Order book data"| SnapshotData["Market Depth\n- Asks (sell orders)\n- Bids (buy orders)"]
    coins_trade -->|"Recent trades"| TradeData["Transaction Data\n- Trade ID\n- Price\n- Amount\n- Type (buy/sell)"]
    
    ExchangeAPI["Exchange APIs"] --> coins_tick
    ExchangeAPI --> coins_bar
    ExchangeAPI --> coins_snapshot
    ExchangeAPI --> coins_trade
    
    User[/"User Application"/] --> coins_tick
    User --> coins_bar
    User --> coins_snapshot
    User --> coins_trade
```

Sources: `tushare/coins/market.py:86-249`

### Supported Cryptocurrencies

The main cryptocurrencies supported include:

- BTC (Bitcoin)
- LTC (Litecoin)
- ETH (Ethereum)
- ETC (Ethereum Classic)
- BCC/BCH (Bitcoin Cash)
- EOS (EOS)
- QTUM (Quantum)
- HSR (Hshare)

### Data Period Types

For the `coins_bar` function, the following time periods are supported:

| Code | Description |
|------|-------------|
| D | Daily K-line |
| W | Weekly K-line |
| M | Monthly K-line |
| 1MIN | 1-minute K-line |
| 5MIN | 5-minute K-line |
| 15MIN | 15-minute K-line |
| 30MIN | 30-minute K-line |
| 60MIN | 60-minute K-line |

### Usage Example

```python
import tushare as ts

# Get real-time tick data for Bitcoin from Huobi
btc_tick = ts.coins_tick(broker='hb', code='btc')

# Get daily K-line data for Bitcoin from OKCoin
btc_daily = ts.coins_bar(broker='ok', code='btc', ktype='D')

# Get market depth (order book) for Litecoin
ltc_depth = ts.coins_snapshot(broker='hb', code='ltc', size='10')

# Get recent trade data for Ethereum
eth_trades = ts.coins_trade(broker='chbtc', code='eth')
```

Sources: `tushare/coins/market.py`

## SHIBOR and Interest Rate Data

The SHIBOR (Shanghai Interbank Offered Rate) module provides access to interbank offered rate data, which serves as a reference for financial institutions in China.

Note: The specific implementation details for this module are not available in the provided code files, but the functionality is mentioned in the system architecture and table of contents.

### Usage Example (Conceptual)

```python
import tushare as ts

# Get SHIBOR data
shibor_data = ts.shibor_data()

# Get SHIBOR quote data
shibor_quote = ts.shibor_quote_data()
```

## Conclusion

The Alternative Markets module in TuShare provides a comprehensive set of tools for accessing and analyzing data from various non-equity financial markets. By supporting futures, funds, cryptocurrencies, and interbank rates, it enables users to conduct research and analysis across a diverse range of financial instruments.

The module is designed with a consistent interface pattern, allowing users to easily retrieve data in the form of pandas DataFrames, which can then be used for further analysis or integration with other financial analysis tools.

---

# Page: Futures Market Data

# Futures Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/nav_test.py](test/nav_test.py)
- [tushare/fund/cons.py](tushare/fund/cons.py)
- [tushare/fund/nav.py](tushare/fund/nav.py)
- [tushare/futures/__init__.py](tushare/futures/__init__.py)
- [tushare/futures/cons.py](tushare/futures/cons.py)
- [tushare/futures/domestic.py](tushare/futures/domestic.py)

</details>



This document covers the functionality provided by TuShare for accessing futures market data from Chinese futures exchanges. It details the available functions, data sources, and usage patterns for retrieving historical and current futures trading information.

For information about other markets, see [Alternative Markets](#3) or for stock data, see [Stock Data System](#2).

## System Architecture

The futures market data system integrates with multiple Chinese futures exchanges through their respective web APIs. The system provides both exchange-specific functions and a unified interface to retrieve data across date ranges.

```mermaid
graph TD
    User["User/Client Application"] --> |"import tushare as ts"| TuShare["TuShare API"]
    TuShare --> |"ts.get_future_daily()"| GetFutureDaily["get_future_daily()"]
    
    GetFutureDaily --> GetCFFEXDaily["get_cffex_daily()"]
    GetFutureDaily --> GetCZCEDaily["get_czce_daily()"]
    GetFutureDaily --> GetSHFEDaily["get_shfe_daily()"]
    GetFutureDaily --> GetDCEDaily["get_dce_daily()"]
    
    GetCFFEXDaily --> CFFEX["CFFEX API"]
    GetCZCEDaily --> CZCE["CZCE API"]
    GetSHFEDaily --> SHFE["SHFE API"]
    GetSHFEVWAP["get_shfe_vwap()"] --> SHFEVWAP["SHFE VWAP API"]
    GetSHFEDaily --> GetSHFEVWAP
    GetDCEDaily --> DCE["DCE API"]
    
    CFFEX --> DataFrameOutput["pandas DataFrame"]
    CZCE --> DataFrameOutput
    SHFE --> DataFrameOutput
    SHFEVWAP --> DataFrameOutput
    DCE --> DataFrameOutput
    
    DataFrameOutput --> User
```

Sources: [tushare/futures/domestic.py:26-450]()

## Supported Exchanges

The module provides access to data from four major Chinese futures exchanges:

| Exchange | Description | Primary Function |
|----------|-------------|------------------|
| CFFEX | China Financial Futures Exchange | `get_cffex_daily` |
| CZCE | Zhengzhou Commodity Exchange | `get_czce_daily` |
| SHFE | Shanghai Futures Exchange | `get_shfe_daily` |
| DCE | Dalian Commodity Exchange | `get_dce_daily` |

Sources: [tushare/futures/domestic.py:26-398]()

## Data Retrieval Process

The data retrieval process follows a consistent pattern across all exchange-specific functions:

```mermaid
sequenceDiagram
    participant User
    participant TuShare as "TuShare Function"
    participant Exchange as "Exchange API"
    participant Parser as "Data Parser"
    participant DataFrame

    User->>TuShare: Call get_xxx_daily(date)
    activate TuShare
    TuShare->>TuShare: Convert date parameter
    TuShare->>Exchange: HTTP Request
    activate Exchange
    Exchange-->>TuShare: Return data (HTML/JSON)
    deactivate Exchange
    TuShare->>Parser: Parse response
    activate Parser
    Parser-->>TuShare: Structured data
    deactivate Parser
    TuShare->>DataFrame: Create DataFrame
    TuShare-->>User: Return DataFrame
    deactivate TuShare
```

Sources: [tushare/futures/domestic.py:26-398]()

## Key Functions

### Exchange-Specific Functions

#### CFFEX (China Financial Futures Exchange)

```python
get_cffex_daily(date=None)
```

Retrieves daily trading data from the China Financial Futures Exchange.

- **Parameters:**
  - `date`: Trading date (YYYY-MM-DD, YYYYMMDD, or datetime.date object). Defaults to today.
- **Returns:** 
  - DataFrame with trading data or None if no data available

Sources: [tushare/futures/domestic.py:26-86]()

#### CZCE (Zhengzhou Commodity Exchange)

```python
get_czce_daily(date=None, type="future")
```

Retrieves daily trading data from the Zhengzhou Commodity Exchange.

- **Parameters:**
  - `date`: Trading date (YYYY-MM-DD, YYYYMMDD, or datetime.date object). Defaults to today.
  - `type`: Data type, either "future" or "option"
- **Returns:** 
  - DataFrame with trading data or None if no data available

Sources: [tushare/futures/domestic.py:89-180]()

#### SHFE (Shanghai Futures Exchange)

```python
get_shfe_daily(date=None)
```

Retrieves daily trading data from the Shanghai Futures Exchange.

- **Parameters:**
  - `date`: Trading date (YYYY-MM-DD, YYYYMMDD, or datetime.date object). Defaults to today.
- **Returns:** 
  - DataFrame with trading data or None if no data available

Sources: [tushare/futures/domestic.py:218-267]()

```python
get_shfe_vwap(date=None)
```

Retrieves volume-weighted average price data from the Shanghai Futures Exchange.

- **Parameters:**
  - `date`: Trading date (YYYY-MM-DD, YYYYMMDD, or datetime.date object). Defaults to today.
- **Returns:** 
  - DataFrame with VWAP data or None if no data available

Sources: [tushare/futures/domestic.py:183-215]()

#### DCE (Dalian Commodity Exchange)

```python
get_dce_daily(date=None, type="future", retries=0)
```

Retrieves daily trading data from the Dalian Commodity Exchange.

- **Parameters:**
  - `date`: Trading date (YYYY-MM-DD, YYYYMMDD, or datetime.date object). Defaults to today.
  - `type`: Data type, either "future" or "option"
  - `retries`: Number of retry attempts (has built-in retry mechanism)
- **Returns:** 
  - DataFrame with trading data or None if no data available

Sources: [tushare/futures/domestic.py:270-398]()

### Date Range Function

```python
get_future_daily(start=None, end=None, market='CFFEX')
```

High-level function that retrieves futures data for a date range from a specified market.

- **Parameters:**
  - `start`: Start date (YYYY-MM-DD, YYYYMMDD, or datetime.date object). Defaults to today.
  - `end`: End date (YYYY-MM-DD, YYYYMMDD, or datetime.date object). Defaults to today.
  - `market`: Exchange code ('CFFEX', 'CZCE', 'SHFE', or 'DCE'). Defaults to 'CFFEX'.
- **Returns:** 
  - DataFrame with concatenated trading data for the date range or None if no data available

Sources: [tushare/futures/domestic.py:401-450]()

## Data Structure

The returned DataFrames typically contain the following standard columns:

| Column | Description |
|--------|-------------|
| `symbol` | Contract code |
| `date` | Trading date |
| `open` | Opening price |
| `high` | Highest price |
| `low` | Lowest price |
| `close` | Closing price |
| `volume` | Trading volume |
| `open_interest` | Open interest |
| `turnover` | Turnover amount |
| `settle` | Settlement price |
| `pre_settle` | Previous settlement price |
| `variety` | Contract type |

For option data from CZCE or DCE, additional fields may include:

| Column | Description |
|--------|-------------|
| `delta` | Option delta value |
| `implied_volatility` | Implied volatility |
| `exercise_volume` | Exercise volume |

Sources: [tushare/futures/domestic.py:26-398]()

## Example Usage

### Retrieving Data for a Specific Date

```python
import tushare as ts

# Get today's CFFEX data
cffex_data = ts.get_cffex_daily()

# Get CZCE futures data for a specific date
czce_data = ts.get_czce_daily(date='2023-01-15')

# Get DCE options data
dce_options = ts.get_dce_daily(date='2023-01-15', type='option')
```

### Retrieving Data for a Date Range

```python
import tushare as ts

# Get SHFE data for a one-week period
shfe_week_data = ts.get_future_daily(
    start='2023-01-01', 
    end='2023-01-07',
    market='SHFE'
)
```

## Implementation Details

### Data Sources and HTTP Requests

Each exchange function constructs specific URLs to access the exchange's web API. These URLs and other constants are defined in a constants module that is imported at the beginning of the futures module:

```python
from tushare.futures import domestic_cons as ct
```

The module uses Python's standard HTTP request libraries to fetch data from exchange APIs:

```python
try:
    from urllib.request import urlopen, Request
    from urllib.parse import urlencode
    from urllib.error import HTTPError
    from http.client import IncompleteRead
except ImportError:
    from urllib import urlencode
    from urllib2 import urlopen, Request
    from urllib2 import HTTPError
    from httplib import IncompleteRead
```

Sources: [tushare/futures/domestic.py:9-23]()

### Error Handling

The module implements several error handling mechanisms:

1. HTTP errors are caught and handled with appropriate messaging
2. For DCE, there's a built-in retry mechanism for transient network issues
3. Each function checks for valid data before processing, returning None if no data is available

For example, the DCE function has specific retry logic:

```python
def get_dce_daily(date=None, type="future", retries=0):
    # ...
    if retries > 3:
        print("maximum retires for DCE market data: ", day.strftime("%Y%m%d"))
        return
    # ...
    try:
        response = urlopen(Request(url, method='POST', headers=ct.DCE_HEADERS)).read().decode('utf8')
    except IncompleteRead as reason:
        return get_dce_daily(day, retries=retries+1)
    except HTTPError as reason:
        if reason.code == 504:
            return get_dce_daily(day, retries=retries+1)
        # ...
```

Sources: [tushare/futures/domestic.py:270-348]()

## International Futures Support

While the primary focus is on Chinese futures exchanges, the codebase includes some constants for international futures in [tushare/futures/cons.py](), suggesting potential support for international markets, though with less extensive implementation than domestic futures.

Sources: [tushare/futures/cons.py:1-18]()

---

# Page: Fund NAV Data

# Fund NAV Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/nav_test.py](test/nav_test.py)
- [tushare/fund/cons.py](tushare/fund/cons.py)
- [tushare/fund/nav.py](tushare/fund/nav.py)
- [tushare/futures/domestic.py](tushare/futures/domestic.py)

</details>



## Overview

This document describes the Fund Net Asset Value (NAV) data acquisition system in TuShare. The system provides comprehensive access to various types of fund data in the Chinese financial market, including open-end funds, closed-end funds, and grading funds. It allows users to retrieve both current and historical NAV data, as well as detailed fund information.

The Fund NAV system is part of TuShare's Alternative Markets module as shown in the system architecture diagrams. For information about Futures Market Data, see [Futures Market Data](#3.1). For SHIBOR and Interest Rate Data, see [SHIBOR and Interest Rate Data](#3.3).

Sources: [tushare/fund/nav.py:1-10]()

## System Architecture

The Fund NAV Data system is designed to retrieve, parse, and structure fund data from external financial data sources (primarily Sina Finance). Below is an architecture diagram showing how the Fund NAV module integrates with the TuShare system:

```mermaid
flowchart TB
    User["User Application"] --> TuShare["TuShare API"]
    
    subgraph "TuShare Alternative Markets"
        TuShare --> FundNavModule["Fund NAV Module (nav.py)"]
        TuShare --> FuturesModule["Futures Module (domestic.py)"]
        TuShare --> ShiborModule["SHIBOR Module"]
        TuShare --> CryptoModule["Cryptocurrency Module"]
    end
    
    FundNavModule --> FundConstants["Fund Constants (cons.py)"]
    FundNavModule --> DateUtils["Date Utilities (dateu.py)"]
    
    FundNavModule --> DataRetrieval["Data Retrieval Functions"]
    
    DataRetrieval --> OpenFundData["get_nav_open()"]
    DataRetrieval --> ClosedFundData["get_nav_close()"]
    DataRetrieval --> GradingFundData["get_nav_grading()"]
    DataRetrieval --> HistoricalNAV["get_nav_history()"]
    DataRetrieval --> FundInfo["get_fund_info()"]
    
    DataRetrieval --> ExternalAPI["External APIs (Sina Finance)"]
    
    ExternalAPI --> DataParsing["Data Parsing & Processing"]
    DataParsing --> PandasDF["Pandas DataFrame"]
    
    PandasDF --> User
```

Sources: [tushare/fund/nav.py:25-420](), [tushare/fund/cons.py:1-159]()

## Data Flow Process

The following diagram illustrates the data flow process for retrieving fund NAV data:

```mermaid
sequenceDiagram
    participant User
    participant NavModule as "nav.py Module"
    participant ConsModule as "cons.py (Constants)"
    participant Network as "Network Requests"
    participant SinaFinance as "Sina Finance API"
    participant Parser as "JSON Parser"
    participant DataFrame as "Pandas DataFrame"
    
    User->>NavModule: Call fund data function
    NavModule->>ConsModule: Get API URLs and constants
    NavModule->>SinaFinance: Request data count
    SinaFinance->>NavModule: Return total data count
    NavModule->>SinaFinance: Request full data
    SinaFinance->>NavModule: Return raw JSON data
    NavModule->>Parser: Parse JSON response
    Parser->>NavModule: Return structured data
    NavModule->>DataFrame: Convert to DataFrame
    DataFrame->>NavModule: Format and clean data
    NavModule->>User: Return final DataFrame
```

Sources: [tushare/fund/nav.py:281-308](), [tushare/fund/nav.py:310-333]()

## Core Functions

The Fund NAV module provides five primary functions for retrieving different types of fund data:

| Function | Description | Data Source | Return Format |
|----------|-------------|-------------|--------------|
| `get_nav_open()` | Retrieves data for open-end funds | Sina Finance | Pandas DataFrame |
| `get_nav_close()` | Retrieves data for closed-end funds | Sina Finance | Pandas DataFrame |
| `get_nav_grading()` | Retrieves data for grading funds | Sina Finance | Pandas DataFrame |
| `get_nav_history()` | Retrieves historical NAV data for a specific fund | Sina Finance | Pandas DataFrame |
| `get_fund_info()` | Retrieves basic information about a specific fund | Sina Finance | Pandas DataFrame |

Sources: [tushare/fund/nav.py:25-276]()

### Open-End Funds (`get_nav_open`)

The `get_nav_open` function retrieves current NAV data for open-end funds. Users can filter by fund type.

```python
def get_nav_open(fund_type='all')
```

**Parameters:**
- `fund_type`: Fund category to retrieve. Options include:
  - 'all': All open-end funds
  - 'equity': Equity funds
  - 'mix': Mixed funds
  - 'bond': Bond funds
  - 'monetary': Monetary funds
  - 'qdii': QDII funds

**Return DataFrame Columns:**
- `symbol`: Fund code
- `sname`: Fund name
- `per_nav`: NAV per unit
- `total_nav`: Accumulated NAV
- `yesterday_nav`: Previous day NAV
- `nav_a`: NAV change amount
- `nav_rate`: NAV change rate (%)
- `nav_date`: NAV date
- `fund_manager`: Fund manager
- `jjlx`: Fund type
- `jjzfe`: Fund total shares

Sources: [tushare/fund/nav.py:25-76](), [tushare/fund/cons.py:54-56]()

### Closed-End Funds (`get_nav_close`)

The `get_nav_close` function retrieves NAV data for closed-end funds with filtering options.

```python
def get_nav_close(fund_type='all', sub_type='all')
```

**Parameters:**
- `fund_type`: Primary fund category
  - 'all': All closed-end funds
  - 'fbqy': Closed equity funds
  - 'fbzq': Closed bond funds
- `sub_type`: Secondary fund category (varies by `fund_type`)

**Return DataFrame Columns:**
- `symbol`: Fund code
- `sname`: Fund name
- `per_nav`: NAV per unit
- `total_nav`: Accumulated NAV
- `nav_rate`: NAV change rate (%)
- `discount_rate`: Discount rate (%)
- `nav_date`: NAV date
- `start_date`: Establishment date
- `end_date`: Expiration date
- `fund_manager`: Fund manager
- `jjlx`: Fund type
- `jjzfe`: Fund total shares

Sources: [tushare/fund/nav.py:79-136](), [tushare/fund/cons.py:66-68]()

### Grading Funds (`get_nav_grading`)

The `get_nav_grading` function retrieves NAV data for grading funds (structured funds).

```python
def get_nav_grading(fund_type='all', sub_type='all')
```

**Parameters:**
- `fund_type`: Primary fund category
  - 'all': All grading funds
  - 'fjgs': Fixed income grading funds
  - 'fjgg': Leveraged grading funds
- `sub_type`: Secondary fund category (varies by `fund_type`)

**Return DataFrame Columns:**
Similar to closed-end funds with specialized categorization.

Sources: [tushare/fund/nav.py:139-190](), [tushare/fund/cons.py:71-73]()

### Historical NAV Data (`get_nav_history`)

The `get_nav_history` function retrieves historical NAV data for a specific fund.

```python
def get_nav_history(code, start=None, end=None, retry_count=3, pause=0.001, timeout=10)
```

**Parameters:**
- `code`: Fund code (e.g., '000001')
- `start`: Start date (format: 'YYYY-MM-DD')
- `end`: End date (format: 'YYYY-MM-DD')
- `retry_count`: Number of retries if request fails
- `pause`: Pause between retries (seconds)
- `timeout`: Request timeout (seconds)

**Return DataFrame Columns:**
- For equity/mixed/QDII funds:
  - `date`: Publication date (index)
  - `value`: NAV per unit
  - `total`: Accumulated NAV
  - `change`: NAV change rate (%)
- For monetary/bond funds:
  - `date`: Publication date (index)
  - `value`: Annualized yield
  - `total`: 10,000 unit income
  - `change`: Change rate (%)

Sources: [tushare/fund/nav.py:193-419](), [tushare/fund/cons.py:107-119]()

### Fund Information (`get_fund_info`)

The `get_fund_info` function retrieves basic information about a specific fund.

```python
def get_fund_info(code)
```

**Parameters:**
- `code`: Fund code (e.g., '000001')

**Return DataFrame Columns:**
- `jjqc`: Full fund name
- `jjjc`: Abbreviated fund name
- `symbol`: Fund code
- `clrq`: Establishment date
- `ssrq`: Listing date
- `xcr`: Duration
- `ssdd`: Listing location
- `Type1Name`: Operation mode
- `Type2Name`: Fund type
- `Type3Name`: Secondary classification
- `jjgm`: Fund size (100 million yuan)
- `jjfe`: Total fund shares (100 million shares)
- `jjltfe`: Circulating shares (100 million shares)
- `jjferq`: Fund share date
- `quarter`: Listing quarter
- `glr`: Fund manager
- `tgr`: Fund custodian

Sources: [tushare/fund/nav.py:236-278](), [tushare/fund/cons.py:61-63]()

## Implementation Details

### Data Source Implementation

The system retrieves data from Sina Finance APIs. The implementation involves:

1. Constructing URLs with appropriate parameters
2. Making HTTP requests to retrieve data
3. Parsing JSON responses
4. Transforming data into pandas DataFrames

```mermaid
graph TD
    subgraph "External API URLs"
        SINA_NAV_COUNT_URL["SINA_NAV_COUNT_URL (Get data count)"]
        SINA_NAV_DATA_URL["SINA_NAV_DATA_URL (Get data)"]
        SINA_NAV_HISTROY_COUNT_URL["SINA_NAV_HISTROY_COUNT_URL (Get history count)"]
        SINA_NAV_HISTROY_DATA_URL["SINA_NAV_HISTROY_DATA_URL (Get history data)"]
        SINA_FUND_INFO_URL["SINA_FUND_INFO_URL (Get fund info)"]
    end
    
    subgraph "Helper Functions"
        _get_fund_num["_get_fund_num() - Get fund count"]
        _parse_fund_data["_parse_fund_data() - Parse fund data"]
        _get_nav_histroy_num["_get_nav_histroy_num() - Get history count"]
        _parse_nav_history_data["_parse_nav_history_data() - Parse history data"]
    end
    
    subgraph "Main Functions"
        get_nav_open["get_nav_open()"]
        get_nav_close["get_nav_close()"]
        get_nav_grading["get_nav_grading()"]
        get_nav_history["get_nav_history()"]
        get_fund_info["get_fund_info()"]
    end
    
    get_nav_open --> _get_fund_num
    get_nav_open --> _parse_fund_data
    get_nav_close --> _get_fund_num
    get_nav_close --> _parse_fund_data
    get_nav_grading --> _get_fund_num
    get_nav_grading --> _parse_fund_data
    
    get_nav_history --> get_fund_info
    get_nav_history --> _get_nav_histroy_num
    get_nav_history --> _parse_nav_history_data
    
    _get_fund_num --> SINA_NAV_COUNT_URL
    _parse_fund_data --> SINA_NAV_DATA_URL
    _get_nav_histroy_num --> SINA_NAV_HISTROY_COUNT_URL
    _get_nav_histroy_num --> SINA_NAV_HISTROY_COUNT_CUR_URL
    _parse_nav_history_data --> SINA_NAV_HISTROY_DATA_URL
    _parse_nav_history_data --> SINA_NAV_HISTROY_DATA_CUR_URL
    get_fund_info --> SINA_FUND_INFO_URL
```

Sources: [tushare/fund/nav.py:281-419](), [tushare/fund/cons.py:81-92]()

### Fund Type Classification

The Fund NAV system handles multiple fund categories and subcategories, as defined in the constants module:

1. Open-end funds:
   - All open funds
   - Equity funds
   - Mixed funds
   - Bond funds
   - Monetary funds
   - QDII funds

2. Closed-end funds:
   - All closed funds
   - Closed equity funds (with subcategories: traditional, innovative)
   - Closed bond funds (with subcategories: stable, aggressive, pure bond)

3. Grading funds:
   - All grading funds
   - Fixed income grading funds (with subcategories)
   - Leveraged grading funds (with subcategories)

The classification system is implemented through type codes in the constants module, which are used in the API URLs to filter the data.

Sources: [tushare/fund/cons.py:23-46]()

## Usage Examples

### Retrieving Open-End Fund Data

```python
import tushare as ts

# Get all open-end funds
all_funds = ts.get_nav_open()

# Get equity funds
equity_funds = ts.get_nav_open('equity')

# Get bond funds
bond_funds = ts.get_nav_open('bond')
```

### Retrieving Historical NAV Data

```python
import tushare as ts

# Get historical NAV data for a specific fund
# Fund code: '000001', from '2020-01-01' to '2020-12-31'
hist_data = ts.get_nav_history('000001', '2020-01-01', '2020-12-31')
```

### Retrieving Fund Information

```python
import tushare as ts

# Get basic information for a specific fund
# Fund code: '000001'
fund_info = ts.get_fund_info('000001')
```

Sources: [test/nav_test.py:18-101]()

## Common Issues and Troubleshooting

1. **Network Errors**: The system includes retry mechanisms for network failures.
2. **Data Type Handling**: Different fund types return different data structures, handled by the appropriate parsing functions.
3. **Timeout Handling**: Configurable timeout parameters are available for dealing with slow connections.
4. **Empty Results**: Some requests may return no data if the specified fund type has no entries for the given period.

Sources: [tushare/fund/nav.py:365-419]()

---

# Page: SHIBOR and Interest Rate Data

# SHIBOR and Interest Rate Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/fund_test.py](test/fund_test.py)
- [test/shibor_test.py](test/shibor_test.py)

</details>



## Purpose

This document covers the SHIBOR (Shanghai Interbank Offered Rate) and interest rate data functionality in TuShare. The module provides functions to retrieve historical SHIBOR rates, quotes, moving averages, as well as LPR (Loan Prime Rate) data from Chinese financial markets. For information on other financial market indicators, see [Macroeconomic Indicators](#2.7).

## Overview

SHIBOR is the Shanghai Interbank Offered Rate, a daily reference rate based on the interest rates at which banks offer to lend unsecured funds to other banks in the Shanghai wholesale money market. It serves as a key benchmark for interest rates in the Chinese financial system, similar to how LIBOR functions globally.

The LPR (Loan Prime Rate) is another important reference rate in China's financial system, based on loan rates that commercial banks charge their most creditworthy customers.

These interest rate indicators are crucial for:
- Monetary policy analysis
- Financial market research
- Interest rate risk management
- Pricing of financial derivatives

## Module Structure

The SHIBOR and interest rate data functions are implemented in the `tushare.stock.shibor` module. Based on the test files, these functions can be accessed through the TuShare API surface.

### Module Implementation Diagram

```mermaid
graph TD
    subgraph "Code Structure"
        TuShare["tushare Package"]
        Stock["stock Module"]
        Shibor["shibor.py Module"]
        
        TuShare --> Stock
        Stock --> Shibor
        
        Shibor --> SD["shibor_data()"]
        Shibor --> SQ["shibor_quote_data()"]
        Shibor --> SM["shibor_ma_data()"]
        Shibor --> LD["lpr_data()"]
        Shibor --> LM["lpr_ma_data()"]
    end
```

Sources: [test/shibor_test.py:4]()

### API Interface

TuShare exposes the SHIBOR functions through its main API interface, allowing users to access them directly after importing the TuShare package:

```mermaid
graph TD
    User["User Code"] --> |"import tushare as ts"| TuShare["TuShare API"]
    TuShare --> |"ts.shibor_data()"| SD["tushare.stock.shibor.shibor_data()"]
    TuShare --> |"ts.shibor_quote_data()"| SQ["tushare.stock.shibor.shibor_quote_data()"]
    TuShare --> |"ts.shibor_ma_data()"| SM["tushare.stock.shibor.shibor_ma_data()"]
    TuShare --> |"ts.lpr_data()"| LD["tushare.stock.shibor.lpr_data()"]
    TuShare --> |"ts.lpr_ma_data()"| LM["tushare.stock.shibor.lpr_ma_data()"]
    
    SD --> DataFrame["Pandas DataFrame"]
    SQ --> DataFrame
    SM --> DataFrame
    LD --> DataFrame
    LM --> DataFrame
```

Sources: [test/shibor_test.py:4](), [test/shibor_test.py:13-30]()

## Available Functions

The `tushare.stock.shibor` module provides the following functions:

### shibor_data(year)

Retrieves SHIBOR base rate data for the specified year.

**Parameters:**
- `year` (int, optional): The year for which to retrieve data. If not provided, retrieves data for the current year.

**Returns:**
- Pandas DataFrame containing SHIBOR base rate data

**Example usage:**
```python
import tushare as ts

# Get SHIBOR data for 2014
shibor_data = ts.shibor_data(2014)
```

Sources: [test/shibor_test.py:12-14]()

### shibor_quote_data(year)

Retrieves SHIBOR quote data for the specified year. This includes the quotes from various banks that are used to calculate the SHIBOR rates.

**Parameters:**
- `year` (int, optional): The year for which to retrieve data. If not provided, retrieves data for the current year.

**Returns:**
- Pandas DataFrame containing SHIBOR quote data

**Example usage:**
```python
import tushare as ts

# Get SHIBOR quote data for 2014
shibor_quote = ts.shibor_quote_data(2014)
```

Sources: [test/shibor_test.py:16-18]()

### shibor_ma_data(year)

Retrieves SHIBOR moving average data for the specified year.

**Parameters:**
- `year` (int, optional): The year for which to retrieve data. If not provided, retrieves data for the current year.

**Returns:**
- Pandas DataFrame containing SHIBOR moving average data

**Example usage:**
```python
import tushare as ts

# Get SHIBOR moving average data for 2014
shibor_ma = ts.shibor_ma_data(2014)
```

Sources: [test/shibor_test.py:20-22]()

### lpr_data(year)

Retrieves LPR (Loan Prime Rate) data for the specified year.

**Parameters:**
- `year` (int, optional): The year for which to retrieve data. If not provided, retrieves data for the current year.

**Returns:**
- Pandas DataFrame containing LPR data

**Example usage:**
```python
import tushare as ts

# Get LPR data for 2014
lpr_data = ts.lpr_data(2014)
```

Sources: [test/shibor_test.py:24-26]()

### lpr_ma_data(year)

Retrieves LPR (Loan Prime Rate) moving average data for the specified year.

**Parameters:**
- `year` (int, optional): The year for which to retrieve data. If not provided, retrieves data for the current year.

**Returns:**
- Pandas DataFrame containing LPR moving average data

**Example usage:**
```python
import tushare as ts

# Get LPR moving average data for 2014
lpr_ma = ts.lpr_ma_data(2014)
```

Sources: [test/shibor_test.py:28-30]()

## Data Flow

The following diagram illustrates how data flows through the SHIBOR module:

```mermaid
flowchart LR
    User["User Application"] --> |"Function Call"| TuShare["tushare.__init__"]
    TuShare --> |"API Call"| Shibor["tushare.stock.shibor"]
    Shibor --> |"HTTP Request"| External["External Data Source"]
    External --> |"Raw Data"| Shibor
    Shibor --> |"Data Processing"| DataFrame["Pandas DataFrame"]
    DataFrame --> User
```

Sources: [test/shibor_test.py:4]()

## Position in TuShare Architecture

The SHIBOR module is part of the alternative markets data subsystem in TuShare. It complements other financial data modules to provide a comprehensive set of tools for financial analysis.

```mermaid
graph TD
    subgraph "TuShare System Architecture"
        Init["tushare.__init__.py"]
        
        subgraph "Stock Data"
            Trading["trading.py"]
            Fundamental["fundamental.py"]
        end
        
        subgraph "Alternative Markets"
            Shibor["shibor.py"]
            Futures["futures.py"]
            Fund["fund.py"]
            Crypto["crypto.py"]
        end
        
        subgraph "Economic Context"
            Macro["macro.py"]
            News["news.py"]
        end
        
        Init --> Trading
        Init --> Fundamental
        Init --> Shibor
        Init --> Futures
        Init --> Fund
        Init --> Crypto
        Init --> Macro
        Init --> News
    end
```

## Expected Data Formats

While the specific structure varies by function, the expected DataFrame formats are:

### shibor_data() DataFrame

| date       | ON     | 1W     | 2W     | 1M     | 3M     | 6M     | 9M     | 1Y     |
|------------|--------|--------|--------|--------|--------|--------|--------|--------|
| 2014-01-01 | 2.8920 | 3.3550 | 3.7450 | 3.9950 | 4.8950 | 5.1250 | 5.1000 | 5.1050 |
| 2014-01-02 | 2.8795 | 3.3075 | 3.6975 | 3.9475 | 4.8475 | 5.0775 | 5.0525 | 5.0575 |
| ...        | ...    | ...    | ...    | ...    | ...    | ...    | ...    | ...    |

Where:
- `date`: The date of the rate
- `ON`: Overnight rate
- `1W`: 1-week rate
- `2W`: 2-week rate
- `1M`: 1-month rate
- `3M`: 3-month rate
- `6M`: 6-month rate
- `9M`: 9-month rate
- `1Y`: 1-year rate

### lpr_data() DataFrame

| date       | 1Y     |
|------------|--------|
| 2014-01-01 | 5.7000 |
| 2014-01-02 | 5.7000 |
| ...        | ...    |

Where:
- `date`: The date of the rate
- `1Y`: 1-year Loan Prime Rate

## Integration with Financial Analysis

The SHIBOR and interest rate data can be integrated with other TuShare data for comprehensive financial analysis:

```mermaid
flowchart LR
    subgraph "Data Collection"
        Shibor["tushare.stock.shibor"]
        Stock["Stock Market Data"]
        Macro["Macroeconomic Data"]
    end
    
    subgraph "Analysis"
        RateAnalysis["Interest Rate Analysis"]
        MarketImpact["Market Impact Assessment"]
        PolicyAnalysis["Monetary Policy Analysis"]
    end
    
    Shibor --> RateAnalysis
    Shibor --> MarketImpact
    Shibor --> PolicyAnalysis
    
    Stock --> MarketImpact
    Macro --> PolicyAnalysis
    
    RateAnalysis --> Investment["Investment Decisions"]
    MarketImpact --> Investment
    PolicyAnalysis --> Investment
```

## Related Pages
- For information about macroeconomic indicators, see [Macroeconomic Indicators](#2.7)
- For information about futures market data, see [Futures Market Data](#3.1)
- For information about fund NAV data, see [Fund NAV Data](#3.2)

---

# Page: Cryptocurrency Market Data

# Cryptocurrency Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)
- [tushare/coins/market.py](tushare/coins/market.py)

</details>



## Purpose and Scope

This document covers the cryptocurrency market data functionality provided by TuShare, which enables users to retrieve real-time and historical data for various cryptocurrencies from multiple exchanges. The module offers functions to access price tickers, candlestick (K-line) data, order book snapshots, and trade execution information, providing a comprehensive set of tools for cryptocurrency market analysis.

For information about other alternative markets, see [Alternative Markets](#3).

Sources: [tushare/coins/market.py:1-9]()

## System Architecture

The cryptocurrency data module in TuShare follows a straightforward architecture that connects to multiple cryptocurrency exchanges through their public APIs, retrieves data in JSON format, and processes it into pandas DataFrames or Panels for easy analysis.

```mermaid
flowchart TD
    subgraph "TuShare API Surface"
        TS["tushare.py"]
    end
    
    subgraph "Cryptocurrency Module"
        Market["market.py"]
        Tick["coins_tick()"]
        Bar["coins_bar()"]
        Snapshot["coins_snapshot()"]
        Trade["coins_trade()"]
        Utils["_get_data()\nint2time()"]
    end
    
    subgraph "External Exchanges"
        Huobi["Huobi Exchange\n(hb)"]
        OKCoin["OKCoin Exchange\n(ok)"]
        CHBTC["CHBTC Exchange\n(chbtc)"]
    end
    
    TS --> Market
    Market --> Tick
    Market --> Bar
    Market --> Snapshot
    Market --> Trade
    
    Tick --> Utils
    Bar --> Utils
    Snapshot --> Utils
    Trade --> Utils
    
    Utils --> Huobi
    Utils --> OKCoin
    Utils --> CHBTC
    
    Huobi --> JSON["JSON Response"]
    OKCoin --> JSON
    CHBTC --> JSON
    
    JSON --> PandasDF["Pandas DataFrame/Panel"]
```

Sources: [tushare/coins/market.py:11-19](), [tushare/coins/market.py:252-267]()

## Supported Exchanges and Endpoints

The module supports three major cryptocurrency exchanges, each with specific API endpoints for different types of data:

```mermaid
graph LR
    subgraph "Cryptocurrency Data Types"
        RT["Real-time Tickers"]
        KL["K-line Data"]
        SN["Market Snapshots"]
        TD["Trade Data"]
    end
    
    subgraph "Exchange Brokers"
        HB["Huobi (hb)"]
        OK["OKCoin (ok)"]
        CHBTC["CHBTC (chbtc)"]
    end
    
    RT --- HB_RT["coins_tick(broker='hb')"]
    RT --- OK_RT["coins_tick(broker='ok')"]
    RT --- CHBTC_RT["coins_tick(broker='chbtc')"]
    
    KL --- HB_KL["coins_bar(broker='hb')"]
    KL --- OK_KL["coins_bar(broker='ok')"]
    KL --- CHBTC_KL["coins_bar(broker='chbtc')"]
    
    SN --- HB_SN["coins_snapshot(broker='hb')"]
    SN --- OK_SN["coins_snapshot(broker='ok')"]
    SN --- CHBTC_SN["coins_snapshot(broker='chbtc')"]
    
    TD --- HB_TD["coins_trade(broker='hb')"]
    TD --- OK_TD["coins_trade(broker='ok')"]
    TD --- CHBTC_TD["coins_trade(broker='chbtc')"]
    
    HB_RT --- HB
    HB_KL --- HB
    HB_SN --- HB
    HB_TD --- HB
    
    OK_RT --- OK
    OK_KL --- OK
    OK_SN --- OK
    OK_TD --- OK
    
    CHBTC_RT --- CHBTC
    CHBTC_KL --- CHBTC
    CHBTC_SN --- CHBTC
    CHBTC_TD --- CHBTC
```

Sources: [tushare/coins/market.py:21-40]()

## Supported Cryptocurrencies

Each exchange supports different cryptocurrencies:

| Exchange | Supported Cryptocurrencies |
|----------|----------------------------|
| Huobi (hb) | BTC, LTC |
| OKCoin (ok) | BTC, LTC, ETH, ETC, BCC |
| CHBTC (chbtc) | BTC, LTC, ETH, ETC, BTS, EOS, BCC, QTUM, HSR |

Sources: [tushare/coins/market.py:94-107]()

## Time Intervals for K-line Data

The module supports various time intervals for K-line data, with different codes used by each exchange:

| Interval | Description | Huobi Code | OKCoin Code | CHBTC Code |
|----------|-------------|------------|-------------|------------|
| D | Daily | 100 | 1day | 1day |
| W | Weekly | 200 | 1week | 1week |
| M | Monthly | 300 | - | - |
| 1MIN | 1 Minute | 001 | 1min | 1min |
| 5MIN | 5 Minutes | 005 | 5min | 5min |
| 15MIN | 15 Minutes | 015 | 15min | 15min |
| 30MIN | 30 Minutes | 030 | 30min | 30min |
| 60MIN | 60 Minutes | 060 | 1hour | 1hour |

Sources: [tushare/coins/market.py:42-83]()

## Core Functions

The cryptocurrency module provides four main functions for retrieving different types of data:

### coins_tick()

Retrieves real-time ticker data for a cryptocurrency from a specified exchange.

```python
coins_tick(broker='hb', code='btc')
```

| Parameter | Description | Default Value | Options |
|-----------|-------------|---------------|---------|
| broker | Exchange code | 'hb' | 'hb' (Huobi), 'ok' (OKCoin), 'chbtc' (CHBTC) |
| code | Cryptocurrency code | 'btc' | Varies by exchange (see Supported Cryptocurrencies) |

**Returns**: JSON data with current market status including open, high, low, close prices, volume, and buy/sell prices.

**Example output format**:
```json
{
    "time": "1504713534",
    "ticker": {
        "symbol": "btccny",
        "open": 26010.90,
        "last": 28789.00,
        "low": 26000.00,
        "high": 28810.00,
        "vol": 17426.2198,
        "buy": 28750.000000,
        "sell": 28789.000000
    }
}
```

Sources: [tushare/coins/market.py:86-150]()

### coins_bar()

Retrieves historical K-line (candlestick) data for a cryptocurrency.

```python
coins_bar(broker='hb', code='btc', ktype='D', size='2000')
```

| Parameter | Description | Default Value | Options |
|-----------|-------------|---------------|---------|
| broker | Exchange code | 'hb' | 'hb', 'ok', 'chbtc' |
| code | Cryptocurrency code | 'btc' | Varies by exchange |
| ktype | Time interval | 'D' | 'D', 'W', 'M', '1MIN', '5MIN', '15MIN', '30MIN', '60MIN' |
| size | Number of records | '2000' | < 2000 |

**Returns**: pandas DataFrame with columns:
- DATE: Date and time
- OPEN: Opening price
- HIGH: Highest price
- LOW: Lowest price
- CLOSE: Closing price
- VOL: Trading volume

Sources: [tushare/coins/market.py:152-181]()

### coins_snapshot()

Retrieves the current order book (market depth) for a cryptocurrency.

```python
coins_snapshot(broker='hb', code='btc', size='5')
```

| Parameter | Description | Default Value | Options |
|-----------|-------------|---------------|---------|
| broker | Exchange code | 'hb' | 'hb', 'ok', 'chbtc' |
| code | Cryptocurrency code | 'btc' | Varies by exchange |
| size | Number of orders to retrieve | '5' | < 150 |

**Returns**: pandas Panel with:
- asks: DataFrame with price, volume, and timestamp for sell orders
- bids: DataFrame with price, volume, and timestamp for buy orders

Sources: [tushare/coins/market.py:184-213]()

### coins_trade()

Retrieves recent trade execution data for a cryptocurrency.

```python
coins_trade(broker='hb', code='btc')
```

| Parameter | Description | Default Value | Options |
|-----------|-------------|---------------|---------|
| broker | Exchange code | 'hb' | 'hb', 'ok', 'chbtc' |
| code | Cryptocurrency code | 'btc' | Varies by exchange |

**Returns**: pandas DataFrame with columns:
- tid: Trade ID
- datetime: Date and time of the trade
- price: Trade price
- amount: Trade amount/volume
- type: Buy or sell

Sources: [tushare/coins/market.py:216-249]()

## Utility Functions

The module includes two utility functions that support the main data retrieval functions:

### _get_data()

Internal function that handles HTTP requests to exchange APIs.

```python
_get_data(url)
```

| Parameter | Description |
|-----------|-------------|
| url | API endpoint URL |

**Returns**: JSON data from the API response or None if no data is available.

Sources: [tushare/coins/market.py:252-261]()

### int2time()

Converts a Unix timestamp to a formatted date-time string.

```python
int2time(timestamp)
```

| Parameter | Description |
|-----------|-------------|
| timestamp | Unix timestamp |

**Returns**: Formatted date-time string in the format 'YYYY-MM-DD HH:MM:SS'.

Sources: [tushare/coins/market.py:264-267]()

## Data Flow Process

The following diagram illustrates the data flow process for retrieving cryptocurrency data:

```mermaid
sequenceDiagram
    participant User
    participant Function as "TuShare Function"
    participant Utils as "Utility Functions"
    participant API as "Exchange API"
    participant DataFrame as "Pandas DataFrame"
    
    User->>Function: Call coins_tick/bar/snapshot/trade
    Function->>Utils: Call _get_data(url)
    Utils->>API: HTTP Request
    API->>Utils: JSON Response
    Utils->>Function: Return JSON data
    
    alt Data Processing
        Function->>Function: Process data format
        Function->>Function: Convert timestamps (int2time)
        Function->>DataFrame: Create DataFrame/Panel
        Function->>User: Return structured data
    else No Data
        Function->>User: Return None
    end
```

Sources: [tushare/coins/market.py:86-267]()

## Usage Examples

### Retrieving Real-time Bitcoin Ticker from Huobi

```python
import tushare as ts

# Get real-time Bitcoin ticker from Huobi
btc_ticker = ts.coins_tick(broker='hb', code='btc')
print(btc_ticker)
```

### Getting Daily K-line Data for Litecoin from OKCoin

```python
import tushare as ts

# Get daily K-line data for Litecoin from OKCoin
ltc_daily = ts.coins_bar(broker='ok', code='ltc', ktype='D', size='30')
print(ltc_daily.head())
```

### Viewing Current Order Book for Ethereum from CHBTC

```python
import tushare as ts

# Get market depth (order book) for Ethereum from CHBTC
eth_depth = ts.coins_snapshot(broker='chbtc', code='eth', size='10')
print(eth_depth['asks'].head())  # Show sell orders
print(eth_depth['bids'].head())  # Show buy orders
```

### Retrieving Recent Trade Data for Bitcoin from Huobi

```python
import tushare as ts

# Get recent trade data for Bitcoin from Huobi
btc_trades = ts.coins_trade(broker='hb', code='btc')
print(btc_trades.head())
```

## Limitations and Considerations

1. **Exchange API Changes**: Cryptocurrency exchange APIs may change over time, which could affect the functionality of this module.

2. **Rate Limits**: Exchange APIs often have rate limits. Excessive requests may lead to temporary IP blocks.

3. **Data Format Variations**: Different exchanges return data in slightly different formats, which the module attempts to normalize.

4. **Market Availability**: Not all cryptocurrencies are available on all exchanges.

5. **Historical Data Limitations**: The amount of historical data available varies by exchange and may be limited.

6. **Time Zone Considerations**: Timestamps are converted to local time, which may affect analysis across different time zones.

Sources: [tushare/coins/market.py:1-267]()

---

# Page: Premium Services

# Premium Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [tushare/VERSION.txt](tushare/VERSION.txt)
- [tushare/pro/client.py](tushare/pro/client.py)
- [tushare/pro/data_pro.py](tushare/pro/data_pro.py)
- [tushare/trader/__init__.py](tushare/trader/__init__.py)
- [tushare/trader/trader.py](tushare/trader/trader.py)
- [tushare/trader/utils.py](tushare/trader/utils.py)
- [tushare/trader/vars.py](tushare/trader/vars.py)
- [tushare/util/upass.py](tushare/util/upass.py)

</details>



This document describes the premium services available within the TuShare financial data platform. TuShare offers enhanced data access and trading capabilities through two main premium services: TuShare Pro API and Trader API. For information about the free data services, see [Overview of TuShare](#1).

## Overview of Premium Services

TuShare provides two premium service offerings that extend beyond the capabilities of the standard free API:

```mermaid
flowchart TD
    subgraph "TuShare Premium Services"
        ProAPI["TuShare Pro API"]
        TraderAPI["Trader API"]
    end
    
    subgraph "Functionality"
        EnhancedData["Enhanced Financial Data"]
        HistoricalData["Expanded Historical Data"]
        RealTimeTrading["Real-Time Trading"]
        AccountManagement["Account Management"]
    end
    
    ProAPI --> EnhancedData
    ProAPI --> HistoricalData
    TraderAPI --> RealTimeTrading
    TraderAPI --> AccountManagement
    
    subgraph "Authentication"
        TokenAuth["Token-based Authentication"]
        BrokerAuth["Broker Credentials"]
    end
    
    ProAPI --> TokenAuth
    TraderAPI --> BrokerAuth
```

Sources: [tushare/pro/data_pro.py](), [tushare/trader/trader.py]()

The premium services provide the following key benefits:

1. **Extended data coverage** - Access to a wider range of financial instruments and data points
2. **Higher frequency updates** - More timely data for market analysis
3. **Real-time trading capabilities** - Ability to execute trades programmatically
4. **Account management** - Programmatic access to portfolio and account information

## TuShare Pro API

The TuShare Pro API provides enhanced data services with more comprehensive financial information and higher frequency updates than the free version.

### Authentication and Setup

The Pro API uses token-based authentication. Users need to obtain a token from the TuShare platform and configure it before using the service.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "TuShare Client" as T
    participant "Token Manager" as M
    participant "Pro API Server" as S
    
    U->>T: Initialize pro_api()
    T->>M: get_token()
    alt Token exists
        M-->>T: Return token
    else No token
        M-->>T: Return None
        T-->>U: Raise Exception
    end
    T->>S: Initialize DataApi with token
    S-->>T: Authenticate
    T-->>U: Return Pro API instance
```

Sources: [tushare/pro/data_pro.py:21-31](), [tushare/util/upass.py:16-31]()

To set up the Pro API, users must:

1. Obtain a token from the TuShare platform
2. Set the token using the `set_token()` function
3. Initialize the API using `pro_api()`

```python
# Set token (only needed once)
import tushare as ts
ts.set_token('your_token_here')

# Initialize Pro API
pro = ts.pro_api()
```

### Data Access Functions

The Pro API provides access to various financial data through specialized functions. The core function is `pro_bar()`, which retrieves time-series data across multiple asset classes.

```mermaid
flowchart TD
    proAPI["pro_api()"] --> DataAPI["DataApi Class"]
    
    subgraph "Data Access Methods"
        proBar["pro_bar()"]
        query["query()"]
        daily["daily()"]
        weekly["weekly()"]
        monthly["monthly()"]
        indexDaily["index_daily()"]
        futDaily["fut_daily()"]
        fundDaily["fund_daily()"]
        coinbar["coinbar()"]
    end
    
    proAPI --> proBar
    DataAPI --> query
    
    proBar --> |"asset='E'"| daily
    proBar --> |"freq='W'"| weekly
    proBar --> |"freq='M'"| monthly
    proBar --> |"asset='I'"| indexDaily
    proBar --> |"asset='FT'"| futDaily
    proBar --> |"asset='FD'"| fundDaily
    proBar --> |"asset='C'"| coinbar
```

Sources: [tushare/pro/data_pro.py:34-140](), [tushare/pro/client.py:17-51]()

The `pro_bar()` function supports different asset types:

| Asset Code | Description | Example |
|------------|-------------|---------|
| 'E' | Stocks and ETFs | '000001.SZ' |
| 'I' | Indices | '000905.SH' |
| 'FT' | Futures | 'CU1811.SHF' |
| 'FD' | Funds | '150023.SZ' |
| 'O' | Options | - |
| 'C' | Cryptocurrencies | 'btcusdt' |

The function also supports various frequencies ('D' for daily, 'W' for weekly, 'M' for monthly) and adjustments (qfq: forward-adjusted, hfq: backward-adjusted).

Example usage:

```python
# Get daily data for a stock with qfq adjustment and 5, 10, 15-day moving averages
df = pro_bar(ts_code='000001.SZ', start_date='20180101', end_date='20181231', adj='qfq', ma=[5, 10, 15])

# Get weekly data for an index
df = pro_bar(ts_code='000905.SH', start_date='20180101', end_date='20181231', asset='I', freq='W')
```

## Trader API

The Trader API provides real-time trading capabilities, allowing users to programmatically execute trades and manage their accounts.

### Setup and Authentication

The Trader API uses broker-specific credentials for authentication. Users need to set up their broker information before using the service.

```mermaid
flowchart TD
    subgraph "Trader API Setup"
        setBroker["set_broker()"]
        getBroker["get_broker()"]
        traderInit["TraderAPI()"]
        login["login()"]
    end
    
    setBroker --> |"Store credentials"| BrokerStore[("Broker credentials\nstorage")]
    traderInit --> |"Initialize with\nbroker name"| getBroker
    getBroker --> |"Retrieve credentials"| BrokerStore
    traderInit --> login
    login --> |"Authenticate with\nbroker server"| BrokerServer["Broker Trading Server"]
```

Sources: [tushare/trader/trader.py:20-75](), [tushare/util/upass.py:34-56]()

To set up the Trader API:

1. Set broker credentials using `set_broker()`
2. Initialize the `TraderAPI` with the broker name
3. Call the `login()` method to authenticate

```python
import tushare as ts

# Set broker credentials (only needed once)
ts.set_broker(broker='broker_name', user='your_username', passwd='your_password')

# Initialize Trader API
trader = ts.TraderAPI(broker='broker_name')
trader.login()
```

### Trading Operations

The Trader API provides functions for executing trades and managing positions.

```mermaid
classDiagram
    class TraderAPI {
        +login()
        +buy(stkcode, price, count, amount)
        +sell(stkcode, price, count, amount)
        +cancel(ordersno, orderdate)
        +position()
        +entrust_list()
        +deal_list(begin, end)
        +baseinfo()
    }
    
    TraderAPI --> "BrokerServer" : Communicates with
    
    class Trading {
        Operations
    }
    
    class Account {
        Information
    }
    
    Trading <|-- buy
    Trading <|-- sell
    Trading <|-- cancel
    
    Account <|-- position
    Account <|-- entrust_list
    Account <|-- deal_list
    Account <|-- baseinfo
```

Sources: [tushare/trader/trader.py:106-315]()

The main trading operations include:

1. **Buy** - Purchase securities using the `buy()` method
   ```python
   # Buy 100 shares of stock '000001' at price 10.5
   trader.buy(stkcode='000001', price=10.5, count=100)
   ```

2. **Sell** - Sell securities using the `sell()` method
   ```python
   # Sell 100 shares of stock '000001' at price 11.0
   trader.sell(stkcode='000001', price=11.0, count=100)
   ```

3. **Cancel** - Cancel pending orders using the `cancel()` method
   ```python
   # Cancel an order
   trader.cancel(ordersno='123456', orderdate='20180101')
   ```

### Account Management

The Trader API also provides functions for monitoring account information and trade history:

| Function | Description | Return Columns |
|----------|-------------|----------------|
| `position()` | Get current positions | stkcode, stkname, stkqty, stkavl, lastprice, costprice, income |
| `entrust_list()` | Get pending orders | ordersno, stkcode, stkname, bsflagState, orderqty, matchqty, orderprice, operdate, opertime, orderdate, state |
| `deal_list()` | Get transaction history | ordersno, matchcode, trddate, matchtime, stkcode, stkname, bsflagState, orderprice, matchprice, orderqty, matchqty, matchamt |
| `baseinfo()` | Get account information | fundid, gpsz, fundvalue, jihelicai, fundbal, marketvalue, fundavl, daixiao, otc |

Sources: [tushare/trader/trader.py:176-315]()

Example usage:

```python
# Get current positions
positions = trader.position()

# Get pending orders
orders = trader.entrust_list()

# Get transaction history
transactions = trader.deal_list(begin='20180101', end='20181231')

# Get account information
account = trader.baseinfo()
```

## Integration Architecture

The premium services can be integrated into a complete financial data and trading system:

```mermaid
flowchart TD
    User["User Application"] --> ProAPI["Pro API"]
    User --> TraderAPI["Trader API"]
    
    subgraph "Data Flow"
        ProAPI --> |"Request data"| ProServer["TuShare Pro Server"]
        ProServer --> |"Return data"| ProAPI
        TraderAPI --> |"Submit orders"| BrokerServer["Broker Server"]
        BrokerServer --> |"Confirm execution"| TraderAPI
    end
    
    subgraph "Authentication"
        TokenManager["Token Manager\nupass.py"] --> ProAPI
        BrokerManager["Broker Manager\nupass.py"] --> TraderAPI
    end
    
    ProAPI --> Analysis["Data Analysis"]
    Analysis --> TradingStrategy["Trading Strategy"]
    TradingStrategy --> TraderAPI
```

Sources: [tushare/pro/data_pro.py](), [tushare/trader/trader.py](), [tushare/util/upass.py]()

This integration allows users to:

1. Retrieve comprehensive market data using the Pro API
2. Analyze the data to develop trading strategies
3. Execute those strategies using the Trader API
4. Monitor performance and adjust accordingly

## Additional Requirements

### Dependencies

The premium services require the following dependencies:

- pandas >= 0.18.0
- requests >= 2.0.0
- simplejson >= 3.16.0

For the Trader API's verification code recognition functionality:
- PIL (Pillow)
- pytesseract

Sources: [requirements.txt](), [tushare/trader/utils.py:28-36]()

### Security Considerations

- The Pro API token and broker credentials should be kept secure
- The Trader API includes safety measures like a heartbeat mechanism to maintain connection security
- Users should carefully test trading strategies before implementing them with real funds

Sources: [tushare/trader/trader.py:85-96]()

## Conclusion

TuShare's premium services provide powerful capabilities for financial data analysis and automated trading. The Pro API offers comprehensive market data, while the Trader API enables programmatic trading execution. Together, these services form a complete ecosystem for algorithmic trading and quantitative finance applications.

For more information on the specific data available through the Pro API, see [TuShare Pro API](#4.1). For more details on trading functionality, see [Trader API](#4.2).

---

# Page: TuShare Pro API

# TuShare Pro API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [tushare/VERSION.txt](tushare/VERSION.txt)
- [tushare/pro/client.py](tushare/pro/client.py)
- [tushare/pro/data_pro.py](tushare/pro/data_pro.py)
- [tushare/util/upass.py](tushare/util/upass.py)

</details>



This document provides detailed information about the TuShare Pro API, which is a premium data service that extends the capabilities of the basic TuShare package. The Pro API offers enhanced and expanded financial data services with more comprehensive coverage, higher frequency updates, and better stability compared to the free API. For information about using the standard TuShare functionalities, see [Overview of TuShare](#1). For information about trading operations, see [Trader API](#4.2).

## 1. Overview

The TuShare Pro API provides a unified interface to access premium financial data services through a token-based authentication system. It enables users to retrieve various financial data types, including stocks, futures, funds, indices, options, and cryptocurrencies with different timeframes and adjustments.

```mermaid
flowchart TD
    User["Client Application"] --> |"Uses"| ProAPI["pro_api()"]
    ProAPI --> |"Creates"| DataApi["DataApi Instance"]
    DataApi --> |"Queries"| Server["TuShare Pro Server"]
    Server --> |"Returns"| Data["JSON Response"]
    Data --> |"Parsed as"| DataFrame["Pandas DataFrame"]
    
    UPass["upass Module"] --> |"Provides Token"| ProAPI
    
    style User stroke-width:2px
    style ProAPI stroke-width:2px
    style DataApi stroke-width:2px
    style Server stroke-width:2px
```

Sources: [tushare/pro/data_pro.py](). [tushare/pro/client.py]().

## 2. Authentication and Setup

### 2.1 Token System

TuShare Pro uses a token-based authentication system. To use the API, you need to:

1. Register and obtain a token from the TuShare Pro website
2. Set up the token in your TuShare environment

```mermaid
sequenceDiagram
    participant User
    participant TuShare as "TuShare System"
    participant TokenFile as "~/.tushare_token"
    participant ProServer as "TuShare Pro Server"
    
    User->>TuShare: set_token('your_token_here')
    TuShare->>TokenFile: Save token to file
    User->>TuShare: pro_api()
    TuShare->>TokenFile: Read token from file
    TuShare->>ProServer: Authenticate with token
    ProServer->>TuShare: Authentication response
    TuShare->>User: Return DataApi instance
```

Sources: [tushare/pro/data_pro.py:21-31](). [tushare/util/upass.py:16-31]().

### 2.2 Setting Up Your Token

The token can be set up in two ways:

1. **Persistent Storage (Recommended):**
   ```python
   import tushare as ts
   ts.set_token('your_token_here')
   ```

2. **Temporary Usage:**
   ```python
   import tushare as ts
   pro = ts.pro_api(token='your_token_here')
   ```

The persistent method saves your token to a file in your home directory, so you don't need to provide it every time you initialize the API.

Sources: [tushare/util/upass.py:16-31](). [tushare/pro/data_pro.py:21-31]().

## 3. Core API Functions

### 3.1 Initializing the Pro API

The `pro_api()` function is the entry point to the TuShare Pro API:

```mermaid
flowchart TD
    proAPI["pro_api(token='')"] --> checkToken{"Token provided?"}
    checkToken -->|"No"| getToken["get_token()"]
    checkToken -->|"Yes"| useToken["Use provided token"]
    getToken --> validateToken{"Token valid?"}
    useToken --> validateToken
    validateToken -->|"Yes"| createAPI["Create DataApi instance"]
    validateToken -->|"No"| raiseError["Raise Exception"]
    createAPI --> returnAPI["Return API instance"]
```

Sources: [tushare/pro/data_pro.py:21-31]().

### 3.2 DataApi Class

The `DataApi` class handles the communication with the TuShare Pro server. It is initialized with a token and provides various query methods:

| Method | Description |
|--------|-------------|
| `query(api_name, fields='', **kwargs)` | General query method with API name, fields, and parameters |
| `daily(ts_code, start_date, end_date, ...)` | Shorthand for `query('daily', ...)` |
| `weekly(ts_code, start_date, end_date, ...)` | Shorthand for `query('weekly', ...)` |
| `monthly(ts_code, start_date, end_date, ...)` | Shorthand for `query('monthly', ...)` |
| ... | Other API-specific methods |

Sources: [tushare/pro/client.py:17-51]().

## 4. Pro BAR API

The `pro_bar()` function provides a unified interface for retrieving bar data (OHLCV) across different financial instruments and timeframes:

```mermaid
flowchart TD
    proBar["pro_bar()"] --> Parameters

    subgraph Parameters
        tsCode["ts_code: Security code"]
        startDate["start_date: YYYYMMDD format"]
        endDate["end_date: YYYYMMDD format"]
        freq["freq: D/W/M/Y (daily/weekly/monthly/yearly)"]
        asset["asset: E/I/FT/O/FD/C (asset type)"]
        exchange["exchange: Exchange code"]
        adj["adj: None/qfq/hfq (adjustment type)"]
        ma["ma: Moving average periods"]
        factors["factors: Additional factors (vr/tor)"]
    end

    asset --> assetTypes
    
    subgraph assetTypes
        E["E: Stocks and ETFs"]
        I["I: Indices"]
        FT["FT: Futures"]
        O["O: Options"]
        FD["FD: Funds"]
        C["C: Cryptocurrency"]
    end
```

Sources: [tushare/pro/data_pro.py:34-140]().

### 4.1 Parameters

The `pro_bar()` function accepts the following parameters:

| Parameter | Description |
|-----------|-------------|
| `ts_code` | Security code (e.g., '000001.SZ' for stocks, 'btcusdt' for crypto) |
| `pro_api` | DataApi instance (optional) |
| `start_date` | Start date in YYYYMMDD format |
| `end_date` | End date in YYYYMMDD format |
| `freq` | Frequency: 'D' (daily), 'W' (weekly), 'M' (monthly), 'Y' (yearly) |
| `asset` | Asset type: 'E' (stocks/ETFs), 'I' (indices), 'FT' (futures), 'O' (options), 'FD' (funds), 'C' (crypto) |
| `exchange` | Exchange code, required for cryptocurrency |
| `adj` | Adjustment type: None (no adjustment), 'qfq' (forward adjustment), 'hfq' (backward adjustment) |
| `ma` | List of moving average periods (e.g., [5, 10, 20]) |
| `factors` | Additional factors: 'vr' (volume ratio), 'tor' (turnover rate) |
| `contract_type` | Contract type for futures/options |
| `retry_count` | Number of retry attempts for network issues |

Sources: [tushare/pro/data_pro.py:34-64]().

### 4.2 Asset Types and Data Retrieval

The `pro_bar()` function handles different asset types differently:

```mermaid
flowchart TD
    Asset["Asset Type"] --> E["E: Stocks and ETFs"]
    Asset --> I["I: Indices"]
    Asset --> FT["FT: Futures"]
    Asset --> O["O: Options"]
    Asset --> FD["FD: Funds"]
    Asset --> C["C: Cryptocurrency"]
    
    E --> |"freq=D"| Daily["api.daily()"]
    E --> |"freq=W"| Weekly["api.weekly()"]
    E --> |"freq=M"| Monthly["api.monthly()"]
    
    I --> |"freq=D"| IndexDaily["api.index_daily()"]
    
    FT --> |"freq=D"| FutDaily["api.fut_daily()"]
    
    O --> |"freq=D"| OptDaily["api.opt_daily()"]
    
    FD --> |"freq=D"| FundDaily["api.fund_daily()"]
    
    C --> CoinBar["api.coinbar()"]
```

Sources: [tushare/pro/data_pro.py:68-126]().

### 4.3 Data Adjustments and Moving Averages

The `pro_bar()` function can apply price adjustments and calculate moving averages:

1. **Price Adjustments**:
   - No adjustment: Raw prices
   - Forward adjustment ('qfq'): Adjust prices forward based on adjustment factors
   - Backward adjustment ('hfq'): Adjust prices backward based on adjustment factors

2. **Moving Averages**:
   - Price moving averages: 'ma5', 'ma10', 'ma20', etc.
   - Volume moving averages: 'ma_v_5', 'ma_v_10', 'ma_v_20', etc.

Sources: [tushare/pro/data_pro.py:91-106](). [tushare/pro/data_pro.py:127-133]().

## 5. Usage Examples

### 5.1 Basic Usage

```python
import tushare as ts

# Set token (once is enough)
ts.set_token('your_token_here')

# Initialize Pro API
pro = ts.pro_api()

# Get daily data for a stock
df = pro.daily(ts_code='000001.SZ', start_date='20180101', end_date='20181231')

# Get data using the generic query method
df = pro.query('daily', ts_code='000001.SZ', start_date='20180101', end_date='20181231')
```

### 5.2 Using pro_bar

```python
import tushare as ts

# Initialize Pro API
pro = ts.pro_api()

# Get daily data with qfq adjustment and moving averages
df = ts.pro_bar(ts_code='000001.SZ', start_date='20180101', end_date='20181231', 
                adj='qfq', ma=[5, 10, 20])

# Get weekly data for an index
df = ts.pro_bar(ts_code='000300.SH', start_date='20180101', end_date='20181231', 
                asset='I', freq='W')

# Get cryptocurrency data
df = ts.pro_bar(ts_code='btcusdt', exchange='huobi', start_date='20180101', 
                end_date='20181231', asset='C')
```

Sources: [tushare/pro/data_pro.py:143-157]().

## 6. Technical Implementation

The TuShare Pro API is implemented with two main components:

```mermaid
classDiagram
    class DataApi {
        -token: str
        -http_url: str
        -timeout: int
        +__init__(token, timeout=10)
        +query(api_name, fields, **kwargs)
        +__getattr__(name)
    }
    
    class pro_api {
        +pro_api(token='')
    }
    
    class pro_bar {
        +pro_bar(ts_code, pro_api, start_date, end_date, freq, asset, exchange, adj, ma, factors, contract_type, retry_count)
    }
    
    pro_api --> DataApi : creates
    pro_bar --> pro_api : uses
```

Sources: [tushare/pro/client.py:17-51](). [tushare/pro/data_pro.py:21-31](). [tushare/pro/data_pro.py:34-140]().

### 6.1 Client Implementation

The `DataApi` class in `client.py` implements the client-side communication with the TuShare Pro server:

1. It manages the token and makes HTTP POST requests to the server
2. Handles parsing the JSON response into pandas DataFrames
3. Uses `__getattr__` to dynamically create method shortcuts for different API endpoints

Sources: [tushare/pro/client.py:17-51]().

### 6.2 Dependencies

TuShare Pro API requires the following dependencies:

- pandas (≥ 0.18.0)
- requests (≥ 2.0.0)
- simplejson (≥ 3.16.0)

Sources: [requirements.txt:1-4]().

## 7. Error Handling

The TuShare Pro API includes error handling mechanisms:

1. Token validation errors when initializing the API
2. Network retry mechanism in `pro_bar()` function (default: 3 attempts)
3. Server-side error messages returned in JSON responses

Common errors include:
- Invalid or expired token
- Rate limiting due to excessive requests
- Invalid parameters or data not available

Sources: [tushare/pro/data_pro.py:69-139](). [tushare/pro/client.py:40-43]().

## 8. Limitations and Best Practices

When using the TuShare Pro API, consider the following:

1. **Rate Limits**: The API has rate limits based on your subscription level
2. **Data Freshness**: Some data may have delays depending on your subscription
3. **Large Data Requests**: For large historical datasets, consider using pagination or date ranges
4. **Token Security**: Keep your token secure and don't share it in public repositories

## 9. Version Compatibility

The TuShare Pro API is compatible with TuShare version 1.2.18 and above. API functionality may expand with newer versions of the package.

Sources: [tushare/VERSION.txt:1]().

---

# Page: Trader API

# Trader API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tushare/trader/__init__.py](tushare/trader/__init__.py)
- [tushare/trader/trader.py](tushare/trader/trader.py)
- [tushare/trader/utils.py](tushare/trader/utils.py)
- [tushare/trader/vars.py](tushare/trader/vars.py)

</details>



The Trader API provides functions for real-time stock trading operations within the TuShare ecosystem. This module enables programmatic trading through integration with specific broker systems, allowing for automated buying and selling of securities, position monitoring, order management, and account information retrieval. Note that this API is focused on actual trading operations rather than data acquisition; for financial data retrieval, see [TuShare Pro API](#4.1).

## Overview

The Trader API provides a programmatic interface to execute stock trading operations through supported brokers. It handles authentication, maintains session connectivity, and offers a comprehensive set of trading functions.

> **IMPORTANT NOTICE**: As stated in the source code, this API is intended for quantitative investment research and algorithmic trading experimentation only. It is not recommended for regular trading operations without thorough testing and risk assessment. Users should exercise caution when executing real trades through this API.

```mermaid
flowchart TD
    subgraph "Trader API System"
        TA["TraderAPI"]
        Auth["Authentication"]
        HB["Heartbeat Mechanism"]
        Trading["Trading Operations"]
        Query["Query Operations"]
    end

    User["User Application"] --> TA
    TA --> Auth
    Auth --> BrokerSystem
    TA --> HB
    HB --> BrokerSystem
    TA --> Trading
    Trading --> BrokerSystem
    TA --> Query
    Query --> BrokerSystem
    
    BrokerSystem["Broker Trading System (CSC)"]
```

Sources: [tushare/trader/trader.py:20-42](), [tushare/trader/trader.py:43-75]()

## Key Components

The Trader API is composed of the following key components:

1. **TraderAPI Class**: The main interface for trading operations
2. **Authentication System**: Handles login and session management
3. **Heartbeat Mechanism**: Maintains connection with the broker system
4. **Trading Operations**: Methods for buying, selling, and canceling orders
5. **Query Operations**: Methods for retrieving account information, positions, and order status

### Class Structure

```mermaid
classDiagram
    class TraderAPI {
        +broker: String
        +trade_prefix: String
        +heart_active: Boolean
        +s: Session
        +heart_thread: Thread
        +login()
        +keepalive()
        +exit()
        +buy(stkcode, price, count, amount)
        +sell(stkcode, price, count, amount)
        +position()
        +entrust_list()
        +deal_list(begin, end)
        +cancel(ordersno, orderdate)
        +baseinfo()
    }

    class NotLoginError {
        +result: Object
    }

    TraderAPI ..> NotLoginError
```

Sources: [tushare/trader/trader.py:20-323](), [tushare/trader/trader.py:323-328]()

## Authentication and Session Management

The Trader API uses a web-based authentication system to connect with the broker's trading platform. The authentication flow includes:

1. **Initialization**: Setting up a session with the broker
2. **Login**: Authenticating with username, password and verification code
3. **Session Maintenance**: Using a heartbeat mechanism to keep the session alive

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant API as "TraderAPI"
    participant Broker as "Broker System"
    
    App->>API: Initialize(broker)
    API->>Broker: Create Session
    App->>API: login()
    API->>Broker: Request Verification Code
    Broker-->>API: Return Image
    API->>API: Process Verification Code
    API->>Broker: Submit Credentials
    Broker-->>API: Authentication Result
    
    API->>API: Start Heartbeat Thread
    
    loop Every 100 seconds
        API->>Broker: Send Heartbeat
        Broker-->>API: Response
        API->>API: Check Account Status
    end
    
    App->>API: exit()
    API->>API: Stop Heartbeat Thread
```

Sources: [tushare/trader/trader.py:43-104](), [tushare/trader/utils.py:28-36]()

## Trading Operations

The Trader API supports the following trading operations:

### Buy and Sell Operations

The API provides methods to buy and sell securities:

- **buy()**: Purchase securities with specified price and quantity
- **sell()**: Sell securities with specified price and quantity

Both methods accept parameters for stock code, price, quantity, and amount, and return a boolean indicating success or failure.

Sources: [tushare/trader/trader.py:106-173]()

### Query Operations

The API offers several methods to query account information and trading status:

| Method | Description | Return Type | Return Columns |
|--------|-------------|-------------|----------------|
| `position()` | Retrieves current holdings | DataFrame | stkcode, stkname, stkqty, stkavl, lastprice, costprice, income |
| `entrust_list()` | Retrieves pending orders | DataFrame | ordersno, stkcode, stkname, bsflagState, orderqty, matchqty, orderprice, operdate, opertime, orderdate, state |
| `deal_list(begin, end)` | Retrieves completed transactions | DataFrame | ordersno, matchcode, trddate, matchtime, stkcode, stkname, bsflagState, orderprice, matchprice, orderqty, matchqty, matchamt |
| `baseinfo()` | Retrieves account summary | Series | fundid, gpsz, fundvalue, jihelicai, fundbal, marketvalue, fundavl, daixiao, otc |

Sources: [tushare/trader/trader.py:176-316]()

### Order Management

The API provides a method to cancel existing orders:

- **cancel()**: Cancels orders by order number and date
  - Parameters: ordersno (comma-separated order numbers), orderdate (YYYYMMDD format)
  - Returns success message from broker system

Sources: [tushare/trader/trader.py:267-289]()

## Implementation Details

The Trader API uses HTTP requests to interact with the broker's trading system. Key implementation aspects include:

1. **Session Management**: Uses Python's `requests` library to maintain a session with the broker
2. **Threading**: Employs a separate thread for heartbeat to keep the session alive
3. **Data Parsing**: Converts JSON responses to Pandas DataFrames for easier data manipulation
4. **Verification Code Handling**: Uses OCR (Optical Character Recognition) to process verification codes

```mermaid
flowchart LR
    subgraph "TraderAPI"
        direction TB
        Init["__init__(broker)"]
        Login["login()"]
        Trade["Trading Methods"]
        Query["Query Methods"]
        Session["Session Management"]
    end
    
    subgraph "Utils"
        direction TB
        JSON["get_jdata()"]
        Time["nowtime_str()"]
        Vcode["get_vcode()"]
    end
    
    subgraph "Constants"
        direction TB
        URLs["API URLs"]
        Columns["DataFrame Columns"]
        Types["Trading Types"]
    end
    
    Init --> Login
    Login --> Session
    Trade --> Session
    Query --> Session
    Session --> JSON
    Session -.-> Time
    Login -.-> Vcode
    Session -.-> URLs
    Query -.-> Columns
    Trade -.-> Types
```

Sources: [tushare/trader/trader.py](), [tushare/trader/utils.py](), [tushare/trader/vars.py]()

## Supported Brokers

The current implementation primarily supports integration with China Securities Corporation (CSC) trading platform. The broker is specified during initialization of the `TraderAPI` class.

Sources: [tushare/trader/vars.py:9-14]()

## Error Handling

The API includes a custom exception `NotLoginError` that is raised when session authentication fails or expires. The heartbeat mechanism attempts to automatically re-login when session issues are detected.

Sources: [tushare/trader/trader.py:323-328]()

## Usage Considerations

When using the Trader API, consider the following:

1. **Broker Credentials**: Must be set up using the `set_broker` utility before using the API
2. **Session Management**: The API automatically maintains the session, but long periods of inactivity might still cause timeouts
3. **Market Hours**: Trading operations are only effective during market hours according to the broker's trading rules
4. **Risk Management**: Implement proper risk controls when using the API for automated trading

> **Note**: This API is designed for integration with specific Chinese brokers and may not work with international brokers without modification.

---

# Page: Utilities and Data Management

# Utilities and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/boxoffice.rst](docs/boxoffice.rst)
- [docs/datayes.rst](docs/datayes.rst)
- [docs/macro.rst](docs/macro.rst)
- [docs/storing.rst](docs/storing.rst)
- [tushare/stock/billboard.py](tushare/stock/billboard.py)
- [tushare/stock/ref_vars.py](tushare/stock/ref_vars.py)
- [tushare/util/dateu.py](tushare/util/dateu.py)
- [tushare/util/netbase.py](tushare/util/netbase.py)

</details>



This page documents the utility functions and data management capabilities in TuShare. These components provide essential supporting functionality for the data acquisition and storage processes, offering tools for date manipulation, network operations, and data persistence.

For information about the main data acquisition systems, see [Stock Data System](#2) or [Alternative Markets](#3). For details on the API surface, see [API Surface](#1.2).

## Overview

The Utilities and Data Management system in TuShare consists of several key components that support the core data acquisition functionality:

```mermaid
graph TD
    subgraph "Utilities System"
        DateUtil["Date Utilities (dateu.py)"]
        NetUtil["Network Utilities (netbase.py)"]
        DataStorage["Data Storage Options"]
        RefVars["Reference Variables (ref_vars.py)"]
    end

    subgraph "Core TuShare Systems"
        API["TuShare API Surface"]
        StockData["Stock Data System"]
        AltMarkets["Alternative Markets"]
        MacroData["Macroeconomic Data"]
    end

    DateUtil --> StockData
    DateUtil --> AltMarkets
    DateUtil --> MacroData
    
    NetUtil --> StockData
    NetUtil --> AltMarkets
    NetUtil --> MacroData
    
    RefVars --> StockData
    
    API --> DataStorage
    StockData --> DataStorage
    AltMarkets --> DataStorage
    MacroData --> DataStorage
```

Sources: [tushare/util/dateu.py:1-129](), [tushare/util/netbase.py:1-29](), [tushare/stock/ref_vars.py:1-54](), [docs/storing.rst:1-227]()

## Date Utilities

The Date Utilities module (`dateu.py`) provides functions for working with dates, particularly in the context of financial data analysis. It includes functions for:

1. **Date Formatting and Conversion**
   - Converting between different date formats
   - Getting current date/time information
   - Converting between date and quarter representations

2. **Trading Calendar Management**
   - Determining if a date is a trading day or holiday
   - Finding previous trading days
   - Working with trading quarters

3. **Date Calculation**
   - Calculating differences between dates
   - Getting ranges of dates
   - Working with fiscal quarters

```mermaid
classDiagram
    class DateUtils {
        +year_qua(date) : List
        +today() : String
        +get_year() : Integer
        +get_month() : Integer
        +get_hour() : Integer
        +today_last_year() : String
        +day_last_week(days) : String
        +get_now() : String
        +int2time(timestamp) : String
        +diff_day(start, end) : Integer
        +get_quarts(start, end) : List
        +trade_cal() : DataFrame
        +is_holiday(date) : Boolean
        +last_tddate() : String
        +get_q_date(year, quarter) : String
    }
```

### Key Functions

- `year_qua(date)`: Converts a date string to a [year, quarter] list
- `is_holiday(date)`: Determines if a given date is a holiday or weekend (non-trading day)
- `trade_cal()`: Returns a DataFrame containing the trading calendar
- `last_tddate()`: Gets the previous trading date
- `get_q_date(year, quarter)`: Gets the end date of a specific fiscal quarter

Sources: [tushare/util/dateu.py:8-126]()

## Network Utilities

The Network Utilities module (`netbase.py`) provides a client for making HTTP requests to external data sources. It's a simple wrapper around Python's URL handling libraries, with methods for setting up requests with appropriate headers and fetching data.

```mermaid
classDiagram
    class Client {
        -_url : String
        -_ref : String
        -_cookie : String
        -_request : Request
        +__init__(url, ref, cookie)
        -_setOpener()
        +gvalue() : ByteString
    }
```

The `Client` class provides:

- Custom header management for HTTP requests
- User-agent setting to avoid request blocking
- Cookie handling for authenticated requests
- A simplified interface for retrieving values from URLs

This utility is used by various data acquisition modules to fetch data from external sources like financial websites and APIs.

Sources: [tushare/util/netbase.py:1-29]()

## Reference Variables

The Reference Variables module (`ref_vars.py`) contains constants and configuration values used across the TuShare system, particularly in the stock data modules. These include:

- URL patterns for various data sources
- Column definitions for returned DataFrames
- Parameter mappings and translations

This module centralizes configuration values, making it easier to maintain and update the system when external APIs change.

Sources: [tushare/stock/ref_vars.py:1-54]()

## Data Storage Options

TuShare provides multiple options for storing the data retrieved through its API. These options allow users to select the most appropriate storage format based on their specific use case.

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        API["TuShare API Call"]
        DataFrame["Pandas DataFrame"]
    end
    
    subgraph "Storage Options"
        CSV["CSV File"]
        Excel["Excel File"]
        HDF5["HDF5 File"]
        JSON["JSON File"]
        SQL["SQL Database"]
        MongoDB["MongoDB Database"]
    end
    
    API --> DataFrame
    DataFrame --> CSV
    DataFrame --> Excel
    DataFrame --> HDF5
    DataFrame --> JSON
    DataFrame --> SQL
    DataFrame --> MongoDB
```

### Storage Format Comparison

| Format | Advantages | Best Used For | TuShare Method |
|--------|------------|---------------|---------------|
| CSV | Simple, widely compatible | Small to medium datasets, sharing data | `to_csv()` |
| Excel | Interactive viewing, formatting | Small datasets, visual analysis | `to_excel()` |
| HDF5 | Fast I/O, compression, large datasets | Large datasets, time series | `to_hdf()` |
| JSON | Web compatibility, hierarchical data | API integration, web apps | `to_json()` |
| SQL DB | Queries, relational structure | Multi-table data, analytical queries | `to_sql()` |
| MongoDB | Schemaless, document-oriented | Diverse data structures, big data | Custom code via PyMongo |

### CSV Storage

CSV is the simplest storage option, using pandas DataFrame's built-in `to_csv()` method.

```python
# Store data to CSV
df = ts.get_hist_data('000875')
df.to_csv('c:/day/000875.csv')

# Store only specific columns
df.to_csv('c:/day/000875.csv', columns=['open', 'high', 'low', 'close'])

# Append to existing file
df.to_csv('c:/day/bigfile.csv', mode='a', header=None)
```

### Database Storage

For larger datasets or more complex data management needs, TuShare data can be stored in databases:

```python
# Store to MySQL
from sqlalchemy import create_engine
df = ts.get_tick_data('600848', date='2014-12-22')
engine = create_engine('mysql://user:passwd@127.0.0.1/db_name?charset=utf8')
df.to_sql('tick_data', engine)

# Store to MongoDB
import pymongo
import json
conn = pymongo.Connection('127.0.0.1', port=27017)
df = ts.get_tick_data('600848', date='2014-12-22')
conn.db.tickdata.insert(json.loads(df.to_json(orient='records')))
```

Sources: [docs/storing.rst:1-227]()

## Integration with Data Acquisition Systems

The utility modules integrate with TuShare's data acquisition systems, providing essential support services. Here's how these components work together:

```mermaid
sequenceDiagram
    participant User
    participant API as "TuShare API"
    participant DateUtil as "Date Utilities"
    participant NetUtil as "Network Utilities"
    participant DataFrame as "Pandas DataFrame"
    participant Storage as "Storage System"
    
    User->>API: Request data (e.g., get_hist_data)
    API->>DateUtil: Process date parameters
    DateUtil-->>API: Return formatted dates
    API->>NetUtil: Request data from external source
    NetUtil-->>API: Return raw data
    API->>DataFrame: Parse and format data
    API-->>User: Return DataFrame
    User->>Storage: Save data (e.g., to_csv, to_sql)
```

### Billboard Data Example

The Billboard module demonstrates how utility systems are integrated into data acquisition functions:

```python
def top_list(date = None, retry_count=3, pause=0.001):
    """Gets daily top list of stocks"""
    if date is None:
        if du.get_hour() < 18:  # Using date utils to determine time
            date = du.last_tddate()  # Get last trading date
        else:
            date = du.today()
    else:
        if(du.is_holiday(date)):  # Check if date is a holiday
            return None
    # ... rest of function ...
```

This example shows how the `dateu` utility module is used to handle date logic in the Billboard data acquisition function.

Sources: [tushare/stock/billboard.py:28-95]()

## Performance Considerations

When working with the utilities and data management functions, consider these performance implications:

1. **Storage Format Selection**: 
   - CSV is simple but slow for large datasets
   - HDF5 provides the best performance for large time series data
   - SQL databases work well for data that needs to be queried frequently

2. **Date Calculations**:
   - Trading calendar operations can be expensive as they load calendar files
   - Cache results when making repeated calls with the same parameters

3. **Network Operations**:
   - External API calls are the most common bottleneck
   - Use appropriate retry mechanisms for reliability
   - Consider implementing local caching for frequently accessed data

## Best Practices

1. **Data Storage**:
   - Store raw data in its original granularity
   - Use appropriate compression for large datasets
   - Document data transformations for reproducibility

2. **Date Handling**:
   - Use TuShare's date utilities for consistency with its data formats
   - Be aware of trading vs. calendar days when analyzing financial data

3. **Error Handling**:
   - Implement proper exception handling for network operations
   - Validate dates against the trading calendar to avoid requesting non-existent data

4. **Resource Management**:
   - Close database connections after use
   - Release file handles promptly when working with file storage

Sources: [docs/storing.rst:10-227](), [tushare/util/dateu.py:77-99](), [tushare/util/netbase.py:9-28]()

---

# Page: Date Utilities

# Date Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tushare/stock/billboard.py](tushare/stock/billboard.py)
- [tushare/stock/ref_vars.py](tushare/stock/ref_vars.py)
- [tushare/util/dateu.py](tushare/util/dateu.py)
- [tushare/util/netbase.py](tushare/util/netbase.py)

</details>



The Date Utilities module provides specialized functionality for manipulating dates and times in financial market contexts. This module offers critical tools for determining trading days, calculating financial quarter dates, checking market holidays, and performing other date-related operations required for financial data processing in TuShare.

## Purpose and Scope

The `dateu.py` utility module serves as the foundation for date handling throughout the TuShare system. Its primary purposes include:

1. Providing current date and time information
2. Calculating relative dates (e.g., previous trading day)
3. Determining quarter boundaries for financial reporting
4. Checking trading calendars to identify market holidays
5. Supporting date formats required by financial data sources

This utility module is used extensively by various data acquisition modules in TuShare, particularly for ensuring that requests for financial data are made with valid trading dates.

Sources: [tushare/util/dateu.py:1-129]()

## Architecture Context

The Date Utilities module is a core component of TuShare's utility layer, providing essential services to the various data acquisition modules.

### Date Utilities in TuShare Architecture

```mermaid
graph TD
    subgraph "TuShare API Surface"
        API["__init__.py - Public API"]
    end
    
    subgraph "Data Acquisition Modules"
        Trading["trading.py - Market Data"]
        Billboard["billboard.py - Top Lists"]
        Fundamental["fundamental.py - Financial Data"]
        OtherModules["Other Data Modules"]
    end
    
    subgraph "Utility Layer"
        DateUtils["dateu.py - Date Utilities"]
        NetUtils["netbase.py - Network Utilities"]
        OtherUtils["Other Utilities"]
    end
    
    API --> Trading
    API --> Billboard
    API --> Fundamental
    API --> OtherModules
    
    Trading --> DateUtils
    Billboard --> DateUtils
    Fundamental --> DateUtils
    OtherModules --> DateUtils
    
    DateUtils --> TradingCalendar["Trading Calendar (ALL_CAL_FILE)"]
```

Sources: [tushare/util/dateu.py:77-84](), [tushare/stock/billboard.py:54-61]()

## Core Components

The Date Utilities module contains several function groups that provide different aspects of date manipulation functionality:

### Date Utilities Components

```mermaid
graph TD
    subgraph "dateu.py - Date Utilities"
        CurrentDate["Current Date & Time Functions"]
        RelativeDates["Relative Date Functions"]
        TradingCalendar["Trading Calendar Functions"]
        QuarterHandling["Quarter Calculation Functions"]
        DateCalculations["General Date Calculations"]
    end
    
    CurrentDate --> today["today()"]
    CurrentDate --> get_now["get_now()"]
    CurrentDate --> get_year["get_year()"]
    CurrentDate --> get_month["get_month()"]
    CurrentDate --> get_hour["get_hour()"]
    
    RelativeDates --> today_last_year["today_last_year()"]
    RelativeDates --> day_last_week["day_last_week()"]
    RelativeDates --> last_tddate["last_tddate()"]
    
    TradingCalendar --> trade_cal["trade_cal()"]
    TradingCalendar --> is_holiday["is_holiday()"]
    
    QuarterHandling --> year_qua["year_qua()"]
    QuarterHandling --> _quar["_quar()"]
    QuarterHandling --> get_quarts["get_quarts()"]
    QuarterHandling --> get_q_date["get_q_date()"]
    
    DateCalculations --> diff_day["diff_day()"]
    DateCalculations --> tt_dates["tt_dates()"]
    DateCalculations --> int2time["int2time()"]
```

Sources: [tushare/util/dateu.py:8-126]()

## Function Reference

The table below details the primary functions provided by the Date Utilities module:

| Function | Description | Parameters | Return Value |
|----------|-------------|------------|--------------|
| `year_qua(date)` | Extracts year and quarter from a date string | `date`: string in format 'YYYY-MM-DD' | List [year, quarter] |
| `today()` | Returns today's date | None | Date string in format 'YYYY-MM-DD' |
| `get_year()` | Returns current year | None | Year as integer |
| `get_month()` | Returns current month | None | Month as integer |
| `get_hour()` | Returns current hour | None | Hour as integer |
| `today_last_year()` | Returns date from one year ago | None | Date string in format 'YYYY-MM-DD' |
| `day_last_week(days=-7)` | Returns date from specified days ago | `days`: Days to go back, default -7 | Date string in format 'YYYY-MM-DD' |
| `get_now()` | Returns current datetime | None | Datetime string in format 'YYYY-MM-DD HH:MM:SS' |
| `int2time(timestamp)` | Converts Unix timestamp to datetime string | `timestamp`: Unix timestamp | Datetime string in format 'YYYY-MM-DD HH:MM:SS' |
| `diff_day(start, end)` | Calculates days difference between two dates | `start`, `end`: Date strings | Integer days difference |
| `get_quarts(start, end)` | Gets a list of quarters between two dates | `start`, `end`: Date strings | List of [year, quarter] pairs |
| `trade_cal()` | Gets trading calendar | None | DataFrame with calendar dates and isOpen flag |
| `is_holiday(date)` | Checks if a date is a holiday/non-trading day | `date`: Date string | Boolean (True if holiday) |
| `last_tddate()` | Gets the last trading date | None | Date string for last trading day |
| `tt_dates(start, end)` | Gets dates in two-year increments | `start`, `end`: Date strings | List of years |
| `get_q_date(year, quarter)` | Gets end date of a specific quarter | `year`: Year, `quarter`: Quarter | Date string for quarter end |

Sources: [tushare/util/dateu.py:8-126]()

## Quarter Handling

The Date Utilities module provides specialized functions for handling financial quarters, which are critical for financial reporting data:

```mermaid
flowchart TD
    Start["Input Date (YYYY-MM-DD)"] --> YearQua["year_qua()"]
    YearQua --> ExtractYear["Extract Year (first 4 chars)"]
    YearQua --> ExtractMonth["Extract Month (chars 5-7)"]
    ExtractMonth --> _quar["_quar()"]
    _quar --> Q1{"Month in [1,2,3]?"}
    Q1 -- Yes --> Return1["Return '1'"]
    Q1 -- No --> Q2{"Month in [4,5,6]?"}
    Q2 -- Yes --> Return2["Return '2'"]
    Q2 -- No --> Q3{"Month in [7,8,9]?"}
    Q3 -- Yes --> Return3["Return '3'"]
    Q3 -- No --> Q4{"Month in [10,11,12]?"}
    Q4 -- Yes --> Return4["Return '4'"]
    Q4 -- No --> ReturnNull["Return None"]
    
    ExtractYear --> CombineResult["Combine Results"]
    Return1 --> CombineResult
    Return2 --> CombineResult
    Return3 --> CombineResult
    Return4 --> CombineResult
    CombineResult --> FinalReturn["Return [Year, Quarter]"]
```

Sources: [tushare/util/dateu.py:8-24](), [tushare/util/dateu.py:72-75](), [tushare/util/dateu.py:124-126]()

## Trading Calendar Operations

A key feature of the Date Utilities module is its ability to determine trading days and holidays:

```mermaid
flowchart TD
    Start["Start"] --> TradeCal["trade_cal()"]
    TradeCal --> ReadCalendarFile["Read ALL_CAL_FILE"]
    ReadCalendarFile --> ReturnCalendarDF["Return Calendar DataFrame"]
    
    CheckDate["Input Date"] --> IsHoliday["is_holiday()"]
    IsHoliday --> GetHolidays["Get Non-Trading Days from Calendar"]
    IsHoliday --> CheckWeekend{"Is Weekend?"}
    CheckWeekend -- "Yes" --> ReturnTrue["Return True (Holiday)"]
    CheckWeekend -- "No" --> CheckInHolidays{"In Holiday List?"}
    CheckInHolidays -- "Yes" --> ReturnTrue
    CheckInHolidays -- "No" --> ReturnFalse["Return False (Trading Day)"]
    
    GetCurrentDate["Get Current Date"] --> LastTD["last_tddate()"]
    LastTD --> CheckWeekday{"Is Sunday?"}
    CheckWeekday -- "Yes" --> Return2DaysAgo["Return 2 Days Ago"]
    CheckWeekday -- "No" --> Return1DayAgo["Return 1 Day Ago"]
```

Sources: [tushare/util/dateu.py:77-108]()

## Usage in Data Acquisition

The Date Utilities are extensively used in TuShare's data acquisition modules. For example, in the Billboard module (which retrieves "dragon-tiger" lists of top stock activities), date utilities help determine the appropriate dates for data requests:

```mermaid
flowchart TD
    Start["top_list() Function"] --> CheckDateParam{"Date Parameter\nProvided?"}
    
    CheckDateParam -- "No" --> CheckHour{"get_hour() < 18?"}
    CheckHour -- "Yes" --> UseLastTradingDate["Use last_tddate()"]
    CheckHour -- "No" --> UseTodayDate["Use today()"]
    
    CheckDateParam -- "Yes" --> CheckIsHoliday{"is_holiday(date)?"}
    CheckIsHoliday -- "Yes" --> ReturnNone["Return None\n(No Data on Holidays)"]
    CheckIsHoliday -- "No" --> ContinueProcess["Continue Processing"]
    
    UseLastTradingDate --> ContinueProcess
    UseTodayDate --> ContinueProcess
```

Sources: [tushare/stock/billboard.py:28-61]()

## Implementation Notes

1. The trading calendar functionality depends on a calendar file specified in the stock constants module (`cons.py`).
2. The `is_holiday()` function considers both weekends (Saturday and Sunday) and official market holidays from the calendar file.
3. Quarter calculations are based on calendar quarters (Q1: Jan-Mar, Q2: Apr-Jun, Q3: Jul-Sep, Q4: Oct-Dec).
4. Many date functions return string representations of dates to maintain compatibility with TuShare's data source APIs.
5. The module uses Python's standard library `datetime` and `time` modules for core date manipulation.

Sources: [tushare/util/dateu.py:3-5](), [tushare/util/dateu.py:77-99]()

## Conclusion

The Date Utilities module serves as a critical foundation for TuShare's financial data operations. By handling the complexities of trading calendars, quarter calculations, and date formatting, it enables the rest of the system to reliably request and process financial data across various markets and time periods.

---

# Page: Data Storage Options

# Data Storage Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/boxoffice.rst](docs/boxoffice.rst)
- [docs/datayes.rst](docs/datayes.rst)
- [docs/macro.rst](docs/macro.rst)
- [docs/storing.rst](docs/storing.rst)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for storing TuShare's financial data in various formats and databases. It covers file-based storage options (CSV, Excel, HDF5, JSON) and database solutions (SQL databases, MongoDB), along with parameters, implementation details, and best practices. For information about data acquisition and retrieval, see [Utilities and Data Management](#5) or [API Surface](#1.2).

## Overview of Storage Methods

TuShare provides multiple storage options to accommodate different use cases, from simple file storage to structured database systems. These methods leverage pandas' built-in storage capabilities while adding TuShare-specific handling for financial data.

```mermaid
flowchart TD
    subgraph "TuShare Data Flow"
        Data["Retrieved Financial Data"] --> DataFrames["Pandas DataFrames"]
        DataFrames --> Storage["Storage Options"]
    end
    
    subgraph "File Storage Options"
        Storage --> CSV["CSV Files"]
        Storage --> Excel["Excel Files"]
        Storage --> HDF5["HDF5 Files"]
        Storage --> JSON["JSON Files"]
    end
    
    subgraph "Database Storage Options"
        Storage --> SQL["SQL Databases"]
        Storage --> NoSQL["MongoDB (NoSQL)"]
    end
```

Sources: [docs/storing.rst:14-21]()

## File-Based Storage

### CSV Files

CSV (Comma-Separated Values) is the simplest storage option, ideal for dataset sharing and integration with spreadsheet software or other analytical tools.

#### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `path_or_buf` | CSV file path or StringIO object | None |
| `sep` | File content separator | `,` |
| `na_rep` | Character to represent NaN values | `''` |
| `float_format` | Format for float types | None |
| `columns` | Columns to save | None (all) |
| `header` | Whether to save column names | `True` |
| `index` | Whether to save index | `True` |
| `mode` | File creation mode ('w' or 'a') | `'w'` |
| `encoding` | File encoding format | None |
| `date_format` | Date format | None |

#### Usage Examples

**Basic Usage:**
```python
import tushare as ts

df = ts.get_hist_data('000875')
# Direct save
df.to_csv('c:/day/000875.csv')

# Select columns to save
df.to_csv('c:/day/000875.csv', columns=['open', 'high', 'low', 'close'])
```

**Appending Data:**
```python
import tushare as ts
import os

filename = 'c:/day/bigfile.csv'
for code in ['000875', '600848', '000981']:
    df = ts.get_hist_data(code)
    if os.path.exists(filename):
        df.to_csv(filename, mode='a', header=None)
    else:
        df.to_csv(filename)
```

Sources: [docs/storing.rst:23-74]()

### Excel Files

Excel storage is useful for data that needs to be shared with users of Microsoft Excel or for reports requiring formatting.

#### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `excel_writer` | File path or ExcelWriter object | None |
| `sheet_name` | Sheet name | `'Sheet1'` |
| `na_rep` | Character to represent NaN values | `''` |
| `float_format` | Format for float types | None |
| `columns` | Columns to save | None (all) |
| `header` | Whether to save column names | `True` |
| `index` | Whether to save index | `True` |
| `encoding` | File encoding format | None |
| `startrow` | Number of empty rows to leave at the top | 0 |
| `startcol` | Number of empty columns to leave at the left | 0 |

#### Usage Examples

```python
import tushare as ts

df = ts.get_hist_data('000875')
# Direct save
df.to_excel('c:/day/000875.xlsx')

# Set data position (starting from row 3, column 6)
df.to_excel('c:/day/000875.xlsx', startrow=2, startcol=5)
```

Sources: [docs/storing.rst:76-107]()

### HDF5 Files

HDF5 (Hierarchical Data Format) is optimized for large, complex datasets and high-performance access. TuShare uses PyTables to implement HDF5 storage.

#### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `path_or_buf` | File path or HDFStore object | None |
| `key` | Identifier in the HDF5 group | None |
| `mode` | Access mode ('a', 'w', 'r', 'r+') | `'a'` |
| `format` | Storage format ('fixed'/'f' or 'table'/'t') | `'fixed'` |
| `append` | Append to existing table (for table format) | `False` |
| `complevel` | Compression level (1-9) | 0 |
| `complib` | Compression library ('zlib', 'bzip2', 'lzo', 'blosc', None) | None |

#### Usage Examples

**Method 1:**
```python
import tushare as ts

df = ts.get_hist_data('000875')
df.to_hdf('c:/day/hdf.h5', '000875')
```

**Method 2:**
```python
import tushare as ts
from pandas import HDFStore

df = ts.get_hist_data('000875')
store = HDFStore('c:/day/store.h5')
store['000875'] = df
store.close()
```

Sources: [docs/storing.rst:108-144]()

### JSON Files

JSON (JavaScript Object Notation) storage is useful for API integration or web application development, providing a standard data interchange format.

#### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `path_or_buf` | JSON file path | None |
| `orient` | JSON format orientation ('columns', 'records', 'index', 'split', 'values') | `'columns'` |
| `force_ascii` | Convert characters to ASCII | `True` |

#### Usage Examples

```python
import tushare as ts

df = ts.get_hist_data('000875')
df.to_json('c:/day/000875.json', orient='records')

# Or directly get JSON string
json_str = df.to_json(orient='records')
print(json_str)
```

Sources: [docs/storing.rst:146-168]()

## Database Storage

### SQL Databases

TuShare supports storing data in SQL databases using SQLAlchemy. This approach is suitable for structured, relational data that requires complex queries.

```mermaid
flowchart LR
    subgraph "SQL Database Storage"
        TuShare["TuShare API"] --> DataFrame["Pandas DataFrame"]
        DataFrame --> SQLAlchemy["SQLAlchemy Engine"]
        SQLAlchemy --> Databases["Supported Databases"]
    end
    
    subgraph "Supported Databases"
        Databases --> MySQL["MySQL"]
        Databases --> PostgreSQL["PostgreSQL"]
        Databases --> SQLite["SQLite"]
        Databases --> MSSQL["MS SQL Server"]
        Databases --> Oracle["Oracle"]
    end
```

#### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `name` | Table name | None |
| `con` | Database connection (SQLAlchemy engine recommended) | None |
| `schema` | Database schema | None |
| `if_exists` | Action if table exists ('fail', 'replace', 'append') | `'fail'` |
| `index` | Include DataFrame index as column | `True` |
| `index_label` | Column name for index | None |
| `chunksize` | Rows per batch for bulk insert | None |
| `dtype` | Column data types dictionary | None |

#### Usage Examples

```python
from sqlalchemy import create_engine
import tushare as ts

df = ts.get_tick_data('600848', date='2014-12-22')
engine = create_engine('mysql://user:passwd@127.0.0.1/db_name?charset=utf8')

# Store in database
df.to_sql('tick_data', engine)

# Append data to existing table
df.to_sql('tick_data', engine, if_exists='append')
```

Sources: [docs/storing.rst:169-207]()

### MongoDB

For unstructured or semi-structured data, MongoDB offers a flexible NoSQL solution. While pandas doesn't provide direct MongoDB integration, TuShare demonstrates how to store data using the PyMongo driver.

#### Usage Example

```python
import pymongo
import json
import tushare as ts

conn = pymongo.Connection('127.0.0.1', port=27017)
df = ts.get_tick_data('600848', date='2014-12-22')

# Convert DataFrame to JSON records and insert into MongoDB
conn.db.tickdata.insert(json.loads(df.to_json(orient='records')))
```

Sources: [docs/storing.rst:208-226]()

## Storage Selection Guidelines

The choice of storage method depends on data volume, access patterns, and intended use:

| Storage Method | Best For | Considerations |
|----------------|----------|----------------|
| CSV | Simple sharing, small to medium data, spreadsheet integration | No compression, slow for large datasets |
| Excel | Visual reporting, formatted output | Size limitations, not suitable for automation |
| HDF5 | Large datasets, high-performance access, complex data structures | Requires PyTables, not human-readable |
| JSON | Web integration, API responses | Larger file size than binary formats |
| SQL Databases | Complex queries, relational data, multi-user access | Requires database setup, overhead for simple use cases |
| MongoDB | Unstructured data, document storage, schema flexibility | Requires MongoDB server, more complex setup |

```mermaid
flowchart TD
    Start["Select Storage Method"] --> Q1{"Data Size?"}
    Q1 -->|"Small (<100MB)"| Q2{"Need Human Readable?"}
    Q1 -->|"Medium (100MB-1GB)"| Q3{"Query Complexity?"}
    Q1 -->|"Large (>1GB)"| Q4{"Structure Type?"}
    
    Q2 -->|"Yes"| Q2a{"Format Needed?"}
    Q2 -->|"No"| HDF5["HDF5 Files"]
    
    Q2a -->|"Just Data"| CSV["CSV Files"]
    Q2a -->|"Visual Format"| Excel["Excel Files"]
    Q2a -->|"Web/API"| JSON["JSON Files"]
    
    Q3 -->|"Simple"| HDF5
    Q3 -->|"Complex/Multi-user"| SQL["SQL Database"]
    
    Q4 -->|"Structured"| Q5{"High Performance?"}
    Q4 -->|"Semi-structured"| MongoDB["MongoDB"]
    
    Q5 -->|"Yes"| HDF5
    Q5 -->|"No"| SQL
```

## Integration with Data Retrieval

The data storage capabilities in TuShare integrate seamlessly with its data retrieval functions, enabling workflow pipelines from acquisition to storage:

```mermaid
flowchart TD
    subgraph "TuShare Data Pipeline"
        API["TuShare API Functions"]
        Params["User Parameters"]
        Tokens["API Tokens"]
        
        Params --> API
        Tokens --> API
        
        API --> Requests["HTTP Requests"]
        Requests --> DataSource["External Financial Data Sources"]
        DataSource --> Response["Raw Response"]
        Response --> Parse["Data Parsing"]
        Parse --> Transform["Data Transformation"]
        Transform --> DataFrame["Pandas DataFrame"]
        
        DataFrame --> Storage["Storage Options"]
    end
    
    subgraph "Storage Implementation"
        Storage --> FileBased["File-Based Storage"]
        Storage --> DatabaseBased["Database Storage"]
        
        FileBased --> CSV["df.to_csv()"]
        FileBased --> Excel["df.to_excel()"]
        FileBased --> HDF5["df.to_hdf()"]
        FileBased --> JSON["df.to_json()"]
        
        DatabaseBased --> SQL["df.to_sql()"]
        DatabaseBased --> MongoDB["pymongo.insert()"]
    end
```

This integrated approach allows for flexible data workflows, from one-time extraction and storage to automated data pipelines that regularly update financial datasets.

Sources: [docs/storing.rst:14-226]()

---

# Page: Developer Information

# Developer Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [issues/from_email.txt](issues/from_email.txt)
- [issues/from_sns.txt](issues/from_sns.txt)
- [test/classifying_test.py](test/classifying_test.py)
- [test/macro_test.py](test/macro_test.py)
- [test/news_test.py](test/news_test.py)
- [test/storing_test.py](test/storing_test.py)
- [test/trading_test.py](test/trading_test.py)
- [test_unittest.py](test_unittest.py)

</details>



This document provides essential information for developers who want to understand, extend, or contribute to the TuShare codebase. It covers development environment setup, testing procedures, and architectural considerations. For information on common issues and their solutions, see [Common Issues and Troubleshooting](#6.1). For details on the testing framework, see [Testing Framework](#6.2).

## Development Environment Setup

Setting up a development environment for TuShare requires installing the necessary dependencies and configuring the project correctly.

### Prerequisites

TuShare requires the following major dependencies:

- Python (2.7, 3.4+)
- NumPy
- pandas
- lxml
- requests
- matplotlib (for visualization functions)
- pytesseract (for image processing)

### Installation for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/waditu/tushare.git
   cd tushare
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install in development mode:
   ```bash
   python setup.py develop
   ```

This allows you to modify the source code and have changes immediately reflected without reinstallation.

Sources: [.travis.yml:9-28]()

## Continuous Integration

TuShare uses Travis CI for continuous integration to ensure code quality and compatibility across Python versions.

### Travis CI Configuration

The CI process:
1. Sets up environment with Python 2.7 or 3.4
2. Installs Miniconda for dependency management
3. Installs required dependencies
4. Runs the test suite

```mermaid
flowchart TD
    A["Git Push"] --> B["Travis CI Triggered"]
    B --> C["Environment Setup"]
    C --> D["Install Dependencies"]
    D --> E["Run Tests"]
    E --> F{Tests Pass?}
    F -->|Yes| G["Build Success"]
    F -->|No| H["Build Failure"]
```

Sources: [.travis.yml:1-32]()

## Code Organization

The TuShare codebase is organized into modules that correspond to different types of financial data and functionality.

```mermaid
flowchart TD
    API["__init__.py
    API Surface"] --> Stock["Stock Data Modules"]
    API --> Alternative["Alternative Markets
    Modules"]
    API --> Utilities["Utility Modules"]
    API --> Premium["Premium Services"]
    
    Stock --> Trading["trading.py
    Market Data"]
    Stock --> Fundamental["fundamental.py
    Financial Data"]
    Stock --> Reference["reference.py
    Reference Data"]
    Stock --> Classifying["classifying.py
    Stock Classification"]
    Stock --> MacroEcon["macro.py
    Macroeconomic Data"]
    Stock --> Billboard["billboard.py
    Top Lists"]
    Stock --> News["newsevent.py
    News & Events"]
    
    Alternative --> Futures["futures/*.py
    Futures Markets"]
    Alternative --> Fund["fund/*.py
    Fund NAV"]
    Alternative --> Crypto["crypto/*.py
    Cryptocurrency"]
    
    Utilities --> DateUtils["dateu.py
    Date Utilities"]
    Utilities --> NetUtils["netbase.py
    Network Utilities"]
    Utilities --> TokenMgmt["upass.py
    Token Management"]
    
    Premium --> ProAPI["data_pro.py
    Pro API"]
    Premium --> TraderAPI["trader/*.py
    Trading API"]
```

Each module typically follows a consistent pattern:
- Constants and configuration in a `cons.py` file
- Data retrieval functions that return pandas DataFrames
- Utility functions specific to that domain

Sources: [test/trading_test.py:1-43](), [test/classifying_test.py:1-51](), [test/macro_test.py:1-50](), [test/news_test.py:1-38]()

## Testing Framework

TuShare uses Python's standard `unittest` framework for testing. Tests are organized by module, with each module having corresponding test files.

### Test Structure

```mermaid
flowchart TD
    MainTest["test_unittest.py
    Main Test Runner"] --> ModuleTests["Module-Specific Tests"]
    
    ModuleTests --> TradingTest["trading_test.py
    Stock Trading Tests"]
    ModuleTests --> ClassifyingTest["classifying_test.py
    Classification Tests"]
    ModuleTests --> MacroTest["macro_test.py
    Macroeconomic Tests"]
    ModuleTests --> NewsTest["news_test.py
    News & Events Tests"]
    ModuleTests --> StoringTest["storing_test.py
    Data Storage Tests"]
```

### Running Tests

To run the entire test suite:
```bash
python test_unittest.py
```

To run tests for a specific module:
```bash
python -m unittest test.trading_test
```

### Test Case Example

Each test module typically follows this pattern:
1. Import the module to be tested
2. Define a test class that inherits from `unittest.TestCase`
3. Define test methods that call TuShare functions with test parameters
4. Use assertions to verify expected behavior

Sources: [test_unittest.py:1-25](), [test/trading_test.py:1-43](), [test/classifying_test.py:1-51]()

## Data Storage Implementations

TuShare supports multiple data storage options, which developers should understand when extending functionality.

```mermaid
flowchart TD
    Data["TuShare Data
    (pandas DataFrame)"] --> FileFormats["File Storage Formats"]
    Data --> Databases["Database Storage"]
    
    FileFormats --> CSV["CSV Files
    df.to_csv()"]
    FileFormats --> Excel["Excel Files
    df.to_excel()"]
    FileFormats --> HDF["HDF5 Files
    df.to_hdf()"]
    FileFormats --> JSON["JSON Files
    df.to_json()"]
    
    Databases --> SQL["SQL Databases
    df.to_sql()"]
    Databases --> NoSQL["NoSQL (MongoDB)
    JSON Conversion"]
```

Example integrations for each storage type are provided in the `storing_test.py` file, which serves as a reference for developers implementing custom storage solutions.

Sources: [test/storing_test.py:1-61]()

## Data Flow Architecture

Understanding the data flow within TuShare is crucial for developers extending the system or adding new data sources.

```mermaid
flowchart LR
    User["User/Developer
    Code"] --> API["TuShare API
    Function Calls"]
    API --> Validation["Parameter
    Validation"]
    Validation --> Request["HTTP Request
    Formation"]
    Request --> ExternalAPI["External Data
    Source API"]
    ExternalAPI --> Response["Response
    Processing"]
    Response --> Parsing["Data Parsing &
    Transformation"]
    Parsing --> DataFrame["pandas DataFrame
    Construction"]
    DataFrame --> Storage["Optional Storage
    to File/DB"]
    DataFrame --> Return["Return Data
    to User"]
```

Most TuShare modules follow this standard data flow pattern, with variations in the specific external APIs used and the data transformation logic.

Sources: [test/trading_test.py:1-43](), [test/classifying_test.py:1-51](), [test/macro_test.py:1-50]()

## Common Development Challenges

Based on the issue tracking files, developers commonly encounter these challenges:

| Challenge | Description | Solution Approach |
|-----------|-------------|------------------|
| External API Changes | External data sources may change their API structure | Monitor for failures and update parsing logic |
| Data Format Inconsistencies | Some stock data may have inconsistent formats | Implement robust error handling and data validation |
| Performance Issues | Large data retrievals can be slow | Implement caching or batch processing |
| Authentication Issues | Some APIs require tokens or authentication | Use the upass module for token management |
| Historical Data Gaps | Historical data may have missing periods | Implement fallback data sources or data interpolation |

Sources: [issues/from_sns.txt:1-49](), [issues/from_email.txt:1-44]()

## Contributing Guidelines

When contributing to TuShare, please follow these practices:

1. **Testing**: Add tests for new functionality or fixes
2. **Documentation**: Update docstrings and comments for new or modified functions
3. **Code Style**: Follow the existing code style conventions
4. **Backward Compatibility**: Maintain backward compatibility where possible
5. **Error Handling**: Implement proper error handling and user feedback

## Extending TuShare

To add a new data source or functionality to TuShare:

1. Identify which module the new functionality belongs to
2. Study the existing functions in that module as templates
3. Create necessary constants in the module's `cons.py` file
4. Implement data retrieval function(s) following the standard pattern:
   - Parameter validation
   - URL/request formation
   - Data retrieval
   - Data transformation to pandas DataFrame
5. Add appropriate error handling
6. Write tests for the new functionality

```mermaid
flowchart TD
    Start["Identify New
    Data Source"] --> ExistingModule{"Fits Existing
    Module?"}
    
    ExistingModule -->|Yes| ExtendModule["Extend Existing
    Module"]
    ExistingModule -->|No| CreateModule["Create New
    Module"]
    
    ExtendModule --> Constants["Define Constants
    in cons.py"]
    CreateModule --> Constants
    
    Constants --> Functions["Implement Data
    Retrieval Functions"]
    Functions --> Tests["Write Unit Tests"]
    Tests --> Documentation["Add Documentation"]
    Documentation --> PR["Submit Pull
    Request"]
```

Developers should reference the existing modules in TuShare as templates when implementing new functionality, as they provide good examples of the standard patterns and practices used in the codebase.

Sources: [test/trading_test.py:1-43](), [test/classifying_test.py:1-51](), [test/macro_test.py:1-50]()

---

# Page: Common Issues and Troubleshooting

# Common Issues and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [issues/from_email.txt](issues/from_email.txt)
- [issues/from_sns.txt](issues/from_sns.txt)

</details>



This document covers common issues that users may encounter when working with TuShare, along with their solutions and troubleshooting strategies. For installation instructions, please refer to [Installation and Setup](#1.1). For API documentation, see [API Surface](#1.2).

## Overview of Common Issues

TuShare users typically encounter issues in several key areas. This diagram illustrates the main categories of issues and where they occur in the data flow:

```mermaid
flowchart TD
    User["User Code"] -->|"API Calls"| TuShare["TuShare Library"]
    TuShare -->|"HTTP Requests"| ExternalAPI["External Data Sources"]
    ExternalAPI -->|"Responses"| TuShare
    TuShare -->|"Transformed Data"| User
    
    subgraph "Common Issue Categories"
        A1["Authentication Issues"]
        A2["Parameter Errors"]
        A3["Network Connection Problems"]
        A4["Data Format Issues"]
        A5["Rate Limits & Timeouts"]
        A6["Version Compatibility"]
    end
    
    A1 -.-> TuShare
    A2 -.-> User
    A3 -.-> ExternalAPI
    A4 -.-> TuShare
    A5 -.-> ExternalAPI
    A6 -.-> TuShare
```

Sources: issues/from_sns.txt, issues/from_email.txt

## Authentication and Token Issues

### Problem: API Token Invalid or Missing

One of the most common issues is related to authentication, especially when using TuShare Pro features.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant TuShare as "TuShare Library"
    participant Pro as "TuShare Pro Server"
    
    User->>TuShare: "Call API function"
    TuShare->>Pro: "Request data with token"
    Pro-->>TuShare: "Token invalid error"
    TuShare-->>User: "Raise authentication exception"
```

### Solutions:

1. Ensure you've set your token correctly using:
   ```python
   import tushare as ts
   ts.set_token('your_token_here')
   ```

2. Verify your token is active by logging into the TuShare website and checking your account status

3. For TuShare Pro users, check if you have exceeded your data usage quota

Sources: issues/from_email.txt

## Data Retrieval Issues

### Problem: Missing or Incomplete Data

Users frequently report issues with missing data for certain stock codes or time periods.

```mermaid
flowchart TD
    A["User Request"] -->|"get_hist_data('600102')"| B["Stock Data Function"]
    B -->|"Request data"| C["External Data Source"]
    C -->|"Return data"| D{"Data Available?"}
    D -->|"Yes"| E["Process Data"]
    D -->|"No"| F["Return None or Empty DataFrame"]
    E --> G["Return to User"]
    F --> G
    
    subgraph "Troubleshooting Steps"
        T1["Check if code exists"]
        T2["Verify time period validity"]
        T3["Try alternative data source"]
        T4["Check network connectivity"]
    end
```

### Solutions:

1. Verify the stock code exists and is active during the requested time period
2. For historical data, some sources have limited history - try different date ranges
3. For newly listed stocks, data might not be immediately available
4. Some stock data might be temporarily unavailable due to source API issues

Example of handling missing data:
```python
import tushare as ts

# Better error handling
try:
    df = ts.get_hist_data('000001')
    if df is None or df.empty:
        print("No data available for this stock")
    else:
        print(f"Retrieved {len(df)} records")
except Exception as e:
    print(f"Error retrieving data: {e}")
```

Sources: issues/from_sns.txt, issues/from_email.txt

## API Parameter Problems

### Problem: Incorrect Parameter Format

Many errors occur due to incorrect parameter formatting or invalid parameter values.

### Solutions:

| Parameter Type | Common Mistakes | Correct Usage |
|----------------|-----------------|--------------|
| Stock Codes    | Missing leading zeros<br>Using wrong market prefix | '000001' (not '1')<br>'sh600000' or '600000' depending on function |
| Date Ranges    | Wrong date format<br>Invalid date range | 'YYYY-MM-DD' format<br>Ensure start_date < end_date |
| Data Types     | Using string instead of integer<br>Wrong enumeration value | year=2021 (not year='2021')<br>Use constants from ts.cons |

### Debugging Parameter Issues:

```mermaid
flowchart LR
    A["Identify Error Message"] --> B["Check Parameter Requirements"]
    B --> C["Verify Parameter Format"]
    C --> D["Test with Known Working Example"]
    D --> E["Gradually Modify Parameters"]
    
    subgraph "Common Parameter Errors"
        P1["Wrong date format"]
        P2["Invalid stock code"]
        P3["Incorrect parameter type"]
        P4["Missing required parameter"]
    end
```

Sources: issues/from_sns.txt, issues/from_email.txt

## Data Format and Type Errors

### Problem: Data Type Conversion Errors

Users often encounter type conversion errors when processing returned data.

```mermaid
flowchart TD
    A["API Call"] --> B["Raw Data"] 
    B --> C["Type Conversion"]
    C -->|"Success"| D["DataFrame"]
    C -->|"Error"| E["TypeError or ValueError"]
    
    subgraph "Type Error Solutions"
        S1["Check for None/NaN values"]
        S2["Apply proper type conversion"]
        S3["Use fillna() before conversion"]
        S4["Handle mixed types appropriately"]
    end
```

### Solutions:

1. Handle potential `None` or `NaN` values before conversions:
   ```python
   # Instead of direct conversion
   df['value'] = df['value'].astype(float)
   
   # Handle missing values first
   df['value'] = df['value'].fillna(0).astype(float)
   ```

2. Use data cleaning before analysis:
   ```python
   # Clean numeric columns
   for col in ['open', 'high', 'low', 'close']:
       df[col] = pd.to_numeric(df[col], errors='coerce')
   ```

3. For date index issues mentioned in the emails:
   ```python
   # When saving to SQL and keeping the date index
   df['date'] = df.index
   df.to_sql('table_name', con=engine, index=False)
   ```

Sources: issues/from_email.txt

## Network and Connection Issues

### Problem: Connection Timeouts and Request Failures

Network issues often cause data retrieval failures, especially with external data sources.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant TuShare as "TuShare Library"
    participant Network as "Network Layer"
    participant External as "External API"
    
    User->>TuShare: "Request data"
    TuShare->>Network: "Send HTTP request"
    
    alt Successful case
        Network->>External: "Request received"
        External->>Network: "Send response"
        Network->>TuShare: "Deliver response"
        TuShare->>User: "Return processed data"
    else Timeout
        Network--xExternal: "Request times out"
        Network-->>TuShare: "Connection timeout"
        TuShare-->>User: "Raise exception"
    else Server error
        Network->>External: "Request received"
        External-->>Network: "5xx error"
        Network-->>TuShare: "Server error"
        TuShare-->>User: "Raise exception"
    end
```

### Solutions:

1. Implement retry logic for transient network issues:
   ```python
   import time
   from functools import wraps
   
   def retry(max_tries=3, delay_seconds=1):
       def decorator(func):
           @wraps(func)
           def wrapper(*args, **kwargs):
               tries = 0
               while tries < max_tries:
                   try:
                       return func(*args, **kwargs)
                   except Exception as e:
                       tries += 1
                       if tries == max_tries:
                           raise
                       time.sleep(delay_seconds)
           return wrapper
       return decorator
   
   @retry(max_tries=3)
   def get_data_with_retry(code):
       return ts.get_hist_data(code)
   ```

2. Check your network connection and proxy settings
3. Verify that external data sources are operational
4. Implement proper error handling that can distinguish between different network issues

Sources: issues/from_sns.txt

## Version Compatibility Issues

### Problem: Code Breaking Changes Between Versions

TuShare has evolved over time, and some functions or parameters may change between versions.

```mermaid
flowchart TD
    A["TuShare Version"] --> B{"API Changes?"}
    B -->|"Yes"| C["Check Changelog"]
    B -->|"No"| D["Use as Documented"]
    C --> E["Update Code"]
    
    subgraph "Version-Specific Issues"
        V1["Function renamed/removed"]
        V2["Parameter changes"]
        V3["Return format changes"]
        V4["Dependency conflicts"]
    end
```

### Solutions:

1. Always check the TuShare version you're using:
   ```python
   import tushare as ts
   print(ts.__version__)
   ```

2. Key version-specific issues include:
   - Column name changes in DataFrames
   - Function parameter changes
   - Return type modifications
   - Data source changes

3. For version-specific issues, consider pinning your TuShare version in your requirements:
   ```
   tushare==1.2.80
   ```

Sources: issues/from_email.txt, issues/from_sns.txt

## Data Source Availability Issues

Data source availability is a common issue since TuShare relies on external financial data sources that may change their APIs or go offline temporarily.

```mermaid
flowchart TD
    A["TuShare Library"] --> B["Primary Data Source"]
    A --> C["Alternate Data Source 1"]
    A --> D["Alternate Data Source 2"]
    
    B -->|"Available"| E["Return Data"]
    B -->|"Unavailable"| F["Try Alternate"]
    F --> C
    C -->|"Available"| E
    C -->|"Unavailable"| G["Try Next"]
    G --> D
    D -->|"Available"| E
    D -->|"All Sources Unavailable"| H["Return Error"]
```

### Solutions:

1. If a specific function isn't working, try an alternative function that provides similar data
2. For market data, TuShare often provides multiple sources:
   - If `get_hist_data()` fails, try `get_h_data()` or `get_k_data()`
   - If real-time data fails from one source, try a different real-time function

3. Check if the data source is temporarily unavailable (some financial websites perform maintenance during non-market hours)

4. For Pro API users, issues with data availability should be reported to TuShare support

Sources: issues/from_sns.txt

## Specific Function Troubleshooting

Based on reported issues, here are some function-specific troubleshooting tips:

### get_hist_data() Issues

Problem: Missing data for certain stock codes (e.g., 600102) as mentioned in the issues files.

Solution:
- Verify the stock code exists and is active
- Try using `get_k_data()` as an alternative
- Check if the stock has been suspended or delisted during the requested period

### get_report_data() Issues

Problem: Missing companies or duplicate entries in financial report data.

Solution:
- Financial data is updated periodically; check for the most recent data
- Some companies might have delayed reporting
- Use the appropriate quarter parameter (1-4) for the reporting period you need

### Dividend and Split Data Issues

Problem: Abnormal dividend data with null values.

Solution:
- Historical dividend data might be incomplete for some stocks
- Use `try/except` blocks to handle potential issues with dividend data
- For dividend-adjusted prices, consider using `get_h_data()` with the parameter `autype='hfq'`

Sources: issues/from_email.txt, issues/from_sns.txt

## Debugging Techniques

```mermaid
flowchart LR
    A["Identify Error"] --> B["Locate Error Source"]
    B --> C["Check Documentation"]
    C --> D["Try Simplified Example"]
    D --> E["Implement Solution"]
    
    subgraph "Debugging Tools"
        T1["Logging"]
        T2["Exception Handling"]
        T3["Print Statements"]
        T4["API Testing"]
    end
```

### Effective Debugging Steps:

1. **Enable verbose logging** to see detailed information about requests:
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

2. **Isolate the problem** by testing with minimal code:
   ```python
   # Test basic functionality
   import tushare as ts
   try:
       df = ts.get_stock_basics()
       print("Connection works")
       print(df.head())
   except Exception as e:
       print(f"Base connection issue: {e}")
   ```

3. **Verify parameters** independently before using in functions:
   ```python
   # Test if a date is valid
   from datetime import datetime
   try:
       date_str = '2021-01-01'
       date_obj = datetime.strptime(date_str, '%Y-%m-%d')
       print(f"Valid date: {date_obj}")
   except ValueError:
       print("Invalid date format")
   ```

4. **Check returned data properties** to identify issues:
   ```python
   df = ts.get_hist_data('000001')
   if df is not None:
       print(f"Data types: {df.dtypes}")
       print(f"Any NaN values: {df.isnull().any().any()}")
       print(f"Row count: {len(df)}")
   ```

Sources: issues/from_email.txt, issues/from_sns.txt

## Getting Help and Support

When you've tried the troubleshooting steps and still have issues, here are ways to get additional help:

1. **Check GitHub Issues**: Many common problems are already documented in the TuShare GitHub repository issues section

2. **Join the TuShare QQ Group**: As mentioned in the issues files, there are active QQ groups where users discuss TuShare problems

3. **Format your help request** with:
   - TuShare version
   - Python version
   - Complete error message
   - Minimal code example that reproduces the issue
   - What you've already tried

4. **Contribute solutions**: If you solve a difficult issue, consider contributing to the documentation or issue tracker to help others

Sources: issues/from_sns.txt, issues/from_email.txt

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [test/billboard_test.py](test/billboard_test.py)
- [test/classifying_test.py](test/classifying_test.py)
- [test/fund_test.py](test/fund_test.py)
- [test/macro_test.py](test/macro_test.py)
- [test/news_test.py](test/news_test.py)
- [test/ref_test.py](test/ref_test.py)
- [test/shibor_test.py](test/shibor_test.py)
- [test/storing_test.py](test/storing_test.py)
- [test/trading_test.py](test/trading_test.py)
- [test_unittest.py](test_unittest.py)

</details>



## Overview

This document provides a comprehensive guide to the testing infrastructure used in the TuShare codebase. The testing framework is designed to verify the core functionality of TuShare's financial data acquisition capabilities, ensuring that data retrieval from various sources functions correctly before changes are released.

The testing system is built on Python's standard `unittest` framework and includes both individual module tests and continuous integration support via Travis CI.

Sources: [.travis.yml:1-33](), [test_unittest.py:1-25]()

## Testing Architecture

TuShare's testing framework follows a modular structure that mirrors the organization of the main codebase. Tests are organized into separate modules that correspond to the main functional areas of the application.

### Test Organization Diagram

```mermaid
graph TD
    subgraph "Test Framework"
        TestRunner["test_unittest.py - Main Test Runner"]
        TravisCI[".travis.yml - CI Configuration"]
        
        subgraph "Module Tests"
            TradingTest["trading_test.py - Market Data Tests"]
            RefTest["ref_test.py - Reference Data Tests"]
            NewsTest["news_test.py - News & Events Tests"]
            ClassifyTest["classifying_test.py - Classification Tests"]
            FundTest["fund_test.py - Fund Tests"]
            MacroTest["macro_test.py - Macroeconomic Tests"]
            ShiborTest["shibor_test.py - Shibor Rate Tests"]
            BillboardTest["billboard_test.py - Top List Tests"]
            StoringTest["storing_test.py - Data Storage Tests"]
        end
    end
    
    TestRunner --> TradingTest
    TravisCI --> TestRunner
    
    TradingTest --> TradingModule["tushare.stock.trading"]
    RefTest --> ReferenceModule["tushare.stock.reference"]
    NewsTest --> NewsModule["tushare.stock.newsevent"]
    ClassifyTest --> ClassifyModule["tushare.stock.classifying"]
    FundTest --> FundamentalModule["tushare.stock.fundamental"]
    MacroTest --> MacroModule["tushare.stock.macro"]
    ShiborTest --> ShiborModule["tushare.stock.shibor"]
    BillboardTest --> BillboardModule["tushare.stock.billboard"]
    StoringTest --> StorageOptions["Various Storage Methods"]
```

Sources: [test/trading_test.py:1-43](), [test/ref_test.py:1-57](), [test/news_test.py:1-38](), [test/classifying_test.py:1-51](), [test/fund_test.py:1-43](), [test/macro_test.py:1-50](), [test/shibor_test.py:1-33](), [test/billboard_test.py:1-35](), [test/storing_test.py:1-61]()

## Test Case Structure

Tests in TuShare follow a consistent pattern using the Python `unittest` framework. Each test module contains a `Test` class that inherits from `unittest.TestCase` and implements various test methods for specific functionality.

### Standard Test Case Pattern Diagram

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +assertEqual()
        +assertTrue()
        +assertFalse()
        +assertRaises()
    }
    
    class TuShareTestCase {
        +set_data()
        +test_specific_function1()
        +test_specific_function2()
        +test_specific_function3()
    }
    
    unittest.TestCase <|-- TuShareTestCase
```

Sources: [test/trading_test.py:9-43](), [test/ref_test.py:9-57]() 

### Typical Test Case Structure

Most test files follow this basic pattern:

1. Import the unittest framework and relevant TuShare modules
2. Define a `Test` class that extends `unittest.TestCase`
3. Implement a `set_data` method to initialize test data
4. Implement test methods for each function to be tested
5. Run the tests using unittest's main runner

Example structure from the trading test module:

```python
# Import statements
import unittest
import tushare.stock.trading as fd

class Test(unittest.TestCase):
    # Data setup method
    def set_data(self):
        self.code = '600848'
        self.start = '2015-01-03'
        self.end = '2015-04-07'
        
    # Test methods
    def test_get_hist_data(self):
        self.set_data()
        print(fd.get_hist_data(self.code, self.start))
        
    def test_get_tick_data(self):
        self.set_data()
        print(fd.get_tick_data(self.code, self.end))
    
    # More test methods...

if __name__ == "__main__":
    unittest.main()
```

Sources: [test/trading_test.py:1-43]()

## Running Tests

TuShare offers multiple ways to run tests, depending on your requirements.

### Running Individual Module Tests

To test a specific module, you can execute the corresponding test file directly:

```bash
python test/trading_test.py
```

This will run all tests in the specified module using the unittest framework.

### Running All Tests

To run all tests in the TuShare codebase, you can use the main test runner:

```bash
python test_unittest.py
```

This is the same command used by the continuous integration system.

Sources: [test_unittest.py:1-25](), [.travis.yml:30-31]()

## Continuous Integration

TuShare uses Travis CI for continuous integration testing. The configuration is defined in `.travis.yml` at the root of the repository.

### CI Pipeline Diagram

```mermaid
flowchart TD
    subgraph "Travis CI Pipeline"
        Init["Set Python Version (2.7/3.4)"]
        InstallDeps["Install Dependencies"]
        SetupEnv["Set Up Environment"]
        RunTests["Run Tests"]
        Results["Report Results"]
    end
    
    Init --> InstallDeps
    InstallDeps --> SetupEnv
    SetupEnv --> RunTests
    RunTests --> Results
    
    InstallDeps --> |"conda install"| Packages["numpy, scipy, pandas, matplotlib, lxml, pytesseract"]
    SetupEnv --> |"python setup.py install"| TuShareInstall["Install TuShare"]
    RunTests --> |"python test_unittest.py"| TestRunner["Main Test Runner"]
```

Sources: [.travis.yml:1-33]()

### Travis CI Configuration

The Travis CI configuration:

1. Tests on Python versions 2.7 and 3.4
2. Uses Miniconda to set up the Python environment
3. Installs required dependencies (numpy, scipy, pandas, matplotlib, lxml, pytesseract)
4. Installs TuShare using `setup.py`
5. Runs tests using `test_unittest.py`

Sources: [.travis.yml:1-33]()

## Test Coverage by Module

The TuShare testing framework covers all major functional areas of the codebase. Each module has specific tests that verify its functionality.

| Module | Test File | Functions Tested |
|--------|-----------|------------------|
| Trading | trading_test.py | get_hist_data, get_tick_data, get_today_all, get_realtime_quotes, get_h_data, get_today_ticks |
| Reference | ref_test.py | profit_data, forecast_data, xsg_data, fund_holdings, new_stocks, sh_margin_details, sh_margins, sz_margins, sz_margin_details |
| News & Events | news_test.py | get_latest_news, get_notices, notice_content, guba_sina |
| Classification | classifying_test.py | get_industry_classified, get_concept_classified, get_area_classified, get_gem_classified, get_sme_classified, get_st_classified, get_hs300s, get_sz50s, get_zz500s |
| Fundamental | fund_test.py | get_stock_basics (others commented out) |
| Macroeconomic | macro_test.py | get_gdp_year, get_gdp_quarter, get_gdp_for, get_gdp_pull, get_gdp_contrib, get_cpi, get_ppi, get_deposit_rate, get_loan_rate, get_rrr, get_money_supply, get_money_supply_bal |
| SHIBOR | shibor_test.py | shibor_data, shibor_quote_data, shibor_ma_data, lpr_data, lpr_ma_data |
| Billboard | billboard_test.py | top_list, cap_tops, broker_tops, inst_tops, inst_detail |
| Data Storage | storing_test.py | Various storage methods: CSV, XLS, HDF, JSON, SQL, NoSQL |

Sources: [test/trading_test.py:1-43](), [test/ref_test.py:1-57](), [test/news_test.py:1-38](), [test/classifying_test.py:1-51](), [test/fund_test.py:1-43](), [test/macro_test.py:1-50](), [test/shibor_test.py:1-33](), [test/billboard_test.py:1-35](), [test/storing_test.py:1-61]()

## Test Data Management

Most test modules in TuShare use a `set_data` method to set up test data. This method typically defines:

- Stock codes (e.g., '600848')
- Date ranges (start and end dates)
- Year and quarter values
- Other parameters specific to the module being tested

This approach allows tests to use consistent data and makes it easy to modify test parameters in a single location.

```python
def set_data(self):
    self.code = '600848'
    self.start = '2015-01-03'
    self.end = '2015-04-07'
    self.year = 2014
    self.quarter = 4
```

Sources: [test/trading_test.py:11-16](), [test/ref_test.py:11-18]()

## Writing New Tests

When extending the TuShare codebase with new functionality, it's important to add corresponding tests. Here are guidelines for creating new tests:

1. Create a new test file or extend an existing one based on which module you're modifying
2. Follow the established pattern: inherit from `unittest.TestCase` and implement test methods
3. Use the `set_data` method to initialize test parameters
4. Name your test methods with the prefix `test_` so they are automatically recognized by the unittest framework
5. Verify that your tests pass on both Python 2.7 and 3.4 to maintain compatibility

### Standard Test Development Workflow

```mermaid
flowchart LR
    subgraph "Test Development Workflow"
        NewFeature["Develop New Feature"]
        WriteTest["Write Test Case"]
        RunLocal["Run Tests Locally"]
        PushCode["Push Code"]
        CIBuild["CI Build & Test"]
    end
    
    NewFeature --> WriteTest
    WriteTest --> RunLocal
    RunLocal --> |"Tests Pass"| PushCode
    RunLocal --> |"Tests Fail"| FixCode["Fix Code or Test"]
    FixCode --> RunLocal
    PushCode --> CIBuild
    CIBuild --> |"CI Passes"| MergePR["Merge PR"]
    CIBuild --> |"CI Fails"| FixCIIssues["Fix CI Issues"]
    FixCIIssues --> PushCode
```

Sources: [.travis.yml:1-33](), [test_unittest.py:1-25]()

## Troubleshooting Tests

If you encounter issues when running tests, consider these common solutions:

1. **Missing Dependencies**: Ensure all required packages are installed using:
   ```bash
   conda install numpy scipy pandas matplotlib lxml pytesseract
   ```

2. **API Timeouts**: Some tests may fail due to API rate limits or timeouts. Consider:
   - Adding retry mechanisms
   - Implementing mock responses for testing
   - Adding longer timeouts for network requests

3. **Python Version Compatibility**: Ensure your code is compatible with both Python 2.7 and 3.4 as both are tested in CI.

Sources: [.travis.yml:26-28]()

## Related Documentation

For information about other aspects of the TuShare system, refer to:

- For the overall system architecture, see [Overview of TuShare](#1)
- For information about data storage options, see [Data Storage Options](#5.2)
- For issues that may affect testing, see [Common Issues and Troubleshooting](#6.1)