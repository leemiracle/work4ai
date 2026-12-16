<!-- source: DeepWiki mcp.deepwiki.com · repo mootdx/mootdx · page 3 User Interfaces · fetched 2026-11-12 -->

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

