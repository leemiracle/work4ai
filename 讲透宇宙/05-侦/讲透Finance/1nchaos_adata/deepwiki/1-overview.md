<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · page 1 Overview · fetched 2026-11-12 -->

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

