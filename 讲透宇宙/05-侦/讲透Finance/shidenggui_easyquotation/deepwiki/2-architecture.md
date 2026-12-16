<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easyquotation · page 2 Architecture · fetched 2026-11-12 -->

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

