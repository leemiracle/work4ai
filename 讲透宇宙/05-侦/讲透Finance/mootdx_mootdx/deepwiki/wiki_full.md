# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [README.md](README.md)
- [docs/setup.md](docs/setup.md)
- [mkdocs.yml](mkdocs.yml)
- [mootdx/__init__.py](mootdx/__init__.py)
- [sample/basic_quotes.py](sample/basic_quotes.py)

</details>



This document provides an introduction to MooTDX, a Python library designed for accessing and processing TDX (通达信) financial data. MooTDX serves as a comprehensive interface to TDX financial data through various modules that handle different aspects of data retrieval, processing, and manipulation.

## What is MooTDX?

MooTDX is a Python package that provides an accessible interface to TDX (通达信), a popular Chinese financial data platform. It wraps the low-level TDX protocol into easy-to-use Python classes and CLI tools, allowing developers and financial analysts to access market data programmatically.

The library supports:
- Reading offline TDX data files
- Accessing real-time market quotes from TDX servers
- Retrieving and parsing financial data
- Performing stock data adjustments for dividends and splits
- Finding optimal TDX server connections automatically

Sources: [README.md:1-18](), [mootdx/__init__.py:1-10]()

## System Architecture

MooTDX is structured around several core modules that interact with TDX data sources and provide processed data to users through a Python API or command-line interface.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Core Components"
        quotes["Quotes Module"]
        reader["Reader Module"]
        financial["Financial Module"]
        server["Server Module"]
        adjust["Adjustment Tools"]
    end
    
    subgraph "Support Systems"
        config["Configuration System"]
        utils["Utilities"]
        logger["Logging"]
        holiday["Holiday Calendar"]
    end
    
    subgraph "User Interfaces"
        cli["Command Line Interface"]
        api["Python API"]
    end
    
    subgraph "External Sources"
        tdx["TDX Data Files"]
        tdx_servers["TDX Servers"]
        financial_servers["Financial Data Servers"]
    end
    
    cli --> quotes
    cli --> reader
    cli --> financial
    cli --> server
    
    api --> quotes
    api --> reader
    api --> financial
    
    quotes --> server
    reader --> utils
    financial --> utils
    
    quotes --> tdx_servers
    reader --> tdx
    financial --> financial_servers
    
    quotes --> config
    reader --> config
    financial --> config
    server --> config
    
    quotes --> utils
    quotes --> adjust
    
    utils --> holiday
    utils --> logger
```

Sources: [mootdx/__init__.py:1-5](), [README.md:61-112]()

### Data Flow Architecture

MooTDX follows a consistent data flow pattern, transforming raw TDX data into structured formats that are easy to work with in Python:

```mermaid
flowchart LR
    subgraph "Input Sources"
        tdx_servers["TDX Servers"]
        tdx_files["TDX Data Files"]
        financial_api["Financial API"]
    end
    
    subgraph "Processing Modules"
        quotes["Quotes.factory()"]
        reader["Reader.factory()"]
        financial["Affair"]
        adjust["Data Adjustment"]
        server["server.bestip()"]
    end
    
    subgraph "Output Formats"
        df["Pandas DataFrame"]
        csv["CSV Files"]
        excel["Excel Files"]
        json["JSON Files"]
    end
    
    tdx_servers --> server
    server --> quotes
    quotes --> adjust
    tdx_files --> reader
    reader --> adjust
    financial_api --> financial
    
    quotes --> df
    reader --> df
    financial --> df
    
    df --> csv
    df --> excel
    df --> json
```

Sources: [README.md:64-112](), [sample/basic_quotes.py:1-29]()

## Core Components

### Quotes Module

The Quotes module provides access to real-time market data from TDX servers. It connects to the TDX network and retrieves quotes, K-line data, minute-level data, and more.

```python
from mootdx.quotes import Quotes

# Standard market (stocks)
client = Quotes.factory(market='std', multithread=True, heartbeat=True)

# Retrieve K-line data
client.bars(symbol='600036', frequency=9, offset=10)

# Retrieve index data
client.index(symbol='000001', frequency=9)

# Retrieve minute data
client.minute(symbol='000001')

# Get forward-adjusted daily K-line data
df = client.get_k_data('600036', adjust='qfq')
```

Sources: [README.md:81-97](), [sample/basic_quotes.py:1-29]()

### Reader Module

The Reader module reads offline TDX data files from a local directory. It supports reading daily, minute, and time-series data.

```python
from mootdx.reader import Reader

# Initialize reader for standard market (stocks)
reader = Reader.factory(market='std', tdxdir='C:/new_tdx')

# Read daily data
reader.daily(symbol='600036')

# Read minute data
reader.minute(symbol='600036')

# Read time-series data
reader.fzline(symbol='600036')
```

Sources: [README.md:61-79]()

### Financial Data Module

The Financial module (Affair) enables access to financial data through the TDX platform, allowing users to list, fetch, and parse financial data files.

```python
from mootdx.affair import Affair

# Get list of available financial files
files = Affair.files()

# Download a specific file
Affair.fetch(downdir='tmp', filename='gpcw19960630.zip')

# Parse all downloaded financial data
Affair.parse(downdir='tmp')
```

Sources: [README.md:99-112]()

### Server Selection

MooTDX includes tools to automatically select the fastest available TDX servers for optimal performance.

## Installation

### Requirements

- Python 3.8 or higher
- Operating Systems: Windows, MacOS, or Linux

### Installation Methods

#### Basic Installation

```bash
# Core functionality only
pip install mootdx

# Include command-line tool dependencies
pip install 'mootdx[cli]'

# Complete installation with all dependencies (recommended for beginners)
pip install 'mootdx[all]'
```

#### Upgrade Installation

```bash
pip install -U mootdx
```

For more detailed installation instructions, see [Setup](#3).

Sources: [README.md:30-54](), [docs/setup.md:1-34]()

## Factory Pattern Implementation

MooTDX extensively uses the factory pattern to provide a consistent interface while supporting different markets and data sources:

```mermaid
classDiagram
    class Quotes {
        +factory(market, **kwargs) static
    }
    
    class Reader {
        +factory(market, **kwargs) static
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
    
    class StdReader {
        +daily()
        +minute()
        +fzline()
        +block()
    }
    
    class ExtReader {
        +daily()
        +minute()
        +fzline()
    }
    
    BaseQuotes <|-- StdQuotes
    BaseQuotes <|-- ExtQuotes
    ReaderBase <|-- StdReader
    ReaderBase <|-- ExtReader
    
    Quotes ..> StdQuotes : creates
    Quotes ..> ExtQuotes : creates
    Reader ..> StdReader : creates
    Reader ..> ExtReader : creates
```

This pattern allows users to interact with a consistent API regardless of whether they're accessing standard market data (stocks) or extended market data (futures, bonds, etc.).

Sources: [README.md:66-70](), [README.md:83-87](), [sample/basic_quotes.py:3-4]()

## Documentation Structure

The MooTDX documentation is organized into the following main sections:

| Section | Description |
|---------|-------------|
| Quick Start | Project overview, installation, and getting started |
| Market Data APIs | Standard quotes, extended quotes, data reading, financial data |
| Command Line Tools | Server testing, offline data, market data, financial data, batch downloading |
| FAQs | Common issues and solutions |

For more detailed information about specific components, please refer to the following pages:
- [Core Components](#2)
- [Quotes Module](#2.1)
- [Reader Module](#2.2)
- [Financial Data Handling](#2.3)
- [Data Adjustment System](#2.4)
- [Server Selection](#2.5)
- [User Interfaces](#3)

Sources: [mkdocs.yml:1-29]()

## Disclaimer

MooTDX is intended for educational and research purposes only. As stated in the project's README:

> **郑重声明: 本项目只作学习交流, 不得用于任何商业目的.**
> (Important declaration: This project is only for learning and communication, not for any commercial purpose.)

Sources: [README.md:11]()

---

# Page: Core Components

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

# Page: Quotes Module

# Quotes Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/affair.md](docs/api/affair.md)
- [docs/api/extras.md](docs/api/extras.md)
- [docs/api/quote1.md](docs/api/quote1.md)
- [docs/api/quote2.md](docs/api/quote2.md)
- [docs/api/reader.md](docs/api/reader.md)
- [docs/chlog.md](docs/chlog.md)
- [mootdx/quotes.py](mootdx/quotes.py)
- [mootdx/utils/__init__.py](mootdx/utils/__init__.py)

</details>



The Quotes Module is a core component of MooTDX that provides access to real-time market data from TDX (通达信) financial data servers. It enables users to retrieve stock quotes, K-line data at various frequencies, transaction records, company information, and other financial data directly from TDX servers. The module uses a factory pattern to create the appropriate client interface for either standard market data (A-shares, etc.) or extended market data (futures, bonds, etc.).

For reading locally stored TDX data files rather than connecting to TDX servers, see [Reader Module](#2.2).

## Architecture Overview

The Quotes Module utilizes a factory pattern to create different types of client instances based on the market type. The two main markets supported are:

1. **Standard Market (std)**: For accessing stock markets like Shanghai and Shenzhen
2. **Extended Market (ext)**: For accessing other financial markets such as futures, bonds, and options (note: currently reported as non-functional according to code comments)

```mermaid
classDiagram
    class Quotes {
        +factory(market, **kwargs): BaseQuotes static
    }
    
    class BaseQuotes {
        +client
        +server
        +bestip
        +timeout
        +verbose
        +connect()
        +reconnect()
        +close()
        +closed: bool
    }
    
    class StdQuotes {
        +traffic()
        +quotes(symbol)
        +bars(symbol, frequency, start, offset)
        +stock_count(market)
        +stocks(market)
        +index_bars(symbol, frequency, start, offset)
        +minute(symbol)
        +minutes(symbol, date)
        +transaction(symbol, start, offset)
        +transactions(symbol, start, offset, date)
        +F10C(symbol)
        +F10(symbol, name)
        +xdxr(symbol)
        +finance(symbol)
        +k(symbol, begin, end)
        +ohlc(symbol, begin, end)
    }
    
    class ExtQuotes {
        +markets()
        +instrument(start, offset)
        +instrument_count()
        +instruments()
        +quote(market, symbol)
        +minute(market, symbol)
        +minutes(market, symbol, date)
        +bars(frequency, market, symbol, start, offset)
        +transaction(market, symbol, start, offset)
        +transactions(market, symbol, date, start, offset)
    }
    
    Quotes ..> StdQuotes : creates
    Quotes ..> ExtQuotes : creates
    BaseQuotes <|-- StdQuotes
    BaseQuotes <|-- ExtQuotes
```

Sources: [mootdx/quotes.py:29-45](), [mootdx/quotes.py:62-107](), [mootdx/quotes.py:130-457](), [mootdx/quotes.py:503-768]()

## Factory Pattern Implementation

The Quotes Module implements the factory pattern to create instances of either `StdQuotes` or `ExtQuotes` based on the requested market type. This design pattern provides a consistent interface for clients while abstracting the specific implementation details.

```mermaid
sequenceDiagram
    participant Client
    participant "Quotes Factory" as Factory
    participant "StdQuotes" as Std
    participant "ExtQuotes" as Ext
    participant "TDX Server" as Server
    
    Client->>Factory: factory(market='std')
    alt market is 'std'
        Factory->>Std: create instance
        Std->>Std: initialize
        Std->>Server: connect
        Std-->>Client: return StdQuotes instance
    else market is 'ext'
        Factory->>Ext: create instance
        Ext->>Ext: initialize
        Ext->>Server: connect
        Ext-->>Client: return ExtQuotes instance
    end
```

Sources: [mootdx/quotes.py:29-45]()

## Data Flow

The following diagram illustrates how data flows through the Quotes Module from TDX servers to the end user:

```mermaid
flowchart TD
    subgraph "User Space"
        app["Application Code"]
        cli["CLI Command"]
    end
    
    subgraph "Quotes Module"
        factory["Quotes.factory()"]
        std["StdQuotes"]
        ext["ExtQuotes"]
        retry["Retry Mechanism"]
    end
    
    subgraph "Server Selection"
        bestip["Best IP Selection"]
        server["TDX Server"]
    end
    
    subgraph "Data Transformation"
        to_data["to_data() Function"]
        adjust["Adjustment (QFQ/HFQ)"]
    end
    
    app-->factory
    cli-->factory
    factory-->std
    factory-->ext
    
    std-->bestip
    ext-->bestip
    bestip-->server
    
    std-->retry
    ext-->retry
    retry-->server
    
    server-->std
    server-->ext
    
    std-->to_data
    ext-->to_data
    to_data-->adjust
    
    to_data-->app
    to_data-->cli
```

Sources: [mootdx/quotes.py:120-127](), [mootdx/quotes.py:135-162](), [mootdx/utils/__init__.py:120-176]()

## Standard Market Interface (StdQuotes)

The `StdQuotes` class provides methods to access data from the standard stock markets (Shanghai and Shenzhen).

### Key Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `quotes` | Get real-time quotes for single or multiple stocks | symbol (string or list) | DataFrame |
| `bars` | Get K-line data | symbol, frequency, start, offset | DataFrame |
| `stock_count` | Get stock count for a market | market | int |
| `stocks` | Get stock list for a market | market | DataFrame |
| `minute` | Get current day minute-by-minute data | symbol | DataFrame |
| `minutes` | Get historical minute-by-minute data | symbol, date | DataFrame |
| `transaction` | Get transaction data | symbol, start, offset | DataFrame |
| `transactions` | Get historical transaction data | symbol, start, offset, date | DataFrame |
| `xdxr` | Get dividend and rights information | symbol | DataFrame |
| `finance` | Get financial information | symbol | DataFrame |
| `k/ohlc` | Get OHLC K-line data with date range | symbol, begin, end | DataFrame |

Sources: [mootdx/quotes.py:166-457]()

### Example Usage

To get real-time quotes for one or more stocks:

```python
from mootdx.quotes import Quotes

client = Quotes.factory(market='std')
# Get quotes for single stock
single_stock = client.quotes(symbol='000001')
# Get quotes for multiple stocks
multiple_stocks = client.quotes(symbol=['000001', '600036'])
```

To get K-line data with specific frequency:

```python
from mootdx.quotes import Quotes

client = Quotes.factory(market='std')
# Get daily K-line data
daily_data = client.bars(symbol='600036', frequency='day', start=0, offset=100)
# Get 15-minute K-line data
minute_data = client.bars(symbol='600036', frequency='15m', start=0, offset=100)
```

Sources: [docs/api/quote1.md:1-64]()

## Extended Market Interface (ExtQuotes)

The `ExtQuotes` class is designed to access data from extended markets such as futures, bonds, and options markets. However, as of the current version, this functionality appears to be non-functional according to a warning message in the code.

### Key Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `markets` | Get market code list | None | DataFrame |
| `instrument` | Get code list for instruments | start, offset | DataFrame |
| `instruments` | Get all code lists | None | DataFrame |
| `quote` | Get 5-level market depth | market, symbol | DataFrame |
| `minute` | Get real-time minute data | market, symbol | DataFrame |
| `minutes` | Get historical minute data | market, symbol, date | DataFrame |
| `bars` | Get K-line data | frequency, market, symbol, start, offset | DataFrame |
| `transaction` | Get transaction data | market, symbol, start, offset | DataFrame |
| `transactions` | Get historical transaction data | market, symbol, date, start, offset | DataFrame |

Sources: [mootdx/quotes.py:562-768]()

## Retry Mechanism and Error Handling

The module implements a sophisticated retry mechanism using the `tenacity` package to handle potential server connection issues or empty data responses. This ensures more reliable data retrieval, especially in unstable network conditions.

```mermaid
flowchart LR
    start["API Call"]-->check["Check Connection"]
    check-->request["Send Request to Server"]
    request-->validate["Validate Response"]
    
    validate-->|"Empty Data"|retry["Retry Logic"]
    validate-->|"Valid Data"|transform["Transform Data"]
    
    retry-->|"Max Retries Exceeded"|empty["Return Empty DataFrame"]
    retry-->|"Retry Attempt"|check
    
    transform-->return["Return DataFrame"]
    empty-->return
```

Sources: [mootdx/quotes.py:113-127](), [mootdx/quotes.py:562-768]()

## Data Adjustment

The Quotes Module supports price adjustment for dividends and stock splits through the `adjust` parameter in several methods. The adjustment types are:

- `qfq` or `before`: Forward adjustment (prices adjusted backward in time based on latest price)
- `hfq` or `after`: Backward adjustment (prices adjusted forward in time based on original price)

This functionality is processed through the `to_data` utility function and implemented in a separate adjustment module.

Sources: [mootdx/utils/__init__.py:131-170]()

## Server Selection and Connection Management

The module can automatically select the best (fastest) TDX server using the `bestip` parameter during initialization. This functionality is managed by the server module, which is called via `check_server()`.

The connection is automatically managed, with reconnection logic implemented when needed. The module also properly closes connections when the object is destroyed.

Sources: [mootdx/quotes.py:70-104]()

## Frequency Constants

The module supports various time frequencies for K-line data, which can be specified using string identifiers instead of numeric codes for better readability:

| String ID | Description |
|-----------|-------------|
| `5m` | 5-minute K-line |
| `15m` | 15-minute K-line |
| `30m` | 30-minute K-line |
| `1h` | 1-hour K-line |
| `days` | Daily K-line (with decimal point×100) |
| `day` | Daily K-line |
| `week` | Weekly K-line |
| `mon` | Monthly K-line |
| `1m` | 1-minute K-line |
| `3mon` | Quarterly K-line |
| `year` | Yearly K-line |

Sources: [mootdx/utils/__init__.py:257-275]()

## Recent Changes and Updates

According to the changelog, the Quotes Module has undergone several improvements in recent versions:

- Added support for ETF funds forward/backward adjustments
- Fixed multiplier issues for convertible bonds and funds in minute lines
- Added caching for XDXR (dividend/rights) data to improve performance
- Support for forward and backward price adjustment in the k/ohlc interfaces
- Connection timeout handling and automatic reconnection

Sources: [docs/chlog.md:1-204]()

---

# Page: Reader Module

# Reader Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/affair.md](docs/api/affair.md)
- [docs/api/quote2.md](docs/api/quote2.md)
- [docs/api/reader.md](docs/api/reader.md)
- [mootdx/reader.py](mootdx/reader.py)
- [tests/quotes/test_quotes_ext.py](tests/quotes/test_quotes_ext.py)
- [tests/reader/test_reader_block.py](tests/reader/test_reader_block.py)
- [tests/reader/test_reader_blocknew.py](tests/reader/test_reader_blocknew.py)
- [tests/reader/test_reader_parse.py](tests/reader/test_reader_parse.py)
- [tests/reader/test_reader_std.py](tests/reader/test_reader_std.py)
- [tests/test_affairs.py](tests/test_affairs.py)
- [tests/tools/test_tdx2csv.py](tests/tools/test_tdx2csv.py)

</details>



The Reader Module provides a structured way to access and parse local TDX (通达信) data files. It enables users to read daily and minute K-line data, block (sector) information, and custom block configurations from local TDX installation directories. For real-time market data retrieval from TDX servers, see [Quotes Module](#2.1) instead.

## Architecture

The Reader Module follows a factory pattern design that abstracts away the specifics of different market types while providing a consistent interface.

```mermaid
classDiagram
    class Reader {
        +factory(market, **kwargs) static
    }
    
    class ReaderBase {
        +tdxdir: str
        +find_path(symbol, subdir, suffix, **kwargs)
    }
    
    class StdReader {
        +daily(symbol, **kwargs)
        +minute(symbol, suffix, **kwargs)
        +fzline(symbol)
        +block(symbol, group, **kwargs)
        +block_new(name, symbol, group, **kwargs)
    }
    
    class ExtReader {
        +daily(symbol)
        +minute(symbol)
        +fzline(symbol)
    }
    
    Reader ..> StdReader : creates
    Reader ..> ExtReader : creates
    ReaderBase <|-- StdReader
    ReaderBase <|-- ExtReader
```

**Sources:** [mootdx/reader.py:13-27](), [mootdx/reader.py:30-85](), [mootdx/reader.py:88-163](), [mootdx/reader.py:165-203]()

### Factory Pattern

The module uses a factory pattern to instantiate the appropriate reader based on the market type:

- `StdReader`: Handles standard market data (stocks, bonds, etc.)
- `ExtReader`: Handles extended market data (futures, options, commodities, etc.)

The factory method simplifies client code by providing a single entry point for creating reader instances.

**Sources:** [mootdx/reader.py:13-27]()

### File Path Resolution

One key responsibility of the Reader Module is locating the correct data files within the TDX installation directory structure. The `find_path` method in `ReaderBase` handles this by:

1. Determining the market type (sh, sz, or ds) based on the symbol
2. Constructing the appropriate file path within the vipdoc directory
3. Checking for file existence with different possible extensions

```mermaid
flowchart TD
    subgraph "Reader Module: File Path Resolution"
        start["find_path(symbol, subdir, suffix)"] --> check_symbol["Check symbol format"]
        check_symbol --> determine_market["Determine market type\n(sh, sz, or ds)"]
        determine_market --> construct_path["Construct file path:\n{tdxdir}/vipdoc/{market}/{subdir}/{symbol}.{suffix}"]
        construct_path --> check_exists["Check if file exists"]
        check_exists -->|"Yes"| return_path["Return file path"]
        check_exists -->|"No"| try_alt["Try alternative suffix"]
        try_alt --> check_exists
        try_alt -->|"All failed"| return_none["Return None"]
    end
```

**Sources:** [mootdx/reader.py:46-85]()

## Data Reading Functions

### Daily K-Line Data

The Reader Module can read daily K-line data from local files for both standard and extended markets. Files are typically located at:
- `{tdxdir}/vipdoc/sh/lday/` (Shanghai market)
- `{tdxdir}/vipdoc/sz/lday/` (Shenzhen market)

Example file: `sz000001.day` for Shenzhen stock with code 000001.

**Sources:** [mootdx/reader.py:91-103](), [mootdx/reader.py:172-180]()

### Minute K-Line Data

For minute-level data, the module supports two formats:
- Files with `.1` or `.5` extensions (for 1-minute and 5-minute data)
- Files with `.lc1` or `.lc5` extensions

The Reader automatically detects and uses the appropriate reader for each format.

**Sources:** [mootdx/reader.py:105-121](), [mootdx/reader.py:182-193]()

### Block Data Handling

The module can read standard TDX block files that contain sector and industry information. It supports both flat and grouped formats for better visualization.

**Sources:** [mootdx/reader.py:151-162]()

### Custom Block Management

The `block_new` method provides functionality to create and manage custom blocks:
- Create new custom blocks with specified stock symbols
- Read existing custom blocks
- Group or flatten the output format

**Sources:** [mootdx/reader.py:133-149]()

## Data Flow

```mermaid
flowchart LR
    subgraph "Input Sources"
        files["TDX Data Files\n(.day, .1, .5, .lc1, .lc5)"]
        blocks["Block Files\n(.dat)"]
    end
    
    subgraph "Reader Module"
        factory["Reader.factory()"]
        std["StdReader"]
        ext["ExtReader"]
        path_resolver["find_path()"]
        
        factory -->|market='std'| std
        factory -->|market='ext'| ext
        std --> path_resolver
        ext --> path_resolver
    end
    
    subgraph "Data Processing"
        daily["daily()"]
        minute["minute()"]
        fzline["fzline()"]
        block["block()"]
        block_new["block_new()"]
    end
    
    subgraph "Output"
        df["Pandas DataFrame"]
    end
    
    files --> path_resolver
    blocks --> path_resolver
    
    path_resolver --> daily
    path_resolver --> minute
    path_resolver --> fzline
    path_resolver --> block
    path_resolver --> block_new
    
    daily --> df
    minute --> df
    fzline --> df
    block --> df
    block_new --> df
```

**Sources:** [mootdx/reader.py:13-203](), [docs/api/reader.md:1-112]()

## Usage Examples

### Standard Market Data

To read data from standard markets (stocks, bonds):

```python
from mootdx.reader import Reader

# Create a reader for standard market
reader = Reader.factory(market='std', tdxdir='C:/new_tdx')

# Read daily data for stock 600036
daily_data = reader.daily(symbol='600036')

# Read 1-minute data
minute_data = reader.minute(symbol='600036', suffix='1')

# Read 5-minute data
fzline_data = reader.fzline(symbol='600036')
```

**Sources:** [docs/api/reader.md:16-29]()

### Extended Market Data

For extended markets (futures, options, commodities):

```python
from mootdx.reader import Reader

# Create a reader for extended market
reader = Reader.factory(market='ext', tdxdir='C:/new_tdx')

# Read daily data for a futures contract
daily_data = reader.daily(symbol='29#A1801')
```

**Sources:** [docs/api/reader.md:31-41]()

### Block Data Reading

For industry/sector blocks:

```python
from mootdx.reader import Reader

reader = Reader.factory(market='std', tdxdir='C:/new_tdx')

# Read block data in flat format
block_data = reader.block(symbol='block_zs', group=False)

# Read block data in grouped format
grouped_block_data = reader.block(symbol='block_zs', group=True)
```

**Sources:** [docs/api/reader.md:65-84]()

### Custom Block Management

For creating and reading custom blocks:

```python
from mootdx.reader import Reader

reader = Reader.factory(market='std', tdxdir='C:/new_tdx')

# Create a new custom block
reader.block_new(name='MyCustomBlock', symbol=['600001', '600002', '600003'])

# Read all custom blocks
custom_blocks = reader.block_new()
```

**Sources:** [docs/api/reader.md:86-112]()

## Data Adjustment Support

The Reader Module supports stock price adjustments for splits and dividends through the `adjust` parameter in the `daily()` method:

- `qfq`: Forward adjustment (adjust historical prices)
- `hfq`: Backward adjustment (adjust current price)

```python
# Get forward-adjusted data
qfq_data = reader.daily(symbol='600036', adjust='qfq')

# Get backward-adjusted data
hfq_data = reader.daily(symbol='600036', adjust='hfq')
```

**Sources:** [tests/reader/test_reader_std.py:27-46]()

## Integration with Other Modules

The Reader Module is primarily used to read local data files, while complementary modules handle other aspects of data access:

- [Quotes Module](#2.1): Retrieves real-time market data from TDX servers
- [Financial Data Handling](#2.3): Downloads and parses financial statement data
- [Data Adjustment System](#2.4): Adjusts stock data for splits and dividends

Together, these modules provide a comprehensive solution for accessing and processing TDX financial data.

---

# Page: Financial Data Handling

# Financial Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/affair.md](docs/api/affair.md)
- [docs/api/quote2.md](docs/api/quote2.md)
- [docs/api/reader.md](docs/api/reader.md)
- [mootdx/affair.py](mootdx/affair.py)
- [mootdx/financial/base.py](mootdx/financial/base.py)
- [mootdx/financial/financial.py](mootdx/financial/financial.py)
- [poetry.lock](poetry.lock)
- [tests/financial/test_affairs.py](tests/financial/test_affairs.py)

</details>



## Purpose and Scope

This document explains the financial data handling system in MooTDX, which enables users to retrieve, download, and parse financial report data from TDX (通达信) servers. This subsystem focuses specifically on company financial statement data rather than market quotes or historical price data (for market price data, see [Quotes Module](#2.1) and [Reader Module](#2.2)).

The financial data handling system provides access to quarterly company financial reports packaged in ZIP archives on TDX servers, with functionality to list available reports, download them, and parse them into pandas DataFrames for analysis.

## Architecture Overview

The financial data handling system consists of three key components that work together to provide a complete workflow for accessing financial data.

```mermaid
classDiagram
    direction TB
    class Affair {
        +files()
        +fetch(downdir, filename)
        +parse(downdir, filename, **kwargs)
    }
    
    class FinancialList {
        +content(report_hook, downdir, proxies, chunk_size)
        +parse(download_file)
        +fetch_and_parse()
    }
    
    class Financial {
        +content(report_hook, downdir, proxies, chunk_size)
        +parse(download_file)
        +to_df(data, header)
        +fetch_and_parse()
        +fetch_only()
    }
    
    class FinancialReader {
        +to_data(filename, **kwargs)
    }
    
    class BaseFinancial {
        +fetch_and_parse()
        +fetch_only()
        +content()
        +parse()
    }
    
    Affair --> FinancialList: uses
    Affair --> Financial: uses
    Affair --> FinancialReader: uses
    FinancialReader --> Financial: uses
    FinancialList --|> BaseFinancial: inherits
    Financial --|> BaseFinancial: inherits
```

Sources: [mootdx/affair.py:48-120](), [mootdx/financial/financial.py:16-230](), [mootdx/financial/base.py:37-80]()

## Financial Data Workflow

The following diagram illustrates the typical workflow when working with financial data:

```mermaid
flowchart TB
    subgraph "User Interface"
        CLI["CLI Command:\nmootdx affair"]
        API["Python API:\nAffair.files()\nAffair.fetch()\nAffair.parse()"]
    end
    
    subgraph "Financial Data Processing"
        FileListing["FinancialList\nGet list of available files"]
        DataFetching["Financial\nDownload financial data files"]
        DataParsing["FinancialReader\nParse financial data files"]
    end
    
    subgraph "Data Output"
        DataFrame["Pandas DataFrame"]
        CSV["CSV Files"]
        Excel["Excel Files"]
    end
    
    subgraph "External Resources"
        TDXServer["TDX Financial Server"]
        LocalStorage["Local Storage"]
    end
    
    CLI --> API
    API --> FileListing
    API --> DataFetching
    API --> DataParsing
    
    FileListing <--> TDXServer
    DataFetching <--> TDXServer
    DataFetching --> LocalStorage
    LocalStorage --> DataParsing
    
    DataParsing --> DataFrame
    DataFrame --> CSV
    DataFrame --> Excel
```

Sources: [mootdx/affair.py:48-120](), [mootdx/financial/financial.py:16-230]()

## Key Components

### The Affair Interface

The `Affair` class provides a high-level interface for working with financial data. It serves as the primary entry point for users who want to retrieve and analyze financial data.

Key methods:

- `files()`: Retrieves a list of available financial data files from the TDX server
- `fetch(downdir, filename)`: Downloads a specific financial data file
- `parse(downdir, filename, **kwargs)`: Parses a financial data file into a pandas DataFrame

Sources: [mootdx/affair.py:48-120]()

### Financial List Handling

The `FinancialList` class is responsible for retrieving the list of available financial data files from the TDX server. It connects to the server and downloads the file list (named 'gpcw.txt'), which contains information about available financial reports.

Sources: [mootdx/financial/financial.py:37-85]()

### Financial Data Fetching

The `Financial` class handles the downloading of specific financial data files. It connects to the TDX server, downloads the requested file, and provides methods to parse the file content.

Sources: [mootdx/financial/financial.py:88-198]()

### Financial Data Parsing

The `FinancialReader` class is responsible for parsing the downloaded financial data files. It can read both ZIP files and unpacked DAT files, extracting the financial data and converting it to a pandas DataFrame.

Sources: [mootdx/financial/financial.py:17-34](), [mootdx/financial/financial.py:200-230]()

## File Formats and Structure

Financial data files follow a specific format:

```mermaid
flowchart TB
    subgraph "File Formats"
        ZipFile["ZIP File (e.g., gpcw20170930.zip)"]
        DatFile["DAT File (extracted from ZIP)"]
    end
    
    subgraph "File Structure"
        Header["Header:\n- Report Date\n- Fields Count\n- Max Stock Count"]
        StockItem["Stock Items:\n- Stock Code\n- Offset"]
        FinancialData["Financial Data:\n- Multiple Float Values"]
    end
    
    ZipFile --> DatFile
    DatFile --> Header
    DatFile --> StockItem
    DatFile --> FinancialData
```

The financial data files are structured as follows:
1. A header containing information about the report date, number of fields, and maximum stock count
2. Stock items, each containing a stock code and an offset pointing to the financial data
3. Financial data for each stock, consisting of multiple float values

Sources: [mootdx/financial/financial.py:126-198]()

## Usage Examples

### Listing Available Financial Files

To get a list of available financial data files:

```python
from mootdx.affair import Affair

files = Affair.files()
```

This returns a list of dictionaries, each containing:
- `filename`: The name of the financial data file
- `hash`: MD5 hash of the file
- `filesize`: Size of the file in bytes

Sources: [mootdx/affair.py:74-85](), [docs/api/affair.md:1-28]()

### Downloading Financial Data Files

To download a specific financial data file:

```python
from mootdx.affair import Affair

Affair.fetch(downdir='output', filename='gpcw20170930.zip')
```

This downloads the specified file to the given directory.

Sources: [mootdx/affair.py:87-120](), [docs/api/affair.md:33-42]()

### Parsing Financial Data Files

To parse a financial data file into a pandas DataFrame:

```python
from mootdx.affair import Affair

data = Affair.parse(downdir='output', filename='gpcw20170930.zip')
```

This reads the specified file and returns a pandas DataFrame containing the financial data.

Sources: [mootdx/affair.py:50-72](), [docs/api/affair.md:44-53]()

### Exporting Financial Data

The resulting DataFrame can be exported to various formats:

```python
from mootdx.affair import Affair

data = Affair.parse(downdir='output', filename='gpcw20170930.zip')

# Export to CSV
data.to_csv('financial_data.csv')

# Export to Excel
data.to_excel('financial_data.xlsx')
```

Sources: [docs/api/affair.md:55-77]()

## Implementation Details

### Data Downloading

The `Financial` class connects to the TDX server and downloads financial data files. It supports progress reporting through the `report_hook` parameter and can save files to a specified directory or to a temporary file.

```python
with api.connect(*self.bestip):
    content = api.get_report_file_by_size(f'tdxfin/{filename}', filesize=filesize, reporthook=report_hook)
    download_file = downfile and open(downfile, 'wb') or tempfile.NamedTemporaryFile(delete=True)
    download_file.write(content)
    download_file.seek(0)
```

Sources: [mootdx/financial/financial.py:88-124]()

### Data Parsing

The `Financial.parse()` method handles the parsing of financial data files. It supports both ZIP files and DAT files. For ZIP files, it extracts the DAT file first.

The parsing process involves:
1. Reading the header to get the report date, fields count, and max stock count
2. Reading the stock items to get the stock codes and offsets
3. Reading the financial data for each stock

```python
header_pack_format = '<1hI1H3L'
stock_item_size = calcsize('<6s1c1L')

data_header = dat_file.read(header_size)
stock_header = unpack(header_pack_format, data_header)

max_count = stock_header[2]
report_date = stock_header[1]
report_size = stock_header[4]
report_fields_count = int(report_size / 4)
```

Sources: [mootdx/financial/financial.py:126-198]()

### Data Conversion

The `Financial.to_df()` method converts the parsed data into a pandas DataFrame. It supports both Chinese and English column headers.

```python
def to_df(data, header='zh'):
    if len(data) == 0 or len(data[0]) == 0:
        return pd.DataFrame(data=None)

    column = ['code', 'report_date']

    for i in range(1, len(data[0]) - 1):
        column.append('col' + str(i))

    df = pd.DataFrame(data=data, columns=column)
    df.set_index('code', inplace=True)

    if header == 'zh':
        for i, v in enumerate(df.columns):
            if i >= len(columns):
                columns.append(v)

        df.columns = columns

    return df
```

Sources: [mootdx/financial/financial.py:200-230]()

## Command Line Interface

MooTDX provides a command-line interface for working with financial data through the `mootdx affair` command:

| Command                                           | Description                              |
|---------------------------------------------------|------------------------------------------|
| `mootdx affair -l`                                | List available financial files           |
| `mootdx affair -f gpcw20170930.zip -d output`     | Download a specific financial file       |
| `mootdx affair -f gpcw20170930.zip -o output.csv` | Parse and export financial data to CSV   |

Sources: [docs/api/affair.md:70-77]()

## Error Handling and Performance

The financial data handling system includes error handling for common failure scenarios:

1. File not found or server connection issues
2. Corrupted or incomplete files
3. Invalid file formats

To improve performance when working with large financial datasets:

1. Downloaded files are cached locally to avoid repeated downloads
2. File integrity is verified using MD5 hashes
3. Asynchronous downloading is supported for fetching multiple files simultaneously

Sources: [mootdx/affair.py:25-45]()

## Conclusion

The financial data handling system in MooTDX provides a comprehensive solution for retrieving, downloading, and parsing financial data from TDX servers. It offers both a high-level interface through the `Affair` class and lower-level components for more fine-grained control. The system supports various output formats, making it easy to integrate with other data analysis tools and workflows.

---

# Page: Data Adjustment System

# Data Adjustment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mootdx/contrib/adjust.py](mootdx/contrib/adjust.py)
- [mootdx/contrib/compat.py](mootdx/contrib/compat.py)
- [mootdx/tools/reversion.py](mootdx/tools/reversion.py)
- [mootdx/utils/adjust.py](mootdx/utils/adjust.py)
- [sample/fq.py](sample/fq.py)
- [tests/test_adjust.py](tests/test_adjust.py)
- [tests/test_xdxr.py](tests/test_xdxr.py)
- [tests/tools/test_reversion.py](tests/tools/test_reversion.py)

</details>



The Data Adjustment System in MooTDX provides functionality for adjusting stock price data to account for corporate actions such as dividends, stock splits, and rights offerings. These adjustments are essential for accurate historical analysis, backtesting, and visualization of financial data.

## Overview of Price Adjustment

In financial markets, when companies distribute dividends, execute stock splits, or perform other corporate actions, the market price of their securities changes in ways that don't reflect the actual performance of the company. The Data Adjustment System provides methods to normalize historical prices to make them comparable over time.

```mermaid
flowchart LR
    subgraph "Stock Price Data"
        raw["Raw Price Data"]
        adj["Adjusted Price Data"]
    end
    
    subgraph "Corporate Actions"
        dividend["Dividends"]
        split["Stock Splits"]
        rights["Rights Offerings"]
        transfer["Transfer to Reserves"]
    end
    
    subgraph "Adjustment System"
        factors["Adjustment Factors"]
        processor["Adjustment Processor"]
    end
    
    raw --> processor
    dividend --> factors
    split --> factors
    rights --> factors
    transfer --> factors
    factors --> processor
    processor --> adj
```

Sources: [mootdx/tools/reversion.py:10-27](), [mootdx/utils/adjust.py:76-78]()

## Adjustment Types

MooTDX supports two primary types of price adjustments:

### Forward Adjustment (前复权, QFQ)

Forward adjustment (also known as "qfq") recalculates historical prices based on corporate actions that occurred between the historical date and the present. This makes older prices comparable to current prices by adjusting the historical prices downward.

### Backward Adjustment (后复权, HFQ)

Backward adjustment (also known as "hfq") recalculates current prices based on the historical relationships, adjusting the more recent prices upward to make them comparable to historical prices.

```mermaid
graph TD
    subgraph "Stock Timeline"
        direction LR
        t1["Time 1\nPrice: ¥10"]
        t2["Time 2\n10:1 Split"]
        t3["Time 3\nPrice: ¥1"]
    end

    subgraph "Forward Adjustment (QFQ)"
        direction LR
        qfq1["Time 1\nAdjusted: ¥1"]
        qfq2["Time 2\n10:1 Split"]
        qfq3["Time 3\nUnchanged: ¥1"]
    end

    subgraph "Backward Adjustment (HFQ)"
        direction LR
        hfq1["Time 1\nUnchanged: ¥10"]
        hfq2["Time 2\n10:1 Split"]
        hfq3["Time 3\nAdjusted: ¥10"]
    end

    t1 -.-> qfq1
    t3 -.-> qfq3
    t1 -.-> hfq1
    t3 -.-> hfq3
```

Sources: [mootdx/tools/reversion.py:57-72](), [mootdx/contrib/adjust.py:17-52]()

## System Architecture

The Data Adjustment System consists of several key components that work together to retrieve, calculate, and apply adjustment factors to price data.

```mermaid
classDiagram
    class "Client Code" {
        +Use adjusted data
    }
    
    class "to_adjust()" {
        +Wrapper for reversion
    }
    
    class "reversion()" {
        +Main adjustment function
        +Handle different security types
    }
    
    class "get_xdxr()" {
        +Get ex-dividend data
        +Caching functionality
    }
    
    class "factor_reversion()" {
        +Apply adjustment factors
    }
    
    class "etf_reversion()" {
        +ETF-specific adjustments
    }
    
    class "fq_factor()" {
        +Get adjustment factors
    }
    
    class "XDXR Cache" {
        +Store XDXR data
    }
    
    class "External APIs" {
        +Sina Finance
        +TDX Servers
    }
    
    "Client Code" --> "to_adjust()"
    "to_adjust()" --> "reversion()"
    "reversion()" --> "get_xdxr()"
    "get_xdxr()" --> "XDXR Cache"
    "get_xdxr()" --> "External APIs"
    "reversion()" --> "factor_reversion()"
    "reversion()" --> "etf_reversion()"
    "factor_reversion()" --> "fq_factor()"
    "fq_factor()" --> "External APIs"
```

Sources: [mootdx/utils/adjust.py:60-73](), [mootdx/utils/adjust.py:76-78](), [mootdx/tools/reversion.py:124-182]()

## Adjustment Process Flow

The adjustment process involves several steps to transform raw price data into properly adjusted data:

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Adjust as to_adjust()
    participant Reversion as reversion()
    participant XDXR as get_xdxr()
    participant Factor as factor_reversion()
    participant API as External APIs
    
    Client->>Adjust: Call with stock data
    Adjust->>Reversion: Pass data & symbol
    Reversion->>XDXR: Get XDXR data
    
    alt Cache Exists
        XDXR-->>Reversion: Return cached data
    else No Cache
        XDXR->>API: Fetch XDXR data
        API-->>XDXR: Return XDXR data
        XDXR-->>Reversion: Return fresh data
    end
    
    alt ETF Security
        Reversion->>Reversion: Apply etf_reversion()
    else Standard Security
        Reversion->>Factor: Apply factor_reversion()
        Factor->>API: Get factor data
        API-->>Factor: Return adjustment factors
        Factor->>Factor: Apply factors to price data
        Factor-->>Reversion: Return adjusted data
    end
    
    Reversion-->>Adjust: Return adjusted data
    Adjust-->>Client: Return result
```

Sources: [mootdx/tools/reversion.py:124-182](), [mootdx/utils/adjust.py:76-79]()

## Data Sources

The system uses multiple external data sources to obtain the information needed for adjustments:

| Source | Type of Data | Access Method |
|--------|--------------|--------------|
| TDX Servers | XDXR (Ex-dividend and rights) data | `Quotes.factory('std').xdxr()` |
| Sina Finance | Forward and backward adjustment factors | HTTP requests to Sina Finance API |
| THS (同花顺) | Annual adjustment data | HTTP requests to THS API |

Sources: [mootdx/utils/adjust.py:17-57](), [mootdx/contrib/adjust.py:17-78]()

## Adjustment Calculation

### Forward Adjustment (QFQ)

For forward adjustment, the system applies the following formula:

```
preclose = (close.shift(1) * 10 - fenhong + peigu * peigujia) / (10 + peigu + songzhuangu)
adj = (preclose.shift(-1) / close).fillna(1)[::-1].cumprod()

For each price field (open, high, low, close):
    adjusted_price = original_price * adj
```

### Backward Adjustment (HFQ)

For backward adjustment, a different formula is applied:

```
preclose = (close.shift(1) * 10 - fenhong + peigu * peigujia) / (10 + peigu + songzhuangu)
adj = (preclose.shift(-1) / close).fillna(1).cumprod()

For each price field (open, high, low, close):
    adjusted_price = original_price / adj
```

Sources: [mootdx/tools/reversion.py:57-72]()

## ETF-Specific Adjustments

Exchange-Traded Funds (ETFs) require special handling for adjustments:

```mermaid
flowchart TD
    start["ETF Data"] --> check{"Has XDXR\nRecords?"}
    check -->|No| end["Return Unadjusted Data"]
    check -->|Yes| filter["Filter for ETF Records\n(category==11)"]
    filter --> empty{"Any Records\nRemaining?"}
    empty -->|No| end
    empty -->|Yes| prepare["Prepare Date Index"]
    
    prepare --> type{"Adjustment\nType?"}
    
    type -->|"QFQ (Forward)"| qfq["Fill suogu backward\nApply divisor to OHLC"]
    type -->|"HFQ (Backward)"| hfq["Fill suogu forward\nApply multiplier to OHLC"]
    
    qfq --> cleanup["Clean up temporary columns\nReset index"]
    hfq --> cleanup
    
    cleanup --> end
```

Sources: [mootdx/tools/reversion.py:87-121]()

## Caching System

To improve performance, the system implements a caching mechanism for XDXR data:

```mermaid
flowchart LR
    request["Request XDXR\nfor Symbol"] --> check{"Cache\nExists?"}
    check -->|Yes| validate{"Cache\nExpired?"}
    validate -->|No| cached["Return Cached Data"]
    validate -->|Yes| fetch
    check -->|No| fetch["Fetch Fresh Data"]
    fetch --> store["Store in Cache"]
    store --> return["Return Data"]
    cached --> return
```

The cache uses the file system to store data with a 24-hour expiration period.

Sources: [mootdx/utils/adjust.py:60-73]()

## Usage Examples

### Basic Usage

The primary way to access the adjustment functionality is through the `to_adjust()` function:

```python
from mootdx.quotes import Quotes
from mootdx.utils.adjust import to_adjust

# Get raw price data
client = Quotes.factory(market='std')
raw_data = client.bars(symbol='600036')

# Apply forward adjustment (QFQ)
qfq_data = to_adjust(raw_data, symbol='600036', adjust='qfq')

# Apply backward adjustment (HFQ)
hfq_data = to_adjust(raw_data, symbol='600036', adjust='hfq')
```

Alternatively, you can request adjusted data directly from the Quotes API:

```python
from mootdx.quotes import Quotes

client = Quotes.factory(market='std')

# Get QFQ-adjusted data directly
qfq_data = client.bars(symbol='600036', adjust='qfq')

# Get HFQ-adjusted data directly
hfq_data = client.bars(symbol='600036', adjust='hfq')
```

Sources: [mootdx/utils/adjust.py:76-79](), [tests/tools/test_reversion.py:35-55]()

## Implementation Details

### Adjustment Factor Calculation

The core of the adjustment system is in the calculation of adjustment factors. These factors are applied to the price data to normalize it across time periods.

For QFQ (forward adjustment), the system retrieves factors from Sina Finance in the format:

```
{
  "data": [
    ["2023-01-01", 1.0],
    ["2022-07-15", 0.95],
    ...
  ]
}
```

For HFQ (backward adjustment), a similar format is used but with different factor values.

The system then applies these factors to the price data according to the chosen adjustment method.

### Multiple Implementation Approaches

The system includes two different approaches for adjustment:

1. **Primary Approach**: Uses `reversion()` with `factor_reversion()` and external factors
2. **Secondary Approach**: Uses `to_adjust2()` with direct calculations

The primary approach is more flexible and handles special cases like ETFs better.

### Special Handling for Different Security Types

Different types of securities require different adjustment methods:

- **Stocks**: Use standard adjustment methods with dividend and rights data
- **ETFs**: Use specialized ETF adjustment that accounts for fund-specific actions
- **Indices**: Don't require adjustment

The system automatically identifies the security type based on its symbol code and applies the appropriate method.

Sources: [mootdx/tools/reversion.py:124-145](), [mootdx/contrib/compat.py:46-92]()

## Integration with Other MooTDX Components

The Data Adjustment System integrates with other components of MooTDX:

```mermaid
flowchart TD
    subgraph "Core Components"
        quotes["Quotes Module"]
        reader["Reader Module"]
        financial["Financial Module"]
    end
    
    subgraph "Data Adjustment System"
        adjust["to_adjust()"]
        reversion["reversion()"]
        xdxr["get_xdxr()"]
    end
    
    subgraph "External Data"
        tdx["TDX Servers"]
        sina["Sina Finance"]
        ths["THS (同花顺)"]
    end
    
    quotes -->|"Provides raw data"| adjust
    quotes -->|"Gets XDXR data"| xdxr
    reader -->|"Can provide data for adjustment"| adjust
    
    adjust --> reversion
    reversion --> xdxr
    
    xdxr -->|"Fetches XDXR data"| tdx
    reversion -->|"Gets adjustment factors"| sina
    reversion -->|"Alternative data source"| ths
    
    adjust -->|"Returns to"| quotes
```

The adjustment system can be used directly or accessed through the Quotes module's API by providing an `adjust` parameter.

Sources: [mootdx/utils/adjust.py:76-79](), [tests/tools/test_reversion.py:42-55]()

## Summary

The Data Adjustment System provides essential functionality for normalizing stock price data across time periods by accounting for corporate actions. It supports both forward (QFQ) and backward (HFQ) adjustments, handles different security types, and integrates with external data sources to obtain accurate adjustment factors. The caching mechanism helps improve performance for frequently accessed data.

---

# Page: Server Selection

# Server Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mootdx/config.py](mootdx/config.py)
- [mootdx/server.py](mootdx/server.py)
- [mootdx/tools/__init__.py](mootdx/tools/__init__.py)
- [mootdx/tools/tdx2csv.py](mootdx/tools/tdx2csv.py)
- [tests/test_bestip.py](tests/test_bestip.py)

</details>



The Server Selection system in MooTDX automatically identifies and selects the fastest available TDX (通达信) servers for data retrieval. This component is essential for ensuring optimal performance when accessing market data, as connection speed directly impacts the responsiveness of API calls. This page documents how the server selection mechanism works and how to use it.

## System Overview

Server Selection operates as a core component within MooTDX, providing connection information to other modules that need to access TDX servers. It performs connectivity testing across multiple server endpoints, measures response times, and selects the most responsive servers for use throughout the application.

```mermaid
flowchart TB
    subgraph "Server Selection System"
        direction TB
        bestip["bestip()"]
        server["server()"]
        connect["connect()/connect2()"]
        verify["verify()"]
        callback["callback()"]
        
        bestip --> server
        server --> verify
        verify --> connect
        verify --> callback
    end
    
    subgraph "External Systems"
        direction TB
        quotes["Quotes Module"]
        config["Configuration System"]
        cli["CLI: bestip command"]
    end
    
    quotes --> bestip
    cli --> bestip
    bestip --> config
```

Sources: [mootdx/server.py:109-166](), [mootdx/server.py:172-189]()

## Server Categories

MooTDX works with three distinct types of TDX servers, each serving a different purpose in the financial data ecosystem:

| Server Type | Purpose | Usage |
|-------------|---------|-------|
| HQ (行情)    | Standard market quotes data | Real-time and historical quotes, bars, minute data |
| EX (扩展)    | Extended market data | Markets from different exchanges, instrument data |
| GP (财务)    | Financial data | Company financial reports and analysis data |

The server list for each category is initialized from predefined host lists and stored in a dictionary structure. Each server entry contains information about the server address, port, response time, and site name.

```mermaid
classDiagram
    class "Server Dictionary" {
        HQ: List[Dict]
        EX: List[Dict]
        GP: List[Dict]
    }
    
    class "Server Entry" {
        addr: String
        port: Integer
        time: Float
        site: String
    }
    
    "Server Dictionary" *-- "Server Entry" : contains
```

Sources: [mootdx/server.py:19-23](), [mootdx/config.py:14-18]()

## Selection Process

The server selection process follows these steps:

1. Collect a list of potential servers for each server type
2. Test connectivity to each server and measure response time
3. Sort servers by response time (fastest first)
4. Select the top N servers (default is 5)
5. Store the best server for each type in the configuration

The selection can run in either synchronous or asynchronous mode, which affects the speed and resource usage of the process.

```mermaid
sequenceDiagram
    participant User
    participant bestip as "bestip()"
    participant server as "server()"
    participant connect as "connect()/connect2()"
    participant config as "Configuration File"
    
    User->>bestip: Call with sync/async preference
    bestip->>server: For each server type (HQ, EX, GP)
    
    alt Synchronous Mode
        server->>connect: Test each server sequentially
    else Asynchronous Mode
        server->>connect: Test servers in parallel
    end
    
    connect-->>server: Return response times
    server-->>bestip: Return list of servers sorted by speed
    bestip->>config: Save fastest server for each type
```

Sources: [mootdx/server.py:109-166](), [mootdx/server.py:172-189]()

## Connectivity Testing

The system employs two different methods for testing server connectivity depending on the server type:

1. **Simple Socket Connection** (`connect` function) - Tests basic TCP connectivity
2. **API-based Testing** (`connect2` function) - Uses TDX API functions to verify connection

For GP (financial) servers, the system uses simple socket connections. For HQ and EX servers, it uses the appropriate TDX API to verify not just connectivity but also the ability to retrieve data.

The testing process measures the response time in milliseconds, which is used to rank servers by performance.

```mermaid
flowchart TB
    start["Start Testing"]
    checkType{"Server Type?"}
    socketTest["Simple Socket Test"]
    apiTest["TDX API Test"]
    measure["Measure Response Time"]
    result["Return Results"]
    
    start --> checkType
    
    checkType -->|"GP (Financial)"| socketTest
    checkType -->|"HQ/EX"| apiTest
    
    socketTest --> measure
    apiTest --> measure
    
    measure --> result
```

Sources: [mootdx/server.py:43-96]()

## Configuration Integration

The Server Selection system integrates with MooTDX's configuration system to persist the best server information across sessions. The best servers are stored in a JSON configuration file located in the user's home directory.

When the application starts, it attempts to load the configuration file. If the file doesn't exist or is invalid, the system automatically runs the server selection process to create a new configuration.

```mermaid
flowchart TB
    start["Application Start"]
    checkConfig{"Config File\nExists?"}
    loadConfig["Load Configuration"]
    runBestip["Run bestip()"]
    useServers["Use Selected Servers"]
    
    start --> checkConfig
    
    checkConfig -->|"Yes"| loadConfig
    checkConfig -->|"No"| runBestip
    
    runBestip --> loadConfig
    loadConfig --> useServers
```

Sources: [mootdx/config.py:24-44]()

## Usage

### Command Line Interface

The Server Selection system can be invoked directly from the command line:

```
python -m mootdx bestip
```

This command tests all available servers and displays the results in a formatted table.

Options include:
- `--limit` - Number of servers to display (default: 5)
- `--sync` - Use synchronous mode (default: asynchronous)

### Programmatic API

The server selection can also be triggered programmatically:

```python
from mootdx.server import bestip

# Synchronous mode with 10 servers displayed
bestip(sync=True, limit=10, console=True)

# Asynchronous mode (faster) with 5 servers
bestip(sync=False, limit=5, console=False)
```

Additionally, the Quotes module can trigger server selection when creating a new client:

```python
from mootdx.quotes import Quotes

# Automatically select best server before connecting
client = Quotes.factory(market='std', bestip=True)
```

Sources: [mootdx/server.py:168-189](), [tests/test_bestip.py:17-18]()

## Implementation Details

### Server Entry Structure

Each server entry in the system contains the following information:

```
{
    'addr': '123.45.67.89',  # Server IP address
    'port': 7709,            # Server port
    'time': 142.35,          # Response time in milliseconds
    'site': 'Name/Location'  # Server name or location
}
```

### Asynchronous Implementation

For better performance when testing multiple servers, the system uses Python's `asyncio` module to perform testing in parallel. This is particularly useful during initial setup or when running the `bestip` command manually.

The asynchronous implementation uses:
- `asyncio.get_event_loop()` - To manage the async operations
- Task callbacks - To collect results as they complete
- Executor functions - To run blocking socket operations off the main thread

```mermaid
flowchart LR
    loop["Event Loop"]
    tasks["Tasks"]
    executor["Executor"]
    socket["Socket Operations"]
    results["Results Collection"]
    
    loop -->|"Create"| tasks
    tasks -->|"Run in"| executor
    executor -->|"Perform"| socket
    tasks -->|"Callback"| results
```

Sources: [mootdx/server.py:98-106](), [mootdx/server.py:112-124]()

## Error Handling

The server testing functions include error handling for common network issues:

- Socket timeout - When a server doesn't respond within the timeout period (0.7 seconds)
- Connection refused - When a server actively rejects the connection
- Other exceptions - For any other connectivity issues

When errors occur, the server entry is marked with a null response time and excluded from the final sorted list.

Sources: [mootdx/server.py:62-67](), [mootdx/server.py:89-93]()

## Best Practices

- **First Run Performance**: The first time MooTDX runs, it may take longer to initialize as it tests all available servers.
- **Network Changes**: Consider running `bestip` manually after significant network changes or when experiencing slow data retrieval.
- **Production Use**: For production systems, it's recommended to run server selection during off-peak hours and persist the configuration.
- **Connectivity Issues**: If you're experiencing connectivity problems with all servers, check your network configuration and firewall settings.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mootdx/__main__.py](mootdx/__main__.py)
- [mootdx/logger.py](mootdx/logger.py)
- [sample/basic_quotes.py](sample/basic_quotes.py)

</details>



This document describes the various ways users can interact with the mootdx library. MooTDX provides two primary interfaces: a Command Line Interface (CLI) for convenient terminal usage and a Python API for programmatic integration into applications. For specific implementation details about core components that these interfaces leverage, see [Core Components](#2).

## Overview of Interface Architecture

MooTDX offers a dual interface approach that caters to different usage scenarios while accessing the same underlying functionality:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface\n(mootdx/__main__.py)"]
        API["Python API\n(Direct module imports)"]
    end
    
    subgraph "Core Components"
        quotes["Quotes Module"]
        reader["Reader Module"]
        financial["Financial Module\n(Affair)"]
        server["Server Module"]
    end
    
    CLI -->|"quotes command"| quotes
    CLI -->|"reader command"| reader
    CLI -->|"affair command"| financial
    CLI -->|"bestip command"| server
    CLI -->|"bundle command"| quotes
    
    API -->|"Quotes.factory()"| quotes
    API -->|"Reader.factory()"| reader
    API -->|"Affair methods"| financial
```

Sources: [mootdx/__main__.py:21-193](), [README.md:56-112]()

## Command Line Interface

The CLI provides terminal-based access to mootdx functionality through several specialized commands.

### Installation Requirements

The CLI requires additional dependencies that are not included in the core package. These can be installed using:

```
pip install "mootdx[cli]"
```

Or for all dependencies:

```
pip install "mootdx[all]"
```

If CLI dependencies are missing, you'll see a warning message and the program will exit.

Sources: [mootdx/__main__.py:11-18](), [README.md:33-46]()

### CLI Command Structure

```mermaid
classDiagram
    class "entry" {
        Main entry point
    }
    
    class "quotes" {
        -symbol: str
        -action: str
        -market: str
        -output: str
        Read online market data
    }
    
    class "reader" {
        -symbol: str
        -action: str
        -market: str
        -tdxdir: str
        -output: str
        Read local TDX files
    }
    
    class "bestip" {
        -limit: int
        -verbose: bool
        Test quote servers
    }
    
    class "affair" {
        -parse: str
        -fetch: str
        -downall: bool
        -output: str
        -downdir: str
        -listfile: bool
        -verbose: bool
        Financial file operations
    }
    
    class "bundle" {
        -symbol: str
        -action: str
        -market: str
        -output: str
        -extension: str
        Batch download data
    }
    
    "entry" --> "quotes"
    "entry" --> "reader"
    "entry" --> "bestip"
    "entry" --> "affair"
    "entry" --> "bundle"
```

Sources: [mootdx/__main__.py:21-26](), [mootdx/__main__.py:28-189]()

### Command Details

#### quotes

Retrieves online market data from TDX servers.

```
mootdx quotes [OPTIONS]
```

Options:
- `-s, --symbol`: Stock symbol (default: '600000')
- `-a, --action`: Operation type (daily, minute, fzline) (default: 'bars')
- `-m, --market`: Market type (std, ext) (default: 'std')
- `-o, --output`: Output file path (supports CSV, HDF5, Excel)
- `-h, --help`: Show help information

Example:
```
mootdx quotes -s 000001 -a minute -m std -o data.csv
```

Sources: [mootdx/__main__.py:28-54]()

#### reader

Reads local TDX market data files.

```
mootdx reader [OPTIONS]
```

Options:
- `-d, --tdxdir`: TDX data directory (default: 'C:/new_tdx')
- `-s, --symbol`: Stock symbol (default: '600000')
- `-a, --action`: Operation type (daily, minute, fzline) (default: 'daily')
- `-m, --market`: Market type (std, ext) (default: 'std')
- `-o, --output`: Output file path (supports CSV, HDF5, Excel)
- `-h, --help`: Show help information

Example:
```
mootdx reader -s 600036 -a daily -d /path/to/tdx -o result.csv
```

Sources: [mootdx/__main__.py:57-74]()

#### bestip

Tests and finds the fastest TDX quote servers.

```
mootdx bestip [OPTIONS]
```

Options:
- `-l, --limit`: Show top N fastest servers (default: 5)
- `-v, --verbose`: Enable verbose logging mode
- `-h, --help`: Show help information

Example:
```
mootdx bestip -l 10 -v
```

The command will write the optimal server configuration to the config file.

Sources: [mootdx/__main__.py:77-94]()

#### affair

Downloads and parses financial data files.

```
mootdx affair [OPTIONS]
```

Options:
- `-p, --parse`: File to parse
- `-f, --fetch`: Financial file to download
- `-a, --downall`: Download all files
- `-o, --output`: Output file path (supports CSV, HDF5, Excel, JSON)
- `-d, --downdir`: Download directory (default: 'output')
- `-l, --listfile`: Show all available files
- `-v, --verbose`: Enable verbose logging mode
- `-h, --help`: Show help information

Example:
```
mootdx affair -l
mootdx affair -f gpcw20210630.zip -d financial_data
mootdx affair -p gpcw20210630.zip -o finance.csv
```

Sources: [mootdx/__main__.py:97-152]()

#### bundle

Batch downloads market data for multiple symbols.

```
mootdx bundle [OPTIONS]
```

Options:
- `-s, --symbol`: Stock symbols, comma-separated (default: '600000')
- `-a, --action`: Operation type (daily, minute, fzline) (default: 'bars')
- `-m, --market`: Market type (std, ext) (default: 'std')
- `-o, --output`: Output directory (default: 'bundle')
- `-e, --extension`: Output file format (default: 'csv')
- `-h, --help`: Show help information

Example:
```
mootdx bundle -s 600036,000001 -a daily -o portfolio_data
```

Sources: [mootdx/__main__.py:155-189]()

## Python API

The Python API allows developers to integrate mootdx functionality directly into their applications by importing the relevant modules.

### Core API Components

```mermaid
classDiagram
    class "Quotes" {
        +factory(market, **kwargs): QuotesClient
    }
    
    class "Reader" {
        +factory(market, tdxdir, **kwargs): ReaderClient
    }
    
    class "Affair" {
        +files(): list
        +fetch(downdir, filename): str
        +parse(downdir, filename): DataFrame
    }
    
    class "QuotesClient" {
        +bars(symbol, frequency, offset): DataFrame
        +index(symbol, frequency): DataFrame
        +minute(symbol): DataFrame
        +minutes(symbol, date): DataFrame
        +get_k_data(symbol, adjust): DataFrame
    }
    
    class "ReaderClient" {
        +daily(symbol): DataFrame
        +minute(symbol): DataFrame
        +fzline(symbol): DataFrame
    }
    
    "Quotes" ..> "QuotesClient" : creates
    "Reader" ..> "ReaderClient" : creates
```

Sources: [README.md:62-112](), [sample/basic_quotes.py:1-29]()

### Factory Pattern Usage

Both the Quotes and Reader APIs implement a factory pattern for creating client instances based on the market type:

```python
# For standard market quotes (stocks)
quotes_client = Quotes.factory(market='std')

# For extended market quotes (futures, gold, etc.)
ext_quotes_client = Quotes.factory(market='ext')

# For standard market reader with custom TDX directory
reader_client = Reader.factory(market='std', tdxdir='/path/to/tdx')
```

This pattern allows the library to provide a unified interface while internally handling the differences between market types.

Sources: [README.md:62-79](), [sample/basic_quotes.py:3-4]()

### Quotes API Usage

The Quotes module provides real-time market data from TDX servers:

```python
from mootdx.quotes import Quotes

# Create a client with options
client = Quotes.factory(
    market='std',          # Market type: 'std' or 'ext'
    multithread=True,      # Use multithreading for better performance
    heartbeat=True,        # Enable heartbeat to maintain connection
    quiet=True             # Suppress log output
)

# Get K-line data with frequency parameter
# Frequency values: 9=daily, 8=minute, 0=5-minute
bars = client.bars(symbol='600036', frequency=9, offset=10)

# Get index data
index_data = client.index(symbol='000001', frequency=9)

# Get minute-level data
minute_data = client.minute(symbol='000001')

# Get adjusted price data (qfq=forward adjusted, hfq=backward adjusted)
adjusted_data = client.get_k_data('600036', adjust='qfq')
```

Sources: [README.md:81-97](), [sample/basic_quotes.py:1-29]()

### Reader API Usage

The Reader module reads local TDX data files:

```python
from mootdx.reader import Reader

# Create a reader with specific market and TDX directory
reader = Reader.factory(market='std', tdxdir='C:/new_tdx')

# Read daily data
daily_data = reader.daily(symbol='600036')

# Read minute data
minute_data = reader.minute(symbol='600036')

# Read time-series data
fzline_data = reader.fzline(symbol='600036')
```

Sources: [README.md:62-79]()

### Financial Data API Usage

The Affair module handles financial data files:

```python
from mootdx.affair import Affair

# Get list of available remote files
files = Affair.files()

# Download a specific file
Affair.fetch(downdir='tmp', filename='gpcw19960630.zip')

# Download all files
Affair.fetch(downdir='tmp')

# Parse a downloaded file
data = Affair.parse(downdir='tmp', filename='gpcw19960630.zip')
```

Sources: [README.md:99-112]()

## Interface Logging

Both interfaces use a shared logging system through the `mootdx.logger` module, which provides consistent log formatting and control.

```python
from mootdx.logger import logger

# Log levels available
logger.setLevel(logging.DEBUG)  # For verbose output
logger.setLevel(logging.INFO)   # For normal information
logger.setLevel(logging.WARNING)  # For warnings only
```

Sources: [mootdx/logger.py:1-11](), [mootdx/__main__.py:84-89](), [mootdx/__main__.py:109-114]()

## Data Output Formats

Both interfaces support multiple data output formats:

- CSV
- HDF5
- Excel
- JSON

The CLI uses the `to_file()` utility to handle file output, which automatically detects the appropriate format based on file extension.

Sources: [mootdx/__main__.py:51-52](), [mootdx/__main__.py:71-72](), [mootdx/__main__.py:134](), [mootdx/__main__.py:149](), [mootdx/__main__.py:184]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/fields.md](docs/api/fields.md)
- [docs/index.md](docs/index.md)
- [docs/quick.md](docs/quick.md)
- [mootdx/__main__.py](mootdx/__main__.py)
- [mootdx/logger.py](mootdx/logger.py)

</details>



## Purpose and Scope

This document provides detailed information about the Command Line Interface (CLI) for MooTDX, explaining how to use the various commands and options for accessing TDX (通达信) financial data through the terminal. For information about the programmatic Python API interface, see [Python API](#3.2).

## CLI Structure Overview

The MooTDX CLI provides commands for accessing market quotes, reading local files, selecting optimal servers, downloading financial data, and batch downloading market data.

```mermaid
graph LR
    subgraph "MooTDX CLI Commands"
        entry["`mootdx`"] --> quotes["`quotes`"]
        entry --> reader["`reader`"]
        entry --> bestip["`bestip`"]
        entry --> affair["`affair`"]
        entry --> bundle["`bundle`"]
    end
    
    quotes --> |"Access online quotes"| quotes_desc["`Retrieve real-time\nmarket data`"]
    reader --> |"Read local data"| reader_desc["`Process local TDX files`"]
    bestip --> |"Select servers"| bestip_desc["`Find fastest TDX servers`"]
    affair --> |"Financial data"| affair_desc["`Download & parse\nfinancial files`"]
    bundle --> |"Batch download"| bundle_desc["`Download data for\nmultiple symbols`"]
```

Sources: [mootdx/__main__.py:21-27](), [mootdx/__main__.py:28-54](), [mootdx/__main__.py:57-74](), [mootdx/__main__.py:77-94](), [mootdx/__main__.py:97-152](), [mootdx/__main__.py:155-189]()

## Installation Requirements

The CLI functionality requires additional dependencies beyond the core MooTDX package. To use the command line interface, you need to install the CLI extras:

```bash
pip install "mootdx[cli]"
```

If these dependencies are missing, you'll receive a warning message when trying to use the CLI.

Sources: [mootdx/__main__.py:11-18]()

## Common Command Structure

All MooTDX commands follow this general structure:

```bash
python -m mootdx [command] [options]
```

The CLI also supports version display and help:

```bash
# Display version information
python -m mootdx -V

# Display help information
python -m mootdx -h
```

Sources: [mootdx/__main__.py:21-25]()

## CLI Commands

### quotes

The `quotes` command retrieves stock online market data from TDX servers.

#### Syntax

```bash
python -m mootdx quotes [options]
```

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `-s`, `--symbol` | Stock code/symbol | 600000 |
| `-a`, `--action` | Data type (bars/daily/minute/fzline) | bars |
| `-m`, `--market` | Market type (std/ext) | std |
| `-o`, `--output` | Output file path (optional) | None |

#### Examples

```bash
# Get default data (bars) for stock 600036
python -m mootdx quotes -s 600036

# Get daily data for stock 000001 and save to CSV
python -m mootdx quotes -s 000001 -a daily -o data.csv

# Get 5-minute data from extended market
python -m mootdx quotes -s 600000 -a fzline -m ext
```

Sources: [mootdx/__main__.py:28-54]()

### reader

The `reader` command processes local TDX data files stored on your computer.

#### Syntax

```bash
python -m mootdx reader [options]
```

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `-d`, `--tdxdir` | TDX data directory | C:/new_tdx |
| `-s`, `--symbol` | Stock code/symbol | 600000 |
| `-a`, `--action` | Data type (daily/minute/fzline) | daily |
| `-m`, `--market` | Market type (std/ext) | std |
| `-o`, `--output` | Output file path (optional) | None |

#### Examples

```bash
# Read daily data for stock 600036 from local files
python -m mootdx reader -s 600036 -d D:/tdx

# Read 1-minute data and save to CSV
python -m mootdx reader -s 000001 -a minute -o data.csv

# Read 5-minute data from extended market
python -m mootdx reader -s 000001 -a fzline -m ext
```

Sources: [mootdx/__main__.py:57-74]()

### bestip

The `bestip` command tests available TDX servers and selects the fastest ones. The optimal server information is saved to the configuration file.

#### Syntax

```bash
python -m mootdx bestip [options]
```

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `-l`, `--limit` | Number of best servers to display | 5 |
| `-v`, `--verbose` | Verbose mode (use multiple v's for more detail) | False |

#### Examples

```bash
# Find the best 5 servers
python -m mootdx bestip

# Find the best 10 servers with detailed output
python -m mootdx bestip -l 10 -vv
```

Sources: [mootdx/__main__.py:77-94]()

### affair

The `affair` command manages financial data files, allowing you to list, download, and parse financial reports and data.

#### Syntax

```bash
python -m mootdx affair [options]
```

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `-p`, `--parse` | Parse a specific financial file | None |
| `-f`, `--fetch` | Download a specific financial file | None |
| `-a`, `--downall` | Download all financial files | False |
| `-o`, `--output` | Output file path for parsed data | None |
| `-d`, `--downdir` | Directory for downloaded files | output |
| `-l`, `--listfile` | Display all available financial files | False |
| `-v`, `--verbose` | Verbose mode | False |

#### Examples

```bash
# List all available financial files
python -m mootdx affair -l

# Download a specific financial file
python -m mootdx affair -f gpcw20191231.zip -d data

# Download all financial files
python -m mootdx affair -a -d data

# Parse a downloaded financial file
python -m mootdx affair -p gpcw20191231.zip -d data -o result.csv
```

Sources: [mootdx/__main__.py:97-152]()

### bundle

The `bundle` command batch downloads market data for multiple stocks.

#### Syntax

```bash
python -m mootdx bundle [options]
```

#### Options

| Option | Description | Default |
|--------|-------------|---------|
| `-o`, `--output` | Output directory | bundle |
| `-s`, `--symbol` | Stock symbols (comma-separated) | 600000 |
| `-a`, `--action` | Data type (bars/daily/minute/fzline) | bars |
| `-m`, `--market` | Market type (std/ext) | std |
| `-e`, `--extension` | Output file format | csv |

#### Examples

```bash
# Download daily data for multiple stocks
python -m mootdx bundle -s 600036,000001,601318 -a daily -o data

# Download 1-minute data for a stock and save as JSON
python -m mootdx bundle -s 000001 -a minute -e json -o data
```

Sources: [mootdx/__main__.py:155-189]()

## Data Flow

The following diagram illustrates the data flow when using the MooTDX CLI commands:

```mermaid
flowchart LR
    subgraph "User Input"
        cli["CLI Commands"]
        params["Command Parameters"]
    end
    
    subgraph "Core Processing"
        quotes_mod["Quotes Module"]
        reader_mod["Reader Module"]
        server_mod["Server Selection"]
        affair_mod["Financial Data Module"]
    end
    
    subgraph "Data Sources"
        tdx_servers["TDX Servers"]
        local_files["Local TDX Files"]
        financial_servers["Financial Data Servers"]
    end
    
    subgraph "Output"
        console["Console Output"]
        data_files["Data Files"]
    end
    
    cli --> |"Command selection"| params
    params --> |"quotes"| quotes_mod
    params --> |"reader"| reader_mod
    params --> |"bestip"| server_mod
    params --> |"affair"| affair_mod
    params --> |"bundle"| quotes_mod
    
    quotes_mod --> |"Query data"| tdx_servers
    reader_mod --> |"Read data"| local_files
    server_mod --> |"Test servers"| tdx_servers
    affair_mod --> |"Download/parse"| financial_servers
    
    quotes_mod --> |"Format results"| console
    quotes_mod --> |"-o option"| data_files
    reader_mod --> |"Format results"| console
    reader_mod --> |"-o option"| data_files
    server_mod --> |"Show best servers"| console
    affair_mod --> |"List/show data"| console
    affair_mod --> |"-o option"| data_files
```

Sources: [mootdx/__main__.py:28-189]()

## Command Implementation Details

The following diagram shows how CLI commands relate to the actual implementation in the code:

```mermaid
classDiagram
    class entry{
        +quotes()
        +reader()
        +server()
        +affair()
        +bundle()
    }
    
    class quotes{
        +symbol: str
        +action: str
        +market: str
        +output: str
        +Quotes.factory()
    }
    
    class reader{
        +symbol: str
        +action: str
        +market: str
        +tdxdir: str
        +output: str
        +Reader.factory()
    }
    
    class server{
        +limit: int
        +verbose: bool
        +bestip()
    }
    
    class affair{
        +parse: str
        +fetch: str
        +downall: bool
        +output: str
        +downdir: str
        +listfile: bool
        +verbose: bool
        +Affair.files()
        +Affair.fetch()
        +Affair.parse()
    }
    
    class bundle{
        +symbol: str
        +action: str
        +market: str
        +output: str
        +extension: str
        +Quotes.factory()
    }
    
    entry --> quotes
    entry --> reader
    entry --> server
    entry --> affair
    entry --> bundle
```

Sources: [mootdx/__main__.py:28-189]()

## Output Formats

The MooTDX CLI supports multiple output formats when using the `-o` option with the `quotes`, `reader`, `affair`, and `bundle` commands:

- CSV: `.csv`
- HDF5: `.h5`
- Excel: `.xlsx`
- JSON: `.json`

The format is determined by the file extension of the output file path provided.

Sources: [mootdx/__main__.py:51](), [mootdx/__main__.py:71](), [mootdx/__main__.py:149](), [mootdx/__main__.py:184]()

## Logging and Verbosity

The MooTDX CLI uses a logging system to provide feedback. When using the `-v` or `-vv` options with commands like `bestip` and `affair`, you'll get more detailed information about the operations.

Sources: [mootdx/__main__.py:84-89](), [mootdx/__main__.py:109-114](), [mootdx/logger.py:1-11]()

## Common Workflows

### Finding the Best Server and Downloading Data

```bash
# Step 1: Find and configure the best server
python -m mootdx bestip -l 5

# Step 2: Download data for a specific stock
python -m mootdx quotes -s 600036 -a daily -o 600036_daily.csv
```

### Processing Financial Reports

```bash
# Step 1: List available financial files
python -m mootdx affair -l

# Step 2: Download a specific report
python -m mootdx affair -f gpcw20191231.zip -d financial_data

# Step 3: Parse the report to a structured format
python -m mootdx affair -p gpcw20191231.zip -d financial_data -o gpcw20191231.csv
```

### Batch Processing Multiple Stocks

```bash
# Download daily data for multiple key stocks
python -m mootdx bundle -s 600036,601318,000001,000651 -a daily -o portfolio_data -e csv
```

Sources: [mootdx/__main__.py:28-189]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/api/affair.md](docs/api/affair.md)
- [docs/api/fields.md](docs/api/fields.md)
- [docs/api/quote2.md](docs/api/quote2.md)
- [docs/api/reader.md](docs/api/reader.md)
- [docs/index.md](docs/index.md)
- [docs/quick.md](docs/quick.md)
- [sample/basic_quotes.py](sample/basic_quotes.py)

</details>



The Python API provides a programmatic interface for developers to integrate mootdx functionality into their applications. This page documents the key classes and methods that allow you to access and process TDX (通达信) financial data through Python code. For information about the command-line interface, see [Command Line Interface](#3.1).

## API Overview

The mootdx Python API is organized around three primary modules that handle different aspects of financial data:

1. **Quotes Module** - Access real-time market data from TDX servers
2. **Reader Module** - Read local TDX data files (daily, minute, time-series)
3. **Financial Module** - Download and parse financial report data

```mermaid
classDiagram
    class "Python Application" {
    }
    
    class "Quotes" {
        +factory(market, **kwargs)
    }
    
    class "Reader" {
        +factory(market, **kwargs)
    }
    
    class "Affair" {
        +files()
        +fetch()
        +parse()
    }
    
    class "QuotesClient" {
        +bars()
        +minute()
        +index()
        +get_k_data()
    }
    
    class "ReaderClient" {
        +daily()
        +minute()
        +fzline()
        +block()
    }
    
    "Python Application" --> "Quotes" : uses
    "Python Application" --> "Reader" : uses
    "Python Application" --> "Affair" : uses
    "Quotes" --> "QuotesClient" : creates
    "Reader" --> "ReaderClient" : creates
```

Sources: [README.md:60-112](), [docs/index.md:29-32](), [docs/quick.md:9-63]()

## Factory Pattern

The API uses a factory pattern for creating clients to access different types of market data. This allows for a consistent interface while handling different market types (standard and extended).

```mermaid
flowchart LR
    subgraph "API Entry Points"
        q["Quotes.factory()"]
        r["Reader.factory()"]
    end
    
    subgraph "Client Instances"
        std_q["Standard Market Quotes Client"]
        ext_q["Extended Market Quotes Client"]
        std_r["Standard Market Reader Client"]
        ext_r["Extended Market Reader Client"]
    end
    
    q --> |"market='std'"| std_q
    q --> |"market='ext'"| ext_q
    r --> |"market='std'"| std_r
    r --> |"market='ext'"| ext_r
```

Sources: [README.md:64-97](), [docs/quick.md:9-27](), [sample/basic_quotes.py:1-4]()

## Quotes API

The Quotes API provides access to real-time market data from TDX servers. It supports both standard market (stocks) and extended market (futures, commodities).

### Creating a Quotes Client

```python
from mootdx.quotes import Quotes

# Standard market client
std_client = Quotes.factory(market='std', multithread=True, heartbeat=True)

# Extended market client (note: currently not functioning)
ext_client = Quotes.factory(market='ext')
```

Common parameters for `Quotes.factory()`:
- `market`: 'std' for standard market, 'ext' for extended market
- `multithread`: Boolean, enables multi-threading for faster data retrieval
- `heartbeat`: Boolean, enables heartbeat to maintain connection
- `bestip`: Boolean, automatically selects the fastest server
- `timeout`: Connection timeout in seconds

### Key Methods

| Method | Description | Common Parameters |
|--------|-------------|-------------------|
| `bars()` | Get K-line bar data | symbol, frequency, offset |
| `index()` | Get index data | symbol, frequency |
| `minute()` | Get minute-level data | symbol |
| `get_k_data()` | Get K-line data with optional adjustments | symbol, adjust |

### Example Usage

```python
# Get k-line data
k_data = client.bars(symbol='600036', frequency=9, offset=10)

# Get index data
index_data = client.index(symbol='000001', frequency=9)

# Get minute data
minute_data = client.minute(symbol='000001')

# Get price-adjusted data
adjusted_data = client.get_k_data('600036', adjust='qfq')
```

Sources: [README.md:81-97](), [docs/quick.md:29-47](), [sample/basic_quotes.py:1-29](), [docs/api/quote2.md:1-188]()

## Reader API

The Reader API provides tools for reading local TDX data files, such as daily bars, minute bars, and time-series data.

### Creating a Reader Client

```python
from mootdx.reader import Reader

# Standard market reader
std_reader = Reader.factory(market='std', tdxdir='C:/new_tdx')

# Extended market reader
ext_reader = Reader.factory(market='ext', tdxdir='C:/new_tdx')
```

Common parameters for `Reader.factory()`:
- `market`: 'std' for standard market, 'ext' for extended market
- `tdxdir`: Directory path where TDX data files are stored

### Key Methods

| Method | Description | Common Parameters |
|--------|-------------|-------------------|
| `daily()` | Read daily K-line data | symbol |
| `minute()` | Read minute K-line data | symbol, suffix |
| `fzline()` | Read time-series data | symbol |
| `block()` | Read block/sector information | symbol, group |
| `block_new()` | Read custom blocks | group, name, symbol |

### Example Usage

```python
# Read daily data
daily_data = reader.daily(symbol='600036')

# Read 1-minute data
minute_data = reader.minute(symbol='600036', suffix='1')

# Read 5-minute data
fzline_data = reader.fzline(symbol='600036')

# Read block data
block_data = reader.block(symbol='block_zs', group=True)
```

Sources: [README.md:62-79](), [docs/quick.md:9-27](), [docs/api/reader.md:1-112]()

## Financial Data API (Affair)

The Affair API provides access to financial report data, allowing you to list, download, and parse financial data files.

### Key Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `files()` | List available financial data files | None |
| `fetch()` | Download financial data files | downdir, filename |
| `parse()` | Parse downloaded financial data files | downdir, filename |

### Example Usage

```python
from mootdx.affair import Affair

# List available financial files
files = Affair.files()

# Download a specific file
Affair.fetch(downdir='tmp', filename='gpcw19960630.zip')

# Download all financial files
Affair.fetch(downdir='tmp')

# Parse a downloaded file
data = Affair.parse(downdir='tmp', filename='gpcw19960630.zip')

# Save to CSV or Excel
data.to_csv('financial_data.csv')
data.to_excel('financial_data.xls')
```

Sources: [README.md:99-112](), [docs/quick.md:49-63](), [docs/api/affair.md:1-76]()

## Data Flow

The following diagram illustrates how data flows through the mootdx Python API:

```mermaid
flowchart TD
    subgraph "Data Sources"
        tdx_servers["TDX Servers"]
        tdx_files["Local TDX Files"]
        financial_servers["Financial Data Servers"]
    end
    
    subgraph "API Layer"
        quotes["Quotes API"]
        reader["Reader API"]
        affair["Affair API"]
    end
    
    subgraph "Output"
        dataframe["Pandas DataFrame"]
        export["Export (CSV, Excel, etc.)"]
    end
    
    tdx_servers --> quotes
    tdx_files --> reader
    financial_servers --> affair
    
    quotes --> dataframe
    reader --> dataframe
    affair --> dataframe
    
    dataframe --> export
```

Sources: [README.md:60-112](), [docs/api/reader.md:1-112](), [docs/api/affair.md:1-76](), [docs/api/quote2.md:1-188]()

## Common Parameters and Constants

### Market Types
- `'std'`: Standard market (stocks)
- `'ext'`: Extended market (futures, commodities)

### K-line Frequencies

The `frequency` parameter in methods like `bars()` and `index()` accepts values from the `mootdx.consts` module:

| Constant | Value | Description |
|----------|-------|-------------|
| KLINE_TYPE_5MIN | 0 | 5-minute K-line |
| KLINE_TYPE_15MIN | 1 | 15-minute K-line |
| KLINE_TYPE_30MIN | 2 | 30-minute K-line |
| KLINE_TYPE_HOUR | 3 | 1-hour K-line |
| KLINE_TYPE_DAILY | 4 | Daily K-line |
| KLINE_TYPE_WEEKLY | 5 | Weekly K-line |
| KLINE_TYPE_MONTHLY | 6 | Monthly K-line |
| KLINE_TYPE_EXHOUR | 7 | Extended hour K-line |
| KLINE_TYPE_EXDAY | 8 | Extended day K-line |
| KLINE_TYPE_1MIN | 9 | 1-minute K-line |

### Price Adjustment Types

The `adjust` parameter in `get_k_data()` accepts the following values:
- `None`: No adjustment
- `'qfq'`: Forward adjustment
- `'hfq'`: Backward adjustment

Sources: [sample/basic_quotes.py:28-29](), [docs/api/quote2.md:114-119]()

## API Integration Architecture

The following diagram shows how the Python API integrates with the overall mootdx system:

```mermaid
flowchart TB
    subgraph "User Interfaces"
        cli["Command Line Interface"]
        api["Python API"]
    end
    
    subgraph "Core Components"
        quotes_module["Quotes Module"]
        reader_module["Reader Module"]
        financial_module["Financial Module"]
        server_module["Server Module"]
        adjust["Adjustment Tools"]
    end
    
    subgraph "Support Systems"
        config["Configuration System"]
        utils["Utilities"]
        holiday["Holiday Calendar"]
    end
    
    api --> |"Quotes.factory()"| quotes_module
    api --> |"Reader.factory()"| reader_module
    api --> |"Affair methods"| financial_module
    
    quotes_module --> server_module
    quotes_module --> adjust
    
    quotes_module --> config
    reader_module --> config
    financial_module --> config
    
    quotes_module --> utils
    reader_module --> utils
    financial_module --> utils
    
    utils --> holiday
```

Sources: [README.md:60-112]()

---

# Page: Supplementary Features

# Supplementary Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mootdx/tools/DownloadTDXCaiWu.py](mootdx/tools/DownloadTDXCaiWu.py)
- [mootdx/utils/demjson.py](mootdx/utils/demjson.py)
- [mootdx/utils/factor.py](mootdx/utils/factor.py)
- [mootdx/utils/holiday.py](mootdx/utils/holiday.py)
- [mootdx/utils/pandas_cache.py](mootdx/utils/pandas_cache.py)
- [mootdx/utils/timer.py](mootdx/utils/timer.py)
- [tests/quotes/test_quotes_std.py](tests/quotes/test_quotes_std.py)
- [tests/utils/test_holiday.py](tests/utils/test_holiday.py)

</details>



This page documents the additional utilities and helper components in mootdx that support the core functionality of accessing and processing TDX (通达信) financial data. These supplementary features enhance the system with capabilities like trading calendar management, data caching, adjustment factor processing, and performance measurement tools. For information about core components like Quotes and Reader modules, see [Core Components](#2).

## Trading Calendar Management

The holiday calendar subsystem provides functionality to check trading holidays in different markets, which is essential for financial data analysis and trading applications.

```mermaid
flowchart TD
    subgraph "Holiday Functions"
        holiday["holiday()"] --> _holiday["_holiday()"]
        holiday_["holiday_()"] --> holiday
        holiday2["holiday2()"] --> holidays["holidays()"]
    end
    
    subgraph "Data Sources"
        sina["Sina Finance API"]
        tdx["TDX Website"]
    end
    
    subgraph "Caching"
        file_cache["@file_cache decorator"]
    end
    
    _holiday --> tdx
    holidays --> sina
    _holiday --> file_cache
    holidays --> file_cache
```

The holiday calendar system offers several functions:

- `holiday(date, format_, country, result)`: Checks if a date is a holiday in the specified country
- `holidays()`: Returns a DataFrame with all holiday dates retrieved from Sina Finance API
- `holiday2(date)`: Alternative implementation focusing on historical trading data

The system implements caching with a default 24-hour refresh time to avoid repeatedly fetching data from external sources. It requires the optional `py_mini_racer` package to parse JavaScript responses from the Sina Finance API.

Sources: [mootdx/utils/holiday.py:1-141]()

## Adjustment Factor System

The factor module provides functionality for retrieving stock adjustment factors (复权因子) necessary for calculating adjusted historical prices that account for stock splits, dividends, and other corporate actions.

```mermaid
flowchart LR
    subgraph "User Interface"
        client["Client Code"]
    end

    subgraph "Factor Processing"
        fq_factor["fq_factor(symbol, method)"]
    end

    subgraph "Caching System"
        file_cache["@file_cache decorator"]
    end

    subgraph "Data Source"
        sina["Sina Finance API"]
    end

    client --> fq_factor
    fq_factor --> file_cache
    file_cache -->|"Cache Miss"| sina
    file_cache -->|"Cache Hit"| client
```

The adjustment factor system:

1. Takes a stock symbol and adjustment method (`qfq` for forward adjustment or `hfq` for backward adjustment)
2. Cleans the symbol and determines the market (SH/SZ/BJ)
3. Checks if data is already cached locally
4. If needed, retrieves data from Sina Finance API
5. Returns a pandas DataFrame with dates and adjustment factors

The results are cached for 24 hours by default to improve performance for repeated queries.

Sources: [mootdx/utils/factor.py:1-41]()

## Data Caching System

Mootdx implements multiple caching strategies to improve performance, especially for expensive pandas DataFrame operations that are common in financial data analysis.

```mermaid
flowchart TD
    subgraph "Caching Decorators"
        file_cache["@file_cache\n(Core caching)"]
        pd_cache["@pd_cache\n(DataFrame-specific)"]
    end

    subgraph "Cache Management"
        file_expired["file_expired()\nChecks expiration"]
        pd_cached_delete["pd_cached_delete()\nClears cache"]
    end

    subgraph "Cache Storage"
        disk["Local Disk Cache"]
    end

    file_cache --> file_expired
    pd_cache --> file_expired
    file_expired --> disk
    pd_cached_delete --> disk
```

The caching system includes:

- `file_cache`: A general-purpose decorator used throughout mootdx for caching results to disk
- `pd_cache`: A specialized decorator for pandas DataFrames that hashes function code and arguments
- `file_expired`: Determines if cached files have expired based on creation time
- `pd_cached_delete`: Utility to clear cached DataFrame files

This caching system significantly improves performance when repeatedly accessing the same financial data, which is common in backtesting and analysis scenarios.

Sources: [mootdx/utils/pandas_cache.py:1-96]()

## Performance Measurement

Mootdx includes tools for measuring function execution time, which is valuable for performance optimization and identifying bottlenecks.

```mermaid
flowchart LR
    subgraph "Timer Utilities"
        timeit["@timeit decorator"]
    end

    subgraph "Execution Flow"
        start["Record Start Time"] --> execute["Execute Function"]
        execute --> end["Record End Time"]
        end --> calc["Calculate Duration"]
        calc --> format["Format Output"]
        format --> display["Display Results"]
    end

    timeit --> start
    display --> return["Return Original Result"]
```

The `timeit` decorator:

1. Records function start time
2. Executes the original function
3. Measures execution duration
4. Automatically formats results in milliseconds or seconds
5. Displays performance information
6. Returns the original function result

This simple utility helps monitor the performance of critical functions and identify areas for optimization.

Sources: [mootdx/utils/timer.py:1-34]()

## Financial Data Downloader

The TDX Financial Data Downloader provides a way to efficiently download and manage financial data files from TDX servers.

```mermaid
flowchart TD
    subgraph "Download Process"
        run["run()"] --> download_hash["download_cw_hashlist()"]
        download_hash --> download_due["download_due_cw()"]
        download_due --> |"Updates needed"| download_items["download_cw_items()"]
        download_items --> copy_right["copy_right_cw_to_tdx()"]
    end

    subgraph "Verification"
        check_hashlist["check_hashlist()"]
        checksum["checksum()"]
    end

    subgraph "Sources and Destinations"
        tdx_servers["TDX Servers"]
        temp_dir["Temporary Directory"]
        tdx_dir["TDX Main Directory"]
    end

    download_hash --> tdx_servers
    download_due --> check_hashlist
    check_hashlist --> checksum
    download_items --> tdx_servers
    download_items --> temp_dir
    copy_right --> tdx_dir
```

The TDX Financial Data Downloader features:

- Downloads hash lists to determine which files need updating
- Uses multithreading for parallel downloads (10 worker threads by default)
- Validates downloaded files using MD5 checksums
- Only copies verified files to the TDX directory structure
- Provides progress reporting during downloads

This tool helps maintain an up-to-date local copy of TDX financial data files for offline analysis.

Sources: [mootdx/tools/DownloadTDXCaiWu.py:1-216]()

## Integration with Core Components

The supplementary features integrate with mootdx's core components to create a complete financial data processing pipeline.

```mermaid
flowchart TD
    subgraph "Core Components"
        quotes["Quotes Module"]
        reader["Reader Module"]
        financial["Financial Module"]
        server["Server Module"]
    end
    
    subgraph "Supplementary Features"
        holiday["Holiday Calendar"]
        cache["Caching System"]
        timer["Performance Measurement"]
        factor["Adjustment Factors"]
        downloader["Data Downloader"]
    end
    
    quotes --> factor
    quotes --> cache
    quotes --> holiday
    reader --> cache
    financial --> cache
    financial --> downloader
    server --> timer
    factor --> cache
    holiday --> cache
```

Key integration points:

- **Quotes Module**: Uses adjustment factors and holiday calendar to provide accurate price data
- **Reader Module**: Employs caching for optimized file reading
- **Financial Module**: Uses the data downloader and caching system
- **Server Module**: Leverages performance measurement to select fastest TDX servers

Sources: [mootdx/utils/holiday.py:1-141](), [mootdx/utils/factor.py:1-41](), [mootdx/utils/pandas_cache.py:1-96](), [mootdx/utils/timer.py:1-34](), [tests/quotes/test_quotes_std.py:1-133]()

## Usage Examples

### Holiday Calendar

```python
from mootdx.utils.holiday import holiday, holidays

# Check if a specific date is a trading holiday in China
is_holiday = holiday('2022-01-31')
print(f"Is 2022-01-31 a holiday? {is_holiday}")

# Check with custom date format and different country
is_holiday = holiday('20220131', '%Y%m%d', country='美国')
print(f"Is 2022-01-31 a holiday in US? {is_holiday}")

# Get all trading holidays as a DataFrame
all_holidays = holidays()
```

### Adjustment Factors

```python
from mootdx.utils.factor import fq_factor

# Get forward adjustment factors for a stock
factors = fq_factor('600036', 'qfq')
print(factors.head())

# Get backward adjustment factors
factors_hfq = fq_factor('000001', 'hfq')
```

### Caching System

```python
from mootdx.utils.pandas_cache import pd_cache, pd_cached_delete
import pandas as pd

@pd_cache(expired=3600)  # Cache for 1 hour
def load_large_dataset():
    # This operation will only execute when cache is expired
    return pd.read_csv('large_file.csv')

# First call executes the function
data = load_large_dataset()

# Subsequent calls within the hour will use cached result
data = load_large_dataset()

# Clear the cache when needed
pd_cached_delete()
```

### Performance Measurement

```python
from mootdx.utils.timer import timeit

@timeit
def process_data():
    # Some time-consuming operation
    import time
    time.sleep(1.5)
    return "Data processed"

# The execution time will be automatically printed
result = process_data()
```

## Summary

The supplementary features of mootdx provide essential utilities that support the system's main functionality of accessing and processing TDX financial data:

| Feature | Purpose | Key Components |
|---------|---------|----------------|
| Holiday Calendar | Identify trading/non-trading days | `holiday()`, `holidays()` |
| Adjustment Factors | Price adjustment for corporate actions | `fq_factor()` |
| Caching System | Performance optimization | `file_cache`, `pd_cache` |
| Performance Measurement | Execution time monitoring | `timeit` decorator |
| Financial Data Downloader | TDX data file management | `DownloadTDXCaiWu` class |

These features create a robust framework for financial data analysis that handles real-world requirements such as accurate historical pricing, performance optimization, and efficient data management.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mootdx/tools/DownloadTDXCaiWu.py](mootdx/tools/DownloadTDXCaiWu.py)
- [mootdx/utils/demjson.py](mootdx/utils/demjson.py)
- [mootdx/utils/factor.py](mootdx/utils/factor.py)
- [mootdx/utils/holiday.py](mootdx/utils/holiday.py)
- [mootdx/utils/pandas_cache.py](mootdx/utils/pandas_cache.py)
- [mootdx/utils/timer.py](mootdx/utils/timer.py)
- [tests/quotes/test_quotes_std.py](tests/quotes/test_quotes_std.py)
- [tests/utils/test_holiday.py](tests/utils/test_holiday.py)
- [tests/utils/test_utils.py](tests/utils/test_utils.py)

</details>



The Utilities module in MooTDX provides a collection of supplementary functions that support the core functionality of the library. These utilities handle common tasks like identifying stock markets, managing configuration paths, processing holiday calendars, caching data, and timing function execution. This page documents the various utility functions available in MooTDX and how they can be used to enhance your financial data processing workflows.

## Overview of Utilities

MooTDX's utility functions are organized into several categories:

- **General Utilities**: Functions for stock market identification, configuration path management, and data conversion
- **Holiday Calendar**: Functions for checking trading holidays in different markets
- **Caching**: Utilities for caching data to improve performance
- **Timing**: Tools for measuring function execution time
- **Adjustment Factors**: Utilities for retrieving adjustment factors for stocks

```mermaid
graph TD
    subgraph "MooTDX Utilities"
        general["General Utilities"]
        holiday["Holiday Calendar"]
        caching["Caching Utilities"]
        timing["Timing Utilities"]
        factor["Adjustment Factors"]
    end
    
    subgraph "Dependent Modules"
        quotes["Quotes Module"]
        reader["Reader Module"]
        financial["Financial Module"]
    end
    
    quotes --> general
    quotes --> holiday
    quotes --> factor
    
    reader --> general
    reader --> caching
    
    financial --> general
    financial --> caching
    
    general --> caching
    holiday --> caching
```

Sources: [mootdx/utils/holiday.py](), [mootdx/utils/factor.py](), [mootdx/utils/timer.py](), [mootdx/utils/pandas_cache.py]()

## General Utilities

### Configuration Path Management

The configuration path management utilities help locate and manage configuration files across different operating systems.

```python
from mootdx.utils import get_config_path

# Get the path to a configuration file
config_path = get_config_path('config.json')
```

The `get_config_path` function determines the appropriate location for configuration files based on the operating system:
- **Windows**: `C:\Users\<username>\.mootdx\`
- **macOS**: `/Users/<username>/.mootdx/`
- **Linux**: `/home/<username>/.mootdx/`

Sources: [tests/utils/test_utils.py:50-67]()

### Stock Market Identification

The `get_stock_market` function identifies which market a stock belongs to based on its symbol.

```python
from mootdx.utils import get_stock_market
from mootdx.consts import MARKET_SH, MARKET_SZ, MARKET_BJ

# Determine the market for a stock symbol
market = get_stock_market('600036')  # Returns MARKET_SH (Shanghai)
market = get_stock_market('000001')  # Returns MARKET_SZ (Shenzhen)
market = get_stock_market('430090')  # Returns MARKET_BJ (Beijing)
```

The function can also return the market as a string:

```python
market_str = get_stock_market('600036', string=True)  # Returns 'sh'
```

This utility is crucial for many operations in MooTDX where the market needs to be specified.

Sources: [tests/utils/test_utils.py:14-24](), [mootdx/utils/factor.py:7-12]()

### Data Conversion

The `to_data` function converts various data structures to pandas DataFrames:

```python
from mootdx.utils import to_data

# Convert dict to DataFrame
df = to_data({'abc': 123})

# Convert list of dicts to DataFrame
df = to_data([{'aa': 'aa'}])

# Returns empty DataFrame for invalid inputs
empty_df = to_data(None)
```

This function is used throughout MooTDX to standardize data handling and ensure consistent return types.

Sources: [tests/utils/test_utils.py:35-47]()

### File Utilities

MooTDX includes a `md5sum` function for calculating MD5 checksums of files:

```python
from mootdx.utils import md5sum

# Calculate MD5 checksum of a file
checksum = md5sum('path/to/file')
```

Sources: [tests/utils/test_utils.py:27-33]()

## Holiday Calendar

The holiday calendar utilities help determine whether a given date is a trading holiday in a specific market.

```mermaid
flowchart TD
    start["holiday() Function"]
    date_check["Parse Date"]
    country_check["Check Country"]
    fetch_data["Fetch Holiday Data"]
    cache["File Cache"]
    remote["Remote API"]
    weekend_check["Check Weekend"]
    result["Return Result"]
    
    start --> date_check
    date_check --> country_check
    country_check --> fetch_data
    fetch_data --> |"@file_cache"| cache
    cache --> |"Cache Miss"| remote
    remote --> cache
    cache --> weekend_check
    weekend_check --> result
```

The holiday calendar can be accessed through several functions:

```python
from mootdx.utils.holiday import holiday, holiday2, holidays

# Check if a date is a holiday in China
is_holiday = holiday('2022-01-23')  # True for Chinese New Year

# Check holiday for a specific country
is_holiday = holiday('2022-01-26', country='巴西')  # False

# Get all holidays data
all_holidays = holidays()  # Returns DataFrame with all holiday dates
```

The `holiday` function supports different date formats and countries:

```python
# Different date formats
holiday('2022-01-23', '%Y-%m-%d')
holiday('20220123', '%Y%m%d')

# Different countries
holiday('2022-01-23', country='中国')
holiday('2022-01-23', country='法国')
```

Under the hood, the holiday data is fetched from remote sources and cached locally to improve performance:

1. `holidays()` fetches data from Sina Finance using JavaScript decoding
2. `holiday()` fetches data from TDX website directly

Sources: [mootdx/utils/holiday.py:22-140](), [tests/utils/test_holiday.py:16-65]()

## Caching Utilities

### File Caching

MooTDX uses file caching to improve performance by storing frequently accessed data on disk. The `@file_cache` decorator is used throughout the codebase to cache function results:

```python
from mootdx.cache import file_cache
from mootdx.utils import get_config_path

@file_cache(filepath=get_config_path('cache_file.plk'), refresh_time=3600)
def expensive_function():
    # Function that takes time to execute
    return result
```

The `refresh_time` parameter specifies how long (in seconds) the cache remains valid before being refreshed.

Sources: [mootdx/utils/holiday.py:31](), [mootdx/utils/holiday.py:118](), [mootdx/utils/factor.py:16]()

### Pandas DataFrame Caching

For pandas DataFrames specifically, MooTDX provides a specialized caching mechanism:

```python
from mootdx.utils.pandas_cache import pd_cache

@pd_cache(cache_dir='.pd_cache', expired=3600)
def dataframe_function():
    # Function that returns a pandas DataFrame
    return pd.DataFrame(...)
```

The cache can be cleared with:

```python
from mootdx.utils.pandas_cache import pd_cached_delete

pd_cached_delete()
```

The pandas cache system uses MD5 hashing of function code and arguments to create unique cache keys.

Sources: [mootdx/utils/pandas_cache.py:33-67](), [mootdx/utils/pandas_cache.py:70-78]()

## Timing Utilities

MooTDX includes a timing decorator to measure function execution time:

```python
from mootdx.utils.timer import timeit

@timeit
def function_to_measure():
    # Function code
    pass
```

The `@timeit` decorator prints the execution time in milliseconds or seconds depending on the duration:

```
> function function_to_measure time: 100.5 ms
```

Sources: [mootdx/utils/timer.py:5-24]()

## Adjustment Factors

Stock price adjustment factors are used for calculating adjusted prices that account for corporate actions like dividends and splits. MooTDX provides a utility to retrieve these factors:

```python
from mootdx.utils.factor import fq_factor

# Get forward adjustment factors for a stock
factors = fq_factor('600036', 'qfq')  # Forward adjustment
factors = fq_factor('600036', 'hfq')  # Backward adjustment
```

The function caches the results to avoid repeated network requests:

```mermaid
flowchart TD
    start["fq_factor() Function"]
    parse["Parse Symbol and Market"]
    cache["Check Cache"]
    request["Make HTTP Request"]
    process["Process Response"]
    store["Store in Cache"]
    return["Return DataFrame"]
    
    start --> parse
    parse --> cache
    cache --> |"Cache Miss"| request
    request --> process
    process --> store
    store --> return
    cache --> |"Cache Hit"| return
```

The returned DataFrame contains dates and adjustment factors that can be used to calculate adjusted prices.

Sources: [mootdx/utils/factor.py:10-41]()

## Integration with Core Components

The utility functions are used extensively by the core components of MooTDX:

1. **Quotes Module**: Uses `get_stock_market` to identify markets, holiday calendar to filter trading days, and adjustment factors for price adjustments.
2. **Reader Module**: Uses configuration path utilities to locate data files and caching to improve performance.
3. **Financial Module**: Uses caching utilities to store downloaded financial data.

```mermaid
classDiagram
    class "get_stock_market()" {
        +identify market from symbol
    }
    
    class "get_config_path()" {
        +locate configuration files
    }
    
    class "holiday()" {
        +check if date is a trading holiday
    }
    
    class "file_cache" {
        +cache function results to disk
    }
    
    class "fq_factor()" {
        +retrieve price adjustment factors
    }
    
    class "Quotes" {
        +factory()
        +quotes()
        +bars()
    }
    
    class "Reader" {
        +factory()
        +daily()
        +minute()
    }
    
    Quotes --> "get_stock_market()"
    Quotes --> "holiday()"
    Quotes --> "fq_factor()"
    
    Reader --> "get_config_path()"
    Reader --> "file_cache"
```

Sources: [tests/quotes/test_quotes_std.py:5-24](), [mootdx/utils/factor.py:1-41]()

---

# Page: Constants and Configuration

# Constants and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/todo.md](docs/todo.md)
- [mootdx/config.py](mootdx/config.py)
- [mootdx/consts.py](mootdx/consts.py)
- [mootdx/server.py](mootdx/server.py)
- [tests/test_adjust2.py](tests/test_adjust2.py)
- [tests/test_factor.py](tests/test_factor.py)
- [tests/test_frequency.py](tests/test_frequency.py)

</details>



This document provides detailed information about the constant values and configuration system used throughout the MooTDX library. It covers the predefined constants, configuration management utilities, and server configuration options.

For information about the utility functions that help with market identification and data conversion, see [Utilities](#4.1).

## 1. Overview

MooTDX uses a combination of hardcoded constants and a flexible configuration system to manage settings across the library. This approach provides both stability for core values and flexibility for user-specific settings.

```mermaid
flowchart TD
    subgraph "Constants System"
        direction LR
        consts["consts.py Constants"]
        marketConsts["Market Constants"]
        klineConsts["K-line Constants"]
        serverLists["Server Lists"]
        limitConsts["Limit Constants"]
    end
    
    subgraph "Configuration System"
        direction LR
        configFile["config.json"]
        configModule["config.py"]
        defaultConfig["Default Settings"]
        userConfig["User Settings"]
    end
    
    subgraph "Usage"
        direction LR
        quotes["Quotes Module"]
        reader["Reader Module"]
        server["Server Module"]
    end
    
    consts --> marketConsts
    consts --> klineConsts
    consts --> serverLists
    consts --> limitConsts
    
    configFile --> configModule
    defaultConfig --> configModule
    configModule --> userConfig
    
    marketConsts --> quotes
    klineConsts --> quotes
    serverLists --> server
    userConfig --> quotes
    userConfig --> reader
    userConfig --> server
```

Sources: [mootdx/consts.py:1-113](), [mootdx/config.py:1-124]()

## 2. System Constants

MooTDX defines various constants that are used throughout the library to standardize values and improve code readability.

### 2.1 Market Constants

These constants identify different stock markets:

| Constant Name | Value | Description |
|---------------|-------|-------------|
| MARKET_SZ     | 0     | Shenzhen Market |
| MARKET_SH     | 1     | Shanghai Market |
| MARKET_BJ     | 2     | Beijing Market  |

Sources: [mootdx/consts.py:1-4]()

### 2.2 K-line Constants

These constants define different types of K-line data:

| Constant Name  | Value | Description      | String Representation |
|----------------|-------|------------------|----------------------|
| KLINE_5MIN     | 0     | 5-minute K-line  | '5m'                |
| KLINE_15MIN    | 1     | 15-minute K-line | '15m'               |
| KLINE_30MIN    | 2     | 30-minute K-line | '30m'               |
| KLINE_1HOUR    | 3     | 1-hour K-line    | '1h'                |
| KLINE_DAILY    | 4     | Daily K-line     | 'day'               |
| KLINE_WEEKLY   | 5     | Weekly K-line    | 'week'              |
| KLINE_MONTHLY  | 6     | Monthly K-line   | 'mon'               |
| KLINE_EX_1MIN  | 7     | Extended 1-minute| 'ex_1m'             |
| KLINE_1MIN     | 8     | 1-minute K-line  | '1m'                |
| KLINE_RI_K     | 9     | Daily K-line     | 'dk'                |
| KLINE_3MONTH   | 10    | Quarterly K-line | '3mon'              |
| KLINE_YEARLY   | 11    | Yearly K-line    | 'year'              |

The library also provides a `FREQUENCY` list that contains string representations of these constants:

```python
FREQUENCY = ['5m', '15m', '30m', '1h', 'day', 'week', 'mon', 'ex_1m', '1m', 'dk', '3mon', 'year']
```

This allows users to specify frequencies using either numeric constants or string values.

Sources: [mootdx/consts.py:6-38](), [tests/test_frequency.py:1-16]()

### 2.3 Data Limit Constants

MooTDX defines maximum limits for data retrieval:

| Constant Name         | Value | Description                           |
|-----------------------|-------|---------------------------------------|
| MAX_TRANSACTION_COUNT | 2000  | Maximum number of transaction records |
| MAX_KLINE_COUNT       | 800   | Maximum number of K-line records      |

Sources: [mootdx/consts.py:32-36]()

### 2.4 Block-related Constants

Constants for accessing block (sector) data files:

| Constant Name  | Value          | Description                    |
|----------------|----------------|--------------------------------|
| BLOCK_SZ       | 'block_zs.dat' | Shenzhen block data file       |
| BLOCK_FG       | 'block_fg.dat' | Industry block data file       |
| BLOCK_GN       | 'block_gn.dat' | Concept block data file        |
| BLOCK_DEFAULT  | 'block.dat'    | Default block data file        |
| TYPE_FLATS     | 0              | Flat structure block type      |
| TYPE_GROUP     | 1              | Grouped structure block type   |

Sources: [mootdx/consts.py:40-47]()

## 3. Server Lists

MooTDX incorporates predefined lists of TDX servers for different markets that are used for data retrieval.

```mermaid
graph TD
    subgraph "Server Lists"
        direction TB
        hostLists["Server Host Lists in consts.py"]
        hq["HQ_HOSTS<br>Standard Market Servers"]
        ex["EX_HOSTS<br>Extended Market Servers"]
        gp["GP_HOSTS<br>Financial Data Servers"]
    end
    
    subgraph "Server Processing"
        direction TB
        serverModule["server.py"]
        serverFactory["server() function"]
        bestIP["bestip() function"]
    end
    
    subgraph "Configuration"
        configFile["config.json"]
    end
    
    hostLists --> hq
    hostLists --> ex
    hostLists --> gp
    
    hq --> serverFactory
    ex --> serverFactory
    gp --> serverFactory
    
    serverFactory --> bestIP
    bestIP --> configFile
```

### 3.1 Host Lists

The library defines three main types of server lists:

1. **HQ_HOSTS**: Standard market servers (35+ servers) for real-time quotes
   ```python
   # Example entry
   ('深圳双线主站1', '110.41.147.114', 7709)
   ```

2. **EX_HOSTS**: Extended market servers for additional markets
   ```python
   # Example entry
   ('银河阿里云扩展行情', '47.112.95.207', 7720)
   ```

3. **GP_HOSTS**: Financial data servers
   ```python
   # Example entry
   ('默认财务数据线路', '120.76.152.87', 7709)
   ```

Each entry in these lists contains a tuple with:
- Server name description
- IP address
- Port number

Sources: [mootdx/consts.py:49-107]()

## 4. Configuration System

The configuration system manages user settings and provides defaults when needed.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        defaultConfig["Default CONFIG in consts.py"]
        configFile["~/.mootdx/config.json"]
    end
    
    subgraph "Configuration Module"
        setup["setup() function"]
        get["get() function"]
        set["set() function"]
        update["update() function"]
        clone["clone() function"]
    end
    
    subgraph "Server Selection"
        bestip["bestip() function"]
    end
    
    defaultConfig --> setup
    configFile --> setup
    setup --> get
    
    bestip --> configFile
    
    get --> quotes["Quotes Module"]
    get --> reader["Reader Module"]
    set --> quotes
    set --> reader
```

### 4.1 Default Configuration

The default configuration is defined in `consts.py`:

```python
CONFIG = {
    'SERVER': {'HQ': HQ_HOSTS, 'EX': EX_HOSTS, 'GP': GP_HOSTS},
    'BESTIP': {'HQ': '', 'EX': '', 'GP': ''},
    'TDXDIR': 'C:/new_tdx',
}
```

This configuration contains:
- `SERVER`: Lists of servers for different markets
- `BESTIP`: Storage for best-performing server IPs (initially empty)
- `TDXDIR`: Default directory for TDX files

Sources: [mootdx/consts.py:109-113]()

### 4.2 Configuration File

The configuration is stored in a JSON file at `~/.mootdx/config.json`. This file is generated automatically if it doesn't exist or is invalid.

The configuration module provides functions to access and modify this configuration:

| Function | Purpose |
|----------|---------|
| `setup()` | Load configuration from file or create it if missing |
| `get(key, default=None)` | Get a configuration value by key |
| `set(key, value)` | Set a configuration value |
| `has(key, value)` | Check if a key exists with a specific value |
| `clone()` | Create a deep copy of the configuration |
| `update(options)` | Update multiple configuration options at once |

Sources: [mootdx/config.py:14-124]()

## 5. Best Server Selection

MooTDX includes a system to find and store the fastest responding servers for each market type.

```mermaid
sequenceDiagram
    participant User
    participant bestip as "bestip() function"
    participant server as "server() function"
    participant verifier as "verify() function"
    participant config as "config.json"
    
    User->>bestip: Call bestip()
    bestip->>server: Server('HQ', limit=5)
    server->>verifier: Test each server
    verifier-->>server: Return response times
    server-->>bestip: Return best servers
    
    bestip->>server: Server('EX', limit=5)
    server->>verifier: Test each server
    verifier-->>server: Return response times
    server-->>bestip: Return best servers
    
    bestip->>server: Server('GP', limit=5)
    server->>verifier: Test each server
    verifier-->>server: Return response times
    server-->>bestip: Return best servers
    
    bestip->>config: Save best servers
```

The server selection process involves:

1. Testing connectivity to all available servers for each market (HQ, EX, GP)
2. Measuring response times 
3. Selecting the fastest servers
4. Storing the results in the configuration file

This process can be triggered manually or happens automatically when the configuration is missing.

### 5.1 Server Selection API

The key functions for server selection are:

| Function | Purpose |
|----------|---------|
| `bestip(console=False, limit=5, sync=False)` | Find and save the best servers |
| `server(index=None, limit=5, console=False, sync=True)` | Test servers for a specific market |
| `check_server(console=False, limit=5, sync=False)` | Alias for bestip |

Sources: [mootdx/server.py:109-193]()

## 6. Using Constants and Configuration

### 6.1 Accessing Constants

Constants can be imported directly from the `consts` module:

```python
from mootdx.consts import MARKET_SH, KLINE_DAILY, FREQUENCY
```

### 6.2 Using Frequency Constants

The library supports both numeric constants and string representations for K-line frequencies:

```python
# These are equivalent
client.bars(symbol='600036', frequency=4)  # Using KLINE_DAILY
client.bars(symbol='600036', frequency='day')  # Using string representation
```

Sources: [tests/test_frequency.py:13-15]()

### 6.3 Accessing Configuration

Configuration values can be accessed through the `config` module:

```python
from mootdx.config import get

tdx_dir = get('TDXDIR')
best_hq_ip = get('BESTIP.HQ')
```

### 6.4 Setting Configuration

```python
from mootdx.config import set

set('TDXDIR', '/path/to/tdx')
```

### 6.5 Using Best IPs

The best IPs are automatically used when creating client instances, but you can also specify a server manually:

```python
from mootdx.quotes import Quotes

# Use best IP automatically
client = Quotes.factory(market='std')

# Manually specify server
client = Quotes.factory(market='std', server=('127.0.0.1', 7709))
```

Sources: [tests/test_factor.py:13-14](), [tests/test_adjust2.py:11]()

---

# Page: Custom Block Parsing

# Custom Block Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mootdx/exceptions.py](mootdx/exceptions.py)
- [mootdx/parse.py](mootdx/parse.py)
- [mootdx/tools/customize.py](mootdx/tools/customize.py)

</details>



## 1. Introduction

The Custom Block Parsing system provides functionality for reading, creating, and managing custom stock groups (blocks) in TDX (通达信) data files. In the context of stock market analysis, blocks represent groupings of securities based on specific criteria such as industry sectors, investment themes, or user-defined watchlists.

This module allows users to:
- Parse existing block files in TDX format
- Create new custom blocks
- Update or remove blocks
- Search for blocks by name

Sources: [mootdx/parse.py:11-61](), [mootdx/tools/customize.py:19-141]()

## 2. Block Parsing Architecture

The custom block parsing system consists of two main components:

```mermaid
classDiagram
    class "BaseParse" {
        +__init__(tdxdir)
        +parse(symbol, group, **kwargs)
        +read_text(path)
        -__incon(path)
        +cfg(path)
    }
    
    class "Customize" {
        +items: dict
        +__init__(tdxdir)
        +create(name, symbol, **kwargs)
        +remove(name)
        +search(name, group)
        +update(name, symbol, overflow)
    }
    
    class "_blocknew()" {
        <<function>>
    }
    
    class "BlockReader" {
        +get_df()
    }
    
    class "CustomerBlockReader" {
        +get_df()
    }
    
    Customize --> "_blocknew()" : calls
    BaseParse --> "BlockReader" : uses
    Customize --> "CustomerBlockReader" : uses
```

- **BaseParse**: Low-level class for parsing TDX block files directly
- **Customize**: High-level interface for managing custom blocks (creating, updating, removing)
- **External dependencies**: BlockReader and CustomerBlockReader from the tdxpy library

Sources: [mootdx/parse.py:11-61](), [mootdx/tools/customize.py:19-141]()

## 3. Block File Format and Storage

TDX custom blocks are stored in a specific directory structure and file format:

```mermaid
graph TD
    subgraph "TDX Directory Structure"
        tdxdir["TDX Root Directory"]
        t0002["T0002/"]
        blocknew["blocknew/"]
        cfg["blocknew.cfg"]
        blk1["{timestamp1}.blk"]
        blk2["{timestamp2}.blk"]
        
        tdxdir --> t0002
        t0002 --> blocknew
        blocknew --> cfg
        blocknew --> blk1
        blocknew --> blk2
    end
```

- **.blk files**: Contains the actual stock codes in the block (encoded in GB2312)
- **blocknew.cfg**: A metadata file that maps block names to their corresponding .blk files

The internal format of these files is binary with specific encoding requirements:
- Block files are encoded in GB2312 (traditional Chinese encoding)
- Stock codes are prefixed with their market identifier
- The blocknew.cfg file contains fixed-width fields

Sources: [mootdx/tools/customize.py:22-24](), [mootdx/tools/customize.py:144-205]()

## 4. Using the BaseParse Class

The `BaseParse` class provides low-level access to parse TDX block files.

### 4.1 Initialization and Basic Usage

```python
from mootdx.parse import BaseParse

# Initialize with TDX installation directory
parser = BaseParse(tdxdir='/path/to/tdx')

# Parse a block file
result = parser.parse(symbol='block_fg', group=False)
```

The `parse` method handles different file types:
- Block files (names starting with "block_")
- Configuration files (using the `cfg` method)
- Special "incon" files (using the internal `__incon` method)

Sources: [mootdx/parse.py:15-42]()

### 4.2 Parse Method Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| symbol | str | The block file name (with or without extension) |
| group | bool | Whether to group results (default: False) |
| **kwargs | dict | Additional parameters |

The return value depends on the file type:
- For block files: A pandas DataFrame with the block information
- For incon files: A dictionary of configuration values
- For other files: A pandas DataFrame of the file contents

Sources: [mootdx/parse.py:15-42]()

## 5. Using the Customize Class

The `Customize` class provides a higher-level interface for managing custom blocks.

### 5.1 Creating Custom Blocks

```python
from mootdx.tools.customize import Customize

# Initialize with TDX installation directory
custom = Customize(tdxdir='/path/to/tdx')

# Create a new block with a list of stock symbols
custom.create(name='My Tech Stocks', symbol=['600036', '600016', '601318'])
```

The `create` method internally calls `_blocknew` to generate the necessary files.

Sources: [mootdx/tools/customize.py:26-27](), [mootdx/tools/customize.py:144-205]()

### 5.2 Searching for Blocks

```python
# Get all custom blocks
all_blocks = custom.search()

# Search for a specific block by name
tech_stocks = custom.search(name='My Tech Stocks')
```

When a name is provided, the method returns a list of stock codes in that block. Without a name, it returns a DataFrame of all blocks.

Sources: [mootdx/tools/customize.py:68-90]()

### 5.3 Updating Blocks

```python
# Add new symbols to an existing block
custom.update(name='My Tech Stocks', symbol=['000001', '000002'])

# Replace all symbols in an existing block
custom.update(name='My Tech Stocks', symbol=['000001', '000002'], overflow=True)
```

The `update` method allows for both appending to existing blocks and overwriting them completely.

Sources: [mootdx/tools/customize.py:92-141]()

### 5.4 Removing Blocks

```python
# Remove a block completely
custom.remove(name='My Tech Stocks')
```

This removes both the .blk file and the corresponding entry in blocknew.cfg.

Sources: [mootdx/tools/customize.py:29-66]()

## 6. Block Management Workflow

The following diagram illustrates the typical workflow for custom block management:

```mermaid
sequenceDiagram
    participant User
    participant "Customize" as C
    participant "_blocknew()" as BN
    participant "BlockReader" as BR
    participant "File System" as FS
    
    Note over User, FS: Block Creation Flow
    User->>C: create(name="Tech", symbol=['600036','600016'])
    C->>BN: _blocknew(tdxdir, name, symbol)
    BN->>FS: Write .blk file
    BN->>FS: Update blocknew.cfg
    BN-->>C: Return success status
    C-->>User: Return result
    
    Note over User, FS: Block Searching Flow
    User->>C: search(name="Tech")
    C->>BR: CustomerBlockReader().get_df()
    BR->>FS: Read blocknew.cfg
    BR->>FS: Read corresponding .blk file
    BR-->>C: Return DataFrame
    C-->>User: Return list of symbols or DataFrame
    
    Note over User, FS: Block Update Flow
    User->>C: update(name="Tech", symbol=['000001'])
    C->>C: search(name="Tech")
    C->>FS: Read/Write .blk file
    C-->>User: Return success status
    
    Note over User, FS: Block Removal Flow
    User->>C: remove(name="Tech")
    C->>FS: Delete .blk file
    C->>FS: Update blocknew.cfg
    C-->>User: Return success status
```

Sources: [mootdx/tools/customize.py:19-205]()

## 7. Technical Details

### 7.1 File Encoding Considerations

TDX files use GB2312 encoding for Chinese characters. The parser handles this encoding automatically:

```python
# From BaseParse class
def read_text(self, path):
    return Path(self.tdxdir, path).read_text(encoding='gbk').strip()
```

When creating or updating blocks, encoding is handled internally:

```python
# Write with correct encoding
block_file.write_text(block_code, encoding='gb2312')
```

Sources: [mootdx/parse.py:44-45](), [mootdx/tools/customize.py:141]()

### 7.2 Block File Format Details

Block files (.blk) contain one stock code per line with market prefix:
- Shanghai stocks: `1code` (e.g., `1600036`)
- Shenzhen stocks: `0code` (e.g., `0000001`)

The `get_stock_market` utility function is used to determine the appropriate prefix:

```python
# Join codes with market prefix
block_code = '\n'.join([f'{get_stock_market(s)}{s}' for s in block_code])
```

Sources: [mootdx/tools/customize.py:135](), [mootdx/tools/customize.py:195]()

## 8. Integration with Other MooTDX Components

The Custom Block Parsing system integrates with other components of MooTDX:

```mermaid
graph TD
    subgraph "MooTDX Components"
        reader["Reader Module (2.2)"]
        customize["Custom Block Parsing (4.3)"]
        quotes["Quotes Module (2.1)"]
        cli["Command Line Interface (3.1)"]
        
        customize -- "Provides block data" --> reader
        customize -- "Symbol lists for" --> quotes
        cli -- "Invokes" --> customize
    end
```

- Custom blocks can be used with the Reader module to get data for a group of stocks
- Block-defined symbol lists can be used with the Quotes module for batch operations
- The Command Line Interface can be used to manage custom blocks

Sources: [mootdx/parse.py:1-61](), [mootdx/tools/customize.py:1-205]()

## 9. Error Handling

The block parsing system includes error handling for common scenarios:

- Missing files: Returns `None` or raises appropriate exceptions
- Duplicate block names: Raises an exception to prevent overwrites
- Encoding issues: Handles various encoding scenarios with fallbacks

```python
# Example error handling from BaseParse
if not Path(self.tdxdir, vipdoc).exists():
    logger.error(f'文件不存在: {vipdoc}')
    return None
```

Sources: [mootdx/parse.py:32-34](), [mootdx/tools/customize.py:40-41](), [mootdx/tools/customize.py:189-191]()

## 10. Conclusion

The Custom Block Parsing system provides a comprehensive solution for working with TDX custom blocks. It handles the complexities of the TDX file format while providing a clean, high-level API for Python developers to work with these blocks programmatically.

This module is particularly useful for traders who want to organize stocks into custom groups for analysis or monitoring, and for developers building applications that need to interact with existing TDX data.

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.drone.yml](.drone.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/history.md](docs/history.md)
- [pyproject.toml](pyproject.toml)
- [scripts/fabfile.py](scripts/fabfile.py)

</details>



This page provides information for developers who want to contribute to or modify the mootdx library. It covers the development environment setup, development workflow, build and packaging process, continuous integration and deployment pipeline, and repository management.

For information about using the mootdx library in your applications, please refer to [Python API](#3.2).

## Development Environment Setup

### Prerequisites

- Python 3.8 or later
- Git
- Poetry (for dependency management and packaging)
- Make (optional, for running Makefile commands)

### Setting Up the Development Environment

The repository uses Poetry for dependency management. To set up the development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/mootdx/mootdx.git
   cd mootdx
   ```

2. Install dependencies using Poetry:
   ```bash
   poetry install --sync
   ```

   Alternatively, you can use the Makefile:
   ```bash
   make prepare
   ```

The `prepare` command in the Makefile performs the following operations:
- Cleans build artifacts, Python cache files, and test artifacts
- Configures Git user settings
- Installs all dependencies

Sources: [Makefile:93-94](), [pyproject.toml:69-70]()

## Project Structure

### Development Environment Architecture

```mermaid
flowchart TD
    subgraph "Development Tools"
        poetry["Poetry\n(Dependency Management)"]
        pytest["pytest\n(Testing)"]
        ruff["ruff\n(Linting)"]
        commitizen["commitizen\n(Versioning)"]
        black["black\n(Formatting)"]
        make["Makefile\n(Task Runner)"]
        poe["Poethepoet\n(Task Runner)"]
    end

    subgraph "Build Process"
        clean["clean\n(Remove Artifacts)"]
        build["build\n(Package Code)"]
        test["test\n(Run Tests)"]
        lint["lint\n(Check Code Quality)"]
        publish["publish\n(PyPI Release)"]
    end

    subgraph "Deployment"
        cicd["Drone CI/CD"]
        docker["Docker"]
        pypi["PyPI Repository"]
    end

    poetry --> build
    poetry --> publish
    make --> clean
    make --> test
    make --> build
    make --> publish
    make --> lint
    poe --> test
    poe --> lint
    poe --> build
    poe --> publish
    
    test --> pytest
    lint --> ruff
    
    clean --> build
    build --> publish
    test --> publish
    
    publish --> pypi
    cicd --> test
    cicd --> publish
    docker --> build
```

Sources: [pyproject.toml:25-82](), [Makefile:1-135]()

## Development Workflow

### Testing

The project uses pytest for testing. To run tests:

```bash
poetry run pytest
```

Or using the Makefile:

```bash
make test
```

To run tests with coverage:

```bash
make cov
```

Sources: [Makefile:69-70](), [pyproject.toml:73]()

### Code Linting and Formatting

The project uses ruff for linting and black for formatting:

For linting:
```bash
poetry run ruff check ./mootdx/*.py
```

Or using the poe task:
```bash
poetry run poe lint
```

For formatting (using the Makefile):
```bash
make fmt
```

Sources: [Makefile:60-67](), [pyproject.toml:74]()

### Git Workflow and Repository Management

The project is synchronized across multiple Git repositories:
- origin (primary repository)
- github (GitHub mirror)
- gitee (Gitee mirror)

To sync changes across all repositories:

```bash
make sync
```

To pull from all repositories:

```bash
make pull
```

To push to all repositories:

```bash
make push
```

```mermaid
flowchart LR
    subgraph "Local Repository"
        local["Local Git Repository"]
    end
    
    subgraph "Remote Repositories"
        origin["Origin Repository"]
        github["GitHub Repository"]
        gitee["Gitee Repository"]
    end
    
    local -- "pull" --> origin
    local -- "pull" --> github
    local -- "pull" --> gitee
    
    local -- "push" --> origin
    local -- "push" --> github
    local -- "push" --> gitee

    sync["make sync"] --> pull["make pull"]
    sync --> push["make push"]
```

Sources: [Makefile:96-104](), [scripts/fabfile.py:15-44]()

## Build and Packaging

The project uses Poetry for building and packaging. 

### Building the Package

To build the package:

```bash
poetry build
```

Or using the poe task:

```bash
poetry run poe dist
```

Or using the Makefile:

```bash
make package
```

This creates both source distribution (.tar.gz) and wheel distribution (.whl) files in the `dist` directory.

Sources: [pyproject.toml:76](), [Makefile:83-85]()

### Version Management

The project uses commitizen for version management and changelog generation. To bump the version:

```bash
poetry run cz bump --yes -ch -cc --increment patch
```

Or using the poe task:

```bash
poetry run poe bump
```

Or using the Makefile:

```bash
make release
```

This command:
1. Increments the version number
2. Updates the version in relevant files
3. Updates the changelog (docs/history.md)
4. Creates a Git tag for the new version

Sources: [pyproject.toml:77](), [Makefile:132-133]()

## Continuous Integration and Deployment

The project uses Drone CI/CD for continuous integration and deployment. The pipeline is defined in the `.drone.yml` file.

### CI/CD Pipeline

```mermaid
flowchart TD
    subgraph "Drone CI/CD Pipeline"
        clone["Clone Repository"]
        test["Run Tests\n(pytest -vs)"]
        publish["Publish to PyPI\n(poetry publish)"]
    end
    
    clone --> test
    
    test --> checkTag{"Is Tag\nPush?"}
    checkTag -- "Yes" --> publish
    checkTag -- "No" --> skip["Skip Publish"]

    publish --> pypi["PyPI Repository"]
```

The CI pipeline includes:
1. A test step that runs pytest
2. A PyPI publishing step that runs only when a tag is pushed

Sources: [.drone.yml:1-54]()

### Publishing to PyPI

To publish to PyPI manually:

```bash
poetry publish --build --skip-existing
```

Or using the Makefile:

```bash
make publish
```

For production releases, the CI/CD pipeline automatically publishes to PyPI when a tag is pushed.

Sources: [pyproject.toml:80](), [Makefile:119-120](), [.drone.yml:12-23]()

## Docker Support

The project includes Docker support for development and deployment. The Dockerfile defines a two-stage build process:

1. Build stage: Builds Python wheels for dependencies
2. Run stage: Installs dependencies from wheels

To build a Docker image:

```bash
make docker
```

This command:
1. Exports dependencies to requirements.txt
2. Builds a Docker image named mootdx:build
3. Creates a squashed image named mootdx:squash

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        requirements["Export Dependencies\nto requirements.txt"]
        build["Build Image\n(mootdx:build)"]
        squash["Create Squashed Image\n(mootdx:squash)"]
    end
    
    requirements --> build
    build --> squash
```

Sources: [Dockerfile:1-47](), [Makefile:122-126]()

## Troubleshooting and Common Tasks

### Cleaning Up the Development Environment

To remove all build artifacts, Python cache files, and test artifacts:

```bash
make clean
```

This command runs:
- `clean-build`: Removes build directories (build/, dist/, .eggs/, .temp/)
- `clean-pyc`: Removes Python byte code files (*.pyc, *.pyo, __pycache__/)
- `clean-test`: Removes test artifacts (.tox/, .coverage, htmlcov/)

Sources: [Makefile:32-58]()

### Finding the Current Version

To find the current version of the project:

```bash
make version
```

Sources: [Makefile:134-135]()

### Converting Line Endings

If you're working on multiple platforms, you can convert line endings to Unix format:

```bash
make unix
```

Sources: [Makefile:35-39]()

## Conclusion

This page has covered the main aspects of development and deployment for the mootdx library, including setting up the development environment, development workflow, build and packaging, continuous integration and deployment, and Docker support.

For information about the project's history and changelog, see the [history.md](https://github.com/mootdx/mootdx/blob/master/docs/history.md) file.

---

# Page: Project Setup

# Project Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/history.md](docs/history.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/fabfile.py](scripts/fabfile.py)
- [tests/requirements.txt](tests/requirements.txt)
- [tox.ini](tox.ini)

</details>



This document provides detailed instructions for setting up and configuring the MooTDX project for development purposes. It covers the development environment setup, dependency management, testing configuration, and common development workflows. For information about the continuous integration and deployment pipeline, see [CI/CD Pipeline](#5.2).

## Development Prerequisites

Before setting up the MooTDX project for development, ensure you have the following prerequisites installed:

| Requirement | Version | Notes |
|-------------|---------|-------|
| Python      | ≥ 3.8   | Compatible with Python 3.8, 3.9, 3.10, 3.11, 3.12 |
| Poetry      | ≥ 1.0.0 | Used for dependency management and packaging |
| Git         | Latest  | For version control and repository operations |

Sources: [pyproject.toml:30-38](), [tox.ini:2]()

## Project Setup Process

The following diagram illustrates the typical setup process for a MooTDX development environment:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Poetry"]
    B --> C["Install Dependencies"]
    C --> D["Configure Development Tools"]
    D --> E["Run Tests"]
    
    C -.-> F["Optional: Setup Virtual Environment"]
    
    subgraph "Setup Steps"
        A
        B
        C
        D
    end
    
    subgraph "Verification"
        E
    end
```

Sources: [pyproject.toml:29-43](), [tox.ini:23-33]()

## Dependency Management

MooTDX uses Poetry for dependency management. Poetry provides a modern approach to Python packaging, making dependency management and publishing easier.

### Core Dependencies

The project relies on the following core dependencies:

| Dependency | Purpose |
|------------|---------|
| httpx      | Modern HTTP client with async support |
| tenacity   | Retry library for robust operations |
| tdxpy      | Core TDX communication library |
| tqdm       | Progress bar display |
| prettytable| Table formatting for CLI output |
| click      | Command-line interface creation |
| mini-racer | JavaScript runtime for processing scripts |

### Installing Dependencies

To install all dependencies required for development:

```
poetry install --sync
```

This command installs both main dependencies and development dependencies defined in the `pyproject.toml` file.

Sources: [pyproject.toml:29-43](), [requirements.txt:1-22]()

## Development Environment Diagram

The following diagram shows the development environment components and their interactions:

```mermaid
graph TD
    subgraph "Development Environment"
        dev["Developer Workspace"]
        poetry["Poetry Environment"]
        tests["Test Suite"]
        poe["POE Tasks"]
        cz["Commitizen"]
    end
    
    subgraph "Code Organization"
        mootdx["mootdx Module"]
        cli["CLI Interface"]
        core["Core Components"]
        utils["Utilities"]
    end
    
    dev --> poetry
    poetry --> mootdx
    poetry --> tests
    
    poe --> tests
    poe --> cz
    
    dev --> poe
    
    mootdx --> cli
    mootdx --> core
    mootdx --> utils
```

Sources: [pyproject.toml:69-82](), [tox.ini:23-33]()

## Testing Framework

MooTDX uses pytest for testing. The testing configuration supports multiple Python versions through tox.

### Running Tests

To run the test suite:

```
poetry run pytest
```

Or using the defined task:

```
poetry run poe test
```

### Test Configuration

Tests are configured in `tox.ini` and support Python versions 3.8 through 3.12. The test suite requires additional dependencies specified in `tests/requirements.txt`.

```mermaid
flowchart LR
    subgraph "Test Infrastructure"
        pytest["pytest"] --> testmodules["Test Modules"]
        pytest --> fixtures["Test Fixtures"]
        pytest --> coverage["Coverage Reports"]
    end
    
    subgraph "Test Environments"
        tox["tox"] --> py38["Python 3.8"]
        tox --> py39["Python 3.9"]
        tox --> py310["Python 3.10"]
        tox --> py311["Python 3.11"]
        tox --> py312["Python 3.12"]
    end
    
    tox --> pytest
```

Sources: [tox.ini:1-33](), [tests/requirements.txt:1-4](), [pyproject.toml:40-43]()

## Development Workflow

The project employs several tools to facilitate development workflows:

### Version Management

Commitizen is used for version management and changelog generation. When making changes:

1. Make your code changes
2. Run tests to ensure functionality
3. Use `cz bump` to increment version numbers appropriately

### Repository Synchronization

The project maintains synchronization across multiple repositories using custom fabric tasks:

```mermaid
flowchart TD
    dev["Developer"] --> local["Local Repository"]
    
    local --> |"push"| origin["Origin Repository"]
    local --> |"push"| github["GitHub Repository"]
    local --> |"push"| gitee["Gitee Repository"]
    
    origin --> |"pull"| local
    github --> |"pull"| local
    gitee --> |"pull"| local
```

Sources: [scripts/fabfile.py:15-43](), [pyproject.toml:57-66]()

## Task Automation

The project uses Poetry's execution environment with poe-the-poet for task automation. Common development tasks include:

| Task | Description | Command |
|------|-------------|---------|
| venv | Install dependencies | `poetry run poe venv` |
| lock | Update lock file | `poetry run poe lock` |
| test | Run tests | `poetry run poe test` |
| lint | Check code style | `poetry run poe lint` |
| dist | Build distribution | `poetry run poe dist` |
| bump | Bump version number | `poetry run poe bump` |
| sync | Sync repositories | `poetry run poe sync` |
| pypi | Publish to PyPI | `poetry run poe pypi` |

Sources: [pyproject.toml:69-82]()

## Project Configuration

The key configuration files for development setup are:

1. **pyproject.toml**: Main project configuration, including dependencies and build settings
2. **tox.ini**: Test environment configuration
3. **requirements.txt**: Pinned dependency specifications

### Project Metadata

```
Name: mootdx
Description: 通达信数据读取接口
Python Compatibility: 3.8+
Homepage: https://www.mootdx.com
Repository: https://github.com/mootdx/mootdx
```

Sources: [pyproject.toml:1-22]()

## Version Handling

The project uses commitizen for version management with the following configuration:

```mermaid
graph LR
    subgraph "Version Management"
        commit["Commit Changes"] --> bump["cz bump"]
        bump --> tag["Create Tag"]
        bump --> changelog["Update Changelog"]
        bump --> version["Update Version File"]
    end
    
    subgraph "Version Files"
        version --> pyproject["pyproject.toml"]
        version --> init["mootdx/__init__.py"]
    end
```

Sources: [pyproject.toml:57-66]()

## Documentation

Documentation is built using Sphinx. To build the documentation locally:

```
tox -e docs
```

This command will generate HTML documentation in the `{envtmpdir}/html` directory.

Sources: [tox.ini:16-21]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.drone.yml](.drone.yml)
- [.editorconfig](.editorconfig)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)

</details>



This document outlines the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the MooTDX project. It describes how code changes are automatically tested, built, and deployed, along with the tools and configurations used to maintain code quality throughout the development lifecycle.

For information about initial project setup, see [Project Setup](#5.1).

## CI/CD Workflow Overview

The diagram below illustrates the complete CI/CD workflow from development to deployment:

```mermaid
flowchart TB
    subgraph "Developer Environment"
        dev_changes["Code Changes"] --> pre_commit["Pre-commit Hooks"]
        pre_commit --> local_test["Local Tests (make test)"]
        local_test --> git_commit["Git Commit"]
        git_commit --> git_push["Git Push/Tag"]
    end
    
    subgraph "Drone CI Pipeline"
        git_push --> drone_test["Run Tests (pytest)"]
        drone_test --> check_tag{"Is Tagged Release?"}
        check_tag -->|Yes| build_publish["Build & Publish to PyPI"]
        check_tag -->|No| end_ci["End Pipeline"]
    end
    
    subgraph "Deployment"
        build_publish --> pypi["Available on PyPI"]
        pypi --> installation["User Installation"]
    end
```

Sources: [.drone.yml:1-24](), [Makefile:69-71]()

## Development Environment Quality Controls

### Pre-commit Hooks

The project enforces code quality standards through pre-commit hooks that run automatically before each commit:

```mermaid
flowchart LR
    commit["Git Commit"] --> hooks["Pre-commit Hooks"]
    
    hooks --> style["Code Style Checks"]
    hooks --> format["File Formatting"]
    hooks --> imports["Import Ordering"]
    hooks --> commit_msg["Commitizen Check"]
    
    style & format & imports & commit_msg --> validation{"All Checks Pass?"}
    validation -->|Yes| success["Commit Proceeds"]
    validation -->|No| reject["Commit Rejected"]
```

The pre-commit configuration includes several categories of checks:

| Category | Hooks | Purpose |
|----------|-------|---------|
| Code Style | trailing-whitespace, check-merge-conflict, check-case-conflict | Ensure consistent formatting |
| String Style | double-quote-string-fixer | Convert double quotes to single quotes |
| File Format | end-of-file-fixer, mixed-line-ending, forbid-crlf | Standardize file endings |
| Code Quality | check-ast | Verify Python syntax is valid |
| Dependencies | poetry-export | Export Poetry dependencies to requirements.txt |
| Commit Standards | commitizen | Enforce conventional commit format |

Sources: [.pre-commit-config.yaml:1-84]()

## Build and Test Process

The project uses a Makefile to standardize build and test commands:

```mermaid
flowchart TB
    subgraph "Development Tasks"
        prepare["make prepare"] --> dev_env["Set Up Dev Environment"]
        test["make test"] --> run_tests["Run pytest"]
        fmt["make fmt"] --> format_code["Format with Black"]
        cov["make cov"] --> coverage["Generate Test Coverage"]
    end
    
    subgraph "Build Tasks"
        clean["make clean"] --> cleanup["Remove Build Artifacts"]
        package["make package"] --> build_pkg["Build with Poetry"]
    end
    
    subgraph "Release Tasks"
        release["make release"] --> version["Bump Version"]
        version --> changelog["Generate Changelog"]
        changelog --> tag["Create Git Tag"]
    end
```

The Makefile provides a consistent interface for developers to perform common tasks:

| Command | Description | Implementation |
|---------|-------------|----------------|
| `make prepare` | Set up development environment | Install dependencies with Poetry |
| `make test` | Run the test suite | Execute pytest on the tests directory |
| `make clean` | Remove build artifacts | Delete temporary files and build directories |
| `make fmt` | Format code | Execute Black formatter with Python version targets |
| `make package` | Build distribution packages | Create source and wheel packages with Poetry |
| `make release` | Prepare a new release | Use Commitizen to bump version and generate changelog |

Sources: [Makefile:1-136]()

## CI Server Configuration

The project uses Drone CI for automated testing and deployment, configured in `.drone.yml`:

```mermaid
flowchart TB
    push["Git Push/Tag"] --> trigger["Trigger Drone CI"]
    
    subgraph "Drone Pipeline"
        trigger --> test_step["Test Step (mootdx:ci image)"]
        test_step --> test_result{"Tests Pass?"}
        
        test_result -->|Fail| pipeline_fail["Pipeline Fails"]
        test_result -->|Success| check_tag{"Is Tagged Release?"}
        
        check_tag -->|No| pipeline_end["Pipeline Ends"]
        check_tag -->|Yes| pypi_step["PyPI Publish Step"]
        
        pypi_step --> publish["Poetry Build & Publish"]
    end
```

The Drone CI pipeline has two main steps:

1. **Test step**: Runs on every push and pull request
   - Uses a custom Docker image (`mootdx:ci`)
   - Executes pytest to verify code functionality

2. **PyPI publish step**: Only runs when a Git tag is pushed
   - Installs Poetry
   - Builds and publishes the package to PyPI using authentication token
   - Makes the new version available for installation

Sources: [.drone.yml:1-55]()

## Docker Build Environment

The project uses Docker to create consistent build environments for CI/CD:

```mermaid
flowchart TB
    docker_cmd["make docker"] --> export["Export Requirements"]
    export --> build["Build Docker Image"]
    build --> squash["Apply Docker-Squash"]
    squash --> final["CI/CD Docker Image: mootdx:squash"]
```

The Docker build process:

1. Exports dependencies from Poetry to a requirements file
2. Builds a base image with all dependencies installed
3. Applies Docker-squash to optimize the image size
4. Creates a final image used for CI/CD operations

The Dockerfile uses a multi-stage build approach:
- `python-build-stage`: Creates Python dependency wheels
- `python-run-stage`: Installs wheels and creates the final image

Sources: [Dockerfile:1-47](), [Makefile:122-127]()

## Release Workflow

The project follows a structured release process using Commitizen for version management:

```mermaid
flowchart TB
    changes["Code Ready for Release"] --> release_cmd["make release"]
    release_cmd --> bump["Bump Version (patch/minor/major)"]
    bump --> changelog["Update CHANGELOG.md"]
    changelog --> tag["Create Git Tag"]
    tag --> push["Git Push with Tags"]
    push --> ci["Trigger CI Pipeline"]
    ci --> pypi["Publish to PyPI"]
```

This automated process ensures:
- Semantic versioning compliance
- Comprehensive changelog generation
- Consistent tagging
- Automated publishing to PyPI when tags are pushed

Sources: [Makefile:114-135](), [.pre-commit-config.yaml:42-68]()

## Code Consistency Standards

The project maintains code consistency through several configuration files:

1. **EditorConfig**: Standardizes editor behavior across IDEs
   - Ensures consistent spacing, line endings, and character encoding
   - Applies specific rules for YAML files and Makefiles

2. **Pre-commit hooks**: Enforce style before code is committed
   - Apply automatic formatting when possible
   - Reject commits that don't meet standards

These standards ensure that all code in the repository maintains a consistent style, regardless of the developer's environment or editor preferences.

Sources: [.editorconfig:1-21](), [.pre-commit-config.yaml:1-84]()

## Contributor Workflow

For contributors to the project, the recommended workflow is:

1. Set up the development environment:
   ```bash
   make prepare
   ```

2. Write code and tests, ensuring all tests pass:
   ```bash
   make test
   ```

3. Format code according to project standards:
   ```bash
   make fmt
   ```

4. Commit changes using the Commitizen format (enforced by pre-commit hooks)

5. Push changes to trigger the CI pipeline

For maintainers preparing a release:

1. Review changes and ensure all tests pass
2. Run `make release` to bump version and generate changelog
3. The tagged commit will automatically trigger the PyPI publish step in the CI pipeline

Sources: [Makefile:69-71](), [Makefile:114-135]()

## Troubleshooting Common CI/CD Issues

| Issue | Possible Cause | Resolution |
|-------|----------------|------------|
| Failed pre-commit hooks | Code formatting issues | Run `make fmt` to apply formatting |
| Test failures in CI | Tests passing locally but failing in CI | Check for environment-specific issues or race conditions |
| PyPI publishing failures | Authentication issues | Verify PyPI token in CI secrets |
| Docker build failures | Missing dependencies | Review Dockerfile and requirements |

For persistent issues, maintainers can run the Docker build locally to replicate the CI environment:
```bash
make docker
```

Sources: [Makefile:122-127](), [.drone.yml:12-23]()

---

# Page: Roadmap and Changes

# Roadmap and Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/extras.md](docs/api/extras.md)
- [docs/api/quote1.md](docs/api/quote1.md)
- [docs/chlog.md](docs/chlog.md)
- [docs/img/todo.md](docs/img/todo.md)

</details>



## Purpose and Scope

This document outlines the historical evolution of the MooTDX project and its planned future developments. It provides a comprehensive view of how the library has grown through various versions and what features to expect in upcoming releases. For information about specific components like the Quotes module, Reader module, or Financial Data Handling, please refer to their respective documentation pages in this wiki.

## Version History

MooTDX has undergone significant development since its early versions. Below is a summary of key changes in recent releases, organized by major version series.

### v0.10.x Series (Current)

```mermaid
timeline
    title MooTDX v0.10.x Series
    section 2023 Q2
        May 9 : v0.10.0 - Optional dependencies
        May 10 : v0.10.1 - Holiday caching
        May 11 : v0.10.3 - Forward adjustment support
        May 22 : v0.10.4 - XDXR acceleration
        May 26 : v0.10.5 - Bug fixes
        May 29 : v0.10.6 - Bug fixes
    section 2023 Q3
        June 6 : v0.10.7 - Fixed adjustment issues
        June 30 : v0.10.8 - Minute line adjustments
        June 30 : v0.10.9 - ETF fund adjustment fixes
```

#### Key Changes in v0.10.x

- **v0.10.9**: Fixed ETF fund forward and backward adjustment issues
- **v0.10.8**: Fixed convertible bond and fund minute line multiplier issues, adjusted default offset to 800 for all interfaces
- **v0.10.7**: Fixed price adjustment calculations
- **v0.10.4**: Optimized stock XDXR (dividend and rights) data retrieval, fixed holiday cache exceptions
- **v0.10.3**: Added forward adjustment support for k-line and OHLC interfaces, extended Python version support to 3.8-3.11
- **v0.10.1**: Added caching for holiday data, fixed minute interface data anomalies and local TDX data adjustment issues
- **v0.10.0**: Implemented optional dependencies for lighter installation, fixed forward adjustment calculation issues

Sources: [docs/chlog.md:1-75]()

### v0.9.x Series

- **v0.9.10 (2022-12-05)**: Fixed dependency upgrade issues, added caching for adjustment data to avoid redundant XDXR API calls
- **v0.9.0 (2022-05-13)**: Redesigned custom block functions with CRUD operations, made log levels configurable, changed K-line frequency parameters from numeric to string format, added server IP customization

Sources: [docs/chlog.md:76-92]()

### v0.8.x Series

- **v0.8.13 (2022-05-07)**: Enhanced custom block management
- **v0.8.7 (2021-01-28)**: Added support for North Exchange market stocks
- **v0.8.6 (2021-01-26)**: Fixed holiday function logic, optimized DataFrame returns with automatic time indexing
- **v0.8.4 (2021-12-04)**: Changed API failure handling to return empty DataFrame instead of exceptions
- **v0.8.0 (2021-10-25)**: Fixed server selection issues, improved connection timeout handling, enhanced Python compatibility

Sources: [docs/chlog.md:93-130]()

### v0.7.x Series

- **v0.7.21 & v0.7.20 (September 2021)**: Fixed configuration file location issues
- **v0.7.19 (2021-09-18)**: Added TDX-exported txt to standard CSV conversion utility
- **v0.7.18 (2021-09-14)**: Implemented asynchronous financial data download with 6x performance improvement
- **v0.7.17 (2021-09-12)**: Switched to asynchronous download for financial data

Sources: [docs/chlog.md:131-207]()

## Major Feature Areas and Improvements

### Performance Optimizations

The MooTDX project has continuously focused on improving performance across multiple releases:

| Feature | Version | Description |
|---------|---------|-------------|
| Async Financial Data | v0.7.17 | Financial data download made asynchronous with ~6x speed improvement |
| XDXR Caching | v0.9.10 | Implemented caching for adjustment data to avoid redundant API calls |
| Holiday Data Caching | v0.10.1 | Added caching for holiday calendar lookups |
| XDXR Acceleration | v0.10.4 | Optimized stock adjustment data retrieval process |
| Auto-reconnection | v0.7.18 | Implemented automatic reconnection mechanism for dropped connections |

Sources: [docs/chlog.md:165-174](), [docs/chlog.md:38-40]()

### API and Functionality Enhancements

```mermaid
graph TD
    subgraph "API Evolution"
        v7["v0.7.x"]
        v8["v0.8.x"]
        v9["v0.9.x"]
        v10["v0.10.x"]
    end
    
    subgraph "Feature Development"
        af["Adjustment Functions"]
        config["Configuration System"]
        blocks["Custom Block Management"]
        market["Market Support"]
        data["Data Conversion"]
    end
    
    v7 --> data
    v7 --> af
    
    v8 --> market
    v8 --> af
    
    v9 --> blocks
    v9 --> config
    
    v10 --> af
    
    af --> qfq["Forward Adjustment (qfq)"]
    af --> hfq["Backward Adjustment (hfq)"]
    af --> etf["ETF Fund Adjustment"]
    af --> bond["Convertible Bond Support"]
    
    config --> log["Configurable Logging"]
    config --> server["Custom Server Support"]
    config --> freq["String-based Frequency"]
    
    blocks --> create["Block Creation"]
    blocks --> update["Block Updates"]
    blocks --> remove["Block Deletion"]
    blocks --> search["Block Search"]
    
    market --> north["North Exchange Support"]
    
    data --> csv["TDX to CSV Conversion"]
```

Key API enhancements include:

- Forward and backward price adjustment support (v0.10.3)
- Custom server IP configuration (v0.9.0)
- String-based frequency parameters (v0.9.0)
- North Exchange market support (v0.8.7)
- ETF fund and convertible bond fixes (v0.10.8, v0.10.9)
- Custom block management with CRUD operations (v0.9.0)

Sources: [docs/api/quote1.md:82-85](), [docs/api/extras.md:123-157]()

## Current Development Focus

The diagram below illustrates the current development priorities based on recent changes and planned improvements:

```mermaid
graph TD
    subgraph "Active Development Areas"
        adjust["Price Adjustment System"]
        perf["Performance Optimization"]
        compat["Compatibility Enhancements"]
        data["Data Format Standardization"]
    end
    
    subgraph "Core Components"
        quotes["Quotes Module"]
        reader["Reader Module"]
        financial["Financial Module"]
        utils["Utilities"]
    end
    
    adjust --> quotes
    adjust --> reader
    perf --> quotes
    perf --> financial
    perf --> utils
    compat --> quotes
    compat --> reader
    compat --> financial
    data --> reader
    data --> financial
```

Sources: [docs/img/todo.md:20-28]()

## Planned Improvements

Based on the project's TODO list and recent development patterns, the following improvements are planned:

### Short-term (Next Release)

- Fix ETF fund price representation (currently 10x the actual value)
- Fix offline reading of convertible bond data (price display issue)
- Improve cache management with expiration handling

### Medium-term

- Fix extended market offline data reading problems
- Transition from pytdx to tdxpy
- Improve pandas time parsing

### Long-term

- Reorganize test code structure
- Standardize data formats across the system
- Implement historical quote time filtering
- Enhance connection error handling

Sources: [docs/img/todo.md:20-72]()

## Feature Implementation Status

The following table shows the status of various feature implementations:

| Feature | Status | Version |
|---------|--------|---------|
| Forward Price Adjustment | ✅ Completed | v0.10.3 |
| Backward Price Adjustment | ✅ Completed | v0.10.3 |
| ETF Fund Adjustment | ✅ Completed | v0.10.9 |
| Convertible Bond Minute Line | ✅ Completed | v0.10.8 |
| Custom Block Management | ✅ Completed | v0.9.0 |
| Holiday Calendar Caching | ✅ Completed | v0.10.1 |
| North Exchange Support | ✅ Completed | v0.8.7 |
| Server IP Customization | ✅ Completed | v0.9.0 |
| Extended Market Data Reading | 🔄 In Progress | - |
| Transition to tdxpy | 🔄 In Progress | - |
| Cache Expiration Management | 📅 Planned | - |
| Historical Quote Time Filtering | 📅 Planned | - |

Sources: [docs/img/todo.md:12-28]()

## Component Evolution Diagram

The following diagram illustrates how key components have evolved and will continue to develop:

```mermaid
graph TD
    subgraph "Original Architecture"
        orig_quotes["BasicQuotes"]
        orig_reader["SimpleReader"]
        orig_financial["ManualFinancial"]
        orig_config["StaticConfig"]
    end
    
    subgraph "Current Architecture (v0.10.x)"
        quotes["Quotes.factory()"]
        reader["Reader.factory()"]
        financial["Financial/FinancialList"]
        config["Configuration System"]
        adjust["AdjustData"]
        cache["Caching System"]
        custom["Customize"]
    end
    
    subgraph "Future Architecture"
        fut_quotes["UniversalQuotes"]
        fut_reader["UniversalReader"]
        fut_financial["CompleteFinancial"]
        fut_config["ContextConfig"]
        fut_adjust["UniversalAdjustment"]
        fut_cache["AdvancedCache"]
        fut_custom["ExtendedBlockManagement"]
    end
    
    orig_quotes --> quotes --> fut_quotes
    orig_reader --> reader --> fut_reader
    orig_financial --> financial --> fut_financial
    orig_config --> config --> fut_config
    
    %% New components
    adjust --> fut_adjust
    cache --> fut_cache
    custom --> fut_custom
```

Sources: [docs/api/quote1.md:11-30](), [docs/api/extras.md:137-158]()

## Implementation Progress Timeline

The following timeline shows the projected implementation schedule for upcoming features:

```mermaid
gantt
    title MooTDX Development Roadmap
    dateFormat  YYYY-MM-DD
    section Short-term
    Fix ETF Fund Pricing           :active, 2023-07-01, 30d
    Fix Convertible Bond Data      :active, 2023-07-01, 45d
    Improve Cache Management       :2023-08-01, 60d
    section Medium-term
    Fix Extended Market Reading    :2023-09-01, 90d
    Transition to tdxpy            :2023-09-15, 120d
    Improve Time Parsing           :2023-10-01, 60d
    section Long-term
    Reorganize Test Code           :2024-01-01, 90d
    Standardize Data Formats       :2024-02-01, 120d
    Historical Quote Time Filtering:2024-03-01, 90d
```

This document reflects the current state of the MooTDX project and its planned developments. The roadmap is subject to change based on user feedback and project priorities.

Sources: [docs/img/todo.md:60-72]()