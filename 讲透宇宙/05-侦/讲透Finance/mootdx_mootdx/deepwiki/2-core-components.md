<!-- source: DeepWiki mcp.deepwiki.com · repo mootdx/mootdx · page 2 Core Components · fetched 2026-11-12 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api/extras.md](docs/api/extras.md)
- [docs/api/quote1.md](docs/api/quote1.md)
- [docs/chlog.md](docs/chlog.md)
- [mootdx/__init__.py](mootdx/__init__.py)
- [sample/basic_quotes.py](sample/basic_quotes.py)

</details>



This document provides an overview of the main functional components within the mootdx library, explaining their purpose, structure, and interaction patterns. These core components form the foundation of the library's capability to access and process TDX (通达信) financial data.

For installation instructions and general project overview, see [Overview](#1).

## System Architecture Overview

MooTDX is built around several key components that work together to provide comprehensive access to financial market data. The following diagram illustrates the high-level architecture:

```mermaid
graph TD
    subgraph "Core Components"
        quotes["Quotes Module"]
        reader["Reader Module"]
        financial["Financial Module (Affair)"]
        server["Server Selection Module"]
        adjust["Data Adjustment Tools"]
    end
    
    subgraph "Supporting Utilities"
        config["Configuration System"]
        utils["Utility Functions"]
        logger["Logging System"]
        holiday["Holiday Calendar"]
    end
    
    subgraph "User Interfaces"
        cli["Command Line Interface"]
        api["Python API"]
    end
    
    quotes --> server
    reader --> utils
    financial --> utils
    quotes --> adjust
    
    quotes --> config
    reader --> config
    financial --> config
    server --> config
    
    cli --> quotes
    cli --> reader
    cli --> financial
    cli --> server
    
    api --> quotes
    api --> reader
    api --> financial
```

Sources: [mootdx/__init__.py:1-10](), [README.md:63-97]()

## Component Implementation

The core components use a factory pattern design for flexibility and extensibility. This allows the system to handle different market types (standard and extended) through a consistent interface.

```mermaid
classDiagram
    class Quotes {
        +factory(market, **kwargs) static
        +quotes(symbol)
        +bars(symbol, frequency, offset)
        +index(symbol, frequency)
        +minute(symbol)
        +minutes(symbol, date)
        +transaction(symbol, start, offset)
        +xdxr(symbol)
        +finance(symbol)
        +k(symbol, begin, end, adjust)
    }
    
    class Reader {
        +factory(market, **kwargs) static
        +daily(symbol)
        +minute(symbol)
        +fzline(symbol)
        +block()
    }
    
    class Affair {
        +files()
        +fetch(filename, downdir)
        +parse(downdir)
    }
    
    class BaseQuotes {
        +client
        +connect()
        +close()
    }
    
    class ReaderBase {
        +find_path()
    }
    
    class StdQuotes {
        +quotes()
        +bars()
        +minute()
        +xdxr()
    }
    
    class ExtQuotes {
        +markets()
        +instruments()
        +bars()
        +minute()
    }
    
    BaseQuotes <|-- StdQuotes
    BaseQuotes <|-- ExtQuotes
    Quotes ..> StdQuotes : creates
    Quotes ..> ExtQuotes : creates
    
    Reader ..> ReaderBase
```

Sources: [docs/api/quote1.md:11-15](), [README.md:63-97]()

## Quotes Module

The Quotes module provides access to real-time market data directly from TDX servers. It supports multiple market types and offers various query methods for different types of financial data.

### Key Features

- Real-time quotes for multiple stocks
- K-line data with various time frequencies (1m, 5m, 15m, 30m, daily, weekly, monthly, etc.)
- Stock lists and market information
- Index data
- Minute-level historical data
- Transaction details
- Company information
- Dividend and split history (XDXR)
- Financial reports

### Usage Pattern

```python
from mootdx.quotes import Quotes

# Create a client for standard market
client = Quotes.factory(market='std')

# Query methods
client.quotes(symbol=["000001", "600300"])  # Real-time quotes
client.bars(symbol='600036', frequency=9)   # K-line data
client.xdxr(symbol='600036')                # Ex-dividend and rights information
```

### Data Adjustment Support

The Quotes module provides built-in support for price adjustments based on dividend and split history:

```python
# Forward adjustment (前复权)
client.bars(symbol='600036', adjust='qfq')

# Backward adjustment (后复权)
client.bars(symbol='600036', adjust='hfq')
```

Sources: [docs/api/quote1.md:1-326](), [sample/basic_quotes.py:1-29]()

## Reader Module

The Reader module handles local TDX data files, allowing users to read market data stored in TDX's proprietary format without connecting to TDX servers.

### Key Features

- Reading daily historical data
- Reading minute-level data
- Reading time-series data
- Support for both standard and extended markets
- Support for reading block/sector data

### Usage Pattern

```python
from mootdx.reader import Reader

# Create a reader for standard market
reader = Reader.factory(market='std', tdxdir='C:/new_tdx')

# Read different types of data
reader.daily(symbol='600036')    # Daily data
reader.minute(symbol='600036')   # Minute data
reader.fzline(symbol='600036')   # Time-series data
```

Sources: [README.md:63-79]()

## Financial Data Module (Affair)

The Financial module provides access to financial report data through the Affair class. It handles downloading, parsing, and processing of TDX financial data files.

```mermaid
graph TD
    subgraph "Financial Data Flow"
        API["Affair Class"]
        FinancialList["FinancialList Class"]
        Financial["Financial Class"]
        FinancialReader["FinancialReader Class"]
        
        API --> |"files()"| FinancialList
        API --> |"fetch(filename, downdir)"| Financial
        API --> |"parse(downdir)"| FinancialReader
        
        Financial --> |"parse()"| FinancialReader
    end
    
    subgraph "Data Sources/Outputs"
        RemoteServer["TDX Financial Server"]
        LocalCache["Local Cache Files"]
        DataFrames["Pandas DataFrames"]
    end
    
    FinancialList <--> RemoteServer
    Financial <--> RemoteServer
    FinancialReader --> LocalCache
    FinancialReader --> DataFrames
```

### Usage Pattern

```python
from mootdx.affair import Affair

# List available financial files
files = Affair.files()

# Download a specific financial file
Affair.fetch(downdir='tmp', filename='gpcw19960630.zip')

# Parse downloaded financial data
Affair.parse(downdir='tmp')
```

Sources: [README.md:99-112]()

## Server Selection

The Server Selection module helps identify and connect to the fastest available TDX servers. This is crucial for ensuring reliable and responsive data access.

### Features

- Automatic testing of server connection speeds
- Selection of the fastest server for data retrieval
- Configurable timeout and retry settings
- Support for both standard and extended market servers

### Usage

Server selection happens automatically when creating a Quotes client, but can also be configured manually:

```python
from mootdx.quotes import Quotes

# Automatic server selection (default)
client = Quotes.factory(market='std')

# Manual server specification
client = Quotes.factory(market='std', server=('127.0.0.1', 7727))

# Force re-testing of servers
client = Quotes.factory(market='std', bestip=True)
```

Sources: [docs/chlog.md:86-87](), [mootdx/__init__.py:5]()

## Data Adjustment System

The Data Adjustment system handles stock splits and dividend adjustments, providing both forward and backward price adjustment capabilities.

### Key Features

- Forward adjustment (前复权) - Adjusts historical prices based on the current price
- Backward adjustment (后复权) - Adjusts current price based on the initial price
- Caching of adjustment factors for performance
- Support for different security types (stocks, ETFs, convertible bonds)

### Implementation

```mermaid
graph LR
    subgraph "Adjustment Process"
        Quote["Quote Data"]
        XDXR["Dividend/Split Data (XDXR)"]
        Adjust["Adjustment Algorithm"]
        Result["Adjusted Prices"]
    end
    
    Quote --> Adjust
    XDXR --> Adjust
    Adjust --> Result
    
    subgraph "Supported Adjustments"
        FQ["Forward Adjustment (前复权)"]
        HQ["Backward Adjustment (后复权)"]
    end
    
    Adjust --> FQ
    Adjust --> HQ
```

Sources: [docs/chlog.md:44-51](), [docs/api/quote1.md:82-85](), [docs/api/extras.md:1-44]()

## Integration Points

The core components are designed to work together but can also be used independently. Here's how they typically interact:

1. **Quotes + Server Selection**: The Quotes module uses Server Selection to establish connections to TDX servers
2. **Quotes + Data Adjustment**: Quote data can be adjusted using the adjustment tools
3. **Financial + Utilities**: Financial data processing leverages utility functions
4. **Reader + Configuration**: Reader module uses configuration to locate TDX data directories

## Recent Improvements

Recent versions of mootdx have introduced several enhancements to the core components:

- Enhanced caching for holiday calendar and XDXR data
- Asynchronous downloading for financial data, improving performance by 6x
- Automatic reconnection mechanisms for server connections
- Support for Beijing Stock Exchange
- Custom block operations (create, update, search, delete)
- Improved adjustment algorithms for ETFs and convertible bonds

Sources: [docs/chlog.md:1-207]()

## Related Pages

For more detailed information about specific components:

- [Quotes Module](#2.1)
- [Reader Module](#2.2)
- [Financial Data Handling](#2.3)
- [Data Adjustment System](#2.4)
- [Server Selection](#2.5)

---

