<!-- source: DeepWiki mcp.deepwiki.com · repo rainx/pytdx · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



PyTDX is a Python library designed to access and parse financial market data from Chinese securities markets. This page provides a high-level introduction to the project, its architecture, and its capabilities. Note that PyTDX is currently archived and no longer maintained.

For detailed installation instructions, see [Installation and Setup](#2). For specific module documentation, refer to [Core Functionality](#3).

## Project Status

PyTDX is an archived project that was developed for personal learning purposes. As stated in the project's README, it has not been maintained since approximately 2018, and the author has moved on to other technologies. The code is considered outdated and should not be used for commercial purposes.

```mermaid
flowchart TD
    pytdx["PyTDX"]
    pytdx --> status["Status: Archived"]
    pytdx --> purpose["Purpose: Personal Learning"]
    pytdx --> usage["Usage Restriction: No Commercial Use"]
    pytdx --> maintenance["Maintenance: None since 2018"]
```

Sources: [README.md:1-13]()

## What is PyTDX?

PyTDX is a Python library that interfaces with financial data sources to retrieve and parse market information from Chinese securities exchanges. It provides functionality for accessing high-frequency quotes (HQ), extended quotes (EXHQ), historical transaction data, time series data, and company financial information.

The library implements parsers for various types of financial data and offers both programmatic and command-line interfaces for data retrieval and analysis.

## Architecture Overview

The PyTDX library consists of several interconnected components that work together to retrieve, parse, and present financial market data.

```mermaid
flowchart TD
    user["User Applications"]
    user --> cli["Command Line Tools"]
    user --> api["Python API"]
    
    cli --> core["Core Modules"]
    api --> core
    
    core --> hq["HQ Module
    (High-frequency Quotes)"]
    core --> exhq["EXHQ Module
    (Extended HQ)"]
    
    hq --> parser["Data Parsers"]
    exhq --> parser
    
    parser --> marketparser["Market Data Parsers"]
    parser --> transactionparser["Transaction Data Parsers"]
    parser --> timeseriesparser["Time Series Data Parsers"]
    parser --> financialparser["Financial Info Parsers"]
    
    hq --> tdx["TDX Protocol Implementation"]
    exhq --> tdx
    
    tdx --> network["Network Layer"]
    
    network --> servers["TDX Servers"]
```

Sources: Based on the table of contents structure

## Key Components

PyTDX consists of several key components that handle different aspects of financial data processing:

| Component | Description |
|-----------|-------------|
| HQ Module | Handles high-frequency quote data from mainland China exchanges |
| EXHQ Module | Handles extended quote data, likely for additional markets |
| Data Parsers | Process and convert raw data into structured formats |
| Command Line Tools | Provide terminal-based access to library functions |
| Utility Functions | Helper functions for data processing and manipulation |
| Data Readers | Read and process different data file formats |

```mermaid
classDiagram
    class HQModule {
        +get_security_quotes()
        +get_security_bars()
        +get_transaction_data()
        +get_company_info_category()
    }
    
    class EXHQModule {
        +get_instrument_quote()
        +get_instrument_bars()
    }
    
    class Parser {
        +parse_data()
    }
    
    class DataReader {
        +read_data()
    }
    
    class CommandLineTool {
        +execute_command()
    }
    
    HQModule --> Parser : uses
    EXHQModule --> Parser : uses
    CommandLineTool --> HQModule : calls
    CommandLineTool --> EXHQModule : calls
    DataReader --> Parser : processes with
```

Sources: Based on the table of contents structure

## Data Flow

The following diagram illustrates how data flows through the PyTDX system:

```mermaid
flowchart LR
    request["Data Request"]
    request --> prot["Protocol Handler"]
    prot --> server["TDX Servers"]
    server --> rawdata["Raw Binary Data"]
    rawdata --> parser["Data Parsers"]
    parser --> structured["Structured Data"]
    structured --> output["Output
    (DataFrame/Dict/JSON)"]
```

Sources: Based on the table of contents structure

## Main Features

PyTDX provides several key features for working with Chinese financial market data:

1. **Market Data Retrieval**: Access real-time and historical market data from Chinese exchanges
2. **Quote Parsing**: Parse security quotes for stocks, funds, options, etc.
3. **Transaction Data Processing**: Process current and historical transaction records
4. **Time Series Analysis**: Work with time-based data including minute bars and daily data
5. **Company Information**: Access fundamental company and financial information
6. **Command Line Interface**: Use tools like HQGET and HQReader for direct data access
7. **Data Reading**: Read and process various data formats
8. **Advanced Features**: Connection pooling, data crawling capabilities

For detailed information on specific features:
- [HQ Module](#3.1)
- [EXHQ Module](#3.2)
- [Data Parsers](#4)
- [Command Line Tools](#6)
- [Data Readers](#7)
- [Advanced Features](#8)

## Limitations and Usage Guidelines

As stated in the README, PyTDX:
- Is archived and no longer maintained
- Was developed for personal learning purposes
- Should not be used for commercial purposes
- Contains code that is considered outdated by the author

The author has moved on to other technologies including TypeScript, Swift, Kotlin, Rust, and Golang.

Sources: [README.md:3-11]()

---

This overview provides a high-level introduction to the PyTDX library. For more detailed information about specific components and functionality, please refer to the other pages in this documentation.

---

