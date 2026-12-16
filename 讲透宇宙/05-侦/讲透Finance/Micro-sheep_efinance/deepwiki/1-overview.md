<!-- source: DeepWiki mcp.deepwiki.com · repo Micro-sheep/efinance · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [changelog.md](changelog.md)
- [docs/example.md](docs/example.md)
- [efinance/__init__.py](efinance/__init__.py)

</details>



## Purpose and Scope

`efinance` is a Python library designed to retrieve financial data from Eastmoney's data services. It provides a clean, structured interface for accessing data about various financial assets including stocks, funds, bonds, and futures. This document provides a high-level overview of the system's architecture, components, and capabilities.

The library is primarily focused on providing easy access to Chinese financial markets data, though it also supports some international market data. For detailed installation instructions, see [Installation & Setup](#1.1).

Sources: [README.md:10-14](), [README.md:1-10]()

## High-Level Architecture

`efinance` follows a modular architecture that separates concerns by asset type while sharing common infrastructure. The system is organized into specialized modules for different financial assets, with a set of common utilities and data retrieval functions supporting these modules.

```mermaid
graph TD
    subgraph "Client Applications"
        Client["Client Code"]
    end
    
    Client --> |"imports"| efinance["efinance API"]
    
    subgraph "efinance Package"
        efinance --> |"exposes"| Stock["stock module"]
        efinance --> |"exposes"| Fund["fund module"]
        efinance --> |"exposes"| Bond["bond module"]
        efinance --> |"exposes"| Futures["futures module"]
        efinance --> |"exposes"| Utils["utils module"]
        
        Stock --> |"uses"| Common["common infrastructure"]
        Fund --> |"uses"| Common
        Bond --> |"uses"| Common
        Futures --> |"uses"| Common
        
        Common --> |"contains"| CommonGetter["common.getter"]
        Common --> |"contains"| CommonConfig["common.config"]
        
        Utils --> |"provides"| Search["Quote Search"]
        Utils --> |"provides"| Caching["Result Caching"]
        Utils --> |"provides"| DataProc["Data Processing"]
        
        subgraph "External APIs"
            Common --> |"HTTP requests"| Eastmoney["Eastmoney Data Service"]
        end
    end
```

Sources: [efinance/__init__.py:5-11](), [README.md:10-14]()

## Core Components

The `efinance` library is structured around four main asset-specific modules, each providing specialized functions for retrieving and processing data related to their respective asset classes.

### Asset-Specific Modules

Each asset-specific module provides targeted functions for retrieving and processing financial data:

| Module | Description | Key Features |
|--------|-------------|--------------|
| `stock` | Stock market data retrieval | Historical quotes, real-time quotes, company performance, shareholder info, market data |
| `fund` | Fund data retrieval | Fund net values, real-time rates, investment positions, fund managers |
| `bond` | Bond market data retrieval | Bond info, real-time quotes, historical data, bill data |
| `futures` | Futures market data retrieval | Futures base info, real-time quotes, historical data, deal details |

Sources: [README.md:57-169](), [README.md:243-264](), [README.md:295-314](), [README.md:362-383]()

### Common Infrastructure

The common infrastructure provides shared functionality used across asset-specific modules:

```mermaid
flowchart TB
    subgraph "Common Infrastructure"
        direction TB
        CommonGetter["common.getter module"]
        CommonConfig["common.config module"]
        Utils["utils module"]
        Session["Shared Session Management"]
    end
    
    subgraph "Asset Modules"
        Stock["stock"]
        Fund["fund"]
        Bond["bond"]
        Futures["futures"]
    end
    
    Stock --> CommonGetter
    Fund --> CommonGetter
    Bond --> CommonGetter
    Futures --> CommonGetter
    
    CommonGetter --> Utils
    CommonGetter --> CommonConfig
    
    Utils --> Session
    
    subgraph "Utils Functionality"
        direction LR
        Search["Quote Search"]
        Cache["Cache Management"]
        DataProcessing["DataFrame Processing"]
        TypeConversion["Data Type Conversion"]
    end
    
    Utils --> Search
    Utils --> Cache
    Utils --> DataProcessing
    Utils --> TypeConversion
```

Sources: [README.md:18-42]()

## Data Retrieval Process

The `efinance` system follows a consistent data flow pattern for retrieving and processing financial data:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant AssetModule as "Asset Module (stock/fund/bond/futures)"
    participant Common as "Common Infrastructure"
    participant API as "Eastmoney API"
    participant DataProc as "Data Processing"
    
    Client->>AssetModule: Call data retrieval function
    AssetModule->>Common: Delegate request
    Common->>API: HTTP request with parameters
    API-->>Common: JSON response
    Common->>DataProc: Process raw data
    DataProc->>DataProc: Extract via jsonpath
    DataProc->>DataProc: Convert data types
    DataProc->>DataProc: Rename columns
    DataProc->>DataProc: Format as DataFrame
    DataProc-->>Common: Structured DataFrame
    Common-->>AssetModule: Process asset-specific data
    AssetModule-->>Client: Return results
```

Sources: [README.md:57-142](), [changelog.md:226-234]()

## Key Features

### Stock Data Retrieval

The stock module provides comprehensive functionality for retrieving various types of stock market data:

- Historical K-line data (daily, minute-level)
- Real-time quotes for multiple markets (including A shares, ETFs)
- Company performance metrics and financial indicators
- Shareholder information and changes
- Sector/industry data
- Trading volume details and capital flow

Examples of usage include retrieving historical quotes for domestic and international stocks, ETFs, as well as real-time market data.

Sources: [README.md:57-142](), [README.md:171-241]()

### Fund Data Retrieval

The fund module allows users to:

- Retrieve fund historical net values
- Get fund portfolio compositions
- Obtain real-time fund estimates
- Access fund manager information

Sources: [README.md:243-292]()

### Bond Data Retrieval

The bond module provides:

- Real-time bond market quotes
- Historical bond price data
- Convertible bond information
- Bond-specific metrics

Sources: [README.md:295-356]()

### Futures Data Retrieval

The futures module offers:

- Access to futures market basic information
- Real-time futures quotes
- Historical futures price data
- Trading details for futures contracts

Sources: [README.md:362-430]()

## Performance Optimizations

`efinance` implements several optimizations to enhance performance and user experience:

1. **Session Management**: Utilizes connection pooling and retry mechanisms to improve HTTP request efficiency
2. **Result Caching**: Implements caching for search results and frequently accessed data
3. **Parallel Processing**: Employs concurrent data retrieval for improved performance with large datasets

Sources: [changelog.md:226-234](), [changelog.md:158-161]()

## Recent Enhancements

Recent updates to the library have introduced several enhancements and new features:

- Support for additional markets (including the Guangzhou Futures Exchange)
- Enhanced options for retrieving quote history
- Bug fixes for real-time quotes pagination
- Performance optimizations for company performance and holder number retrieval
- Support for Python 3.10+

Sources: [changelog.md:1-164]()

## Summary

`efinance` offers a well-structured, modular approach to accessing financial market data from Eastmoney's services. Its architecture balances specialized asset-type functionality with shared infrastructure, making it both powerful for users and maintainable for developers. The library provides a comprehensive set of tools for retrieving and processing various types of financial data, supporting a wide range of analysis and trading system needs.

Sources: [README.md:10-14](), [README.md:485-495]()

---

