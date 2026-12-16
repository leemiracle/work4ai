<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easyquotation · page 1 Overview · fetched 2026-11-12 -->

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

