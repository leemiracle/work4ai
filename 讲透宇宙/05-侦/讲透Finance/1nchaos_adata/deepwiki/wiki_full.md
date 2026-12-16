# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [adata/__init__.py](adata/__init__.py)
- [adata/__version__.py](adata/__version__.py)
- [adata/bond/info/__init__.py](adata/bond/info/__init__.py)
- [adata/fund/info/__init__.py](adata/fund/info/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/utils/csv_utils.py](tests/utils/csv_utils.py)

</details>



## Purpose and Scope

AData is a Python package that provides easy access to Chinese financial market data, with a primary focus on A-share stock market information. The library aggregates data from multiple public financial data sources, implements a comprehensive error handling strategy, and presents a unified API for developers and quantitative analysts. The package is specifically designed for retrieving trading-related information to support quantitative analysis and algorithmic trading strategies.

For detailed installation instructions, see [Installation and Setup](#1.1). For an explanation of key terms and concepts used throughout the package, see [Key Concepts and Terminology](#1.2).

Sources: [adata/__version__.py:1-24](), [README.md:12-20]()

## Core Features

- Multi-source data integration with automatic fallback mechanism
- Comprehensive coverage of Chinese A-share market data
- Support for stocks, ETFs, bonds, and market sentiment analysis
- Clean, standardized data output as pandas DataFrames
- Proxy configuration for handling request limitations

Sources: [README.md:16-18](), [README.md:229-239]()

## System Architecture

The AData package is organized into several core modules, each focusing on a specific domain of financial data. The architecture enables modular development and clear separation of concerns.

```mermaid
graph TD
    subgraph "adata Package"
        direction TB
        core["Core Package<br>(Version, Config)"]
        stockMod["Stock Module"]
        fundMod["Fund Module"]
        bondMod["Bond Module"]
        sentMod["Sentiment Module"]
        common["Common Utilities"]
    end
    
    stockMod --- core
    fundMod --- core
    bondMod --- core
    sentMod --- core
    common --- core
    
    subgraph "External Data Sources" 
        direction LR
        eastmoney["Eastmoney"]
        tonghuashun["Tonghuashun (THS)"]
        baidu["Baidu Finance"]
        sina["Sina Finance"]
        tencent["Tencent Finance"]
    end
    
    stockMod --> eastmoney
    stockMod --> tonghuashun
    stockMod --> baidu
    stockMod --> sina
    stockMod --> tencent
    
    fundMod --> eastmoney
    fundMod --> tonghuashun
    
    bondMod --> tonghuashun
    
    sentMod --> eastmoney
    sentMod --> tonghuashun
    
    common -.-> eastmoney
    common -.-> tonghuashun
    common -.-> baidu
```

Sources: [adata/__init__.py:1-50](), [README.md:125-131]()

## Data Domains

AData organizes financial data into distinct domains, each with its own specialized APIs. The following diagram illustrates the primary data domains and their relationships:

```mermaid
graph LR
    subgraph "Market Data"
        direction TB
        stockMarket["Stock Market Data"]
        indexMarket["Market Indices"]
        conceptMarket["Concept Markets"]
        etfMarket["ETF Markets"]
        capitalFlow["Capital Flow"]
    end
    
    subgraph "Information Data"
        direction TB
        stockInfo["Stock Information"]
        stockCode["Stock Codes"]
        stockConcept["Stock Concepts"]
        indexInfo["Index Information"]
        calendarInfo["Trading Calendar"]
    end
    
    subgraph "Financial Data"
        direction TB
        coreFinance["Core Financial Metrics"]
        dividend["Dividend Data"]
    end
    
    subgraph "Sentiment Data"
        direction TB
        northFlow["North Flow"]
        stockLifting["Stock Lifting"]
        securitiesMargin["Securities Margin"]
        hotRanking["Hot Rankings"]
        mineClearance["Risk Assessment"]
    end
    
    stockMarket --> stockCode
    indexMarket --> indexInfo
    conceptMarket --> stockConcept
    capitalFlow --> stockCode
    
    stockInfo --> stockCode
    stockInfo --> stockConcept
    stockInfo --> calendarInfo
    
    coreFinance --> stockCode
    dividend --> stockCode
    
    northFlow --> calendarInfo
    hotRanking --> stockConcept
```

Sources: [README.md:132-188](), [README.md:189-204](), [README.md:205-211](), [README.md:212-228]()

## Package Organization

AData follows a hierarchical structure that organizes functionality by financial instrument type and data category. The table below summarizes the primary modules and their purposes:

| Module | Sub-module | Description |
|--------|------------|-------------|
| stock | info | Stock information, codes, concepts, trading calendar |
| stock | market | Historical and real-time market data, indices, capital flow |
| stock | finance | Financial data, core metrics, dividend information |
| fund | info | Fund and ETF information |
| fund | market | ETF market data |
| bond | info | Bond information, convertible bond codes |
| bond | market | Bond market data |
| sentiment | north | North flow data (Hong Kong-Mainland China stock connect) |
| sentiment | hot | Hot ranking lists, popularity metrics |
| sentiment | mine | Risk assessment data |
| common | utils | Proxy configuration, HTTP requests, error handling |

Sources: [README.md:132-228]()

## Data Acquisition Architecture

AData implements a multi-layered data acquisition architecture that abstracts away the complexities of different data sources while providing a consistent interface for developers.

```mermaid
flowchart TD
    client["Client Code"] --> API["adata Public API"]
    API --> Facade["Data Access Facades"]
    
    subgraph "Data Source Adapters"
        direction LR
        THS["THS Adapter"]
        East["Eastmoney Adapter"]
        Baidu["Baidu Adapter"]
        Sina["Sina Adapter"]
        QQ["Tencent Adapter"]
    end
    
    Facade --> THS
    Facade --> East
    Facade --> Baidu
    Facade --> Sina
    Facade --> QQ
    
    subgraph "Shared Components"
        Proxy["Proxy Configuration"]
        Headers["HTTP Headers"]
        Cookies["Cookie Management"]
        ErrorHandling["Error Handling"]
        TypeConversion["Data Type Conversion"]
    end
    
    THS --> Headers
    East --> Headers
    Baidu --> Headers
    Sina --> Headers
    QQ --> Headers
    
    THS --> Cookies
    East --> Cookies
    
    Proxy -.-> THS
    Proxy -.-> East
    Proxy -.-> Baidu
    Proxy -.-> Sina
    Proxy -.-> QQ
    
    ErrorHandling -.-> THS
    ErrorHandling -.-> East
    ErrorHandling -.-> Baidu
    ErrorHandling -.-> Sina
    ErrorHandling -.-> QQ
    
    THS --> API_THS["THS API"]
    East --> API_East["Eastmoney API"]
    Baidu --> API_Baidu["Baidu API"]
    Sina --> API_Sina["Sina API"]
    QQ --> API_QQ["Tencent API"]
    
    subgraph "Data Processing"
        DataCleaning["Data Cleaning"]
        DataFrameConstruction["DataFrame Construction"]
        DateHandling["Date Handling"]
        UnitConversion["Unit Conversion"]
    end
    
    THS --> DataCleaning
    East --> DataCleaning
    Baidu --> DataCleaning
    Sina --> DataCleaning
    QQ --> DataCleaning
    
    DataCleaning --> DataFrameConstruction
    DataFrameConstruction --> DateHandling
    DateHandling --> UnitConversion
    UnitConversion --> Facade
```

Sources: [README.md:105-112](), [adata/__init__.py:23-33]()

## Template Method Pattern Implementation

AData uses the Template Method design pattern to standardize data retrieval while allowing source-specific implementations. This allows the system to maintain consistent interfaces while adapting to the peculiarities of different data sources.

```mermaid
classDiagram
    class BaseTemplate {
        <<abstract>>
        +standard_columns
        +get_data()
    }
    
    class StockMarketTemplate {
        <<abstract>>
        +_MARKET_COLUMNS
        +get_market()
        +get_market_min()
        +list_market_current()
    }
    
    class IndexMarketTemplate {
        <<abstract>>
        +_MARKET_INDEX_COLUMNS
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }
    
    class ConceptTemplate {
        <<abstract>>
        +_CONCEPT_COLUMNS
        +all_concept_code()
        +concept_constituent()
        +get_concept()
    }
    
    class StockMarketEast {
        +get_market()
        +get_market_min()
    }
    
    class StockMarketBaidu {
        +get_market()
        +get_market_min()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketQQ {
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarket {
        -east_market
        -baidu_market
        -qq_market
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    BaseTemplate <|-- StockMarketTemplate
    BaseTemplate <|-- IndexMarketTemplate
    BaseTemplate <|-- ConceptTemplate
    
    StockMarketTemplate <|-- StockMarketEast
    StockMarketTemplate <|-- StockMarketBaidu
    StockMarketTemplate <|-- StockMarketQQ
    
    StockMarket o-- StockMarketEast
    StockMarket o-- StockMarketBaidu
    StockMarket o-- StockMarketQQ
```

Sources: [README.md:77-112]()

## Multi-Source Fallback Mechanism

One of AData's key features is its ability to retrieve data from multiple sources and automatically fall back to alternative sources if the primary source fails. This ensures high availability and reliability of data.

```mermaid
sequenceDiagram
    participant Client
    participant Facade as "Data Facade"
    participant Primary as "Primary Source"
    participant Secondary as "Secondary Source"
    participant Tertiary as "Tertiary Source"
    
    Client ->> Facade: Request Data
    Facade ->> Primary: Try Primary Source
    
    alt Primary Source Success
        Primary -->> Facade: Return Data
        Facade -->> Client: Process and Return Data
    else Primary Source Failure
        Primary --x Facade: Error
        Facade ->> Secondary: Try Secondary Source
        
        alt Secondary Source Success
            Secondary -->> Facade: Return Data
            Facade -->> Client: Process and Return Data
        else Secondary Source Failure
            Secondary --x Facade: Error
            Facade ->> Tertiary: Try Tertiary Source
            
            alt Tertiary Source Success
                Tertiary -->> Facade: Return Data
                Facade -->> Client: Process and Return Data
            else All Sources Failed
                Tertiary --x Facade: Error
                Facade -->> Client: Return Error
            end
        end
    end
```

Sources: [README.md:16-18]()

## API Usage Examples

### Setting up Proxy

AData provides proxy configuration to handle request limitations:

```python
import adata

# Configure proxy with specific IP
adata.proxy(is_proxy=True, ip='60.167.21.27:1133')

# Or use a proxy service URL
adata.proxy(is_proxy=True, proxy_url='http://your-proxy-service.com/get')
```

Sources: [adata/__init__.py:23-33](), [README.md:107-124]()

### Basic Stock Data Retrieval

```python
import adata

# Get all stock codes
stock_codes = adata.stock.info.all_code()

# Get market data for a specific stock
market_data = adata.stock.market.get_market(
    stock_code='000001',
    k_type=1,  # Daily K-line
    start_date='2021-01-01'
)
```

Sources: [README.md:46-99]()

## Version Information

The current version of AData is 2.9.1. The project follows semantic versioning with the following components:

- Major Version: Significant changes with potential breaking changes
- Minor Version: New features without breaking existing functionality
- Patch Version: Bug fixes and minor improvements

Sources: [adata/__version__.py:3-20](), [HISTORY.md:12-26]()

## Dependencies

AData has the following dependencies:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| requests | 2.16.0 | HTTP requests to data sources |
| pandas | 0.22.0 | Data manipulation and DataFrame construction |
| beautifulsoup4 | 4.0.2 | HTML parsing for web scraping |
| py_mini_racer | 0.6.0 | JavaScript execution for certain data sources |

The package supports Python versions 3.6 through 3.12.

Sources: [setup.py:20-25](), [requirements.txt:1-5]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [adata/__version__.py](adata/__version__.py)
- [docs/twine.md](docs/twine.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/utils/csv_utils.py](tests/utils/csv_utils.py)

</details>



This document provides instructions for installing and configuring the `adata` package, a Python library for accessing and analyzing A-share market data. For information about the general overview and purpose of the package, see [Overview](#1).

## Requirements

Before installing `adata`, ensure your environment meets the following requirements:

- Python 3.6 or higher (compatible up to Python 3.12)
- Required dependencies:
  - requests (>=2.16.0)
  - pandas (>=0.22.0)
  - beautifulsoup4 (>=4.0.2)
  - py_mini_racer (>=0.6.0)
  - mini-racer (>=0.12.0)

## Installation Methods

There are several ways to install the `adata` package:

### Standard Installation

```bash
# First-time installation
pip install adata

# Upgrading to the latest version
pip install -U adata
```

### Installation with Mirror Sources

If you're experiencing slow download speeds or connection issues with the official PyPI repository, you can use alternative mirror sources:

```bash
# Using Aliyun mirror (recommended for users in China)
pip install adata -i http://mirrors.aliyun.com/pypi/simple/

# Upgrading with Aliyun mirror
pip install -U adata -i http://mirrors.aliyun.com/pypi/simple/
```

### Available Mirror Sources

| Mirror Source      | URL                                      | Notes                     |
|--------------------|------------------------------------------|---------------------------|
| Aliyun (推荐)      | http://mirrors.aliyun.com/pypi/simple/   | Fast in mainland China    |
| Tsinghua University| https://pypi.tuna.tsinghua.edu.cn/simple | Academic network in China |
| Official PyPI      | https://pypi.org/simple                  | Global official source    |

Sources: [README.md:26-44]()

## Installation Process

```mermaid
flowchart TD
    A["Check Python Version<br>(3.6 or higher)"] --> B["Install adata Package<br>pip install adata"]
    B --> C["Install Dependencies<br>(automatically installed)"]
    C --> D["Verify Installation<br>import adata"]
    D --> E["Configuration<br>(if needed)"]
    
    subgraph "Dependencies"
        dep1["requests>=2.16.0"]
        dep2["pandas>=0.22.0"]
        dep3["beautifulsoup4>=4.0.2"]
        dep4["py_mini_racer>=0.6.0"]
        dep5["mini-racer>=0.12.0"]
    end
    
    C -.-> dep1
    C -.-> dep2
    C -.-> dep3
    C -.-> dep4
    C -.-> dep5
```

Sources: [requirements.txt:1-5](), [setup.py:20-25]()

## Configuration

### Proxy Configuration

If you're experiencing connection issues or rate limiting when accessing data sources, you can configure `adata` to use a proxy:

```python
import adata

# Setup proxy with a specific IP and port
adata.proxy(is_proxy=True, ip='123.45.67.89:1234')

# Or use a proxy URL service
adata.proxy(is_proxy=True, proxy_url='https://your-proxy-service.com/get-proxy')

# Disable proxy
adata.proxy(is_proxy=False)
```

Notes:
- The proxy setting is global and applies to all subsequent requests
- You can specify either `ip` or `proxy_url` parameter, but not both
- For efficient usage, consider implementing your own proxy pool as each request obtains a new proxy when using `proxy_url`

Sources: [README.md:108-124]()

```mermaid
flowchart TD
    A["Client Code"] --> B["adata API"]
    B --> C["Data Source Adapters"]
    
    subgraph "Proxy Configuration"
        D["adata.proxy() Function"]
        E["No Proxy<br>is_proxy=False"]
        F["Static Proxy<br>ip parameter"]
        G["Dynamic Proxy<br>proxy_url parameter"]
    end
    
    C --> H["Data Source APIs<br>(Eastmoney, THS, etc.)"]
    D --> E
    D --> F
    D --> G
    
    F -.-> C
    G -.-> C
```

Sources: [README.md:108-124]()

## Package Structure

```mermaid
classDiagram
    class adata {
        +stock
        +fund
        +bond
        +sentiment
        +proxy()
    }
    
    class stock {
        +info
        +market
        +finance
    }
    
    class fund {
        +info
        +market
    }
    
    class bond {
        +info
        +market
    }
    
    class sentiment {
        +north
        +hot
        +mine
    }
    
    adata --> stock
    adata --> fund
    adata --> bond
    adata --> sentiment
```

Sources: [README.md:132-187]()

## Verification

After installation, you can verify that the package is working correctly by running a simple test:

```python
import adata

# Check the installed version
print(f"Installed adata version: {adata.__version__}")

# Test basic functionality - get all stock codes
try:
    stock_codes = adata.stock.info.all_code()
    print(f"Successfully retrieved {len(stock_codes)} stock codes.")
    print(stock_codes.head())
except Exception as e:
    print(f"Error testing adata: {e}")
```

Expected output:
```
Installed adata version: 2.9.1
Successfully retrieved 5493 stock codes.
  stock_code short_name exchange
0     001324      N长青科       SZ
1     301361      众智科技       SZ
2     300514       友讯达       SZ
3     ...          ...      ...
4     ...          ...      ...
```

Sources: [README.md:48-72](), [adata/__version__.py:3]()

## Troubleshooting

### Common Installation Issues

1. **Dependency Conflicts**:
   - Issue: Conflicts with existing package versions
   - Solution: Create a virtual environment before installation
   ```bash
   python -m venv adata_env
   source adata_env/bin/activate  # On Windows: adata_env\Scripts\activate
   pip install adata
   ```

2. **Slow Installation or Timeouts**:
   - Issue: Network connectivity problems with PyPI
   - Solution: Use a mirror source as described in the Installation section

3. **py_mini_racer or mini-racer Installation Failures**:
   - Issue: These packages require compilation and may fail on some systems
   - Solution: Ensure you have the necessary build tools installed for your platform

   For Windows:
   ```bash
   pip install --upgrade setuptools wheel
   ```

   For Linux:
   ```bash
   sudo apt-get install build-essential
   ```

4. **Connection Issues When Accessing Data**:
   - Issue: Inability to connect to data sources
   - Solution: Configure a proxy as described in the Configuration section

Sources: [README.md:26-44](), [requirements.txt:1-5]()

## Next Steps

After successful installation and setup, you can explore the various functionalities of the `adata` package. For a comprehensive introduction to the key concepts and terminology used in the package, refer to [Key Concepts and Terminology](#1.2).

---

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [adata/__version__.py](adata/__version__.py)
- [adata/fund/market/etf_market.py](adata/fund/market/etf_market.py)
- [adata/sentiment/north_flow.py](adata/sentiment/north_flow.py)
- [adata/sentiment/securities_margin.py](adata/sentiment/securities_margin.py)
- [adata/sentiment/stock_lifting.py](adata/sentiment/stock_lifting.py)
- [adata/stock/info/stock_code.py](adata/stock/info/stock_code.py)
- [pylintrc](pylintrc)
- [tests/other/core_test.py](tests/other/core_test.py)
- [tests/utils/csv_utils.py](tests/utils/csv_utils.py)

</details>



This document provides a comprehensive overview of the key concepts and terminology used throughout the adata package. It serves as a foundation for understanding the structure, design patterns, and data organization within the system. For specific API usage details, refer to the corresponding documentation in the appropriate sections of the wiki.

## Core Architecture

The adata package is built around several key architectural concepts that provide structure and organization to the data retrieval and processing systems.

### Package Organization

adata is organized into several modules, each focused on a specific type of financial data:

```mermaid
graph TD
    subgraph "adata Core Structure"
        direction LR
        adata["adata Package"]
        config["Configuration"]
        version["Version Management"]
        
        stock["Stock Module"]
        fund["Fund Module"]
        bond["Bond Module"]
        sentiment["Sentiment Module"]
        
        common["Common Utilities"]
        
        adata --> config
        adata --> version
        adata --> stock
        adata --> fund
        adata --> bond
        adata --> sentiment
        adata --> common
        
        subgraph "Stock Module Components"
            stockInfo["Stock Information"]
            stockMarket["Market Data"]
            stockFinance["Financial Data"]
        end
        
        stock --> stockInfo
        stock --> stockMarket
        stock --> stockFinance
        
        subgraph "Sentiment Module Components"
            northFlow["North Flow"]
            hotRanking["Hot Rankings"]
            riskAssessment["Risk Assessment"]
            marginData["Securities Margin"]
            stockLifting["Stock Lifting"]
        end
        
        sentiment --> northFlow
        sentiment --> hotRanking
        sentiment --> riskAssessment
        sentiment --> marginData
        sentiment --> stockLifting
    end
```

Sources: [adata/__version__.py](), [README.md:12-131]()

### Data Domains

The system organizes financial data into several distinct domains:

1. **Market Data**: Dynamic, time-series data about prices and trading volumes
2. **Information Data**: Static or semi-static reference data about financial instruments
3. **Financial Data**: Financial performance metrics and related information
4. **Sentiment Data**: Indicators of market sentiment and investment trends

```mermaid
graph LR
    subgraph "Data Organization"
        direction TB
        
        subgraph "Market Data"
            direction TB
            stockPrice["Stock Prices"]
            indexData["Index Values"]
            conceptPrice["Concept Market Prices"]
            etfPrice["ETF Prices"]
            flowData["Capital Flow Data"]
        end
        
        subgraph "Information Data"
            direction TB
            stockRef["Stock Reference Data"]
            codeLists["Stock Code Lists"]
            conceptDef["Concept Definitions"]
            indexComp["Index Compositions"]
            tradeCal["Trading Calendar"]
        end
        
        subgraph "Financial Data"
            direction TB
            coreMetrics["Core Financial Metrics"]
            dividendInfo["Dividend Information"]
            shareData["Share Structure Data"]
        end
        
        subgraph "Sentiment Data"
            direction TB
            northBound["North Flow Data"]
            hotRank["Hot Rankings"]
            riskData["Risk Assessment"]
            marginInfo["Securities Margin"]
            unlockData["Stock Lifting/Unlocking"]
        end
    end
```

Sources: [README.md:134-180](), [adata/sentiment/north_flow.py:30-45](), [adata/sentiment/stock_lifting.py:23-24](), [adata/sentiment/securities_margin.py:24-25]()

## Data Source Integration

The system integrates data from multiple financial data providers, implementing a fallback mechanism to ensure data availability and reliability.

### Data Sources

adata integrates with several major Chinese financial data providers:

| Data Source | Chinese Name | Key Areas | Website |
|-------------|--------------|-----------|---------|
| Eastmoney | 东方财富 | Market data, financial reports, concept data | data.eastmoney.com |
| THS (Tonghuashun) | 同花顺 | Market data, concept definitions, industry classification | data.10jqka.com.cn |
| Baidu Finance | 百度股市通 | Stock information, market data | gushitong.baidu.com |
| Sina Finance | 新浪财经 | Real-time quotes | finance.sina.com.cn |
| Tencent Finance | 腾讯理财 | Market data | stockapp.finance.qq.com |

Sources: [README.md:230-239]()

### Multi-Source Data Retrieval Pattern

The system implements a multi-source fallback mechanism to ensure reliability:

```mermaid
flowchart TD
    client["Client Code"]
    facade["Data Facade"]
    primary["Primary Data Source"]
    secondary["Secondary Data Source"]
    tertiary["Tertiary Data Source"]
    
    client --> facade
    facade --> primary
    facade --> secondary
    facade --> tertiary
    
    primary --"Success"--> result["Return Data"]
    primary --"Failure"--> secondary
    secondary --"Success"--> result
    secondary --"Failure"--> tertiary
    tertiary --"Success"--> result
    tertiary --"Failure"--> error["Return Error/Empty DataFrame"]
```

Sources: [adata/stock/market/etf_market.py:11-53]()

## Template Method Pattern

adata uses the Template Method design pattern extensively to define abstract interfaces for data access while allowing specific implementations to vary by data source.

```mermaid
classDiagram
    class BaseTemplate {
        <<abstract>>
        +standard_columns
        +get_data()
    }
    
    class DataSourceAdapter {
        <<abstract>>
        +source_specific_columns
        +get_specific_data()
    }
    
    class ConcreteSourceA {
        +get_specific_data()
        -parse_response()
    }
    
    class ConcreteSourceB {
        +get_specific_data()
        -parse_response()
    }
    
    class FacadeClass {
        -sourceA
        -sourceB
        +get_unified_data()
    }
    
    BaseTemplate <|-- DataSourceAdapter
    DataSourceAdapter <|-- ConcreteSourceA
    DataSourceAdapter <|-- ConcreteSourceB
    FacadeClass o-- ConcreteSourceA
    FacadeClass o-- ConcreteSourceB
```

This pattern is particularly evident in market data classes like `StockMarket` which integrate multiple data sources through a unified interface.

Sources: [adata/fund/market/etf_market.py:11-53]()

## Key Data Types

### Stock Data

Stock data is organized into three major categories:

1. **Stock Information**: Static or reference data
2. **Market Data**: Price and volume time-series data
3. **Financial Data**: Financial performance metrics

#### Stock Codes

Stock codes follow a standard format in the Chinese markets:

| Exchange | Code Format | Exchange Abbreviation | Example |
|----------|-------------|------------------------|---------|
| Shanghai Stock Exchange | 6-digit, starts with 6 | SH | 600000 |
| Shenzhen Stock Exchange | 6-digit, starts with 0 or 3 | SZ | 000001, 300059 |
| Beijing Stock Exchange | 6-digit | BJ | 430047 |

The system standardizes stock codes using the following representation:

```
{stock_code: '000001', short_name: '平安银行', exchange: 'SZ', list_date: '1991-04-03'}
```

Sources: [adata/stock/info/stock_code.py:30-175]()

#### Concepts

Stock concepts are groupings of stocks based on industry, technology, or theme. They are similar to indices but are defined by data providers rather than official exchanges.

Two major concept providers in the system:
- THS (Tonghuashun/同花顺) concepts
- Eastmoney (东方财富) concepts

Concepts have a consistent structure:
```
{concept_code: 'BK0739', concept_name: '人工智能', stock_count: 155}
```

Sources: [README.md:141-150]()

### Fund and ETF Data

ETF (Exchange Traded Fund) data includes:

1. **Basic Information**: Code, name, tracking index
2. **Market Data**: Price and volume time series

ETF codes generally follow the stock code format but are categorized separately.

Sources: [adata/fund/market/etf_market.py:11-53]()

### Bond Data

The system primarily supports convertible bonds (可转债), which are bonds that can be converted into equity.

Bond data includes:
1. **Bond Codes**: Identifier information
2. **Market Data**: Price and trading information

Sources: [README.md:205-211]()

### Sentiment Data

Sentiment data provides insights into market psychology and institutional activity:

#### North Flow

North Flow (北向资金) refers to capital flowing from Hong Kong into mainland China's A-share markets through the Stock Connect programs:
- **Shanghai-Hong Kong Stock Connect** (沪港通)
- **Shenzhen-Hong Kong Stock Connect** (深港通)

This data is tracked at both daily and minute-level granularity and is considered an important sentiment indicator.

```mermaid
graph TD
    subgraph "North Flow Components"
        direction LR
        hgt["Shanghai-Hong Kong Stock Connect (HGT)"]
        sgt["Shenzhen-Hong Kong Stock Connect (SGT)"]
        tgt["Total North Flow (TGT)"]
        
        hgt --> tgt
        sgt --> tgt
    end
    
    subgraph "Flow Metrics"
        direction TB
        netBuy["Net Buy Amount"]
        totalBuy["Total Buy Amount"]
        totalSell["Total Sell Amount"]
    end
    
    hgt --- netBuy
    hgt --- totalBuy
    hgt --- totalSell
    
    sgt --- netBuy
    sgt --- totalBuy
    sgt --- totalSell
```

Sources: [adata/sentiment/north_flow.py:30-225]()

#### Stock Lifting

Stock Lifting (解禁) refers to the end of lock-up periods for previously restricted shares. Large unlocking events can significantly impact stock prices through increased selling pressure.

The data structure includes:
```
{stock_code, short_name, lift_date, volume, amount, ratio, price}
```

Where:
- `volume`: Number of shares being unlocked
- `ratio`: Percentage of total shares
- `amount`: Market value of unlocked shares

Sources: [adata/sentiment/stock_lifting.py:23-99]()

#### Securities Margin

Securities Margin (融资融券) data tracks margin trading activity:
- `rzye`: Financing balance (融资余额)
- `rqye`: Securities lending balance (融券余额)
- `rzrqye`: Total margin balance (融资融券余额)
- `rzrqyecz`: Net margin balance difference (融资融券余额差值)

Sources: [adata/sentiment/securities_margin.py:24-94]()

## Common Functions and Patterns

### Standard Column Naming

Data returned by adata follows consistent column naming conventions:

| Data Type | Standard Columns |
|-----------|------------------|
| Stock Codes | `stock_code`, `short_name`, `exchange`, `list_date` |
| Stock Market Data | `trade_time`, `open`, `close`, `high`, `low`, `volume`, `amount`, `stock_code`, `trade_date` |
| North Flow | `trade_date`, `net_hgt`, `buy_hgt`, `sell_hgt`, `net_sgt`, `buy_sgt`, `sell_sgt`, `net_tgt`, `buy_tgt`, `sell_tgt` |
| Stock Lifting | `stock_code`, `short_name`, `lift_date`, `volume`, `amount`, `ratio`, `price` |
| Securities Margin | `trade_date`, `rzye`, `rqye`, `rzrqye`, `rzrqyecz` |

Sources: [adata/stock/info/stock_code.py:34](), [adata/sentiment/north_flow.py:30-43](), [adata/sentiment/stock_lifting.py:24](), [adata/sentiment/securities_margin.py:25]()

### Proxy Configuration

To handle API request limitations, adata provides proxy configuration:

```python
import adata

# Set proxy with a specific IP
adata.proxy(is_proxy=True, ip='60.167.21.27:1133')

# Alternative method using proxy_url to get IPs from a proxy pool
adata.proxy(is_proxy=True, proxy_url='http://your-proxy-pool-url')
```

Sources: [README.md:107-124]()

### Error Handling

The system incorporates robust error handling patterns:

1. **Empty DataFrame Returns**: When data retrieval fails, methods typically return empty pandas DataFrames with appropriate column structures instead of raising exceptions
2. **Fallback Mechanisms**: When the primary data source fails, the system automatically tries alternative sources
3. **Proxy Management**: Support for rotating proxies to avoid IP blocking

Sources: [adata/sentiment/north_flow.py:154-158]()

## Version Management

The package follows semantic versioning with major, minor, and patch components:

```
VERSION = (2, 9, 1)
```

Where:
- First digit: Major version (significant changes)
- Second digit: Minor version (new features)
- Third digit: Patch version (bug fixes)

Sources: [adata/__version__.py:3-24](), [HISTORY.md:12-75]()

## Specialized Terminology

### Chinese Market Terms

| Term | Chinese | Description |
|------|---------|-------------|
| A Shares | A股 | RMB-denominated shares of mainland China companies |
| North Flow | 北向资金 | Capital flow from Hong Kong to mainland China markets |
| Stock Lifting | 股票解禁 | End of lock-up period for restricted shares |
| Securities Margin | 融资融券 | Margin trading and securities lending |
| Concept | 概念板块 | Thematic or industry grouping of stocks |
| Shanghai-Hong Kong Stock Connect | 沪港通 | Trading link between Shanghai and Hong Kong exchanges |
| Shenzhen-Hong Kong Stock Connect | 深港通 | Trading link between Shenzhen and Hong Kong exchanges |

Sources: [README.md:142-150](), [adata/sentiment/north_flow.py:1-14](), [adata/sentiment/stock_lifting.py:1-12](), [adata/sentiment/securities_margin.py:1-15]()

---

# Page: Stock Data

# Stock Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/__init__.py](adata/stock/__init__.py)
- [adata/stock/finance/__init__.py](adata/stock/finance/__init__.py)
- [adata/stock/finance/balance.py](adata/stock/finance/balance.py)
- [adata/stock/finance/cash_flow.py](adata/stock/finance/cash_flow.py)
- [adata/stock/finance/profit.py](adata/stock/finance/profit.py)
- [adata/stock/market/__init__.py](adata/stock/market/__init__.py)
- [adata/stock/market/concept_capital_flow/__init__.py](adata/stock/market/concept_capital_flow/__init__.py)
- [tests/adata_test/stock/finance_test.py](tests/adata_test/stock/finance_test.py)
- [tests/adata_test/stock/makert_test.py](tests/adata_test/stock/makert_test.py)

</details>



The Stock Data module is a core component of the `adata` package, providing comprehensive access to Chinese stock market data, stock information, and financial metrics. This module serves as a unified interface to retrieve various types of stock-related data from multiple external sources, including Eastmoney, Tonghuashun (THS), Baidu Finance, Sina Finance, and Tencent Finance.

For information about Fund and ETF data, see [Fund and ETF Data](#3). For sentiment analysis features, see [Sentiment Analysis](#5).

## Module Structure

The Stock Data module is organized into four main components that handle different aspects of stock-related data:

```mermaid
classDiagram
    class Stock {
        +info
        +index
        +market
        +finance
    }
    
    class Market {
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
        +get_market_index()
        +get_concept()
        +get_capital_flow()
        +get_dividend()
    }
    
    class Info {
        +get_stock_list()
        +get_stock_code()
        +get_concept_list()
        +get_trading_calendar()
    }
    
    class Finance {
        +get_core_index()
        +get_balance_sheet()
        +get_income_statement()
        +get_cash_flow()
    }
    
    class Index {
        +get_index_list()
        +get_index_component()
    }
    
    Stock o-- Market
    Stock o-- Info
    Stock o-- Finance
    Stock o-- Index
```

**Components Overview:**

1. **Market**: Provides access to real-time and historical stock price data, index data, and capital flow information
2. **Info**: Offers metadata about stocks, including stock codes, concept classifications, and trading calendar information
3. **Finance**: Retrieves financial statements and core financial metrics for stocks
4. **Index**: Handles market index information and component stocks

Sources: [adata/stock/__init__.py:8-23](), [adata/stock/market/__init__.py:8-22]()

## Market Data

The Market component is the largest part of the Stock Data module, handling various types of market-related data through a facade pattern that combines several specialized classes:

```mermaid
classDiagram
    class Market {
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarket {
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketIndex {
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }
    
    class StockMarketConcept {
        +get_concept()
        +all_concept_code()
        +concept_constituent()
    }
    
    class StockCapitalFlow {
        +get_capital_flow()
    }
    
    class ConceptCapitalFlow {
        +get_concept_capital_flow()
    }
    
    class StockDividend {
        +get_dividend()
    }
    
    Market --|> StockMarket
    Market --|> StockMarketIndex
    Market --|> StockMarketConcept
    Market --|> StockCapitalFlow
    Market --|> ConceptCapitalFlow
    Market --|> StockDividend
```

Sources: [adata/stock/market/__init__.py:8-22](), [adata/stock/market/concept_capital_flow/__init__.py:8]()

### Market Data Capabilities

The Market component provides the following key capabilities:

| Function | Description | Parameters | Data Source |
|----------|-------------|------------|------------|
| `get_market()` | Retrieves historical K-line data for stocks | stock_code, start_date, k_type | Multiple sources |
| `get_market_min()` | Gets minute-level stock data | stock_code | Multiple sources |
| `list_market_current()` | Returns real-time quotes for a list of stocks | code_list | Multiple sources |
| `get_market_five()` | Obtains five-level market depth data | stock_code | Multiple sources |
| `get_market_bar()` | Retrieves time-bar data | stock_code | Multiple sources |
| `get_market_index()` | Gets historical data for market indices | index_code, start_date, k_type | Multiple sources |
| `get_concept()` | Retrieves concept market data | concept_code, start_date | Multiple sources |
| `get_capital_flow()` | Gets capital flow data for stocks | stock_code | Multiple sources |
| `get_dividend()` | Retrieves dividend history | stock_code | Multiple sources |

Sources: [tests/adata_test/stock/makert_test.py:28-74]()

## Data Retrieval Pattern

The Stock Data module uses a multi-source fallback mechanism to ensure reliable data access, following a template method pattern for consistent data handling:

```mermaid
sequenceDiagram
    participant Client
    participant StockModule as "Stock Module"
    participant MarketFacade as "Market Facade"
    participant PrimarySource as "Primary Data Source"
    participant SecondarySource as "Secondary Data Source"
    
    Client->>StockModule: Request stock data
    StockModule->>MarketFacade: Forward request
    MarketFacade->>PrimarySource: Try primary source
    
    alt Primary source successful
        PrimarySource-->>MarketFacade: Return data
    else Primary source fails
        PrimarySource-->>MarketFacade: Error
        MarketFacade->>SecondarySource: Try secondary source
        SecondarySource-->>MarketFacade: Return data
    end
    
    MarketFacade-->>StockModule: Standardized data
    StockModule-->>Client: Return DataFrame
```

The implementation follows a clean architecture where:

1. Each data source has its own adapter implementation
2. The facade classes unify the interfaces
3. Data is standardized into consistent pandas DataFrames
4. Error handling and fallback logic is built into the system

Sources: [adata/stock/market/stock_market.py](), [tests/adata_test/stock/makert_test.py:28-74]()

## Financial Data

The Finance component provides access to core financial metrics and statements:

```mermaid
classDiagram
    class Finance {
        +get_core_index()
    }
    
    class Core {
        +get_core_index()
    }
    
    Finance --|> Core
```

The Finance component is structured to potentially include:
- Balance sheet data (from `balance.py`)
- Income statement data (from `profit.py`)
- Cash flow data (from `cash_flow.py`)

Currently, the main implemented functionality is `get_core_index()` which retrieves key financial metrics for a given stock.

Sources: [adata/stock/finance/__init__.py:8-18](), [adata/stock/finance/balance.py](), [adata/stock/finance/profit.py](), [adata/stock/finance/cash_flow.py](), [tests/adata_test/stock/finance_test.py:29-33]()

## Usage Examples

Here are some examples of how to use the Stock Data module:

### Getting Historical Stock Data

```python
import adata

# Get daily K-line data
daily_data = adata.stock.market.get_market(
    stock_code='000001',  # Ping An Bank
    start_date='2021-01-01',
    k_type=1  # 1=daily, 2=weekly, 3=monthly
)

# Get minute-level data
minute_data = adata.stock.market.get_market_min(stock_code='000001')

# Get real-time quotes for multiple stocks
current_quotes = adata.stock.market.list_market_current(
    code_list=['000001', '600001', '000795', '872925']
)
```

### Retrieving Financial Data

```python
import adata

# Get core financial metrics
financial_data = adata.stock.finance.get_core_index(stock_code='300059')
```

Sources: [tests/adata_test/stock/makert_test.py:28-74](), [tests/adata_test/stock/finance_test.py:29-33]()

## Integration with External Data Sources

The Stock Data module integrates with multiple external data sources to provide comprehensive and reliable data access:

```mermaid
flowchart LR
    Client["Client Code"] --> StockModule["Stock Module"]
    
    subgraph "Stock Data Components"
        StockModule --> Market["Market Component"]
        StockModule --> Info["Info Component"]
        StockModule --> Finance["Finance Component"]
        StockModule --> Index["Index Component"]
    end
    
    Market --> DataSources["Data Sources"]
    Info --> DataSources
    Finance --> DataSources
    Index --> DataSources
    
    subgraph "Data Sources"
        DataSources --> Eastmoney["Eastmoney"]
        DataSources --> THS["Tonghuashun (THS)"]
        DataSources --> Baidu["Baidu Finance"]
        DataSources --> Sina["Sina Finance"]
        DataSources --> Tencent["Tencent Finance"]
    end
```

Each data source provides different strengths in terms of:
- Data completeness
- Update frequency
- Historical depth
- Accuracy

The module's multi-source design allows it to leverage the strengths of each source while mitigating their individual limitations.

Sources: [adata/stock/__init__.py:8-23](), [adata/stock/market/__init__.py:8-22]()

---

# Page: Market Data

# Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/info/concept/__init__.py](adata/stock/info/concept/__init__.py)
- [adata/stock/market/concepth_market/__init__.py](adata/stock/market/concepth_market/__init__.py)
- [adata/stock/market/concepth_market/concept_market_east.py](adata/stock/market/concepth_market/concept_market_east.py)
- [adata/stock/market/concepth_market/concept_market_template.py](adata/stock/market/concepth_market/concept_market_template.py)
- [adata/stock/market/concepth_market/concept_market_ths.py](adata/stock/market/concepth_market/concept_market_ths.py)
- [adata/stock/market/index_market/market_index.py](adata/stock/market/index_market/market_index.py)
- [adata/stock/market/index_market/market_index_east.py](adata/stock/market/index_market/market_index_east.py)
- [adata/stock/market/index_market/market_index_template.py](adata/stock/market/index_market/market_index_template.py)
- [adata/stock/market/index_market/market_index_ths.py](adata/stock/market/index_market/market_index_ths.py)
- [adata/stock/market/stock_market/stock_market.py](adata/stock/market/stock_market/stock_market.py)
- [adata/stock/market/stock_market/stock_market_baidu.py](adata/stock/market/stock_market/stock_market_baidu.py)
- [adata/stock/market/stock_market/stock_market_east.py](adata/stock/market/stock_market/stock_market_east.py)
- [adata/stock/market/stock_market/stock_market_qq.py](adata/stock/market/stock_market/stock_market_qq.py)

</details>



This document provides a comprehensive explanation of the market data functionality within the adata package. Market data refers to real-time and historical price information for stocks, indices, and concept markets. This module allows users to retrieve various types of market data from multiple Chinese financial data sources with built-in fallback mechanisms for reliability.

For information about stock metadata and static information, see [Stock Information](#2.2). For financial metrics and fundamental data, see [Financial Data](#2.3).

## Overview

The Market Data module provides access to three main types of market data:

1. **Individual Stock Market Data**: Historical, intraday, and real-time price data for individual stocks
2. **Market Indices**: Data for major market indices like Shanghai Composite Index (000001)
3. **Concept Markets**: Data for theme-based stock groupings in Chinese markets

Each type supports various data views including:
- Historical K-line data (daily, weekly, monthly)
- Intraday minute-level data
- Current market data
- Five-level market depth
- Transaction details

```mermaid
graph TD
    Client(["Client Code"])
    
    subgraph "Market Data Facades"
        SM["StockMarket"]
        SMI["StockMarketIndex"]
        SMC["StockMarketConcept"]
    end
    
    subgraph "Individual Stocks"
        SME["StockMarketEast"]
        SMB["StockMarketBaiDu"]
        SMQ["StockMarketQQ"]
        SMS["StockMarketSina"]
    end
    
    subgraph "Market Indices"
        SMIE["StockMarketIndexEast"]
        SMIT["StockMarketIndexThs"]
        SMIB["StockMarketIndexBaidu"]
    end
    
    subgraph "Concept Markets"
        CME["ConceptMarketEase"]
        CMT["ConceptMarketThs"]
    end
    
    Client --> SM
    Client --> SMI
    Client --> SMC
    
    SM --> SME
    SM --> SMB
    SM --> SMQ
    SM --> SMS
    
    SMI --> SMIE
    SMI --> SMIT
    SMI --> SMIB
    
    SMC --> CME
    SMC --> CMT
    
    classDef facade fill:#f9f9f9,stroke:#333,stroke-width:2px
    class SM,SMI,SMC facade
```

Sources: [adata/stock/market/stock_market/stock_market.py](), [adata/stock/market/index_market/market_index.py](), [adata/stock/market/concepth_market/__init__.py]()

## Data Sources and Fallback Mechanism

The Market Data module implements a robust multi-source fallback mechanism to ensure reliable data access. Each market data type integrates multiple data sources from leading Chinese financial providers, with preferences determined based on data quality and reliability.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Facade as "StockMarket"
    participant Primary as "EastMoney"
    participant Secondary as "Baidu"
    participant Tertiary as "QQ/Sina"
    
    Client->>Facade: get_market_min(stock_code)
    Facade->>Primary: get_market_min(stock_code)
    alt Primary success
        Primary-->>Facade: Returns data
        Facade-->>Client: Returns data
    else Primary fails
        Primary-->>Facade: Empty DataFrame
        Facade->>Secondary: get_market_min(stock_code)
        alt Secondary success
            Secondary-->>Facade: Returns data
            Facade-->>Client: Returns data
        else Secondary fails
            Secondary-->>Facade: Empty DataFrame
            Facade->>Tertiary: get_market_min(stock_code)
            alt Tertiary success
                Tertiary-->>Facade: Returns data
                Facade-->>Client: Returns data
            else All sources fail
                Tertiary-->>Facade: Empty DataFrame
                Facade-->>Client: Empty DataFrame
            end
        end
    end
```

Sources: [adata/stock/market/stock_market/stock_market.py:45-54](), [adata/stock/market/stock_market/stock_market.py:71-76](), [adata/stock/market/index_market/market_index.py:22-31]()

## Individual Stock Market Data

The StockMarket class provides methods to retrieve market data for individual stocks across multiple timeframes and data types.

### Historical K-line Data

Historical daily, weekly, or monthly stock price data can be retrieved using the `get_market` method:

```python
from adata.stock.market.stock_market.stock_market import StockMarket

# Get daily K-line data for stock 000001 from 2020-01-01 to now
market_data = StockMarket().get_market(
    stock_code='000001',  # Stock code
    start_date='2020-01-01',  # Start date
    k_type=1,  # 1=daily, 2=weekly, 3=monthly
    adjust_type=1  # 0=no adjustment, 1=forward adjustment, 2=backward adjustment
)
```

The returned DataFrame contains the following columns:

| Column | Description |
|--------|-------------|
| stock_code | Stock code |
| trade_time | Trade date and time |
| trade_date | Trade date |
| open | Opening price |
| close | Closing price |
| high | Highest price |
| low | Lowest price |
| volume | Trading volume (shares) |
| amount | Trading amount (yuan) |
| change_pct | Percentage change |
| change | Price change |
| turnover_ratio | Turnover ratio |
| pre_close | Previous closing price |

Sources: [adata/stock/market/stock_market/stock_market.py:30-43](), [adata/stock/market/stock_market/stock_market_east.py:28-77]()

### Intraday Minute Data

Intraday minute-level data for the current trading day can be retrieved using the `get_market_min` method:

```python
# Get intraday minute-level data for stock 000001
intraday_data = StockMarket().get_market_min(stock_code='000001')
```

The returned DataFrame contains the following columns:

| Column | Description |
|--------|-------------|
| stock_code | Stock code |
| trade_time | Trade time |
| trade_date | Trade date |
| price | Current price |
| volume | Trading volume (shares) |
| amount | Trading amount (yuan) |
| avg_price | Average price |
| change | Price change |
| change_pct | Percentage change |

Sources: [adata/stock/market/stock_market/stock_market.py:45-54](), [adata/stock/market/stock_market/stock_market_east.py:80-121](), [adata/stock/market/stock_market/stock_market_baidu.py:99-147]()

### Current Market Data

Real-time market data for multiple stocks can be retrieved using the `list_market_current` method:

```python
# Get current market data for multiple stocks
current_data = StockMarket().list_market_current(
    code_list=['000001', '600001', '000795']
)
```

The returned DataFrame contains the following columns:

| Column | Description |
|--------|-------------|
| stock_code | Stock code |
| short_name | Stock short name |
| price | Current price (yuan) |
| change | Price change (yuan) |
| change_pct | Percentage change (%) |
| volume | Trading volume (shares) |
| amount | Trading amount (yuan) |

Sources: [adata/stock/market/stock_market/stock_market.py:56-76](), [adata/stock/market/stock_market/stock_market_qq.py:27-68]()

### Five-Level Market Depth

Five-level order book data (bid and ask prices and volumes) can be retrieved using the `get_market_five` method:

```python
# Get five-level market depth for stock 000001
depth_data = StockMarket().get_market_five(stock_code='000001')
```

The returned DataFrame contains columns for bid and ask prices (b1-b5, s1-s5) and volumes (bv1-bv5, sv1-sv5).

Sources: [adata/stock/market/stock_market/stock_market.py:78-88](), [adata/stock/market/stock_market/stock_market_baidu.py:150-186](), [adata/stock/market/stock_market/stock_market_qq.py:71-133]()

### Transaction Details

Intraday transaction details can be retrieved using the `get_market_bar` method:

```python
# Get transaction details for stock 000001
bar_data = StockMarket().get_market_bar(stock_code='000001')
```

The returned DataFrame contains individual transactions with price, volume, and buy/sell indicator.

Sources: [adata/stock/market/stock_market/stock_market.py:90-99](), [adata/stock/market/stock_market/stock_market_baidu.py:189-224](), [adata/stock/market/stock_market/stock_market_qq.py:136-173]()

## Market Index Data

The StockMarketIndex class provides methods to retrieve market data for stock indices (such as Shanghai Composite Index).

```mermaid
classDiagram
    class StockMarketIndexTemplate {
        <<abstract>>
        +_MARKET_INDEX_COLUMNS
        +_MARKET_INDEX_MIN_COLUMNS
        +_MARKET_INDEX_CURRENT_COLUMNS
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }
    
    class StockMarketIndexEast {
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }
    
    class StockMarketIndexThs {
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }
    
    class StockMarketIndexBaidu {
        +get_market_index()
    }
    
    class StockMarketIndex {
        -ths_index
        -east_index
        -baidu_index
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }
    
    StockMarketIndexTemplate <|-- StockMarketIndexEast
    StockMarketIndexTemplate <|-- StockMarketIndexThs
    StockMarketIndexTemplate <|-- StockMarketIndexBaidu
    
    StockMarketIndex o-- StockMarketIndexEast
    StockMarketIndex o-- StockMarketIndexThs
    StockMarketIndex o-- StockMarketIndexBaidu
```

Sources: [adata/stock/market/index_market/market_index.py](), [adata/stock/market/index_market/market_index_template.py](), [adata/stock/market/index_market/market_index_east.py](), [adata/stock/market/index_market/market_index_ths.py]()

### Historical Index Data

Historical index data can be retrieved using the `get_market_index` method:

```python
from adata.stock.market.index_market.market_index import StockMarketIndex

# Get daily data for the Shanghai Composite Index (000001)
index_data = StockMarketIndex().get_market_index(
    index_code='000001',
    start_date='2020-01-01',
    k_type=1  # 1=daily, 2=weekly, 3=monthly
)
```

The returned DataFrame contains columns similar to the individual stock historical data, but with `index_code` instead of `stock_code`.

Sources: [adata/stock/market/index_market/market_index.py:22-31](), [adata/stock/market/index_market/market_index_east.py:21-62]()

### Intraday Index Data

Intraday minute-level data for indices can be retrieved using the `get_market_index_min` method:

```python
# Get intraday minute-level data for the Shanghai Composite Index
intraday_index_data = StockMarketIndex().get_market_index_min(index_code='000001')
```

Sources: [adata/stock/market/index_market/market_index.py:33-43](), [adata/stock/market/index_market/market_index_east.py:65-104]()

### Current Index Data

Current index data can be retrieved using the `get_market_index_current` method:

```python
# Get current data for the Shanghai Composite Index
current_index_data = StockMarketIndex().get_market_index_current(index_code='000001')
```

Sources: [adata/stock/market/index_market/market_index.py:45-53](), [adata/stock/market/index_market/market_index_east.py:107-144]()

## Concept Market Data

The StockMarketConcept class provides methods to retrieve market data for concept markets, which are theme-based stock groupings in Chinese markets.

Concept markets combine stocks based on industry themes, government policies, or market trends (e.g., semiconductor, cloud computing, or new energy). The module supports both East Money (BK prefix codes) and TongHuaShun (8 prefix codes) concept market data.

```python
from adata.stock.market.concepth_market import StockMarketConcept

# Get daily data for the semiconductor concept market (using East Money code)
concept_data = StockMarketConcept().get_market_concept_east(
    index_code='BK0612',  # East Money concept code
    k_type=1  # 1=daily, 2=weekly, 3=monthly
)

# Get intraday minute-level data for a concept market
concept_intraday = StockMarketConcept().get_market_concept_min_east(index_code='BK0612')

# Get current data for a concept market
concept_current = StockMarketConcept().get_market_concept_current_east(index_code='BK0612')
```

For TongHuaShun concept markets, use the corresponding methods with "ths" suffix:

```python
# Using TongHuaShun concept code
ths_concept_data = StockMarketConcept().get_market_concept_ths(
    index_code='886013',  # TongHuaShun concept code
    k_type=1
)
```

Sources: [adata/stock/market/concepth_market/__init__.py](), [adata/stock/market/concepth_market/concept_market_east.py](), [adata/stock/market/concepth_market/concept_market_ths.py]()

## Technical Implementation

The Market Data module implements several design patterns to ensure extensibility, maintainability, and reliability:

1. **Template Method Pattern**: Abstract base classes define standard interfaces and column structures
2. **Facade Pattern**: Main classes aggregate multiple source-specific implementations
3. **Multi-Source Fallback**: Implementation tries multiple data sources in sequence

```mermaid
classDiagram
    class StockMarketTemplate {
        <<abstract>>
        +_MARKET_COLUMNS
        +_MARKET_MIN_COLUMNS
        +_MARKET_CURRENT_COLUMNS
        +_MARKET_FIVE_COLUMNS
        +_MARKET_BAR_COLUMNS
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketEast {
        +get_market()
        +get_market_min()
    }
    
    class StockMarketBaiDu {
        +get_market()
        +get_market_min()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketQQ {
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketSina {
        +list_market_current()
    }
    
    class StockMarket {
        -east_market
        -baidu_market
        -qq_market
        -sina_market
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    StockMarketTemplate <|-- StockMarketEast
    StockMarketTemplate <|-- StockMarketBaiDu
    StockMarketTemplate <|-- StockMarketQQ
    StockMarketTemplate <|-- StockMarketSina
    
    StockMarket o-- StockMarketEast
    StockMarket o-- StockMarketBaiDu
    StockMarket o-- StockMarketQQ
    StockMarket o-- StockMarketSina
```

Sources: [adata/stock/market/stock_market/stock_market.py](), [adata/stock/market/stock_market/stock_market_template.py]()

### Data Source Preference

The module has specific preferences for data sources based on the quality and reliability of each provider:

1. **Historical K-line Data**: East Money is preferred for its comprehensive historical coverage
2. **Intraday Data**: East Money is tried first, then Baidu
3. **Current Market Data**: Sina is tried first, then QQ
4. **Five-Level Market Depth**: QQ is tried first, then Baidu
5. **Transaction Details**: Baidu is tried first, then QQ

For indices, East Money is the primary source, with TongHuaShun as backup.

Sources: [adata/stock/market/stock_market/stock_market.py:30-99](), [adata/stock/market/index_market/market_index.py:22-53]()

## Error Handling

The Market Data module implements robust error handling:

1. All data retrieval methods use the `@handler_null` decorator to catch exceptions and return empty DataFrames
2. Failed requests automatically retry to handle transient network issues
3. Fallback mechanisms try alternative data sources when a primary source fails

This ensures that client code doesn't need to handle complex error scenarios and can focus on data analysis tasks.

Sources: [adata/stock/market/stock_market/stock_market_baidu.py:29-30](), [adata/stock/market/index_market/market_index_east.py:20-21]()

## Usage Examples

### Getting Market Data for Multiple Time Frames

```python
from adata.stock.market.stock_market.stock_market import StockMarket

# Daily data
daily_data = StockMarket().get_market(stock_code='000001', k_type=1)

# Weekly data
weekly_data = StockMarket().get_market(stock_code='000001', k_type=2)

# Monthly data
monthly_data = StockMarket().get_market(stock_code='000001', k_type=3)

# 5-minute bars (k_type=5)
five_min_data = StockMarket().get_market(stock_code='000001', k_type=5)

# 15-minute bars (k_type=15)
fifteen_min_data = StockMarket().get_market(stock_code='000001', k_type=15)

# 30-minute bars (k_type=30)
thirty_min_data = StockMarket().get_market(stock_code='000001', k_type=30)

# 60-minute bars (k_type=60)
sixty_min_data = StockMarket().get_market(stock_code='000001', k_type=60)
```

Sources: [adata/stock/market/stock_market/stock_market.py:30-43]()

### Getting Current Market Data for a Portfolio

```python
from adata.stock.market.stock_market.stock_market import StockMarket

# Define a portfolio of stocks
portfolio = ['000001', '600036', '000651', '600519']

# Get current market data for all stocks in the portfolio
portfolio_data = StockMarket().list_market_current(code_list=portfolio)
```

Sources: [adata/stock/market/stock_market/stock_market.py:56-76]()

### Market Index Tracking

```python
from adata.stock.market.index_market.market_index import StockMarketIndex

# Major indices to track
indices = ['000001', '399001', '399006']  # Shanghai, Shenzhen, ChiNext

# Get current data for all indices
index_data = {}
for idx in indices:
    index_data[idx] = StockMarketIndex().get_market_index_current(index_code=idx)
```

Sources: [adata/stock/market/index_market/market_index.py:45-53]()

---

# Page: Individual Stock Market Data

# Individual Stock Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/__init__.py](adata/stock/__init__.py)
- [adata/stock/finance/__init__.py](adata/stock/finance/__init__.py)
- [adata/stock/finance/balance.py](adata/stock/finance/balance.py)
- [adata/stock/finance/cash_flow.py](adata/stock/finance/cash_flow.py)
- [adata/stock/finance/profit.py](adata/stock/finance/profit.py)
- [adata/stock/market/stock_market/stock_market.py](adata/stock/market/stock_market/stock_market.py)
- [adata/stock/market/stock_market/stock_market_baidu.py](adata/stock/market/stock_market/stock_market_baidu.py)
- [adata/stock/market/stock_market/stock_market_qq.py](adata/stock/market/stock_market/stock_market_qq.py)
- [tests/adata_test/stock/finance_test.py](tests/adata_test/stock/finance_test.py)
- [tests/adata_test/stock/makert_test.py](tests/adata_test/stock/makert_test.py)

</details>



## Introduction

This document details the functionality for retrieving market data for individual stocks within the `adata` package. The system provides comprehensive access to various types of stock market data including historical daily/weekly/monthly prices, intraday minute-level data, real-time quotes, order book data, and time & sales information. For information about market indices, see [Market Indices](#2.1.2), and for capital flow data, see [Capital Flow](#2.1.3).

Sources: [adata/stock/market/stock_market/stock_market.py:3-10]()

## Architecture Overview

The Individual Stock Market Data system employs a facade design pattern with multi-source fallback capabilities. The system aggregates data from multiple Chinese financial data providers and presents a unified interface to clients.

```mermaid
classDiagram
    class StockMarket {
        -east_market: StockMarketEast
        -baidu_market: StockMarketBaiDu
        -qq_market: StockMarketQQ
        -sina_market: StockMarketSina
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketTemplate {
        <<abstract>>
        +_MARKET_COLUMNS
        +_MARKET_MIN_COLUMNS
        +_MARKET_CURRENT_COLUMNS
        +_MARKET_FIVE_COLUMNS
        +_MARKET_BAR_COLUMNS
    }
    
    class StockMarketEast {
        +get_market()
        +get_market_min()
    }
    
    class StockMarketBaiDu {
        +get_market()
        +get_market_min()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketQQ {
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketSina {
        +list_market_current()
    }
    
    StockMarketTemplate <|-- StockMarketEast
    StockMarketTemplate <|-- StockMarketBaiDu
    StockMarketTemplate <|-- StockMarketQQ
    StockMarketTemplate <|-- StockMarketSina
    
    StockMarket o-- StockMarketEast
    StockMarket o-- StockMarketBaiDu
    StockMarket o-- StockMarketQQ
    StockMarket o-- StockMarketSina
```

Sources: [adata/stock/market/stock_market/stock_market.py:18-29](), [adata/stock/market/stock_market/stock_market_baidu.py:21-27](), [adata/stock/market/stock_market/stock_market_qq.py:18-24]()

## Data Source Fallback Mechanism

The system implements a fallback mechanism to ensure data availability. When the primary data source fails to return valid data, the system automatically tries alternative sources.

```mermaid
sequenceDiagram
    participant Client
    participant StockMarket as StockMarket Facade
    participant EastMoney as EastMoney API
    participant Baidu as Baidu Finance API
    participant QQ as Tencent/QQ API
    participant Sina as Sina Finance API
    
    Client->>StockMarket: get_market_min(stock_code)
    StockMarket->>EastMoney: get_market_min(stock_code)
    alt EastMoney returns data
        EastMoney-->>StockMarket: Return minute data
    else EastMoney fails or returns empty
        StockMarket->>Baidu: get_market_min(stock_code)
        Baidu-->>StockMarket: Return minute data
    end
    StockMarket-->>Client: Return dataframe
    
    Client->>StockMarket: list_market_current(code_list)
    StockMarket->>Sina: list_market_current(code_list)
    alt Sina returns data
        Sina-->>StockMarket: Return current prices
    else Sina fails or returns empty
        StockMarket->>QQ: list_market_current(code_list)
        QQ-->>StockMarket: Return current prices
    end
    StockMarket-->>Client: Return dataframe
```

Sources: [adata/stock/market/stock_market/stock_market.py:45-54](), [adata/stock/market/stock_market/stock_market.py:71-76]()

## API Reference

### Historical Market Data

#### `get_market()`

Retrieves historical price data for a single stock with various timeframes (daily, weekly, monthly) and adjustment options.

```python
def get_market(stock_code: str = '000001', start_date='1990-01-01', end_date=None, k_type=1, adjust_type: int = 1):
    """
    Retrieves historical price data for a single stock
    """
```

Parameters:
- `stock_code`: String - 6-digit stock code (e.g., '000001')
- `start_date`: String - Start date in 'YYYY-MM-DD' format (default: '1990-01-01')
- `end_date`: String - End date in 'YYYY-MM-DD' format (default: current date)
- `k_type`: Integer - K-line type:
  - 1: Daily (default)
  - 2: Weekly
  - 3: Monthly
  - 4: Quarterly
  - 5: 5-minute
  - 15: 15-minute
  - 30: 30-minute
  - 60: 60-minute
- `adjust_type`: Integer - Price adjustment type:
  - 0: No adjustment
  - 1: Forward adjustment (default)
  - 2: Backward adjustment

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `trade_date`: Trading date (YYYY-MM-DD)
- `trade_time`: Trading timestamp (YYYY-MM-DD HH:MM:SS)
- `open`: Opening price
- `close`: Closing price
- `high`: Highest price
- `low`: Lowest price
- `volume`: Trading volume (shares)
- `amount`: Trading amount (yuan)
- `change`: Price change
- `change_pct`: Percentage price change
- `turnover_ratio`: Turnover ratio
- `pre_close`: Previous closing price

Sources: [adata/stock/market/stock_market/stock_market.py:30-43](), [adata/stock/market/stock_market/stock_market_baidu.py:30-96]()

### Intraday Data

#### `get_market_min()`

Retrieves minute-level intraday data for the current trading day.

```python
def get_market_min(stock_code: str = '000001'):
    """
    Retrieves minute-level intraday data for the current trading day
    """
```

Parameters:
- `stock_code`: String - 6-digit stock code (e.g., '000001')

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `trade_date`: Trading date (YYYY-MM-DD)
- `trade_time`: Trading timestamp (YYYY-MM-DD HH:MM:SS)
- `price`: Price at this minute
- `avg_price`: Average price of this minute
- `volume`: Trading volume (shares) in this minute
- `amount`: Trading amount (yuan) in this minute
- `change`: Price change from previous close
- `change_pct`: Percentage price change from previous close

Sources: [adata/stock/market/stock_market/stock_market.py:45-54](), [adata/stock/market/stock_market/stock_market_baidu.py:99-147]()

#### `get_market_bar()`

Retrieves time and sales data (individual transactions) for the current trading day.

```python
def get_market_bar(stock_code: str = '000001'):
    """
    Retrieves time and sales data for the current trading day
    """
```

Parameters:
- `stock_code`: String - 6-digit stock code (e.g., '000001')

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `trade_time`: Transaction timestamp (YYYY-MM-DD HH:MM:SS)
- `price`: Transaction price
- `volume`: Transaction volume (shares)
- `type`: Transaction type
- `bs_type`: Buy/Sell flag

Sources: [adata/stock/market/stock_market/stock_market.py:90-99](), [adata/stock/market/stock_market/stock_market_baidu.py:189-224](), [adata/stock/market/stock_market/stock_market_qq.py:136-173]()

### Real-time Data

#### `list_market_current()`

Retrieves current market data for multiple stocks simultaneously.

```python
def list_market_current(code_list=None):
    """
    Retrieves current market data for multiple stocks
    """
```

Parameters:
- `code_list`: List - List of stock codes (e.g., ['000001', '600001'])

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `short_name`: Stock short name
- `price`: Current price
- `change`: Absolute price change from previous close
- `change_pct`: Percentage price change from previous close
- `volume`: Trading volume (shares)
- `amount`: Trading amount (yuan)

Sources: [adata/stock/market/stock_market/stock_market.py:56-76](), [adata/stock/market/stock_market/stock_market_qq.py:27-68]()

#### `get_market_five()`

Retrieves 5-level order book data (bid/ask) for a stock.

```python
def get_market_five(stock_code: str = '000001'):
    """
    Retrieves 5-level order book data for a stock
    """
```

Parameters:
- `stock_code`: String - 6-digit stock code (e.g., '000001')

Return value: DataFrame with the following columns:
- `stock_code`: Stock code
- `short_name`: Stock short name
- `s1`-`s5`: Ask prices (levels 1-5)
- `sv1`-`sv5`: Ask volumes (levels 1-5)
- `b1`-`b5`: Bid prices (levels 1-5)
- `bv1`-`bv5`: Bid volumes (levels 1-5)

Sources: [adata/stock/market/stock_market/stock_market.py:78-88](), [adata/stock/market/stock_market/stock_market_baidu.py:150-186](), [adata/stock/market/stock_market/stock_market_qq.py:71-133]()

## Data Source Comparison

Each data source has different strengths and is used for specific types of data:

| Data Type | Primary Source | Fallback Source | Notes |
|-----------|---------------|-----------------|-------|
| Historical K-line | EastMoney | - | Used for daily/weekly/monthly data |
| Intraday Minute | EastMoney | Baidu Finance | Provides minute-by-minute data for current day |
| Current Prices | Sina Finance | Tencent (QQ) | Can retrieve data for multiple stocks at once |
| Order Book (L5) | Tencent (QQ) | Baidu Finance | Baidu provides more precise volume data (to share level) |
| Time & Sales | Baidu Finance | Tencent (QQ) | Individual transaction details |

Sources: [adata/stock/market/stock_market/stock_market.py:41-99]()

## Usage Examples

Here are some examples of how to use the Individual Stock Market Data API:

```python
import adata

# Get historical daily K-line data
df_history = adata.stock.market.get_market(
    stock_code='000001',    # Ping An Bank
    start_date='2023-01-01',
    k_type=1                # Daily K-line
)

# Get intraday minute data for current trading day
df_min = adata.stock.market.get_market_min(stock_code='000001')

# Get real-time quotes for multiple stocks
df_current = adata.stock.market.list_market_current(
    code_list=['000001', '600001', '000795', '872925']
)

# Get order book data (bid/ask levels)
df_five = adata.stock.market.get_market_five(stock_code='000001')

# Get time & sales data (individual transactions)
df_bar = adata.stock.market.get_market_bar(stock_code='000001')
```

Sources: [tests/adata_test/stock/makert_test.py:28-74]()

## Implementation Details

The individual stock market data functionality uses the Template Method design pattern combined with the Facade pattern. The `StockMarket` class acts as a facade, delegating to specialized data source implementations while providing a unified interface.

Each data source implementation (EastMoney, Baidu, Tencent, Sina) inherits from the `StockMarketTemplate` abstract class, which defines standard column structures and interfaces. The concrete implementations handle the specific logic for interacting with each data source's API.

The system includes error handling and retry mechanisms to ensure reliability, and normalizes data into consistent formats regardless of the source.

Sources: [adata/stock/market/stock_market/stock_market.py:18-99](), [adata/stock/market/stock_market/stock_market_baidu.py:21-224](), [adata/stock/market/stock_market/stock_market_qq.py:18-173]()

---

# Page: Market Indices

# Market Indices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/info/concept/__init__.py](adata/stock/info/concept/__init__.py)
- [adata/stock/info/stock_index.py](adata/stock/info/stock_index.py)
- [adata/stock/market/concepth_market/__init__.py](adata/stock/market/concepth_market/__init__.py)
- [adata/stock/market/concepth_market/concept_market_east.py](adata/stock/market/concepth_market/concept_market_east.py)
- [adata/stock/market/concepth_market/concept_market_template.py](adata/stock/market/concepth_market/concept_market_template.py)
- [adata/stock/market/concepth_market/concept_market_ths.py](adata/stock/market/concepth_market/concept_market_ths.py)
- [adata/stock/market/index_market/market_index.py](adata/stock/market/index_market/market_index.py)
- [adata/stock/market/index_market/market_index_baidu.py](adata/stock/market/index_market/market_index_baidu.py)
- [adata/stock/market/index_market/market_index_east.py](adata/stock/market/index_market/market_index_east.py)
- [adata/stock/market/index_market/market_index_template.py](adata/stock/market/index_market/market_index_template.py)
- [adata/stock/market/index_market/market_index_ths.py](adata/stock/market/index_market/market_index_ths.py)
- [adata/stock/market/stock_market/stock_market_east.py](adata/stock/market/stock_market/stock_market_east.py)
- [tests/other/cid_test.py](tests/other/cid_test.py)

</details>



This page documents the Market Indices component of the `adata` package, which provides functionality for retrieving and analyzing market index data from various Chinese financial data sources. Market indices (such as the Shanghai Composite Index or the Shenzhen Component Index) are statistical measures that represent the value of a specific section of the stock market.

For information about individual stock market data, see [Individual Stock Market Data](#2.1.1). For capital flow data, see [Capital Flow](#2.1.3).

## Architecture Overview

The Market Indices module follows the Template Method design pattern and uses a multi-source fallback mechanism to ensure data availability and reliability.

### Class Structure

```mermaid
classDiagram
    class StockMarketIndexTemplate {
        <<abstract>>
        +_MARKET_INDEX_COLUMNS
        +_MARKET_INDEX_MIN_COLUMNS
        +_MARKET_INDEX_CURRENT_COLUMNS
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }

    class StockMarketIndexEast {
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }

    class StockMarketIndexThs {
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }

    class StockMarketIndexBaidu {
        +get_market_index()
    }

    class StockMarketIndex {
        -ths_index
        -east_index
        -baidu_index
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }

    StockMarketIndexTemplate <|-- StockMarketIndexEast
    StockMarketIndexTemplate <|-- StockMarketIndexThs
    StockMarketIndexTemplate <|-- StockMarketIndexBaidu
    
    StockMarketIndex o-- StockMarketIndexEast
    StockMarketIndex o-- StockMarketIndexThs
    StockMarketIndex o-- StockMarketIndexBaidu
```

Sources: [adata/stock/market/index_market/market_index_template.py](), [adata/stock/market/index_market/market_index.py](), [adata/stock/market/index_market/market_index_east.py](), [adata/stock/market/index_market/market_index_ths.py](), [adata/stock/market/index_market/market_index_baidu.py]()

### Data Flow

```mermaid
flowchart TD
    Client["Client Code"] --> StockMarketIndex["StockMarketIndex Class"]
    
    subgraph "Data Source Adapters"
        direction LR
        EastSource["StockMarketIndexEast"]
        ThsSource["StockMarketIndexThs"]
        BaiduSource["StockMarketIndexBaidu"]
    end
    
    StockMarketIndex --> EastSource
    StockMarketIndex --> ThsSource
    StockMarketIndex --> BaiduSource
    
    EastSource --> EastAPI["Eastmoney API\nHTTP Endpoints"]
    ThsSource --> ThsAPI["Tonghuashun (THS) API\nHTTP Endpoints"]
    BaiduSource --> BaiduAPI["Baidu Finance API\nHTTP Endpoints"]
    
    EastAPI --> DataProcessing["Data Processing\n- JSON Parsing\n- DataFrame Construction\n- Data Cleaning"]
    ThsAPI --> DataProcessing
    BaiduAPI --> DataProcessing
    
    DataProcessing --> ReturnData["Standardized DataFrame\nwith Index Data"]
    
    ReturnData --> Client
```

Sources: [adata/stock/market/index_market/market_index.py](), [adata/stock/market/index_market/market_index_east.py](), [adata/stock/market/index_market/market_index_ths.py](), [adata/stock/market/index_market/market_index_baidu.py]()

## Core Functionality

The Market Indices module provides three main functions for retrieving index data:

### Historical Index Data

The `get_market_index()` function retrieves historical K-line data for a specified market index:

```python
StockMarketIndex().get_market_index(
    index_code='000001',  # Index code
    start_date='2020-01-01',  # Start date
    k_type=1  # K-line type: 1=daily, 2=weekly, 3=monthly
)
```

This returns a DataFrame with the following columns:
- `index_code`: The code of the index
- `trade_date`: The trading date
- `trade_time`: The trading time with timestamp
- `open`: Opening price
- `high`: Highest price during the period
- `low`: Lowest price during the period
- `close`: Closing price
- `volume`: Trading volume
- `amount`: Trading amount (in CNY)
- `change`: Price change compared to the previous period
- `change_pct`: Percentage change compared to the previous period

Sources: [adata/stock/market/index_market/market_index.py:22-31](), [adata/stock/market/index_market/market_index_east.py:20-62](), [adata/stock/market/index_market/market_index_template.py:25-29]()

### Intraday Minute-Level Data

The `get_market_index_min()` function retrieves minute-level data for the current trading day:

```python
StockMarketIndex().get_market_index_min(index_code='000001')
```

This returns a DataFrame with the following columns:
- `index_code`: The code of the index
- `trade_time`: The trading time with timestamp
- `trade_date`: The trading date
- `price`: Current price
- `avg_price`: Average price
- `volume`: Trading volume
- `amount`: Trading amount (in CNY)
- `change`: Price change compared to previous close
- `change_pct`: Percentage change compared to previous close

Sources: [adata/stock/market/index_market/market_index.py:33-43](), [adata/stock/market/index_market/market_index_east.py:64-104](), [adata/stock/market/index_market/market_index_template.py:31-37]()

### Real-Time Current Data

The `get_market_index_current()` function retrieves the most current real-time data for an index:

```python
StockMarketIndex().get_market_index_current(index_code='000001')
```

This returns a DataFrame with similar columns to the minute-level data but represents the very latest data point.

Sources: [adata/stock/market/index_market/market_index.py:45-53](), [adata/stock/market/index_market/market_index_east.py:106-144](), [adata/stock/market/index_market/market_index_template.py:40-46]()

## Data Sources and Fallback Mechanism

The module implements a fallback mechanism to ensure data availability. If one data source fails, it automatically tries the next available source in this order:

1. Eastmoney (primary source)
2. Tonghuashun (THS) (secondary source)
3. Baidu Finance (tertiary source, limited functionality)

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant StockMarketIndex as "StockMarketIndex"
    participant East as "StockMarketIndexEast"
    participant THS as "StockMarketIndexThs"
    
    Client->>StockMarketIndex: get_market_index(index_code)
    StockMarketIndex->>East: get_market_index(index_code)
    
    alt East Source Succeeds
        East-->>StockMarketIndex: Return data
        StockMarketIndex-->>Client: Return data
    else East Source Fails (Empty DataFrame)
        StockMarketIndex->>THS: get_market_index(index_code)
        alt THS Source Succeeds
            THS-->>StockMarketIndex: Return data
            StockMarketIndex-->>Client: Return data
        else THS Source Fails
            THS-->>StockMarketIndex: Empty DataFrame
            StockMarketIndex-->>Client: Empty DataFrame
        end
    end
```

Sources: [adata/stock/market/index_market/market_index.py:22-31](), [adata/stock/market/index_market/market_index.py:33-43]()

## Index Information

The package also provides functionality to retrieve information about market indices.

### Available Indices

The `all_index_code()` function in the `StockIndex` class retrieves a list of all available market indices:

```python
from adata.stock.info.stock_index import StockIndex
StockIndex().all_index_code()
```

This returns a DataFrame with information about all available indices including their codes, names, and source.

Sources: [adata/stock/info/stock_index.py:39-46](), [adata/stock/info/stock_index.py:48-77]()

### Index Constituents

The `index_constituent()` function retrieves the constituent stocks of a specified index:

```python
StockIndex().index_constituent(index_code='000001')
```

This returns a DataFrame with the following columns:
- `index_code`: The code of the index
- `stock_code`: The code of the constituent stock
- `short_name`: The name of the constituent stock

Sources: [adata/stock/info/stock_index.py:79-87](), [adata/stock/info/stock_index.py:89-128]()

## Index Code System

Market indices in China are identified by specific code patterns:

| Prefix | Market | Example | Description |
|--------|--------|---------|-------------|
| 000xxx | Shanghai Exchange | 000001 | Shanghai Composite Index |
| 399xxx | Shenzhen Exchange | 399001 | Shenzhen Component Index |
| 93xxxx | Special Indices | 932000 | Other special indices |
| 8xxxxx | Concept Indices (THS) | 886013 | THS concept indices |
| BKxxxx | Concept Indices (East) | BK0612 | Eastmoney concept indices |

Sources: [adata/stock/info/stock_index.py:48-77](), [adata/stock/market/index_market/market_index_east.py:35-40](), [adata/stock/market/index_market/market_index_east.py:73-77](), [adata/stock/market/index_market/market_index_east.py:114-117]()

## Implementation Details

### Data Request Mechanism

The module makes HTTP requests to various financial data APIs. For example, the Eastmoney implementation uses URLs like:

```
https://push2his.eastmoney.com/api/qt/stock/kline/get?secid=1.000001&fields1=...
```

The data is then parsed from JSON responses and transformed into standardized pandas DataFrames.

Sources: [adata/stock/market/index_market/market_index_east.py:40-41](), [adata/stock/market/index_market/market_index_ths.py:43-45](), [adata/stock/market/index_market/market_index_baidu.py:39-41]()

### Error Handling

The implementation includes error handling through the `@handler_null` decorator, which ensures that functions don't raise exceptions even when data retrieval fails, but instead return empty DataFrames.

Sources: [adata/stock/market/index_market/market_index_east.py:20](), [adata/stock/market/index_market/market_index_east.py:64](), [adata/stock/market/index_market/market_index_east.py:106]()

## Usage Examples

Here are some practical examples of using the Market Indices module:

### Get Historical Data for Shanghai Composite Index

```python
from adata.stock.market.index_market.market_index import StockMarketIndex

# Get daily K-line data for Shanghai Composite Index (000001) for past 3 years
df = StockMarketIndex().get_market_index(
    index_code='000001', 
    start_date='2021-01-01', 
    k_type=1
)
print(df.head())
```

### Get Current Market Index Status

```python
from adata.stock.market.index_market.market_index import StockMarketIndex

# Get current status of Shenzhen Component Index
df = StockMarketIndex().get_market_index_current(index_code='399001')
print(df)
```

### Get Constituent Stocks of an Index

```python
from adata.stock.info.stock_index import StockIndex

# Get constituent stocks of CSI 300 Index
df = StockIndex().index_constituent(index_code='000300')
print(df.head())
```

Sources: [adata/stock/market/index_market/market_index.py:56-59](), [adata/stock/info/stock_index.py:178-179]()

---

# Page: Capital Flow

# Capital Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/utils/unit_conver.py](adata/common/utils/unit_conver.py)
- [adata/sentiment/mine_clearance.py](adata/sentiment/mine_clearance.py)
- [adata/stock/cache/calendar/2025.csv](adata/stock/cache/calendar/2025.csv)
- [adata/stock/cache/calendar/__init__.py](adata/stock/cache/calendar/__init__.py)
- [adata/stock/market/capital_flow/__init__.py](adata/stock/market/capital_flow/__init__.py)
- [adata/stock/market/capital_flow/stock_capital_flow.py](adata/stock/market/capital_flow/stock_capital_flow.py)
- [adata/stock/market/capital_flow/stock_capital_flow_east.py](adata/stock/market/capital_flow/stock_capital_flow_east.py)
- [adata/stock/market/capital_flow/stock_capital_flow_template.py](adata/stock/market/capital_flow/stock_capital_flow_template.py)
- [adata/stock/market/concept_capital_flow/capital_flow_east.py](adata/stock/market/concept_capital_flow/capital_flow_east.py)
- [adata/stock/market/concept_capital_flow/concept_flow.py](adata/stock/market/concept_capital_flow/concept_flow.py)
- [adata/stock/market/index_market/__init__.py](adata/stock/market/index_market/__init__.py)
- [tests/adata_test/sentiment/sentiment_mine_test.py](tests/adata_test/sentiment/sentiment_mine_test.py)
- [tests/adata_test/stock/capital_flow_test.py](tests/adata_test/stock/capital_flow_test.py)
- [tests/utils/2025.csv](tests/utils/2025.csv)

</details>



## Overview

Capital Flow functionality in the adata package provides tools for retrieving and analyzing capital flow data for individual stocks and market concepts. Capital flow data represents the movement of funds in and out of stocks, indicating buying and selling pressure from different types of investors (small, medium, large, and super-large funds).

This module is part of the Stock Market Data subsystem within adata. For related market data functionality, see [Individual Stock Market Data](#2.1.1) and [Market Indices](#2.1.2).

## Data Types and Structure

The Capital Flow module provides two main types of data:

1. **Individual Stock Capital Flow** - Tracks capital movements for specific stocks
   - Daily capital flow (historical data)
   - Minute-level intraday capital flow

2. **Market/Concept Capital Flow** - Aggregated capital movements across market segments
   - Data available for different time periods (1, 5, or 10 days)

### Capital Flow Data Structure

The returned data contains detailed information about fund flows categorized by investor size:

| Field | Description |
|-------|-------------|
| stock_code | Stock identifier code |
| trade_date/trade_time | Date or timestamp of the capital flow data |
| main_net_inflow | Net fund inflow from main investors (sum of all categories) |
| sm_net_inflow | Net fund inflow from small investors |
| mid_net_inflow | Net fund inflow from medium investors |
| lg_net_inflow | Net fund inflow from large investors |
| max_net_inflow | Net fund inflow from super-large investors |

For concept/market flows, additional fields include percentage rates and concept identifiers.

Sources: [adata/stock/market/capital_flow/stock_capital_flow_template.py:17-25]()

## Capital Flow Architecture

The Capital Flow module follows the Template Method pattern used throughout the adata package, with a consistent interface for accessing data from different sources.

### Capital Flow Class Structure

```mermaid
classDiagram
    class StockCapitalFlowTemplate {
        <<abstract>>
        +_FLOW_MIN_COLUMNS
        +_FLOW_COLUMNS
        +get_capital_flow_min(stock_code)
        +get_capital_flow(stock_code, start_date, end_date)
    }
    
    class StockCapitalFlowEast {
        +get_capital_flow_min(stock_code)
        +get_capital_flow(stock_code, start_date, end_date)
    }
    
    class StockCapitalFlowBaidu {
        +get_capital_flow_min(stock_code)
        +get_capital_flow(stock_code, start_date, end_date)
    }
    
    class StockCapitalFlow {
        -east_capital_flow
        -baidu_capital_flow
        +get_capital_flow_min(stock_code)
        +get_capital_flow(stock_code, start_date, end_date)
    }
    
    class CapitalFlowEast {
        +_FLOW_COLUMNS
        +all_capital_flow_east(days_type)
    }
    
    class ConceptCapitalFlow {
        +all_capital_flow_east(days_type)
    }
    
    StockCapitalFlowTemplate <|-- StockCapitalFlowEast
    StockCapitalFlowTemplate <|-- StockCapitalFlowBaidu
    
    StockCapitalFlow o-- StockCapitalFlowEast
    StockCapitalFlow o-- StockCapitalFlowBaidu
    
    CapitalFlowEast <|-- ConceptCapitalFlow
```

Sources: [adata/stock/market/capital_flow/stock_capital_flow.py:18-44](), [adata/stock/market/capital_flow/stock_capital_flow_template.py:15-45](), [adata/stock/market/concept_capital_flow/concept_flow.py:14-18]()

### Data Flow Process

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant API as "adata.stock.market"
    participant CapitalFlow as "StockCapitalFlow"
    participant EastImpl as "StockCapitalFlowEast"
    participant EastAPI as "East Money API"
    
    Client->>API: get_capital_flow(stock_code='000001')
    API->>CapitalFlow: get_capital_flow(stock_code='000001')
    CapitalFlow->>EastImpl: get_capital_flow(stock_code='000001')
    EastImpl->>EastAPI: HTTP Request
    Note over EastImpl,EastAPI: URL with secid parameter
    EastAPI-->>EastImpl: JSON Response
    EastImpl->>EastImpl: Parse data
    EastImpl->>EastImpl: Format DataFrame
    EastImpl-->>CapitalFlow: Formatted DataFrame
    CapitalFlow-->>API: Formatted DataFrame
    API-->>Client: Formatted DataFrame
```

Sources: [adata/stock/market/capital_flow/stock_capital_flow.py:34-43](), [adata/stock/market/capital_flow/stock_capital_flow_east.py:48-88]()

## Using Capital Flow Data

### Individual Stock Capital Flow

#### Retrieving Daily Capital Flow

To get the daily capital flow data for an individual stock:

```python
import adata
# Get daily capital flow for a specific stock
df = adata.stock.market.get_capital_flow(stock_code='000001')
# Optional date filtering
df = adata.stock.market.get_capital_flow(stock_code='000001', 
                                         start_date='2023-01-01', 
                                         end_date='2023-12-31')
```

The returned DataFrame contains historical daily capital flow data, showing how funds have moved in and out of the stock over time.

Sources: [adata/stock/market/capital_flow/stock_capital_flow.py:34-43](), [tests/adata_test/stock/capital_flow_test.py:35-39]()

#### Retrieving Intraday Minute-Level Capital Flow

To get minute-by-minute capital flow data for the current trading day:

```python
import adata
# Get minute-level intraday capital flow
df = adata.stock.market.get_capital_flow_min(stock_code='000001')
```

The returned DataFrame contains intraday capital flow data at minute intervals, useful for analyzing intraday fund movements.

Sources: [adata/stock/market/capital_flow/stock_capital_flow.py:26-32](), [tests/adata_test/stock/capital_flow_test.py:29-33]()

### Market/Concept Capital Flow

To get aggregated capital flow data across the market or for specific concepts:

```python
import adata
# Get market-wide capital flow for the last 5 days
df = adata.stock.market.all_capital_flow_east(days_type=5)
```

The `days_type` parameter can be:
- 1: Current day's data
- 5: Last 5 days of data
- 10: Last 10 days of data

Sources: [adata/stock/market/concept_capital_flow/capital_flow_east.py:26-76](), [tests/adata_test/stock/capital_flow_test.py:41-45]()

## Implementation Details

### Data Sources

The capital flow functionality primarily uses East Money (东方财富) as its data source, with some functionality also available through Baidu Finance. The data is fetched via REST API calls to these services:

1. **East Money APIs**:
   - Daily capital flow: `https://push2his.eastmoney.com/api/qt/stock/fflow/daykline/get`
   - Minute-level capital flow: `https://push2.eastmoney.com/api/qt/stock/fflow/kline/get`
   - Market-wide capital flow: `https://push2.eastmoney.com/api/qt/clist/get`

2. **Baidu Finance** (implementation available but not detailed in the provided files)

Sources: [adata/stock/market/capital_flow/stock_capital_flow_east.py:28-31](), [adata/stock/market/capital_flow/stock_capital_flow_east.py:58-62]()

### URL Structure and Parameters

When making requests to East Money's API, the system constructs URLs with specific parameters:

- `secid` parameter designates the stock with a market prefix (0 or 1)
- `klt` parameter determines data granularity (e.g., 1 for minute-level, 101 for daily)
- `fields1` and `fields2` parameters specify which data fields to retrieve

The API returns JSON data that is then parsed, cleaned, and converted into pandas DataFrames with consistent column naming.

Sources: [adata/stock/market/capital_flow/stock_capital_flow_east.py:28-31](), [adata/stock/market/capital_flow/stock_capital_flow_east.py:58-62]()

### Data Processing

Once raw data is retrieved from the APIs, the following processing steps occur:

1. JSON parsing
2. Extraction of relevant data fields
3. Construction of pandas DataFrame
4. Type conversion (converting string data to appropriate types like float or datetime)
5. Optional date range filtering
6. Final format standardization

This ensures that clients receive consistent, clean data regardless of the source or any peculiarities in the raw API responses.

Sources: [adata/stock/market/capital_flow/stock_capital_flow_east.py:41-46](), [adata/stock/market/capital_flow/stock_capital_flow_east.py:69-87]()

## Interpretation and Usage

Capital flow data is particularly useful for:

1. **Identifying investor sentiment** - Large positive main_net_inflow indicates buying pressure
2. **Understanding market participation** - Distribution across sm/mid/lg/max categories shows which investor types are active
3. **Spotting divergences** - When price moves in one direction but capital flows in the opposite direction
4. **Sector rotation analysis** - Using concept capital flow to identify where money is moving across the market

The granular breakdown by investor size allows for more sophisticated analysis than simple volume metrics.

## Limitations

1. **Historical data limitation** - Daily stock capital flow data is typically limited to approximately 120 days
2. **Data source dependence** - Functionality depends on continued access to third-party APIs which may change
3. **Intraday data only for current day** - Previous trading days' intraday data is not available

Sources: [adata/stock/market/capital_flow/stock_capital_flow_east.py:50-51]()

---

# Page: Stock Information

# Stock Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/headers/ths_headers.py](adata/common/headers/ths_headers.py)
- [adata/stock/info/__init__.py](adata/stock/info/__init__.py)
- [adata/stock/info/concept/stock_concept.py](adata/stock/info/concept/stock_concept.py)
- [adata/stock/info/concept/stock_concept_baidu.py](adata/stock/info/concept/stock_concept_baidu.py)
- [adata/stock/info/stock_info.py](adata/stock/info/stock_info.py)
- [adata/stock/market/stock_dividend.py](adata/stock/market/stock_dividend.py)
- [tests/adata_test/adata_test.py](tests/adata_test/adata_test.py)
- [tests/adata_test/sentiment/sentiment_hot_test.py](tests/adata_test/sentiment/sentiment_hot_test.py)
- [tests/adata_test/stock/info_test.py](tests/adata_test/stock/info_test.py)
- [tests/adata_test/stock/market_concept_test.py](tests/adata_test/stock/market_concept_test.py)

</details>



## Purpose and Scope

This document details the Stock Information component of the adata package, which provides access to static and fundamental information about stocks. This includes share structure data, industry classifications, and other reference information. For dynamic market data, see [Market Data](#2.1), and for financial metrics, see [Financial Data](#2.3).

## Overview

The Stock Information component serves as a repository for static or slow-changing information about stocks, providing a foundation for more dynamic analysis. It sources data from multiple providers including Eastmoney, Baidu Finance, and Tonghuashun (THS) to ensure reliability and comprehensive coverage.

```mermaid
graph TD
    subgraph "Stock Information"
        direction LR
        stockShares["Stock Shares Data"]
        industrySW["Industry Classification"]
        dynamicCore["Dynamic Core Indices"]
    end
    
    subgraph "Related Components"
        direction LR
        stockCode["Stock Codes<br>(#2.2.1)"]
        stockConcept["Stock Concepts<br>(#2.2.2)"]
        tradeCalendar["Trading Calendar<br>(#2.2.3)"]
        stockIndex["Stock Indices"]
    end
    
    stockShares --> stockCode
    industrySW --> stockCode
    dynamicCore --> stockCode
    
    stockShares -.-> Eastmoney[("Eastmoney<br>Data Source")]
    industrySW -.-> Baidu[("Baidu Finance<br>Data Source")]
    
    class stockShares,industrySW emphasis
```

Sources: [adata/stock/info/stock_info.py:1-100](), [adata/stock/info/__init__.py:1-22]()

## Key Components

The Stock Information functionality is implemented through the `StockInfo` class, which is part of the larger `Info` class that combines various information-related components.

```mermaid
classDiagram
    class Info {
        +all_code()
        +trade_calendar()
        +all_concept_code_ths()
        +get_concept_ths()
        +all_concept_code_east()
        +get_concept_east()
        +all_index_code()
        +index_constituent()
        +get_stock_shares()
        +get_industry_sw()
    }
    
    class StockInfo {
        +__STOCK_SHARES_COLUMNS
        +__INDUSTRY_COLUMNS
        +get_stock_shares()
        +get_industry_sw()
        +get_dynamic_core_index()
    }
    
    class StockCode {
        +all_code()
    }
    
    class StockConcept {
        +all_concept_code_ths()
        +get_concept_ths()
        +all_concept_code_east()
        +get_concept_east()
    }
    
    class TradeCalendar {
        +trade_calendar()
    }
    
    class StockIndex {
        +all_index_code()
        +index_constituent()
    }
    
    Info --|> StockInfo
    Info --|> StockCode
    Info --|> StockConcept
    Info --|> TradeCalendar
    Info --|> StockIndex
```

Sources: [adata/stock/info/__init__.py:1-22](), [adata/stock/info/stock_info.py:18-94]()

### Available Methods

The Stock Information component provides the following methods:

| Method | Description | Data Source |
|--------|-------------|-------------|
| `get_stock_shares()` | Retrieves historical or current share structure data | Eastmoney |
| `get_industry_sw()` | Gets Shenwan industry classification data | Baidu Finance |
| `get_dynamic_core_index()` | Retrieves dynamic core metrics (not fully implemented) | Eastmoney |

Sources: [adata/stock/info/stock_info.py:23-94]()

## Stock Shares Information

The `get_stock_shares()` method provides detailed information about a stock's share structure, including total shares, limited shares, and listed A shares.

### Method Signature

```python
def get_stock_shares(self, stock_code: str = '000033', is_history=True)
```

Parameters:
- `stock_code`: The 6-digit stock code
- `is_history`: Whether to return historical data (True) or just the latest data (False)

### Return Structure

The method returns a pandas DataFrame with the following columns:

| Column | Description |
|--------|-------------|
| `stock_code` | The stock code |
| `change_date` | Date when the share structure changed |
| `total_shares` | Total number of shares |
| `limit_shares` | Number of limited/restricted shares |
| `list_a_shares` | Number of listed A shares |
| `change_reason` | Reason for the share structure change |

Sources: [adata/stock/info/stock_info.py:23-50](), [tests/adata_test/stock/info_test.py:83-87]()

## Industry Classification

The `get_industry_sw()` method retrieves a stock's Shenwan industry classification, which is a widely used industry classification system in China.

### Method Signature

```python
def get_industry_sw(self, stock_code='000001')
```

Parameters:
- `stock_code`: The 6-digit stock code or a list of stock codes

### Return Structure

The method returns a pandas DataFrame with the following columns:

| Column | Description |
|--------|-------------|
| `stock_code` | The stock code |
| `sw_code` | Shenwan industry code |
| `industry_name` | Name of the industry |
| `industry_type` | Type/level of the industry classification |
| `source` | Data source (Baidu) |

Sources: [adata/stock/info/stock_info.py:52-83]()

## Integration with Other Components

The Stock Information component integrates with other adata components to provide a comprehensive view of stock data:

```mermaid
flowchart TD
    Client["Client Code"] --> API["adata.stock.info"]
    
    subgraph "Stock Information Components"
        direction TB
        API --> stockShares["get_stock_shares()"]
        API --> industrySW["get_industry_sw()"]
        API --> stockCode["Stock Codes<br>(all_code())"]
        API --> conceptInfo["Stock Concepts<br>(get_concept_xxx())"]
        API --> calendarInfo["Trading Calendar<br>(trade_calendar())"]
        API --> indexInfo["Index Information<br>(all_index_code())"]
    end
    
    stockShares --> EastmoneyAdapter["Eastmoney<br>Data Adapter"]
    industrySW --> BaiduAdapter["Baidu Finance<br>Data Adapter"]
    conceptInfo --> THSAdapter["THS<br>Data Adapter"]
    conceptInfo --> EastmoneyAdapter
    
    EastmoneyAdapter --> DataCleaning["Data<br>Cleaning"]
    BaiduAdapter --> DataCleaning
    THSAdapter --> DataCleaning
    
    DataCleaning --> DataFrame["Pandas<br>DataFrame"]
    DataFrame --> Client
```

Sources: [adata/stock/info/__init__.py:1-22](), [adata/stock/info/stock_info.py:1-100](), [adata/stock/info/concept/stock_concept.py:1-22]()

## Data Source Implementation

The Stock Information component uses the Template Method pattern with specific implementations for each data source:

### Eastmoney Implementation (Stock Shares)

The `get_stock_shares()` method uses Eastmoney's API to retrieve share structure data. It constructs a request URL with the appropriate parameters, handles error conditions, and transforms the response into a standardized pandas DataFrame.

Sources: [adata/stock/info/stock_info.py:23-50]()

### Baidu Implementation (Industry Classification)

The `get_industry_sw()` method uses Baidu Finance's API to retrieve industry classification data. Similar to the Eastmoney implementation, it handles the request, error conditions, and data transformation.

Sources: [adata/stock/info/stock_info.py:52-83](), [adata/stock/info/concept/stock_concept_baidu.py:32-63]()

## Usage Examples

Below are examples of how to use the Stock Information component:

### Retrieving Stock Shares Information

```python
import adata

# Get historical share structure data
shares_df = adata.stock.info.get_stock_shares(stock_code='000033')
print(shares_df)

# Get only the latest share structure data
current_shares_df = adata.stock.info.get_stock_shares(stock_code='000033', is_history=False)
print(current_shares_df)
```

### Retrieving Industry Classification

```python
import adata

# Get industry classification for a single stock
industry_df = adata.stock.info.get_industry_sw(stock_code='000001')
print(industry_df)

# Get industry classification for multiple stocks
industry_multi_df = adata.stock.info.get_industry_sw(stock_code=['000001', '600000'])
print(industry_multi_df)
```

Sources: [tests/adata_test/stock/info_test.py:83-87](), [adata/stock/info/stock_info.py:97-99]()

## Related Components

For a complete understanding of stock data, the Stock Information component should be used in conjunction with:

- [Stock Codes](#2.2.1) - For retrieving and working with stock codes
- [Stock Concepts](#2.2.2) - For concept-based analysis and categorization
- [Trading Calendar](#2.2.3) - For determining valid trading days
- [Market Data](#2.1) - For price and volume information
- [Financial Data](#2.3) - For financial statement data and metrics

## Summary

The Stock Information component provides essential static information about stocks, serving as a foundation for more advanced analysis. It leverages multiple data sources to ensure comprehensive coverage and reliability, and integrates seamlessly with other components of the adata package.

---

# Page: Stock Codes

# Stock Codes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/headers/ths_headers.py](adata/common/headers/ths_headers.py)
- [adata/fund/market/etf_market.py](adata/fund/market/etf_market.py)
- [adata/stock/info/stock_code.py](adata/stock/info/stock_code.py)
- [tests/adata_test/adata_test.py](tests/adata_test/adata_test.py)
- [tests/adata_test/stock/info_test.py](tests/adata_test/stock/info_test.py)
- [tests/adata_test/stock/market_concept_test.py](tests/adata_test/stock/market_concept_test.py)
- [tests/other/core_test.py](tests/other/core_test.py)

</details>



This page documents the Stock Code subsystem within the adata package, which provides functionality for retrieving and working with stock code information, including associated metadata such as company names, exchange listings, and IPO dates. This is a foundational component used by many other parts of the system for stock identification.

For information about Stock Concepts, which categorize stocks by industry, theme, or other attributes, see [Stock Concepts](#2.2.2).

## Overview

The Stock Code subsystem provides a reliable way to access comprehensive information about all stocks traded on Chinese exchanges (Shanghai, Shenzhen, and Beijing). It serves as a core lookup service that many other modules depend on for proper stock identification.

```mermaid
graph TD
    subgraph "Stock Code System"
        direction TB
        stockCodeClass["StockCode Class"]
        allCodeMethod["all_code() Method"]
        dataSourceStrategy["Multi-Source Strategy"]
    end
    
    subgraph "Data Sources"
        direction LR
        baiduSource["Baidu Source"]
        eastSource["Eastmoney Source"]
        cacheSource["Local Cache Source"]
    end
    
    subgraph "Consumers"
        direction TB
        marketData["Market Data"]
        financialData["Financial Data"]
        conceptData["Concept Data"]
        capitalFlow["Capital Flow"]
    end
    
    stockCodeClass --> allCodeMethod
    allCodeMethod --> dataSourceStrategy
    dataSourceStrategy --> baiduSource
    dataSourceStrategy --> eastSource
    dataSourceStrategy --> cacheSource
    
    allCodeMethod --> |"Returns"| codeData["Stock Code Data\n(stock_code, short_name, exchange, list_date)"]
    
    codeData --> marketData
    codeData --> financialData
    codeData --> conceptData
    codeData --> capitalFlow
```

Sources: [adata/stock/info/stock_code.py:30-61]()

## Data Structure

Stock codes in the Chinese market follow specific patterns based on the exchange. The Stock Code system returns a standardized DataFrame with the following columns:

| Column | Description | Example |
|--------|-------------|---------|
| stock_code | The 6-digit stock code | "000001" |
| short_name | Company name (abbreviated) | "平安银行" |
| exchange | Exchange code: SH (Shanghai), SZ (Shenzhen), BJ (Beijing) | "SZ" |
| list_date | Initial public offering date | 1991-04-03 |

Sources: [adata/stock/info/stock_code.py:34]()

## Implementation Architecture

The Stock Code subsystem implements a robust multi-source data acquisition strategy to ensure reliability. It attempts to fetch data from multiple sources in sequence if the primary source doesn't return sufficient data.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant API as "adata.stock.info"
    participant StockCode as "StockCode Class"
    participant Baidu as "Baidu Source"
    participant East as "Eastmoney Source"
    participant Cache as "Local CSV Cache"
    
    Client->>API: all_code()
    API->>StockCode: StockCode().all_code()
    StockCode->>Cache: Read stock code list_date from CSV
    StockCode->>Baidu: __market_rank_baidu()
    
    alt Baidu returns sufficient data (>5000 stocks)
        Baidu-->>StockCode: Return stock data
    else Baidu fails or returns insufficient data
        StockCode->>East: __market_rank_east()
        East-->>StockCode: Return stock data
    end
    
    StockCode->>East: __new_sub_east() (for latest IPOs)
    East-->>StockCode: Return newest stock IPO data
    
    StockCode->>StockCode: Merge & process data
    StockCode-->>API: Return DataFrame
    API-->>Client: Return final DataFrame
```

Sources: [adata/stock/info/stock_code.py:39-61](), [adata/stock/info/stock_code.py:63-175]()

## API Usage

To retrieve stock codes, use the `all_code()` method from the `adata.stock.info` module:

```python
import adata

# Get all stock codes with associated information
df = adata.stock.info.all_code()

# Accessing specific stocks
sz_stocks = df[df['exchange'] == 'SZ']  # Shenzhen stocks
new_stocks = df[df['list_date'] > '2023-01-01']  # Recently listed stocks
```

Sources: [tests/adata_test/stock/info_test.py:23-27]()

## Data Sources and Acquisition

The system acquires stock code data from multiple sources in a prioritized sequence:

1. **Baidu Finance** (primary source)
   - URL: https://gushitong.baidu.com/top
   - Implementation: `__market_rank_baidu()`
   - Returns basic stock information including codes, names, and exchanges

2. **Eastmoney** (secondary source & new stock listings)
   - URL: https://quote.eastmoney.com/center/gridlist.html
   - Implementation: `__market_rank_east()`
   - Used as fallback when Baidu returns insufficient data
   
3. **Eastmoney New Stock Listings** (complementary source)
   - URL: https://data.eastmoney.com/xg/xg/default.html
   - Implementation: `__new_sub_east()`
   - Provides latest IPO information including listing dates
   
4. **Local CSV Cache** (for listing dates)
   - Path: Retrieved via `get_code_csv_path()`
   - Contains historical listing dates for stocks

Sources: [adata/stock/info/stock_code.py:63-175]()

## Error Handling and Reliability

The Stock Code subsystem implements several reliability features:

1. **Multi-source fallback**: If the primary data source fails, the system automatically falls back to alternative sources
2. **Data completeness check**: Verifies that a sufficient number of stocks are returned (>5000)
3. **Deduplication**: Removes duplicate entries when combining data from multiple sources
4. **Null handling**: The `@handler_null` decorator ensures graceful handling of failed requests

This design ensures the system can maintain operation even when individual data sources experience downtime or API changes.

Sources: [adata/stock/info/stock_code.py:47-53](), [adata/stock/info/stock_code.py:104]()

## Integration with Other Subsystems

The Stock Code subsystem serves as a foundation for many other components in the adata package:

```mermaid
graph LR
    subgraph "Stock Code System"
        stockCode["StockCode Class"]
        allCode["all_code()"]
    end
    
    subgraph "Market Data Subsystems"
        stockMarket["Stock Market Data"]
        indexMarket["Index Market Data"]
        conceptMarket["Concept Market Data"]
        etfMarket["ETF Market Data"]
    end
    
    subgraph "Information Subsystems"
        stockInfo["Stock Information"]
        stockConcept["Stock Concepts"]
    end
    
    subgraph "Financial Subsystems"
        financialData["Financial Data"]
        dividendData["Dividend Data"]
    end
    
    subgraph "Sentiment Subsystems"
        northFlow["North Flow"]
        hotRanking["Hot Rankings"]
    end
    
    stockCode --> allCode
    
    allCode --> stockMarket
    allCode --> conceptMarket
    allCode --> stockInfo
    allCode --> stockConcept
    allCode --> financialData
    allCode --> dividendData
    allCode --> etfMarket
```

The Stock Code information is particularly crucial for:

1. **Market Data Retrieval**: Used to identify stocks when fetching price data
2. **Stock Concept Analysis**: Used to map stocks to their associated industry concepts
3. **Financial Data Analysis**: Used as the primary key for retrieving financial metrics
4. **ETF Market Analysis**: Used to identify component stocks in ETF market data

Sources: [adata/fund/market/etf_market.py:18-30](), [adata/stock/info/stock_code.py:30-61]()

## Technical Details

### Data Cleaning

The system performs several data cleaning operations before returning the final DataFrame:

1. Ensures stock codes are consistently formatted as 6-character strings (padded with leading zeros if necessary)
2. Converts listing dates to datetime.date objects
3. Removes whitespace from company names
4. Standardizes exchange codes (SH, SZ, BJ)

Sources: [adata/stock/info/stock_code.py:54-61]()

### Implementation Class

The primary implementation is in the `StockCode` class:

```python
class StockCode(object):
    """
    股票代码
    """
    __CODE_COLUMNS = ['stock_code', 'short_name', 'exchange', 'list_date']

    def __init__(self) -> None:
        super().__init__()

    def all_code(self):
        """
        获取所有股票的代码
        :return: 所有股票的代码信息：  ['stock_code', 'short_name', 'exchange', 'list_date']
        """
        # Implementation details...
```

Sources: [adata/stock/info/stock_code.py:30-61]()

## Performance Considerations

The Stock Code system is designed to balance between having up-to-date data and minimizing unnecessary API calls:

1. It attempts to get comprehensive data from the most reliable source first (Baidu)
2. It supplements with newer IPO data from Eastmoney
3. Historical listing dates are stored in a local CSV file to reduce API dependency

For most use cases, retrieving all stock codes is a one-time operation during application initialization, after which the data can be cached in memory for quick lookups.

Sources: [adata/stock/info/stock_code.py:39-61]()

---

# Page: Stock Concepts

# Stock Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/info/concept/stock_concept.py](adata/stock/info/concept/stock_concept.py)
- [adata/stock/info/concept/stock_concept_baidu.py](adata/stock/info/concept/stock_concept_baidu.py)
- [adata/stock/info/concept/stock_concept_east.py](adata/stock/info/concept/stock_concept_east.py)
- [adata/stock/info/concept/stock_concept_template.py](adata/stock/info/concept/stock_concept_template.py)
- [adata/stock/info/concept/stock_concept_ths.py](adata/stock/info/concept/stock_concept_ths.py)
- [adata/stock/info/stock_info.py](adata/stock/info/stock_info.py)
- [tests/adata_test/sentiment/sentiment_hot_test.py](tests/adata_test/sentiment/sentiment_hot_test.py)
- [tests/adata_test/stock/concept_test.py](tests/adata_test/stock/concept_test.py)

</details>



## Purpose and Scope

This document describes the Stock Concepts functionality in the `adata` package which allows users to:
1. Retrieve lists of all available stock concepts
2. Find which stocks belong to a specific concept (concept constituents)
3. Determine which concepts a particular stock belongs to

Stock concepts are thematic categories that group stocks based on shared characteristics, industry trends, technologies, or market focus. Examples include AI, semiconductor, blockchain, and renewable energy.

For industry classification information, see [Stock Information](#2.2).

## Concept Data Model

### Stock Concept Relationships

```mermaid
erDiagram
    "STOCK" ||--o{ "CONCEPT" : "belongs_to"
    "CONCEPT" ||--o{ "STOCK" : "contains"
    "STOCK" ||--o{ "PLATE" : "belongs_to"
    
    "STOCK" {
        string stock_code "Stock identifier"
        string short_name "Stock name"
    }
    
    "CONCEPT" {
        string concept_code "Concept identifier"
        string index_code "Index code (8xx for THS)"
        string name "Concept name"
        string source "Data provider"
        string reason "Why stock is in concept"
    }
    
    "PLATE" {
        string plate_code "Plate identifier (BKxxxx)"
        string plate_name "Plate name"
        string plate_type "Industry, Region, or Concept"
        string source "Data source"
    }
```

Sources: [adata/stock/info/concept/stock_concept_template.py:10-21]()

### Data Structures

The `StockConceptTemplate` class defines standardized column structures for concept data:

| Data Type | Column Names |
|-----------|--------------|
| Concept Codes | `concept_code`, `index_code`, `name`, `source` |
| Concept Constituents | `stock_code`, `short_name` |
| Stock Concepts | `stock_code`, `concept_code`, `name`, `source`, `reason` |
| Plate Information | `stock_code`, `plate_code`, `plate_name`, `plate_type`, `source` |

Sources: [adata/stock/info/concept/stock_concept_template.py:14-17]()

## Architecture

The stock concept functionality is implemented using the Template Method design pattern with source-specific implementations.

### Class Structure

```mermaid
classDiagram
    class "StockConceptTemplate" {
        +_CONCEPT_CONSTITUENT_COLUMNS
        +_CONCEPT_CODE_COLUMNS
        +_CONCEPT_INFO_COLUMNS
        +_PLATE_INFO_COLUMNS
    }
    
    class "StockConceptThs" {
        +all_concept_code_ths()
        +concept_constituent_ths(concept_code, name, index_code)
        +get_concept_ths(stock_code)
    }
    
    class "StockConceptEast" {
        +all_concept_code_east()
        +concept_constituent_east(concept_code)
        +get_concept_east(stock_code)
        +get_plate_east(stock_code, plate_type)
    }
    
    class "StockConceptBaidu" {
        +get_concept_baidu(stock_code)
    }
    
    class "StockConcept" {
    }
    
    "StockConceptTemplate" <|-- "StockConceptThs"
    "StockConceptTemplate" <|-- "StockConceptEast"
    "StockConceptTemplate" <|-- "StockConceptBaidu"
    "StockConceptThs" <|-- "StockConcept"
    "StockConceptEast" <|-- "StockConcept"
    "StockConceptBaidu" <|-- "StockConcept"
```

Sources: [adata/stock/info/concept/stock_concept_template.py:10-21](), [adata/stock/info/concept/stock_concept_ths.py:32-36](), [adata/stock/info/concept/stock_concept_east.py:21-28](), [adata/stock/info/concept/stock_concept_baidu.py:24-30](), [adata/stock/info/concept/stock_concept.py:18-21]()

### Data Flow

```mermaid
flowchart TD
    "Client" --> "API"["adata.stock.info API"]
    
    "API" --> "StockConcept"["StockConcept (Unified Interface)"]
    
    "StockConcept" --> "THS"["THS Implementation
    (Tonghuashun)"]
    
    "StockConcept" --> "East"["East Implementation
    (Eastmoney)"]
    
    "StockConcept" --> "Baidu"["Baidu Implementation
    (Baidu Finance)"]
    
    "THS" --> "THS_API"["THS API
    q.10jqka.com.cn"]
    
    "East" --> "East_API"["Eastmoney API
    datacenter.eastmoney.com"]
    
    "Baidu" --> "Baidu_API"["Baidu API
    finance.pae.baidu.com"]
    
    "THS_API" --> "THS_DF"["DataFrame"]
    "East_API" --> "East_DF"["DataFrame"]
    "Baidu_API" --> "Baidu_DF"["DataFrame"]
    
    "THS_DF" --> "Client"
    "East_DF" --> "Client"
    "Baidu_DF" --> "Client"
```

Sources: [adata/stock/info/concept/stock_concept.py:18-21](), [adata/stock/info/concept/stock_concept_ths.py:32-36](), [adata/stock/info/concept/stock_concept_east.py:21-28](), [adata/stock/info/concept/stock_concept_baidu.py:24-30]()

## Data Sources

### Tonghuashun (THS)

- More timely and complete concept data
- Provides detailed reasons for concept inclusion
- Uses two different types of codes:
  - **Concept codes**: Starting with '3' (e.g., 301539)
  - **Index codes**: Starting with '8' (e.g., 885403)
- Primary source URL: http://q.10jqka.com.cn/gn

Sources: [adata/stock/info/concept/stock_concept_ths.py:1-17](), [adata/stock/info/concept/stock_concept_ths.py:37-58]()

### East Money

- Widely used financial data provider
- Provides basic concept and plate information
- Uses 'BK' prefixed codes (e.g., BK0637)
- Primary source URL: https://data.eastmoney.com/bkzj/gn.html

Sources: [adata/stock/info/concept/stock_concept_east.py:1-13](), [adata/stock/info/concept/stock_concept_east.py:29-50]()

### Baidu Finance

- Alternative source for concept data
- Provides basic concept information without additional metrics
- Primary source URL: https://finance.pae.baidu.com

Sources: [adata/stock/info/concept/stock_concept_baidu.py:1-13](), [adata/stock/info/concept/stock_concept_baidu.py:32-63]()

## Usage Guide

### Retrieving All Concept Codes

To retrieve all available concept codes from a specific data source:

```python
import adata

# From Tonghuashun
concepts_ths = adata.stock.info.all_concept_code_ths()

# From East Money
concepts_east = adata.stock.info.all_concept_code_east()
```

The returned DataFrame contains:
- `concept_code`: Concept identifier
- `index_code`: Corresponding index code (for THS)
- `name`: Concept name
- `source`: Data provider

Sources: [adata/stock/info/concept/stock_concept_ths.py:37-58](), [adata/stock/info/concept/stock_concept_east.py:29-50]()

### Finding Stocks in a Concept (Constituents)

Retrieve all stocks that belong to a specific concept:

```python
import adata

# Using Tonghuashun with concept_code
stocks_by_code = adata.stock.info.concept_constituent_ths(concept_code="301539")

# Using Tonghuashun with concept name
stocks_by_name = adata.stock.info.concept_constituent_ths(name="生物医药")

# Using Tonghuashun with index_code
stocks_by_index = adata.stock.info.concept_constituent_ths(index_code="885403")

# Using East Money
stocks_east = adata.stock.info.concept_constituent_east(concept_code="BK0637")
```

The returned DataFrame contains:
- `stock_code`: Stock identifier
- `short_name`: Stock name

Sources: [adata/stock/info/concept/stock_concept_ths.py:105-125](), [adata/stock/info/concept/stock_concept_east.py:52-74]()

### Finding Concepts for a Stock

Retrieve all concepts that a specific stock belongs to:

```python
import adata

# From Tonghuashun
concepts_ths = adata.stock.info.get_concept_ths(stock_code="300033")

# From East Money
concepts_east = adata.stock.info.get_concept_east(stock_code="600138")

# From Baidu
concepts_baidu = adata.stock.info.get_concept_baidu(stock_code="600020")
```

The returned DataFrame contains:
- `stock_code`: Stock identifier
- `concept_code`: Concept identifier
- `name`: Concept name
- `reason`: Why the stock belongs to the concept (THS only)
- `source`: Data provider

Sources: [adata/stock/info/concept/stock_concept_ths.py:271-295](), [adata/stock/info/concept/stock_concept_east.py:76-109](), [adata/stock/info/concept/stock_concept_baidu.py:32-63]()

### Retrieving Plate Information

Plates are broader categorizations that include industry sectors, geographical regions, and concepts:

```python
import adata

# All plates
plates = adata.stock.info.get_plate_east(stock_code="600020")

# Industry plates only (plate_type=1)
industry_plates = adata.stock.info.get_plate_east(stock_code="600020", plate_type=1)

# Geographical plates only (plate_type=2)
region_plates = adata.stock.info.get_plate_east(stock_code="600020", plate_type=2)

# Concept plates only (plate_type=3)
concept_plates = adata.stock.info.get_plate_east(stock_code="600020", plate_type=3)
```

The returned DataFrame contains:
- `stock_code`: Stock identifier
- `plate_code`: Plate identifier
- `plate_name`: Plate name
- `plate_type`: Type of plate ('行业', '板块', or '概念')
- `source`: Data provider

Sources: [adata/stock/info/concept/stock_concept_east.py:111-140]()

## Implementation Details

### Tonghuashun (THS) Implementation

- Uses multiple endpoints to retrieve concept data
- Supports three methods of lookup: concept_code, name, and index_code
- Provides detailed reasons for concept inclusion
- Handles specific cookie requirements and rate limiting challenges
- Supports wait_time parameter to avoid request throttling

Sources: [adata/stock/info/concept/stock_concept_ths.py:37-58](), [adata/stock/info/concept/stock_concept_ths.py:105-125](), [adata/stock/info/concept/stock_concept_ths.py:126-175](), [adata/stock/info/concept/stock_concept_ths.py:177-219](), [adata/stock/info/concept/stock_concept_ths.py:221-269](), [adata/stock/info/concept/stock_concept_ths.py:271-295]()

### East Money Implementation

- Uses simpler API endpoints with fewer parameters
- Only supports concept_code for constituent lookup
- Returns less detailed concept information
- Generally more stable with fewer rate limiting issues
- Provides additional plate information with type classification

Sources: [adata/stock/info/concept/stock_concept_east.py:29-50](), [adata/stock/info/concept/stock_concept_east.py:52-74](), [adata/stock/info/concept/stock_concept_east.py:76-109](), [adata/stock/info/concept/stock_concept_east.py:111-140]()

### Baidu Implementation 

- Only provides method to retrieve concepts for a stock
- Does not include concept constituents functionality
- Uses a structured JSON response format
- Provides concept name and code, but no detailed reasoning

Sources: [adata/stock/info/concept/stock_concept_baidu.py:32-63]()

## Common Issues and Troubleshooting

### Rate Limiting

Tonghuashun (THS) frequently implements IP-based rate limiting. The package includes:
- Configurable wait_time parameter to add delays between requests
- Error handling to detect rate limit messages
- Exception raising with informative messages

Example with wait time:
```python
# Add a 500ms delay between requests
concepts = adata.stock.info.concept_constituent_ths(concept_code="301539", wait_time=500)
```

Sources: [adata/stock/info/concept/stock_concept_ths.py:144](), [adata/stock/info/concept/stock_concept_ths.py:189](), [adata/stock/info/concept/stock_concept_ths.py:241]()

### Source Differences

Different data sources may return different concepts for the same stock:
- Tonghuashun tends to have more comprehensive and current concept lists
- East Money provides additional performance metrics
- Baidu offers alternative concept categorizations

For critical applications, consider checking multiple sources and cross-referencing results.

Sources: [adata/stock/info/concept/stock_concept_ths.py:1-5](), [adata/stock/info/concept/stock_concept_east.py:1-10](), [adata/stock/info/concept/stock_concept_baidu.py:1-10]()

## Integration with Other Components

Stock concepts are closely related to other components in the `adata` package:

- **Stock Information**: Concepts are one type of stock metadata alongside codes and basic information
- **Sentiment Analysis**: Hot concept rankings are available in the sentiment module
- **Market Indices**: Concept indices track the performance of stocks in a concept

To retrieve hot concept rankings:
```python
import adata
hot_concepts = adata.sentiment.hot.hot_concept_20_ths()
```

Sources: [tests/adata_test/sentiment/sentiment_hot_test.py:34-38]()

---

# Page: Trading Calendar

# Trading Calendar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/headers/ths_headers.py](adata/common/headers/ths_headers.py)
- [adata/stock/info/trade_calendar.py](adata/stock/info/trade_calendar.py)
- [tests/adata_test/adata_test.py](tests/adata_test/adata_test.py)
- [tests/adata_test/stock/info_test.py](tests/adata_test/stock/info_test.py)
- [tests/adata_test/stock/market_concept_test.py](tests/adata_test/stock/market_concept_test.py)
- [tests/adata_test/stock/trade_calendar_test.py](tests/adata_test/stock/trade_calendar_test.py)

</details>



## Introduction

The Trading Calendar module provides functionality to retrieve and work with stock market trading calendar data for the Chinese stock market. This module is essential for financial analysis that depends on knowing which days are trading days (open market days) versus non-trading days (weekends, holidays, and other market closures).

This documentation covers the implementation, usage, and data structure of the Trading Calendar functionality in the adata package.

Sources: [adata/stock/info/trade_calendar.py:1-83]()

## Usage

The Trading Calendar can be accessed through the `adata.stock.info.trade_calendar()` function, which returns a pandas DataFrame containing the trading calendar information for a specified year.

```python
import adata

# Get trading calendar for the current year (default)
calendar = adata.stock.info.trade_calendar()

# Get trading calendar for a specific year
calendar_2024 = adata.stock.info.trade_calendar(year=2024)
```

Sources: [tests/adata_test/stock/info_test.py:29-33]()

## Data Structure

The trading calendar data is returned as a pandas DataFrame with the following columns:

| Column | Data Type | Description |
|--------|-----------|-------------|
| `trade_date` | string | The date in format `YYYY-MM-DD` |
| `trade_status` | integer | Trading status: 1 for trading days, 0 for non-trading days |
| `day_week` | integer | Day of the week (1-7, with 1 being Sunday) |

Sources: [adata/stock/info/trade_calendar.py:21-26](), [tests/adata_test/stock/trade_calendar_test.py:22-30]()

## Implementation Architecture

### Component Overview

```mermaid
flowchart TD
    subgraph "Client Interface"
        clientCode["Client Code"]
        adataAPI["adata.stock.info.trade_calendar()"]
    end
    
    subgraph "Implementation"
        tradeCalendar["TradeCalendar class"]
        calendarMethod["trade_calendar() method"]
        dataTypeMethod["_ensure_d_type() method"]
        fetchMethod["__calendar_szse() method"]
    end
    
    subgraph "Data Sources"
        cacheSource["Local Cache (CSV files)"]
        szseAPI["SZSE API"]
    end
    
    clientCode --> adataAPI
    adataAPI --> tradeCalendar
    tradeCalendar --> calendarMethod
    calendarMethod --> cacheSource
    calendarMethod --> fetchMethod
    fetchMethod --> szseAPI
    fetchMethod --> dataTypeMethod
```

Sources: [adata/stock/info/trade_calendar.py:16-83]()

### Data Acquisition Flow

```mermaid
sequenceDiagram
    participant Client
    participant TradeCalendarClass as "TradeCalendar"
    participant Cache as "Cache System"
    participant SZSE as "SZSE API"
    
    Client->>TradeCalendarClass: trade_calendar(year)
    
    Note over TradeCalendarClass: Check if year is provided
    alt year not provided
        TradeCalendarClass->>TradeCalendarClass: Get current year
    end
    
    TradeCalendarClass->>Cache: Check if year in cache
    
    alt Year is cached
        Cache-->>TradeCalendarClass: Return cached data
        TradeCalendarClass->>TradeCalendarClass: _ensure_d_type(df)
    else Year is not cached
        TradeCalendarClass->>SZSE: Request data for each month
        loop For each month 1-12
            TradeCalendarClass->>SZSE: Request month data
            SZSE-->>TradeCalendarClass: Return monthly data
            TradeCalendarClass->>TradeCalendarClass: Append to results
        end
        TradeCalendarClass->>TradeCalendarClass: Process and format data
        TradeCalendarClass->>TradeCalendarClass: _ensure_d_type(df)
    end
    
    TradeCalendarClass-->>Client: Return DataFrame
```

Sources: [adata/stock/info/trade_calendar.py:31-77]()

## Cache Mechanism

The Trading Calendar module implements a cache mechanism to improve performance and reduce the number of API calls to the exchange. The cache works as follows:

1. The system stores previously retrieved calendar data in CSV files
2. When a calendar for a specific year is requested, the system first checks if the data exists in the cache
3. If available, it loads the data from the CSV file
4. If not available, it fetches the data from the SZSE API

The cache is referenced using the `years` variable and `get_csv_path()` function from the `adata.stock.cache.calendar` module.

Sources: [adata/stock/info/trade_calendar.py:13](), [adata/stock/info/trade_calendar.py:40-44]()

## Data Source

The trading calendar data is sourced from the Shenzhen Stock Exchange (SZSE) API. If data for a requested year is not available in the cache, the system makes HTTP requests to the SZSE API for each month of the year.

API endpoint format:
```
http://www.szse.cn/api/report/exchange/onepersistenthour/monthList?month={year}-{month}
```

The system processes the API responses, extracts the trading calendar information, and combines the monthly data into a single DataFrame.

Sources: [adata/stock/info/trade_calendar.py:51-77]()

## Implementation Details

### Class Structure

```mermaid
classDiagram
    class TradeCalendar {
        -__COLUMNS: list
        -__DTYPES: dict
        +__init__()
        +trade_calendar(year=None): DataFrame
        -_ensure_d_type(df): DataFrame
        -__calendar_szse(year=None): DataFrame
    }
```

The `TradeCalendar` class consists of:

1. **Constants**:
   - `__COLUMNS`: Defines the column names for the returned DataFrame
   - `__DTYPES`: Specifies the data types for each column

2. **Public Methods**:
   - `trade_calendar(year=None)`: Main method to retrieve trading calendar data

3. **Private Methods**:
   - `_ensure_d_type(df)`: Ensures the DataFrame has the correct data types
   - `__calendar_szse(year=None)`: Fetches trading calendar data from SZSE API

Sources: [adata/stock/info/trade_calendar.py:16-77]()

## Error Handling and Data Validation

The module includes several mechanisms to ensure data integrity:

1. The system checks for valid HTTP responses (status code 200) when fetching data from the SZSE API
2. If the API request fails for a specific month, the system continues with the next month
3. If the result is empty, the system breaks out of the loop
4. The `_ensure_d_type` method ensures consistent data types for all columns

The comprehensive test suite validates:
- Data structure (required columns and correct data types)
- Data values (valid ranges for trade_status and day_week)
- Date format and year consistency

Sources: [adata/stock/info/trade_calendar.py:46-77](), [tests/adata_test/stock/trade_calendar_test.py:13-47]()

## Integration with Other Modules

The Trading Calendar is part of the Stock Information module and is used by other modules in the adata package for date-aware analysis, including:

1. **Sentiment Analysis**: For north flow data processing that depends on trading dates
2. **Market Data**: For retrieving historical market data on valid trading days
3. **Financial Data**: For aligning financial reporting dates with trading days

Sources: [tests/adata_test/stock/info_test.py:29-33]()

---

# Page: Financial Data

# Financial Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/bond/info/bond_code.py](adata/bond/info/bond_code.py)
- [adata/common/utils/code_utils.py](adata/common/utils/code_utils.py)
- [adata/stock/finance/core.py](adata/stock/finance/core.py)

</details>



## Purpose and Scope

This page documents the financial data functionality within the adata package. The financial data component provides access to core financial metrics for stocks, allowing users to retrieve and analyze fundamental financial indicators. This module is an essential part of the Stock Data subsystem, focusing specifically on the financial performance aspects of stocks.

For information about stock market prices and trading data, see [Market Data](#2.1). For stock metadata and reference information, see [Stock Information](#2.2).

## Overview of Financial Data Components

The financial data module currently provides access to core financial metrics for individual stocks. The implementation fetches data from external financial data providers and standardizes it into a consistent format for analysis.

```mermaid
graph TD
    subgraph "Financial Data Components"
        direction TB
        coreFinance["Core Financial Metrics<br>✓ Implemented"]
        dividend["Dividend Data<br>◯ Planned"]
    end
    
    subgraph "Related Components"
        stockCode["Stock Codes<br>(from Stock Information)"]
        marketData["Market Data"]
    end
    
    coreFinance --> stockCode
    dividend -.-> stockCode
    coreFinance -.-> marketData
```

Sources: [adata/stock/finance/core.py:1-104]()

## Core Financial Metrics

The core financial metrics component provides comprehensive financial indicators for stocks, including profitability ratios, growth rates, and balance sheet metrics. These are essential for fundamental analysis of a company's financial health and performance.

### Available Metrics

The financial metrics are organized into several categories:

| Category | Metrics | Description |
|----------|---------|-------------|
| Per Share Indicators | EPS (basic/diluted), Net Asset Value per Share, etc. | Financial performance on a per-share basis |
| Profitability | Revenue, Gross Profit, Net Profit | Company's ability to generate earnings |
| Growth | YoY Growth, QoQ Growth | Indicating financial performance trends |
| Return Ratios | ROE, ROA | Efficiency of capital utilization |
| Margin Ratios | Gross Margin, Net Margin | Profitability relative to revenue |
| Operational Efficiency | Asset Turnover, Inventory Turnover | Efficiency of business operations |
| Liquidity | Current Ratio, Quick Ratio | Short-term financial health |
| Solvency | Asset-Liability Ratio, Equity Ratio | Long-term financial stability |

Sources: [adata/stock/finance/core.py:45-95]()

### Data Structure

Financial metrics are returned as a pandas DataFrame with the following key columns:

```mermaid
classDiagram
    class CoreFinancialMetrics {
        stock_code: String
        short_name: String
        report_date: Date
        report_type: String
        notice_date: Date
        
        basic_eps: Float
        diluted_eps: Float
        net_asset_ps: Float
        
        total_rev: Float
        gross_profit: Float
        net_profit_attr_sh: Float
        
        total_rev_yoy_gr: Float
        net_profit_yoy_gr: Float
        
        roe_wtd: Float
        roa_wtd: Float
        gross_margin: Float
        net_margin: Float
        
        curr_ratio: Float
        quick_ratio: Float
        asset_liab_ratio: Float
        
        inv_turn_days: Float
        acct_recv_turn_days: Float
    }
```

Sources: [adata/stock/finance/core.py:45-95]()

## Data Acquisition Flow

The financial data component leverages the East Money financial data service to retrieve core financial metrics. The data acquisition process follows these steps:

```mermaid
flowchart TD
    client["Client Code"] --> Core["Core Class"]
    Core --> get_core_index["get_core_index()"]
    get_core_index --> core_index_east["__core_index_east()"]
    
    subgraph "Data Acquisition and Processing"
        core_index_east --> format_code["Format Stock Code"]
        format_code --> api_request["Request Financial Data<br>(Multiple Report Types)"]
        api_request --> parse_json["Parse JSON Response"]
        parse_json --> transform["Transform Data"]
        transform --> clean["Clean and Format Data"]
    end
    
    format_code -.-> code_utils["code_utils.compile_exchange_by_stock_code()"]
    
    clean --> result["Return DataFrame"]
```

Sources: [adata/stock/finance/core.py:20-100](), [adata/common/utils/code_utils.py:22-28]()

## Usage

### Retrieving Core Financial Metrics

To retrieve core financial metrics for a stock:

```python
from adata.stock.finance.core import Core

# Initialize the Core class
finance = Core()

# Get financial metrics for a stock using its code
df = finance.get_core_index(stock_code='300059')

# Display the results
print(df)
```

The result will be a pandas DataFrame containing financial metrics for the specified stock, including data from annual, semi-annual, and quarterly reports.

Sources: [adata/stock/finance/core.py:20-22](), [adata/stock/finance/core.py:103-104]()

## Technical Implementation

The financial data functionality is implemented in the `Core` class, which provides a high-level interface for retrieving financial data. The implementation details involve:

```mermaid
classDiagram
    class Core {
        +get_core_index(stock_code) DataFrame
        -__core_index_east(stock_code) DataFrame
    }
    
    class requests {
        +request(method, url, timeout)
    }
    
    class code_utils {
        +compile_exchange_by_stock_code(stock_code) String
    }
    
    Core --> requests: Uses
    Core --> code_utils: Uses
```

### Key Implementation Details

1. The `get_core_index` method is the public interface for retrieving financial data
2. The private `__core_index_east` method handles the actual data retrieval from East Money
3. The implementation:
   - Formats the stock code with exchange suffix
   - Queries data for multiple report types (annual, semi-annual, quarterly)
   - Transforms the response into a standardized format
   - Renames columns to more intuitive English names
   - Converts date strings to datetime objects and reformats them
   - Sorts results by report date

Sources: [adata/stock/finance/core.py:16-100](), [adata/common/utils/code_utils.py:22-28]()

## Data Source Integration

The financial data component currently uses East Money (东方财富) as its primary data source. The integration uses direct API requests to East Money's datacenter endpoints.

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Core as Core Class
    participant Utils as Code Utils
    participant EastMoney as East Money API

    Client->>Core: get_core_index(stock_code)
    Core->>Utils: compile_exchange_by_stock_code(stock_code)
    Utils-->>Core: formatted_code
    
    loop For each report type (Annual, Semi-annual, Q1, Q3)
        Core->>EastMoney: HTTP GET Request
        EastMoney-->>Core: JSON Response
        Core->>Core: Parse and accumulate data
    end
    
    Core->>Core: Rename columns and clean data
    Core-->>Client: Return DataFrame
```

The URL used for data retrieval points to East Money's datacenter API:
```
https://datacenter.eastmoney.com/securities/api/data/get?type=RPT_F10_FINANCE_MAINFINADATA
```

Sources: [adata/stock/finance/core.py:32-36]()

## Data Model

The financial data returned by the core metrics functionality follows a consistent schema with standardized column names:

| Original Column | Standardized Column | Description |
|-----------------|---------------------|-------------|
| EPSJB | basic_eps | Basic Earnings Per Share |
| TOTALOPERATEREVE | total_rev | Total Operating Revenue |
| PARENTNETPROFIT | net_profit_attr_sh | Net Profit Attributable to Shareholders |
| ROEJQ | roe_wtd | Weighted Return on Equity |
| ZZCJLL | roa_wtd | Return on Assets |
| XSMLL | gross_margin | Gross Profit Margin |
| XSJLL | net_margin | Net Profit Margin |
| LD | curr_ratio | Current Ratio |
| SD | quick_ratio | Quick Ratio |
| ZCFZL | asset_liab_ratio | Asset-Liability Ratio |
| CHZZTS | inv_turn_days | Inventory Turnover Days |
| YSZKZZTS | acct_recv_turn_days | Accounts Receivable Turnover Days |

Sources: [adata/stock/finance/core.py:45-95]()

## Future Enhancements

While the current implementation focuses on core financial metrics, there are plans to expand the financial data functionality to include:

1. Dividend data
2. Cash flow statements
3. Income statements
4. Balance sheets
5. Financial ratio analysis

These enhancements will provide a more comprehensive set of financial data for in-depth fundamental analysis.

---

# Page: Fund and ETF Data

# Fund and ETF Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/exception/exception_msg.py](adata/common/exception/exception_msg.py)
- [adata/common/js/hexin.js](adata/common/js/hexin.js)
- [adata/fund/__init__.py](adata/fund/__init__.py)
- [adata/fund/cache/__init__.py](adata/fund/cache/__init__.py)
- [adata/fund/info/fund_info.py](adata/fund/info/fund_info.py)
- [adata/fund/market/__init__.py](adata/fund/market/__init__.py)
- [adata/fund/market/etf_market_template.py](adata/fund/market/etf_market_template.py)
- [adata/fund/market/etf_market_ths.py](adata/fund/market/etf_market_ths.py)
- [adata/stock/cache/calendar/2024.csv](adata/stock/cache/calendar/2024.csv)
- [tests/adata_test/fund/fund_test.py](tests/adata_test/fund/fund_test.py)
- [tests/adata_test/sentiment/sentiment_north_test.py](tests/adata_test/sentiment/sentiment_north_test.py)

</details>



The Fund and ETF Data module in the `adata` package provides comprehensive access to exchange-traded fund (ETF) information and market data from Chinese financial markets. This module enables users to retrieve both static fund information (such as fund codes and names) and dynamic market data (historical prices, intraday data, and real-time quotes).

## Module Structure and Architecture

The Fund and ETF Data functionality is organized into two main components:

```mermaid
graph TD
    Client["Client Code"] --> FundModule["adata.fund"]
    
    subgraph "Fund Module Components"
        FundModule --> InfoModule["adata.fund.info"]
        InfoModule --> InfoAPI["all_etf_exchange_traded_info()"]
        
        FundModule --> MarketModule["adata.fund.market"]
        MarketModule --> HistoricalAPI["get_market_etf()"]
        MarketModule --> MinuteAPI["get_market_etf_min()"]
        MarketModule --> CurrentAPI["get_market_etf_current()"]
    end
    
    subgraph "Internal Implementation"
        InfoAPI --> FundInfoClass["FundInfo Class"]
        HistoricalAPI --> ETFMarketClass["ETFMarket Class"]
        MinuteAPI --> ETFMarketClass
        CurrentAPI --> ETFMarketClass
        
        FundInfoClass --> EastmoneyImpl["Eastmoney Implementation"]
        FundInfoClass --> THSInfoImpl["Tonghuashun Implementation"]
        
        ETFMarketClass --> THSMarketImpl["ETFMarketThs Class"]
    end
    
    subgraph "Data Sources"
        EastmoneyImpl --> EastmoneyAPI["Eastmoney API"]
        THSInfoImpl --> THSAPI["Tonghuashun API"]
        THSMarketImpl --> THSAPI
    end
```

The module leverages multiple data sources for redundancy and reliability:
- Eastmoney (东方财富): Primary source for ETF information
- Tonghuashun (同花顺): Used for both ETF information and market data

Sources: [adata/fund/__init__.py:8-20](), [adata/fund/market/__init__.py:1-25]()

## Fund Information (adata.fund.info)

The Fund Information component provides access to static information about exchange-traded funds.

### API Reference

```python
adata.fund.info.all_etf_exchange_traded_info(wait_time=None)
```

**Parameters:**
- `wait_time`: Optional wait time between API requests (to avoid rate limiting)

**Returns:**
- DataFrame with ETF information containing:
  - `fund_code`: ETF code
  - `short_name`: ETF short name
  - `net_value`: Latest net value

### Implementation Details

The fund information component is implemented in the `FundInfo` class, which provides methods to retrieve ETF information from multiple sources:

```mermaid
classDiagram
    class FundInfo {
        +__ETF_INFO_COLUMNS
        +all_etf_exchange_traded_info(wait_time)
        -__all_etf_exchange_traded_info_ths(wait_time)
        -__all_etf_exchange_traded_info_east(wait_time)
    }
    
    FundInfo --> "EastmoneyAPI" : "Primary Data Source"
    FundInfo --> "TonghuashunAPI" : "Fallback Data Source"
```

The implementation primarily uses Eastmoney as the data source, with Tonghuashun available as a fallback option. The East implementation handles pagination to retrieve the complete list of available ETFs.

Sources: [adata/fund/info/fund_info.py:21-113]()

## ETF Market Data (adata.fund.market)

The ETF Market Data component provides access to dynamic market data for ETFs, including historical prices, intraday data, and real-time quotes.

### API Reference

#### Historical K-line Data

```python
adata.fund.market.get_market_etf(fund_code='512880', k_type=1, start_date='', end_date='')
```

**Parameters:**
- `fund_code`: ETF code (default: '512880' - 证券ETF)
- `k_type`: K-line type (1: daily, 2: weekly, 3: monthly)
- `start_date`: Start date (format: 'YYYY-MM-DD')
- `end_date`: End date (format: 'YYYY-MM-DD')

**Returns:**
- DataFrame with historical K-line data

#### Intraday Minute-level Data

```python
adata.fund.market.get_market_etf_min(fund_code='512880')
```

**Parameters:**
- `fund_code`: ETF code (default: '512880')

**Returns:**
- DataFrame with minute-level data for the current trading day

#### Current Market Data

```python
adata.fund.market.get_market_etf_current(fund_code='512880', k_type=1)
```

**Parameters:**
- `fund_code`: ETF code (default: '512880')
- `k_type`: K-line type (1: daily, 2: weekly, 3: monthly)

**Returns:**
- DataFrame with current market data

### Data Templates and Structures

The ETF market data module uses standardized template structures for different types of data:

```mermaid
classDiagram
    class ETFMarketTemplate {
        +_MARKET_COLUMNS
        +_MARKET_ETF_MIN_COLUMNS
        +_MARKET_ETF_CURRENT_COLUMNS
    }
    
    class ETFMarketThs {
        +get_market_etf_ths(fund_code, k_type, start_date, end_date)
        +get_market_etf_min_ths(fund_code)
        +get_market_etf_current_ths(fund_code, k_type)
    }
    
    ETFMarketTemplate <|-- ETFMarketThs
```

#### Historical K-line Data Columns (`_MARKET_COLUMNS`)

```
['fund_code', 'trade_time', 'trade_date', 'open', 'high', 'low', 'close', 'volume', 'amount', 'change', 'change_pct']
```

#### Minute-level Data Columns (`_MARKET_ETF_MIN_COLUMNS`)

```
['fund_code', 'trade_time', 'trade_date', 'price', 'avg_price', 'volume', 'amount', 'change', 'change_pct']
```

#### Current Market Data Columns (`_MARKET_ETF_CURRENT_COLUMNS`)

```
['fund_code', 'trade_time', 'trade_date', 'open', 'high', 'low', 'price', 'volume', 'amount', 'change', 'change_pct']
```

Sources: [adata/fund/market/etf_market_template.py:1-16](), [adata/fund/market/etf_market_ths.py:19-150]()

### Implementation Process

The ETF market data functionality is implemented using the Tonghuashun (同花顺) data source:

```mermaid
sequenceDiagram
    participant Client
    participant ETFMarket as "adata.fund.market"
    participant ETFMarketThs
    participant THS as "Tonghuashun API"
    
    Client->>ETFMarket: get_market_etf()
    ETFMarket->>ETFMarketThs: get_market_etf_ths()
    
    ETFMarketThs->>ETFMarketThs: Parameter Validation
    ETFMarketThs->>THS: HTTP Request
    
    THS-->>ETFMarketThs: Raw JSON Data
    
    ETFMarketThs->>ETFMarketThs: Parse JSON
    ETFMarketThs->>ETFMarketThs: Extract Data Points
    ETFMarketThs->>ETFMarketThs: Create DataFrame
    ETFMarketThs->>ETFMarketThs: Format Date/Time
    ETFMarketThs->>ETFMarketThs: Calculate Derived Metrics
    ETFMarketThs->>ETFMarketThs: Clean Data (Replace NaN)
    ETFMarketThs->>ETFMarketThs: Filter by Date Range
    
    ETFMarketThs-->>ETFMarket: Formatted DataFrame
    ETFMarket-->>Client: Final DataFrame
```

The implementation includes extensive data processing steps:
- JSON parsing and data extraction
- Date and time formatting
- Type conversion for numeric fields
- Calculation of derived metrics (change, change_pct)
- Data cleaning (replacing NaN values, etc.)
- Date range filtering

Sources: [adata/fund/market/etf_market_ths.py:24-71](), [adata/fund/market/etf_market_ths.py:73-110](), [adata/fund/market/etf_market_ths.py:112-150]()

## Error Handling

The module includes robust error handling, particularly for Tonghuashun API restrictions:

```python
if THS_IP_LIMIT_RES in text:
    return Exception(THS_IP_LIMIT_MSG)
```

Common errors include:
- IP rate limiting from data sources
- Server unavailability
- Invalid fund codes

Sources: [adata/fund/market/etf_market_ths.py:43-44](), [adata/common/exception/exception_msg.py:9-12]()

## Data Models

The following table summarizes the key data models used in the Fund and ETF Data module:

| Data Type | Key Columns | Description |
|-----------|-------------|-------------|
| ETF Information | `fund_code`, `short_name`, `net_value` | Static information about ETFs |
| Historical K-line | `fund_code`, `trade_date`, `open`, `high`, `low`, `close`, `volume`, `amount`, `change`, `change_pct` | Daily/weekly/monthly OHLC price data |
| Minute-level | `fund_code`, `trade_time`, `trade_date`, `price`, `avg_price`, `volume`, `amount`, `change`, `change_pct` | Intraday minute-by-minute price data |
| Current Data | `fund_code`, `trade_time`, `trade_date`, `open`, `high`, `low`, `price`, `volume`, `amount`, `change`, `change_pct` | Real-time current market data |

## Usage Examples

### Retrieving ETF Information

```python
import adata

# Get all ETF information
etf_info = adata.fund.info.all_etf_exchange_traded_info()
print(etf_info)
```

### Retrieving ETF Market Data

```python
import adata

# Get historical K-line data for an ETF
market_data = adata.fund.market.get_market_etf(
    fund_code='512880',  # 证券ETF
    start_date='2023-01-01'
)
print(market_data)

# Get minute-level data for an ETF
minute_data = adata.fund.market.get_market_etf_min(fund_code='512880')
print(minute_data)

# Get current market data for an ETF
current_data = adata.fund.market.get_market_etf_current(fund_code='512880')
print(current_data)
```

Sources: [tests/adata_test/fund/fund_test.py:22-44]()

---

# Page: Fund Information

# Fund Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/exception/exception_msg.py](adata/common/exception/exception_msg.py)
- [adata/common/js/hexin.js](adata/common/js/hexin.js)
- [adata/fund/cache/__init__.py](adata/fund/cache/__init__.py)
- [adata/fund/info/fund_info.py](adata/fund/info/fund_info.py)
- [tests/adata_test/sentiment/sentiment_north_test.py](tests/adata_test/sentiment/sentiment_north_test.py)

</details>



This document provides technical details on the Fund Information module within adata. This module offers functionality for retrieving information about funds, particularly Exchange-Traded Funds (ETFs) traded on Chinese exchanges. For ETF market data, see [ETF Market Data](#3.2).

## Class Overview

The primary class in this module is `FundInfo`, which provides methods to retrieve ETF information from Chinese financial data providers.

```mermaid
classDiagram
    class BaseThs {
        +wencai_hexin_v(): string
    }
    
    class FundInfo {
        -__ETF_INFO_COLUMNS: list
        +__init__()
        +all_etf_exchange_traded_info(wait_time): DataFrame
        -__all_etf_exchange_traded_info_ths(wait_time): DataFrame
        -__all_etf_exchange_traded_info_east(wait_time): DataFrame
    }
    
    BaseThs <|-- FundInfo
```

Sources: [adata/fund/info/fund_info.py:21-30]()

The `FundInfo` class inherits from `BaseThs`, a base class that provides functionality for interacting with Tonghuashun (THS) data sources, including the `wencai_hexin_v()` method which is needed for authentication with THS APIs.

## ETF Information Retrieval

The main method provided by the `FundInfo` class is `all_etf_exchange_traded_info()`, which returns information about all ETFs traded on exchanges ("场内" in Chinese).

### Method Signature

```python
def all_etf_exchange_traded_info(self, wait_time=None):
    """
    获取所有etl（场内）的信息
    :return: ['fund_code', 'short_name', 'net_value']
    fund_code: 基金代码
    short_name: 简称
    net_value: 最新净值
    """
```

Sources: [adata/fund/info/fund_info.py:30-38]()

### Data Flow

```mermaid
flowchart LR
    Client["Client Code"] --> FundInfo["FundInfo.all_etf_exchange_traded_info()"]
    
    subgraph "Implementation Methods"
        East["__all_etf_exchange_traded_info_east()"]
        THS["__all_etf_exchange_traded_info_ths()"]
    end
    
    FundInfo --> East
    FundInfo -.-> THS
    
    subgraph "Data Sources"
        EastAPI["Eastmoney API
        http://push2.eastmoney.com/"]
        THSAPI["Tonghuashun API
        http://www.iwencai.com/"]
    end
    
    East --> EastAPI
    THS --> THSAPI
    
    EastAPI --> JSON["JSON Response"]
    THSAPI --> JSON
    
    JSON --> Parse["Parse JSON"]
    Parse --> DataFrame["pandas DataFrame
    (fund_code, short_name, net_value)"]
```

Sources: [adata/fund/info/fund_info.py:30-39](), [adata/fund/info/fund_info.py:91-113]()

## ETF Data Structure

The ETF information is returned as a pandas DataFrame with the following structure:

| Column | Description | Type |
|--------|-------------|------|
| fund_code | Fund identifier | string |
| short_name | Fund name | string |
| net_value | Latest net value | float |

These columns are defined in the `__ETF_INFO_COLUMNS` class variable:

```mermaid
classDiagram
    class ETFDataFrame {
        +fund_code: string
        +short_name: string
        +net_value: float
    }
```

Sources: [adata/fund/info/fund_info.py:25]()

## Data Source Implementations

The `FundInfo` class can retrieve data from two different sources, with Eastmoney being the primary source currently in use.

### Eastmoney Implementation

The `__all_etf_exchange_traded_info_east()` method fetches data from Eastmoney's API:

```python
def __all_etf_exchange_traded_info_east(self, wait_time):
    """
    http://68.push2.eastmoney.com/api/qt/clist/get?cb=jQuery1124047482019788167995_1690884441114&pn=1&pz=500&po=1&np=1&ut=bd1d9ddb04089700cf9c27f6f7426281&fltt=2&invt=2&wbp2u=|0|0|0|web&fid=f3&fs=b:MK0021,b:MK0022,b:MK0023,b:MK0024&fields=f12,f14,f2&_=1690884441121
    :param wait_time: 等待时间
    :return:
    """
```

Key characteristics:
- Uses HTTP GET requests
- Paginates through results (50 items per page)
- Extracts fund code, short name, and net value from JSON responses
- Currently the active implementation

Sources: [adata/fund/info/fund_info.py:91-113]()

### Tonghuashun Implementation

The `__all_etf_exchange_traded_info_ths()` method fetches data from Tonghuashun's API:

```python
def __all_etf_exchange_traded_info_ths(self, wait_time):
    """
    http://www.iwencai.com/customized/chart/get-robot-data
    """
```

Key characteristics:
- Uses HTTP POST requests
- Requires special headers with a "hexin-v" token
- Handles pagination (100 items per page)
- Includes IP limitation detection
- Returns more detailed data including exchange and net value date
- Currently available but not used as the default implementation

Sources: [adata/fund/info/fund_info.py:40-89]()

## Error Handling

The module implements several error handling mechanisms:

```mermaid
flowchart TD
    Request["API Request"] --> Response{"Response Code?"}
    Response -->|200| CheckLimit{"IP Limited?"}
    Response -->|Non-200| EmptyDF["Return Empty DataFrame"]
    
    CheckLimit -->|Yes| Exception["Raise IP Limit Exception"]
    CheckLimit -->|No| ParseData["Parse Data"]
    
    ParseData --> ReturnDF["Return DataFrame"]
```

For Tonghuashun API, the code checks for IP limitations with a specific detection pattern:

```python
if THS_IP_LIMIT_RES in text:
    return Exception(THS_IP_LIMIT_MSG)
```

Where the constants are defined as:
```python
THS_IP_LIMIT_RES = '<h1>Nginx forbidden.</h1>'
THS_IP_LIMIT_MSG = "ths流量防控：当前ip被限制，请降低请求频率或更换ip或使用代理设置，勿使用国外ip！！！"
```

Sources: [adata/fund/info/fund_info.py:66-67](), [adata/common/exception/exception_msg.py:9-12]()

## Usage Examples

Here's how to use the `FundInfo` class to retrieve ETF information:

```python
# Import the FundInfo class
from adata.fund.info.fund_info import FundInfo

# Create an instance of FundInfo
fund_info = FundInfo()

# Retrieve all exchange-traded ETF information
etf_info = fund_info.all_etf_exchange_traded_info()

# Display the first few rows
print(etf_info.head())

# Filter ETFs by name
filtered_etfs = etf_info[etf_info['short_name'].str.contains('创业板')]
print(filtered_etfs)
```

It can also be accessed through the adata package API:

```python
import adata

# Retrieve all exchange-traded ETF information
etf_info = adata.fund.info.all_etf_exchange_traded_info()
```

Sources: [adata/fund/info/fund_info.py:116-117]()

---

# Page: ETF Market Data

# ETF Market Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/fund/__init__.py](adata/fund/__init__.py)
- [adata/fund/market/__init__.py](adata/fund/market/__init__.py)
- [adata/fund/market/etf_market.py](adata/fund/market/etf_market.py)
- [adata/fund/market/etf_market_template.py](adata/fund/market/etf_market_template.py)
- [adata/fund/market/etf_market_ths.py](adata/fund/market/etf_market_ths.py)
- [adata/stock/cache/calendar/2024.csv](adata/stock/cache/calendar/2024.csv)
- [adata/stock/info/stock_code.py](adata/stock/info/stock_code.py)
- [tests/adata_test/fund/fund_test.py](tests/adata_test/fund/fund_test.py)
- [tests/other/core_test.py](tests/other/core_test.py)

</details>



## Purpose and Scope

This document covers the functionality and implementation of Exchange-Traded Fund (ETF) market data retrieval in the adata package. The ETF Market Data module provides methods to access historical, intraday, and real-time market data for ETFs traded on Chinese stock exchanges. For information about fund metadata and static information, see [Fund Information](#3.1).

## Overview

The ETF Market Data module allows users to retrieve various types of market data for ETFs, including:

1. Historical daily/weekly/monthly K-line data
2. Intraday minute-level data
3. Real-time market quotes

All data is returned in standardized pandas DataFrame format with consistent column structures.

```mermaid
graph TD
    subgraph "ETF Market Data Architecture"
        Client["Client Code"] --> ETFMarket["ETFMarket<br>Facade Class"]
        ETFMarket --> ETFMarketThs["ETFMarketThs<br>THS Data Source"]
        ETFMarketThs --> THS_API["THS API<br>Tonghuashun<br>External Data Source"]
        
        ETFMarket -.implements.-> ETFMarketTemplate["ETFMarketTemplate<br>Standard Columns"]
        ETFMarketThs -.implements.-> ETFMarketTemplate
        ETFMarketThs -.inherits.-> BaseThs["BaseThs<br>Common THS Functionality"]
    end
```

Sources: [adata/fund/market/etf_market.py](), [adata/fund/market/etf_market_ths.py](), [adata/fund/market/etf_market_template.py]()

## Key Classes and Components

### Class Hierarchy

The ETF market data implementation follows the Template Method pattern with a clear separation between interface and implementation:

```mermaid
classDiagram
    class ETFMarketTemplate {
        <<abstract>>
        +_MARKET_COLUMNS
        +_MARKET_ETF_MIN_COLUMNS
        +_MARKET_ETF_CURRENT_COLUMNS
    }
    
    class ETFMarketThs {
        +get_market_etf_ths()
        +get_market_etf_min_ths()
        +get_market_etf_current_ths()
    }
    
    class BaseThs {
        <<abstract>>
        +_get_text()
    }
    
    class ETFMarket {
        -ths: ETFMarketThs
        +get_market_etf()
        +get_market_etf_min()
        +get_market_etf_current()
    }
    
    ETFMarketTemplate <|-- ETFMarketThs
    BaseThs <|-- ETFMarketThs
    ETFMarket o-- ETFMarketThs
```

Sources: [adata/fund/market/etf_market.py](), [adata/fund/market/etf_market_ths.py](), [adata/fund/market/etf_market_template.py]()

### Components Description

1. **ETFMarketTemplate**: Abstract base class that defines standard column structures for different types of ETF market data.
   
2. **ETFMarketThs**: Implementation class that retrieves ETF market data from Tonghuashun (THS) data source.
   
3. **ETFMarket**: Facade class that simplifies access to ETF market data, currently using only the THS implementation.

## Standard Data Structures

The module defines consistent column structures for different types of ETF market data:

### Historical K-line Data Columns

```
_MARKET_COLUMNS = ['fund_code', 'trade_time', 'trade_date', 'open', 'high', 'low', 'close', 'volume', 'amount', 'change', 'change_pct']
```

### Intraday Minute-level Data Columns

```
_MARKET_ETF_MIN_COLUMNS = ['fund_code', 'trade_time', 'trade_date', 'price', 'avg_price', 'volume', 'amount', 'change', 'change_pct']
```

### Real-time Market Data Columns

```
_MARKET_ETF_CURRENT_COLUMNS = ['fund_code', 'trade_time', 'trade_date', 'open', 'high', 'low', 'price', 'volume', 'amount', 'change', 'change_pct']
```

Sources: [adata/fund/market/etf_market_template.py:11-16]()

## API Reference

### Historical Data

```python
get_market_etf(fund_code: str = '512880', k_type: int = 1, start_date='', end_date='')
```

Retrieves historical ETF market data with the following parameters:
- `fund_code`: ETF code, default is '512880' (The CSI 300 ETF)
- `k_type`: K-line type (1: Daily, 2: Weekly, 3: Monthly), default is 1
- `start_date`: Start date in 'YYYY-MM-DD' format, optional
- `end_date`: End date in 'YYYY-MM-DD' format, optional

Returns a DataFrame with historical prices, volumes, and amounts.

Sources: [adata/fund/market/etf_market.py:18-30]()

### Intraday Data

```python
get_market_etf_min(fund_code='512880')
```

Retrieves minute-level ETF market data for the current trading day.
- `fund_code`: ETF code, default is '512880'

Returns a DataFrame with intraday price, volume, and amount data.

Sources: [adata/fund/market/etf_market.py:32-39]()

### Real-time Data

```python
get_market_etf_current(fund_code: str = '512880', k_type: int = 1)
```

Retrieves real-time market data for the specified ETF.
- `fund_code`: ETF code, default is '512880'
- `k_type`: K-line context type, default is 1 (Daily)

Returns a DataFrame with current market data including open, high, low, current price, etc.

Sources: [adata/fund/market/etf_market.py:41-53]()

## Implementation Details

### Data Source

Currently, the module retrieves data exclusively from Tonghuashun (THS), a major financial data provider in China. The implementation in `ETFMarketThs` calls the following THS API endpoints:

1. Historical data: `http://d.10jqka.com.cn/v6/line/hs_{fund_code}/{k_type - 1}1/last36000.js`
2. Intraday data: `http://d.10jqka.com.cn/v6/time/hs_{fund_code}/last.js`
3. Real-time data: `http://d.10jqka.com.cn/v6/line/hs_{fund_code}/{k_type - 1}1/today.js`

The module handles THS-specific data formats and transforms them into standardized DataFrames.

Sources: [adata/fund/market/etf_market_ths.py:40-40](), [adata/fund/market/etf_market_ths.py:84-84](), [adata/fund/market/etf_market_ths.py:131-131]()

### Error Handling

The implementation incorporates error handling for IP limitations from the THS service. When an IP limit is detected, the method returns an Exception with a descriptive message.

```python
if THS_IP_LIMIT_RES in text:
    return Exception(THS_IP_LIMIT_MSG)
```

Sources: [adata/fund/market/etf_market_ths.py:43-44](), [adata/fund/market/etf_market_ths.py:86-87](), [adata/fund/market/etf_market_ths.py:134-135]()

## Data Flow

The following diagram illustrates the data retrieval and transformation flow:

```mermaid
sequenceDiagram
    participant Client
    participant ETFMarket
    participant ETFMarketThs
    participant THSExternalAPI
    
    Client->>ETFMarket: get_market_etf(fund_code, k_type, start_date, end_date)
    ETFMarket->>ETFMarketThs: get_market_etf_ths(fund_code, k_type, start_date, end_date)
    ETFMarketThs->>THSExternalAPI: Request historical data
    THSExternalAPI-->>ETFMarketThs: Raw JSON response
    ETFMarketThs->>ETFMarketThs: Parse JSON
    ETFMarketThs->>ETFMarketThs: Create DataFrame
    ETFMarketThs->>ETFMarketThs: Clean and transform data
    ETFMarketThs->>ETFMarketThs: Filter by date range
    ETFMarketThs-->>ETFMarket: Standardized DataFrame
    ETFMarket-->>Client: Final DataFrame
```

Sources: [adata/fund/market/etf_market.py:18-30](), [adata/fund/market/etf_market_ths.py:24-71]()

## Usage Example

```python
import adata

# Get historical daily ETF market data for the CSI 300 ETF (512880) since 2024-01-01
historical_data = adata.fund.market.get_market_etf(fund_code='512880', start_date='2024-01-01')

# Get intraday minute-level data for the current trading day
intraday_data = adata.fund.market.get_market_etf_min(fund_code='512880')

# Get real-time market data
current_data = adata.fund.market.get_market_etf_current(fund_code='512880')
```

Sources: [tests/adata_test/fund/fund_test.py:28-44]()

## Data Sample Structure

Below is a typical structure of the historical ETF market data:

| fund_code | trade_time           | trade_date | open    | high    | low     | close   | volume     | amount          | change  | change_pct |
|-----------|----------------------|------------|---------|---------|---------|---------|------------|-----------------|---------|------------|
| 512880    | 2024-04-17 00:00:00  | 2024-04-17 | 0.810   | 0.827   | 0.806   | 0.825   | 1336243640 | 1092886150.000  | 0.015   | 1.85       |
| 512880    | 2024-04-16 00:00:00  | 2024-04-16 | 0.799   | 0.810   | 0.798   | 0.810   | 742563420  | 598876543.000   | 0.011   | 1.38       |
| ...       | ...                  | ...        | ...     | ...     | ...     | ...     | ...        | ...             | ...     | ...        |

Sources: [adata/fund/market/etf_market_ths.py:52-57]()

## Integration with Fund Module

The ETF Market Data functionality is integrated into the overall fund module structure:

```mermaid
graph TD
    subgraph "adata Package Structure"
        fundModule["fund Module"]
        fundInfo["fund.info<br>Static Fund Data"]
        fundMarket["fund.market<br>ETF Market Data"]
        
        fundModule --- fundInfo
        fundModule --- fundMarket
        
        client["Client Code"] --> fundModule
    end
```

Sources: [adata/fund/__init__.py:13-20](), [adata/fund/market/__init__.py:15-24]()

## Technical Notes

1. All data retrieval is currently dependent on Tonghuashun (THS) as the data source.
2. Volume is reported in shares (not lots).
3. Amount is reported in Chinese Yuan (CNY).
4. The module handles data formatting and cleaning internally, including:
   - Date/time formatting
   - Calculating change and change percentage
   - Rounding to 3 decimal places
   - Handling missing values

Sources: [adata/fund/market/etf_market_ths.py:57-66](), [adata/fund/market/etf_market_ths.py:97-109]()

---

# Page: Bond Data

# Bond Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/bond/info/bond_code.py](adata/bond/info/bond_code.py)
- [adata/common/utils/code_utils.py](adata/common/utils/code_utils.py)
- [adata/stock/finance/core.py](adata/stock/finance/core.py)

</details>



This document outlines the bond data functionality within the adata package. The Bond Module provides capabilities to retrieve and analyze bond-related data, currently focusing on convertible bonds. It integrates with external data sources to deliver comprehensive bond information.

## Overview

The Bond Module is part of the adata ecosystem, connecting primarily to Tonghuashun (THS) as its data source. While currently more limited in scope compared to the Stock and Fund modules, it provides essential bond information with a focus on convertible bonds - debt securities that can be converted into shares of the issuing company.

## Convertible Bond Data

The primary functionality available in the Bond Module is retrieving information about convertible bonds through the `BondCode` class.

### Data Structure

The convertible bond data is returned as a pandas DataFrame with the following columns:

| Column | Description |
|--------|-------------|
| bond_code | Unique identifier for the bond |
| bond_name | Name of the bond |
| stock_code | Code of the associated stock |
| short_name | Short name of the associated stock |
| sub_date | Subscription date |
| issue_amount | Issuance amount (in CNY) |
| listing_date | Date when the bond was listed |
| expire_date | Expiration date of the bond |
| convert_price | Price at which the bond can be converted to stock |

Sources: [adata/bond/info/bond_code.py:24-33]()

### Usage Example

```python
from adata.bond.info.bond_code import BondCode

# Get information about all convertible bonds
convert_bonds = BondCode().all_convert_code()

# Display the data
print(convert_bonds.head())
```

## Technical Implementation

### BondCode Class

The primary class in the bond module is `BondCode`, which provides methods to retrieve bond data from external sources. Following the pattern used throughout adata, it exposes public methods that define the interface while using private implementation methods for specific data sources.

The main method `all_convert_code()` retrieves information about all available convertible bonds by calling the private implementation method `__convert_code_ths()`, which fetches data from Tonghuashun.

Sources: [adata/bond/info/bond_code.py:16-32]()

### Data Acquisition Process

The `__convert_code_ths()` method:
1. Defines the expected columns for the output DataFrame
2. Makes an HTTP request to the Tonghuashun API endpoint
3. Sets custom headers required by the THS API
4. Processes the JSON response data
5. Transforms and cleans the data (e.g., converting issue amounts to the correct scale)
6. Returns a standardized pandas DataFrame

Sources: [adata/bond/info/bond_code.py:34-60]()

## Bond Data Architecture

The following diagram illustrates the architecture of the Bond Data module and its connections:

Bond Data Architecture:
```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Code"]
    end
    
    subgraph "Bond Module API"
        BondAPI["BondCode Class"]
    end
    
    subgraph "Data Source Adapter"
        THSAdapter["__convert_code_ths()"]
    end
    
    subgraph "Network Layer"
        Headers["THS Headers"]
        RequestsLib["adata.common.requests"]
    end
    
    subgraph "External API"
        THSAPI["Tonghuashun API<br>(data.10jqka.com.cn)"]
    end
    
    subgraph "Data Processing"
        DataFrame["Pandas DataFrame"]
    end
    
    Client --> BondAPI
    BondAPI --> THSAdapter
    THSAdapter --> Headers
    THSAdapter --> RequestsLib
    Headers --> THSAPI
    RequestsLib --> THSAPI
    THSAPI --> THSAdapter
    THSAdapter --> DataFrame
    DataFrame --> BondAPI
    BondAPI --> Client
```

Sources: [adata/bond/info/bond_code.py:16-60]()

## Convertible Bond Data Model

The following diagram illustrates the conceptual model of convertible bond data and its relationship to stocks:

Convertible Bond Data Model:
```mermaid
erDiagram
    CONVERTIBLE_BOND {
        string bond_code
        string bond_name
        string stock_code
        string short_name
        date sub_date
        float issue_amount
        date listing_date
        date expire_date
        float convert_price
    }
    STOCK {
        string stock_code
        string short_name
    }
    CONVERTIBLE_BOND ||--|| STOCK : "can be converted to"
```

Sources: [adata/bond/info/bond_code.py:24-33]()

## Integration with Common Utilities

The Bond module leverages common utilities from the adata package:

1. **HTTP Request Handling**: Uses the centralized request mechanism from `adata.common.requests` for making API calls
2. **Headers Management**: Utilizes predefined headers for THS from `adata.common.headers.ths_headers` to ensure proper API access
3. **Data Processing**: Follows similar patterns to other modules for transforming raw data into standardized DataFrames

While not currently used directly in the observed code, the bond module could potentially leverage utilities like those in `adata.common.utils.code_utils` for handling bond codes in the future, similar to how stock codes are processed.

Sources: [adata/bond/info/bond_code.py:8-14](), [adata/common/utils/code_utils.py:1-39]()

## Current Limitations and Future Potential

The current implementation focuses exclusively on convertible bonds. Potential areas for expansion include:

1. Regular bond market data (pricing, yields)
2. Bond ratings and analysis
3. Historical bond performance metrics
4. Bond indices

These enhancements would likely follow the same architectural patterns established in the existing implementation, leveraging the adata framework's common utilities and multi-source data acquisition approach.

---

# Page: Sentiment Analysis

# Sentiment Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/sentiment/__init__.py](adata/sentiment/__init__.py)
- [adata/sentiment/alist.py](adata/sentiment/alist.py)
- [adata/sentiment/hot.py](adata/sentiment/hot.py)
- [adata/sentiment/north_flow.py](adata/sentiment/north_flow.py)
- [adata/sentiment/securities_margin.py](adata/sentiment/securities_margin.py)
- [adata/sentiment/stock_lifting.py](adata/sentiment/stock_lifting.py)
- [pylintrc](pylintrc)

</details>



## Overview

The Sentiment Analysis module provides tools to analyze market sentiment through various financial indicators. This module enables users to gather and analyze data that helps gauge market psychology, investor behavior, and capital movement patterns in the Chinese financial markets.

The module covers five primary types of sentiment data:

- Northbound Flow (北向资金) - Capital flowing from Hong Kong into mainland China's stock markets
- Hot Rankings (热榜) - Trending stocks and market sectors
- Stock Lifting (股票解禁) - End of lock-up periods for restricted shares
- Securities Margin (融资融券) - Margin trading data
- A-List (龙虎榜) - Stocks with unusual trading activity

For information about general market data, see [Stock Data](#2).

Sources: [adata/sentiment/__init__.py:1-25]()

## Module Architecture

The Sentiment Analysis module follows a composite design pattern:

```mermaid
classDiagram
    class Sentiment {
        +north: NorthFlow
        +hot: Hot
        +mine: MineClearance
        +stock_lifting_last_month()
        +securities_margin()
    }
    
    class StockLifting {
        +stock_lifting_last_month()
    }
    
    class SecuritiesMargin {
        +securities_margin()
    }
    
    class NorthFlow {
        +north_flow()
        +north_flow_min()
        +north_flow_current()
    }
    
    class Hot {
        +pop_rank_100_east()
        +hot_rank_100_ths()
        +hot_concept_20_ths()
    }
    
    class MineClearance {
        // Risk assessment methods
    }
    
    class AList {
        +list_a_list_daily()
        +get_a_list_info()
    }
    
    Sentiment --|> StockLifting : inherits
    Sentiment --|> SecuritiesMargin : inherits
    Sentiment *-- NorthFlow : composes
    Sentiment *-- Hot : composes
    Sentiment *-- MineClearance : composes
    Hot --|> AList : inherits
```

The main `Sentiment` class inherits from `StockLifting` and `SecuritiesMargin` to directly expose their methods, while composing other specialized classes as properties.

Sources: [adata/sentiment/__init__.py:15-24]()

## Data Flow Architecture

The module implements multi-source data retrieval with fallback mechanisms to ensure reliability:

```mermaid
flowchart TD
    Client["Client Code"] --> Sentiment["sentiment Instance"]
    
    Sentiment --> NorthFlow["north (NorthFlow)"]
    Sentiment --> Hot["hot (Hot Rankings)"]
    Sentiment --> StockLift["stock_lifting_last_month()"]
    Sentiment --> SecMargin["securities_margin()"]
    
    NorthFlow --> NF_East["__north_flow_east()"]
    NorthFlow -.-> NF_THS["__north_flow_min_ths()"]
    
    Hot --> HR_East["pop_rank_100_east()"]
    Hot --> HR_THS["hot_rank_100_ths()"]
    Hot --> HC_THS["hot_concept_20_ths()"]
    
    StockLift --> SL_THS["THS API"]
    
    SecMargin --> SM_East["__securities_margin_east()"]
    
    NF_East --> EMoney1["Eastmoney API"]
    NF_THS --> THS1["THS API"]
    HR_East --> EMoney2["Eastmoney API"]
    HR_THS --> THS2["THS API"]
    SL_THS --> THS3["THS API"]
    SM_East --> EMoney3["Eastmoney API"]
    
    subgraph "Data Providers"
        EMoney1
        EMoney2
        EMoney3
        THS1
        THS2
        THS3
    end
```

The dashed line indicates a fallback pathway used when the primary data source fails.

Sources: [adata/sentiment/__init__.py:17-21](), [adata/sentiment/north_flow.py:131-147]()

## Northbound Flow Analysis

Northbound Flow (北向资金) tracks capital flowing from Hong Kong into mainland China's stock markets through the Stock Connect programs. This serves as a key indicator of foreign investor sentiment toward Chinese equities.

### Available Functions

| Function | Description | Return Columns |
|----------|-------------|----------------|
| `north_flow(start_date=None)` | Historical data from start_date to present | trade_date, net_hgt, buy_hgt, sell_hgt, net_sgt, buy_sgt, sell_sgt, net_tgt, buy_tgt, sell_tgt |
| `north_flow_min()` | Minute-level data for current trading day | trade_time, net_hgt, net_sgt, net_tgt |
| `north_flow_current()` | Latest northbound flow data | trade_time, net_hgt, net_sgt, net_tgt |

The column prefixes have the following meanings:
- `hgt`: Shanghai-Hong Kong Stock Connect
- `sgt`: Shenzhen-Hong Kong Stock Connect
- `tgt`: Total for both connects

### Example Usage

```python
from adata.sentiment import sentiment

# Get historical northbound flow since Jan 1, 2023
north_flow_history = sentiment.north.north_flow(start_date="2023-01-01")

# Get intraday minute-level northbound flow
north_flow_intraday = sentiment.north.north_flow_min()

# Get most recent northbound flow data point
current_flow = sentiment.north.north_flow_current()
```

Sources: [adata/sentiment/north_flow.py:29-225]()

## Hot Rankings

Hot Rankings provide information about the most popular or trending stocks and market sectors, offering insights into market interest and emerging themes.

### Available Functions

| Function | Description | Key Return Columns |
|----------|-------------|----------------|
| `pop_rank_100_east()` | Top 100 popular stocks from Eastmoney | rank, stock_code, short_name, price, change, change_pct |
| `hot_rank_100_ths()` | Top 100 hot stocks from Tonghuashun | rank, stock_code, short_name, change_pct, hot_value, concept_tag |
| `hot_concept_20_ths(plate_type=1)` | Top 20 hot concepts (plate_type=1) or industries (plate_type=2) | rank, concept_code, concept_name, change_pct, hot_value |

### Example Usage

```python
from adata.sentiment import sentiment

# Get top 100 popular stocks from Eastmoney
popular_stocks = sentiment.hot.pop_rank_100_east()

# Get top 100 hot stocks from THS with concept tags
hot_stocks = sentiment.hot.hot_rank_100_ths()

# Get top 20 hot industry sectors
hot_industries = sentiment.hot.hot_concept_20_ths(plate_type=2)
```

Sources: [adata/sentiment/hot.py:19-124]()

## Stock Lifting

Stock Lifting (股票解禁) refers to the end of lock-up periods for restricted shares, which can increase the supply of tradable shares and potentially impact stock prices.

### Available Functions

| Function | Description | Return Columns |
|----------|-------------|----------------|
| `stock_lifting_last_month()` | List of stock liftings in the last month | stock_code, short_name, lift_date, volume, amount, ratio, price |

The return data includes:
- `volume`: Number of shares being lifted (in shares)
- `amount`: Value of shares being lifted (in yuan)
- `ratio`: Percentage of total outstanding shares

### Example Usage

```python
from adata.sentiment import sentiment

# Get recent stock lifting events
recent_liftings = sentiment.stock_lifting_last_month()
```

Sources: [adata/sentiment/stock_lifting.py:23-99]()

## Securities Margin

Securities Margin (融资融券) data reflects margin trading activity in the market, providing insights into investor leverage and risk appetite.

### Available Functions

| Function | Description | Return Columns |
|----------|-------------|----------------|
| `securities_margin(start_date=None)` | Historical margin trading data from start_date | trade_date, rzye, rqye, rzrqye, rzrqyecz |

The column meanings are:
- `rzye`: Financing balance (in yuan)
- `rqye`: Securities lending balance (in yuan)
- `rzrqye`: Total margin balance (in yuan)
- `rzrqyecz`: Difference between financing and securities lending balances

### Example Usage

```python
from adata.sentiment import sentiment

# Get margin trading data since Jan 1, 2022
margin_data = sentiment.securities_margin(start_date="2022-01-01")
```

Sources: [adata/sentiment/securities_margin.py:24-94]()

## A-List (Dragon & Tiger List)

The A-List (龙虎榜) tracks stocks with unusual trading activity, providing insights into institutional trading patterns and market anomalies.

### Available Functions

| Function | Description | Key Return Columns |
|----------|-------------|----------------|
| `list_a_list_daily(report_date=None)` | Daily A-List for specified date | trade_date, stock_code, short_name, close, a_net_amount, a_buy_amount, a_sell_amount, reason |
| `get_a_list_info(stock_code, report_date=None)` | Detailed information for a specific stock | trade_date, stock_code, operate_code, operate_name, a_buy_amount, a_sell_amount, a_net_amount, reason |

### Example Usage

```python
from adata.sentiment import sentiment

# Get the A-List for July 4, 2024
a_list = sentiment.hot.list_a_list_daily(report_date="2024-07-04")

# Get detailed information for a specific stock on the A-List
stock_details = sentiment.hot.get_a_list_info(stock_code="600297", report_date="2024-07-12")
```

Sources: [adata/sentiment/alist.py:20-129]()

## Technical Implementation Details

### Multi-Source Data Strategy

The module implements a failover mechanism to improve data availability. For example, in `north_flow_min()`:

```python
def north_flow_min(self):
    """
    获取北向的分时数据，最新交易日的
    https://data.hexin.cn/market/hsgtApi/method/dayChart/
    """
    res = self.__north_flow_min_east()
    # res = pd.DataFrame()
    if res.empty:
        res = self.__north_flow_min_ths()
    return res
```

This attempts to retrieve data from Eastmoney first, falling back to THS if necessary.

Sources: [adata/sentiment/north_flow.py:131-140]()

### Data Transformation

The module standardizes data from different sources to provide consistent outputs:

1. Date formatting: Converting various date formats to 'YYYY-MM-DD'
2. Unit conversion: Converting financial amounts to standard units (yuan)
3. Data cleaning: Handling null values and formatting issues
4. Column standardization: Mapping source-specific column names to standardized names

Sources: [adata/sentiment/north_flow.py:107-119](), [adata/sentiment/stock_lifting.py:89-98]()

## Related Pages

- For more details on Northbound Flow analysis, see [Northbound Flow](#5.1)
- For more details on Hot Rankings, see [Hot Rankings](#5.2)
- For more details on Risk Assessment, see [Risk Assessment and Stock Lifting](#5.3)
- For information about the data source integration, see [Data Source Integration](#6.1)

---

# Page: Northbound Flow

# Northbound Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/sentiment/north_flow.py](adata/sentiment/north_flow.py)
- [adata/sentiment/securities_margin.py](adata/sentiment/securities_margin.py)
- [adata/sentiment/stock_lifting.py](adata/sentiment/stock_lifting.py)
- [pylintrc](pylintrc)

</details>



## Purpose and Overview

This page documents the Northbound Flow module within the adata package, which provides access to capital flow data from Hong Kong into mainland China's stock markets (Shanghai and Shenzhen) through the Stock Connect programs. Northbound flow data serves as an important market sentiment indicator, as it reflects foreign investor interest in mainland China stocks.

The module provides historical data, minute-level data for the current trading day, and the latest data point, with a fallback mechanism between data sources to ensure reliability.

## Conceptual Overview

```mermaid
flowchart TB
    subgraph "Stock Connect Programs"
        direction LR
        HK["Hong Kong Stock Exchange"]
        SH["Shanghai Stock Exchange"]
        SZ["Shenzhen Stock Exchange"]
        
        HK <-->|"Shanghai-Hong Kong<br>Stock Connect (HGT)"| SH
        HK <-->|"Shenzhen-Hong Kong<br>Stock Connect (SGT)"| SZ
    end
    
    subgraph "Capital Flow"
        direction TB
        northbound["Northbound Flow<br>(HK to Mainland)"]
        southbound["Southbound Flow<br>(Mainland to HK)"]
    end
    
    HK --> northbound
    northbound --> SH
    northbound --> SZ
    SH --> southbound
    SZ --> southbound
    southbound --> HK
```

Sources: [adata/sentiment/north_flow.py:1-14]()

## Data Structure

The northbound flow data provides information about capital movement from Hong Kong to mainland China through the Stock Connect programs. The module provides this data in the following structure:

| Field | Description |
|-------|-------------|
| `trade_date` | Trading date (YYYY-MM-DD) |
| `net_hgt` | Net buy amount for Shanghai-Hong Kong Stock Connect (yuan) |
| `buy_hgt` | Total buy amount for Shanghai-Hong Kong Stock Connect (yuan) |
| `sell_hgt` | Total sell amount for Shanghai-Hong Kong Stock Connect (yuan) |
| `net_sgt` | Net buy amount for Shenzhen-Hong Kong Stock Connect (yuan) |
| `buy_sgt` | Total buy amount for Shenzhen-Hong Kong Stock Connect (yuan) |
| `sell_sgt` | Total sell amount for Shenzhen-Hong Kong Stock Connect (yuan) |
| `net_tgt` | Total net buy amount (HGT + SGT) (yuan) |
| `buy_tgt` | Total buy amount (HGT + SGT) (yuan) |
| `sell_tgt` | Total sell amount (HGT + SGT) (yuan) |

Sources: [adata/sentiment/north_flow.py:29-41](), [adata/sentiment/north_flow.py:47-61]()

The minute-level data and current data use a reduced set of columns:

| Field | Description |
|-------|-------------|
| `trade_time` | Trading time (YYYY-MM-DD HH:MM:SS) |
| `net_hgt` | Net buy amount for Shanghai-Hong Kong Stock Connect (yuan) |
| `net_sgt` | Net buy amount for Shenzhen-Hong Kong Stock Connect (yuan) |
| `net_tgt` | Total net buy amount (HGT + SGT) (yuan) |

Sources: [adata/sentiment/north_flow.py:43-44]()

## API Methods

The `NorthFlow` class provides the following methods to access northbound flow data:

```mermaid
classDiagram
    class BaseThs {
        <<abstract>>
    }
    
    class NorthFlow {
        -__NORTH_FLOW_COLUMNS
        -__NORTH_FLOW_MIN_COLUMNS
        -__NORTH_FLOW_CURRENT_COLUMNS
        +north_flow(start_date=None)
        +north_flow_min()
        +north_flow_current()
        -__north_flow_east(start_date=None)
        -__north_flow_min_east()
        -__north_flow_min_ths()
    }
    
    BaseThs <|-- NorthFlow
```

Sources: [adata/sentiment/north_flow.py:29-146]()

### north_flow(start_date=None)

Retrieves historical northbound flow data from the specified start date to the present. If no start date is provided, it returns the most recent data (default 30 days).

The earliest available start date is January 1, 2017.

### north_flow_min()

Retrieves minute-level northbound flow data for the current trading day. This provides a higher resolution view of capital flows throughout the day.

### north_flow_current()

Retrieves the most recent northbound flow data point, essentially the latest minute-level data.

## Data Acquisition Architecture

```mermaid
flowchart TD
    Client["Client Code"] --> NorthFlow["NorthFlow Class"]
    
    subgraph "Methods"
        direction TB
        NF_Hist["north_flow()"]
        NF_Min["north_flow_min()"]
        NF_Curr["north_flow_current()"]
    end
    
    NorthFlow --> NF_Hist
    NorthFlow --> NF_Min
    NorthFlow --> NF_Curr
    
    NF_Hist --> East_Hist["__north_flow_east()"]
    NF_Min --> East_Min["__north_flow_min_east()"]
    NF_Min -->|"fallback if East fails"| THS_Min["__north_flow_min_ths()"]
    NF_Curr --> NF_Min
    
    East_Hist --> EastAPI_Hist["East Money Historical API"]
    East_Min --> EastAPI_Min["East Money Minute API"]
    THS_Min --> THSAPI["THS Minute API"]
    
    subgraph "Data Processing"
        direction TB
        Parse["Parse JSON Response"]
        Clean["Clean and Format Data"]
        Convert["Convert Units (to yuan)"]
        DataFrame["Create DataFrame"]
    end
    
    EastAPI_Hist --> Parse
    EastAPI_Min --> Parse
    THSAPI --> Parse
    
    Parse --> Clean
    Clean --> Convert
    Convert --> DataFrame
```

Sources: [adata/sentiment/north_flow.py:46-225]()

## Data Source Integration and Fallback

The module obtains data from two primary sources:

1. **East Money (Primary Source)**
   - Historical data: `https://datacenter-web.eastmoney.com/api/data/v1/get`
   - Minute-level data: `https://push2.eastmoney.com/api/qt/kamt.rtmin/get`

2. **Tonghuashun (THS) (Fallback Source)**
   - Minute-level data: `https://data.hexin.cn/market/hsgtApi/method/dayChart/`

The system implements a fallback mechanism for minute-level data:
1. It first attempts to retrieve data from East Money
2. If that fails (returns empty data or errors), it falls back to THS
3. If both sources fail, it returns an empty DataFrame

This ensures robustness in data acquisition, particularly for real-time minute-level data which is more susceptible to API changes or availability issues.

```mermaid
sequenceDiagram
    participant Client
    participant NorthFlow
    participant EastMoney
    participant THS
    
    Client->>NorthFlow: north_flow_min()
    NorthFlow->>EastMoney: Request minute data
    
    alt East Money successful
        EastMoney-->>NorthFlow: Return data
        NorthFlow-->>Client: Return processed data
    else East Money fails
        EastMoney-->>NorthFlow: Empty response or error
        NorthFlow->>THS: Fallback request
        
        alt THS successful
            THS-->>NorthFlow: Return data
            NorthFlow-->>Client: Return processed data
        else THS fails
            THS-->>NorthFlow: Empty response or error
            NorthFlow-->>Client: Return empty DataFrame
        end
    end
```

Sources: [adata/sentiment/north_flow.py:131-140](), [adata/sentiment/north_flow.py:190-225](), [adata/sentiment/north_flow.py:148-188]()

## Implementation Details

### Historical Data Retrieval

The historical data retrieval uses pagination to fetch all available data from East Money:

1. Makes requests to East Money's API with incrementing page numbers
2. Processes JSON response data for both HGT and SGT
3. Combines and formats the data into a consistent DataFrame structure
4. Applies unit conversions (multiplying by 1,000,000 to convert to yuan)

The implementation includes date filtering to ensure only data from the requested start date is included, with a minimum date of January 1, 2017.

Sources: [adata/sentiment/north_flow.py:65-129]()

### Minute-Level Data Retrieval

For minute-level data:

1. First attempts to retrieve data from East Money
2. If that fails, falls back to THS
3. For THS data, uses the trading calendar to ensure correct date attribution
4. Formats timestamps and applies unit conversions

The implementation handles errors gracefully, ensuring the system continues to function even if one data source is unavailable.

Sources: [adata/sentiment/north_flow.py:131-225]()

### Current Data Retrieval

For the most current data point, the implementation simply calls the minute-level data function and returns the last row:

```python
def north_flow_current(self):
    """
    Gets the latest northbound flow data
    """
    return self.north_flow_min().tail(1)
```

Sources: [adata/sentiment/north_flow.py:142-146]()

## Related Sentiment Data

Northbound Flow is part of the broader sentiment analysis functionality in the adata package. Other related sentiment indicators include:

- Hot Rankings: See [Hot Rankings](#5.2)
- Stock Lifting and Risk Assessment: See [Risk Assessment and Stock Lifting](#5.3)

These indicators together provide a comprehensive view of market sentiment and can help identify potential market movements or risks.

---

# Page: Hot Rankings

# Hot Rankings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/sentiment/alist.py](adata/sentiment/alist.py)
- [adata/sentiment/hot.py](adata/sentiment/hot.py)

</details>



## Purpose and Scope

The Hot Rankings system provides functionality to retrieve and analyze rankings of popular stocks and market concepts from Chinese financial platforms. These rankings serve as indicators of market sentiment by showing which stocks and concepts are receiving the most attention from traders and investors. Hot rankings data can be valuable for trend detection, momentum trading strategies, and broader market sentiment analysis.

For related sentiment analysis tools, see [Northbound Flow](#5.1) for cross-border capital flows and [Risk Assessment and Stock Lifting](#5.3) for risk indicators.

Sources: [adata/sentiment/hot.py:2-11]()

## Class Structure

The Hot Rankings functionality is implemented through the `Hot` class, which extends the `AList` class. While `AList` provides trading activity list (龙虎榜单) functionality, the `Hot` class focuses specifically on popularity rankings.

```mermaid
classDiagram
    class BaseThs {
        <<abstract>>
        +base THS methods
    }
    
    class AList {
        +list_a_list_daily()
        +get_a_list_info()
    }
    
    class Hot {
        +pop_rank_100_east()
        +hot_rank_100_ths()
        +hot_concept_20_ths(plate_type)
    }
    
    BaseThs <|-- AList
    AList <|-- Hot
    
    note for Hot "Comment on line 19 indicates that\nHot doesn't meaningfully use AList's functionality"
```

Sources: [adata/sentiment/hot.py:19-20](), [adata/sentiment/alist.py:20-21]()

## Available Hot Rankings

The Hot Rankings module provides access to three main types of ranking data:

### 1. Eastmoney Popular Stocks (人气榜)

The `pop_rank_100_east()` method retrieves the top 100 most popular stocks from Eastmoney (东方财富). This method accesses the Eastmoney platform's popularity rankings, which reflect stocks receiving the most user attention.

```python
from adata.sentiment.hot import Hot

# Get the top 100 popular stocks from Eastmoney
popular_stocks = Hot().pop_rank_100_east()
```

**Returned DataFrame columns:**

| Column | Description |
|--------|-------------|
| rank | Ranking position (1-100) |
| stock_code | Stock code |
| short_name | Abbreviated stock name |
| price | Current price |
| change | Price change amount |
| change_pct | Percentage price change |

Sources: [adata/sentiment/hot.py:23-67]()

### 2. Tonghuashun Hot Stocks (热股)

The `hot_rank_100_ths()` method retrieves the top 100 hottest stocks from Tonghuashun (同花顺), including concept tags and popularity indicators.

```python
from adata.sentiment.hot import Hot

# Get the top 100 hot stocks from Tonghuashun
hot_stocks = Hot().hot_rank_100_ths()
```

**Returned DataFrame columns:**

| Column | Description |
|--------|-------------|
| rank | Ranking position (1-100) |
| stock_code | Stock code |
| short_name | Abbreviated stock name |
| change_pct | Percentage price change |
| hot_value | Hot value score (popularity metric) |
| pop_tag | Popularity tag |
| concept_tag | Associated concept tags (semicolon separated) |

Sources: [adata/sentiment/hot.py:69-98]()

### 3. Tonghuashun Hot Concepts/Industries

The `hot_concept_20_ths(plate_type)` method retrieves the top 20 hottest concepts or industries from Tonghuashun, depending on the `plate_type` parameter.

```python
from adata.sentiment.hot import Hot

# Get the top 20 hot concepts
hot_concepts = Hot().hot_concept_20_ths(plate_type=1)

# Get the top 20 hot industries
hot_industries = Hot().hot_concept_20_ths(plate_type=2)
```

**Parameters:**
- `plate_type`: 
  - `1` = Concept plates (概念板块) (default)
  - `2` = Industry plates (行业板块)

**Returned DataFrame columns:**

| Column | Description |
|--------|-------------|
| rank | Ranking position (1-20) |
| concept_code | Concept or industry code |
| concept_name | Concept or industry name |
| change_pct | Percentage change |
| hot_value | Hot value score |
| hot_tag | Hot tag indicator |

Sources: [adata/sentiment/hot.py:100-124]()

## Data Flow Architecture

The following diagram illustrates the data flow for retrieving hot rankings data:

```mermaid
flowchart TD
    subgraph "Client Code"
        Client["Client Application"]
    end
    
    subgraph "Hot Class Methods"
        pop_rank["pop_rank_100_east()"]
        hot_rank["hot_rank_100_ths()"]
        hot_concept["hot_concept_20_ths()"]
    end
    
    subgraph "API Endpoints"
        east_api["Eastmoney API<br>emappdata.eastmoney.com/stockrank"]
        ths_stock_api["Tonghuashun Stock API<br>dq.10jqka.com.cn/fuyao/hot_list_data/stock"]
        ths_concept_api["Tonghuashun Concept API<br>dq.10jqka.com.cn/fuyao/hot_list_data/plate"]
    end
    
    subgraph "Utilities"
        requests["adata.common.utils.requests"]
        headers["adata.common.headers.ths_headers"]
    end
    
    Client --> pop_rank
    Client --> hot_rank
    Client --> hot_concept
    
    pop_rank --> requests
    hot_rank --> headers
    hot_rank --> requests
    hot_concept --> headers
    hot_concept --> requests
    
    requests --> east_api
    requests --> ths_stock_api
    requests --> ths_concept_api
    
    east_api --> JSONResponse1["JSON Response"]
    ths_stock_api --> JSONResponse2["JSON Response"]
    ths_concept_api --> JSONResponse3["JSON Response"]
    
    JSONResponse1 --> DataFrame1["pandas DataFrame<br>(Eastmoney Popular Stocks)"]
    JSONResponse2 --> DataFrame2["pandas DataFrame<br>(THS Hot Stocks)"]
    JSONResponse3 --> DataFrame3["pandas DataFrame<br>(THS Hot Concepts/Industries)"]
    
    DataFrame1 --> Client
    DataFrame2 --> Client
    DataFrame3 --> Client
```

Sources: [adata/sentiment/hot.py:23-124]()

## Implementation Details

### Eastmoney Popular Stocks

The `pop_rank_100_east()` method performs two API calls:
1. First call retrieves the list of popular stocks
2. Second call retrieves current price information for these stocks

The method combines information from both calls to create a comprehensive DataFrame with ranking, stock identification, and price information.

```mermaid
sequenceDiagram
    participant Client
    participant pop_rank as pop_rank_100_east()
    participant EastmoneyAPI
    
    Client->>pop_rank: Call method
    pop_rank->>EastmoneyAPI: POST to /getAllCurrentList
    Note over pop_rank,EastmoneyAPI: Request top 100 popular stocks
    EastmoneyAPI-->>pop_rank: Return stock list
    pop_rank->>pop_rank: Extract stock codes
    pop_rank->>EastmoneyAPI: GET to /api/qt/ulist.np/get
    Note over pop_rank,EastmoneyAPI: Request price data
    EastmoneyAPI-->>pop_rank: Return price data
    pop_rank->>pop_rank: Transform and merge data
    pop_rank-->>Client: Return DataFrame
```

Sources: [adata/sentiment/hot.py:23-67]()

### Tonghuashun Hot Stocks and Concepts

Both `hot_rank_100_ths()` and `hot_concept_20_ths()` methods follow a similar pattern:
1. Construct the API URL based on parameters
2. Set appropriate headers for the Tonghuashun API
3. Request data and parse the JSON response
4. Transform the data into a pandas DataFrame with standardized column names

For hot stocks, the method also extracts concept tags and popularity tags from nested structures in the response.

Sources: [adata/sentiment/hot.py:69-124]()

## Use Cases

Hot Rankings data can be valuable for various market analysis scenarios:

1. **Trend Detection**: Identify emerging market trends by tracking which concepts and stocks are gaining popularity
2. **Momentum Trading**: Use popularity as an indicator for potential short-term price movements
3. **Sector Rotation Analysis**: Monitor which industries are rotating into favor
4. **Cross-validation**: Compare popularity rankings from different sources (Eastmoney vs. Tonghuashun) to identify consensus hot stocks

For comprehensive sentiment analysis, consider combining Hot Rankings data with other sentiment indicators such as [Northbound Flow](#5.1) and [Risk Assessment](#5.3) metrics.

## Technical Notes

1. The `Hot` class inherits from `AList` but doesn't meaningfully use its functionality, as noted in the comment on line 19 of `hot.py`.
2. All methods in the `Hot` class are implemented as static methods, allowing them to be called without instantiating the class.
3. Data is returned as pandas DataFrames with standardized column names for easy integration with other analysis tools.
4. The API endpoints used by these methods may change over time, potentially requiring updates to maintain functionality.

Sources: [adata/sentiment/hot.py:19-20]()

---

# Page: Risk Assessment and Stock Lifting

# Risk Assessment and Stock Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/sentiment/mine_clearance.py](adata/sentiment/mine_clearance.py)
- [adata/sentiment/north_flow.py](adata/sentiment/north_flow.py)
- [adata/sentiment/securities_margin.py](adata/sentiment/securities_margin.py)
- [adata/sentiment/stock_lifting.py](adata/sentiment/stock_lifting.py)
- [adata/stock/market/capital_flow/stock_capital_flow.py](adata/stock/market/capital_flow/stock_capital_flow.py)
- [pylintrc](pylintrc)
- [tests/adata_test/sentiment/sentiment_mine_test.py](tests/adata_test/sentiment/sentiment_mine_test.py)

</details>



## Purpose and Scope

This document details the risk assessment and stock lifting functionality within the adata package's sentiment analysis module. These tools help investors evaluate potential risks in stock investments through two main mechanisms:

1. **Stock Lifting** - Track when restricted shares become available for trading, potentially creating selling pressure
2. **Risk Assessment** - Evaluate various risk factors for individual stocks through a comprehensive scoring system

This documentation focuses on using these components to inform investment decisions by quantifying risk factors. For information about other sentiment indicators, see [Northbound Flow](#5.1) and [Hot Rankings](#5.2).

## System Overview

The risk assessment and stock lifting components provide data about potential market risks that could affect stock performance. They complement other sentiment analysis tools to create a comprehensive view of market conditions and stock-specific risks.

```mermaid
flowchart TD
    subgraph "Risk Assessment & Stock Lifting Module"
        direction TB
        stockLifting["StockLifting Class<br>股票解禁数据"]
        mineClearance["MineClearance Class<br>股票扫雷评估"]
        securitiesMargin["SecuritiesMargin Class<br>融资融券数据"]
    end
    
    subgraph "External Data Sources"
        direction TB
        THS["同花顺<br>(THS Data Source)"]
        TDX["通达信<br>(TDX Data Source)"]
        East["东方财富<br>(Eastmoney Data Source)"]
    end
    
    stockLifting --> THS
    mineClearance --> TDX
    securitiesMargin --> East
    
    subgraph "Client Applications"
        direction TB
        riskAnalysis["Risk Analysis"]
        investmentDecisions["Investment Decisions"]
        marketSentiment["Market Sentiment Evaluation"]
    end
    
    stockLifting --> riskAnalysis
    stockLifting --> investmentDecisions
    mineClearance --> riskAnalysis
    mineClearance --> investmentDecisions
    securitiesMargin --> marketSentiment
    
    style stockLifting fill:#f9f9f9
    style mineClearance fill:#f9f9f9
    style securitiesMargin fill:#f9f9f9
```

Sources: [adata/sentiment/stock_lifting.py:1-104](), [adata/sentiment/mine_clearance.py:1-88](), [adata/sentiment/securities_margin.py:1-99]()

## Stock Lifting (解禁) Data

### Overview

Stock lifting (解禁) refers to the process where previously restricted shares become available for trading on the open market. When large volumes of shares are unlocked, it can potentially create significant selling pressure, affecting stock prices. The `StockLifting` class provides functionality to track upcoming stock lifting events.

### Implementation

The `StockLifting` class retrieves data from the 同花顺 (THS) financial data platform. It provides information about recently unlocked shares and upcoming stock lifting events.

```mermaid
classDiagram
    class StockLifting {
        +__STOCK_LIFTING_COLUMN
        +stock_lifting_last_month()
    }
    
    class DataStructure {
        <<dataframe>>
        +stock_code
        +short_name
        +lift_date
        +volume
        +amount
        +ratio
        +price
    }
    
    StockLifting --> DataStructure : returns
```

Sources: [adata/sentiment/stock_lifting.py:23-99]()

### Usage and Data Interpretation

The `stock_lifting_last_month()` method retrieves stock lifting data for the past month. This data includes:

| Column | Description |
|--------|-------------|
| stock_code | The stock code |
| short_name | The stock's short name |
| lift_date | The date when shares are unlocked |
| volume | Number of shares being unlocked (in shares) |
| ratio | Percentage of total share capital being unlocked |
| price | Current stock price (yuan) |
| amount | Total market value of unlocked shares (yuan) |

#### Example Usage

```python
import adata

# Get stock lifting data for the past month
lifting_data = adata.sentiment.stock.stock_lifting_last_month()
print(lifting_data)
```

The data returned shows stocks with recent or upcoming lifting events. Stocks with a high unlocking ratio or large unlocking volume may face increased selling pressure.

Sources: [adata/sentiment/stock_lifting.py:26-99]()

## Risk Assessment (扫雷)

### Overview

The risk assessment functionality, implemented in the `MineClearance` class, provides a comprehensive evaluation of stock-specific risks. It uses a scoring system where points are deducted for various risk factors, with a maximum score of 100 indicating minimal risk.

### Implementation

The `MineClearance` class retrieves risk assessment data from the 通达信 (TDX) data source, analyzing multiple risk dimensions for a given stock.

```mermaid
classDiagram
    class MineClearance {
        +__MINE_TDX_COLUMNS
        +mine_clearance_tdx(stock_code)
    }
    
    class RiskDataStructure {
        <<dataframe>>
        +stock_code
        +short_name
        +score
        +f_type
        +s_type
        +t_type
        +reason
    }
    
    MineClearance --> RiskDataStructure : returns
```

Sources: [adata/sentiment/mine_clearance.py:16-82]()

### Risk Scoring System

The risk assessment starts with a base score of 100, and points are deducted for each identified risk factor. The final score represents the overall risk level of the stock:

- **High Score (80-100)**: Lower risk
- **Medium Score (50-79)**: Moderate risk
- **Low Score (1-49)**: High risk

### Data Columns

| Column | Description |
|--------|-------------|
| stock_code | The stock code |
| short_name | The stock's short name |
| score | Risk score (1-100) |
| f_type | Primary risk category |
| s_type | Secondary risk category |
| t_type | Tertiary risk category |
| reason | Detailed explanation of the risk |

#### Example Usage

```python
import adata

# Get risk assessment for a specific stock
risk_data = adata.sentiment.mine.mine_clearance_tdx("600811")
print(risk_data)
```

Sources: [adata/sentiment/mine_clearance.py:27-82](), [tests/adata_test/sentiment/sentiment_mine_test.py:22-26]()

## Securities Margin Data

### Overview

Securities margin trading data provides insights into market sentiment by tracking the amount of leveraged trading. The `SecuritiesMargin` class retrieves historical data on margin trading, which can be an indicator of market optimism or pessimism.

### Implementation

The `SecuritiesMargin` class primarily fetches data from 东方财富 (Eastmoney), providing historical margin trading statistics.

```mermaid
classDiagram
    class SecuritiesMargin {
        +__SECURITIES_MARGIN_COLUMN
        +securities_margin(start_date)
        -__securities_margin_east(start_date)
    }
    
    class MarginDataStructure {
        <<dataframe>>
        +trade_date
        +rzye
        +rqye
        +rzrqye
        +rzrqyecz
    }
    
    SecuritiesMargin --> MarginDataStructure : returns
```

Sources: [adata/sentiment/securities_margin.py:24-94]()

### Data Interpretation

The margin trading data provides the following information:

| Column | Description |
|--------|-------------|
| trade_date | Trading date |
| rzye | Financing balance (yuan) - borrowed money to buy securities |
| rqye | Securities lending balance (yuan) - borrowed securities to sell |
| rzrqye | Total margin trading balance (yuan) |
| rzrqyecz | Difference between financing and securities lending balances (yuan) |

#### Example Usage

```python
import adata

# Get margin trading data from a specific start date
margin_data = adata.sentiment.margin.securities_margin("2022-01-01")
print(margin_data)
```

Sources: [adata/sentiment/securities_margin.py:27-94]()

## Integration with Capital Flow Analysis

Risk assessment and stock lifting data can be integrated with capital flow analysis to provide a more comprehensive view of market conditions. The capital flow data shows the movement of funds in and out of specific stocks, which can be correlated with risk factors and stock lifting events.

```mermaid
flowchart TD
    subgraph "Sentiment Analysis Components"
        direction TB
        stockLifting["StockLifting<br>解禁数据"]
        mineClearance["MineClearance<br>风险评估"]
        securitiesMargin["SecuritiesMargin<br>融资融券"]
        northFlow["NorthFlow<br>北向资金"]
    end
    
    subgraph "Stock Data Components"
        direction TB
        capitalFlow["StockCapitalFlow<br>资金流向"]
    end
    
    subgraph "Integrated Analysis"
        direction TB
        riskEvaluation["Risk Evaluation"]
    end
    
    stockLifting --> riskEvaluation
    mineClearance --> riskEvaluation
    securitiesMargin --> riskEvaluation
    northFlow --> riskEvaluation
    capitalFlow --> riskEvaluation
```

Sources: [adata/sentiment/north_flow.py:29-225](), [adata/stock/market/capital_flow/stock_capital_flow.py:18-43]()

## Data Acquisition and Processing

Both the stock lifting and risk assessment components follow a similar data acquisition pattern, retrieving data from external sources, processing it, and returning standardized pandas DataFrames.

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Module as Sentiment Module
    participant StockLifting as StockLifting Class
    participant MineClearance as MineClearance Class
    participant ExternalAPI as External API
    
    Client->>Module: Request risk or lifting data
    Module->>StockLifting: stock_lifting_last_month()
    Module->>MineClearance: mine_clearance_tdx(stock_code)
    
    StockLifting->>ExternalAPI: HTTP Request to THS
    ExternalAPI-->>StockLifting: Raw HTML Response
    StockLifting->>StockLifting: Parse HTML with BeautifulSoup
    StockLifting->>StockLifting: Process and transform data
    StockLifting-->>Module: Return pandas DataFrame
    
    MineClearance->>ExternalAPI: HTTP Request to TDX
    ExternalAPI-->>MineClearance: JSON Response
    MineClearance->>MineClearance: Parse JSON data
    MineClearance->>MineClearance: Calculate risk score
    MineClearance-->>Module: Return pandas DataFrame
    
    Module-->>Client: Return processed data
```

Sources: [adata/sentiment/stock_lifting.py:26-99](), [adata/sentiment/mine_clearance.py:27-82]()

## Summary

The Risk Assessment and Stock Lifting components provide important tools for evaluating potential risks in stock investments:

1. **Stock Lifting** - Identifies stocks with upcoming share unlocking events that could create selling pressure
2. **Risk Assessment** - Provides a comprehensive risk score based on multiple risk factors
3. **Securities Margin** - Tracks market leverage, which can indicate speculative activity or market sentiment

These tools, when used together with other sentiment analysis components in the adata package, create a powerful framework for market and stock risk evaluation.

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [adata/__version__.py](adata/__version__.py)
- [adata/common/headers/baidu_headers.py](adata/common/headers/baidu_headers.py)
- [adata/stock/market/capital_flow/stock_capital_flow_baidu.py](adata/stock/market/capital_flow/stock_capital_flow_baidu.py)
- [adata/stock/market/stock_market/stock_market.py](adata/stock/market/stock_market/stock_market.py)
- [adata/stock/market/stock_market/stock_market_baidu.py](adata/stock/market/stock_market/stock_market_baidu.py)
- [adata/stock/market/stock_market/stock_market_qq.py](adata/stock/market/stock_market/stock_market_qq.py)
- [tests/utils/csv_utils.py](tests/utils/csv_utils.py)

</details>



This document provides a comprehensive overview of the technical architecture that powers the `adata` package. It describes the system's core components, design patterns, data flow mechanisms, and how the various modules interact with external data sources. For information about using specific data types, please refer to the relevant sections: [Stock Data](#2), [Fund and ETF Data](#3), [Bond Data](#4), or [Sentiment Analysis](#5).

## System Architecture Overview

The `adata` package is designed with modularity and reliability in mind, implementing a multi-source data acquisition strategy to ensure high availability of financial data.

```mermaid
graph TD
    subgraph "adata Package"
        direction TB
        core["Core Package<br>(__version__.py)"]
        stockMod["Stock Module"]
        fundMod["Fund Module"]
        bondMod["Bond Module"]
        sentMod["Sentiment Module"]
        common["Common Utilities"]
    end
    
    stockMod --- core
    fundMod --- core
    bondMod --- core
    sentMod --- core
    common --- core
    
    subgraph "External Data Sources" 
        direction LR
        eastmoney["Eastmoney API"]
        tonghuashun["Tonghuashun (THS) API"]
        baidu["Baidu Finance API"]
        sina["Sina Finance API"]
        tencent["Tencent Finance API"]
    end
    
    stockMod --> eastmoney
    stockMod --> tonghuashun
    stockMod --> baidu
    stockMod --> sina
    stockMod --> tencent
    
    fundMod --> eastmoney
    fundMod --> tonghuashun
    
    bondMod --> tonghuashun
    
    sentMod --> eastmoney
    sentMod --> tonghuashun
    
    common -.-> eastmoney
    common -.-> tonghuashun
    common -.-> baidu
```

Sources: [adata/__version__.py:1-24](), [README.md:1-308]()

### Key Components

| Component | Description | Primary Files |
|-----------|-------------|--------------|
| Core | Provides versioning and configuration | `adata/__version__.py` |
| Stock Module | Handles stock market data, information, and financials | `adata/stock/` |
| Fund Module | Manages fund and ETF data | `adata/fund/` |
| Bond Module | Retrieves bond market data | `adata/bond/` |
| Sentiment Module | Analyzes market sentiment indicators | `adata/sentiment/` |
| Common Utilities | Provides shared functionality | `adata/common/` |

Sources: [adata/__version__.py:1-24](), [README.md:126-228]()

## Data Acquisition Architecture

The data acquisition architecture is designed to provide consistent access to multiple external data sources with automatic fallback mechanisms when a primary source fails or returns incomplete data.

```mermaid
flowchart TD
    client["Client Code<br>(import adata)"] --> API["adata Public API<br>(stock.market, fund.market, etc.)"]
    API --> Facade["Data Access Facades<br>(StockMarket, FundMarket, etc.)"]
    
    subgraph "Data Source Adapters"
        direction LR
        THS["THS Adapter"]
        East["Eastmoney Adapter<br>(stock_market_east.py)"]
        Baidu["Baidu Adapter<br>(stock_market_baidu.py)"]
        Sina["Sina Adapter"]
        QQ["QQ/Tencent Adapter<br>(stock_market_qq.py)"]
    end
    
    Facade --> THS
    Facade --> East
    Facade --> Baidu
    Facade --> Sina
    Facade --> QQ
    
    subgraph "Shared Components"
        Proxy["Proxy Configuration<br>(adata.proxy())"]
        Headers["HTTP Headers<br>(common/headers/)"]
        Cookies["Cookie Management"]
        ErrorHandling["Error Handling<br>(common/exception/)"]
        TypeConversion["Data Type Conversion"]
    end
    
    THS --- Headers
    East --- Headers
    Baidu --- Headers
    Sina --- Headers
    QQ --- Headers
    
    THS --- Cookies
    East --- Cookies
    
    Proxy --- THS
    Proxy --- East
    Proxy --- Baidu
    Proxy --- Sina
    Proxy --- QQ
    
    ErrorHandling --- THS
    ErrorHandling --- East
    ErrorHandling --- Baidu
    ErrorHandling --- Sina
    ErrorHandling --- QQ
    
    THS --> API_THS["THS API Endpoints"]
    East --> API_East["Eastmoney API Endpoints"]
    Baidu --> API_Baidu["Baidu API Endpoints"]
    Sina --> API_Sina["Sina API Endpoints"]
    QQ --> API_QQ["Tencent API Endpoints"]
    
    subgraph "Data Processing"
        DataCleaning["Data Cleaning"]
        DataFrameConstruction["DataFrame Construction"]
        DateHandling["Date Handling"]
        UnitConversion["Unit Conversion"]
    end
    
    THS --> DataCleaning
    East --> DataCleaning
    Baidu --> DataCleaning
    Sina --> DataCleaning
    QQ --> DataCleaning
    
    DataCleaning --> DataFrameConstruction
    DataFrameConstruction --> DateHandling
    DateHandling --> UnitConversion
    UnitConversion --> Facade
```

Sources: [adata/stock/market/stock_market/stock_market.py:1-108](), [adata/stock/market/stock_market/stock_market_baidu.py:1-231](), [adata/common/headers/baidu_headers.py:1-35]()

## Multi-Source Fallback Mechanism

A key architectural feature of `adata` is its automatic fallback mechanism. When the primary data source fails or returns incomplete data, the system transparently falls back to alternative sources. This ensures high data availability without requiring client code to handle these failures.

```mermaid
sequenceDiagram
    participant Client
    participant StockMarket
    participant EastmoneyAdapter
    participant BaiduAdapter
    participant QQAdapter
    
    Client->>StockMarket: get_market_min(stock_code)
    StockMarket->>EastmoneyAdapter: get_market_min(stock_code)
    
    alt Eastmoney returns data
        EastmoneyAdapter-->>StockMarket: Returns DataFrame
        StockMarket-->>Client: Returns DataFrame
    else Eastmoney returns empty DataFrame
        EastmoneyAdapter-->>StockMarket: Returns empty DataFrame
        StockMarket->>BaiduAdapter: get_market_min(stock_code)
        BaiduAdapter-->>StockMarket: Returns DataFrame
        StockMarket-->>Client: Returns DataFrame
    end
    
    Client->>StockMarket: get_market_five(stock_code)
    StockMarket->>QQAdapter: get_market_five(stock_code)
    
    alt QQ returns data
        QQAdapter-->>StockMarket: Returns DataFrame
        StockMarket-->>Client: Returns DataFrame
    else QQ returns empty DataFrame
        QQAdapter-->>StockMarket: Returns empty DataFrame
        StockMarket->>BaiduAdapter: get_market_five(stock_code)
        BaiduAdapter-->>StockMarket: Returns DataFrame
        StockMarket-->>Client: Returns DataFrame
    end
```

The implementation of this pattern can be seen in the `StockMarket` class methods, such as the `get_market_min` method:

```python
def get_market_min(self, stock_code: str = '000001'):
    """
    获取单个股票的今日分时行情
    :param stock_code: 股票代码
    :return: 当日分钟行情数据
    """
    df = self.east_market.get_market_min(stock_code=stock_code)
    if df.empty:
        return self.baidu_market.get_market_min(stock_code=stock_code)
    return df
```

Each method attempts to retrieve data from a primary source first, falling back to secondary sources if necessary.

Sources: [adata/stock/market/stock_market/stock_market.py:45-54](), [adata/stock/market/stock_market/stock_market.py:78-88]()

## Template Method Pattern Implementation

The `adata` package extensively implements the Template Method design pattern to standardize interfaces while allowing source-specific implementations.

```mermaid
classDiagram
    class StockMarketTemplate {
        <<abstract>>
        +_MARKET_COLUMNS
        +_MARKET_MIN_COLUMNS
        +_MARKET_CURRENT_COLUMNS
        +_MARKET_FIVE_COLUMNS
        +_MARKET_BAR_COLUMNS
        +get_market()
        +get_market_min()
        +list_market_current()
    }
    
    class StockMarketEast {
        +get_market()
        +get_market_min()
    }
    
    class StockMarketBaidu {
        +get_market()
        +get_market_min()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketQQ {
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarket {
        -east_market: StockMarketEast
        -baidu_market: StockMarketBaidu
        -qq_market: StockMarketQQ
        -sina_market: StockMarketSina
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    StockMarketTemplate <|-- StockMarketEast
    StockMarketTemplate <|-- StockMarketBaidu
    StockMarketTemplate <|-- StockMarketQQ
    
    StockMarket o-- StockMarketEast
    StockMarket o-- StockMarketBaidu
    StockMarket o-- StockMarketQQ
```

In this pattern:

- The abstract template class (`StockMarketTemplate`) defines standard column structures and method signatures
- Concrete adapter classes (`StockMarketEast`, `StockMarketBaidu`, `StockMarketQQ`) implement source-specific data retrieval and parsing
- The facade class (`StockMarket`) combines multiple adapters and implements the fallback logic

This pattern enables:
1. Consistent interfaces regardless of the underlying data source
2. Easy addition of new data sources without modifying client code
3. Standardized data formats across different sources

Sources: [adata/stock/market/stock_market/stock_market.py:18-107](), [adata/stock/market/stock_market/stock_market_baidu.py:21-224](), [adata/stock/market/stock_market/stock_market_qq.py:18-174]()

## Data Processing Pipeline

Each data source adapter follows a consistent data processing pipeline to transform raw API responses into standardized pandas DataFrames:

1. **Request Formation**: Construct the appropriate URL and parameters
2. **HTTP Request**: Send the request with appropriate headers and proxy settings
3. **Response Parsing**: Extract relevant data from JSON/HTML responses
4. **Data Cleaning**: Handle missing values, remove invalid records
5. **Type Conversion**: Convert strings to appropriate numeric or datetime types
6. **Standardization**: Normalize column names and formats to match defined standards

Example from `StockMarketBaidu.get_market`:

```python
# Data cleaning, removing records with zero volume and amount
result_df.replace('--', None, inplace=True)
result_df.replace('', None, inplace=True)
result_df['amount'] = result_df['amount'].astype(float)
result_df['volume'] = result_df['volume'].astype(float)
result_df = result_df[(result_df['amount'] > 0) | (result_df['volume'] > 0)]
result_df['change'] = result_df['change'].str.replace('+', '').astype(float)
result_df['change_pct'] = result_df['change_pct'].str.replace('+', '').astype(float)
```

This pipeline ensures that regardless of which data source is used, the returned data has a consistent structure and format.

Sources: [adata/stock/market/stock_market/stock_market_baidu.py:88-95](), [adata/stock/market/capital_flow/stock_capital_flow_baidu.py:25-100]()

## Error Handling and Proxy Configuration

### Error Handling

The package implements robust error handling through decorators and try-except blocks. The `@handler_null` decorator is extensively used to catch exceptions and return empty DataFrames when errors occur, allowing the fallback mechanism to activate.

Example usage of the error handling decorator:

```python
@handler_null
def get_market_min(self, stock_code: str = '000001'):
    # Implementation that might throw exceptions...
```

### Proxy Configuration

To handle API rate limits or regional restrictions, `adata` provides global proxy configuration:

```python
import adata

# Set up a proxy for all subsequent requests
adata.proxy(is_proxy=True, ip='60.167.21.27:1133')

# Alternative: use a proxy URL to dynamically fetch proxies
adata.proxy(is_proxy=True, proxy_url='http://example.com/proxy')
```

For more detailed information on proxy configuration and error handling, see [Proxy Configuration and Error Handling](#6.3).

Sources: [README.md:107-124](), [adata/stock/market/stock_market/stock_market_baidu.py:29-99]()

## HTTP Request Configuration

HTTP requests are configured with appropriate headers to mimic browser behavior and avoid detection as automated scripts. These headers are defined in the `common/headers` module and used across all data source adapters.

Example of Baidu API headers:

```python
json_headers = {
    'Host': 'finance.pae.baidu.com',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/110.0',
    'Accept': 'application/vnd.finance-web.v1+json',
    'Accept-Language': 'zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2',
    'Accept-Encoding': 'gzip, deflate, br',
    'Content-Type': 'application/json',
    'Origin': 'https://gushitong.baidu.com',
    'Connection': 'keep-alive',
    'Referer': 'https://gushitong.baidu.com/',
    'Cookie': cookie
}
```

Sources: [adata/common/headers/baidu_headers.py:8-20]()

## Versioning and Evolution

The `adata` package follows a systematic versioning scheme defined in `__version__.py`. Version numbers are generated using major, minor, and patch components, with optional prerelease and revision indicators.

```python
VERSION = (2, 9, 1)
PRERELEASE = None  # alpha, beta or rc
REVISION = None

__version__ = generate_version(VERSION, prerelease=PRERELEASE, revision=REVISION)
```

The package development follows a roadmap outlined in the README:

| Version | Focus | Status |
|---------|-------|--------|
| 0.x.x | Stock data | Released |
| 1.x.x | Stock data | Released |
| 2.x.x | Funds, Bonds | In development |
| 3.x.x | Future plans | Scheduled |

Regular updates are documented in the `HISTORY.md` file, tracking new features and bug fixes.

Sources: [adata/__version__.py:1-24](), [HISTORY.md:1-76](), [README.md:249-257]()

## Testing Framework

The package includes utilities for testing and data validation, such as CSV generation tools for comparing outputs against expected results. The testing infrastructure helps ensure data consistency across versions and data sources.

These tools are found in the `tests` directory, with utilities like `csv_utils.py` for generating reference data files for comparison testing.

Sources: [tests/utils/csv_utils.py:1-32]()

## Conclusion

The technical architecture of the `adata` package is designed to provide robust, reliable access to financial data from multiple sources. Key architectural features include:

1. **Modular design** with specialized components for different types of financial data
2. **Template Method pattern** for standardizing interfaces while enabling source-specific implementations
3. **Multi-source fallback mechanism** to ensure high data availability
4. **Standardized data processing pipeline** for consistent output formats
5. **Robust error handling and proxy configuration** to address external API limitations

This architecture allows the system to be resilient against individual data source failures while providing a consistent interface to client code. The modular design also facilitates ongoing expansion to cover additional data types and sources.

For information on data source integration, see [Data Source Integration](#6.1). For more details on proxy configuration, see [Proxy Configuration and Error Handling](#6.3).

---

# Page: Data Source Integration

# Data Source Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/headers/baidu_headers.py](adata/common/headers/baidu_headers.py)
- [adata/stock/market/capital_flow/stock_capital_flow_baidu.py](adata/stock/market/capital_flow/stock_capital_flow_baidu.py)
- [adata/stock/market/index_market/market_index.py](adata/stock/market/index_market/market_index.py)
- [adata/stock/market/index_market/market_index_east.py](adata/stock/market/index_market/market_index_east.py)
- [adata/stock/market/stock_market/stock_market.py](adata/stock/market/stock_market/stock_market.py)
- [adata/stock/market/stock_market/stock_market_baidu.py](adata/stock/market/stock_market/stock_market_baidu.py)
- [adata/stock/market/stock_market/stock_market_east.py](adata/stock/market/stock_market/stock_market_east.py)
- [adata/stock/market/stock_market/stock_market_qq.py](adata/stock/market/stock_market/stock_market_qq.py)

</details>



## Purpose

This document details how the `adata` package integrates with various external financial data sources. It explains the architectural patterns used to abstract data source implementations, the fallback mechanisms implemented for reliability, and how HTTP connections are managed across different providers. For information about proxy configuration and detailed error handling, see [Proxy Configuration and Error Handling](#6.3).

## Overview

The `adata` package retrieves financial data from multiple Chinese financial data providers, including Eastmoney, Tonghuashun (THS), Baidu Finance, Sina Finance, and Tencent Finance. The system employs adapter and facade patterns to create a unified interface while managing the complexity of different data sources.

```mermaid
flowchart TB
    subgraph "User Application"
        client["Client Code"]
    end
    
    client --> API["adata Public API"]
    
    subgraph "Integration Layer"
        API --> Facades["Data Facades"]
        Facades --> Adapters["Data Source Adapters"]
    end
    
    subgraph "External Data Sources"
        direction LR
        Adapters --> East["Eastmoney API"]
        Adapters --> THS["TongHuaShun API"]
        Adapters --> Baidu["Baidu Finance API"]
        Adapters --> Sina["Sina Finance API"]
        Adapters --> QQ["Tencent/QQ Finance API"]
    end
    
    subgraph "Shared Components"
        Requests["HTTP Request Utils"]
        Headers["Headers Management"]
        ErrorHandler["Error Handling"]
        ProxyConfig["Proxy Configuration"]
    end
    
    Adapters --> Requests
    Requests --> Headers
    Requests --> ProxyConfig
    Adapters --> ErrorHandler
```

Sources: [adata/stock/market/stock_market/stock_market.py](), [adata/stock/market/index_market/market_index.py]()

## Integration Architecture

### Template Method Pattern

The `adata` package uses the Template Method pattern to define the standard interface for each data domain while allowing specific implementations to vary by data source.

```mermaid
classDiagram
    class StockMarketTemplate {
        <<abstract>>
        +_MARKET_COLUMNS
        +_MARKET_MIN_COLUMNS
        +_MARKET_FIVE_COLUMNS
        +_MARKET_BAR_COLUMNS
        +_MARKET_CURRENT_COLUMNS
        +get_market()
        +get_market_min()
        +get_market_five()
        +get_market_bar()
        +list_market_current()
    }
    
    class StockMarketEast {
        +get_market()
        +get_market_min()
    }
    
    class StockMarketBaiDu {
        +get_market()
        +get_market_min()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketQQ {
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketSina {
        +list_market_current()
    }
    
    StockMarketTemplate <|-- StockMarketEast
    StockMarketTemplate <|-- StockMarketBaiDu
    StockMarketTemplate <|-- StockMarketQQ
    StockMarketTemplate <|-- StockMarketSina
```

Sources: [adata/stock/market/stock_market/stock_market_template.py](), [adata/stock/market/stock_market/stock_market_east.py](), [adata/stock/market/stock_market/stock_market_baidu.py](), [adata/stock/market/stock_market/stock_market_qq.py]()

Each concrete adapter implements the methods relevant to the capabilities of its data source:

- **Eastmoney**: Specializes in historical market data and minute-level data
- **Baidu Finance**: Provides comprehensive data including market depth and trade details
- **Tencent/QQ Finance**: Offers real-time quotes and market depth
- **Sina Finance**: Focuses on current market data for multiple stocks

### Facade Pattern and Multi-Source Fallback

The facade classes (e.g., `StockMarket`, `StockMarketIndex`) aggregate multiple data source adapters and implement a fallback mechanism for improved reliability.

```mermaid
sequenceDiagram
    participant Client
    participant Facade as "StockMarket"
    participant Primary as "East Adapter"
    participant Secondary as "Baidu Adapter"
    participant Tertiary as "QQ/Sina Adapter"
    
    Client->>Facade: get_market_min(stock_code)
    Facade->>Primary: get_market_min(stock_code)
    
    alt Primary source successful
        Primary-->>Facade: Return data
        Facade-->>Client: Return data
    else Primary source fails
        Primary-->>Facade: Empty DataFrame
        Facade->>Secondary: get_market_min(stock_code)
        
        alt Secondary source successful
            Secondary-->>Facade: Return data
            Facade-->>Client: Return data
        else Secondary source fails
            Secondary-->>Facade: Empty DataFrame
            Facade->>Tertiary: get_market_min(stock_code)
            
            alt Tertiary source successful
                Tertiary-->>Facade: Return data
                Facade-->>Client: Return data
            else All sources failed
                Tertiary-->>Facade: Empty DataFrame
                Facade-->>Client: Empty DataFrame
            end
        end
    end
```

Sources: [adata/stock/market/stock_market/stock_market.py:45-54](), [adata/stock/market/stock_market/stock_market.py:56-76](), [adata/stock/market/index_market/market_index.py:21-31]()

The facade class implementation for `StockMarket` shows this pattern clearly:

1. The class initializes all available adapters: `east_market`, `baidu_market`, `qq_market`, and `sina_market`
2. When a method like `get_market_min()` is called, it tries the primary data source first (Eastmoney)
3. If the primary source fails (returns empty DataFrame), it falls back to a secondary source (Baidu)
4. Some methods like `list_market_current()` try Sina first, then QQ/Tencent

This approach provides resilience against individual data source failures and maximizes data availability.

## HTTP Request Management

### Headers and Cookies

Each data source requires specific HTTP headers and cookies for successful API access. The package manages these in dedicated header modules.

```mermaid
flowchart LR
    subgraph "Data Source Adapters"
        BaiduAdapter["StockMarketBaiDu"]
        EastAdapter["StockMarketEast"]
        QQAdapter["StockMarketQQ"]
        SinaAdapter["StockMarketSina"]
    end
    
    subgraph "Headers Management"
        BaiduHeaders["baidu_headers.py"]
        EastHeaders["east_headers.py"]
        QQHeaders["qq_headers.py"]
        SinaHeaders["sina_headers.py"]
    end
    
    BaiduAdapter -->|uses| BaiduHeaders
    EastAdapter -->|uses| EastHeaders
    QQAdapter -->|uses| QQHeaders
    SinaAdapter -->|uses| SinaHeaders
    
    subgraph "HTTP Request Utilities"
        RequestUtil["requests.py"]
    end
    
    BaiduAdapter -->|makes requests via| RequestUtil
    EastAdapter -->|makes requests via| RequestUtil
    QQAdapter -->|makes requests via| RequestUtil
    SinaAdapter -->|makes requests via| RequestUtil
```

Sources: [adata/common/headers/baidu_headers.py](), [adata/stock/market/stock_market/stock_market_baidu.py:117-118]()

The header management is demonstrated in Baidu headers implementation:

```python
json_headers = {
    'Host': 'finance.pae.baidu.com',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/110.0',
    'Accept': 'application/vnd.finance-web.v1+json',
    'Accept-Language': 'zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2',
    'Accept-Encoding': 'gzip, deflate, br',
    'Content-Type': 'application/json',
    'Origin': 'https://gushitong.baidu.com',
    'Connection': 'keep-alive',
    'Referer': 'https://gushitong.baidu.com/',
    'Cookie': cookie
}
```

### Request and Error Handling

The package employs a standardized approach to HTTP requests and error handling across all data sources.

```mermaid
sequenceDiagram
    participant Adapter as "Data Source Adapter"
    participant Handler as "@handler_null Decorator"
    participant Requests as "requests.request()"
    participant API as "External API"
    
    Adapter->>Handler: Method call (decorated with @handler_null)
    Handler->>Adapter: Continue execution
    
    Adapter->>Requests: request('get', url, headers, proxies)
    Requests->>API: HTTP Request
    API-->>Requests: JSON Response
    Requests-->>Adapter: Response object
    
    alt JSON parsing successful
        Adapter->>Adapter: Parse data and create DataFrame
        Adapter-->>Handler: Return DataFrame
        Handler-->>Adapter: Pass through result
    else Exception occurs
        Adapter--xHandler: Exception
        Handler->>Handler: Catch exception
        Handler-->>Adapter: Return empty DataFrame
    end
```

Sources: [adata/common/exception/handler.py](), [adata/stock/market/stock_market/stock_market_baidu.py:29-30](), [adata/stock/market/stock_market/stock_market_east.py:27-28]()

Key components of the error handling flow:

1. Methods in data source adapters are decorated with `@handler_null`
2. The decorator catches exceptions and returns an empty DataFrame when errors occur
3. This prevents failures from propagating to the client code
4. The facade layer provides additional resilience through multi-source fallback

## Integration Examples

### Stock Market Data Integration

The integration of stock market data sources demonstrates all the key patterns:

```mermaid
flowchart TB
    Client["Client Code"] --> StockMarket["StockMarket Class"]
    
    subgraph "Adapter Implementation"
        StockMarket --> East["StockMarketEast"]
        StockMarket --> Baidu["StockMarketBaiDu"]
        StockMarket --> QQ["StockMarketQQ"]
        StockMarket --> Sina["StockMarketSina"]
    end
    
    subgraph "API Endpoints"
        East --> EastDailyAPI["push2his.eastmoney.com/api/qt/stock/kline/get"]
        East --> EastMinAPI["push2.eastmoney.com/api/qt/stock/trends2/get"]
        
        Baidu --> BaiduDailyAPI["finance.pae.baidu.com/selfselect/getstockquotation"]
        Baidu --> BaiduMinAPI["finance.pae.baidu.com/vapi/v1/getquotation"]
        
        QQ --> QQQuoteAPI["qt.gtimg.cn"]
        QQ --> QQDepthAPI["web.sqt.gtimg.cn/q"]
        
        Sina --> SinaAPI["hq.sinajs.cn"]
    end
```

Sources: [adata/stock/market/stock_market/stock_market.py:17-28](), [adata/stock/market/stock_market/stock_market_east.py:27-37](), [adata/stock/market/stock_market/stock_market_baidu.py:29-50]()

### Method Priority and Data Source Selection

The table below shows which data sources are prioritized for different market data operations:

| Operation | Primary Source | Secondary Source | Tertiary Source |
|-----------|---------------|------------------|-----------------|
| Daily market data | Eastmoney | - | - |
| Minute-level data | Eastmoney | Baidu | - |
| Current market data | Sina | QQ/Tencent | - | 
| Five-level market depth | QQ/Tencent | Baidu | - |
| Trade bar data | Baidu | QQ/Tencent | - |

Sources: [adata/stock/market/stock_market/stock_market.py:30-99]()

## Data Format Standardization

Each adapter transforms source-specific data formats into standardized pandas DataFrames with consistent column names, regardless of the data source:

```mermaid
flowchart LR
    subgraph "Raw Data Formats"
        BaiduJSON["Baidu JSON Response"]
        EastJSON["Eastmoney JSON Response"]
        QQCSV["QQ CSV-like Response"]
        SinaText["Sina Text Response"]
    end
    
    subgraph "Adapter Processing"
        Parse["Parse Response"]
        Extract["Extract Data"]
        Transform["Transform Values"]
        Standardize["Standardize Columns"]
    end
    
    subgraph "Standardized Output"
        DataFrame["Pandas DataFrame with Standard Columns"]
    end
    
    BaiduJSON --> Parse
    EastJSON --> Parse
    QQCSV --> Parse
    SinaText --> Parse
    
    Parse --> Extract
    Extract --> Transform
    Transform --> Standardize
    Standardize --> DataFrame
```

Sources: [adata/stock/market/stock_market/stock_market_baidu.py:79-95](), [adata/stock/market/stock_market/stock_market_east.py:62-76]()

## Conclusion

The data source integration in the `adata` package demonstrates several key design patterns that provide a robust foundation for financial data retrieval:

1. **Template Method Pattern**: Standardizes interfaces while allowing source-specific implementations
2. **Adapter Pattern**: Transforms external data formats into standardized internal structures
3. **Facade Pattern**: Aggregates multiple data sources behind a unified interface
4. **Multi-Source Fallback**: Provides resilience against individual data source failures

This architecture allows the package to be extended with new data sources while maintaining a consistent interface for client code. The robust error handling and fallback mechanisms ensure that the system can continue to operate even when individual data sources are unavailable.

---

# Page: Template Method Pattern

# Template Method Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/stock/info/concept/__init__.py](adata/stock/info/concept/__init__.py)
- [adata/stock/market/concepth_market/__init__.py](adata/stock/market/concepth_market/__init__.py)
- [adata/stock/market/concepth_market/concept_market_east.py](adata/stock/market/concepth_market/concept_market_east.py)
- [adata/stock/market/concepth_market/concept_market_template.py](adata/stock/market/concepth_market/concept_market_template.py)
- [adata/stock/market/concepth_market/concept_market_ths.py](adata/stock/market/concepth_market/concept_market_ths.py)
- [adata/stock/market/index_market/market_index_template.py](adata/stock/market/index_market/market_index_template.py)
- [adata/stock/market/index_market/market_index_ths.py](adata/stock/market/index_market/market_index_ths.py)
- [adata/stock/market/stock_market/stock_market.py](adata/stock/market/stock_market/stock_market.py)
- [adata/stock/market/stock_market/stock_market_baidu.py](adata/stock/market/stock_market/stock_market_baidu.py)
- [adata/stock/market/stock_market/stock_market_qq.py](adata/stock/market/stock_market/stock_market_qq.py)

</details>



This page documents the implementation and usage of the Template Method Pattern within the adata package. The Template Method Pattern is a behavioral design pattern that defines the skeleton of an algorithm in a base class, allowing subclasses to override specific steps without changing the algorithm's structure. In the adata package, this pattern is extensively used for data acquisition from various financial data sources, providing a consistent interface while handling source-specific implementation details.

For information about data source integration, see [Data Source Integration](#6.1).

## Overview of the Template Method Pattern in adata

The adata package uses the Template Method Pattern to standardize data retrieval operations across multiple financial data sources. This implementation provides several key benefits:

1. Consistent data structure and column naming across different data sources
2. Standardized error handling and response processing
3. Source-specific implementation details hidden behind common interfaces
4. Built-in fallback mechanisms for resilient data retrieval

```mermaid
classDiagram
    class BaseTemplate {
        <<abstract>>
        +standard_columns
        +get_data()
    }
    
    class ConcreteImplementationA {
        +get_data()
    }
    
    class ConcreteImplementationB {
        +get_data()
    }
    
    class Facade {
        -implementationA
        -implementationB
        +get_data()
    }
    
    BaseTemplate <|-- ConcreteImplementationA
    BaseTemplate <|-- ConcreteImplementationB
    Facade o-- ConcreteImplementationA
    Facade o-- ConcreteImplementationB
```

Sources: [adata/stock/market/stock_market/stock_market_template.py](), [adata/stock/market/stock_market/stock_market.py:17-29]()

## Template Method in Stock Market Module

The Stock Market module implements the Template Method Pattern through the `StockMarketTemplate` abstract base class, which defines standard columns and interface methods. Concrete implementations for different data sources (East Money, Baidu, Tencent/QQ, Sina) inherit from this template and provide source-specific implementations.

```mermaid
classDiagram
    class StockMarketTemplate {
        <<abstract>>
        +_MARKET_COLUMNS
        +_MARKET_MIN_COLUMNS
        +_MARKET_CURRENT_COLUMNS
        +_MARKET_FIVE_COLUMNS
        +_MARKET_BAR_COLUMNS
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketEast {
        +get_market()
        +get_market_min()
    }
    
    class StockMarketBaiDu {
        +get_market()
        +get_market_min()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketQQ {
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketSina {
        +list_market_current()
    }
    
    class StockMarket {
        -east_market
        -baidu_market
        -qq_market
        -sina_market
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    StockMarketTemplate <|-- StockMarketEast
    StockMarketTemplate <|-- StockMarketBaiDu
    StockMarketTemplate <|-- StockMarketQQ
    StockMarketTemplate <|-- StockMarketSina
    
    StockMarket o-- StockMarketEast
    StockMarket o-- StockMarketBaiDu
    StockMarket o-- StockMarketQQ
    StockMarket o-- StockMarketSina
```

Sources: [adata/stock/market/stock_market/stock_market.py:18-29](), [adata/stock/market/stock_market/stock_market_baidu.py:21-27](), [adata/stock/market/stock_market/stock_market_qq.py:18-25]()

### StockMarketTemplate Structure

The template class defines standardized column structures for different types of market data:

- `_MARKET_COLUMNS` - Daily or periodic stock data (OHLC)
- `_MARKET_MIN_COLUMNS` - Minute-level intraday data
- `_MARKET_CURRENT_COLUMNS` - Current market data
- `_MARKET_FIVE_COLUMNS` - Five-level order book data
- `_MARKET_BAR_COLUMNS` - Time and sales transaction data

It also declares abstract methods that subclasses must implement, such as:

- `get_market()` - Retrieves historical market data
- `get_market_min()` - Retrieves intraday minute data
- `list_market_current()` - Retrieves current market data for multiple stocks
- `get_market_five()` - Retrieves order book data
- `get_market_bar()` - Retrieves time and sales data

Sources: [adata/stock/market/stock_market/stock_market_baidu.py:30-148](), [adata/stock/market/stock_market/stock_market_qq.py:27-173]()

### Concrete Implementations

Each concrete implementation (`StockMarketEast`, `StockMarketBaiDu`, `StockMarketQQ`, `StockMarketSina`) provides source-specific logic for:

1. URL construction
2. API requests
3. Response parsing
4. Data cleaning and standardization
5. Error handling

For example, in `StockMarketBaiDu.get_market()`:

```python
@handler_null
def get_market(self, stock_code: str = '000001', start_date='1990-01-01', end_date=None, k_type=1, adjust_type: int = 1):
    # 1. Construct API URL
    api_url = f"https://finance.pae.baidu.com/selfselect/getstockquotation?all=1&isIndex=false&isBk=false&" \
              f"isBlock=false&isFutures=false&isStock=true&newFormat=1&group=quotation_kline_ab&finClientType=pc&" \
              f"code={stock_code}&start_time={start_date} 00:00:00&ktype={k_type}"
    
    # 2. Make request with retries
    res_json = None
    for i in range(3):
        res = requests.request('get', api_url, headers=baidu_headers.json_headers, proxies={})
        res_json = res.json()
        if res_json['ResultCode'] == '0':
            break
        time.sleep(2)
    
    # 3. Parse response
    # Handle empty results
    # Process data
    
    # 4. Standardize data structure
    # Apply column renaming
    # Convert data types
    
    # 5. Clean data
    # Remove invalid entries
    # Format values
    
    return result_df
```

Sources: [adata/stock/market/stock_market/stock_market_baidu.py:29-96]()

### Facade Pattern with Fallback Mechanism

The `StockMarket` class implements the Facade pattern, aggregating all source-specific implementations and providing a unified interface to clients. It also implements a fallback mechanism that tries alternative data sources when the primary one fails.

```mermaid
sequenceDiagram
    participant Client
    participant StockMarket
    participant EastMoney
    participant Baidu
    participant QQ
    participant Sina
    
    Client->>StockMarket: get_market_min(stock_code)
    StockMarket->>EastMoney: get_market_min(stock_code)
    
    alt EastMoney Success
        EastMoney-->>StockMarket: data
        StockMarket-->>Client: data
    else EastMoney Failure
        EastMoney-->>StockMarket: empty DataFrame
        StockMarket->>Baidu: get_market_min(stock_code)
        Baidu-->>StockMarket: data
        StockMarket-->>Client: data
    end
    
    Client->>StockMarket: list_market_current(code_list)
    StockMarket->>Sina: list_market_current(code_list)
    
    alt Sina Success
        Sina-->>StockMarket: data
        StockMarket-->>Client: data
    else Sina Failure
        Sina-->>StockMarket: empty DataFrame
        StockMarket->>QQ: list_market_current(code_list)
        QQ-->>StockMarket: data
        StockMarket-->>Client: data
    end
```

Sources: [adata/stock/market/stock_market/stock_market.py:45-54](), [adata/stock/market/stock_market/stock_market.py:56-76]()

For example, in `StockMarket.get_market_min()`:

```python
def get_market_min(self, stock_code: str = '000001'):
    """
    获取单个股票的今日分时行情
    :param stock_code: 股票代码
    :return: 当日分钟行情数据
    """
    df = self.east_market.get_market_min(stock_code=stock_code)
    if df.empty:
        return self.baidu_market.get_market_min(stock_code=stock_code)
    return df
```

Sources: [adata/stock/market/stock_market/stock_market.py:45-54]()

And in `StockMarket.list_market_current()`:

```python
def list_market_current(self, code_list=None):
    """
    获取多个股票最新行情信息
    :param code_list: 股票代码
    :return: 当前最新的行情价格信息
    """
    if code_list is None:
        return pd.DataFrame()
    # 1. 先查询新浪
    df = self.sina_market.list_market_current(code_list=code_list)
    # 2. 然后腾讯
    if df.empty:
        df = self.qq_market.list_market_current(code_list=code_list)
    return df
```

Sources: [adata/stock/market/stock_market/stock_market.py:56-76]()

## Template Method in Index Market Module

The Index Market module follows a similar pattern with `StockMarketIndexTemplate` as the abstract base class that defines standard methods and column structures for market index data.

```mermaid
classDiagram
    class StockMarketIndexTemplate {
        <<abstract>>
        +_MARKET_INDEX_BASE_COLUMNS
        +_MARKET_INDEX_COLUMNS
        +_MARKET_INDEX_MIN_COLUMNS
        +_MARKET_INDEX_CURRENT_COLUMNS
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }
    
    class StockMarketIndexThs {
        +get_market_index()
        +get_market_index_min()
        +get_market_index_current()
    }
    
    StockMarketIndexTemplate <|-- StockMarketIndexThs
```

Sources: [adata/stock/market/index_market/market_index_template.py:9-47](), [adata/stock/market/index_market/market_index_ths.py:20-28]()

### StockMarketIndexTemplate Structure

The template class defines standardized column structures for different types of index data:

- `_MARKET_INDEX_BASE_COLUMNS` - Base columns for index data
- `_MARKET_INDEX_COLUMNS` - Extended columns for daily index data
- `_MARKET_INDEX_MIN_COLUMNS` - Minute-level intraday index data
- `_MARKET_INDEX_CURRENT_COLUMNS` - Current index data

It also declares abstract methods for index data retrieval:

- `get_market_index()` - Retrieves historical index data
- `get_market_index_min()` - Retrieves intraday minute index data
- `get_market_index_current()` - Retrieves current index data

Sources: [adata/stock/market/index_market/market_index_template.py:13-47]()

## Template Method in Concept Market Module

The Concept Market module also implements the Template Method Pattern through the `ConceptMarketTemplate` abstract base class, with concrete implementations for different data sources.

```mermaid
classDiagram
    class ConceptMarketTemplate {
        <<abstract>>
        +_MARKET_COLUMNS
        +_MARKET_CONCEPT_MIN_COLUMNS
        +_MARKET_CONCEPT_CURRENT_COLUMNS
    }
    
    class ConceptMarketThs {
        +get_market_concept_ths()
        +get_market_concept_min_ths()
        +get_market_concept_current_ths()
    }
    
    class ConceptMarketEase {
        +get_market_concept_east()
        +get_market_concept_min_east()
        +get_market_concept_current_east()
    }
    
    class StockMarketConcept {
    }
    
    ConceptMarketTemplate <|-- ConceptMarketThs
    ConceptMarketTemplate <|-- ConceptMarketEase
    
    ConceptMarketThs <|-- StockMarketConcept
    ConceptMarketEase <|-- StockMarketConcept
```

Sources: [adata/stock/market/concepth_market/concept_market_template.py:7-16](), [adata/stock/market/concepth_market/concept_market_ths.py:21-26](), [adata/stock/market/concepth_market/concept_market_east.py:18-23](), [adata/stock/market/concepth_market/__init__.py:8-14]()

### Multiple Inheritance Strategy

Unlike the Stock Market module, which uses composition, the Concept Market module uses multiple inheritance to combine implementations from different sources:

```python
class StockMarketConcept(ConceptMarketEase, ConceptMarketThs):
    def __init__(self) -> None:
        super().__init__()
```

Sources: [adata/stock/market/concepth_market/__init__.py:12-14]()

This approach allows the `StockMarketConcept` class to directly expose methods from both parent classes, presenting a unified interface without needing to delegate to composed objects.

## Error Handling in Template Methods

The template method implementations in adata include robust error handling mechanisms:

1. **Decorator-based error handling**: Many methods are decorated with `@handler_null` to catch and handle exceptions consistently.

```python
@handler_null
def get_market_min(self, stock_code: str = '000001'):
    # Implementation details...
```

2. **Empty result handling**: Methods check for empty results and return standardized empty DataFrames with the correct column structure.

```python
if not result:
    return pd.DataFrame(data=[], columns=self._MARKET_COLUMNS)
```

3. **Retries**: Methods implement retry logic for transient network errors.

```python
for i in range(3):
    res = requests.request('get', api_url, headers=baidu_headers.json_headers, proxies={})
    res_json = res.json()
    if res_json['ResultCode'] == '0':
        break
    time.sleep(2)
```

Sources: [adata/stock/market/stock_market/stock_market_baidu.py:29-30](), [adata/stock/market/stock_market/stock_market_baidu.py:98-120]()

## Benefits of the Template Method Pattern in adata

The implementation of the Template Method Pattern in the adata package provides several key benefits:

1. **Standardized Data Format**: All data sources return data with consistent column names and data types, making it easier for clients to process data regardless of the source.

2. **Source Abstraction**: Clients don't need to know the details of each data source's API, they simply request data through the unified interface.

3. **Fallback Resilience**: The system can automatically fall back to alternative data sources when the primary source fails, increasing the reliability of data retrieval.

4. **Extensibility**: New data sources can be added by creating new concrete implementations without changing the client code.

5. **Code Reuse**: Common functionality is defined in the abstract base classes, reducing duplication across implementations.

```mermaid
flowchart TD
    Client["Client Code"] --> Facade["Unified Data Access Interface"]
    
    subgraph "Template Method Pattern"
        direction TB
        Facade --> StockMarket["StockMarket"]
        Facade --> IndexMarket["StockMarketIndex"]
        Facade --> ConceptMarket["StockMarketConcept"]
        
        StockMarket --> |Primary| East["StockMarketEast"]
        StockMarket --> |Fallback 1| Baidu["StockMarketBaiDu"]
        StockMarket --> |Fallback 2| QQ["StockMarketQQ"]
        StockMarket --> |Fallback 3| Sina["StockMarketSina"]
        
        IndexMarket --> THS_Index["StockMarketIndexThs"]
        
        ConceptMarket --> THS_Concept["ConceptMarketThs"]
        ConceptMarket --> East_Concept["ConceptMarketEase"]
    end
    
    subgraph "Data Sources"
        direction LR
        East --> EastMoneyAPI["EastMoney API"]
        Baidu --> BaiduAPI["Baidu Finance API"]
        QQ --> TencentAPI["Tencent Finance API"]
        Sina --> SinaAPI["Sina Finance API"]
        THS_Index --> THSAPI1["THS API"]
        THS_Concept --> THSAPI2["THS API"]
        East_Concept --> EastMoneyAPI2["EastMoney API"]
    end
```

Sources: [adata/stock/market/stock_market/stock_market.py](), [adata/stock/market/index_market/market_index_ths.py](), [adata/stock/market/concepth_market/__init__.py]()

## Summary

The Template Method Pattern is extensively used throughout the adata package to provide a consistent interface for accessing financial data from multiple sources. By defining standard column structures and method interfaces in abstract base classes, and implementing source-specific logic in concrete subclasses, the system achieves a high degree of flexibility, extensibility, and resilience.

The pattern is applied in several key modules:
- Stock Market Module: Uses composition and fallback mechanisms
- Index Market Module: Implements standardized interfaces for index data
- Concept Market Module: Uses multiple inheritance to combine implementations

This approach allows the adata package to seamlessly switch between data sources, handle errors gracefully, and present a unified interface to clients, all while maintaining the flexibility to add new data sources in the future.

---

# Page: Proxy Configuration and Error Handling

# Proxy Configuration and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [adata/__version__.py](adata/__version__.py)
- [adata/bond/cache/__init__.py](adata/bond/cache/__init__.py)
- [adata/common/base/base_ths.py](adata/common/base/base_ths.py)
- [adata/common/utils/cookie.py](adata/common/utils/cookie.py)
- [adata/sentiment/cache/__init__.py](adata/sentiment/cache/__init__.py)
- [tests/utils/csv_utils.py](tests/utils/csv_utils.py)

</details>



This page explains how to configure proxies and manage error handling in the adata package. Proxy configuration allows you to route data requests through intermediary servers to bypass access restrictions, while the error handling system ensures reliable data retrieval across multiple sources.

For information about how data sources are integrated, see [Data Source Integration](#6.1). For details on the Template Method pattern used to structure data retrieval, see [Template Method Pattern](#6.2).

## Proxy Configuration

The adata package allows configuring proxies at a global level, affecting all subsequent API calls until reconfigured. This is particularly useful when facing access restrictions from data sources or when operating in environments with limited direct internet connectivity.

### Proxy Configuration API

```mermaid
flowchart TD
    User["User Code"] -->|"adata.proxy(is_proxy=True, ip='123.45.67.89:1234')"| ProxyFunc["adata.proxy() Function"]
    ProxyFunc -->|"Configures"| GlobalSettings["Global Proxy Settings"]
    GlobalSettings -->|"Applied to"| RequestModule["common.requests Module"]
    
    RequestModule -->|"HTTP requests"| THSAdapter["THS Adapter"]
    RequestModule -->|"HTTP requests"| EastAdapter["Eastmoney Adapter"]
    RequestModule -->|"HTTP requests"| BaiduAdapter["Baidu Adapter"]
    RequestModule -->|"HTTP requests"| SinaAdapter["Sina Adapter"]
    RequestModule -->|"HTTP requests"| QQAdapter["QQ/Tencent Adapter"]
    
    THSAdapter -->|"API calls"| THSExternal["THS API"]
    EastAdapter -->|"API calls"| EastExternal["Eastmoney API"]
    BaiduAdapter -->|"API calls"| BaiduExternal["Baidu API"]
    SinaAdapter -->|"API calls"| SinaExternal["Sina API"]
    QQAdapter -->|"API calls"| QQExternal["Tencent API"]
```

Sources: [README.md:107-124]()

### Usage Examples

The `proxy()` function accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `is_proxy` | bool | Enable or disable proxy functionality |
| `ip` | str | Direct proxy specification in format "IP:PORT" |
| `proxy_url` | str | URL to a service that returns proxy information |

Basic usage examples:

```python
import adata

# Enable proxy with specific IP and port
adata.proxy(is_proxy=True, ip='60.167.21.27:1133')

# Using a proxy service URL (alternative to direct IP)
adata.proxy(is_proxy=True, proxy_url='http://your-proxy-service.com/get-proxy')

# Disable proxy
adata.proxy(is_proxy=False)

# After configuring proxy, make your API calls
res_df = adata.stock.info.all_code()
```

Sources: [README.md:111-117]()

### Best Practices

1. **Test before large operations**: Always verify your proxy configuration with a simple API call before running extensive data retrieval operations.

2. **Handle proxy failures**: If your proxy becomes unavailable, you can reset the configuration with a new proxy.

3. **Proxy pools**: For high-volume applications, consider implementing a proxy rotation mechanism using the `proxy_url` parameter.

4. **Automatic fallback**: Consider implementing code that falls back to direct connections when proxies fail.

## Error Handling Mechanisms

The adata package implements robust error handling across its data acquisition layers. This ensures that temporary failures in data sources don't result in application failures.

### Basic Error Handling Flow

```mermaid
flowchart TD
    Request["HTTP Request"] -->|"Send"| ExternalAPI["External API"]
    ExternalAPI -->|"Response"| ResponseHandler["Response Handler"]
    
    ResponseHandler -->|"Success"| DataProcessor["Data Processor"]
    ResponseHandler -->|"Error"| ErrorHandler["Error Handler"]
    
    ErrorHandler -->|"Retry logic"| RetryDecision["Retry Decision"]
    RetryDecision -->|"Retry"| Request
    RetryDecision -->|"Max retries exceeded"| FallbackMechanism["Fallback Mechanism"]
    
    FallbackMechanism -->|"Try alternative"| AlternativeSource["Alternative Data Source"]
    FallbackMechanism -->|"No alternatives"| ErrorResponse["Error Response to User"]
    
    AlternativeSource -->|"Request"| AlternativeAPI["Alternative API"]
    AlternativeAPI -->|"Response"| ResponseHandler
```

Sources: [adata/common/base/base_ths.py:28-45]()

### Implementation Examples

The BaseThs class provides an example of basic retry logic in the `_get_text` method:

```python
def _get_text(self, api_url, code):
    """
    获取同花顺的请求 text
    :param api_url: url
    :param code: 代码
    :return:
    """
    headers = copy.deepcopy(ths_headers.text_headers)
    headers['Host'] = 'd.10jqka.com.cn'
    headers['Cookie'] = cookie.ths_cookie()
    text = ''
    for i in range(2):  # Retry logic - tries up to 2 times
        res = requests.request('get', api_url, headers=headers, proxies={})
        text = res.text
        if code in text:  # Validation check
            break
        time.sleep(2)  # Backoff before retry
    return text
```

This method demonstrates several error handling practices:

1. **Retry logic**: The code attempts the request up to 2 times
2. **Response validation**: It checks if the expected `code` is in the response
3. **Backoff strategy**: It waits 2 seconds between retry attempts

Sources: [adata/common/base/base_ths.py:28-45]()

## Multi-Source Fallback Architecture

One of the core strengths of adata is its ability to use multiple data sources for the same type of information, falling back automatically when a primary source fails.

### Data Facade and Source Implementation

```mermaid
classDiagram
    class StockMarketTemplate {
        <<abstract>>
        +get_market()
        +get_market_min()
        +list_market_current()
    }
    
    class StockMarketEast {
        +get_market()
        +get_market_min()
    }
    
    class StockMarketBaidu {
        +get_market()
        +get_market_min()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarketQQ {
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    class StockMarket {
        -east_market
        -baidu_market
        -qq_market
        +get_market()
        +get_market_min()
        +list_market_current()
        +get_market_five()
        +get_market_bar()
    }
    
    StockMarketTemplate <|-- StockMarketEast
    StockMarketTemplate <|-- StockMarketBaidu
    StockMarketTemplate <|-- StockMarketQQ
    
    StockMarket o-- StockMarketEast
    StockMarket o-- StockMarketBaidu
    StockMarket o-- StockMarketQQ
```

Sources: [README.md:15-17]()

### Fallback Flow Sequence

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Facade as StockMarket Facade
    participant Primary as StockMarketEast
    participant Secondary as StockMarketBaidu
    participant Tertiary as StockMarketQQ
    
    Client->>Facade: get_market(stock_code='000001')
    
    Facade->>Primary: get_market(stock_code='000001')
    
    alt Primary Source Succeeds
        Primary-->>Facade: Return data
        Facade-->>Client: Return formatted DataFrame
    else Primary Source Fails
        Primary-->>Facade: Raises exception
        Facade->>Secondary: get_market(stock_code='000001')
        
        alt Secondary Source Succeeds
            Secondary-->>Facade: Return data
            Facade-->>Client: Return formatted DataFrame
        else Secondary Source Fails
            Secondary-->>Facade: Raises exception
            Facade->>Tertiary: get_market(stock_code='000001')
            
            alt Tertiary Source Succeeds
                Tertiary-->>Facade: Return data
                Facade-->>Client: Return formatted DataFrame
            else All Sources Fail
                Tertiary-->>Facade: Raises exception
                Facade-->>Client: Final exception with context
            end
        end
    end
```

Sources: [README.md:15-17]()

## Cookie Management for Authentication

Some data sources require authentication cookies for reliable access. The adata package includes utilities to generate and manage these cookies.

### Cookie Generation Flow

```mermaid
flowchart TD
    DataSource["Data Source Adapter"] -->|"Needs cookie"| CookieUtil["cookie.ths_cookie()"]
    CookieUtil -->|"Uses JS eval"| MiniRacer["py_mini_racer.MiniRacer"]
    MiniRacer -->|"Loads JS from"| JSFile["JS File (ths.js)"]
    MiniRacer -->|"Evaluates JS"| CookieValue["Generated Cookie Value"]
    CookieValue -->|"Returns"| CookieUtil
    CookieUtil -->|"Returns to"| DataSource
    DataSource -->|"Uses in HTTP headers"| RequestModule["HTTP Request"]
```

Sources: [adata/common/utils/cookie.py:13-18](), [adata/common/base/base_ths.py:36-37]()

## Troubleshooting and Common Issues

### Common Problems and Solutions

| Problem | Likely Cause | Solution |
|---------|--------------|----------|
| All requests failing | Invalid proxy or network issue | Disable proxy with `adata.proxy(is_proxy=False)` |
| Slow response times | Proxy latency issues | Try a different proxy IP |
| Authentication errors | Cookie generation failure | Check for JS engine compatibility issues |
| Incomplete data | Source-specific parsing errors | Try alternative data source |

### Debugging Tips

1. Start with proxy disabled to establish a baseline
2. Enable proxies one at a time to identify issues
3. For persistent failures, check network connectivity to the data sources
4. Validate that any required dependencies (like py_mini_racer) are correctly installed

## Integration with Data Retrieval Architecture

The proxy configuration and error handling components are central to the overall data acquisition architecture of adata.

```mermaid
flowchart TD
    Client["Client Code"] -->|"API Call"| DataFacade["Data Access Facades"]
    
    subgraph "Core Components"
        direction LR
        ProxyConfig["Proxy Configuration"]
        Headers["HTTP Headers"]
        Cookies["Cookie Management"]
        ErrorHandling["Error Handling"]
    end
    
    DataFacade -->|"Uses"| DataSources["Data Source Adapters"]
    
    DataSources -->|"Configure"| Headers
    DataSources -->|"Generate"| Cookies
    ProxyConfig -->|"Applied to"| DataSources
    ErrorHandling -->|"Monitors"| DataSources
    
    DataSources -->|"HTTP Requests"| ExternalAPIs["External Data APIs"]
    ExternalAPIs -->|"Data"| Processing["Data Processing"]
    Processing -->|"Clean DataFrame"| DataFacade
    DataFacade -->|"Results"| Client
```

Sources: [README.md:15-17](), [adata/common/base/base_ths.py:28-45](), [adata/common/utils/cookie.py:13-18]()

## Conclusion

The proxy configuration and error handling systems in adata provide a robust foundation for reliable data retrieval from multiple external sources. By configuring proxies appropriately and leveraging the multi-source fallback architecture, you can ensure consistent data access even when individual data sources experience issues.

For high-volume applications, consider implementing a dynamic proxy rotation mechanism to distribute requests across multiple proxies. This can help avoid rate limiting and IP-based restrictions from data sources.

The error handling system's ability to seamlessly fall back to alternative data sources makes adata particularly well-suited for production environments where data reliability is critical.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adata/common/headers/ths_headers.py](adata/common/headers/ths_headers.py)
- [adata/stock/__init__.py](adata/stock/__init__.py)
- [adata/stock/cache/calendar/2025.csv](adata/stock/cache/calendar/2025.csv)
- [adata/stock/cache/calendar/__init__.py](adata/stock/cache/calendar/__init__.py)
- [adata/stock/finance/__init__.py](adata/stock/finance/__init__.py)
- [adata/stock/finance/balance.py](adata/stock/finance/balance.py)
- [adata/stock/finance/cash_flow.py](adata/stock/finance/cash_flow.py)
- [adata/stock/finance/profit.py](adata/stock/finance/profit.py)
- [adata/stock/market/concept_capital_flow/capital_flow_east.py](adata/stock/market/concept_capital_flow/capital_flow_east.py)
- [adata/stock/market/concept_capital_flow/concept_flow.py](adata/stock/market/concept_capital_flow/concept_flow.py)
- [tests/adata_test/adata_test.py](tests/adata_test/adata_test.py)
- [tests/adata_test/stock/capital_flow_test.py](tests/adata_test/stock/capital_flow_test.py)
- [tests/adata_test/stock/finance_test.py](tests/adata_test/stock/finance_test.py)
- [tests/adata_test/stock/info_test.py](tests/adata_test/stock/info_test.py)
- [tests/adata_test/stock/makert_test.py](tests/adata_test/stock/makert_test.py)
- [tests/adata_test/stock/market_concept_test.py](tests/adata_test/stock/market_concept_test.py)
- [tests/utils/2025.csv](tests/utils/2025.csv)

</details>



## Overview

The adata package uses a structured testing framework based on Python's standard `unittest` library to ensure code quality and reliability. This document details the testing approach, organization, and methods used throughout the codebase. For information about the technical architecture of the package, see [Technical Architecture](#6).

## Test Organization

The testing framework is organized hierarchically, matching the structure of the adata package itself. Tests are located in the `tests/adata_test/` directory and are divided into subdirectories corresponding to different modules of the package.

```mermaid
graph TD
    subgraph "Test Organization"
        testRoot["tests/adata_test/"]
        testMain["adata_test.py<br>Main Test Runner"]
        stockTests["stock/"]
        fundTests["fund/"]
        bondTests["bond/"]
        sentimentTests["sentiment/"]
        
        stockMarketTest["makert_test.py"]
        stockInfoTest["info_test.py"]
        stockCapitalFlowTest["capital_flow_test.py"]
        stockConceptTest["market_concept_test.py"]
        stockFinanceTest["finance_test.py"]
    end
    
    testRoot --> testMain
    testRoot --> stockTests
    testRoot --> fundTests
    testRoot --> bondTests
    testRoot --> sentimentTests
    
    stockTests --> stockMarketTest
    stockTests --> stockInfoTest
    stockTests --> stockCapitalFlowTest
    stockTests --> stockConceptTest
    stockTests --> stockFinanceTest
```

Sources: [tests/adata_test/adata_test.py](), [tests/adata_test/stock/makert_test.py](), [tests/adata_test/stock/info_test.py](), [tests/adata_test/stock/capital_flow_test.py](), [tests/adata_test/stock/market_concept_test.py](), [tests/adata_test/stock/finance_test.py]()

## Test Case Design

### Standard Test Structure

All test cases in the adata package follow a consistent structure derived from Python's `unittest.TestCase` class. Each test file contains a test class that inherits from `unittest.TestCase` and includes methods for setting up and tearing down test environments, as well as individual test methods.

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +setUpClass()
        +tearDownClass()
        +assertEqual()
        +assertTrue()
        +assertFalse()
        +assertRaises()
    }
    
    class MarketTestCase {
        +setUpClass()
        +tearDownClass()
        +setUp()
        +tearDown()
        +test_get_market_d()
        +test_get_market_2()
        +test_get_market_w()
        +test_get_market_m()
        +test_get_market_min()
        +test_list_market_current()
        +test_get_market_five()
        +test_get_market_bar()
    }
    
    class InfoTestCase {
        +setUpClass()
        +tearDownClass()
        +setUp()
        +tearDown()
        +test_all_code()
        +test_trade_calendar()
        +test_all_concept_code_ths()
        +test_concept_constituent_ths()
        +test_get_concept_ths()
        +test_all_concept_code_east()
        +test_concept_constituent_east()
        +test_get_concept_east()
        +test_all_index_code()
        +test_index_constituent()
        +test_get_stock_shares_history()
    }
    
    class CapitalFlowTestCase {
        +setUpClass()
        +tearDownClass()
        +setUp()
        +tearDown()
        +test_get_flow_min()
        +test_get_flow()
        +test_all_capital_flow_east()
    }
    
    unittest.TestCase <|-- MarketTestCase
    unittest.TestCase <|-- InfoTestCase
    unittest.TestCase <|-- CapitalFlowTestCase
```

Sources: [tests/adata_test/stock/makert_test.py](), [tests/adata_test/stock/info_test.py](), [tests/adata_test/stock/capital_flow_test.py]()

### Test Method Implementation

Each test method follows a consistent pattern:

1. Print a message indicating the start of the test
2. Call the API function being tested with appropriate parameters
3. Print the result (typically a DataFrame)
4. Assert that the result meets expected criteria (usually checking the number of rows)

Example of a typical test method:

```python
def test_get_market_d(self):
    print("开始测试：test_get_market")
    df = adata.stock.market.get_market(stock_code='000001', start_date='2021-01-01', k_type=1)
    print(df)
    self.assertEqual(True, len(df) > 300)
```

Sources: [tests/adata_test/stock/makert_test.py:28-32]()

## Test Execution

### Running Individual Tests

Individual test files can be run directly using Python's unittest framework:

```bash
python -m tests.adata_test.stock.makert_test
```

### Running All Tests

The main test runner (`adata_test.py`) is designed to discover and run all tests in the package:

```bash
python -m tests.adata_test.adata_test
```

This will:
1. Get the current adata version
2. Discover all test files matching the pattern '*_test.py'
3. Generate an HTML report with the test results

Sources: [tests/adata_test/adata_test.py:8-24]()

```mermaid
sequenceDiagram
    participant User
    participant TestRunner as "adata_test.py"
    participant TestLoader as "unittest.defaultTestLoader"
    participant TestSuite as "Test Suite"
    participant HTMLTestRunner
    participant TestCases as "Individual Test Cases"
    
    User->>TestRunner: Run main test script
    TestRunner->>TestRunner: Get adata version
    TestRunner->>TestLoader: discover("", '*_test.py')
    TestLoader->>TestSuite: Add all discovered tests
    TestRunner->>TestRunner: Generate timestamp
    TestRunner->>HTMLTestRunner: Create with output file
    TestRunner->>HTMLTestRunner: run(suite)
    
    loop For each test case
        HTMLTestRunner->>TestCases: Run test
        TestCases-->>HTMLTestRunner: Test results
    end
    
    HTMLTestRunner-->>TestRunner: Complete test run
    TestRunner->>TestRunner: Close report file
    TestRunner-->>User: Tests completed
```

Sources: [tests/adata_test/adata_test.py:8-24]()

## Test Reports

The testing framework uses `HTMLTestRunner` to generate comprehensive HTML reports of test results. These reports include:

- Test summary (pass/fail counts)
- Test duration
- Detailed test case results
- Error and failure details

Reports are named according to the pattern `AData-{version}自动化测试报告-{timestamp}.html` and are saved in the current directory.

Example of report generation code:

```python
time_str = time.strftime('%Y-%m-%d_%H%M%S', time.localtime(time.time()))
filename = f"./AData-{version}自动化测试报告-" + time_str + ".html"
fn = open(filename, 'wb')
runner = HTMLTestRunner(stream=fn, title=f'AData-{version}自动化测试报告', description='测试用例执行情况')
runner.run(suite)
fn.close()
```

Sources: [tests/adata_test/adata_test.py:14-24]()

## Test Coverage Areas

The testing framework covers all major modules of the adata package. The following table shows the primary areas covered by tests:

| Module | Test File | Areas Tested |
|--------|-----------|--------------|
| Stock Market Data | makert_test.py | Daily/Weekly/Monthly market data, minute-level data, real-time quotes, market bars |
| Stock Information | info_test.py | Stock codes, trading calendar, concept codes, index constituents, stock shares |
| Capital Flow | capital_flow_test.py | Minute-level flow data, daily flow data, capital flow statistics |
| Market Concepts | market_concept_test.py | Concept market data, minute-level concept data, real-time concept data |
| Financial Data | finance_test.py | Core financial metrics |

Sources: [tests/adata_test/stock/makert_test.py](), [tests/adata_test/stock/info_test.py](), [tests/adata_test/stock/capital_flow_test.py](), [tests/adata_test/stock/market_concept_test.py](), [tests/adata_test/stock/finance_test.py]()

## Testing Strategy

```mermaid
graph TD
    subgraph "Testing Strategy"
        direction TB
        functionalTests["Functional Tests"]
        integrationTests["Integration Tests"]
        
        api["API Function Calls"]
        externalServices["External Data Services"]
        dataIntegrity["Data Integrity"]
        dataFormatting["Data Formatting"]
    end
    
    functionalTests --> api
    functionalTests --> dataIntegrity
    functionalTests --> dataFormatting
    
    integrationTests --> externalServices
    integrationTests --> api
    
    subgraph "Test Assertions"
        direction LR
        dataPresence["Data Presence<br>(len(df) > X)"]
        dataConsistency["Data Consistency"]
        errorHandling["Error Handling"]
    end
    
    dataIntegrity --> dataPresence
    dataIntegrity --> dataConsistency
    api --> errorHandling
```

Sources: [tests/adata_test/stock/makert_test.py](), [tests/adata_test/stock/info_test.py](), [tests/adata_test/stock/capital_flow_test.py]()

### Integration Testing Approach

The adata package's tests are primarily integration tests that verify:

1. **Data Source Connectivity**: Tests confirm that the package can successfully connect to external data sources like Eastmoney and Tonghuashun.

2. **Data Retrieval**: Tests verify that data can be correctly retrieved from these sources.

3. **Data Processing**: Tests check that the retrieved data is properly processed into pandas DataFrames with the expected structure.

4. **API Functionality**: Tests ensure that the package's public API functions work as expected.

Most tests verify that functions return DataFrames with at least a certain number of rows, confirming that data was successfully retrieved and processed.

## Adding New Tests

When adding new functionality to the adata package, corresponding tests should be added to maintain code quality. New tests should:

1. Follow the existing test structure and naming conventions
2. Be placed in the appropriate test file based on the module being tested
3. Include clear assertions that verify the expected behavior
4. Print informative messages to aid in debugging

Example template for a new test method:

```python
def test_new_function(self):
    print("开始测试：test_new_function")
    df = adata.module.submodule.new_function(param1='value1', param2='value2')
    print(df)
    self.assertEqual(True, len(df) > 0)  # Or more specific assertions
```

## Best Practices

1. **Consistent Naming**: Test methods should be named with a `test_` prefix followed by the name of the function being tested.

2. **Clear Setup and Teardown**: Use `setUp` and `tearDown` methods to prepare and clean up the test environment.

3. **Informative Messages**: Include print statements to show what is being tested and the results.

4. **Strong Assertions**: Make specific assertions about the expected output rather than just checking for non-empty results.

5. **Test Independence**: Each test should be independent and not rely on the state from previous tests.

6. **Test Edge Cases**: Include tests for edge cases and error conditions, not just the happy path.

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HISTORY.md](HISTORY.md)
- [README.md](README.md)
- [adata/__version__.py](adata/__version__.py)
- [adata/sentiment/__init__.py](adata/sentiment/__init__.py)
- [tests/utils/csv_utils.py](tests/utils/csv_utils.py)

</details>



This document provides a comprehensive reference of all public APIs in the `adata` package. It covers the core APIs, stock data APIs, fund and ETF APIs, bond APIs, and sentiment analysis APIs. For installation and setup instructions, please refer to [Installation and Setup](#1.1).

## Core API

The core API provides fundamental functionality used across all modules, such as version information, proxy configuration, and global settings.

### Version Information

```python
import adata

# Get version information
print(adata.__version__)
```

### Proxy Configuration

```python
import adata

# Configure proxy
adata.proxy(is_proxy=True, ip='127.0.0.1:7890')

# Alternative: configure proxy using URL to proxy service
adata.proxy(is_proxy=True, proxy_url='http://proxy-service.com/get-proxy')
```

Sources: [adata/__version__.py:3-24](), [README.md:112-123]()

## API Structure Overview

Below is a diagram showing the main components of the `adata` API:

```mermaid
graph TD
    subgraph "adata API"
        adata["adata"] --> stock["adata.stock"]
        adata --> fund["adata.fund"]
        adata --> bond["adata.bond"]
        adata --> sentiment["adata.sentiment"]
        adata --> proxy["adata.proxy()"]
        
        stock --> stock_info["stock.info"]
        stock --> stock_market["stock.market"]
        stock --> stock_finance["stock.finance"]
        
        fund --> fund_info["fund.info"]
        fund --> fund_market["fund.market"]
        
        bond --> bond_info["bond.info"]
        bond --> bond_market["bond.market"]
        
        sentiment --> north["sentiment.north"]
        sentiment --> hot["sentiment.hot"]
        sentiment --> mine["sentiment.mine"]
        sentiment --> margin["securities_margin()"]
        sentiment --> lifting["stock_lifting_last_month()"]
    end
```

Sources: [README.md:126-228](), [adata/sentiment/__init__.py:1-24]()

## Data Source Architecture

The following diagram illustrates how data is acquired from various external sources:

```mermaid
flowchart TD
    Client["Client Code"] --> API["adata Public API"]
    API --> Facades["Data Access Facades"]
    
    Facades --> THS["THS Adapter"]
    Facades --> East["Eastmoney Adapter"]
    Facades --> Baidu["Baidu Adapter"]
    Facades --> Sina["Sina Adapter"]
    Facades --> QQ["Tencent Adapter"]
    
    THS --> DataCleaning["Data Cleaning"]
    East --> DataCleaning
    Baidu --> DataCleaning
    Sina --> DataCleaning
    QQ --> DataCleaning
    
    DataCleaning --> DataFrameOut["Standardized\nPandas DataFrame"]
```

Sources: [README.md:231-239]()

## Stock API

The stock API provides access to market data, stock information, and financial data for A-share stocks.

### Stock Information API

#### All Stock Codes

Retrieve all A-share stock codes:

```python
import adata

# Get all stock codes
all_stocks = adata.stock.info.all_code()
```

Returns a DataFrame with columns: `stock_code`, `short_name`, `exchange`

#### Stock Concept Information

```python
import adata

# Get all concept codes (Tonghuashun source)
concepts_ths = adata.stock.info.all_concept_code_ths()

# Get all concept codes (Eastmoney source)
concepts_east = adata.stock.info.all_concept_code_east()

# Get constituent stocks of a concept (Tonghuashun)
constituents_ths = adata.stock.info.concept_constituent_ths(concept_name="人工智能")

# Get concepts a stock belongs to (Tonghuashun)
stock_concepts_ths = adata.stock.info.get_concept_ths(stock_code="000001")

# Get all plates a stock belongs to (industry, region, concept)
stock_plates = adata.stock.info.get_plate_east(stock_code="000001")
```

#### Industry Classification

```python
import adata

# Get Shenwan industry classification
industry_sw = adata.stock.info.get_industry_sw(stock_code="000001")
```

#### Index Information

```python
import adata

# Get all index codes
indices = adata.stock.info.all_index_code()

# Get constituent stocks of an index
index_constituents = adata.stock.info.index_constituent(index_code="000001")
```

#### Trading Calendar

```python
import adata

# Get trading calendar for a specific year
calendar_2023 = adata.stock.info.trade_calendar(year=2023)
```

Sources: [README.md:135-156](), [tests/utils/csv_utils.py:13-17]()

### Stock Market Data API

#### Historical Market Data

```python
import adata

# Get daily K-line data for a stock
daily_data = adata.stock.market.get_market(
    stock_code="000001", 
    k_type=1,  # 1=daily, 2=weekly, 3=monthly
    start_date="2023-01-01"
)

# Get minute-level data for a stock
min_data = adata.stock.market.get_market_min(stock_code="000001")

# Get 5-level order book data
level5_data = adata.stock.market.get_market_five(stock_code="000001")
```

#### Real-time Market Data

```python
import adata

# Get real-time quotes for multiple stocks
current_quotes = adata.stock.market.list_market_current(stock_codes=["000001", "600000"])

# Get tick-by-tick transaction data
tick_data = adata.stock.market.get_market_bar(stock_code="000001")
```

#### Dividend Information

```python
import adata

# Get dividend history for a stock
dividends = adata.stock.market.get_dividend(stock_code="000001")
```

#### Capital Flow

```python
import adata

# Get real-time capital flow for a stock
minute_flow = adata.stock.market.get_capital_flow_min(stock_code="000001")

# Get historical capital flow
historical_flow = adata.stock.market.get_capital_flow(stock_code="000001")

# Get capital flow for all concepts
concept_flow = adata.stock.market.all_capital_flow_east(days=1)  # 1, 5, or 10 days
```

Sources: [README.md:158-180]()

### Stock Financial Data API

```python
import adata

# Get core financial metrics for a stock
financials = adata.stock.finance.get_core_index(stock_code="000001")
```

Sources: [README.md:186-187]()

## Fund and ETF API

The fund and ETF API provides access to fund information and market data.

### Fund Information API

```python
import adata

# Get all exchange-traded ETF information
etfs = adata.fund.info.all_etf_exchange_traded_info()
```

### Fund Market Data API

```python
import adata

# Get historical ETF market data
etf_market = adata.fund.market.get_market_etf(
    stock_code="510300", 
    k_type=1,  # 1=daily, 2=weekly, 3=monthly
    start_date="2023-01-01"
)

# Get intraday minute-level ETF data
etf_min = adata.fund.market.get_market_etf_min(stock_code="510300")

# Get real-time ETF quotes
etf_current = adata.fund.market.get_market_etf_current(stock_code="510300")
```

Sources: [README.md:193-204]()

## Bond API

The bond API provides access to convertible bond information and market data.

### Bond Information API

```python
import adata

# Get all convertible bond codes
convert_bonds = adata.bond.info.all_convert_code()
```

### Bond Market Data API

```python
import adata

# Get real-time market data for convertible bonds
bond_quotes = adata.bond.market.list_market_current()
```

Sources: [README.md:207-211]()

## Sentiment API

The sentiment API provides various market sentiment indicators, including northbound capital flow, stock lifting information, hot rankings, and risk assessment.

### Northbound Flow API

```python
import adata

# Get real-time northbound capital flow
north_current = adata.sentiment.north.north_flow_current()

# Get intraday northbound flow
north_min = adata.sentiment.north.north_flow_min()

# Get historical northbound flow
north_history = adata.sentiment.north.north_flow(start_date="2023-01-01")
```

### Hot Rankings API

```python
import adata

# Get Eastmoney popularity top 100
pop_rank = adata.sentiment.hot.pop_rank_100_east()

# Get Tonghuashun hot stocks top 100
hot_rank = adata.sentiment.hot.hot_rank_100_ths()

# Get Tonghuashun hot concepts top 20
hot_concepts = adata.sentiment.hot.hot_concept_20_ths()

# Get A-shares "Dragon-Tiger" list (unusual trading activity)
dragon_tiger = adata.sentiment.hot.list_a_list_daily()

# Get detailed "Dragon-Tiger" information for a specific stock
dt_details = adata.sentiment.get_a_list_info(stock_code="000001")
```

### Securities Margin API

```python
import adata

# Get market-wide margin trading data
margin_data = adata.sentiment.securities_margin()
```

### Stock Lifting API

```python
import adata

# Get stock lifting information for the last month
lifting_info = adata.sentiment.stock_lifting_last_month()
```

### Risk Assessment API

```python
import adata

# Get "mine clearance" risk assessment data for a stock
risk_data = adata.sentiment.mine.mine_clearance_tdx(stock_code="000001")
```

Sources: [README.md:214-228](), [adata/sentiment/__init__.py:1-24](), [HISTORY.md:12-16]()

## Multi-Source Data Access Pattern

The `adata` package uses a multi-source data access pattern to ensure high availability and reliability. The following diagram illustrates this pattern:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant API as "adata API"
    participant Primary as "Primary Source"
    participant Secondary as "Secondary Source"
    
    Client->>API: Request data
    API->>Primary: Try primary source
    alt Primary source successful
        Primary-->>API: Return data
        API-->>Client: Return standardized data
    else Primary source fails
        API->>Secondary: Try secondary source
        Secondary-->>API: Return data
        API-->>Client: Return standardized data
    end
```

This pattern is used throughout the package to ensure data availability even when some sources are unavailable.

Sources: [README.md:12-18]()

## Data Return Format

All APIs in the `adata` package return data as pandas DataFrames with standardized column names. The specific columns returned depend on the type of data being requested, but generally include:

### Stock Market Data Columns

- `trade_time`: Trading timestamp
- `open`, `high`, `low`, `close`: OHLC prices
- `volume`, `amount`: Trading volume and amount
- `change`, `percent`: Price change and percentage
- `turnover`: Turnover rate
- `stock_code`: Stock code
- `trade_date`: Trading date (date part of trade_time)

### Concept and Index Market Data Columns

Similar to stock market data, with additional columns specific to concepts or indices.

### Information Data Columns

- `stock_code`: Stock code
- `short_name`: Stock short name
- `exchange`: Exchange code (SH or SZ)
- Additional metadata specific to the type of information

Sources: [README.md:50-99]()