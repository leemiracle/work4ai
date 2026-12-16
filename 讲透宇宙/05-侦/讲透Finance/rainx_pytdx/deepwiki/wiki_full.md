# Page: Overview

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

# Page: Project Status and History

# Project Status and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the pytdx project's status, lifecycle, and historical development. It outlines the current state of the project, the reasons for its archived status, and important milestones in its history. For information about the technical architecture of the project, see [Architecture Overview](#1.2).

## Current Status

The pytdx project is currently in an **archived state** and is no longer actively maintained. This status was officially established when the author decided to archive the repository on GitHub after careful consideration.

```mermaid
flowchart TD
    pytdx["pytdx Project"]
    pytdx --> status["Status: Archived"]
    pytdx --> purpose["Purpose: Personal Learning"]
    pytdx --> restrictions["Usage Restrictions: 
    No Commercial Use"]
    pytdx --> maintenance["Maintenance: None"]
```

Sources: [README.md:1-13]()

## Project Timeline

The project has transitioned through different phases from its inception to its current archived state.

```mermaid
timeline
    title "pytdx Project Timeline"
    section Active Development
        Initial Development : "pytdx created for personal learning"
    section Maintenance Phase
        Until 2018 : "Project actively maintained"
    section Archived Phase
        2018 : "Developer joined new company"
        2018-Present : "No active maintenance"
        Recent : "Officially archived on GitHub"
```

Sources: [README.md:7-11]()

## Reasons for Archival

The developer provided several explicit reasons for archiving the project:

1. The codebase has become outdated
2. The developer lacks time to maintain the project
3. The developer has shifted focus to other programming languages and technologies
4. The project was created solely for personal learning purposes

```mermaid
flowchart LR
    dev["Developer"]
    dev -->|"Transitioned to"| newtech["New Technologies"]
    
    newtech --> frontend["Frontend:
    - TypeScript
    - Swift
    - Kotlin"]
    
    newtech --> systems["Systems:
    - Rust
    - Golang"]
    
    pytdx["pytdx (Python)"] -->|"Led to"| archive["Project Archival"]
    archive -->|"Reasons"| reasons["- Outdated code
    - No maintenance capacity
    - Technology shift
    - Learning purpose fulfilled"]
```

Sources: [README.md:7-9]()

## Usage Restrictions

The developer has explicitly stated that the pytdx project should not be used for commercial purposes. This restriction is important to note for anyone who may still be using or referencing the codebase.

| Restriction | Details |
|-------------|---------|
| Commercial Use | Not permitted |
| Purpose | Personal learning only |
| Support | None available |

Sources: [README.md:6]()

## Python Version Compatibility

The developer noted that they haven't kept up with newer Python versions and features for some time. This indicates that the codebase may not be compatible with more recent Python releases or may not utilize modern Python features.

```mermaid
flowchart LR
    pytdx["pytdx Project"] -->|"May not support"| py["Modern Python Features"]
    py --> versions["Newer Python Versions"]
    py --> features["Recent Language Features"]
```

Sources: [README.md:9]()

## Legacy Status

Despite being archived, the pytdx repository remains available as a reference for those interested in understanding the project's approach to financial data parsing and processing. However, users should be aware of its limitations:

1. The code is explicitly described as "old and outdated"
2. There is no ongoing bug fixing or feature development
3. No support is available for implementation issues
4. The project does not incorporate recent advancements in Python or relevant technologies

Sources: [README.md:7-11]()

## Contribution Status

With the project now archived on GitHub, the normal contribution workflow is disabled:

```mermaid
flowchart TD
    repo["GitHub Repository"]
    repo -->|"Current State"| archived["Archived"]
    
    archived --> disabled1["Pull Requests: Disabled"]
    archived --> disabled2["Issues: Disabled"]
    archived --> disabled3["Wiki: Disabled"]
    archived --> readOnly["Repository: Read-only"]
```

Sources: [README.md:11-13]()

This document provides the essential information about the pytdx project's current status and history based on the available information in the repository. The project was created for personal learning, maintained until approximately 2018, and is now archived with no ongoing development or support.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the PyTDX architecture, explaining its main components and how they interact within the system. PyTDX is a Python library designed for accessing and processing financial market data, with a focus on Chinese securities markets. While the project is now archived (as stated in [Project Status and History](#1.1)), understanding its architecture remains valuable for those studying the codebase.

For practical setup instructions, see [Installation and Setup](#2). For detailed information about specific modules, refer to [Core Functionality](#3).

## System Components Overview

```mermaid
flowchart TD
    subgraph "Client Applications"
        cli["Command Line Applications"]
        ext["External Python Applications"]
    end

    subgraph "Core API Layer"
        hq["HQ Module"]
        exhq["EXHQ Module"]
    end

    subgraph "Data Processing Layer"
        parsers["Data Parsers"]
        readers["Data Readers"]
        utils["Utility Functions"]
    end

    cli --> hq & exhq
    ext --> hq & exhq
    
    hq & exhq --> parsers
    parsers --> readers
    parsers & readers <--> utils

    hq --> |"Network"| hqserver["TDX Market Data Servers"]
    exhq --> |"Network"| exhqserver["Extended Market Data Servers"]
```

Sources: README.md

## Core Architecture

PyTDX follows a layered architecture pattern that separates the concerns of data acquisition, parsing, and client interfaces:

```mermaid
flowchart LR
    subgraph "User Layer"
        cli["CLI Tools (hqget, hqreader, etc.)"]
        api["Python API"]
    end

    subgraph "Core Service Layer"
        direction TB
        hqmodule["HQ Module (pytdx.hq)"]
        exhqmodule["EXHQ Module (pytdx.exhq)"]
    end
    
    subgraph "Parser Layer"
        parse_quotes["Security Quotes Parsers"]
        parse_trans["Transaction Data Parsers"]
        parse_time["Time Series Data Parsers"]
        parse_fin["Financial Info Parsers"]
    end
    
    subgraph "Data Access Layer"
        readers["Data Readers"]
        network["Network Communication"]
    end

    cli & api --> hqmodule & exhqmodule
    hqmodule & exhqmodule --> parse_quotes & parse_trans & parse_time & parse_fin
    parse_quotes & parse_trans & parse_time & parse_fin --> readers & network
```

Sources: README.md

## Module Relationships

The PyTDX library is organized into several key modules that work together to provide comprehensive financial data access and processing:

| Module | Purpose | Interacts With |
|--------|---------|----------------|
| HQ Module | Core module for accessing standard market data | Market Data Servers, Parsers |
| EXHQ Module | Extended quotes module for additional markets | Extended Market Servers, Parsers |
| Data Parsers | Process raw market data into usable structures | Core Modules, Data Readers |
| Utility Functions | Support functions for data processing | All other modules |
| Command Line Tools | User interfaces for direct data access | Core Modules |
| Data Readers | Handle different data formats and sources | Parsers |

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant Client as Python Client
    participant HQ as HQ/EXHQ Module
    participant Parser as Data Parser
    participant Server as TDX Server
    
    Client->>HQ: Request market data
    HQ->>Server: Send binary protocol request
    Server->>HQ: Return raw binary data
    HQ->>Parser: Pass raw data for processing
    Parser->>HQ: Return structured data
    HQ->>Client: Return Python objects/DataFrame
```

Sources: README.md

## Network Communication Model

PyTDX communicates with TDX servers using a binary protocol. The architecture implements connection management and request handling:

```mermaid
flowchart TD
    subgraph "Client"
        client_app["Client Application"]
        connection_pool["Connection Pool"]
    end
    
    subgraph "Network Layer"
        protocol_handler["Binary Protocol Handler"]
        packet_parser["Packet Parser"]
    end
    
    subgraph "Server"
        tdx_server["TDX Market Data Server"]
    end
    
    client_app --> connection_pool
    connection_pool --> protocol_handler
    protocol_handler <--> |"Binary Data"| tdx_server
    protocol_handler --> packet_parser
    packet_parser --> client_app
```

Sources: README.md

## Parser System

The parser system is a critical component that transforms raw binary data from servers into usable Python structures:

```mermaid
flowchart LR
    raw["Raw Binary Data"]
    
    subgraph "Parser Components"
        direction TB
        base_parser["BaseParser"]
        specialized_parsers["Specialized Parsers"]
    end
    
    subgraph "Output Formats"
        direction TB
        dict_data["Dictionary Data"]
        pandas_df["Pandas DataFrame"]
    end
    
    raw --> base_parser
    base_parser --> specialized_parsers
    specialized_parsers --> dict_data
    dict_data --> pandas_df
```

Sources: README.md

## Command Line Tools Architecture

PyTDX includes several command-line tools that provide direct access to market data:

```mermaid
flowchart TD
    subgraph "CLI Tools"
        hqget["HQGET Tool"]
        hqreader["HQReader Tool"]
        hqbenchmark["HQBenchmark Tool"]
    end
    
    subgraph "Core Modules"
        hqmodule["HQ Module"]
        exhqmodule["EXHQ Module"]
    end
    
    hqget & hqreader & hqbenchmark --> hqmodule & exhqmodule
    hqmodule & exhqmodule --> tdx["TDX Server"]
    
    user["User"] --> |"Commands"| hqget & hqreader & hqbenchmark
    hqget & hqreader --> |"Output Data"| user
    hqbenchmark --> |"Performance Metrics"| user
```

Sources: README.md

## System Extensions

The architecture supports extensions through various utility functions and specialized data handlers:

```mermaid
flowchart TD
    core["Core PyTDX System"]
    
    subgraph "Extensions"
        direction LR
        price_adj["Price Adjustment"]
        data_crawling["Data Crawling"]
        export_tools["Export Tools"]
    end
    
    core --> price_adj & data_crawling & export_tools
    price_adj & data_crawling & export_tools --> output["Processed Output"]
```

Sources: README.md

## Summary

PyTDX follows a modular architecture that separates concerns between data acquisition (HQ and EXHQ modules), data processing (parsers), and user interfaces (API and CLI tools). The system is designed to handle the complexities of financial market data while providing a clean interface for Python applications.

Despite being archived and no longer maintained (as noted in the README.md), the architecture demonstrates effective patterns for market data acquisition and processing that may be valuable for educational purposes.

Sources: README.md

---

# Page: Data Parsers

# Data Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the Data Parsers component in the pytdx library. Data Parsers are responsible for transforming raw binary financial market data into structured Python objects that can be easily utilized in applications. These parsers serve as the bridge between low-level communication protocols and high-level data representation.

For specific implementations related to different data types, see the following related pages:
- [Security Quotes Parsers](#4.1)
- [Transaction Data Parsers](#4.2)
- [Time Series Data Parsers](#4.3)
- [Company and Financial Information Parsers](#4.4)

## Parser Architecture Overview

The parser system in pytdx follows a modular architecture where specialized parsers handle different types of financial data. These parsers work within the broader ecosystem of pytdx to process market data from Chinese financial markets.

```mermaid
flowchart TD
    A["Financial Data Sources"] --> B["pytdx Communication Layer"]
    B --> C["Raw Binary Data"]
    C --> D["Data Parser System"]
    D --> |"Contains"| E1["Security Quotes Parser"]
    D --> |"Contains"| E2["Transaction Data Parser"]
    D --> |"Contains"| E3["Time Series Parser"]
    D --> |"Contains"| E4["Company Info Parser"]
    D --> F["Structured Python Objects"]
    F --> G["User Applications"]
```

## Parser Categories

The pytdx library includes several specialized parser types, each designed to handle specific formats of financial market data:

### Security Quotes Parsers

These parsers handle market quotes data for various security types including stocks, indices, and other financial instruments. They extract information such as current prices, bid/ask prices, trading volumes, and market depth.

### Transaction Data Parsers

Transaction data parsers process information about executed trades, including both real-time and historical transaction records. They extract details like transaction prices, volumes, and timestamps.

### Time Series Data Parsers

Time series parsers handle sequential price and volume data over time periods. This includes minute bars, daily bars, and other historical price data that is crucial for technical analysis and backtesting trading strategies.

### Company and Financial Information Parsers

These parsers process company-specific information such as financial statements, corporate announcements, dividend information, and ownership structure.

## Parser Component Structure

While specific implementations vary, the parser components in pytdx typically follow a common architectural pattern:

```mermaid
classDiagram
    class BaseParser {
        +parse(data: bytes): List
        #_parse_content(data: bytes): List
        #_setup(): void
    }
    
    class SecurityQuotesParser {
        +parse(data: bytes): List[SecurityQuote]
        #_parse_content(data: bytes): List[SecurityQuote]
    }
    
    class TransactionDataParser {
        +parse(data: bytes): List[Transaction]
        #_parse_content(data: bytes): List[Transaction]
    }
    
    class TimeSeriesParser {
        +parse(data: bytes): List[TimeSeriesPoint]
        #_parse_content(data: bytes): List[TimeSeriesPoint]
    }
    
    class CompanyInfoParser {
        +parse(data: bytes): CompanyInfo
        #_parse_content(data: bytes): CompanyInfo
    }
    
    BaseParser <|-- SecurityQuotesParser
    BaseParser <|-- TransactionDataParser
    BaseParser <|-- TimeSeriesParser
    BaseParser <|-- CompanyInfoParser
```

## Data Flow Through Parsers

The typical data flow through a pytdx parser involves several stages of processing:

```mermaid
flowchart LR
    A["Raw Binary Data"] --> B["Header Processing"]
    B --> C["Record Count Extraction"]
    C --> D["Record Iteration"]
    D --> E["Field Extraction"]
    E --> F["Data Type Conversion"]
    F --> G["Object Construction"]
    G --> H["Structured Output"]
```

1. **Header Processing**: Parse the header information to determine data structure
2. **Record Count Extraction**: Determine how many records are contained in the data
3. **Record Iteration**: Process each record sequentially
4. **Field Extraction**: Extract individual fields from each record
5. **Data Type Conversion**: Convert binary data to appropriate Python types
6. **Object Construction**: Assemble fields into structured objects
7. **Structured Output**: Return organized data to the caller

## Common Parser Interface

The parsers in pytdx generally implement a common interface pattern:

| Method | Description |
|--------|-------------|
| `parse(data)` | Main method that processes raw binary data and returns structured objects |
| `_parse_content(data)` | Protected method that handles the actual parsing logic |
| `_setup()` | Protected method for initialization of parser-specific settings |

## Parser Integration

Data parsers in pytdx are typically integrated with other components:

```mermaid
flowchart TD
    A["Client Application"] -->|"Requests Data"| B["HQ/EXHQ API"]
    B -->|"Communicates with"| C["Communication Module"]
    C -->|"Connects to"| D["Data Provider"]
    D -->|"Returns Binary Data"| C
    C -->|"Passes Binary Data"| E["Parser System"]
    E -->|"Selects Appropriate"| F["Specific Parser"]
    F -->|"Produces"| G["Structured Data"]
    G -->|"Returns to"| B
    B -->|"Delivers to"| A
```

This integration allows for a seamless flow of data from financial markets to user applications, with the parsers handling the complex task of data transformation.

## Using Parsers

While specific implementations may vary, the typical usage pattern for pytdx parsers follows this approach:

1. Select the appropriate parser for your data type
2. Create an instance of the parser
3. Pass binary data to the parser's parse method
4. Access the structured data returned by the parser

Example conceptual usage:

```python
from pytdx.parser import SecurityQuotesParser

# Create parser instance
parser = SecurityQuotesParser()

# Parse binary data
result = parser.parse(binary_data)

# Access parsed data
for quote in result:
    print(quote.code, quote.price, quote.volume)
```

## Summary

Data Parsers form a crucial component of the pytdx library, transforming raw financial market data into structured Python objects that can be easily used in applications. The parser system employs a modular architecture with specialized parsers for different types of financial data, following common parsing patterns and interfaces.

For more detailed information about specific parser types, refer to the subsection pages linked at the beginning of this document.

---

# Page: Security Quotes Parsers

# Security Quotes Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the security quotes parsers in the pytdx library. These parsers are responsible for extracting, transforming, and processing quote data from various financial securities (stocks, indices, bonds, funds) received from market data servers.

The security quotes parsers specifically handle real-time and delayed quote information. For related functionality, see:
- [Transaction Data Parsers](#4.2) for trade-by-trade transaction information
- [Time Series Data Parsers](#4.3) for historical data and time-based aggregations
- [Company and Financial Information Parsers](#4.4) for fundamentals and company data

## Architecture Overview

The following diagram illustrates how Security Quotes Parsers fit into the pytdx ecosystem:

```mermaid
flowchart TD
    subgraph "Client Applications"
        client["User Code"]
    end
    
    subgraph "API Modules"
        hq["HQ Module"]
        exhq["EXHQ Module"]
    end
    
    subgraph "Parser Layer"
        quotes["Security Quotes Parsers"]
    end
    
    subgraph "Market Data"
        server["Market Data Servers"]
    end
    
    client --> hq & exhq
    hq & exhq --> server
    server --> hq & exhq
    hq & exhq --> quotes
    quotes --> client
```

Sources: 

## Parser Types and Organization

The pytdx library includes multiple parsers for different types of security quotes, each specialized to handle the specific data structure of its respective security type:

```mermaid
classDiagram
    class BaseParser {
        +parse()
        +setup()
        +setParams()
    }
    
    class GetSecurityQuotesCmd {
        +market
        +stock_code
        +parseResponse()
    }
    
    class GetSecurityBarsCmd {
        +market
        +category
        +code
        +parseResponse()
    }
    
    class GetIndexBarsCmd {
        +market
        +category
        +code
        +parseResponse()
    }
    
    class GetMinuteTimeDataCmd {
        +market
        +code
        +parseResponse()
    }
    
    BaseParser <|-- GetSecurityQuotesCmd
    BaseParser <|-- GetSecurityBarsCmd
    BaseParser <|-- GetIndexBarsCmd
    BaseParser <|-- GetMinuteTimeDataCmd
```

Sources: 

## Key Security Quote Parsers

### GetSecurityQuotesCmd

This is the primary parser for real-time security quotes. It handles parsing of quote data packets from the server, extracting essential information such as:

- Current price
- Open, high, low, close
- Bid and ask prices (multiple levels)
- Volume and turnover
- Price changes and percentage changes

The parser is designed to handle both stock exchange data (through the HQ module) and extended market data (through the EXHQ module).

### GetSecurityQuoteList

This parser handles lists of securities and their corresponding quote data, useful for market overview screens or watchlists.

## Data Flow Process

The following sequence diagram illustrates how quote data flows through the system:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "TdxHq_API"
    participant Parser as "Quote Parser"
    participant Server as "Market Data Server"
    
    Client->>API: get_security_quotes([(market, code)])
    API->>Server: Send binary request
    Server->>API: Return binary response
    API->>Parser: Pass binary data for parsing
    Parser->>Parser: Parse header
    Parser->>Parser: Extract field values
    Parser->>Parser: Convert data types
    Parser->>API: Return structured data
    API->>Client: Return Python dictionary/list
```

Sources: 

## Quote Data Structure

The security quote parsers typically return data in a structured format. Below is a table of common fields returned by the quote parsers:

| Field Name | Description | Data Type |
|------------|-------------|-----------|
| market | Market identifier (e.g., 0=SZ, 1=SH) | integer |
| code | Security code | string |
| name | Security name | string |
| price | Current price | float |
| open | Opening price | float |
| high | Highest price | float |
| low | Lowest price | float |
| close | Previous closing price | float |
| volume | Trading volume | integer |
| amount | Trading amount in currency | float |
| bid1-bid5 | Bid prices (levels 1-5) | float |
| bid1_vol-bid5_vol | Bid volumes (levels 1-5) | integer |
| ask1-ask5 | Ask prices (levels 1-5) | float |
| ask1_vol-ask5_vol | Ask volumes (levels 1-5) | integer |
| date | Quote date | integer |
| time | Quote time | integer |

Sources: 

## Usage Example

Below is a conceptual example of how the security quotes parsers are typically used:

```python
from pytdx.hq import TdxHq_API

# Initialize the API client
api = TdxHq_API()

# Connect to a server
api.connect('server_ip', server_port)

# Get quotes for one or more securities
# Market code: 0=Shenzhen, 1=Shanghai
quotes = api.get_security_quotes([
    (0, '000001'),  # Shenzhen market
    (1, '600000')   # Shanghai market
])

# Process the returned data
for quote in quotes:
    print(f"Security: {quote['code']} {quote['name']}")
    print(f"Price: {quote['price']}, Change: {quote['price'] - quote['close']}")
    print(f"Bid/Ask: {quote['bid1']}/{quote['ask1']}")

# Disconnect when done
api.disconnect()
```

Sources: 

## Implementation Details

### Binary Data Parsing

The security quotes parsers work with binary data received from market data servers. They typically:

1. Parse a header to identify the data structure
2. Extract individual fields based on predefined offsets
3. Convert binary data to appropriate Python data types
4. Organize the data into a dictionary or structured object
5. Perform any necessary calculations (e.g., percentage changes)

### Market Differentiation

Different markets may have different data structures. The parsers handle these differences by:

- Using different parsing logic based on the market code
- Adjusting field extraction based on the security type
- Handling market-specific features or limitations

## Performance Considerations

For optimal performance when using the security quotes parsers:

1. Batch requests when possible (get multiple securities in one call)
2. Maintain connections rather than reconnecting for each request
3. Be aware of rate limiting on data servers
4. Consider using connection pooling for high-frequency applications (see [Advanced Features](#8))

## Limitations

As noted in the README, the pytdx project is archived and no longer maintained. Users should be aware of potential issues:

1. The parsers may not support newer data formats if market data protocols have changed
2. Performance optimizations may be outdated
3. There is no ongoing maintenance or bug fixes
4. The package is intended for personal learning purposes only, not commercial use

## Related Components

The security quotes parsers interact closely with:

- The HQ module for main market data
- The EXHQ module for extended market data
- Error handling components for managing parsing failures
- Data conversion utilities for transforming raw data