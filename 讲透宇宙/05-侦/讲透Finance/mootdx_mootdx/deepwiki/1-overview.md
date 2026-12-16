<!-- source: DeepWiki mcp.deepwiki.com · repo mootdx/mootdx · page 1 Overview · fetched 2026-11-12 -->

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

