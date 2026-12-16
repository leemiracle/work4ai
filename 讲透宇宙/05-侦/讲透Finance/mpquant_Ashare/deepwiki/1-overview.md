<!-- source: DeepWiki mcp.deepwiki.com · repo mpquant/Ashare · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Ashare.py](Ashare.py)
- [Demo1.py](Demo1.py)
- [Demo2.py](Demo2.py)
- [MyTT.py](MyTT.py)

</details>



The Ashare repository is a lightweight Python framework for retrieving and analyzing Chinese stock market data. It provides unified access to stock price information from multiple financial data sources and includes technical analysis capabilities for trading strategy development.

## Purpose and Scope

Ashare serves as a data acquisition and analysis toolkit for Chinese stock markets with these primary functions:

- Retrieving stock price data from Sina Finance and Tencent Finance APIs
- Supporting multiple stock code formats (Shanghai, Shenzhen)
- Providing data at various time frequencies (1-minute to monthly)
- Offering technical analysis indicators through the companion MyTT library

For installation instructions, see [Installation and Dependencies](#1.2). For detailed documentation of the technical analysis capabilities, see [Technical Analysis with MyTT](#3).

## System Architecture

The following diagram illustrates the high-level architecture of the Ashare repository:

```mermaid
graph TD
    subgraph "External APIs"
        SinaAPI["Sina Finance API"]
        TencentAPI["Tencent Finance API"]
    end
    
    subgraph "Core Libraries"
        Ashare["Ashare.py - Data Retrieval"]
        MyTT["MyTT.py - Technical Analysis"]
    end
    
    subgraph "User Interface"
        get_price["get_price() Function"]
        TechnicalIndicators["Technical Indicators (MACD, BOLL, etc.)"]
    end
    
    subgraph "Example Applications"
        Demo1["Demo1.py - Basic Usage"]
        Demo2["Demo2.py - Advanced Usage"]
    end
    
    SinaAPI -->|Stock Data| Ashare
    TencentAPI -->|Stock Data| Ashare
    
    Ashare -->|Unified Interface| get_price
    MyTT -->|Indicator Functions| TechnicalIndicators
    
    get_price -->|Price Data| Demo1
    get_price -->|Price Data| Demo2
    TechnicalIndicators -->|Analysis Results| Demo2
```

Sources: [Ashare.py](), [MyTT.py](), [Demo1.py](), [Demo2.py]()

## Core Components

### Ashare.py - Data Retrieval Module

The `Ashare.py` module is the primary component for retrieving stock market data. It provides:

1. The main `get_price()` function that serves as a unified interface for all data retrieval
2. Support functions for different data sources (`get_price_sina()`, `get_price_day_tx()`, `get_price_min_tx()`)
3. Automatic fallback mechanisms between data sources for reliability

```mermaid
flowchart TD
    get_price["get_price()"]
    
    get_price_sina["get_price_sina()"]
    get_price_day_tx["get_price_day_tx()"]
    get_price_min_tx["get_price_min_tx()"]
    
    SinaAPI["Sina Finance API"]
    TencentAPI["Tencent Finance API"]
    
    get_price -->|Daily/Weekly/Monthly| get_price_sina
    get_price -->|1-minute data| get_price_min_tx
    get_price -->|5m/15m/30m/60m| get_price_sina
    get_price -->|Daily fallback| get_price_day_tx
    get_price -->|Minute fallback| get_price_min_tx
    
    get_price_sina -->|API Requests| SinaAPI
    get_price_day_tx -->|API Requests| TencentAPI
    get_price_min_tx -->|API Requests| TencentAPI
```

Sources: [Ashare.py:4-60]()

### MyTT.py - Technical Analysis Module

The `MyTT.py` module provides technical analysis capabilities organized in three hierarchical layers:

1. **Level 0** (Core Utility Functions): Basic mathematical and statistical operations
2. **Level 1** (Application Functions): Higher-level functions built on core utilities
3. **Level 2** (Technical Indicators): Common stock market indicators (MACD, KDJ, RSI, BOLL, etc.)

Sources: [MyTT.py:7-152]()

## Data Flow and Processing

The following diagram illustrates how data flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant get_price as get_price()
    participant DataSources as Data Source Functions
    participant APIs as External APIs
    participant MyTT as Technical Analysis (MyTT)
    participant Demo as Visualization (Demo2.py)
    
    User->>get_price: Request stock data (code, frequency, period)
    Note over get_price: Parse stock code format
    Note over get_price: Determine appropriate data source
    
    alt Daily/Weekly/Monthly Data
        get_price->>DataSources: Call get_price_sina()
        DataSources->>APIs: Request from Sina API
        APIs-->>DataSources: Return JSON data
        
        alt Primary Source Failed
            DataSources->>APIs: Call get_price_day_tx() (Tencent)
            APIs-->>DataSources: Return JSON data
        end
    else Minute Data
        alt 1-minute Data
            get_price->>DataSources: Call get_price_min_tx() (Tencent)
        else 5/15/30/60-minute Data
            get_price->>DataSources: Call get_price_sina() (Sina)
            
            alt Primary Source Failed
                DataSources->>APIs: Call get_price_min_tx() (Tencent)
                APIs-->>DataSources: Return JSON data
            end
        end
        DataSources->>APIs: Request from selected API
        APIs-->>DataSources: Return JSON data
    end
    
    DataSources-->>get_price: Return formatted data (pandas DataFrame)
    get_price-->>User: Return stock price DataFrame
    
    User->>MyTT: Apply technical indicators (optional)
    MyTT-->>User: Return indicator values
    
    User->>Demo: Visualize data and indicators
    Demo-->>User: Display charts
```

Sources: [Ashare.py:49-60](), [Demo2.py:8-27]()

## Key Features

### 1. Unified Data Retrieval Interface

The `get_price()` function provides a consistent interface for retrieving stock data with flexible parameters:

```
get_price(code, end_date='', count=10, frequency='1d', fields=[])
```

- **code**: Stock code in various formats (e.g., 'sh000001', '000001.XSHG')
- **end_date**: Optional end date for historical data
- **count**: Number of data points to retrieve
- **frequency**: Time interval ('1m', '5m', '15m', '30m', '60m', '1d', '1w', '1M')

Sources: [Ashare.py:49-60]()

### 2. Data Source Redundancy

The system implements a fallback mechanism for higher reliability:

| Data Type | Primary Source | Fallback Source |
|-----------|----------------|-----------------|
| Daily/Weekly/Monthly | Sina Finance | Tencent Finance |
| 1-minute | Tencent Finance | (None) |
| 5/15/30/60-minute | Sina Finance | Tencent Finance |

Sources: [Ashare.py:53-60]()

### 3. Technical Analysis Library

The MyTT module provides over 15 technical indicators commonly used in stock market analysis:

| Category | Indicators |
|----------|------------|
| Trend | MA, EMA, MACD, BBI, DMA |
| Oscillator | RSI, KDJ, CCI, BIAS, WR, PSY |
| Volatility | BOLL, ATR |
| Momentum | MTM, ROC, TRIX |
| Volume | VR, EMV |

Sources: [MyTT.py:87-183]()

## Demonstration Applications

Two example applications demonstrate the system's capabilities:

1. **Demo1.py**: Basic usage showing how to retrieve stock data with different parameters and formats
2. **Demo2.py**: Advanced usage combining data retrieval with technical analysis and visualization

Sources: [Demo1.py:1-17](), [Demo2.py:1-27]()

## Summary

The Ashare repository provides a comprehensive yet lightweight solution for Chinese stock market data retrieval and analysis. Its modular design separates data acquisition (Ashare.py) from technical analysis (MyTT.py), making it flexible and extensible. The unified interface simplifies access to multiple data sources, while the extensive technical indicator library supports various trading strategy development and testing scenarios.

For more detailed information about specific components, please refer to:
- [Ashare Library](#2) for detailed documentation of the data retrieval functions
- [Technical Analysis with MyTT](#3) for comprehensive coverage of the technical indicators
- [Practical Examples](#4) for usage examples and implementation patterns

---

