<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/tushare · page 1 Overview of TuShare · fetched 2026-11-19 -->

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

