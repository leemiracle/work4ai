<!-- source: DeepWiki mcp.deepwiki.com · repo 1nchaos/adata · page 6 Technical Architecture · fetched 2026-11-12 -->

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

