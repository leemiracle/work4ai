# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



easyquotation is a lightweight Python library designed to efficiently retrieve stock market data from various Chinese and Hong Kong financial data sources. It provides a simple, unified interface to fetch real-time market quotes, historical data, and financial indicators while abstracting away the complexity of working with different API endpoints.

Sources: [README.md:1-196](),(setup.py:11-22]()

## Purpose

The primary purpose of easyquotation is to provide fast, reliable access to financial market data with minimal overhead. The library can retrieve quotes for the entire Chinese stock market in approximately 200ms (with a stable network connection). It supports multiple data sources, specialized financial products, and both individual and batch quote retrieval.

For detailed installation instructions, see [Installation Guide](#3). For usage examples, see [Usage Guide](#4).

Sources: [README.md:7](),(README.md:35-55]()

## Key Features

- **Multiple Data Sources**: Support for Sina Finance, Tencent Finance, JSL (集思录), Hong Kong quotes, and more
- **Fast Performance**: Optimized to retrieve entire market data in ~200ms under normal network conditions
- **Flexible API**: Retrieve individual stocks, multiple symbols, or entire market snapshots
- **Specialized Products**: Support for ETFs, convertible bonds, indices, and exchange rates
- **Simple Interface**: Consistent API across all data sources through a factory pattern
- **Minimal Dependencies**: Only requires the Python `requests` library

Sources: [README.md:9-12](),(setup.py:22]()

## System Architecture

easyquotation follows a factory pattern design with a common interface for all data sources. The system is organized around a base class that defines the common functionality, with specialized implementations for each data source.

```mermaid
graph TD
    subgraph "easyquotation System"
        Client["Client Application"] -->|"import easyquotation"| Factory["Factory (api.py)"]
        Factory -->|"use('sina')"| Sina["Sina"]
        Factory -->|"use('tencent')"| Tencent["Tencent"]
        Factory -->|"use('jsl')"| JSL["JSL"]
        Factory -->|"use('hkquote')"| HKQuote["HKQuote"]
        Factory -->|"use('daykline')"| DayKline["DayKline"]
        Factory -->|"use('boc')"| BOC["BOC"]
        
        Sina -.->|"inherits"| Base["BaseQuotation"]
        Tencent -.->|"inherits"| Base
        JSL -.->|"inherits"| Base
        HKQuote -.->|"inherits"| Base
        DayKline -.->|"inherits"| Base
        BOC -.->|"inherits"| Base
        
        Helpers["helpers.py"] -.->|"used by"| Base
    end
    
    Sina -->|"HTTP requests"| SinaAPI["Sina Finance API"]
    Tencent -->|"HTTP requests"| TencentAPI["Tencent Finance API"]
    JSL -->|"HTTP requests"| JSLAPI["JSL API"]
    HKQuote -->|"HTTP requests"| HKAPI["HK Quote API"]
    DayKline -->|"HTTP requests"| KlineAPI["K-line API"]
    BOC -->|"HTTP requests"| BOCAPI["BOC Exchange Rate API"]
```

Sources: [README.md:58-69]()

## Core Components

The library consists of several key components that work together to provide a seamless experience for retrieving financial data:

```mermaid
classDiagram
    class EasyQuotation {
        +use(source_name: str): BaseQuotation
        +update_stock_codes(): None
    }
    
    class BaseQuotation {
        -_session: Session
        -max_num: int
        -stock_list: List
        +stock_api: str
        +gen_stock_list(stock_codes): List
        +market_snapshot(prefix=False): Dict
        +real(stock_codes, prefix=False): Dict
        +get_stock_data(stock_list, **kwargs): Dict
        +format_response_data(rep_data, **kwargs): Dict
    }
    
    class Sina {
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
    }
    
    class Tencent {
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
    }
    
    class JSL {
        +set_cookie(cookie): None
        +etfindex(): Dict
        +qdii(): Dict
        +cb(): Dict
    }
    
    EasyQuotation ..> BaseQuotation: creates
    BaseQuotation <|-- Sina
    BaseQuotation <|-- Tencent
    BaseQuotation <|-- JSL
```

Sources: [README.md:58-64]()

## Data Flow

When using easyquotation, data flows from external APIs through the library's components to the client application:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant EQ as "easyquotation"
    participant DS as "Data Source (e.g., Sina)"
    participant API as "External API"
    
    Client->>EQ: import easyquotation
    Client->>EQ: use('sina')
    EQ->>DS: create instance
    DS-->>Client: return quotation object
    
    Client->>DS: market_snapshot() or real(['000001'])
    DS->>DS: get_stock_data()
    DS->>API: HTTP requests
    API-->>DS: raw JSON/text data
    DS->>DS: format_response_data()
    DS-->>Client: formatted market data dictionary
```

Sources: [README.md:71-76](),(README.md:109-123]()

## Output Data Structure

The data returned by easyquotation is structured as nested dictionaries where stock codes are keys and detailed information is contained in the values:

```mermaid
graph TD
    subgraph "Response Structure"
        Root["Response Dictionary"]
        Stock1["sh000001: {...}"]
        Stock2["sz000001: {...}"]
        Stock3["162411: {...}"]
        
        Root --> Stock1
        Root --> Stock2
        Root --> Stock3
        
        subgraph "Stock Details"
            Name["name: string"]
            Now["now: float"]
            Open["open: float"]
            Close["close: float"]
            High["high: float"]
            Low["low: float"]
            Buy["buy: float"]
            Sell["sell: float"]
            Volume["volume: float"]
            Turnover["turnover: int"]
            Date["date: string"]
            Time["time: string"]
            
            Stock1 --> Name
            Stock1 --> Now
            Stock1 --> Open
            Stock1 --> Close
            Stock1 --> High
            Stock1 --> Low
            Stock1 --> Buy
            Stock1 --> Sell
            Stock1 --> Volume
            Stock1 --> Turnover
            Stock1 --> Date
            Stock1 --> Time
        end
    end
```

Sources: [README.md:78-105]()

## Supported Data Sources

easyquotation provides access to the following data sources:

| Source | Description | Factory Method | Features |
|--------|-------------|---------------|----------|
| Sina Finance | Mainland China stock data | `use('sina')` | Full market quotes, individual stocks |
| Tencent Finance | Mainland China stock data | `use('tencent')` or `use('qq')` | Full market quotes, individual stocks |
| JSL (集思录) | Specialized financial products | `use('jsl')` | ETFs, convertible bonds, QDII |
| HK Quote | Hong Kong stock market | `use('hkquote')` | Real-time Hong Kong stock quotes |
| Day K-line | Historical K-line data | `use('daykline')` | Daily historical price data |
| Bank of China | Currency exchange rates | `use('boc')` | Exchange rates between currencies |

Sources: [README.md:9-12](),(README.md:68-69](),(README.md:156-195]()

## Example Data Format

Below is an example of the data structure returned for individual stocks:

```python
{
    'sh000159': {
        'name': '国际实业',  # Stock name
        'buy': 8.87,         # Bid price
        'sell': 8.88,        # Ask price
        'now': 8.88,         # Current price
        'open': 8.99,        # Opening price
        'close': 8.96,       # Previous closing price
        'high': 9.15,        # Daily high
        'low': 8.83,         # Daily low
        'turnover': 22545048,  # Trading volume (shares)
        'volume': 202704887.74,  # Trading volume (amount)
        'bid1': 8.87,        # First bid price
        'bid1_volume': 21800,  # First bid volume
        'ask1': 8.88,        # First ask price
        'ask1_volume': 111900,  # First ask volume
        'date': '2016-02-19',
        'time': '14:30:00'
    }
}
```

Sources: [README.md:80-104]()

## System Requirements

- Python 3.6+
- requests library

Sources: [README.md:37](),(setup.py:22-28]()

For detailed information about the core components, see [Core Components](#2.1). For information about specific data sources, see [Data Sources](#2.2).

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/__init__.py](easyquotation/__init__.py)
- [easyquotation/api.py](easyquotation/api.py)
- [easyquotation/basequotation.py](easyquotation/basequotation.py)

</details>



This document provides a detailed overview of the easyquotation system architecture, focusing on its design patterns, core components, and the relationships between them. For detailed implementation of specific data sources, see [Data Sources](#2.2), and for core component implementation details, see [Core Components](#2.1).

## Design Overview

The easyquotation library is designed as a modular system that provides a unified interface for retrieving stock market data from multiple sources. It employs several design patterns to achieve flexibility, maintainability, and extensibility.

```mermaid
graph TD
    A["Client Code"] -->|"imports"| B["easyquotation package"]
    B -->|"contains"| C["api.py: Factory Module"]
    B -->|"contains"| D["basequotation.py: Abstract Base Class"]
    B -->|"contains"| E["Data Source Implementations"]
    B -->|"contains"| F["helpers.py: Utility Functions"]
    
    C -->|"creates instances via use()"| E
    D -->|"inherited by"| E
    E -->|"uses"| F
    
    E -->|"includes"| G["sina.py"]
    E -->|"includes"| H["tencent.py"]
    E -->|"includes"| I["jsl.py"]
    E -->|"includes"| J["hkquote.py"]
    E -->|"includes"| K["daykline.py"]
    E -->|"includes"| L["boc.py"]
```

Sources: [easyquotation/__init__.py:1-7](), [easyquotation/api.py:1-20](), [easyquotation/basequotation.py:1-122]()

## Design Patterns

### Factory Pattern

The easyquotation library implements the Factory pattern through the `use()` function in api.py. This pattern allows clients to create instances of specific quotation classes without needing to know their concrete implementations.

```mermaid
graph LR
    A["Client Code"] -->|"easyquotation.use('sina')"| B["use() Function in api.py"]
    B -->|"source='sina'"| C["return Sina()"]
    B -->|"source='tencent' or 'qq'"| D["return Tencent()"]
    B -->|"source='jsl'"| E["return Jsl()"]
    B -->|"source='boc'"| F["return Boc()"]
    B -->|"source='daykline'"| G["return DayKline()"]
    B -->|"source='hkquote'"| H["return HKQuote()"]
    B -->|"unrecognized source"| I["raise NotImplementedError"]
```

Sources: [easyquotation/api.py:7-20]()

### Abstract Base Class Pattern

The system uses the Abstract Base Class (ABC) pattern through the `BaseQuotation` class. This ensures that all quotation implementations adhere to a common interface, making them interchangeable from the client's perspective.

```mermaid
classDiagram
    class BaseQuotation {
        <<abstract>>
        +max_num: int = 800
        -_session: requests.session
        -stock_list: List
        +stock_api: str* [abstract]
        +__init__()
        +gen_stock_list(stock_codes): List
        +_gen_stock_prefix(stock_codes): List
        +load_stock_codes(): List
        +market_snapshot(prefix): Dict
        +real(stock_codes, prefix): Dict
        +get_stock_data(stock_list, **kwargs): Dict
        +_fetch_stock_data(stock_list): List
        +format_response_data(rep_data, **kwargs): Dict* [abstract]
    }
    
    BaseQuotation <|-- Sina
    BaseQuotation <|-- Tencent
    BaseQuotation <|-- Jsl
    BaseQuotation <|-- HKQuote
    BaseQuotation <|-- DayKline
    BaseQuotation <|-- Boc
    
    class Sina {
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
    }
    
    class Tencent {
        +max_num: int = 60
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
    }
```

Sources: [easyquotation/basequotation.py:12-122]()

## Core Components

### BaseQuotation

The `BaseQuotation` class is the abstract base class that defines the common interface for all quotation sources. It provides several key functionalities:

1. Stock list generation
2. Stock code loading
3. Data fetching with parallel processing
4. Market snapshot retrieval
5. Real-time quotation retrieval for specific stocks

```mermaid
graph TD
    A["BaseQuotation"] -->|"abstract method"| B["stock_api"]
    A -->|"initializes"| C["__init__()"]
    C -->|"creates"| D["requests.session"]
    C -->|"calls"| E["load_stock_codes()"]
    C -->|"calls"| F["gen_stock_list()"]
    
    A -->|"provides"| G["market_snapshot()"]
    A -->|"provides"| H["real()"]
    
    G -->|"calls"| I["get_stock_data()"]
    H -->|"calls"| I
    
    I -->|"calls"| J["_fetch_stock_data()"]
    I -->|"calls"| K["format_response_data()"]
    
    J -->|"parallelizes"| L["get_stocks_by_range()"]
    
    K -->|"abstract"| M["Implemented by subclasses"]
```

Sources: [easyquotation/basequotation.py:12-122]()

### Factory Function

The `use()` function in api.py acts as a factory that creates instances of specific quotation classes based on the requested source.

```mermaid
graph LR
    A["use('sina')"] -->|"returns"| B["Sina instance"]
    A -->|"validates source"| C{"Is source valid?"}
    C -->|"Yes"| D["Create appropriate instance"]
    C -->|"No"| E["raise NotImplementedError"]
```

Sources: [easyquotation/api.py:7-20]()

## Data Flow

The data flow in easyquotation follows a clear path from client request to formatted stock data:

```mermaid
sequenceDiagram
    participant Client
    participant Factory as use() in api.py
    participant QuotationSource as Concrete Quotation Source
    participant BaseQuotation
    participant ExternalAPI as External Stock API
    
    Client->>Factory: use('source_name')
    Factory->>QuotationSource: create instance
    QuotationSource-->>Client: return quotation object
    
    Client->>QuotationSource: real(['000001', '600001'])
    QuotationSource->>BaseQuotation: gen_stock_list(stock_codes)
    BaseQuotation->>BaseQuotation: _gen_stock_prefix(stock_codes)
    BaseQuotation-->>QuotationSource: stock_list
    
    QuotationSource->>BaseQuotation: get_stock_data(stock_list)
    BaseQuotation->>BaseQuotation: _fetch_stock_data(stock_list)
    BaseQuotation->>ExternalAPI: parallel HTTP requests
    ExternalAPI-->>BaseQuotation: raw data responses
    
    BaseQuotation->>QuotationSource: format_response_data(responses)
    QuotationSource-->>Client: formatted stock data
```

Sources: [easyquotation/basequotation.py:70-82](), [easyquotation/basequotation.py:106-121]()

## Component Relationships

The easyquotation system consists of several components that work together:

```mermaid
graph TD
    A["Client Application"] -->|"uses"| B["easyquotation package"]
    
    subgraph "easyquotation package"
        C["Factory (api.py)"]
        D["BaseQuotation (basequotation.py)"]
        E["Helpers (helpers.py)"]
        
        subgraph "Data Source Implementations"
            F["Sina (sina.py)"]
            G["Tencent (tencent.py)"]
            H["JSL (jsl.py)"]
            I["HKQuote (hkquote.py)"]
            J["DayKline (daykline.py)"]
            K["BOC (boc.py)"]
        end
        
        C -->|"creates"| F
        C -->|"creates"| G
        C -->|"creates"| H
        C -->|"creates"| I
        C -->|"creates"| J
        C -->|"creates"| K
        
        D -->|"inherited by"| F
        D -->|"inherited by"| G
        D -->|"inherited by"| H
        D -->|"inherited by"| I
        D -->|"inherited by"| J
        D -->|"inherited by"| K
        
        F -->|"uses"| E
        G -->|"uses"| E
        H -->|"uses"| E
        I -->|"uses"| E
        J -->|"uses"| E
        K -->|"uses"| E
    end
    
    F -->|"connects to"| L["Sina Finance API"]
    G -->|"connects to"| M["Tencent Finance API"]
    H -->|"connects to"| N["JSL API"]
    I -->|"connects to"| O["HK Quote API"]
    J -->|"connects to"| P["Day K-line API"]
    K -->|"connects to"| Q["Bank of China API"]
```

Sources: [easyquotation/__init__.py:1-7](), [easyquotation/api.py:1-20](), [easyquotation/basequotation.py:1-122]()

## Implementation Details

### Stock Code Handling

The BaseQuotation class handles stock codes consistently across all implementations:

```mermaid
graph TD
    A["load_stock_codes()"] -->|"reads from"| B["STOCK_CODE_PATH"]
    B -->|"returns"| C["JSON stock codes"]
    
    D["gen_stock_list(stock_codes)"] -->|"calls"| E["_gen_stock_prefix(stock_codes)"]
    E -->|"calls"| F["helpers.get_stock_type()"]
    F -->|"determines"| G["Exchange prefix (sh/sz/bj)"]
    
    D -->|"returns"| H["List of comma-separated stock batches"]
```

Sources: [easyquotation/basequotation.py:30-53]()

### Parallel Data Fetching

The BaseQuotation class employs parallel processing to efficiently fetch data for multiple stocks:

```mermaid
graph TD
    A["get_stock_data()"] -->|"calls"| B["_fetch_stock_data()"]
    B -->|"creates"| C["ThreadPool"]
    C -->|"processes"| D["stock_list batches"]
    D -->|"calls in parallel"| E["get_stocks_by_range()"]
    E -->|"HTTP GET request to"| F["stock_api URL"]
```

Sources: [easyquotation/basequotation.py:106-118]()

## Data Structure

The data returned by easyquotation follows a consistent structure across all implementations:

| Key | Value Type | Description |
|-----|------------|-------------|
| stock_code | Dictionary | Details for a specific stock |
| name | String | Stock name |
| open | Float | Opening price |
| close | Float | Previous closing price |
| now | Float | Current price |
| high | Float | Daily high |
| low | Float | Daily low |
| buy | Float | Buy price |
| sell | Float | Sell price |
| turnover | Integer | Number of trades |
| volume | Float | Trading volume |
| date | String | Current date |
| time | String | Current time |

Sources: [easyquotation/basequotation.py:70-82]()

## Summary

The easyquotation library follows a well-structured architecture that employs:

1. **Factory Pattern** - For creating specific quotation source instances
2. **Abstract Base Class Pattern** - For defining a common interface for all quotation sources
3. **Parallel Processing** - For efficient data fetching

This architecture allows for:

- Easy addition of new data sources
- Consistent interface across all data sources
- Efficient data retrieval through parallel processing
- Flexible usage for different client needs

The modular design also enables the system to be easily extended to support additional stock markets or data sources in the future.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/basequotation.py](easyquotation/basequotation.py)
- [easyquotation/helpers.py](easyquotation/helpers.py)
- [easyquotation/stock_codes.conf](easyquotation/stock_codes.conf)

</details>



This page provides a detailed description of the core components that form the foundation of the easyquotation library. These components establish the architecture and interfaces used throughout the system, enabling the retrieval of stock market data from various sources.

For an overview of the complete system architecture, see [Architecture](#2). For details about specific data source implementations, see [Data Sources](#2.2).

## Overview

The easyquotation library is built around two primary core components:

1. **BaseQuotation** - An abstract base class that defines the common interface for all data source implementations
2. **Helpers** - Utility functions for managing stock codes and their associated exchanges

Together, these components create a flexible and extensible framework for retrieving financial market data.

```mermaid
graph TD
    subgraph "Core Components"
        A["BaseQuotation (Abstract Class)"]
        B["Helpers Module"]
        C["stock_codes.conf"]
    end
    
    A -- "uses" --> B
    B -- "manages" --> C
    A -- "loads codes from" --> C
    
    D["Data Source Implementations"] -- "inherit from" --> A
    E["Client Code"] -- "uses" --> D
    E -- "may use directly" --> B
```

Sources: [easyquotation/basequotation.py:1-122](), [easyquotation/helpers.py:1-44](), [easyquotation/stock_codes.conf:1-5614]()

## BaseQuotation Class

The `BaseQuotation` class serves as the foundation for all data source implementations in the library. It's an abstract base class that defines a common interface and implements shared functionality, while requiring subclasses to implement source-specific methods.

### Class Structure

```mermaid
classDiagram
    class BaseQuotation {
        <<abstract>>
        +max_num: int = 800
        -_session: requests.session
        -stock_list: List[str]
        +stock_api: str* [abstract]
        +__init__()
        +gen_stock_list(stock_codes): List[str]
        +_gen_stock_prefix(stock_codes): List[str]
        +load_stock_codes(): List[str]
        +market_snapshot(prefix): Dict
        +real(stock_codes, prefix): Dict
        +get_stock_data(stock_list, **kwargs): Dict
        +_fetch_stock_data(stock_list): List
        +format_response_data(rep_data, **kwargs): Dict* [abstract]
        +get_stocks_by_range(params): str
        +_get_headers(): Dict
        +all [property, deprecated]
        +all_market [property]
        +stocks(stock_codes, prefix) [deprecated]
    }
```

Sources: [easyquotation/basequotation.py:12-121]()

### Key Attributes

- `max_num`: Maximum number of stocks that can be requested in a single API call (default is 800)
- `_session`: HTTP session for making requests
- `stock_list`: List of stock codes to be requested, formatted appropriately

### Key Methods

#### Abstract Methods

The `BaseQuotation` class defines the following abstract methods that must be implemented by subclasses:

- `stock_api`: A property that should return the API URL for the specific data source
- `format_response_data`: A method that formats the raw API response into a standardized dictionary

#### Concrete Methods

The class also provides several concrete implementations:

- `__init__`: Initializes the HTTP session and loads the stock codes
- `gen_stock_list`: Generates a list of stock codes with exchange prefixes, chunked according to `max_num`
- `_gen_stock_prefix`: Adds market prefixes (sh, sz, bj) to stock codes
- `load_stock_codes`: Loads stock codes from the configuration file
- `market_snapshot`: Gets a snapshot of the entire market
- `real`: Gets real-time quotes for specific stocks
- `get_stock_data`: Gets and formats stock data
- `_fetch_stock_data`: Fetches stock data using parallel processing with ThreadPool
- `get_stocks_by_range`: Makes the actual HTTP request to fetch stock data
- `_get_headers`: Returns headers for HTTP requests

Sources: [easyquotation/basequotation.py:15-121]()

### Data Flow in BaseQuotation

```mermaid
sequenceDiagram
    participant Client
    participant BaseQuotation
    participant ThreadPool
    participant API as "External API"
    
    Client->>BaseQuotation: real(stock_codes)
    BaseQuotation->>BaseQuotation: gen_stock_list(stock_codes)
    BaseQuotation->>BaseQuotation: get_stock_data(stock_list)
    BaseQuotation->>BaseQuotation: _fetch_stock_data(stock_list)
    BaseQuotation->>ThreadPool: pool.map(get_stocks_by_range, stock_list)
    loop For each chunk in stock_list
        ThreadPool->>BaseQuotation: get_stocks_by_range(chunk)
        BaseQuotation->>API: HTTP GET request
        API-->>BaseQuotation: Raw response data
    end
    ThreadPool-->>BaseQuotation: Combined results
    BaseQuotation->>BaseQuotation: format_response_data(results)
    BaseQuotation-->>Client: Formatted stock data
```

Sources: [easyquotation/basequotation.py:70-109]()

## Helpers Module

The `helpers.py` module provides utility functions for managing stock codes and their associated exchanges. This module is essential for handling the different stock code formats used in Chinese markets.

### Key Functions

```mermaid
graph TD
    A["update_stock_codes()"] --> D["stock_codes.conf"]
    B["get_stock_codes(realtime)"] --> D
    B --> A
    C["get_stock_type(stock_code)"] --> E["Returns: 'sh', 'sz', or 'bj'"]
    F["STOCK_CODE_PATH"] --> D
```

Sources: [easyquotation/helpers.py:1-44]()

The helpers module provides the following key functions:

| Function | Purpose | Parameters | Return |
|----------|---------|------------|--------|
| `update_stock_codes()` | Updates the built-in stock code table from an external source | None | JSON with stock codes |
| `get_stock_codes(realtime)` | Gets the built-in stock code table | `realtime`: bool (default False) | List of stock codes |
| `get_stock_type(stock_code)` | Determines the exchange type for a stock code | `stock_code`: str | 'sh', 'sz', or 'bj' |

The module also defines `STOCK_CODE_PATH` which points to the configuration file containing the stock codes.

Sources: [easyquotation/helpers.py:10-44]()

### Stock Code Format and Exchange Determination

The `get_stock_type` function follows specific rules to determine the exchange for a stock code:

```mermaid
flowchart TD
    A["get_stock_type(stock_code)"] --> B{"starts with\n'sh', 'sz', 'bj'?"}
    B -- Yes --> C["Return first 2 chars"]
    B -- No --> D{"starts with\n'43', '83', '87', '92'?"}
    D -- Yes --> E["Return 'bj'"]
    D -- No --> F{"starts with\n'5', '6', '7', '9', etc.?"}
    F -- Yes --> G["Return 'sh'"]
    F -- No --> H["Return 'sz'"]
```

The function determines the exchange type based on these rules:
- If the stock code already starts with 'sh', 'sz', or 'bj', return that prefix
- If the stock code starts with '43', '83', '87', or '92', it belongs to the Beijing exchange ('bj')
- If the stock code starts with '5', '6', '7', '9', '110', '113', '118', '132', or '204', it belongs to the Shanghai exchange ('sh')
- Otherwise, it belongs to the Shenzhen exchange ('sz')

Sources: [easyquotation/helpers.py:27-44]()

## Stock Codes Management

The stock codes are stored in a JSON configuration file named `stock_codes.conf`. This file contains a single JSON object with a key named "stock" that maps to an array of stock code strings.

### Stock Code Configuration

The configuration file structure is simple:

```
{
    "stock": [
        "000001",
        "000002",
        ...
        "605599"
    ]
}
```

These codes are loaded by the `BaseQuotation` class during initialization and are used to generate the stock lists for making API requests.

Sources: [easyquotation/stock_codes.conf:1-5614](), [easyquotation/basequotation.py:50-53]()

### Integration with BaseQuotation

```mermaid
sequenceDiagram
    participant BQ as "BaseQuotation"
    participant H as "helpers"
    participant SCF as "stock_codes.conf"
    
    BQ->>BQ: __init__()
    BQ->>BQ: load_stock_codes()
    BQ->>SCF: open(STOCK_CODE_PATH)
    SCF-->>BQ: JSON data
    BQ->>BQ: gen_stock_list(stock_codes)
    BQ->>H: get_stock_type(code) for each code
    H-->>BQ: Exchange prefix (sh/sz/bj)
    BQ->>BQ: Store prepared stock_list
```

During initialization, the `BaseQuotation` class:
1. Calls `load_stock_codes()` to read the stock codes from the configuration file
2. Passes these codes to `gen_stock_list()` which uses the helpers module to determine the exchange for each code
3. Stores the prepared stock list for later use in API requests

Sources: [easyquotation/basequotation.py:25-53]()

## Component Interaction and Workflow

The core components interact to enable the retrieval of stock market data through a well-defined workflow.

### Typical Usage Flow

```mermaid
graph TD
    A["Client Code"] --> B["Use BaseQuotation subclass"]
    B --> C["Call market_snapshot() or real()"]
    
    subgraph "Inside BaseQuotation"
        C --> D["get_stock_data()"]
        D --> E["_fetch_stock_data()"]
        E --> F["Parallel HTTP requests via ThreadPool"]
        F --> G["format_response_data()"]
    end
    
    G --> H["Return formatted data to client"]
    
    subgraph "Helper Functions Used"
        I["helpers.get_stock_type()"]
        J["stock_codes.conf"]
    end
    
    D --> I
    B --> J
```

Sources: [easyquotation/basequotation.py:70-121]()

### Data Processing Flow

When retrieving stock data, the following processing steps occur:

1. **Stock Code Preparation**
   - Stock codes are loaded from configuration
   - Exchange prefixes are added (e.g., "000001" becomes "sz000001")
   - Codes are chunked according to `max_num` limit

2. **Parallel Data Retrieval**
   - Chunks of stock codes are processed in parallel using ThreadPool
   - Each chunk generates one HTTP request to the external API

3. **Response Formatting**
   - Raw responses are collected and passed to `format_response_data`
   - Subclass-specific formatting is applied to standardize the data structure

4. **Result Return**
   - Formatted data is returned as a dictionary with stock codes as keys

Sources: [easyquotation/basequotation.py:106-121]()

## Summary

The core components of the easyquotation library provide a robust foundation for retrieving stock market data:

- **BaseQuotation** provides a common interface and shared functionality for all data sources
- **Helpers** module manages stock codes and their associated exchanges
- **Stock Codes Configuration** provides a centralized repository of available stock codes

These components work together to create a flexible and extensible system for retrieving financial market data from various sources, with each source implemented as a subclass of `BaseQuotation`.

For details about the specific data source implementations, see [Data Sources](#2.2).

---

# Page: Data Sources

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/api.py](easyquotation/api.py)
- [easyquotation/jsl.py](easyquotation/jsl.py)
- [easyquotation/sina.py](easyquotation/sina.py)
- [easyquotation/tencent.py](easyquotation/tencent.py)
- [tests/test_sina.py](tests/test_sina.py)

</details>



## Purpose and Scope
This document describes the data sources available in the easyquotation library. Data sources are the components responsible for connecting to financial APIs to retrieve stock quotes, ETF data, exchange rates, and other market information. The document covers the architecture, relationships, capabilities, and implementation details of all data sources in the library.

For information about the core components that these data sources build upon, see [Core Components](#2.1). For usage examples, refer to [Usage Guide](#4).

## Factory Pattern

Easyquotation implements data sources using a factory pattern through the `use()` function in `api.py`. This function creates instances of specific data source classes based on the requested source name.

### Data Source Factory Diagram

```mermaid
graph TD
    A["Client Code"] -->|"use('sina')"| B["api.py Factory"]
    B -->|"creates"| C["Data Source Instance"]
    
    C -->|"is a"| D["Sina"]
    C -->|"is a"| E["Tencent"]
    C -->|"is a"| F["JSL"]
    C -->|"is a"| G["HKQuote"]
    C -->|"is a"| H["DayKline"]
    C -->|"is a"| I["Boc"]
    
    D --> J["Sina Finance API"]
    E --> K["Tencent Finance API"]
    F --> L["JSL API"]
    G --> M["HK Quote API"]
    H --> N["Day K-line API"]
    I --> O["Bank of China API"]
```

Sources: [easyquotation/api.py:7-20]()

The `use()` function maps string identifiers to corresponding data source classes:

```
'sina' → Sina
'qq' or 'tencent' → Tencent
'jsl' → Jsl
'boc' → Boc
'daykline' → DayKline
'hkquote' → HKQuote
```

## Data Source Comparison

The following table provides a comparison of the data sources supported by easyquotation:

| Data Source | Class       | Inherits From   | Max Stocks/Request | API Endpoint                     | Primary Use Case                     |
|-------------|-------------|-----------------|----------------|---------------------------------|--------------------------------------|
| Sina        | `Sina`      | `BaseQuotation` | 800            | http://hq.sinajs.cn/            | Mainland China stocks                |
| Tencent     | `Tencent`   | `BaseQuotation` | 60             | http://qt.gtimg.cn/q=           | Mainland China stocks                |
| JSL         | `Jsl`       | None            | N/A            | Multiple JSL endpoints          | ETFs, QDIIs, convertible bonds      |
| HKQuote     | `HKQuote`   | `BaseQuotation` | N/A            | Not detailed in provided files  | Hong Kong stocks                     |
| DayKline    | `DayKline`  | `BaseQuotation` | 1              | Not detailed in provided files  | Daily K-line data                    |
| BOC         | `Boc`       | None            | N/A            | Not detailed in provided files  | Bank of China exchange rates         |

Sources: [easyquotation/sina.py:11](), [easyquotation/tencent.py:13](), [easyquotation/api.py:7-20]()

## Data Source Class Hierarchy

### Class Hierarchy Diagram

```mermaid
classDiagram
    class BaseQuotation {
        <<abstract>>
        +stock_api: str
        +market_snapshot(prefix): Dict
        +real(stock_codes, prefix): Dict
        +format_response_data(rep_data, **kwargs): Dict
    }
    
    BaseQuotation <|-- Sina
    BaseQuotation <|-- Tencent
    BaseQuotation <|-- HKQuote
    BaseQuotation <|-- DayKline
    
    class Sina {
        +max_num = 800
        +stock_api: str = "http://hq.sinajs.cn/rn={timestamp}&list="
        +format_response_data(rep_data, prefix): Dict
    }
    
    class Tencent {
        +max_num = 60
        +stock_api: str = "http://qt.gtimg.cn/q="
        +format_response_data(rep_data, prefix): Dict
    }
    
    class Jsl {
        +set_cookie(cookie: str)
        +etfindex(): Dict
        +qdii(): Dict
        +cb(): Dict
    }
    
    class Boc {
        +get_exchange_rate(): Dict
    }
```

Sources: [easyquotation/api.py:7-20](), [easyquotation/sina.py:8-78](), [easyquotation/tencent.py:9-108](), [easyquotation/jsl.py:12-201]()

## Mainland China Stock Sources

### Sina Finance (`Sina` class)

The `Sina` class provides access to Sina Finance's free stock quotation API. It inherits from `BaseQuotation` and implements the specific methods needed to communicate with and parse responses from the Sina API.

**Key characteristics:**
- Maximum 800 stock codes per request
- API endpoint: `http://hq.sinajs.cn/rn={timestamp}&list=`
- Uses regular expressions for response parsing
- Provides detailed order book data with 5 levels of bid/ask

**Implementation details:**
- Requires a Referer header set to 'http://finance.sina.com.cn/'
- Uses regex patterns to extract data from text responses
- Handles both plain stock codes and prefixed codes (e.g., "sh000001")
- Filters out null data stocks that might appear in responses

Sources: [easyquotation/sina.py:8-78]()

### Tencent Finance (`Tencent` class)

The `Tencent` class retrieves stock data from Tencent (QQ) Finance's API. It also inherits from `BaseQuotation` but has a lower request limit and returns additional metrics.

**Key characteristics:**
- Maximum 60 stock codes per request
- API endpoint: `http://qt.gtimg.cn/q=`
- Returns more extensive metrics than Sina
- Includes fields like PE ratio, PB ratio, market cap, and price limits

**Implementation details:**
- Parses response by splitting on delimiters rather than using regex
- Implements safe parsing methods to handle incomplete responses
- Converts string timestamps to Python datetime objects
- Handles missing fields in the API response

Sources: [easyquotation/tencent.py:9-108]()

## Specialized Data Sources

### 集思录 (`Jsl` class)

The `Jsl` class is specialized for retrieving data from 集思录 (JSL), a platform focused on ETFs and bond information in China. Unlike the stock quotation sources, it doesn't inherit from `BaseQuotation` and implements a completely different interface.

**Key capabilities:**
- Retrieving ETF data with extensive filtering options
- Accessing QDII (Qualified Domestic Institutional Investor) fund data
- Fetching convertible bond information

**Implementation details:**
- Supports cookie-based authentication via the `set_cookie()` method
- Implements three main methods: `etfindex()`, `qdii()`, and `cb()`
- Allows filtering results by trading volume and discount/premium rates
- Formats responses into structured dictionaries with specialized fields

```mermaid
graph TD
    A["Jsl Class"] --> B["etfindex() Method"]
    A --> C["qdii() Method"]
    A --> D["cb() Method"]
    
    B --> E["ETF Index URL"]
    C --> F["QDII URL"]
    D --> G["Convertible Bond URL"]
    
    B --> H["Filter by index_id"]
    B --> I["Filter by min_volume"]
    B --> J["Filter by discount rate"]
    
    C --> K["Filter by min_volume"]
    
    D --> L["Filter by min_volume"]
    D --> M["Optional cookie auth"]
```

Sources: [easyquotation/jsl.py:12-201]()

### Other Data Sources

Easyquotation includes several other specialized data sources that are mentioned in the factory implementation but not detailed in the provided files:

1. **HKQuote**: Retrieves quotes for Hong Kong stock market securities
2. **DayKline**: Provides daily K-line (candlestick) chart data, limited to 1 stock per request
3. **Boc**: Retrieves currency exchange rates from the Bank of China

These specialized sources are accessed through the same factory pattern:

```python
hk_quotation = easyquotation.use('hkquote')
kline_data = easyquotation.use('daykline')
exchange_rates = easyquotation.use('boc')
```

Sources: [easyquotation/api.py:7-20]()

## Response Data Structure

### Stock Data Structure Diagram

```mermaid
graph TD
    A["Response Dictionary"] -->|"key"| B["Stock Code (e.g., 'sh000001')"]
    B -->|"value"| C["Stock Details Dictionary"]
    
    C --> D["name: String - Stock Name"]
    C --> E["open: Float - Opening Price"]
    C --> F["close: Float - Previous Close Price"]
    C --> G["now: Float - Current Price"]
    C --> H["high: Float - Day High"]
    C --> I["low: Float - Day Low"]
    C --> J["buy/sell: Float - Best Bid/Ask"]
    C --> K["turnover: Integer - Transaction Count"]
    C --> L["volume: Float - Trading Volume"]
    
    C --> M["Bid/Ask Data"]
    M --> N["bid1...bid5: Float - Bid Prices"]
    M --> O["bid1_volume...bid5_volume: Integer - Bid Volumes"]
    M --> P["ask1...ask5: Float - Ask Prices"]
    M --> Q["ask1_volume...ask5_volume: Integer - Ask Volumes"]
    
    C --> R["date: String - Quote Date"]
    C --> S["time: String - Quote Time"]
```

The exact fields vary between data sources:

- **Sina** provides the core fields shown in the diagram above
- **Tencent** adds fields like PE ratio, PB ratio, market cap, and price limits
- **JSL** returns specialized data structures relevant to ETFs, QDIIs, and convertible bonds

Sources: [easyquotation/sina.py:35-78](), [easyquotation/tencent.py:19-87]()

## Data Access Flow

### Typical Data Access Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Factory as "api.use()"
    participant DataSource as "Data Source"
    participant ExternalAPI as "External API"
    
    Client->>Factory: use('sina')
    Factory->>DataSource: create Sina instance
    DataSource-->>Client: return instance
    
    alt Get market snapshot
        Client->>DataSource: market_snapshot(prefix=True)
        DataSource->>DataSource: get_stock_data(all_stocks)
        DataSource->>ExternalAPI: HTTP request with all stock codes
        ExternalAPI-->>DataSource: Raw text response
        DataSource->>DataSource: format_response_data(response, prefix=True)
        DataSource-->>Client: Formatted dictionary
    else Get specific stocks
        Client->>DataSource: real(['000001', '162411'])
        DataSource->>DataSource: get_stock_data(specified_stocks)
        DataSource->>ExternalAPI: HTTP request with stock codes
        ExternalAPI-->>DataSource: Raw text response
        DataSource->>DataSource: format_response_data(response)
        DataSource-->>Client: Formatted dictionary
    end
```

Sources: [easyquotation/sina.py:35-78](), [easyquotation/tencent.py:19-87]()

## Summary

The easyquotation library provides a unified interface to multiple financial data sources through a factory pattern. Each data source is implemented as a class that either inherits from `BaseQuotation` (for stock quotation sources) or implements a specialized interface (for ETFs, bonds, etc.).

The primary stock quotation sources for mainland China are Sina and Tencent, with Sina supporting more stocks per request (800 vs 60) but Tencent providing additional metrics. The library also includes specialized sources for ETFs, bonds (through JSL), Hong Kong stocks, K-line data, and exchange rates.

All data sources format their responses into structured dictionaries, making it easy to access and process the retrieved financial data programmatically. For detailed usage instructions, see [Usage Guide](#4).

Sources: [easyquotation/api.py:7-20](), [easyquotation/sina.py:8-78](), [easyquotation/tencent.py:9-108](), [easyquotation/jsl.py:12-201]()

---

# Page: Mainland China Sources

# Mainland China Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/sina.py](easyquotation/sina.py)
- [easyquotation/tencent.py](easyquotation/tencent.py)
- [tests/test_sina.py](tests/test_sina.py)

</details>



## Purpose and Scope

This document provides detailed documentation for the Sina Finance and Tencent Finance data sources in the easyquotation library. These two sources allow users to fetch real-time stock quotes from mainland China's major financial data providers. For information about other specialized data sources like JSL, HKQuote, DayKline, and BOC, see [Specialized Sources](#2.2.2).

## Overview

Sina Finance and Tencent Finance are two primary free data sources for mainland China stock market information. The easyquotation library implements dedicated classes for each provider, following the same interface defined by the BaseQuotation abstract class.

```mermaid
classDiagram
    BaseQuotation <|-- Sina
    BaseQuotation <|-- Tencent
    
    class BaseQuotation {
        <<abstract>>
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
        +real(stock_codes, prefix): Dict
        +market_snapshot(prefix): Dict
    }
    
    class Sina {
        +max_num: int = 800
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
        +_get_headers(): Dict
    }
    
    class Tencent {
        +max_num: int = 60
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
        +_safe_float(s): Optional[float]
        +_safe_acquire_float(stock, idx): Optional[float]
    }
```

Sources: [easyquotation/sina.py:8-78](), [easyquotation/tencent.py:9-108]()

## Sina Finance Data Source

### Class Overview

The `Sina` class implements access to Sina Finance's free stock quote API. It inherits from `BaseQuotation` and provides mainland China stock data with up to 800 stocks per request.

Key features:
- Supports market snapshots and specific stock queries
- Returns detailed stock information including name, price, volume, and bid/ask data
- Handles missing or empty stock data gracefully

### API Details

The Sina Finance API is accessed via HTTP GET requests with a list of stock codes. The API accepts up to 800 stock codes per request, making it efficient for fetching large batches of stock data.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Sina as "Sina Class"
    participant API as "Sina Finance API"
    
    Client->>Sina: real(['sh000001', '162411'])
    Sina->>Sina: gen_stock_list(stock_codes)
    Sina->>Sina: _fetch_stock_data(stock_list)
    Sina->>API: HTTP GET http://hq.sinajs.cn/rn={timestamp}&list=sh000001,162411
    API-->>Sina: Raw text response
    Sina->>Sina: format_response_data(response)
    Sina-->>Client: Formatted dictionary of stock data
```

Sources: [easyquotation/sina.py:24-33]()

The Sina API endpoint is defined in the `stock_api` property:

```python
@property
def stock_api(self) -> str:
    return f"http://hq.sinajs.cn/rn={int(time.time() * 1000)}&list="
```

The endpoint includes a timestamp parameter (`rn`) to prevent caching. Additionally, the `_get_headers` method adds a required Referer header to the request:

```python
def _get_headers(self) -> dict:
    headers = super()._get_headers()
    return {
        **headers,
        'Referer': 'http://finance.sina.com.cn/'
    }
```

Sources: [easyquotation/sina.py:24-33]()

### Data Parsing

Sina responds with a text format that needs to be parsed using regular expressions. The class defines regex patterns to extract stock details:

```python
grep_detail = re.compile(
    r"(\d+)=[^\s]([^\s,]+?)%s%s"
    % (r",([\.\d]+)" * 29, r",([-\.\d:]+)" * 2)
)
grep_detail_with_prefix = re.compile(
    r"(\w{2}\d+)=[^\s]([^\s,]+?)%s%s"
    % (r",([\.\d]+)" * 29, r",([-\.\d:]+)" * 2)
)
del_null_data_stock = re.compile(
    r"(\w{2}\d+)=\"\";"
)
```

The `format_response_data` method handles the parsing of the raw API response and converts it into a structured dictionary.

Sources: [easyquotation/sina.py:11-22](), [easyquotation/sina.py:35-78]()

### Response Format

The Sina data source returns a dictionary with stock codes as keys and detailed stock information as values. Each stock entry contains the following fields:

| Field | Type | Description |
|-------|------|-------------|
| name | string | Stock name |
| open | float | Opening price |
| close | float | Previous closing price |
| now | float | Current price |
| high | float | Day high |
| low | float | Day low |
| buy | float | Current bid price |
| sell | float | Current ask price |
| turnover | int | Turnover rate |
| volume | float | Trading volume |
| bid1 to bid5 | float | Five levels of bid prices |
| bid1_volume to bid5_volume | int | Volumes at each bid price level |
| ask1 to ask5 | float | Five levels of ask prices |
| ask1_volume to ask5_volume | int | Volumes at each ask price level |
| date | string | Trading date (YYYY-MM-DD) |
| time | string | Trading time (HH:MM:SS) |

Sources: [easyquotation/sina.py:35-78]()

### Handling Empty Data

The Sina source includes special handling for empty stock data. When the API returns an empty string for a stock (e.g., `var hq_str_sz160923="";`), the implementation skips that stock to avoid parsing errors.

Sources: [tests/test_sina.py:22-100]()

## Tencent Finance Data Source

### Class Overview

The `Tencent` class provides access to Tencent Finance's free stock quote API. Similar to the Sina class, it inherits from `BaseQuotation` but has a lower limit of 60 stocks per request.

Key features:
- Returns more detailed stock information than Sina
- Includes PE ratio, PB ratio, market capitalization, and other metrics
- Handles missing values gracefully with safe float parsing

### API Details

The Tencent Finance API is accessed through HTTP GET requests with a list of stock codes. The API endpoint is:

```python
@property
def stock_api(self) -> str:
    return "http://qt.gtimg.cn/q="
```

Unlike Sina, Tencent doesn't require a timestamp parameter or special headers.

Sources: [easyquotation/tencent.py:15-17]()

```mermaid
flowchart TD
    A["Client Code"] --> |"use('tencent')"| B["Factory (api.py)"]
    B --> |"creates"| C["Tencent Class"]
    C --> |"real(['sh000001', '162411'])"| D["gen_stock_list()"]
    D --> E["_fetch_stock_data()"]
    E --> |"HTTP GET"| F["Tencent API\nhttp://qt.gtimg.cn/q=sh000001,162411"]
    F --> |"response"| G["format_response_data()"]
    G --> |"parsed data"| H["Stock Data Dictionary"]
    H --> A
```

Sources: [easyquotation/tencent.py:9-108]()

### Data Parsing

Tencent's API returns data in a different format than Sina. The `format_response_data` method splits the response by semicolons and then further splits each stock's data by tildes (`~`).

The class includes helper methods to safely handle missing or invalid numeric values:

```python
def _safe_float(self, s: str) -> Optional[float]:
    try:
        return float(s)
    except ValueError:
        return None

def _safe_acquire_float(self, stock: list, idx: int) -> Optional[float]:
    try:
        return self._safe_float(stock[idx])
    except IndexError:
        return None
```

These methods ensure that parsing won't fail if certain fields are missing or cannot be converted to floats.

Sources: [easyquotation/tencent.py:19-108]()

### Response Format

The Tencent data source returns a richer set of fields than Sina. In addition to basic price and volume data, it includes:

| Field | Type | Description |
|-------|------|-------------|
| name | string | Stock name |
| code | string | Stock code |
| now | float | Current price |
| close | float | Previous closing price |
| open | float | Opening price |
| volume | float | Trading volume (in shares) |
| bid_volume | int | Total bid volume |
| ask_volume | float | Total ask volume |
| bid1 to bid5 | float | Five levels of bid prices |
| bid1_volume to bid5_volume | int | Volumes at each bid price level |
| ask1 to ask5 | float | Five levels of ask prices |
| ask1_volume to ask5_volume | int | Volumes at each ask price level |
| datetime | datetime | Trading date and time as Python datetime object |
| high | float | Day high |
| low | float | Day low |
| turnover | float | Turnover rate |
| PE | float | Price-to-earnings ratio |
| PB | float | Price-to-book ratio |
| 涨停价 | float | Upper limit price |
| 跌停价 | float | Lower limit price |
| 流通市值 | float | Circulation market value |
| 总市值 | float | Total market value |

Sources: [easyquotation/tencent.py:32-86]()

## Comparison of Sina and Tencent Sources

### Feature Comparison

| Feature | Sina | Tencent |
|---------|------|---------|
| Max stocks per request | 800 | 60 |
| Data fields | Basic price, volume, bid/ask | Extended with PE, PB, market cap |
| Date/time format | Separate date and time strings | Python datetime object |
| Special requirements | Referer header required | None |
| Empty data handling | Regex filtering | Safe type conversion |

### Usage Considerations

- **Sina** is more efficient when fetching large numbers of stocks due to its higher limit of 800 stocks per request.
- **Tencent** provides more detailed financial metrics, making it better for fundamental analysis.
- **Sina** requires a Referer header to work correctly, which is handled automatically by the implementation.
- **Tencent** converts date and time to a Python datetime object, which is more convenient for further processing.

Choose the appropriate source based on your specific needs:
- For maximum performance with large watchlists, use Sina
- For detailed fundamental data, use Tencent

Sources: [easyquotation/sina.py:8-78](), [easyquotation/tencent.py:9-108]()

## Basic Usage Examples

Here are some basic examples of how to use the Sina and Tencent data sources:

### Fetch data from Sina

```python
import easyquotation

# Create a Sina quotation instance
quotation = easyquotation.use('sina')

# Get data for specific stocks
data = quotation.real(['sh000001', 'sz399001'])

# Get market snapshot with stock code prefixes
snapshot = quotation.market_snapshot(prefix=True)
```

### Fetch data from Tencent

```python
import easyquotation

# Create a Tencent quotation instance
quotation = easyquotation.use('tencent')

# Get data for specific stocks
data = quotation.real(['sh000001', 'sz399001'])

# Get market snapshot with stock code prefixes
snapshot = quotation.market_snapshot(prefix=True)
```

For more comprehensive usage examples, see [Basic Usage](#4.1).

Sources: [easyquotation/sina.py:8-78](), [easyquotation/tencent.py:9-108]()

---

# Page: Specialized Sources

# Specialized Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/boc.py](easyquotation/boc.py)
- [easyquotation/daykline.py](easyquotation/daykline.py)
- [easyquotation/jsl.py](easyquotation/jsl.py)

</details>



## Purpose and Scope

This document provides detailed documentation of the specialized data sources within the easyquotation library. These sources include JSL (集思录), DayKline, HKQuote, and BOC (Bank of China). Unlike the mainstream China A-share sources covered in [Mainland China Sources](#2.2.1), these specialized sources are designed to provide access to specific market segments and financial instruments such as ETFs, QDII funds, convertible bonds, Hong Kong stocks, and exchange rates.

## Overview of Specialized Sources

The easyquotation library includes several specialized data sources that cater to specific market segments and data needs beyond the main stock markets:

| Source | Primary Function | Base Class | Data Types |
|--------|-----------------|------------|------------|
| JSL (集思录) | Provides data on ETFs, QDIIs, and convertible bonds | Independent | ETF indexes, QDII funds, Convertible bonds |
| DayKline | Provides historical K-line data | BaseQuotation | Daily K-line data for stocks |
| HKQuote | Provides Hong Kong stock quotes | BaseQuotation | Real-time Hong Kong stock data |
| BOC | Provides exchange rate data | Independent | Currency exchange rates |

These specialized sources expand the capabilities of easyquotation beyond simply providing real-time stock quotes, allowing users to access a broader range of financial information.

Sources: [easyquotation/jsl.py:1-210](), [easyquotation/daykline.py:1-57](), [easyquotation/boc.py:1-19]()

## Specialized Sources Architecture

```mermaid
classDiagram
    BaseQuotation <|-- DayKline
    BaseQuotation <|-- HKQuote
    
    class Jsl {
        __jsl_login_url: str
        __etf_index_url: str
        __etf_gold_url: str
        __etf_money_url: str
        __qdii_url: str
        __cb_url: str
        _cookie: Optional[str]
        set_cookie(cookie: str)
        _get_headers() dict
        formatetfindexjson(fundbjson)
        formatjisilujson(data)
        percentage2float(per)
        etfindex(index_id, min_volume, max_discount, min_discount)
        qdii(min_volume)
        cb(min_volume, cookie)
    }
    
    class DayKline {
        max_num: int = 1
        stock_api: str
        _gen_stock_prefix(stock_codes, day)
        format_response_data(rep_data, **kwargs)
    }
    
    class HKQuote {
        stock_api: str
        format_response_data(rep_data, **kwargs)
    }
    
    class Boc {
        url: str
        get_exchange_rate(currency)
    }
    
    class BaseQuotation {
        <<abstract>>
        max_num: int
        _session: Session
        stock_list: List
        stock_api: str
        format_response_data(rep_data, **kwargs)
    }
```

Sources: [easyquotation/jsl.py:12-200](), [easyquotation/daykline.py:22-52](), [easyquotation/boc.py:7-18]()

## Data Flow Among Specialized Sources

```mermaid
flowchart TD
    A["Client Application"] --> B["easyquotation API"]
    
    B --> C["JSL"]
    B --> D["DayKline"]
    B --> E["HKQuote"]
    B --> F["BOC"]
    
    C --> G["JSL API"]
    C --> H["ETF Data"]
    C --> I["QDII Data"]
    C --> J["Convertible Bond Data"]
    
    D --> K["Tencent K-line API"]
    D --> L["Historical Price Data"]
    
    E --> M["HK Stock API"]
    E --> N["HK Stock Quotes"]
    
    F --> O["BOC Website"]
    F --> P["Currency Exchange Rates"]
```

Sources: [easyquotation/jsl.py:17-36](), [easyquotation/daykline.py:27-30](), [easyquotation/boc.py:10]()

## JSL (集思录) Data Source

The `Jsl` class provides access to data from 集思录 (JiSiLu), a financial data platform specializing in ETF, QDII funds, and convertible bonds. Unlike other data sources in easyquotation, `Jsl` is not derived from `BaseQuotation` and has its own unique implementation.

### Features

- ETF index data retrieval with filtering options
- QDII fund data retrieval
- Convertible bond data retrieval
- Support for authentication via cookies

### Key Methods

#### ETF Index

```python
def etfindex(self, index_id="", min_volume=0, max_discount=None, min_discount=None)
```

Retrieves ETF data with these filtering parameters:
- `index_id`: Filter by specific index ID
- `min_volume`: Minimum trading volume
- `max_discount`: Maximum discount rate (for discount arbitrage)
- `min_discount`: Minimum discount rate (for premium arbitrage)

#### QDII Funds

```python
def qdii(self, min_volume=0)
```

Retrieves QDII fund data with optional minimum volume filtering.

#### Convertible Bonds

```python
def cb(self, min_volume=0, cookie=None)
```

Retrieves convertible bond data with optional minimum volume filtering and authentication cookie.

### Authentication

The `set_cookie` method allows setting authentication cookies for requests requiring login:

```python
def set_cookie(self, cookie: str)
```

Sources: [easyquotation/jsl.py:12-200]()

## DayKline Data Source

The `DayKline` class provides historical K-line data primarily for Hong Kong stocks. It inherits from `BaseQuotation` and specializes in retrieving daily price histories.

### Features

- Historical daily K-line data retrieval
- Adjustable time range (number of days)
- Support for qfq (forward adjusted) data

### Implementation Details

The `DayKline` class uses Tencent's free quote service to retrieve historical price data. It has a `max_num` of 1, meaning it processes one stock code at a time.

Key methods include:

- `stock_api`: Returns the base URL for the Tencent K-line API
- `_gen_stock_prefix`: Generates request parameters with stock code and number of days
- `format_response_data`: Parses and formats the raw API response

Sample URL format:
```
http://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get?_var=kline_dayqfq&param=hk00001,day,,,660,qfq
```

Sources: [easyquotation/daykline.py:1-57]()

## BOC (Bank of China) Data Source

The `Boc` class provides access to exchange rate data from the Bank of China website. Unlike most other data sources, it is not derived from `BaseQuotation`.

### Features

- Exchange rate data retrieval
- Currently specialized for USD/CNY rates

### Implementation

The `Boc` class scrapes exchange rate data from the Bank of China website:

```python
url = "http://www.boc.cn/sourcedb/whpj/"
```

The `get_exchange_rate` method retrieves the buy and sell rates for specified currencies (default is USD):

```python
def get_exchange_rate(self, currency="usa")
```

Returns a dictionary with `buy` and `sell` rates.

Sources: [easyquotation/boc.py:1-19]()

## Usage Patterns Across Specialized Sources

```mermaid
sequenceDiagram
    participant Client
    participant JSL as "Jsl Class"
    participant DayKline as "DayKline Class"
    participant Boc as "Boc Class"
    participant APIs as "External APIs"
    
    note over Client: ETF Data Retrieval
    Client->>JSL: Create JSL instance
    Client->>JSL: Optional: set_cookie(cookie)
    Client->>JSL: etfindex(index_id, min_volume, max_discount, min_discount)
    JSL->>APIs: HTTP request to JiSiLu ETF API
    APIs-->>JSL: ETF data response
    JSL->>JSL: Format and filter data
    JSL-->>Client: Formatted ETF dictionary

    note over Client: Historical K-line Data Retrieval
    Client->>DayKline: quotation = use("day_kline")
    Client->>DayKline: real(['hk00001'], day=500)
    DayKline->>APIs: HTTP request to Tencent K-line API
    APIs-->>DayKline: K-line data response
    DayKline->>DayKline: format_response_data()
    DayKline-->>Client: Historical price dictionary
    
    note over Client: Exchange Rate Retrieval
    Client->>Boc: Create Boc instance
    Client->>Boc: get_exchange_rate("usa")
    Boc->>APIs: HTTP request to BOC website
    APIs-->>Boc: HTML response
    Boc->>Boc: Parse exchange rates
    Boc-->>Client: Exchange rate dictionary
```

Sources: [easyquotation/jsl.py:87-200](), [easyquotation/daykline.py:22-52](), [easyquotation/boc.py:12-18]()

## Data Structures

### JSL ETF Data Structure

The `etfindex` method returns a dictionary with ETF fund IDs as keys and data details as values:

```python
{
    "fund_id1": {
        "fund_id": "512880",
        "name": "证券ETF",
        "index_id": "399975",
        "price": "1.036",
        "volume": "11319.3",
        "discount_rt": "-0.29%",
        # Additional fields...
    },
    "fund_id2": {
        # Similar structure
    }
}
```

### DayKline Data Structure

The `DayKline` class returns a dictionary with stock codes as keys and lists of daily data points as values:

```python
{
    "00001": [
        ["2021-01-01", "open", "close", "high", "low", "volume", ...],
        ["2021-01-02", "open", "close", "high", "low", "volume", ...],
        # Additional days...
    ],
    "00700": [
        # Similar structure
    ]
}
```

### BOC Exchange Rate Structure

The `get_exchange_rate` method returns a simple dictionary with buy and sell rates:

```python
{
    "buy": "7.1234",
    "sell": "7.2345"
}
```

Sources: [easyquotation/jsl.py:60-76](), [easyquotation/daykline.py:35-52](), [easyquotation/boc.py:12-18]()

## Integration with Main System

The specialized sources integrate with the main easyquotation system in different ways:

1. `DayKline` inherits from `BaseQuotation`, making it accessible through the standard factory pattern with `quotation = easyquotation.use("day_kline")`.

2. `Jsl` and `Boc` are standalone classes that must be instantiated directly:
   ```python
   jsl = easyquotation.jsl.Jsl()
   boc = easyquotation.boc.Boc()
   ```

This mixed approach allows specialized sources to maintain their unique features while still providing a consistent interface where appropriate.

Sources: [easyquotation/jsl.py:12](), [easyquotation/daykline.py:22](), [easyquotation/boc.py:7]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides comprehensive instructions for installing the `easyquotation` library, a Python package designed for retrieving stock market data from various Chinese and Hong Kong financial sources. For information about using the library after installation, please refer to the [Usage Guide](#4).

## System Requirements

Before installing `easyquotation`, ensure your system meets the following requirements:

- **Python**: Version 3.6 or higher
- **Dependencies**: The `requests` library (installed automatically during setup)

```mermaid
flowchart TD
    A["System Requirements"] --> B["Python 3.6+"]
    A --> C["requests library"]
    B --> D["easyquotation installation"]
    C --> D
```

Sources: [README.md:37-37](), [requirements.txt:1-1](), [setup.py:22-22](), [setup.py:28-28]()

## Installation Methods

There are two primary methods to install the `easyquotation` library: using pip (recommended) or from source.

### Using pip (Recommended)

The simplest way to install `easyquotation` is using pip, Python's package manager:

```
pip install easyquotation
```

This command downloads and installs the latest stable version of `easyquotation` from the Python Package Index (PyPI).

### Installing from Source

If you need the latest development version or want to contribute to the project, you can install from source:

1. Clone the repository from GitHub:
   ```
   git clone https://github.com/shidenggui/easyquotation.git
   ```

2. Navigate to the project directory:
   ```
   cd easyquotation
   ```

3. Install the package:
   ```
   python setup.py install
   ```

```mermaid
flowchart TD
    A["Installation Methods"] --> B["Using pip"]
    A --> C["From Source"]
    
    B --> D["pip install easyquotation"]
    
    C --> E["1. Clone repository"]
    E --> F["2. Navigate to directory"]
    F --> G["3. python setup.py install"]
    
    D --> H["easyquotation installed"]
    G --> H
```

Sources: [README.md:39-43](), [README.md:45-49](), [setup.py:11-31]()

## Package Structure

After installation, the `easyquotation` package structure is organized as follows:

```mermaid
flowchart TD
    A["easyquotation package"] --> B["api.py: Factory Pattern"]
    A --> C["basequotation.py: Base Class"]
    A --> D["helpers.py: Utilities"]
    A --> E["Data Source Modules"]
    A --> F["stock_codes.conf: Stock Code List"]
    
    E --> G["sina.py: Sina Finance"]
    E --> H["tencent.py: Tencent Finance"]
    E --> I["jsl.py: 集思录 (JSL)"]
    E --> J["hkquote.py: Hong Kong Quotes"]
    E --> K["daykline.py: Daily K-line"]
    E --> L["boc.py: Bank of China"]
```

Sources: [setup.py:29-30]()

## Verifying Installation

To verify that `easyquotation` has been installed correctly, you can run the following Python code:

```python
import easyquotation

# Check the version
print(easyquotation.__version__)

# Try to create a quotation instance
quotation = easyquotation.use('sina')
```

If no errors occur, the installation is successful.

## Updating Stock Codes

After installation, you might want to update the internal stock code database to ensure you have the latest stock codes:

```python
import easyquotation
easyquotation.update_stock_codes()
```

This function updates the built-in `stock_codes.conf` file with the latest stock codes from the market.

Sources: [README.md:125-128]()

## Upgrading easyquotation

To upgrade your existing installation to the latest version:

```
pip install easyquotation --upgrade
```

This command will fetch the newest version from PyPI and update your installation.

Sources: [README.md:51-55]()

## Development Environment Setup

If you're a developer planning to contribute to `easyquotation`, you can set up a development environment using Pipenv:

1. Install Pipenv if not already installed:
   ```
   pip install pipenv
   ```

2. Initialize the development environment:
   ```
   make init
   ```

3. Access the virtual environment:
   ```
   pipenv shell
   ```

The `make init` command sets up a virtual environment with all the necessary development dependencies and configures pre-commit hooks.

```mermaid
flowchart TD
    A["Development Setup"] --> B["Install pipenv"]
    B --> C["Run 'make init'"]
    C --> D["Enter virtual env with 'pipenv shell'"]
    
    C --> E["Installs dependencies"]
    C --> F["Configures pre-commit hooks"]
```

Sources: [Makefile:1-5]()

## Common Installation Issues

### Dependency Conflicts

If you encounter dependency conflicts during installation, try installing in an isolated environment:

```
python -m venv easyquotation_env
source easyquotation_env/bin/activate  # On Windows: easyquotation_env\Scripts\activate
pip install easyquotation
```

### Permission Errors

If you encounter permission errors during installation with pip, try:

```
pip install easyquotation --user
```

Or use a virtual environment as described above.

### Python Version Compatibility

Remember that `easyquotation` requires Python 3.6 or higher. If you're using an older version of Python, you'll need to upgrade before installing.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [easyquotation/__init__.py](easyquotation/__init__.py)
- [easyquotation/api.py](easyquotation/api.py)

</details>



This guide provides a comprehensive overview of how to use the `easyquotation` library to retrieve stock market data from various sources. The library offers a unified interface to access real-time quotes from Sina Finance, Tencent Finance, JSL (集思录), Hong Kong stock markets, daily K-line data, and Bank of China exchange rates.

For information about installation, see [Installation Guide](#3). For details about the system architecture, see [Architecture](#2).

## Data Source Selection

The first step in using `easyquotation` is selecting the appropriate data source for your needs.

```python
import easyquotation

# Select a data source
quotation = easyquotation.use('sina')  # Options: 'sina', 'tencent'/'qq', 'jsl', 'hkquote', 'daykline', 'boc'
```

The `use()` function acts as a factory that creates and returns an instance of the appropriate quotation class based on the source name provided.

Sources: [easyquotation/api.py:7-20]()

```mermaid
flowchart TD
    A["Client Code"] -->|"import easyquotation"| B["easyquotation"]
    B -->|"use('sina')"| C["Factory (api.py)"]
    C -->|"Returns Sina instance"| D["Sina Quotation Object"]
    C -->|"Returns Tencent instance"| E["Tencent Quotation Object"]
    C -->|"Returns JSL instance"| F["JSL Quotation Object"]
    C -->|"Returns HKQuote instance"| G["HKQuote Object"]
    C -->|"Returns DayKline instance"| H["DayKline Object"]
    C -->|"Returns Boc instance"| I["Boc Object"]
```

Sources: [easyquotation/api.py:1-20]()

## Retrieving Mainland China Stock Data

### Market Snapshot

To get real-time data for all stocks in the market:

```python
# Get market snapshot with market prefixes (sz/sh/bj)
data = quotation.market_snapshot(prefix=True)
```

The `prefix` parameter determines whether stock codes in the returned data include market prefixes (e.g., 'sh000001' vs '000001').

### Retrieving Data for Specific Stocks

```python
# Single stock
single_stock = quotation.real('162411')

# Multiple stocks
multiple_stocks = quotation.real(['000001', '162411'])

# With market prefixes
prefixed_stocks = quotation.real(['sh000001', 'sz000001'], prefix=True)
```

Sources: [README.md:71-123]()

### Understanding the Returned Data

The data returned by both `market_snapshot()` and `real()` methods is a dictionary with stock codes as keys and detailed stock information as values.

```mermaid
graph TD
    subgraph "Data Structure"
        A["Dictionary<br/>stock_code → stock_details"] --> B["'sh000001': {...}"]
        A --> C["'sz162411': {...}"]
        A --> D["Other stocks..."]
        
        B --> E["Stock Details Dictionary"]
        
        E --> F["name: Stock name (string)"]
        E --> G["now: Current price (float)"]
        E --> H["open: Opening price (float)"]
        E --> I["close: Previous close (float)"]
        E --> J["high: Day high (float)"]
        E --> K["low: Day low (float)"]
        E --> L["buy/bid1: Buy price (float)"]
        E --> M["sell/ask1: Sell price (float)"]
        E --> N["turnover: Volume (integer)"]
        E --> O["volume: Traded value (float)"]
        E --> P["bid/ask levels (multiple)"]
        E --> Q["date: Date (string)"]
        E --> R["time: Time (string)"]
    end
```

Sources: [README.md:80-104]()

## Working with Specialized Data Sources

### JSL (集思录) Data

JSL (集思录) provides specialized financial data including ETFs, bonds, and other financial products.

```python
# Select JSL data source
jsl_quotation = easyquotation.use('jsl')

# Optional: Set cookie for extended access
jsl_quotation.set_cookie('your_jsl_cookie_from_browser')

# Query ETF indices
etf_data = jsl_quotation.etfindex()

# Filter ETF data
filtered_etf = jsl_quotation.etfindex(
    index_id="000016",  # Filter by index ID
    min_volume=100,     # Minimum volume (万元)
    max_discount=-0.5,  # Maximum discount rate (%)
    min_discount=-1.5   # Minimum discount rate (%)
)

# Query QDII funds
qdii_data = jsl_quotation.qdii()

# Query convertible bonds
cb_data = jsl_quotation.cb()
```

Sources: [README.md:197-248]()

### Hong Kong Stock Data

#### Hong Kong Real-time Quotes

```python
# Select HK quote data source
hk_quotation = easyquotation.use('hkquote')

# Get real-time quotes for HK stocks
hk_data = hk_quotation.real(['00001', '00700'])
```

The returned data includes stock code, name, current price, last price, open price, volume, time, high, and low.

Sources: [README.md:156-195]()

#### Hong Kong Daily K-line Data

```python
# Select daily K-line data source
kline_quotation = easyquotation.use('daykline')

# Get daily K-line data for HK stocks
kline_data = kline_quotation.real(['00001', '00700'])
```

The returned data contains an array of daily records with date, open, close, high, low, and volume.

Sources: [README.md:132-154]()

### Bank of China Exchange Rates

```python
# Select BOC data source
boc_quotation = easyquotation.use('boc')

# Get exchange rate data
exchange_rate = boc_quotation.get_exchange_rate('USD')  # For USD exchange rate
```

Sources: [easyquotation/api.py:14-15]()

## Advanced Usage

### Updating Stock Code List

The library maintains an internal list of stock codes. To update this list to the latest version:

```python
easyquotation.update_stock_codes()
```

This function fetches the latest stock codes from the market and updates the internal configuration.

Sources: [README.md:125-129](), [easyquotation/__init__.py:3]()

## Usage Flow Diagram

The following sequence diagram illustrates the typical flow when using the `easyquotation` library:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Factory as "easyquotation.use()"
    participant Quotation as "Quotation Object"
    participant API as "External API"
    
    Client->>Factory: use('sina')
    Factory-->>Client: Return Sina instance
    
    alt Get market snapshot
        Client->>Quotation: market_snapshot(prefix=True)
        Quotation->>API: HTTP Request (parallel)
        API-->>Quotation: JSON/Text Response
        Quotation->>Quotation: Format data
        Quotation-->>Client: Return formatted data
    else Get specific stocks
        Client->>Quotation: real(['000001', '162411'])
        Quotation->>API: HTTP Request
        API-->>Quotation: JSON/Text Response
        Quotation->>Quotation: Format data
        Quotation-->>Client: Return formatted data
    end
```

Sources: [easyquotation/api.py:7-20](), [README.md:71-123]()

## Complete Example

Here's a complete example that demonstrates how to use multiple data sources:

```python
import easyquotation
import time

# Get Sina quotes
sina = easyquotation.use('sina')
print("Getting market snapshot from Sina...")
sina_data = sina.market_snapshot(prefix=True)
print(f"Received data for {len(sina_data)} stocks")

# Get data for specific stocks
print("\nGetting data for specific stocks...")
stock_data = sina.real(['000001', '601398', '601857'])
for code, data in stock_data.items():
    print(f"{code} ({data['name']}): ¥{data['now']}")

# Get Hong Kong quotes
hkquote = easyquotation.use('hkquote')
print("\nGetting Hong Kong stock data...")
hk_data = hkquote.real(['00001', '00700'])
for code, data in hk_data.items():
    print(f"{code} ({data['name']}): ${data['price']}")

# Get ETF data from JSL
jsl = easyquotation.use('jsl')
print("\nGetting ETF data from JSL...")
etf_data = jsl.etfindex(min_volume=100)
for fund_id, data in list(etf_data.items())[:5]:  # Show first 5 items
    print(f"{fund_id} ({data['fund_nm']}): {data['price']} ({data['discount_rt']})")
```

Sources: [README.md:59-248]()

## Data Source Mapping

The following table summarizes the available data sources and their supported features:

| Source Name | Class | Description | Main Methods |
|-------------|-------|-------------|-------------|
| 'sina' | Sina | Sina Finance quotes | market_snapshot(), real() |
| 'tencent', 'qq' | Tencent | Tencent Finance quotes | market_snapshot(), real() |
| 'jsl' | Jsl | 集思录 specialized data | set_cookie(), etfindex(), qdii(), cb() |
| 'hkquote' | HKQuote | Hong Kong stock quotes | real() |
| 'daykline' | DayKline | Daily K-line data | real() |
| 'boc' | Boc | Bank of China exchange rates | get_exchange_rate() |

Sources: [easyquotation/api.py:7-20]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [easyquotation/sina.py](easyquotation/sina.py)
- [easyquotation/tencent.py](easyquotation/tencent.py)
- [tests/test_sina.py](tests/test_sina.py)

</details>



This page documents the fundamental usage patterns for the easyquotation library, focusing on how to retrieve stock quotations from the main data sources (Sina and Tencent). For specialized data sources like JSL (集思录), Hong Kong stocks, and exchange rates, refer to [Working with JSL Data](#4.2) and [Hong Kong and International Data](#4.3).

## Introduction

easyquotation is a Python library designed to quickly fetch real-time stock market data from Chinese stock exchanges. The core feature is the ability to retrieve market-wide quotations in approximately 200ms under normal network conditions.

## Getting Started

To use easyquotation, first import it in your Python script:

```python
import easyquotation
```

### Selecting a Data Source

easyquotation uses a factory pattern to create instances of specific data source classes:

```python
# For Sina Finance
quotation = easyquotation.use('sina')

# For Tencent Finance (two equivalent options)
quotation = easyquotation.use('tencent')
quotation = easyquotation.use('qq')
```

### Data Source Selection Diagram

```mermaid
graph TD
    A["Client Code"] -->|"import easyquotation"| B["easyquotation package"]
    B -->|"quotation = easyquotation.use('sina')"| C["Sina instance"]
    B -->|"quotation = easyquotation.use('tencent')"| D["Tencent instance"]
    C -->|"inherits from"| E["BaseQuotation"]
    D -->|"inherits from"| E["BaseQuotation"]
    C -->|"accesses"| F["Sina Finance API"]
    D -->|"accesses"| G["Tencent Finance API"]
```

Sources: [README.md:68-69]()

## Fetching Market Data

### Getting All Stock Quotations

To retrieve quotations for all stocks in the market:

```python
# Get market-wide data
data = quotation.market_snapshot(prefix=True)
```

The `prefix` parameter determines whether stock codes in the returned data include market prefixes:
- `prefix=True`: Stock codes include market prefixes (e.g., 'sh000001', 'sz000001')
- `prefix=False`: Stock codes don't include market prefixes (e.g., '000001')

Sources: [README.md:71-76]()

### Understanding the Returned Data

The `market_snapshot()` method returns a dictionary where keys are stock codes and values are dictionaries containing detailed stock information:

```python
{
    'sh000159': {
        'name': '国际实业',  # Stock name
        'buy': 8.87,        # Bid price
        'sell': 8.88,       # Ask price
        'now': 8.88,        # Current price
        'open': 8.99,       # Opening price
        'close': 8.96,      # Previous closing price
        'high': 9.15,       # Highest price
        'low': 8.83,        # Lowest price
        'turnover': 22545048,      # Trading volume (shares)
        'volume': 202704887.74,    # Trading amount (CNY)
        'ask1': 8.88,       # First ask price
        'ask1_volume': 111900,     # First ask volume
        'ask2': 8.89,
        'ask2_volume': 54700,
        'bid1': 8.87,       # First bid price
        'bid1_volume': 21800,      # First bid volume
        'bid2': 8.86, 
        'bid2_volume': 78400,
        'date': '2016-02-19',
        'time': '14:30:00',
    },
    # ... more stocks ...
}
```

Sources: [README.md:80-104](), [sina.py:35-78](), [tencent.py:19-87]()

### Data Structure Diagram

```mermaid
graph TD
    A["Return Dictionary"] -->|"key: stock_code"| B["Stock Details Dict"]
    B --> C["name: Stock Name (string)"]
    B --> D["now: Current Price (float)"]
    B --> E["open: Opening Price (float)"]
    B --> F["close: Previous Close (float)"]
    B --> G["high: Highest Price (float)"]
    B --> H["low: Lowest Price (float)"]
    B --> I["buy: Bid Price (float)"]
    B --> J["sell: Ask Price (float)"]
    B --> K["turnover: Volume (int)"]
    B --> L["volume: Amount (float)"]
    B --> M["date: Date (string)"]
    B --> N["time: Time (string)"]
    B --> O["bid1...bid5: Bid Prices"]
    B --> P["ask1...ask5: Ask Prices"]
    B --> Q["bid1_volume...bid5_volume: Bid Volumes"]
    B --> R["ask1_volume...ask5_volume: Ask Volumes"]
```

Sources: [sina.py:35-78](), [tencent.py:19-87]()

## Fetching Specific Stock Data

### Getting Data for a Single Stock

To get data for a specific stock:

```python
# Get data for a single stock
data = quotation.real('162411')

# You can also include the market prefix
data = quotation.real('sh000001')
```

Sources: [README.md:109-111]()

### Getting Data for Multiple Stocks

To get data for multiple stocks at once:

```python
# Get data for multiple stocks
data = quotation.real(['000001', '162411'])
```

Sources: [README.md:115-117]()

### Getting Data for Indices and Stocks Simultaneously

To get data for both indices and stocks with the same code but in different markets:

```python
# Get data for both the Shanghai Index and a Shenzhen stock with code 000001
data = quotation.real(['sh000001', 'sz000001'], prefix=True)
```

Sources: [README.md:120-123]()

### Method Call Sequence Diagram

```mermaid
sequenceDiagram
    participant Client
    participant Factory as "easyquotation.use()"
    participant Quotation as "BaseQuotation subclass"
    participant API as "External API"
    
    Client->>Factory: use("sina")
    Factory-->>Client: return Sina instance
    
    alt market_snapshot()
        Client->>Quotation: market_snapshot(prefix=True)
        Quotation->>Quotation: load_stock_codes()
        Quotation->>Quotation: get_stock_data(all_stock_list, prefix=True)
        loop process in chunks (max_num)
            Quotation->>Quotation: _fetch_stock_data(stock_chunk)
            Quotation->>API: HTTP request to stock_api URL
            API-->>Quotation: Raw response data
        end
        Quotation->>Quotation: format_response_data(response_data, prefix=True)
        Quotation-->>Client: Return formatted stock data dict
    else real()
        Client->>Quotation: real(["000001", "162411"])
        Quotation->>Quotation: gen_stock_list(stock_codes)
        Quotation->>Quotation: get_stock_data(filtered_stock_list)
        Quotation->>API: HTTP request to stock_api URL
        API-->>Quotation: Raw response data
        Quotation->>Quotation: format_response_data(response_data)
        Quotation-->>Client: Return formatted stock data dict
    end
```

Sources: [sina.py:8-78](), [tencent.py:9-108]()

## Implementation Differences

Sina and Tencent sources have different implementations and capabilities:

| Feature | Sina | Tencent |
|---------|------|---------|
| Maximum stocks per request | 800 | 60 |
| API URL | http://hq.sinajs.cn/list= | http://qt.gtimg.cn/q= |
| Response format | Different response parsing logic | Different response parsing logic |
| Returned fields | Standard fields + detailed bid/ask info | Standard fields + additional metrics (PE, PB, etc.) |

Sources: [sina.py:11](), [tencent.py:13]()

## Updating Stock Codes

easyquotation maintains an internal list of stock codes. To update this list (e.g., when new stocks are listed):

```python
easyquotation.update_stock_codes()
```

Sources: [README.md:125-129]()

## Basic Usage Process Flow

```mermaid
flowchart TD
    A["1. Import easyquotation"] --> B["2. Select data source with use()"]
    B --> C["3. Choose data retrieval method"]
    C --> D["4a. market_snapshot() for all stocks"]
    C --> E["4b. real() for specific stocks"]
    D --> F["5. Process returned data"]
    E --> F
```

Sources: [README.md:57-123]()

## Error Handling

The library handles various edge cases, including:

1. Empty stock data responses (e.g., `var hq_str_sz160923="";`)
2. Securities with incomplete field data
3. Formatting variations in the API responses

See the test file [tests/test_sina.py]() for examples of how these cases are handled.

Sources: [tests/test_sina.py:21-100](), [tencent.py:89-108]()

## Summary

This page covered the basic usage of easyquotation for fetching stock market data from Sina and Tencent sources. You've learned how to:

1. Select a data source using the factory pattern
2. Fetch data for all stocks in the market
3. Fetch data for specific stocks
4. Handle market prefixes
5. Update the internal stock code list

For more advanced usage with specialized data sources, refer to [Working with JSL Data](#4.2) and [Hong Kong and International Data](#4.3).

---

# Page: Working with JSL Data

# Working with JSL Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [easyquotation/jsl.py](easyquotation/jsl.py)

</details>



This page provides a comprehensive guide for working with JSL (集思录, 'Jisilu') data through the easyquotation library. JSL is a specialized data source that provides financial information about ETFs (Exchange-Traded Funds), QDIIs (Qualified Domestic Institutional Investors), and convertible bonds in the Chinese markets. This guide covers how to access, query, and filter JSL data for various investment analysis purposes.

For information about other data sources like Sina and Tencent, see [Basic Usage](#4.1). For information about Hong Kong and international data, see [Hong Kong and International Data](#4.3).

## Overview of JSL in easyquotation

The JSL functionality is implemented in the `Jsl` class, which provides methods to access different types of financial instrument data from the JSL website.

### JSL Class Architecture

```mermaid
classDiagram
    class Jsl {
        +set_cookie(cookie: str)
        +etfindex(index_id: str, min_volume: float, min_discount: str|float, max_discount: str|float) -> dict
        +qdii(min_volume: float) -> dict
        +cb(min_volume: float) -> dict
        -percentage2float(per: str) -> float
        -formatetfindexjson(fundbjson: dict) -> dict
        -formatjisilujson(data: dict) -> dict
    }
```

Sources: [easyquotation/jsl.py:12-201]()

### Data Flow Between Client and JSL API

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant EasyQuotation as "easyquotation.use('jsl')"
    participant JslClass as "Jsl Class"
    participant JSLAPI as "JSL API Endpoints"
    
    Client->>EasyQuotation: use('jsl')
    EasyQuotation->>JslClass: create instance
    JslClass-->>Client: return quotation object
    
    alt Set cookie (optional)
        Client->>JslClass: set_cookie(cookie)
    end
    
    alt Get ETF index data
        Client->>JslClass: etfindex(filters)
        JslClass->>JSLAPI: HTTP request to ETF endpoint
        JSLAPI-->>JslClass: JSON response
        JslClass->>JslClass: formatetfindexjson()
        JslClass->>JslClass: apply filters
        JslClass-->>Client: Formatted ETF data
    else Get QDII data
        Client->>JslClass: qdii(min_volume)
        JslClass->>JSLAPI: HTTP request to QDII endpoint
        JSLAPI-->>JslClass: JSON response
        JslClass->>JslClass: formatjisilujson()
        JslClass->>JslClass: apply filters
        JslClass-->>Client: Formatted QDII data
    else Get Convertible Bond data
        Client->>JslClass: cb(min_volume)
        JslClass->>JSLAPI: HTTP request to CB endpoint
        JSLAPI-->>JslClass: JSON response
        JslClass->>JslClass: formatjisilujson()
        JslClass->>JslClass: apply filters
        JslClass-->>Client: Formatted CB data
    end
```

Sources: [easyquotation/jsl.py:18-35](), [easyquotation/jsl.py:88-200]()

## Setting Up JSL Access

To use JSL data, first import easyquotation and create a JSL instance:

```python
import easyquotation
quotation = easyquotation.use('jsl')
```

### Setting Cookies (Optional)

By default, the JSL API restricts access to certain data without authentication. To access full data, you should set a cookie obtained from your browser after logging into the JSL website:

```python
quotation.set_cookie('from_browser_cookie_here')
```

This will allow you to access more comprehensive data, especially for convertible bonds.

Sources: [easyquotation/jsl.py:47-48](), [easyquotation/jsl.py:49-57](), [README.md:203-209]()

## Working with ETF Index Data

JSL provides comprehensive data about ETFs tracking various stock indices. This is useful for ETF arbitrage strategies and market analysis.

### Basic ETF Data Retrieval

To get data for all ETFs available on JSL:

```python
etf_data = quotation.etfindex()
```

### Filtering ETF Data

The `etfindex` method supports various filters for targeted data retrieval:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `index_id` | str | Index code to filter ETFs by the index they track | `"000016"` (SSE 50 Index) |
| `min_volume` | float | Minimum trading volume (in 10,000 yuan) | `1000` |
| `min_discount` | str/float | Minimum discount rate (for premium arbitrage) | `"-1.2%"` or `-0.012` |
| `max_discount` | str/float | Maximum discount rate (for discount arbitrage) | `"-0.4%"` or `-0.004` |

Example with multiple filters:

```python
# Get ETFs tracking SSE 50 Index with volume > 0, discount between -1.3% and -0.4%
filtered_etfs = quotation.etfindex(
    index_id="000016",
    min_volume=0,
    min_discount="-1.3%",
    max_discount="-0.4%"
)
```

Sources: [easyquotation/jsl.py:88-150](), [README.md:212-220]()

### ETF Data Structure

```mermaid
graph TD
    ETFData["ETF Data Dictionary"] --> ETF1["Key: '510050' (fund_id)"]
    ETFData --> ETF2["Key: '159919' (fund_id)"]
    ETFData --> ETF3["Key: '510300' (fund_id)"]
    
    ETF1 --> Properties["ETF Properties Dictionary"]
    
    Properties --> FundId["fund_id: '510050'"]
    Properties --> FundName["fund_nm: '50ETF'"]
    Properties --> Price["price: '2.066'"]
    Properties --> Increase["increase_rt: '0.34%'"]
    Properties --> Volume["volume: '71290.96'"]
    Properties --> IndexName["index_nm: '上证50'"]
    Properties --> PE["pe: '9.038'"]
    Properties --> PB["pb: '1.151'"]
    Properties --> IndexIncrease["index_increase_rt: '0.45%'"]
    Properties --> EstValue["estimate_value: '2.0733'"]
    Properties --> Nav["fund_nav: '2.0730'"]
    Properties --> NavDate["nav_dt: '2016-03-11'"]
    Properties --> DiscountRt["discount_rt: '-0.34%'"]
    Properties --> CreationUnit["creation_unit: '90'"]
    Properties --> Amount["amount: '1315800'"]
    Properties --> UnitTotal["unit_total: '271.84'"]
    Properties --> IndexId["index_id: '000016'"]
    Properties --> LastTime["last_time: '15:00:00'"]
    Properties --> LastEstTime["last_est_time: '23:50:02'"]
```

Sources: [README.md:224-247](), [easyquotation/jsl.py:60-67]()

## Working with QDII Data

QDII (Qualified Domestic Institutional Investor) funds allow Chinese investors to access foreign markets. Analyzing QDII data can help identify international investment opportunities.

### Basic QDII Data Retrieval

To retrieve data for all QDII funds:

```python
qdii_data = quotation.qdii()
```

### Filtering QDII Data by Volume

You can filter QDII data by minimum trading volume:

```python
# Get QDII funds with volume > 1000 (in 10,000 yuan)
high_volume_qdii = quotation.qdii(min_volume=1000)
```

The returned data structure is similar to ETF data, containing details about each QDII fund.

Sources: [easyquotation/jsl.py:152-174]()

## Working with Convertible Bond Data

Convertible bonds (可转债) are fixed-income securities that can be converted into company shares. They offer a combination of bond stability and equity growth potential.

### Basic Convertible Bond Data Retrieval

To get data for all convertible bonds:

```python
cb_data = quotation.cb()
```

### Filtering Convertible Bond Data

Filter by minimum trading volume:

```python
# Get convertible bonds with volume > 1000 (in 10,000 yuan)
active_bonds = quotation.cb(min_volume=1000)
```

Note that comprehensive convertible bond data typically requires authentication using cookies.

Sources: [easyquotation/jsl.py:177-200]()

## Common Use Cases

### ETF Arbitrage Analysis

Identify potential arbitrage opportunities by finding ETFs with significant premiums or discounts:

```python
# Find ETFs with premiums greater than 1.2%
premium_etfs = quotation.etfindex(min_discount="-1.2%")

# Find ETFs with discounts greater than 0.4%
discount_etfs = quotation.etfindex(max_discount="-0.4%")
```

### Market Index Analysis

Compare different index ETFs to analyze market trends:

```python
# Major indices in China
main_indices = ["000001", "000016", "000300", "000905", "399001", "399006"]

# Get ETFs for these indices
for index_id in main_indices:
    index_etfs = quotation.etfindex(index_id=index_id, min_volume=10000)
    # Process index ETF data
```

### Data Processing Workflow

```mermaid
flowchart TD
    Start["Start"] --> Init["Initialize JSL: quotation = easyquotation.use('jsl')"]
    Init --> Auth{"Authentication needed?"}
    
    Auth -->|"Yes"| SetCookie["quotation.set_cookie(cookie)"]
    Auth -->|"No"| DataSelection
    SetCookie --> DataSelection
    
    DataSelection{"Select data type"} -->|"ETF data"| ETFParams["Define filter parameters"]
    DataSelection -->|"QDII data"| QDIIParams["Define filter parameters"]
    DataSelection -->|"CB data"| CBParams["Define filter parameters"]
    
    ETFParams --> FetchETF["quotation.etfindex(params)"]
    QDIIParams --> FetchQDII["quotation.qdii(params)"]
    CBParams --> FetchCB["quotation.cb(params)"]
    
    FetchETF --> ProcessData["Process and analyze data"]
    FetchQDII --> ProcessData
    FetchCB --> ProcessData
    
    ProcessData --> End["End"]
```

Sources: [easyquotation/jsl.py:88-150](), [easyquotation/jsl.py:152-174](), [easyquotation/jsl.py:177-200]()

## Implementation Details

The `Jsl` class makes HTTP requests to JSL's API endpoints and processes the JSON responses. The class uses several helper methods to format and filter the data:

- `formatetfindexjson`: Formats the ETF index data response
- `formatjisilujson`: Formats the QDII and convertible bond data responses
- `percentage2float`: Converts percentage strings to float values for comparison

All the data is returned as Python dictionaries with financial instrument identifiers as keys and their properties as nested dictionaries.

Sources: [easyquotation/jsl.py:60-67](), [easyquotation/jsl.py:70-76](), [easyquotation/jsl.py:79-85]()

---

# Page: Hong Kong and International Data

# Hong Kong and International Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/boc.py](easyquotation/boc.py)
- [easyquotation/daykline.py](easyquotation/daykline.py)

</details>



## Purpose and Scope

This document provides guidance on using easyquotation to retrieve financial data from Hong Kong markets and international sources. Specifically, this page covers:

1. Working with Hong Kong stock day K-line historical data
2. Obtaining currency exchange rates from the Bank of China

For information about mainland China stock data sources, see [Mainland China Sources](#2.2.1). For specialized data sources like JSL, see [Specialized Sources](#2.2.2).

## System Components Overview

easyquotation provides two main components for accessing Hong Kong and international data:

1. **DayKline**: Retrieves historical K-line data for Hong Kong stocks
2. **Boc**: Obtains currency exchange rates from the Bank of China

```mermaid
classDiagram
    BaseQuotation <|-- DayKline
    class BaseQuotation {
        <<abstract>>
        -max_num: int
        -_session: Session
        -stock_list: List
        +stock_api: str* [abstract]
        +format_response_data(rep_data, **kwargs): Dict* [abstract]
    }
    
    class DayKline {
        +max_num: int = 1
        +stock_api: str
        +_gen_stock_prefix(stock_codes, day): List
        +format_response_data(rep_data, **kwargs): Dict
    }
    
    class Boc {
        +url: str
        +get_exchange_rate(currency): Dict
    }
```

Sources: [easyquotation/daykline.py:22-53](), [easyquotation/boc.py:7-18]()

## Hong Kong K-line Data

The `DayKline` class provides access to historical K-line data for Hong Kong stocks through Tencent's financial API.

### Data Retrieval Process

```mermaid
sequenceDiagram
    participant Client
    participant DayKline
    participant TencentAPI["Tencent HK API"]
    
    Client->>DayKline: Initialize with easyquotation.use("daykline")
    Client->>DayKline: real(["00700"], day=350)
    DayKline->>DayKline: _gen_stock_prefix(stock_codes, day)
    DayKline->>TencentAPI: HTTP request to stock_api with params
    TencentAPI-->>DayKline: Raw JSON data response
    DayKline->>DayKline: format_response_data(response)
    DayKline-->>Client: Structured K-line data dictionary
```

Sources: [easyquotation/daykline.py:22-53]()

### Usage Example

```python
import easyquotation

# Initialize the DayKline quotation object
quotation = easyquotation.use('daykline')

# Get 350 days of K-line data for Tencent (00700)
data = quotation.real(['00700'], day=350)

# Access the data
tencent_kline = data['00700']
```

### Data Structure

K-line data is returned as a dictionary with stock codes as keys. Each stock's data is a list of daily records, with each day containing:

| Index | Field     | Description                     |
|-------|-----------|---------------------------------|
| 0     | Date      | Trading date (YYYY-MM-DD)       |
| 1     | Open      | Opening price                   |
| 2     | Close     | Closing price                   |
| 3     | High      | Highest price of the day        |
| 4     | Low       | Lowest price of the day         |
| 5     | Volume    | Trading volume                  |

Example K-line data format:
```
{
  "00700": [
    ["2022-01-03", "466.000", "472.600", "472.800", "463.000", "18338421"],
    ["2022-01-04", "471.800", "486.200", "487.200", "470.000", "32769750"],
    # ... more daily records
  ]
}
```

Sources: [easyquotation/daykline.py:35-52]()

### Implementation Details

The `DayKline` class inherits from `BaseQuotation` and provides Hong Kong stock historical data with the following key aspects:

1. **API Endpoint**: Uses Tencent's Hong Kong stock K-line API
2. **Maximum Stocks**: Processes one stock code at a time (`max_num = 1`)
3. **Stock Code Format**: Prefixes Hong Kong stock codes with "hk" (e.g., "00700" becomes "hk00700")
4. **Historical Range**: Configurable number of days (default: 1500 days)

Sources: [easyquotation/daykline.py:22-34]()

## Currency Exchange Rates

The `Boc` class provides access to currency exchange rates from the Bank of China.

### Data Retrieval Process

```mermaid
flowchart TD
    A["Client"] --> |"Initialize"| B["Boc()"]
    B --> |"get_exchange_rate('usa')"| C["HTTP Request"]
    C --> |"Fetch from BOC website"| D["BOC Website"]
    D --> |"HTML Response"| E["Parse with regex"]
    E --> |"Extract buy/sell rates"| F["Return dictionary"]
    F --> |"{'buy': rate, 'sell': rate}"| A
```

Sources: [easyquotation/boc.py:7-18]()

### Usage Example

```python
from easyquotation.boc import Boc

# Initialize the BOC client
boc = Boc()

# Get USD exchange rate
usd_rate = boc.get_exchange_rate()  # Default is 'usa'
print(f"USD Buy Rate: {usd_rate['buy']}")
print(f"USD Sell Rate: {usd_rate['sell']}")
```

### Data Structure

Exchange rate data is returned as a simple dictionary with buy and sell rates:

```python
{
    "sell": "6.8845",  # Selling rate
    "buy": "6.8545"    # Buying rate
}
```

Sources: [easyquotation/boc.py:12-18]()

### Implementation Details

The `Boc` class is a simple implementation that:

1. Accesses the Bank of China website directly
2. Uses regex to extract exchange rate information from the HTML
3. Currently only supports USD (referred to as "usa" in the code)
4. Returns both buy and sell rates

Sources: [easyquotation/boc.py:7-18]()

## Integration with Other Components

```mermaid
graph TD
    subgraph "easyquotation Library"
        A["api.py: Factory"]
        B["BaseQuotation"]
        
        subgraph "Mainland China Quotes"
            C1["Sina"]
            C2["Tencent"]
        end
        
        subgraph "Specialized Sources"
            D1["JSL"]
        end
        
        subgraph "Hong Kong & International"
            E1["DayKline"]
            E2["HKQuote"]
            E3["Boc"]
        end
        
        A -->|"use('daykline')"| E1
        A -->|"use('boc')"| E3
        B --> C1
        B --> C2
        B --> D1
        B --> E1
        B --> E2
    end
    
    E1 -->|"HTTP Request"| F1["Tencent HK API"]
    E2 -->|"HTTP Request"| F2["HK Quote API"]
    E3 -->|"HTTP Request"| F3["Bank of China Website"]
```

Sources: [easyquotation/daykline.py:22-53](), [easyquotation/boc.py:7-18]()

## Limitations and Considerations

1. **DayKline**:
   - Processes only one stock at a time
   - The API is focused on Hong Kong stocks only
   - Data is sourced from Tencent and may not include all historical corrections

2. **Boc**:
   - Currently only supports USD exchange rates
   - Direct scraping from the Bank of China website may be subject to changes in the website structure
   - No historical data is available, only current rates

## Combining Hong Kong and International Data

With easyquotation, you can combine different data sources to perform analyses across markets:

```python
import easyquotation
from easyquotation.boc import Boc

# Get HK stock historical data
hk_quotation = easyquotation.use('daykline')
tencent_data = hk_quotation.real(['00700'], day=30)

# Get current USD/CNY exchange rate
boc = Boc()
usd_rate = boc.get_exchange_rate()

# Calculate prices in USD for analysis
if '00700' in tencent_data:
    latest_close = float(tencent_data['00700'][-1][2])  # Last day's close price
    usd_close = latest_close / float(usd_rate['buy'])
    print(f"Tencent latest close: HKD {latest_close}, USD {usd_close:.2f}")
```

This demonstrates how to combine Hong Kong stock data with currency exchange rates for cross-market analysis.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [.travis.yml](.travis.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)

</details>



This guide provides information for developers who want to contribute to or extend the easyquotation library. It covers setting up the development environment, version management, testing, and code quality tools. For usage instructions, see [Usage Guide](#4).

## Development Environment Setup

Development environment diagram:
```mermaid
flowchart LR
    CloneRepo["Clone Repository"] --> InstallDev["pipenv install --dev"]
    InstallDev --> ActivateShell["pipenv shell"]
    ActivateShell --> ReadyForDev["Ready for Development"]
```
Sources: [Pipfile:6-22]()

easyquotation uses pipenv for dependency management to create a consistent development environment. Python 3.6 is the target version for the project.

### Setting Up Your Environment

1. Install pipenv if you don't have it already
2. Clone the repository
3. Install development dependencies with `pipenv install --dev`
4. Activate the virtual environment with `pipenv shell`

Key development dependencies include:
- pytest and pytest-cov for testing
- pre-commit for git hooks
- pylint for linting
- mypy for type checking
- isort for import sorting
- black for code formatting
- bumpversion for version management

Sources: [Pipfile:11-22]()

## Development Workflow

Development workflow diagram:
```mermaid
flowchart TD
    CodeChanges["Code Changes"] --> FormatCode["Format Code"]
    CodeChanges --> SortImports["Sort Imports"]
    CodeChanges --> LintCode["Lint Code"]
    CodeChanges --> TypeCheck["Type Check"]
    FormatCode & SortImports & LintCode & TypeCheck --> PreCommit["Pre-commit Hooks"]
    PreCommit --> GitCommit["Git Commit"]
    GitCommit --> GitPush["Git Push"]
    GitPush --> TravisCI["Travis CI"]
    TravisCI --> AutomatedTests["Automated Tests"]
```
Sources: [Pipfile:27-33](), [.travis.yml:9-14]()

### Code Quality Tools

easyquotation employs several code quality tools that can be run via pipenv scripts:

| Tool | Purpose | Command |
|------|---------|---------|
| Black | Code formatting | `pipenv run format path/to/file.py` |
| isort | Import sorting | `pipenv run sort_imports path/to/file.py` |
| pylint | Code linting | `pipenv run lint path/to/file.py` |
| mypy | Type checking | `pipenv run type_check path/to/file.py` |

Note that both `format` and `sort_imports` commands automatically add files to git staging after processing.

Sources: [Pipfile:27-31]()

### Pre-commit Hooks

The pre-commit tool automatically runs code quality checks before each commit. To set it up:

```bash
pipenv run pre-commit install
```

This ensures all code meets quality standards before being committed.

Sources: [Pipfile:13]()

## Version Management

Version management workflow diagram:
```mermaid
flowchart LR
    Development["Development"] --> ReadyToRelease["Ready to Release"]
    ReadyToRelease --> BumpVersion["pipenv run bump patch|minor|major"]
    BumpVersion --> UpdateBumpversion["Update version in .bumpversion.cfg"]
    BumpVersion --> UpdateInit["Update version in __init__.py"]
    BumpVersion --> UpdateSetup["Update version in setup.py"]
    BumpVersion --> CreateTag["Create Git Tag"]
    UpdateBumpversion & UpdateInit & UpdateSetup & CreateTag --> NewVersion["New Version Released"]
```
Sources: [.bumpversion.cfg:1-7](), [Pipfile:33]()

easyquotation uses bumpversion to manage version numbers. The version information is stored in `.bumpversion.cfg` and propagated to other files.

### Bumping the Version

To bump the version:

```bash
pipenv run bump [major|minor|patch]
```

This command:
1. Updates requirements.txt based on Pipfile.lock
2. Commits the requirements.txt changes
3. Updates the version in `.bumpversion.cfg`, `easyquotation/__init__.py`, and `setup.py`
4. Creates a git commit for the version changes
5. Creates a git tag for the new version (format: `{new_version}`)

The current version is 0.7.7 as defined in [.bumpversion.cfg:2]().

Sources: [.bumpversion.cfg:1-7](), [Pipfile:33]()

## Testing

Testing workflow diagram:
```mermaid
flowchart TD
    WriteTests["Write Tests"] --> RunTest["pipenv run test"]
    RunTest --> RunPytest["Run pytest"]
    RunPytest --> CoverageReport["Generate Coverage Report"]
    RunTest --> CI["Continuous Integration"]
    CI --> TravisCI["Travis CI Tests"]
```
Sources: [Pipfile:32](), [.travis.yml:13-14]()

### Running Tests

To run the test suite with coverage reporting:

```bash
pipenv run test
```

This executes pytest with coverage for the easyquotation package.

Sources: [Pipfile:32]()

### Continuous Integration

The project uses Travis CI for continuous integration. The workflow is defined in [.travis.yml:1-14]() and includes:

1. Setting up a Python 3.6 environment
2. Installing pipenv
3. Installing all dependencies via pipenv
4. Running the test suite

Every push to the repository triggers this CI process.

Sources: [.travis.yml:1-14]()

## Extending easyquotation

Extension architecture diagram:
```mermaid
classDiagram
    BaseQuotation <|-- NewDataSource
    
    class BaseQuotation {
        <<abstract>>
        +stock_api str
        +format_response_data(rep_data, kwargs) Dict
        +real(stock_codes, prefix) Dict
        +market_snapshot(prefix) Dict
    }
    
    class NewDataSource {
        +stock_api str
        +format_response_data(rep_data, kwargs) Dict
    }
```

### Adding a New Data Source

To add a new data source to easyquotation:

1. Create a new module in the easyquotation package (e.g., `newdatasource.py`)
2. Implement a class that inherits from `BaseQuotation`
3. Override the required methods:
   - `stock_api` property: Define the API endpoint
   - `format_response_data`: Format the API response into the standard format
4. Register the new source in `easyquotation/api.py`

Example implementation:

```python
from easyquotation.basequotation import BaseQuotation

class NewDataSource(BaseQuotation):
    stock_api = "https://api.example.com/quotes"
    
    def format_response_data(self, rep_data, **kwargs):
        # Transform API response to standard format
        formatted_data = {}
        # Process rep_data...
        return formatted_data
```

After implementation, users can access the new data source using:

```python
quotation = easyquotation.use("newdatasource")
```

## Code Organization

Code organization diagram:
```mermaid
flowchart TD
    PipenvScripts["Pipenv Scripts"] --> DevelopmentTools["Development Tools"]
    DevelopmentTools --> Black["Black Formatter"]
    DevelopmentTools --> Isort["Import Sorter"]
    DevelopmentTools --> Pylint["Code Linter"]
    DevelopmentTools --> Mypy["Type Checker"]
    DevelopmentTools --> PreCommit["Pre-commit Hooks"]
    DevelopmentTools --> Bumpversion["Version Manager"]
    DevelopmentTools --> Pytest["Test Runner"]
    
    TravisCI["Travis CI"] --> CI["Continuous Integration"]
    CI --> TestExecution["Test Execution"]
    CI --> CoverageReport["Coverage Report"]
```
Sources: [Pipfile:11-22](), [Pipfile:27-33]()

### Project Structure

Key files for development:

- `.bumpversion.cfg`: Version configuration
- `Pipfile` and `Pipfile.lock`: Dependency management
- `.travis.yml`: CI configuration

### Development Commands

The project provides convenient pipenv scripts:

```bash
# Format code
pipenv run format path/to/file.py

# Sort imports
pipenv run sort_imports path/to/file.py

# Lint code
pipenv run lint path/to/file.py

# Check types
pipenv run type_check path/to/file.py

# Run tests with coverage
pipenv run test

# Bump version
pipenv run bump [major|minor|patch]
```

Sources: [Pipfile:27-33]()

These tools help maintain code quality and consistency throughout the development process.

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes how to set up and use the development environment for the `easyquotation` library. It covers the tools, dependencies, and workflows used during development. The focus is on using pipenv for package management and leveraging various development tools for ensuring code quality.

For information about version management processes, see [Version Management](#5.2). For details on testing the library, see [Testing](#5.3). For code quality tools configuration, see [Code Quality Tools](#5.4).

## Setting Up the Development Environment

### Prerequisites

Before contributing to the `easyquotation` project, you need to set up the development environment with the following prerequisites:

- Python 3.6 (as specified in Pipfile)
- pipenv (for package and virtual environment management)

### Installation

1. Clone the repository
2. Install pipenv if you don't have it already (`pip install pipenv`)
3. Set up the development environment:

```bash
pipenv install --dev
```

This command will create a virtual environment and install all packages specified in the Pipfile, including development dependencies.

Sources: [Pipfile:6-25](), [requirements.txt:1-2]()

## Development Dependencies

The project uses several tools to maintain code quality and streamline the development process. These are defined in the `[dev-packages]` section of the Pipfile.

### Development Dependencies Overview

| Category | Tools | Purpose |
|----------|-------|---------|
| Testing | pytest, pytest-cov | Running tests and measuring code coverage |
| Code Quality | pre-commit, pylint, pylint-django, mypy | Static code analysis and enforcing coding standards |
| Code Formatting | isort, black | Automated code formatting and import organization |
| Development Tools | ipython, better-exceptions | Enhanced development experience with improved REPL and error messages |
| Version Management | bumpversion | Handling version increments consistently |

Sources: [Pipfile:11-22]()

## Development Workflow

### Available Scripts

The project provides several predefined scripts in the Pipfile to simplify common development tasks:

| Script | Command | Purpose |
|--------|---------|---------|
| `sort_imports` | `pipenv run sort_imports` | Organize imports using isort and stage changes |
| `format` | `pipenv run format` | Format code using black with line length of 79 characters |
| `lint` | `pipenv run lint` | Run pylint to check code quality |
| `type_check` | `pipenv run type_check` | Run mypy for static type checking |
| `test` | `pipenv run test` | Run the test suite with coverage reporting |
| `bump` | `pipenv run bump` | Update requirements.txt, commit changes, and bump the version |

Sources: [Pipfile:27-33]()

### Development Workflow Diagram

```mermaid
flowchart TD
    Start["Start Development"] --> Edit["Edit Code"]
    Edit --> Format["Format Code\n(pipenv run format)"]
    Format --> SortImports["Sort Imports\n(pipenv run sort_imports)"]
    SortImports --> Lint["Lint Code\n(pipenv run lint)"]
    Lint --> TypeCheck["Type Check\n(pipenv run type_check)"]
    TypeCheck --> Test["Run Tests\n(pipenv run test)"]
    
    Test --> |"Pass"| Commit["Commit Changes"]
    Test --> |"Fail"| Edit
    Lint --> |"Issues Found"| Edit
    TypeCheck --> |"Type Errors"| Edit
    
    Commit --> Feature["Feature Complete?"]
    Feature --> |"No"| Edit
    Feature --> |"Yes"| VersionBump["Bump Version\n(pipenv run bump)"]
    VersionBump --> PR["Create Pull Request"]
    
    subgraph "Pre-commit Hooks"
        PreCommit["pre-commit\nchecks"]
        PreCommit --> |"Pass"| CommitSuccess["Commit Accepted"]
        PreCommit --> |"Fail"| FixIssues["Fix Issues"]
        FixIssues --> PreCommit
    end
    
    Commit --> PreCommit
```

Sources: [Pipfile:27-33](), [Pipfile:12-16]()

## Dependency Management

### Package Structure

The project uses pipenv for dependency management. The dependencies are defined in the Pipfile and locked in Pipfile.lock. Additionally, the requirements.txt file is maintained for compatibility with systems that don't use pipenv.

### Main Dependencies

- **Production Dependencies:**
  - requests: HTTP library for making API calls
  - six: Python 2 and 3 compatibility utilities
  - easyutils: Utility library for Chinese finance applications

- **Development Dependencies:**
  - See the table in the Development Dependencies section above

### Dependency Management Diagram

```mermaid
flowchart TD
    Dev["Developer"] --> EditPipfile["Edit Pipfile"]
    EditPipfile --> Install["pipenv install [--dev]"]
    Install --> PipfileLock["Generate Pipfile.lock"]
    PipfileLock --> VenvUpdate["Update Virtual Environment"]
    
    Dev --> RunScript["Run Development Script\n(format, lint, test, etc.)"]
    RunScript --> UseVenv["Use Virtual Environment\nwith Installed Dependencies"]
    
    Dev --> BumpVersion["Bump Version\n(pipenv run bump)"]
    BumpVersion --> UpdateReqs["Update requirements.txt"]
    UpdateReqs --> CommitChanges["Commit Changes"]
    CommitChanges --> IncrementVersion["Increment Version Number"]
    
    subgraph "Dependency Files"
        Pipfile["Pipfile\n(Human-editable dependency specs)"]
        PipfileLock --> Pipfile
        Pipfile --> PipfileLock
        PipfileLock["Pipfile.lock\n(Exact locked versions)"]
        PipfileLock --> RequirementsTxt
        RequirementsTxt["requirements.txt\n(pip compatibility)"]
    end
    
    subgraph "Virtual Environment"
        VenvUpdate --> PythonPackages["Installed Python Packages"]
        UseVenv --> PythonPackages
    end
```

Sources: [Pipfile:1-33](), [Pipfile.lock:1-560](), [requirements.txt:1-2]()

## Python Environment Management

The project specifies Python 3.6 as the required Python version in the Pipfile. Pipenv ensures that the correct Python version is used for the project.

```mermaid
classDiagram
    class PipenvEnvironment {
        +Python Version: 3.6
        +Virtual Environment Location
        +Dependencies from Pipfile.lock
        +Development Scripts
    }
    
    class ProductionDependencies {
        +requests
        +six
        +easyutils
    }
    
    class DevelopmentDependencies {
        +Testing: pytest, pytest-cov
        +Linting: pylint, pylint-django
        +Formatting: black, isort
        +Type Checking: mypy
        +Debugging: ipython, better-exceptions
        +Version Control: bumpversion
        +Git Hooks: pre-commit
    }
    
    PipenvEnvironment --> ProductionDependencies: includes
    PipenvEnvironment --> DevelopmentDependencies: includes when --dev flag used
```

Sources: [Pipfile:24-25](), [Pipfile:6-9](), [Pipfile:11-22]()

## Package Registry Configuration

The project is configured to use Aliyun's PyPI mirror instead of the default PyPI server. This setting can be found in the Pipfile:

```
[[source]]
url = "http://mirrors.aliyun.com/pypi/simple/"
verify_ssl = false
name = "pypi"
```

This configuration speeds up package installations for developers in China, but note that `verify_ssl` is set to `false`, which may have security implications.

Sources: [Pipfile:1-4]()

## Development Scripts Usage

### Code Formatting and Organization

To ensure consistent code style, the project provides scripts for formatting code and organizing imports:

```bash
# Format code with black
pipenv run format [file_or_directory]

# Sort imports with isort
pipenv run sort_imports [file_or_directory]
```

Both commands will automatically stage changes to git after formatting.

### Code Quality Checks

To ensure code quality, use the following commands:

```bash
# Run pylint for code linting
pipenv run lint [file_or_directory]

# Run mypy for type checking
pipenv run type_check [file_or_directory]
```

### Testing

To run the test suite with coverage reporting:

```bash
pipenv run test
```

### Version Management

To update the requirements.txt file and bump the project version:

```bash
# Bump patch version (0.0.x)
pipenv run bump patch

# Bump minor version (0.x.0)
pipenv run bump minor

# Bump major version (x.0.0)
pipenv run bump major
```

This command updates requirements.txt, commits the changes, and then runs bumpversion to increment the version number.

Sources: [Pipfile:27-33]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)

</details>



## Purpose and Scope

This document explains how version management is implemented in the easyquotation library using the bumpversion tool. It covers the configuration setup, automated version updating process, and how developers should manage version numbers when contributing to the project. For information about setting up the development environment, see [Development Environment](#5.1), and for testing procedures, see [Testing](#5.3).

## Version Management System

The easyquotation project uses the `bumpversion` tool to automate version management across the codebase. This tool ensures consistency in version numbers and simplifies the release process by automatically updating version strings in multiple files, creating git commits, and adding version tags.

### Bumpversion Configuration

The configuration for the version management system is defined in the `.bumpversion.cfg` file at the root of the repository:

```mermaid
graph TD
    subgraph "BumpVersion Configuration"
        A[".bumpversion.cfg"] --> B["current_version = 0.7.7"]
        A --> C["commit = True"]
        A --> D["files = easyquotation/__init__.py setup.py"]
        A --> E["tag = True"]
        A --> F["tag_name = {new_version}"]
    end
```

The configuration file specifies:

| Setting | Value | Description |
|---------|-------|-------------|
| current_version | 0.7.7 | The current version of easyquotation |
| commit | True | Automatically commit version changes |
| files | easyquotation/__init__.py setup.py | Files where version strings are updated |
| tag | True | Automatically create a git tag for the new version |
| tag_name | {new_version} | Format for the tag name (the version number) |

Sources: [.bumpversion.cfg:1-7]()

## Version Management Workflow

When developing for easyquotation, the version management workflow typically follows these steps:

```mermaid
sequenceDiagram
    participant D as "Developer"
    participant B as "bumpversion tool"
    participant F as "Files"
    participant G as "Git"
    
    D->>D: Make code changes
    D->>D: Run tests
    D->>B: Run bumpversion command
    B->>B: Calculate new version
    B->>F: Update version in __init__.py
    B->>F: Update version in setup.py
    B->>G: Commit changes
    Note over G: Commit message: "Bump version: 0.7.7 → 0.7.8"
    B->>G: Create version tag
    Note over G: Tag: "0.7.8"
    D->>G: Push commits and tags
```

Sources: [.bumpversion.cfg:1-7]()

## Version Number Format

The easyquotation project follows semantic versioning (SemVer) with a MAJOR.MINOR.PATCH format:

```mermaid
graph LR
    subgraph "Version Number Components"
        A["Version: 0.7.7"] --> B["Major (0)"]
        A --> C["Minor (7)"]
        A --> D["Patch (7)"]
    end
    
    B --> E["Breaking API changes"]
    C --> F["New features (backward compatible)"]
    D --> G["Bug fixes (backward compatible)"]
```

Sources: [.bumpversion.cfg:2]()

## Using Bumpversion

### Installation

To use the version management system, you need to have bumpversion installed:

```
pip install bumpversion
```

### Basic Commands

The bumpversion tool provides several commands to increment different parts of the version number:

1. Increment the patch version (e.g., 0.7.7 → 0.7.8):
   ```
   bumpversion patch
   ```

2. Increment the minor version (e.g., 0.7.7 → 0.8.0):
   ```
   bumpversion minor
   ```

3. Increment the major version (e.g., 0.7.7 → 1.0.0):
   ```
   bumpversion major
   ```

### Automated Actions

When you run a bumpversion command, the following automated actions occur:

```mermaid
graph TD
    A["bumpversion command"] --> B["Read current version from .bumpversion.cfg"]
    B --> C["Calculate new version number"]
    C --> D["Update version in .bumpversion.cfg"]
    C --> E["Update version in easyquotation/__init__.py"]
    C --> F["Update version in setup.py"]
    D --> G["Create git commit"]
    G --> H["Create git tag"]
```

Sources: [.bumpversion.cfg:1-7]()

## Version Update Propagation

When a version is updated, the changes affect multiple files in the codebase:

```mermaid
graph TD
    subgraph "Version Update Flow"
        A[".bumpversion.cfg"] --> |"source of truth"| B["current_version = 0.7.7"]
        C["bumpversion tool"] --> |"reads"| A
        C --> |"updates"| D["easyquotation/__init__.py"]
        C --> |"updates"| E["setup.py"]
        C --> |"commits changes"| F["Git Repository"]
        C --> |"creates tag"| G["Git Tag"]
    end
```

Sources: [.bumpversion.cfg:4]()

## Best Practices for Version Management

When contributing to easyquotation, follow these version management best practices:

1. **Appropriate Version Increments**:
   - Use `patch` for bug fixes and minor changes
   - Use `minor` for new features that maintain backward compatibility
   - Use `major` for breaking changes

2. **Pre-Version Update Checks**:
   - Run all tests before bumping the version
   - Review changes against the appropriate increment type
   - Update documentation if necessary

3. **Post-Version Update Actions**:
   - Push both the commit and tags to the repository:
     ```
     git push && git push --tags
     ```
   - Update release notes or changelog if applicable

## Version Management Considerations

1. **Version History**: The version history provides a clear timeline of changes and helps users understand the evolution of the library.

2. **Release Tracking**: Git tags created by bumpversion make it easy to track releases and access specific versions of the code.

3. **Package Distribution**: The version numbers in `setup.py` ensure that the correct version is displayed in package repositories like PyPI.

## Conclusion

The version management system in easyquotation, based on bumpversion, provides an automated and consistent approach to managing version numbers across the project. By following the workflows and practices outlined in this document, developers can ensure that version management is handled correctly when contributing to the project.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [easyquotation/hkquote.py](easyquotation/hkquote.py)
- [tests/test_easyquotation.py](tests/test_easyquotation.py)

</details>



This page provides documentation on the testing framework and practices used in easyquotation. It covers how to run existing tests, understand test coverage, and write new tests for the library. This guide is primarily intended for developers who want to contribute to or extend the library.

For information on the development environment setup, see [Development Environment](#5.1). For code quality tools information, see [Code Quality Tools](#5.4).

## Test Framework Overview

The easyquotation library uses Python's built-in `unittest` framework for testing. Tests are organized in the `tests/` directory with the primary test file being `test_easyquotation.py`.

```mermaid
flowchart TD
    A["easyquotation Repository"]
    A --> B["tests/"]
    A --> C["easyquotation/"]
    A --> D[".coveragerc"]
    B --> E["test_easyquotation.py"]
    C --> F["basequotation.py"]
    C --> G["sina.py"]
    C --> H["tencent.py"]
    C --> I["hkquote.py"]
    C --> J["daykline.py"]
    C --> K["...other modules"]
    
    E --> L["TestEasyquotation"]
    E --> M["TestHqouteQuotatin"]
    E --> N["TestDayklineQuotatin"]
    
    L -.tests.-> F
    L -.tests.-> G
    L -.tests.-> H
    M -.tests.-> I
    N -.tests.-> J
```

Sources: [tests/test_easyquotation.py:1-89]()

## Test Structure

The tests are organized into three main classes, each focusing on different aspects of the library:

1. **TestEasyquotation**: Tests the core functionality across multiple data sources
2. **TestHqouteQuotatin**: Tests specific to Hong Kong stock quotes
3. **TestDayklineQuotatin**: Tests specific to daily K-line data

```mermaid
classDiagram
    class TestEasyquotation {
        test_stock_code_with_prefix()
        test_all()
    }
    
    class TestHqouteQuotatin {
        MOCK_RESPONSE_DATA
        setUp()
        test_format_response_data()
    }
    
    class TestDayklineQuotatin {
        MOCK_RESPONSE_DATA
        setUp()
        test_format_response_data()
    }
```

Sources: [tests/test_easyquotation.py:7-87]()

## Available Test Cases

### Main Functionality Tests

The `TestEasyquotation` class contains tests that verify the core functionality of the library across multiple data sources:

| Test Method | Purpose | Description |
|-------------|---------|-------------|
| `test_stock_code_with_prefix` | Verify stock code format with prefix | Tests that stock codes have proper prefixes (sh/sz) when requested with `prefix=True` |
| `test_all` | Verify basic market snapshot functionality | Tests retrieval of market data without prefixes |

Sources: [tests/test_easyquotation.py:7-23]()

### Data Source Specific Tests

#### Hong Kong Quote Tests

The `TestHqouteQuotatin` class tests the `HKQuote` data source's ability to parse response data correctly:

| Test Method | Purpose | Description |
|-------------|---------|-------------|
| `test_format_response_data` | Verify response parsing | Tests that the `format_response_data` method correctly parses the raw API response into structured data |

This test uses a mock response string to simulate the API response and verifies that it's correctly parsed into the expected dictionary structure.

Sources: [tests/test_easyquotation.py:25-59]()

#### Day K-line Tests

The `TestDayklineQuotatin` class tests the `DayKline` data source's ability to parse response data correctly:

| Test Method | Purpose | Description |
|-------------|---------|-------------|
| `test_format_response_data` | Verify response parsing | Tests that the `format_response_data` method correctly parses the raw API response into structured K-line data |

Like the Hong Kong quote test, this test also uses a mock response to verify parsing logic.

Sources: [tests/test_easyquotation.py:62-85]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant Developer
    participant unittest as "unittest Framework"
    participant TestCase as "Test Case"
    participant EasyQuotation as "easyquotation Library"
    
    Developer->>unittest: python -m unittest tests/test_easyquotation.py
    unittest->>TestCase: load tests
    unittest->>TestCase: run tests
    
    TestCase->>EasyQuotation: q = easyquotation.use("sina")
    EasyQuotation-->>TestCase: return quotation object
    TestCase->>EasyQuotation: data = q.market_snapshot()
    EasyQuotation-->>TestCase: return market data
    TestCase->>TestCase: assertions
    
    alt Mock-based Tests
        TestCase->>TestCase: setUp() with MOCK_RESPONSE_DATA
        TestCase->>EasyQuotation: format_response_data(mock_data)
        EasyQuotation-->>TestCase: return parsed data
        TestCase->>TestCase: assertions
    end
    
    TestCase-->>unittest: test results
    unittest-->>Developer: test summary
```

Sources: [tests/test_easyquotation.py:7-87]()

## Running Tests

To run all tests for the easyquotation library, use the following command from the repository root:

```bash
python -m unittest discover tests
```

To run a specific test file:

```bash
python -m unittest tests/test_easyquotation.py
```

To run a specific test case or method:

```bash
# Run all tests in TestEasyquotation
python -m unittest tests.test_easyquotation.TestEasyquotation

# Run a specific test method
python -m unittest tests.test_easyquotation.TestEasyquotation.test_all
```

Sources: [tests/test_easyquotation.py:88-89]()

## Code Coverage

The repository uses the `coverage` tool to measure test coverage. The configuration is defined in `.coveragerc`:

```ini
[run]
branch = True
include = easyquotation/*
omit = tests/*

[report]
fail_under = -1 
```

The configuration specifies:
- Branch coverage is enabled
- Only files in the `easyquotation/` directory are included in coverage analysis
- Test files are excluded from coverage analysis
- No minimum coverage percentage is enforced (`fail_under = -1`)

To run tests with coverage:

```bash
coverage run -m unittest discover tests
coverage report -m
```

Sources: [.coveragerc:1-8]()

## Test Implementation Details

### Test Data Strategies

The test suite uses two primary strategies for test data:

1. **Live API Testing**: Tests like `test_stock_code_with_prefix` and `test_all` use actual API calls to Sina and Tencent data sources to verify functionality.

2. **Mock Data Testing**: Tests for specific data source parsing functionality use predefined mock response data to avoid external dependencies and ensure consistent test results.

```mermaid
graph TD
    A["Test Strategies"]
    
    A --> B["Live API Testing"]
    A --> C["Mock Data Testing"]
    
    B --> D["Advantages:<br/>- Tests real API behavior<br/>- Validates end-to-end flow"]
    B --> E["Disadvantages:<br/>- Depends on external services<br/>- May be unstable<br/>- Slower execution"]
    
    C --> F["Advantages:<br/>- Fast and reliable<br/>- No external dependencies<br/>- Consistent results"]
    C --> G["Disadvantages:<br/>- May not catch API changes<br/>- Limited coverage of network code"]
```

Sources: [tests/test_easyquotation.py:7-23](), [tests/test_easyquotation.py:25-85]()

### Assertion Patterns

The test suite uses various assertion methods from the `unittest` framework:

| Assertion Method | Purpose | Example |
|------------------|---------|---------|
| `assertRegex` | Verify string matches a pattern | `self.assertRegex(k, r"(sh|sz)\d{6}")` |
| `assertDictEqual` | Verify dictionaries are equal | `self.assertDictEqual(result, excepted)` |

Sources: [tests/test_easyquotation.py:14](), [tests/test_easyquotation.py:58](), [tests/test_easyquotation.py:85]()

## Writing New Tests

When contributing to easyquotation, follow these guidelines for writing tests:

### Test Structure for New Data Sources

If you're adding a new data source, create a test class following the pattern of existing tests:

```python
class TestNewSourceQuotation(unittest.TestCase):
    MOCK_RESPONSE_DATA = "..."  # Sample response from the API
    
    def setUp(self):
        self._obj = easyquotation.use("new_source")
    
    def test_format_response_data(self):
        expected = {
            # Expected parsed result
        }
        result = self._obj.format_response_data(self.MOCK_RESPONSE_DATA)
        self.assertDictEqual(result, expected)
```

### Testing Best Practices

1. **Test Core Functionality**: Always test the basic functionality of retrieving and parsing data for any new data source.

2. **Use Mock Data**: Use mock response data to test parsing logic without relying on external APIs.

3. **Verify Structure**: Ensure the returned data structure matches the expected format for the data source.

4. **Test Edge Cases**: Include tests for edge cases like empty responses or error conditions.

5. **Keep Tests Independent**: Each test should be independent and not rely on the state from other tests.

## Continuous Integration Recommendations

While not currently implemented in the repository, adding continuous integration (CI) is recommended to automatically run tests on each commit. A basic CI configuration could:

1. Run all tests with Python unittest
2. Generate and report code coverage
3. Run linting and other code quality checks

This would ensure that tests are consistently run and that test coverage is maintained as the codebase evolves.

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [mypy.ini](mypy.ini)

</details>



This page documents the code quality tools used in the easyquotation project to maintain consistent code style and quality. It covers the configuration and usage of Pylint, Mypy, and assumes the use of pre-commit hooks, which are common in Python projects.

For information about the testing framework, see [Testing](#5.3). For information about the development environment setup, see [Development Environment](#5.1).

## Overview of Code Quality Tools

The easyquotation project employs several code quality tools to maintain code standards and catch potential issues early in the development cycle.

```mermaid
flowchart LR
    A["Developer"] --> B["Pre-commit hooks"]
    B --> C["Pylint"]
    B --> D["Mypy"]
    C --> E["Code quality report"]
    D --> E
    E --> F["Fixed code"]
    F --> A
```

**Code Quality Tools Workflow**

Sources: [.pylintrc](), [mypy.ini]()

### Key Tools in the easyquotation Project

| Tool | Purpose | Configuration File |
|------|---------|-------------------|
| Pylint | Static code analysis to enforce style guide and catch errors | `.pylintrc` |
| Mypy | Static type checking | `mypy.ini` |
| Pre-commit | Automate checks before code is committed | (assumed) |

Sources: [.pylintrc](), [mypy.ini]()

## Pylint Configuration

Pylint is a static code analysis tool that checks for errors and enforces a coding standard. The easyquotation project uses a custom Pylint configuration to align with project-specific coding standards.

```mermaid
flowchart TD
    A["Pylint"] --> B[".pylintrc configuration"]
    B --> C["Disabled checks"]
    B --> D["Naming conventions"]
    B --> E["Code metrics limits"]
    
    C --> C1["too-many-arguments"]
    C --> C2["missing-docstring"]
    C --> C3["too-many-instance-attributes"]
    C --> C4["and others..."]
    
    D --> D1["snake_case for functions/methods"]
    D --> D2["PascalCase for classes"]
    
    E --> E1["max-line-length: 79"]
    E --> E2["max-args: 5"]
    E --> E3["max-attributes: 7"]
```

**Pylint Configuration Structure**

Sources: [.pylintrc:1-567]()

### Key Pylint Configuration Settings

The project's Pylint configuration disables several checks that the project maintainers have determined to be unnecessary or too restrictive:

1. **Disabled checks** include:
   - `too-many-arguments`
   - `too-many-instance-attributes`
   - `missing-docstring`
   - `bad-continuation`
   - And many others listed in [.pylintrc:63-146]()

2. **Naming conventions**:
   - Functions and methods: `snake_case` [.pylintrc:242]()
   - Classes: `PascalCase` [.pylintrc:224]()
   - Variables: `snake_case` [.pylintrc:299]()

3. **Code metrics limits**:
   - Maximum line length: 79 characters [.pylintrc:322]()
   - Maximum arguments for a function: 5 [.pylintrc:496]()
   - Maximum attributes for a class: 7 [.pylintrc:499]()
   - Maximum statements in a function: 50 [.pylintrc:520]()

Sources: [.pylintrc:1-567]()

### Running Pylint

To run Pylint on the easyquotation project, you would typically use:

```
pylint easyquotation
```

This will check all Python files in the easyquotation package against the rules defined in `.pylintrc`.

Sources: [.pylintrc]()

## Mypy Configuration

Mypy is a static type checker for Python that helps catch certain classes of bugs before runtime. The easyquotation project uses a simple mypy configuration.

```mermaid
flowchart LR
    A["Mypy"] --> B["mypy.ini configuration"]
    B --> C["ignore_missing_imports = True"]
    C --> D["Doesn't report errors for missing type hints in imports"]
```

**Mypy Configuration**

Sources: [mypy.ini:1-2]()

### Mypy Settings

The mypy configuration is minimal:

- `ignore_missing_imports = True` - This setting tells mypy not to complain about imported modules that don't have type annotations.

This suggests the project prioritizes practical usability over strict type checking, especially when dealing with third-party libraries that may not provide type hints.

Sources: [mypy.ini:1-2]()

### Running Mypy

To run mypy on the easyquotation project, you would typically use:

```
mypy easyquotation
```

This will perform type checking on all Python files in the easyquotation package according to the rules in `mypy.ini`.

Sources: [mypy.ini]()

## Assumed Pre-commit Integration

While not explicitly shown in the provided files, it's common for Python projects to use pre-commit hooks to automatically run code quality checks before commits are made. This ensures that code quality issues are caught early.

```mermaid
flowchart TD
    A["git commit"] --> B["pre-commit hooks"]
    B --> C["Pylint"]
    B --> D["Mypy"]
    B --> E["Other checks..."]
    
    C --> F{Passes?}
    D --> F
    E --> F
    
    F -->|Yes| G["Commit proceeds"]
    F -->|No| H["Commit blocked"]
    H --> I["Fix issues"]
    I --> A
```

**Typical Pre-commit Workflow**

A typical pre-commit configuration would run pylint and mypy on changed files before allowing the commit to proceed. If any issues are found, the commit is blocked until they are fixed.

## Integration with Development Workflow

Code quality tools are most effective when integrated into the development workflow. Here's how they typically fit into the easyquotation development process:

1. **Local development**:
   - Developers run quality checks locally before pushing changes
   - IDE integration can provide real-time feedback

2. **Pre-commit hooks**:
   - Automatically run checks before commits
   - Prevent committing code with quality issues

3. **Continuous Integration**:
   - Quality checks run on every pull request
   - Reports generated for code review

```mermaid
flowchart LR
    A["Local Development"] --> B["Pre-commit Hooks"]
    B --> C["Code Repository"]
    C --> D["Continuous Integration"]
    D --> E["Code Review"]
    E --> F{Approved?}
    F -->|Yes| G["Merge"]
    F -->|No| A
```

**Code Quality in Development Workflow**

## Best Practices for Using Code Quality Tools

When working with the easyquotation project, follow these best practices:

1. **Run checks locally before committing**:
   ```
   pylint easyquotation
   mypy easyquotation
   ```

2. **Understand the configuration**:
   - Review `.pylintrc` to understand project-specific standards
   - Pay attention to disabled checks to avoid introducing issues

3. **Use IDE integration**:
   - Configure your IDE to use the project's pylint and mypy settings
   - Get real-time feedback as you code

4. **Don't bypass checks**:
   - Avoid using `# pylint: disable=` comments unnecessarily
   - If you need to disable a check, add a comment explaining why

5. **Address issues promptly**:
   - Fix quality issues as they are identified
   - Don't let technical debt accumulate

Sources: [.pylintrc](), [mypy.ini]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/__init__.py](easyquotation/__init__.py)
- [easyquotation/api.py](easyquotation/api.py)
- [easyquotation/basequotation.py](easyquotation/basequotation.py)

</details>



This document provides a comprehensive reference for the easyquotation API, covering the core components that enable retrieving stock market data from various sources. It details the factory function, base class, and common interfaces that all data source implementations share. For specific information about individual data sources, please refer to [Data Sources](#2.2) and its subpages.

## Core API Components

The easyquotation API consists of three main components:

1. **Factory Function**: Creates instances of specific quotation sources
2. **BaseQuotation Class**: Abstract base class defining the common interface
3. **Helper Functions**: Utility functions for working with stock codes

```mermaid
classDiagram
    class use {
        +function(source: str): BaseQuotation
    }
    
    class BaseQuotation {
        <<abstract>>
        +stock_api: str
        +max_num: int
        +market_snapshot(prefix): dict
        +real(stock_codes, prefix): dict
        +format_response_data(): dict
    }
    
    class Sina {
        +stock_api: str
        +format_response_data(): dict
    }
    
    class Tencent {
        +stock_api: str
        +format_response_data(): dict
    }
    
    class JSL {
        +etfindex()
        +qdii()
        +cb()
    }
    
    class HKQuote {
        +stock_api: str
        +format_response_data(): dict
    }
    
    class DayKline {
        +stock_api: str
        +format_response_data(): dict
    }
    
    class Boc {
        +get_exchange_rate(): dict
    }
    
    class Helpers {
        +get_stock_codes(): dict
        +update_stock_codes(): None
    }
    
    use --> BaseQuotation: creates
    BaseQuotation <|-- Sina: inherits
    BaseQuotation <|-- Tencent: inherits
    BaseQuotation <|-- JSL: inherits
    BaseQuotation <|-- HKQuote: inherits
    BaseQuotation <|-- DayKline: inherits
    BaseQuotation <|-- Boc: inherits
    BaseQuotation --> Helpers: uses
```

Sources: [easyquotation/api.py:1-20](), [easyquotation/basequotation.py:1-122](), [easyquotation/__init__.py:1-7]()

## Factory Function

The `use()` function is the primary entry point for creating quotation source instances.

```mermaid
flowchart LR
    A["use(source)"] --> B{Source Type}
    B -->|"sina"| C[Sina]
    B -->|"qq" or "tencent"| D[Tencent]
    B -->|"jsl"| E[Jsl]
    B -->|"boc"| F[Boc]
    B -->|"daykline"| G[DayKline]
    B -->|"hkquote"| H[HKQuote]
    B -->|unsupported| I[NotImplementedError]
```

### API: `easyquotation.use(source)`

Creates and returns an instance of the specified quotation source.

**Parameters:**
- `source` (str): Identifier of the quotation source to use. Valid values include:
  - `"sina"`: Sina Finance
  - `"qq"` or `"tencent"`: Tencent Finance
  - `"jsl"`: 集思录 (JSL)
  - `"boc"`: Bank of China
  - `"daykline"`: Daily K-line data
  - `"hkquote"`: Hong Kong stock quotes

**Returns:**
- An instance of the corresponding quotation class

**Raises:**
- `NotImplementedError`: If an unsupported source is specified

**Example:**
```python
import easyquotation

# Get a Sina Finance quotation instance
quotation = easyquotation.use('sina')
```

Sources: [easyquotation/api.py:7-20]()

## BaseQuotation Class

`BaseQuotation` is an abstract base class that defines the common interface for all quotation sources. It provides methods for fetching and formatting stock market data.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `stock_api` | str | Abstract property that must be implemented by subclasses to provide the API endpoint URL |
| `all` | dict | *Deprecated*. Use `market_snapshot()` instead. Returns data for all stocks |
| `all_market` | dict | Returns quotation data for all stocks with market prefix |

### Methods

#### Constructor

```python
def __init__(self)
```

Initializes the quotation object by creating an HTTP session and loading stock codes.

#### Stock List Generation

```python
def gen_stock_list(self, stock_codes)
```

Generates a list of comma-separated stock codes, respecting the `max_num` limit for batch requests.

**Parameters:**
- `stock_codes` (list): List of stock codes to include

**Returns:**
- List of comma-separated stock code strings suitable for API requests

#### Stock Code Management

```python
def _gen_stock_prefix(self, stock_codes)
```

Adds market prefixes (sh/sz/bj) to stock codes.

```python
@staticmethod
def load_stock_codes()
```

Loads stock codes from the configuration file.

#### Data Retrieval

```python
def real(self, stock_codes, prefix=False)
```

Returns real-time quotation for specified stock codes.

**Parameters:**
- `stock_codes` (str or list): Stock code(s) to query (e.g., '000001', 'sh000001', or ['000001', '000002'])
- `prefix` (bool): Whether to include market prefixes (sh/sz/bj) in the output keys

**Returns:**
- Dictionary with stock codes as keys and quotation data as values

```python
def market_snapshot(self, prefix=False)
```

Returns quotation data for all stocks in the market.

**Parameters:**
- `prefix` (bool): Whether to include market prefixes in the output keys

**Returns:**
- Dictionary with stock codes as keys and quotation data as values

```python
def get_stock_data(self, stock_list, **kwargs)
```

Fetches and formats stock data for the given stock list.

**Parameters:**
- `stock_list` (list): List of comma-separated stock code strings
- `**kwargs`: Additional parameters passed to `format_response_data`

```python
def _fetch_stock_data(self, stock_list)
```

Fetches raw stock data using parallel HTTP requests.

```python
def get_stocks_by_range(self, params)
```

Makes an HTTP request to the stock API for a range of stocks.

```python
def format_response_data(self, rep_data, **kwargs)
```

Abstract method that must be implemented by subclasses to parse and format the API response.

Sources: [easyquotation/basequotation.py:12-122]()

## Typical Data Flow

The following diagram illustrates the typical flow of method calls when retrieving stock data:

```mermaid
sequenceDiagram
    participant Client
    participant QuotationObj as BaseQuotation Instance
    
    Client->>QuotationObj: real(['000001', '600001'])
    QuotationObj->>QuotationObj: gen_stock_list(stock_codes)
    QuotationObj->>QuotationObj: _gen_stock_prefix(stock_codes)
    QuotationObj->>QuotationObj: get_stock_data(stock_list, prefix=False)
    QuotationObj->>QuotationObj: _fetch_stock_data(stock_list)
    
    activate QuotationObj
    loop For each batch in stock_list
        QuotationObj->>QuotationObj: get_stocks_by_range(batch)
        QuotationObj-->>+External API: HTTP Request
        External API-->>-QuotationObj: Raw Response Data
    end
    deactivate QuotationObj
    
    QuotationObj->>QuotationObj: format_response_data(responses, prefix=False)
    QuotationObj-->>Client: Formatted Market Data Dictionary
```

Sources: [easyquotation/basequotation.py:70-82](), [easyquotation/basequotation.py:106-121]()

## Response Data Structure

The data returned by `real()` and `market_snapshot()` methods has the following structure:

```mermaid
graph TD
    Root[Response Dictionary] --> StockA["stock_code → Detail Object"]
    Root --> StockB["stock_code → Detail Object"]
    Root --> StockC["stock_code → Detail Object"]
    
    StockA --> A1["name: Company Name"]
    StockA --> A2["open: Opening Price"]
    StockA --> A3["close: Previous Close"]
    StockA --> A4["now: Current Price"]
    StockA --> A5["high: Daily High"]
    StockA --> A6["low: Daily Low"]
    StockA --> A7["buy: Bid Price"]
    StockA --> A8["sell: Ask Price"]
    StockA --> A9["volume: Trading Volume"]
    StockA --> A10["turnover: Turnover Value"]
    StockA --> A11["bid_ask: Bid/Ask Price Levels"]
    StockA --> A12["date: Trading Date"]
    StockA --> A13["time: Last Update Time"]
```

The exact fields available in each stock detail object may vary depending on the data source, but most sources include at least the basic fields shown above.

Example response format:
```python
{
    "sh000001": {
        "name": "上证指数",
        "open": 3050.47,
        "close": 3056.30,
        "now": 3061.50,
        "high": 3065.21,
        "low": 3050.09,
        "buy": 0.0,
        "sell": 0.0,
        "volume": 84203196.0,
        "turnover": 9251159552.0,
        "bid1_volume": 0,
        "bid1": 0.0,
        "bid2_volume": 0,
        "bid2": 0.0,
        # ... additional bid/ask levels
        "date": "2023-08-01",
        "time": "15:01:03"
    },
    # ... additional stocks
}
```

Sources: [easyquotation/basequotation.py:70-82]()

## Available Data Source Implementations

The following data source classes are implemented in easyquotation:

| Source ID | Class | Description | Specific Features |
|-----------|-------|-------------|-------------------|
| `"sina"` | `Sina` | Sina Finance | Supports up to 800 stocks per request |
| `"qq"`, `"tencent"` | `Tencent` | Tencent Finance | Supports up to 60 stocks per request |
| `"jsl"` | `Jsl` | 集思录 (JSL) | ETF index, QDII, convertible bonds |
| `"boc"` | `Boc` | Bank of China | Exchange rates |
| `"daykline"` | `DayKline` | Daily K-line data | Historical daily K-line data |
| `"hkquote"` | `HKQuote` | Hong Kong Stock Exchange | Hong Kong stock quotes |

For detailed information about specific data source implementations, refer to the [Mainland China Sources](#2.2.1) and [Specialized Sources](#2.2.2) documentation.

Sources: [easyquotation/api.py:7-20]()

## Helper Functions

easyquotation provides two helper functions for managing stock codes:

### `get_stock_codes()`

Retrieves the dictionary of stock codes from the configuration file.

**Returns:**
- Dictionary with stock codes as keys and stock names as values

### `update_stock_codes()`

Updates the stock code configuration file with the latest codes from data sources.

**Returns:**
- None

Sources: [easyquotation/__init__.py:3-3]()

## Common Usage Patterns

### Getting Market Snapshot

```python
import easyquotation

# Create a quotation object using Sina as data source
quotation = easyquotation.use('sina')

# Get market snapshot without market prefixes
data = quotation.market_snapshot()

# Get market snapshot with market prefixes (sh/sz/bj)
data_with_prefix = quotation.market_snapshot(prefix=True)
```

### Getting Specific Stocks

```python
import easyquotation

quotation = easyquotation.use('sina')

# Get a single stock
data = quotation.real('000001')

# Get multiple stocks
data = quotation.real(['000001', '600001', '300001'])

# Get stocks with market prefixes in the response
data = quotation.real(['000001', '600001'], prefix=True)
```

For more detailed usage examples, refer to the [Usage Guide](#4) documentation.

Sources: [easyquotation/basequotation.py:70-82](), [easyquotation/basequotation.py:84-89]()

---

# Page: BaseQuotation API

# BaseQuotation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/basequotation.py](easyquotation/basequotation.py)

</details>



## Purpose and Scope

This document provides detailed information about the `BaseQuotation` class, which serves as the abstract base class for all stock quotation services in the easyquotation library. The `BaseQuotation` class defines a common interface and shared functionality for retrieving stock market data from various sources.

For specific implementations of this abstract class, see [Data Source APIs](#6.2).

## Class Overview

`BaseQuotation` is an abstract base class that handles common tasks such as:
- HTTP session management
- Loading and formatting stock codes
- Dispatching concurrent HTTP requests
- Processing API responses

The class requires subclasses to implement specific API endpoints and data formatting methods while providing a consistent interface for clients.

```mermaid
classDiagram
    class BaseQuotation {
        <<abstract>>
        +max_num: int = 800
        -_session: Session
        -stock_list: List
        +stock_api: str* [abstract]
        +__init__()
        +gen_stock_list(stock_codes): List
        +_gen_stock_prefix(stock_codes): List
        +load_stock_codes(): List
        +market_snapshot(prefix): Dict
        +real(stock_codes, prefix): Dict
        +get_stock_data(stock_list, **kwargs): Dict
        +_fetch_stock_data(stock_list): List
        +format_response_data(rep_data, **kwargs): Dict* [abstract]
    }
```

Sources: [easyquotation/basequotation.py:12-121]()

## Core Properties and Methods

### Class Attributes

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_num` | int  | 800     | Maximum number of stocks per API request |

Sources: [easyquotation/basequotation.py:15]()

### Abstract Properties

| Property    | Return Type | Description |
|-------------|-------------|-------------|
| `stock_api` | str         | API endpoint URL for retrieving stock data |

The `stock_api` property must be implemented by all subclasses and should return the URL string for the data source's API endpoint.

Sources: [easyquotation/basequotation.py:17-23]()

### Constructor

```python
def __init__(self):
    self._session = requests.session()
    stock_codes = self.load_stock_codes()
    self.stock_list = self.gen_stock_list(stock_codes)
```

The constructor:
1. Initializes an HTTP session
2. Loads all stock codes
3. Generates formatted stock lists for API requests

Sources: [easyquotation/basequotation.py:25-28]()

### Primary Public Methods

#### market_snapshot

```python
def market_snapshot(self, prefix=False):
    """return all market quotation snapshot
    :param prefix: if prefix is True, return quotation dict's stock_code
         key start with sh/sz market flag
    """
    return self.get_stock_data(self.stock_list, prefix=prefix)
```

This method retrieves a snapshot of the entire market. If `prefix` is set to `True`, stock codes in the result will include market identifiers (e.g., "sh000001" instead of "000001").

Sources: [easyquotation/basequotation.py:84-89]()

#### real

```python
def real(self, stock_codes, prefix=False):
    """返回指定股票的实时行情
    :param stock_codes: 股票代码或股票代码列表，
            示例：'000001' / 'sh000001' / ['000001', '000002'] 
    :param prefix: 如果prefix为True，返回的行情字典键以sh/sz/bj市场标识开头
                如果prefix为False，返回的行情将无法区分指数和股票代码，例如 sh000001 上证指数和 sz000001 平安银行
    :return: 行情字典，键为股票代码，值为实时行情。
    """
    if not isinstance(stock_codes, list):
        stock_codes = [stock_codes]

    stock_list = self.gen_stock_list(stock_codes)
    return self.get_stock_data(stock_list, prefix=prefix)
```

This method retrieves real-time quotations for specific stocks. It accepts either a single stock code or a list of stock codes. If `prefix` is `True`, the returned dictionary will have keys with market identifiers.

Sources: [easyquotation/basequotation.py:70-82]()

## Request Handling

The following diagram illustrates how `BaseQuotation` handles stock data requests:

```mermaid
flowchart TD
    A["Client calls real() or market_snapshot()"] --> B["get_stock_data()"]
    B --> C["_fetch_stock_data()"]
    C --> D["Creates ThreadPool"]
    D --> E["Parallel calls to get_stocks_by_range()"]
    E --> F["HTTP Request to stock_api"]
    F --> G["Collect responses"]
    G --> H["format_response_data() (implemented by subclass)"]
    H --> I["Return formatted dictionary"]
```

Sources: [easyquotation/basequotation.py:106-121]()

### Stock List Generation

```mermaid
flowchart LR
    A["load_stock_codes()"] --> B["Load from stock_codes.conf"]
    C["gen_stock_list()"] --> D["_gen_stock_prefix()"]
    D --> E["Append market prefix (sh/sz/bj)"]
    E --> F["Split into chunks of max_num stocks"]
    F --> G["Join with commas for API request"]
```

Sources: [easyquotation/basequotation.py:30-53]()

## Helper Methods

### gen_stock_list

```python
def gen_stock_list(self, stock_codes):
    stock_with_exchange_list = self._gen_stock_prefix(stock_codes)

    if self.max_num > len(stock_with_exchange_list):
        request_list = ",".join(stock_with_exchange_list)
        return [request_list]

    stock_list = []
    for i in range(0, len(stock_codes), self.max_num):
        request_list = ",".join(
            stock_with_exchange_list[i : i + self.max_num]
        )
        stock_list.append(request_list)
    return stock_list
```

This method:
1. Adds market prefixes to stock codes (e.g., "sh" for Shanghai, "sz" for Shenzhen)
2. Splits the list into chunks of `max_num` stocks
3. Joins each chunk with commas for API requests

Sources: [easyquotation/basequotation.py:30-43]()

### _gen_stock_prefix

```python
def _gen_stock_prefix(self, stock_codes):
    return [
        helpers.get_stock_type(code) + code[-6:] for code in stock_codes
    ]
```

This method generates the market prefix for each stock code by using the `helpers.get_stock_type()` function to determine the appropriate prefix.

Sources: [easyquotation/basequotation.py:45-48]()

### load_stock_codes

```python
@staticmethod
def load_stock_codes():
    with open(helpers.STOCK_CODE_PATH) as f:
        return json.load(f)["stock"]
```

This method loads the stock codes from the configuration file specified by `helpers.STOCK_CODE_PATH`.

Sources: [easyquotation/basequotation.py:50-53]()

### get_stock_data

```python
def get_stock_data(self, stock_list, **kwargs):
    """获取并格式化股票信息"""
    res = self._fetch_stock_data(stock_list)
    return self.format_response_data(res, **kwargs)
```

This method:
1. Fetches raw stock data using the `_fetch_stock_data` method
2. Formats the response using the subclass's implementation of `format_response_data`

Sources: [easyquotation/basequotation.py:106-109]()

### _fetch_stock_data

```python
def _fetch_stock_data(self, stock_list):
    """获取股票信息"""
    pool = multiprocessing.pool.ThreadPool(len(stock_list))
    try:
        res = pool.map(self.get_stocks_by_range, stock_list)
    finally:
        pool.close()
    return [d for d in res if d is not None]
```

This method creates a thread pool to parallelize API requests for stock data, significantly improving performance when fetching data for many stocks.

Sources: [easyquotation/basequotation.py:111-118]()

### get_stocks_by_range

```python
def get_stocks_by_range(self, params):
    headers = self._get_headers()
    r = self._session.get(self.stock_api + params, headers=headers)
    return r.text
```

This method makes an HTTP request to the API with the given parameters and returns the text response.

Sources: [easyquotation/basequotation.py:91-94]()

## Abstract Methods

### format_response_data

```python
def format_response_data(self, rep_data, **kwargs):
    pass
```

This abstract method must be implemented by subclasses to parse and format the raw API response into a standardized dictionary format. The implementation will vary depending on the data source and its API response structure.

Sources: [easyquotation/basequotation.py:120-121]()

## Data Flow and Implementation Pattern

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Factory as "api.use() Factory"
    participant Quotation as "Concrete Quotation Class"
    participant Base as "BaseQuotation"
    participant API as "External API"
    
    Client->>Factory: use('sina')
    Factory->>Quotation: create instance
    Quotation->>Base: inherit and extend
    Client->>Quotation: real(['000001', '600000'])
    Quotation->>Base: gen_stock_list()
    Base->>Base: _gen_stock_prefix()
    Base->>Base: get_stock_data()
    Base->>Base: _fetch_stock_data()
    Base->>API: HTTP requests (parallel)
    API-->>Base: Raw data responses
    Base->>Quotation: format_response_data()
    Quotation-->>Client: Formatted stock data dictionary
```

Sources: [easyquotation/basequotation.py:12-121]()

## Extending BaseQuotation

To implement a new stock data source, create a subclass of `BaseQuotation` that:

1. Implements the `stock_api` property to return the API endpoint URL
2. Implements the `format_response_data` method to parse and format the API response
3. Optionally overrides the `max_num` attribute if the API has limitations on the number of stocks per request

Example implementation pattern:

```python
class NewDataSource(BaseQuotation):
    max_num = 100  # Adjust if needed
    
    @property
    def stock_api(self) -> str:
        return "https://api.example.com/quotes?"
    
    def format_response_data(self, rep_data, **kwargs):
        # Parse rep_data and convert to standardized format
        # Return a dictionary with stock codes as keys
        result = {}
        # ... parsing logic ...
        return result
```

Sources: [easyquotation/basequotation.py:12-121]()

## Return Data Structure

The `real()` and `market_snapshot()` methods return data in the following structure:

```
{
    "stock_code": {
        "name": "Stock Name",
        "open": 10.0,
        "close": 10.2,
        "now": 10.3,
        "high": 10.5,
        "low": 9.9,
        "buy": 10.29,
        "sell": 10.31,
        "turnover": 1234567,
        "volume": 1234.56,
        "bid1": 10.29,
        "bid1_volume": 1000,
        # ... more bid/ask levels ...
        "date": "2023-04-01",
        "time": "14:30:00"
    },
    # ... more stocks ...
}
```

The exact fields may vary depending on the data source implementation.

Sources: [easyquotation/basequotation.py:106-109]()

## Deprecated Methods

The following methods are deprecated and should not be used in new code:

| Deprecated Method | Replacement |
|-------------------|-------------|
| `all`             | `market_snapshot()` |
| `stocks()`        | `real()` |

Sources: [easyquotation/basequotation.py:55-68]()

## Thread Safety

`BaseQuotation` instances are not guaranteed to be thread-safe. Each thread should use its own instance to avoid conflicts during HTTP requests and response processing.

Sources: [easyquotation/basequotation.py:25-28](), [easyquotation/basequotation.py:111-118]()

---

# Page: Data Source APIs

# Data Source APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/boc.py](easyquotation/boc.py)
- [easyquotation/daykline.py](easyquotation/daykline.py)
- [easyquotation/jsl.py](easyquotation/jsl.py)
- [easyquotation/sina.py](easyquotation/sina.py)
- [easyquotation/tencent.py](easyquotation/tencent.py)
- [tests/test_sina.py](tests/test_sina.py)

</details>



This page provides documentation for the various data source implementations in the easyquotation library. Each data source provides a specific interface for retrieving financial market data from different providers. For information about the common base class that these implementations inherit from, see [BaseQuotation API](#6.1).

## Data Source Overview

The easyquotation library includes several data source implementations, each providing access to market data from different providers:

```mermaid
classDiagram
    BaseQuotation <|-- Sina
    BaseQuotation <|-- Tencent
    BaseQuotation <|-- DayKline
    class BaseQuotation {
        <<abstract>>
        +stock_api: str
        +format_response_data(rep_data, **kwargs): Dict
    }
    class Sina {
        +max_num: int = 800
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
    }
    class Tencent {
        +max_num: int = 60
        +stock_api: str
        +format_response_data(rep_data, prefix): Dict
    }
    class DayKline {
        +max_num: int = 1
        +stock_api: str
        +format_response_data(rep_data, **kwargs): Dict
    }
```

Additionally, the library includes specialized APIs that follow different patterns:

```mermaid
classDiagram
    class Jsl {
        +set_cookie(cookie: str)
        +etfindex(index_id, min_volume, max_discount, min_discount): Dict
        +qdii(min_volume): Dict
        +cb(min_volume, cookie): Dict
    }
    class Boc {
        +url: str
        +get_exchange_rate(currency): Dict
    }
```

Sources: [easyquotation/sina.py:8-78](), [easyquotation/tencent.py:9-108](), [easyquotation/daykline.py:22-52](), [easyquotation/jsl.py:12-200](), [easyquotation/boc.py:7-18]()

## Sina Finance API

The Sina Finance API (`Sina` class) provides real-time stock market data from Sina's financial services.

### Key Properties and Methods

- **Class**: `Sina`
- **Max Requests**: 800 stock codes per request (defined in `max_num`)
- **API Endpoint**: `http://hq.sinajs.cn/rn={timestamp}&list=` (returned by `stock_api` property)
- **Data Format Method**: `format_response_data(rep_data, prefix=False)`

### Data Processing

The Sina implementation uses regular expressions to extract stock data from the response:

```mermaid
flowchart TD
    A["API Request"] --> B["Raw Response"]
    B --> C["Del Null Data"]
    C --> D["Regex Extraction"]
    D --> E["Data Formatting"]
    E --> F["Dictionary Construction"]
    F --> G["Final Response Dictionary"]
```

### Sample Response Structure

The response is a dictionary with stock codes as keys and detailed stock information as values:

```
{
    "000001": {
        "name": "平安银行",
        "open": 12.34,
        "close": 12.45,
        "now": 12.57,
        "high": 12.64,
        "low": 12.32,
        "buy": 12.56,
        "sell": 12.58,
        "turnover": 1234567,
        "volume": 9876543.21,
        "bid1_volume": 12300,
        "bid1": 12.56,
        ... [other bid/ask levels] ...
        "date": "2023-07-14",
        "time": "15:00:00"
    },
    ... [other stocks] ...
}
```

Sources: [easyquotation/sina.py:8-78]()

## Tencent Finance API

The Tencent Finance API (`Tencent` class) provides an alternative source for real-time stock market data.

### Key Properties and Methods

- **Class**: `Tencent`
- **Max Requests**: 60 stock codes per request (defined in `max_num`)
- **API Endpoint**: `http://qt.gtimg.cn/q=` (returned by `stock_api` property)
- **Data Format Method**: `format_response_data(rep_data, prefix=False)`

### Response Structure

The Tencent API provides additional fields compared to Sina:

```
{
    "000001": {
        "name": "平安银行",
        "code": "000001",
        "now": 12.57,
        "close": 12.45,
        "open": 12.34,
        "volume": 987654321,
        "bid_volume": 123456,
        "ask_volume": 654321,
        ... [bid/ask levels] ...
        "datetime": datetime object,
        "涨跌": 0.12,
        "涨跌(%)": 0.96,
        "high": 12.64,
        "low": 12.32,
        "turnover": 0.82,
        "PE": 8.76,
        "PB": 1.23,
        "涨停价": 13.70,
        "跌停价": 11.21,
        ... [other fields] ...
    },
    ... [other stocks] ...
}
```

Sources: [easyquotation/tencent.py:9-108]()

## DayKline API

The DayKline API (`DayKline` class) provides access to historical K-line (candlestick) data for Hong Kong stocks.

### Key Properties and Methods

- **Class**: `DayKline`
- **Max Requests**: 1 stock code per request (defined in `max_num`)
- **API Endpoint**: `http://web.ifzq.gtimg.cn/appstock/app/hkfqkline/get?_var=kline_dayqfq&param=` (returned by `stock_api` property)
- **Stock Prefix Generator**: `_gen_stock_prefix(stock_codes, day=1500)` - Allows specifying the number of days of historical data to retrieve

### Usage Pattern

```mermaid
sequenceDiagram
    participant Client
    participant DayKline
    participant TencentAPI as "Tencent K-line API"
    
    Client->>DayKline: real(['00700'], day=350)
    DayKline->>DayKline: _gen_stock_prefix(['00700'], day=350)
    DayKline->>TencentAPI: HTTP Request with "hk00700,day,,,350,qfq"
    TencentAPI-->>DayKline: Raw JSON Response
    DayKline->>DayKline: format_response_data(response)
    DayKline-->>Client: Processed K-line Data
```

### Response Structure

The response contains historical price data for each requested stock:

```
{
    "00700": [
        ["2023-07-14", "open", "close", "high", "low", "volume"],
        ["2023-07-13", "open", "close", "high", "low", "volume"],
        ... [historical data points] ...
    ],
    ... [other stocks] ...
}
```

Sources: [easyquotation/daykline.py:22-52]()

## JSL (集思录) API

The JSL API (`Jsl` class) provides access to specialized financial products data from 集思录 (Jisilu), including ETFs, QDIIs, and convertible bonds.

### Key Methods

- **ETF Data**: `etfindex(index_id="", min_volume=0, max_discount=None, min_discount=None)`
- **QDII Data**: `qdii(min_volume=0)`
- **Convertible Bonds**: `cb(min_volume=0, cookie=None)`
- **Authentication**: `set_cookie(cookie: str)`

### Authentication

Unlike the other data sources, JSL requires authentication via cookies to access some of its data. Use the `set_cookie` method to provide authentication:

```python
jsl = easyquotation.use("jsl")
jsl.set_cookie("your_jsl_cookie_here")
```

### Data Filtering

Each method supports filtering by minimum trading volume, and `etfindex()` additionally supports filtering by premium/discount rate:

```mermaid
flowchart TD
    A["etfindex()"] --> B["Fetch Raw Data"]
    B --> C["Format Data"]
    C --> D{{"Filter Criteria"}}
    D -->|"index_id"| E["Filter by Index"]
    D -->|"min_volume"| F["Filter by Volume"]
    D -->|"min_discount"| G["Filter by Min Premium"]
    D -->|"max_discount"| H["Filter by Max Premium"]
    E & F & G & H --> I["Final Filtered Data"]
```

Sources: [easyquotation/jsl.py:12-200]()

## Bank of China Exchange Rate API

The Bank of China API (`Boc` class) provides access to foreign exchange rates from the Bank of China.

### Key Properties and Methods

- **Class**: `Boc`
- **URL**: `http://www.boc.cn/sourcedb/whpj/`
- **Method**: `get_exchange_rate(currency="usa")`

### Usage

```python
boc = easyquotation.use("boc")
usd_rate = boc.get_exchange_rate()  # Default is "usa"
```

### Response Structure

```
{
    "sell": "694.67",  # Selling rate
    "buy": "688.19"    # Buying rate
}
```

Sources: [easyquotation/boc.py:7-18]()

## Data Flow Process

The following diagram illustrates the general process of retrieving and processing data through easyquotation's data sources:

```mermaid
flowchart TD
    A["Client: easyquotation.use(source_name)"] --> B["Factory Creates Data Source Instance"]
    B --> C["Client: instance.real(stock_codes)"]
    C --> D["BaseQuotation.get_stock_data()"]
    D --> E["BaseQuotation._fetch_stock_data()"]
    E --> F["HTTP Request to External API"]
    F --> G["Raw Response Data"]
    G --> H["Data Source.format_response_data()"]
    H --> I["Formatted Dictionary Return to Client"]
```

## Common Response Fields

This table describes common fields found in the stock data responses:

| Field | Description | Data Source |
|-------|-------------|-------------|
| name | Stock name | All |
| open | Opening price | All |
| close | Previous closing price | All |
| now | Current price | All |
| high | Highest price | All |
| low | Lowest price | All |
| buy | Best bid price | Sina |
| sell | Best ask price | Sina |
| turnover | Trading volume (shares) | All |
| volume | Trading value (yuan) | All |
| bid1 - bid5 | Five levels of bid prices | All |
| bid1_volume - bid5_volume | Volume at each bid level | All |
| ask1 - ask5 | Five levels of ask prices | All |
| ask1_volume - ask5_volume | Volume at each ask level | All |
| date | Trading date | All |
| time | Trading time | All |
| PE | Price-to-earnings ratio | Tencent |
| PB | Price-to-book ratio | Tencent |

Sources: [easyquotation/sina.py:35-78](), [easyquotation/tencent.py:19-87]()

---

# Page: Helper Functions

# Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [easyquotation/helpers.py](easyquotation/helpers.py)
- [easyquotation/stock_codes.conf](easyquotation/stock_codes.conf)

</details>



## Purpose and Scope

This document covers the utility functions provided by the easyquotation library that assist with stock code management and market type determination. These helper functions serve as essential supporting tools for the main functionality of retrieving stock market data from various sources. For information about the core API and data source implementations, see [Core Components](#2.1) and [Data Sources](#2.2).

## Overview

The helper functions in easyquotation are primarily responsible for:
1. Managing stock code lists
2. Determining stock market types (e.g., Shanghai, Shenzhen, Beijing)
3. Providing utility functions for the main data source implementations

```mermaid
graph TD
    subgraph "Helper Functions"
        A["get_stock_codes()"] --> B["stock_codes.conf"]
        C["update_stock_codes()"] --> D["Remote Stock Code Repository"]
        D --> B
        E["get_stock_type()"] --> F["Market Type Determination"]
    end
    
    subgraph "Main Library Components"
        G["BaseQuotation Class"] --> A
        H["Data Sources"] --> A
        H --> E
    end
```

Sources: [easyquotation/helpers.py:1-45]()

## Stock Code Management

### Stock Code Configuration

Stock codes are stored in a JSON file (`stock_codes.conf`) located in the same directory as the helper functions. This file contains a list of stock codes that are available for retrieval through the easyquotation API.

```mermaid
flowchart LR
    A["Stock Codes Configuration File"]
    A -->|"Format"| B["JSON Object"]
    B -->|"Contains"| C["Array of Stock Codes"]
    
    subgraph "Example Structure"
        D["{\"stock\": [\"000001\", \"000002\", ...]}"]
    end
    
    C --> D
```

Sources: [easyquotation/stock_codes.conf:1-5614](), [easyquotation/helpers.py:7]()

### Getting Stock Codes

The `get_stock_codes()` function retrieves the stock codes from the configuration file or updates them from a remote source if requested.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| realtime | bool | False | If True, updates stock codes from remote source before returning |

Return value: A list of stock codes as strings.

```mermaid
flowchart TD
    A["get_stock_codes(realtime)"] -->|"realtime=False"| B["Read from stock_codes.conf"]
    A -->|"realtime=True"| C["update_stock_codes()"]
    C --> D["Fetch from remote source"]
    D --> E["Update local file"]
    E --> F["Return updated codes"]
    B --> G["Return cached codes"]
```

Sources: [easyquotation/helpers.py:18-24]()

### Updating Stock Codes

The `update_stock_codes()` function fetches the latest stock codes from a remote source and updates the local configuration file.

Return value: A dictionary containing the updated stock codes.

```mermaid
sequenceDiagram
    participant Client
    participant update_stock_codes
    participant RemoteServer
    participant LocalFile

    Client->>update_stock_codes: Call update_stock_codes()
    update_stock_codes->>RemoteServer: HTTP GET request to stock_codes.json
    RemoteServer-->>update_stock_codes: Return JSON response
    update_stock_codes->>LocalFile: Write response to stock_codes.conf
    update_stock_codes-->>Client: Return JSON data
```

Sources: [easyquotation/helpers.py:10-15]()

## Stock Market Type Determination

The `get_stock_type()` function determines the market type of a given stock code. This is critical for directing API requests to the appropriate market endpoint.

| Parameter | Type | Description |
|-----------|------|-------------|
| stock_code | str | The stock code to determine the market for |

Return value: A string representing the market type: 'sh' (Shanghai), 'sz' (Shenzhen), or 'bj' (Beijing).

```mermaid
flowchart TD
    A["get_stock_type(stock_code)"] --> B{"Starts with market prefix?"}
    B -->|"Yes (sh/sz/bj)"| C["Return prefix"]
    B -->|"No"| D{"Starts with BJ pattern?"}
    D -->|"Yes (43, 83, 87, 92)"| E["Return 'bj'"]
    D -->|"No"| F{"Starts with SH pattern?"}
    F -->|"Yes (5, 6, 7, 9, etc.)"| G["Return 'sh'"]
    F -->|"No"| H["Return 'sz'"]
```

Sources: [easyquotation/helpers.py:27-44]()

### Market Type Rules

The function uses the following rules to determine the market type:

1. If the stock code already starts with 'sh', 'sz', or 'bj', return that prefix
2. If the stock code starts with '43', '83', '87', or '92', it belongs to the Beijing market ('bj')
3. If the stock code starts with '5', '6', '7', '9', '110', '113', '118', '132', or '204', it belongs to the Shanghai market ('sh')
4. Otherwise, it belongs to the Shenzhen market ('sz')

```mermaid
graph TD
    subgraph "Stock Code Patterns by Market"
        SH["Shanghai (sh)"] -->|"Patterns"| SH_P["5*, 6*, 7*, 9*, 110*, 113*, 118*, 132*, 204*"]
        BJ["Beijing (bj)"] -->|"Patterns"| BJ_P["43*, 83*, 87*, 92*"]
        SZ["Shenzhen (sz)"] -->|"Patterns"| SZ_P["All others (default)"]
    end
    
    subgraph "Example Stock Codes"
        E1["600036 → sh (Shanghai)"]
        E2["000001 → sz (Shenzhen)"]
        E3["430017 → bj (Beijing)"]
        E4["sh600036 → sh (Already prefixed)"]
    end
```

Sources: [easyquotation/helpers.py:35-44]()

## Integration with the Main Library

The helper functions are integrated throughout the easyquotation library and provide essential support for the main functionality. Here's how they're typically used:

```mermaid
sequenceDiagram
    participant Client
    participant QuotationSource as "Quotation Source (e.g., Sina)"
    participant BaseQuotation
    participant Helpers

    Client->>QuotationSource: real(['000001', '600036'])
    QuotationSource->>BaseQuotation: gen_stock_list(stock_codes)
    BaseQuotation->>Helpers: get_stock_codes()
    Helpers-->>BaseQuotation: Return list of stock codes
    BaseQuotation->>Helpers: get_stock_type(stock_code)
    Helpers-->>BaseQuotation: Return market type (sh/sz/bj)
    BaseQuotation-->>QuotationSource: Return formatted stock list
    QuotationSource->>QuotationSource: get_stock_data(stock_list)
    QuotationSource-->>Client: Return stock data
```

## STOCK_CODE_PATH Constant

The library defines a constant `STOCK_CODE_PATH` that points to the location of the stock codes configuration file. This constant is used by the stock code management functions to read from and write to the file.

```python
STOCK_CODE_PATH = os.path.join(os.path.dirname(__file__), "stock_codes.conf")
```

Sources: [easyquotation/helpers.py:7]()

## Usage Examples

### Getting All Available Stock Codes

```python
import easyquotation
from easyquotation import helpers

# Get stock codes from local configuration
stock_codes = helpers.get_stock_codes()
print(f"Total number of stocks: {len(stock_codes)}")

# Get the latest stock codes from remote
updated_codes = helpers.get_stock_codes(realtime=True)
```

### Determining Market Type

```python
from easyquotation import helpers

# Check market type for different stocks
shanghai_market = helpers.get_stock_type("600036")  # Returns 'sh'
shenzhen_market = helpers.get_stock_type("000001")  # Returns 'sz'
beijing_market = helpers.get_stock_type("430017")   # Returns 'bj'

# Already prefixed stock codes
prefixed_code = helpers.get_stock_type("sh600036")  # Returns 'sh'
```

## Summary

The helper functions in easyquotation provide essential utility for working with stock codes and determining their market types. These functions serve as the foundation for the library's ability to fetch stock data from various sources by ensuring that requests are properly formatted and directed to the appropriate market endpoints.