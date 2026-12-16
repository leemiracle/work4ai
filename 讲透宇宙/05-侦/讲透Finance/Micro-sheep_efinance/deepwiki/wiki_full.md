# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/conf.py](docs/conf.py)
- [docs/install.md](docs/install.md)
- [docs/requirements.txt](docs/requirements.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for installing and configuring the efinance library, a Python package designed to retrieve financial data from Eastmoney's data services. For information about the overall system architecture, see [System Architecture](#1.2).

## System Requirements

Before installing efinance, ensure your system meets the following requirements:

* **Python Version**: 3.6 or higher (compatible up to Python 3.12)
* **Operating System**: Cross-platform (Windows, macOS, Linux)

## Installation Methods

efinance can be installed using several methods, depending on your needs and environment.

```mermaid
flowchart TD
    Start["Installation Methods"] --> Pip["pip install"]
    Start --> Docker["Docker Installation"]
    Start --> Source["Source Installation (Development)"]
    
    Pip --> PipInstall["pip install efinance"]
    Pip --> PipUpgrade["pip install efinance --upgrade"]
    
    Docker --> DockerClone["git clone repository"]
    DockerClone --> DockerBuild["docker build -t efinance ."]
    DockerBuild --> DockerRun["docker run -it efinance"]
    
    Source --> SourceClone["git clone repository"]
    SourceClone --> SourceInstall["pip install -e ."]
```

Sources: [docs/install.md:1-34](). [pyproject.toml:1-34]()

### Pip Installation (Recommended)

The simplest way to install efinance is using pip:

```bash
pip install efinance
```

To update to the latest version:

```bash
pip install efinance --upgrade
```

### Docker Installation

For isolated environments or to avoid dependency conflicts, you can use Docker:

```bash
# Clone the repository
git clone https://github.com/Micro-sheep/efinance

# Navigate to the project directory
cd efinance

# Build the Docker image
docker build -t efinance . --no-cache

# Run the container in interactive mode
docker run --rm -it efinance
```

Alternatively, you can use docker-compose:

```bash
# Clone the repository
git clone https://github.com/Micro-sheep/efinance

# Navigate to the project directory
cd efinance

# Start using docker-compose
docker-compose up
```

Sources: [docs/install.md:15-26](). [docker-compose.yaml:1-10](). [.env:1-5]()

### Source Installation (for Development)

If you want to modify the library or contribute to its development:

```bash
git clone https://github.com/Micro-sheep/efinance
cd efinance
pip install -e .
```

This installs efinance in development mode, allowing you to modify the source code and immediately see the effects.

Sources: [docs/install.md:28-34]()

## Dependencies

efinance relies on several Python libraries to function properly. These dependencies are automatically installed when using pip.

```mermaid
graph TD
    efinance["efinance"]
    
    subgraph "HTTP & API Interaction"
        requests["requests
        HTTP requests to Eastmoney API"]
        bs4["beautifulsoup4
        HTML parsing"]
        retry["retry
        Automatic retry mechanism"]
    end
    
    subgraph "Data Processing"
        pandas["pandas
        DataFrame operations"]
        jsonpath["jsonpath
        JSON data extraction"]
    end
    
    subgraph "User Interface & Performance"
        tqdm["tqdm
        Progress bars"]
        rich["rich
        Rich text formatting"]
        multitasking["multitasking
        Concurrent data retrieval"]
    end
    
    efinance --> requests
    efinance --> bs4
    efinance --> retry
    efinance --> pandas
    efinance --> jsonpath
    efinance --> tqdm
    efinance --> rich
    efinance --> multitasking
```

Sources: [requirements.txt:1-8]()

### Core Dependencies

The following table lists the core dependencies of efinance:

| Dependency | Purpose |
|------------|---------|
| requests | Handles HTTP requests to the Eastmoney API |
| pandas | Processes and structures financial data into DataFrames |
| jsonpath | Extracts data from JSON responses |
| retry | Provides automatic retry mechanisms for API requests |
| multitasking | Enables concurrent data retrieval operations |
| tqdm | Displays progress bars for long-running operations |
| rich | Enhances console output with formatting |
| beautifulsoup4 | Parses HTML content when needed |

Sources: [requirements.txt:1-8]()

## Environment Configuration

efinance requires minimal configuration to get started. The package automatically configures itself with default settings suitable for most use cases.

### Docker Environment Settings

When using Docker, the following environment variables are set by default:

```
APP_WORKING_DIR=/app
LANG=C.UTF-8
```

The `LANG` environment variable is set to ensure proper handling of Chinese characters in the data retrieved from Eastmoney.

Sources: [.env:1-5]()

## Verification and First Steps

After installation, you can verify that efinance is working correctly by running a simple query:

```python
import efinance as ef

# Get real-time stock quotes for example stocks
stock_df = ef.stock.get_quote_history('000001')
print(stock_df.head())
```

This should return a pandas DataFrame containing historical quotes for the specified stock.

## Compatibility and Version Information

efinance is compatible with Python versions 3.6 through 3.12. The current stable release version is 0.5.5.2.

```mermaid
graph LR
    subgraph "Python Compatibility"
        py36["Python 3.6"]
        py37["Python 3.7"]
        py38["Python 3.8"]
        py39["Python 3.9"]
        py310["Python 3.10"]
        py311["Python 3.11"]
        py312["Python 3.12"]
    end
    
    efinance --> py36
    efinance --> py37
    efinance --> py38
    efinance --> py39
    efinance --> py310
    efinance --> py311
    efinance --> py312
    
    efinance["efinance v0.5.5.2"]
```

Sources: [pyproject.toml:5-21]()

## Additional Resources

- GitHub Repository: [https://github.com/Micro-sheep/efinance](https://github.com/Micro-sheep/efinance)
- Documentation: [https://efinance.readthedocs.io](https://efinance.readthedocs.io)

The next steps after installation would be to explore the various modules and functions offered by efinance. For details on the system architecture and components, see [System Architecture](#1.2) and [Core Components](#2).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [efinance/__init__.py](efinance/__init__.py)
- [efinance/common/config.py](efinance/common/config.py)
- [efinance/config/__init__.py](efinance/config/__init__.py)
- [efinance/shared/__init__.py](efinance/shared/__init__.py)

</details>



This document describes the overall architecture of the `efinance` package, explaining how the system components are organized and interact with each other. It provides technical details about the design patterns, data flow, and key infrastructure elements that enable the retrieval of financial data from Eastmoney's data services.

For information about installing and setting up the package, please see [Installation & Setup](#1.1). For details about individual asset-specific modules, see the documentation for [Stock Module](#3), [Fund Module](#4), [Bond Module](#5), and [Futures Module](#6).

## 1. High-Level Architecture Overview

The `efinance` package is designed with a modular architecture organized around different financial asset types while sharing common infrastructure components.

```mermaid
graph TD
    subgraph "Client Code"
        Client["User Application"]
    end
    
    Client --> |"API Calls"| EAPI["efinance API"]
    
    subgraph "efinance Package"
        EAPI --> |"imports"| AssetModules["Asset-Specific Modules"]
        EAPI --> |"imports"| Utils["utils"]
        
        subgraph "Asset-Specific Modules"
            Stock["stock"]
            Fund["fund"]
            Bond["bond"]
            Futures["futures"]
        end
        
        subgraph "Common Infrastructure"
            Common["common"]
            Common --> CommonGetter["common.getter"]
            Common --> CommonConfig["common.config"]
            Utils --> Search["Quote Search"]
            Utils --> DataProcessing["Data Processing"]
            Utils --> Cache["Caching Mechanism"]
            Session["shared.session"]
        end
        
        AssetModules --> Common
        AssetModules --> Utils
        Utils --> Session
    end
    
    subgraph "External Services"
        EastmoneyAPI["Eastmoney API"]
    end
    
    Session --> |"HTTP Requests"| EastmoneyAPI
    EastmoneyAPI --> |"JSON Response"| Session
```

Sources: [efinance/__init__.py:5-11](), [efinance/common/config.py:1-184](), [efinance/shared/__init__.py:1-39]()

## 2. Core Components and Their Roles

### 2.1 Asset-Specific Modules

These modules provide specialized interfaces for different financial instruments:

| Module | Description | Key Functionality |
|--------|-------------|-------------------|
| stock | Handles stock market data | Real-time quotes, historical data, company performance, shareholder info |
| fund | Handles fund-related data | Fund net values, real-time rates, investment positions, distribution |
| bond | Handles bond market data | Bond info, real-time quotes, historical data, bill data |
| futures | Handles futures market data | Futures base info, real-time quotes, historical data, deal details |

Each asset module offers functions specific to the financial instrument it represents while relying on shared infrastructure for common tasks.

Sources: [efinance/__init__.py:5-11](), [changelog.md:119-123]()

### 2.2 Common Infrastructure Components

```mermaid
graph TD
    subgraph "Common Infrastructure"
        CommonGetter["common.getter
        - Quote history retrieval
        - Real-time quotes
        - Bill data"]
        
        CommonConfig["common.config
        - MarketType enum
        - Field mappings
        - Request headers
        - Market numbers"]
        
        Utils["utils
        - Quote search
        - Data conversion
        - DataFrame processing"]
        
        Session["shared.session
        - CustomedSession
        - Connection pooling
        - Request retry mechanism"]
        
        Cache["Caching
        - Search results
        - Base info
        - JSON file storage"]
    end
    
    Utils --> Session
    Utils --> Cache
    CommonGetter --> CommonConfig
    CommonGetter --> Session
```

Sources: [efinance/common/config.py:7-184](), [efinance/shared/__init__.py:11-39](), [efinance/config/__init__.py:1-12]()

## 3. Data Flow Architecture

The following diagram illustrates how data flows through the system, from user request to dataframe response:

```mermaid
flowchart LR
    User["Client Code"] -->|"Function Call"| AssetModule["Asset Module
    (stock/fund/bond/futures)"]
    
    AssetModule -->|"Delegates Request"| CommonGetter["common.getter"]
    
    CommonGetter -->|"Configures Request"| CommonConfig["common.config
    - Market types
    - Field mappings
    - Request headers"]
    
    CommonGetter -->|"Uses"| Session["shared.session
    - Connection pooling
    - Retry mechanism
    - Timeout: 180s"]
    
    Session -->|"HTTP Request"| EastmoneyAPI["Eastmoney API"]
    
    EastmoneyAPI -->|"JSON Response"| Session
    
    Session -->|"Raw JSON"| CommonGetter
    
    CommonGetter -->|"Data Processing"| DataProcessing["Data Processing Pipeline"]
    
    subgraph "Data Processing Pipeline"
        direction TB
        JsonExtraction["JSON Path Extraction"]
        -->|"Raw Data"| TypeConversion["Data Type Conversion (to_numeric)"]
        -->|"Structured Data"| ColumnRenaming["Column Renaming"]
        -->|"Clean Data"| FinalDF["Final DataFrame"]
    end
    
    DataProcessing -->|"DataFrame"| User
```

Sources: [efinance/shared/__init__.py:11-22](), [efinance/common/config.py:99-161]()

## 4. Session Management and Request Handling

The system uses a custom session management approach to optimize network requests to the Eastmoney API:

```mermaid
graph TD
    subgraph "Session Management"
        CustomSession["CustomedSession
        - Default timeout: 180s"]
        
        Adapter["HTTPAdapter
        - pool_connections: MAX_CONNECTIONS
        - pool_maxsize: MAX_CONNECTIONS
        - max_retries: 5"]
        
        CustomSession -->|"Uses"| Adapter
    end
    
    subgraph "HTTP Configuration"
        MAX_CONNECTIONS["MAX_CONNECTIONS = 50"]
    end
    
    Adapter -->|"Configured with"| MAX_CONNECTIONS
    
    subgraph "Request Flow"
        Request["Asset Module Function Call"]
        -->|"Uses session"| CustomSession
        -->|"Makes request to"| API["Eastmoney API"]
        -->|"JSON Response"| Processing["Data Processing"]
    end
```

The session management system provides several important benefits:
- Connection pooling (up to 50 connections)
- Automatic retry mechanism (up to 5 retries)
- Extended timeout (180 seconds) for handling slow responses
- Efficient handling of concurrent requests

Sources: [efinance/shared/__init__.py:11-22](), [efinance/config/__init__.py:11-12]()

## 5. Caching Mechanisms

The system implements caching to improve performance and reduce redundant API calls:

```mermaid
graph TD
    subgraph "Caching System"
        SEARCH_CACHE["SEARCH_RESULT_DICT
        - In-memory cache for search results"]
        
        BASE_INFO_CACHE["BASE_INFO_CACHE
        - In-memory cache for quote information"]
        
        CACHE_FILE["search-cache.json
        - Persistent file cache"]
    end
    
    subgraph "Cache Management"
        SearchRequest["Search Request"]
        -->|"Check cache"| CacheCheck{"Cache hit?"}
        
        CacheCheck -->|"Yes"| ReturnCache["Return cached result"]
        CacheCheck -->|"No"| MakeRequest["Make API request"]
        -->|"Store result"| SEARCH_CACHE
        
        SEARCH_CACHE -->|"Persist to"| CACHE_FILE
    end
```

The caching system includes:
- In-memory dictionaries for quick access to frequently used data
- File-based persistence (JSON) to maintain cache between sessions
- Separate caches for search results and base information

Sources: [efinance/shared/__init__.py:24-37](), [efinance/config/__init__.py:4-9]()

## 6. Configuration System

The configuration system provides constants and settings used throughout the package:

### 6.1 Market Type Configuration

The system uses an enumeration to represent different market types:

```mermaid
classDiagram
    class MarketType {
        <<enum>>
        A_stock
        A_stock_index
        B_stock
        index
        STAR_market
        CSI_free_float
        NEEQ
        BK
        Hongkong
        US_stock
        London_stock
        London_stock_IOB
        universal_index
        SIX_Swiss
        +has_value(value) bool
    }
```

Sources: [efinance/common/config.py:7-26]()

### 6.2 Field Mappings Configuration

The system defines several field mapping dictionaries to transform API responses:

| Configuration | Purpose | Example Fields |
|---------------|---------|---------------|
| EASTMONEY_KLINE_FIELDS | Maps K-line data fields | 日期, 开盘, 收盘, 最高, 最低, 成交量 |
| EASTMONEY_QUOTE_FIELDS | Maps quote data fields | 代码, 名称, 涨跌幅, 最新价, 成交量 |
| EASTMONEY_HISTORY_BILL_FIELDS | Maps historical bill data | 日期, 主力净流入, 小单净流入 |
| EASTMONEY_BASE_INFO_FIELDS | Maps base info fields | 代码, 名称, 市盈率(动), 市净率 |

Sources: [efinance/common/config.py:99-183]()

## 7. Module Dependency Structure

The following diagram shows the dependency relationships between the major components:

```mermaid
graph TD
    User["Client Code"] -->|"Imports"| EfinanceAPI["efinance API"]
    
    EfinanceAPI -->|"Provides"| Stock["stock module"]
    EfinanceAPI -->|"Provides"| Fund["fund module"]
    EfinanceAPI -->|"Provides"| Bond["bond module"]
    EfinanceAPI -->|"Provides"| Futures["futures module"]
    EfinanceAPI -->|"Provides"| Utils["utils module"]
    
    Stock -->|"Uses"| CommonGetter["common.getter"]
    Fund -->|"Uses"| CommonGetter
    Bond -->|"Uses"| CommonGetter
    Futures -->|"Uses"| CommonGetter
    
    Stock -->|"Uses"| Utils
    Fund -->|"Uses"| Utils
    Bond -->|"Uses"| Utils
    Futures -->|"Uses"| Utils
    
    CommonGetter -->|"Uses"| CommonConfig["common.config"]
    Utils -->|"Uses"| Session["shared.session"]
    
    subgraph "External Dependencies"
        Pandas["pandas"]
        Requests["requests"]
        JsonPath["jsonpath"]
    end
    
    Utils -->|"Depends on"| Pandas
    Session -->|"Extends"| Requests
    CommonGetter -->|"Uses"| JsonPath
```

Sources: [efinance/__init__.py:5-11]()

## 8. Design Evolution and Significant Changes

The architecture has evolved significantly over time, with notable changes including:

1. Abstraction of common functionality from asset-specific modules into the `common` module (v0.3.5)
2. Addition of session management for better connection handling (v0.3.1)
3. Implementation of caching mechanisms for search results (v0.3.0)
4. Introduction of JSON path for more efficient data extraction (v0.3.0)
5. Enhancement of modular design with clear separation between asset types

```mermaid
timeline
    title "Major Architectural Evolution"
    section Initial Design
        v0.3.0 : "Added search result caching"
        v0.3.0 : "Implemented jsonpath for parsing"
    section Infrastructure Improvements  
        v0.3.1 : "Added session mechanism"
        v0.3.5 : "Created common module"
        v0.3.5 : "Extracted shared functionality"
    section Feature Expansion
        v0.4.6 : "Enhanced common module configurations"
        v0.5.0 : "Added extensible market types"
```

Sources: [changelog.md:214-223](), [changelog.md:251-270]()

## 9. Summary

The `efinance` package utilizes a modular architecture with the following key characteristics:

1. **Asset-Specific Modules**: Specialized interfaces for different financial instruments (stock, fund, bond, futures)
2. **Common Infrastructure**: Shared components for network communication, data processing, and configuration
3. **Layered Design**: Clear separation between user-facing APIs and underlying implementation details
4. **Optimized Networking**: Custom session management with connection pooling and retry mechanisms
5. **Efficient Data Processing**: Consistent pipeline for transforming API responses into pandas DataFrames
6. **Performance Enhancements**: Caching mechanisms for frequently accessed data

This architecture enables efficient financial data retrieval while providing a clean, intuitive API for users.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efinance/common/__init__.py](efinance/common/__init__.py)
- [efinance/common/config.py](efinance/common/config.py)
- [efinance/common/getter.py](efinance/common/getter.py)
- [efinance/utils/__init__.py](efinance/utils/__init__.py)

</details>



The Core Components of efinance provide the foundational infrastructure that powers all asset-specific modules (stock, fund, bond, futures). This page documents the shared components that handle data retrieval, processing, and configuration across the library. For asset-specific functionality, see the respective module documentation: [Stock Module](#3), [Fund Module](#4), [Bond Module](#5), and [Futures Module](#6).

## Core Component Architecture

The following diagram illustrates the relationships between the core components and how they support the asset-specific modules:

```mermaid
flowchart TB
    subgraph "Asset-Specific Modules"
        Stock["stock module"]
        Fund["fund module"]
        Bond["bond module"]
        Futures["futures module"]
    end

    subgraph "Core Components"
        CommonGetter["common.getter
        - get_quote_history()
        - get_realtime_quotes_by_fs()
        - get_latest_quote()
        - get_deal_detail()"]

        Utils["utils
        - to_numeric
        - get_quote_id()
        - search_quote()
        - rename_dataframe_and_series()"]

        Config["common.config
        - MarketType enum
        - MARKET_NUMBER_DICT
        - EASTMONEY_*_FIELDS mappings"]

        Session["shared.session
        - HTTP request handling
        - Connection pooling"]
    end

    Stock --> CommonGetter
    Fund --> CommonGetter
    Bond --> CommonGetter
    Futures --> CommonGetter

    CommonGetter --> Utils
    CommonGetter --> Config
    CommonGetter --> Session

    Utils --> Config
    Utils --> Session
```

Sources: [efinance/common/getter.py:1-601](), [efinance/common/config.py:1-184](), [efinance/utils/__init__.py:1-413]()

## Data Flow Through Core Components

This diagram shows how data flows through the core components, from initial request to processed DataFrame:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant GetterFunc as "common.getter Function"
    participant Utils as "utils Functions"
    participant Session as "shared.session"
    participant Eastmoney as "Eastmoney API"

    Client->>GetterFunc: Call function (e.g., get_quote_history())
    GetterFunc->>Utils: get_quote_id(code)
    Utils->>Utils: search_quote(code)
    Utils-->>GetterFunc: quote_id
    GetterFunc->>Session: HTTP request
    Session->>Eastmoney: API call with params
    Eastmoney-->>Session: JSON response
    Session-->>GetterFunc: JSON data
    GetterFunc->>GetterFunc: Extract data using jsonpath
    GetterFunc->>GetterFunc: Convert to DataFrame
    GetterFunc->>Utils: Apply to_numeric decorator
    Utils->>GetterFunc: Processed DataFrame
    GetterFunc-->>Client: Return clean DataFrame
```

Sources: [efinance/common/getter.py:109-169](), [efinance/common/getter.py:223-313](), [efinance/utils/__init__.py:20-73]()

## Common Data Retrieval Functions

The core data retrieval functionality is implemented in the `common.getter` module. These functions are used by the asset-specific modules to fetch various types of financial data.

| Function | Description | Parameters | Returns |
|----------|-------------|------------|---------|
| `get_quote_history()` | Retrieves historical K-line data for stocks, ETFs, and bonds | `codes`, `beg`, `end`, `klt`, `fqt`, etc. | DataFrame or Dict of DataFrames |
| `get_realtime_quotes_by_fs()` | Gets real-time quotes based on FS filter string | `fs` | DataFrame |
| `get_latest_quote()` | Gets the latest market quotes for securities | `quote_id_list` | DataFrame |
| `get_deal_detail()` | Retrieves transaction details | `quote_id`, `max_count` | DataFrame |
| `get_history_bill()` | Gets historical fund flow data | `code` | DataFrame |
| `get_today_bill()` | Gets intraday minute-level fund flow data | `code` | DataFrame |

The most versatile function is `get_quote_history()`, which can retrieve historical price data with different time intervals and adjust for stock splits:

```mermaid
flowchart LR
    Start["get_quote_history()"]
    CheckType["Check codes type"]
    Single["get_quote_history_single()"]
    Multi["get_quote_history_multi()"]
    ResultSingle["DataFrame"]
    ResultMulti["Dict[code, DataFrame]"]

    Start --> CheckType
    CheckType -->|"codes is str"| Single
    CheckType -->|"codes is List[str]"| Multi
    Single --> ResultSingle
    Multi --> ResultMulti
```

Sources: [efinance/common/getter.py:223-313](), [efinance/common/getter.py:26-106](), [efinance/common/getter.py:489-546]()

## Utility Functions

The `utils` module contains critical functions that support data processing and ID resolution across the library.

### Quote ID Resolution System

A key function is `get_quote_id()`, which converts standard security codes to Eastmoney's proprietary quote IDs needed for API calls:

```mermaid
flowchart TB
    Start["get_quote_id(stock_code)"]
    Search["search_quote(stock_code)"]
    SearchLocal["search_quote_locally()"]
    SearchRemote["Remote API search"]
    Cache["Save to cache"]
    Return["Return quote_id"]

    Start --> Search
    Search -->|"use_local=True"| SearchLocal
    SearchLocal -->|"Cache hit"| Return
    SearchLocal -->|"Cache miss"| SearchRemote
    Search -->|"use_local=False"| SearchRemote
    SearchRemote --> Cache
    Cache --> Return
```

Sources: [efinance/utils/__init__.py:98-138](), [efinance/utils/__init__.py:140-206](), [efinance/utils/__init__.py:209-251]()

### Data Processing Decorators

The `utils` module provides several important decorators that standardize data processing across the library:

1. `to_numeric`: Automatically converts string values to appropriate numeric types in DataFrames
2. `rename_dataframe_and_series`: Renames columns in DataFrames
3. `process_dataframe_and_series`: Applies functions to specific columns

These decorators ensure consistent data processing throughout the codebase and simplify the implementation of data retrieval functions.

Sources: [efinance/utils/__init__.py:20-73](), [efinance/utils/__init__.py:276-315](), [efinance/utils/__init__.py:318-352]()

## Configuration System

The configuration system in `common.config` provides standardized settings used throughout the library.

### Market Type Enumeration

The `MarketType` enum defines the supported market types:

```python
class MarketType(enum.Enum):
    A_stock = "AStock"          # A股
    A_stock_index = "Index"     # A股指数
    B_stock = "BStock"          # B股
    index = "Index"             # 沪深京指数
    STAR_market = "23"          # 科创板
    CSI_free_float = "24"       # 中证系列指数
    NEEQ = "NEEQ"               # 京A，新三板
    BK = "BK"                   # 板块
    Hongkong = "HK"             # 港股
    US_stock = "UsStock"        # 美股
    London_stock = "LSE"        # 英股
    London_stock_IOB = "LSEIOB" # 伦敦交易所国际挂盘册
    universal_index = "UniversalIndex" # 国外指数
    SIX_Swiss = "SIX"           # SIX瑞士股市
```

Sources: [efinance/common/config.py:7-25]()

### Field Mappings

The configuration includes multiple field mapping dictionaries that define the correspondence between API response fields and human-readable column names:

| Configuration Constant | Purpose |
|------------------------|---------|
| `EASTMONEY_KLINE_FIELDS` | Maps API fields to readable column names for K-line data |
| `EASTMONEY_QUOTE_FIELDS` | Maps API fields to readable column names for quote data |
| `EASTMONEY_HISTORY_BILL_FIELDS` | Maps API fields for historical fund flow data |
| `EASTMONEY_BASE_INFO_FIELDS` | Maps API fields for security base information |

Sources: [efinance/common/config.py:99-183]()

### Market and Filter Configurations

The configuration system defines two critical dictionaries that control market filtering:

1. `MARKET_NUMBER_DICT`: Maps market codes to readable market names
2. `FS_DICT`: Provides filter strings for querying different market segments

These configurations allow fine-grained control over which securities are retrieved by the data functions.

Sources: [efinance/common/config.py:36-97]()

## Data Processing Pipeline

The core components implement a consistent data processing pipeline that transforms raw API responses into clean, usable DataFrames:

```mermaid
flowchart LR
    API["Eastmoney API"]
    JSON["JSON Response"]
    Extract["jsonpath Extraction"]
    DataFrame["Raw DataFrame"]
    TypeConversion["to_numeric Conversion"]
    ColumnRename["Column Renaming"]
    Clean["Clean DataFrame"]

    API --> JSON
    JSON --> Extract
    Extract --> DataFrame
    DataFrame --> TypeConversion
    TypeConversion --> ColumnRename
    ColumnRename --> Clean
```

Key aspects of this pipeline include:

1. **JSON Extraction**: Most functions use `jsonpath` to extract data from nested JSON responses
2. **Numeric Conversion**: The `to_numeric` decorator automatically converts string data to appropriate numeric types
3. **Column Renaming**: API field codes are mapped to readable column names using the configuration dictionaries
4. **Result Consistency**: All functions return pandas DataFrames with consistent column naming

This standardized pipeline ensures that clients receive clean, usable data regardless of which data retrieval function they call.

Sources: [efinance/common/getter.py:109-169](), [efinance/utils/__init__.py:20-73](), [efinance/common/config.py:99-183]()

## Concurrency and Performance Features

The core components include several features to optimize performance when retrieving data:

1. **Multitasking**: The `get_quote_history_multi()` function uses the `multitasking` library to fetch data for multiple securities concurrently
2. **ThreadPoolExecutor**: Some functions like `get_realtime_quotes_by_fs()` use `ThreadPoolExecutor` for parallel processing
3. **Retry Mechanism**: Critical functions are decorated with `@retry` to automatically handle transient errors
4. **Caching**: Quote IDs and search results are cached to reduce redundant API calls

These features ensure that efinance can efficiently retrieve large volumes of financial data with minimal latency.

Sources: [efinance/common/getter.py:171-220](), [efinance/common/getter.py:77-78](), [efinance/utils/__init__.py:209-251]()

---

# Page: Common Data Retrieval

# Common Data Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efinance/common/__init__.py](efinance/common/__init__.py)
- [efinance/common/getter.py](efinance/common/getter.py)
- [efinance/config/__init__.py](efinance/config/__init__.py)
- [efinance/shared/__init__.py](efinance/shared/__init__.py)

</details>



## Purpose and Overview

This page documents the common data retrieval functions in the `efinance` package that serve as the foundation for accessing financial data across all asset-specific modules. These functions provide a standardized interface for fetching various types of financial data from Eastmoney's API services, handling HTTP requests, processing responses, and returning well-structured pandas DataFrames.

For asset-specific data retrieval functions, see [Stock Module](#3), [Fund Module](#4), [Bond Module](#5), and [Futures Module](#6).

## Architecture Overview

The common data retrieval system serves as the core infrastructure layer that asset-specific modules leverage to fetch data.

```mermaid
flowchart TB
    Client["Client Code"] --> |"Calls"| AssetModules["Asset Modules\n(stock/fund/bond/futures)"]
    AssetModules --> |"Delegates to"| CommonGetters["common.getter Functions"]
    CommonGetters --> |"HTTP Request"| EastmoneyAPI["Eastmoney API"]
    EastmoneyAPI --> |"JSON Response"| CommonGetters
    CommonGetters --> |"Processes"| DataFrames["Pandas DataFrames"]
    DataFrames --> Client
    
    CommonGetters --> |"Uses"| Session["CustomedSession\n(with timeout & retries)"]
    CommonGetters --> |"Caches"| Cache["Search & Base Info Cache"]
```

Sources: `efinance/common/getter.py`, `efinance/shared/__init__.py`

## Core Data Retrieval Functions

The common module provides several key functions for retrieving different types of financial data:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_quote_history` | Retrieves historical K-line data for stocks, ETFs, and bonds | DataFrame or Dict[str, DataFrame] |
| `get_latest_quote` | Gets the latest market quotes | DataFrame |
| `get_realtime_quotes_by_fs` | Retrieves real-time market quotes based on a filter string | DataFrame |
| `get_history_bill` | Gets historical fund flow data | DataFrame |
| `get_today_bill` | Gets intraday fund flow data | DataFrame |
| `get_deal_detail` | Gets transaction details for the latest trading day | DataFrame |
| `get_base_info` | Retrieves basic information about a security | Series |
| `get_latest_ndays_quote` | Gets the most recent n-days of 1-minute K-line data | DataFrame |

Sources: `efinance/common/getter.py`, `efinance/common/__init__.py`

### Function Relationships

```mermaid
flowchart TB
    get_quote_history["get_quote_history()"] --> |"Single code"| get_quote_history_single["get_quote_history_single()"]
    get_quote_history --> |"Multiple codes"| get_quote_history_multi["get_quote_history_multi()"]
    get_quote_history_multi --> |"Per code"| get_quote_history_single
    
    get_quote_history_single --> |"Uses"| get_quote_id["get_quote_id()"]
    get_latest_quote["get_latest_quote()"] --> |"Uses"| EASTMONEY_QUOTE_FIELDS["EASTMONEY_QUOTE_FIELDS"]
    get_base_info["get_base_info()"] --> |"Uses"| EASTMONEY_BASE_INFO_FIELDS["EASTMONEY_BASE_INFO_FIELDS"]
    
    get_latest_ndays_quote["get_latest_ndays_quote()"] --> |"Uses"| get_quote_id
    get_history_bill["get_history_bill()"] --> |"Uses"| get_quote_id
    get_today_bill["get_today_bill()"] --> |"Uses"| get_quote_id
    get_deal_detail["get_deal_detail()"] --> |"Uses"| get_base_info
    
    get_quote_history_single --> |"Decorates with"| to_numeric["to_numeric"]
    get_latest_quote --> |"Decorates with"| to_numeric
    get_realtime_quotes_by_fs["get_realtime_quotes_by_fs()"] --> |"Decorates with"| to_numeric
```

Sources: `efinance/common/getter.py`

## Data Processing Pipeline

All common data retrieval functions follow a consistent pattern for fetching and processing data:

```mermaid
flowchart LR
    HttpRequest["HTTP Request \nto Eastmoney API"] --> JsonResponse["JSON Response"]
    JsonResponse --> |"Extract with jsonpath"| RawData["Raw Data"]
    RawData --> |"Convert to"| DataFrame["Pandas DataFrame"]
    DataFrame --> |"Apply to_numeric"| NumericDF["Numeric DataFrame"]
    NumericDF --> |"Rename columns"| FinalDF["Final DataFrame"]
```

Sources: `efinance/common/getter.py`

## Historical Data Retrieval

The `get_quote_history` function is the primary method for retrieving historical K-line data. It supports various time intervals and adjustment methods.

### Function Signature and Parameters

```python
def get_quote_history(
    codes: Union[str, List[str]],
    beg: str = "19000101",
    end: str = "20500101",
    klt: int = 101,
    fqt: int = 1,
    market_type: Union[MarketType, None] = None,
    suppress_error: bool = False,
    use_id_cache: bool = True,
    **kwargs,
) -> Union[pd.DataFrame, Dict[str, pd.DataFrame]]
```

Key parameters:
- `codes`: Single code or list of codes to retrieve data for
- `beg` and `end`: Date range in "YYYYMMDD" format
- `klt`: Time interval (e.g., daily, weekly, monthly)
- `fqt`: Price adjustment method
- `market_type`: Market type filter (A-shares, Hong Kong, US, etc.)

Sources: `efinance/common/getter.py:223-313`

### Implementation Flow

```mermaid
flowchart TB
    subgraph "get_quote_history Implementation"
        InputCheck["Check input type"]
        InputCheck --> |"Single code"| SingleFetch["Call get_quote_history_single"]
        InputCheck --> |"Multiple codes"| MultiFetch["Call get_quote_history_multi"]
        MultiFetch --> |"For each code"| MultiTask["Create multitasking tasks"]
        MultiTask --> |"Process in parallel"| Aggregate["Aggregate results"]
    end
```

Sources: `efinance/common/getter.py:223-313`

### Time Interval Options

| klt Value | Time Interval |
|-----------|---------------|
| 1 | 1 minute |
| 5 | 5 minutes |
| 15 | 15 minutes |
| 30 | 30 minutes |
| 60 | 60 minutes |
| 101 | Daily (default) |
| 102 | Weekly |
| 103 | Monthly |

Sources: `efinance/common/getter.py:246-255`

### Price Adjustment Methods

| fqt Value | Adjustment Method |
|-----------|-------------------|
| 0 | No adjustment |
| 1 | Forward adjustment (default) |
| 2 | Backward adjustment |

Sources: `efinance/common/getter.py:260-263`

## Real-time Data Retrieval

The library provides multiple functions for retrieving real-time market data:

### get_latest_quote

Retrieves the latest market quotes for one or more securities.

```python
def get_latest_quote(quote_id_list: Union[str, List[str]], **kwargs) -> pd.DataFrame
```

Example usage:
```python
# Get latest quotes for multiple securities
quotes = get_latest_quote(['1.600159', '0.300750'])
```

Sources: `efinance/common/getter.py:489-546`

### get_realtime_quotes_by_fs

Retrieves real-time quotes for securities matching a filter string.

```python
def get_realtime_quotes_by_fs(fs: str, **kwargs) -> pd.DataFrame
```

Sources: `efinance/common/getter.py:27-106`

### get_latest_ndays_quote

Retrieves the most recent n-days of 1-minute K-line data.

```python
def get_latest_ndays_quote(code: str, ndays: int = 1, **kwargs) -> pd.DataFrame
```

Sources: `efinance/common/getter.py:550-600`

## Fund Flow Data Retrieval

The library provides functions to analyze capital flows into and out of securities:

### get_history_bill

Retrieves historical fund flow data for a security.

```python
def get_history_bill(code: str) -> pd.DataFrame
```

Sources: `efinance/common/getter.py:316-361`

### get_today_bill

Retrieves intraday minute-level fund flow data for a security.

```python
def get_today_bill(code: str) -> pd.DataFrame
```

Sources: `efinance/common/getter.py:364-411`

## Transaction and Basic Information

### get_deal_detail

Retrieves transaction details for the latest trading day.

```python
def get_deal_detail(quote_id: str, max_count: int = 1000000) -> pd.DataFrame
```

Sources: `efinance/common/getter.py:438-485`

### get_base_info

Retrieves basic information about a security.

```python
def get_base_info(quote_id: str) -> pd.Series
```

Sources: `efinance/common/getter.py:414-434`

## Implementation Details

### HTTP Session Management

The library uses a custom HTTP session with connection pooling and retry mechanisms:

```mermaid
flowchart TB
    subgraph "Session Configuration"
        CustomedSession["CustomedSession class"]
        Timeout["Default timeout: 180s"]
        Adapter["HTTPAdapter"]
        ConnectionPool["Pool connections: MAX_CONNECTIONS"]
        MaxRetries["Max retries: 5"]
    end
    
    CustomedSession --> Timeout
    CustomedSession --> Adapter
    Adapter --> ConnectionPool
    Adapter --> MaxRetries
```

Sources: `efinance/shared/__init__.py:11-22`, `efinance/config/__init__.py:11`

### Caching Mechanism

The library implements caching to improve performance:

```mermaid
flowchart TB
    subgraph "Cache Types"
        SearchCache["SEARCH_RESULT_DICT\n(Keyword search cache)"]
        BaseInfoCache["BASE_INFO_CACHE\n(Quote ID info cache)"]
    end
    
    subgraph "Cache Usage"
        LoadCache["Load from file on startup"]
        UseCache["Use in data retrieval functions"]
    end
    
    SearchCache --> LoadCache
    BaseInfoCache --> UseCache
```

Sources: `efinance/shared/__init__.py:24-38`, `efinance/common/getter.py:458`

### Parallel Processing

For retrieving data for multiple securities, the library uses parallel processing:

```mermaid
flowchart TB
    subgraph "Multi-Processing Approach"
        MultiTask["@multitasking.task decorator"]
        ThreadPool["ThreadPoolExecutor"]
        ProgressBar["tqdm Progress Bar"]
    end
    
    subgraph "Control Flow"
        StartTasks["Start tasks for each code"]
        LimitConnections["Limit active connections"]
        WaitForTasks["Wait for all tasks to complete"]
    end
    
    MultiTask --> StartTasks
    ThreadPool --> StartTasks
    StartTasks --> LimitConnections
    LimitConnections --> WaitForTasks
    ProgressBar --> WaitForTasks
```

Sources: `efinance/common/getter.py:171-220`, `efinance/config/__init__.py:11`

## Error Handling and Robustness

The library implements several mechanisms to handle errors and ensure robustness:

1. **Retry Decorator**: The `@retry` decorator is applied to functions like `get_quote_history_multi` to retry failed operations.

2. **Empty DataFrame Fallback**: When data retrieval fails, functions return empty DataFrames with appropriate column structures.

3. **Error Suppression**: The `suppress_error` parameter allows callers to control error propagation.

4. **Connection Management**: The session manager implements timeouts, connection pooling, and retry mechanisms.

Sources: `efinance/common/getter.py:192`, `efinance/common/getter.py:156-159`, `efinance/shared/__init__.py:13`

## Conclusion

The common data retrieval module forms the foundation of the `efinance` package's data access capabilities. By providing standardized functions for fetching different types of financial data, it enables the asset-specific modules to focus on specialized functionality while sharing a common infrastructure for data retrieval and processing.

The implementation balances performance optimization through techniques like multitasking and caching with robust error handling and a clean, consistent API. This architecture makes the library both efficient and maintainable while providing a seamless experience for users accessing financial data.

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efinance/api/__init__.py](efinance/api/__init__.py)
- [efinance/stock/utils.py](efinance/stock/utils.py)
- [efinance/utils/__init__.py](efinance/utils/__init__.py)

</details>



This document details the utility functions provided in the `efinance` package that support data transformation, quote searching, and caching mechanisms. These utility functions serve as the underlying infrastructure for the asset-specific modules (stock, fund, bond, futures) described in sections [3](#3), [4](#4), [5](#5), and [6](#6).

## Overview

The utility functions in `efinance` can be categorized into three main groups:

1. **Data Transformation Tools**: Functions that convert, clean, and standardize financial data
2. **Quote Search and ID Management**: Functions that help identify and retrieve security information
3. **DataFrame Processing Utilities**: Functions that rename, filter, and process Pandas DataFrames

```mermaid
flowchart TD
    subgraph "efinance.utils"
        direction TB
        
        subgraph "Data Transformation"
            to_numeric["to_numeric()"]
            to_type["to_type()"]
        end
        
        subgraph "Quote Management"
            Quote["Quote namedtuple"]
            search_quote["search_quote()"]
            search_quote_locally["search_quote_locally()"]
            get_quote_id["get_quote_id()"]
            save_search_result["save_search_result()"]
        end
        
        subgraph "DataFrame Processing"
            rename_df["rename_dataframe_and_series()"]
            process_df["process_dataframe_and_series()"]
        end
        
        subgraph "Market Configuration"
            add_market["add_market()"]
        end
    end
    
    Asset["Asset Modules\n(stock, fund, bond, futures)"] --> |uses| "efinance.utils"
    Common["Common Infrastructure"] --> |uses| "efinance.utils"
```

Sources: [efinance/utils/__init__.py:1-413]()

## Data Transformation Functions

### to_numeric Decorator

The `to_numeric` decorator attempts to convert values in a DataFrame or Series to numeric types where possible, preserving non-numeric data.

```python
@to_numeric
def get_stock_data(code):
    # Function implementation
    # Returns DataFrame
```

Key features:
- Preserves specific columns like "股票代码" (stock code), "基金代码" (fund code), etc.
- Handles both DataFrames and Series
- Converts only fields that contain at least one digit
- Maintains string values when conversion is not possible

Sources: [efinance/utils/__init__.py:20-73]()

### to_type Function

The `to_type` function provides a safe way to convert values to a specified type, with a fallback mechanism for handling conversion errors.

```python
# Example usage
integer_value = to_type(int, "123", default=0)  # Returns 123
```

Sources: [efinance/utils/__init__.py:358-383]()

## Quote Search and Management

### Quote Namedtuple

The `Quote` namedtuple serves as a container for security information, including code, name, market type, and identifiers used by Eastmoney's financial data services.

```mermaid
classDiagram
    class Quote {
        +str code
        +str name
        +str pinyin
        +str id
        +str jys
        +str classify
        +str market_type
        +str security_typeName
        +str security_type
        +str mkt_num
        +str type_us
        +str quote_id
        +str unified_code
        +str inner_code
    }
```

Sources: [efinance/utils/__init__.py:77-95]()

### Quote Search Flow

The quote search and caching mechanism is central to the `efinance` package, allowing efficient lookup of security information.

```mermaid
flowchart TD
    Start([Search Request]) --> LocalCache{"Use local cache?"}
    LocalCache -- Yes --> CheckLocal["search_quote_locally()"]
    LocalCache -- No --> OnlineSearch["search_quote()"]
    
    CheckLocal --> CacheHit{"Found in cache?"}
    CacheHit -- Yes --> CacheExpiry{"Cache expired?"}
    CacheExpiry -- No --> ReturnCache["Return cached Quote"]
    CacheExpiry -- Yes --> OnlineSearch
    CacheHit -- No --> OnlineSearch
    
    OnlineSearch --> APICall["Call Eastmoney API"]
    APICall --> ProcessResults["Process JSON response"]
    ProcessResults --> FilterResults["Filter by market type"]
    FilterResults --> SaveCache["save_search_result()"]
    SaveCache --> ReturnResults["Return Quote object(s)"]
    
    ReturnCache --> End([End])
    ReturnResults --> End
```

Sources: [efinance/utils/__init__.py:140-274]()

### search_quote Function

The `search_quote` function is the main entry point for retrieving security information based on a keyword (stock code, bond code, or security name).

Key features:
- Supports optional filtering by market type
- Returns a configurable number of search results
- Integrates with local caching
- Handles error cases gracefully

Sources: [efinance/utils/__init__.py:140-206]()

### search_quote_locally Function

The `search_quote_locally` function searches for a quote in the local cache based on a keyword and optional market type.

Key features:
- Fast access to previously searched securities
- Cache expiration handling (3 days)
- Market type validation

Sources: [efinance/utils/__init__.py:209-251]()

### get_quote_id Function

The `get_quote_id` function generates an Eastmoney-specific quote ID for a given security code.

Key features:
- Retry mechanism (3 attempts with 1-second delay)
- Market type filtering
- Option to suppress errors for invalid codes
- Cache integration

Sources: [efinance/utils/__init__.py:98-138]()

### save_search_result Function

The `save_search_result` function persists search results to a JSON file for future use.

Sources: [efinance/utils/__init__.py:254-274]()

## DataFrame Processing Utilities

### rename_dataframe_and_series Decorator

This decorator transforms column names in DataFrames or Series based on a provided mapping.

```python
@rename_dataframe_and_series({
    'code': '股票代码',
    'name': '股票名称'
})
def get_stock_list():
    # Function implementation
    # Returns DataFrame
```

Key features:
- Option to keep or discard unmapped columns
- Support for column removal
- Handles both DataFrames and Series

Sources: [efinance/utils/__init__.py:276-316]()

### process_dataframe_and_series Decorator

This decorator applies functions to specific columns in DataFrames or removes specified columns/indexes.

```python
@process_dataframe_and_series(
    function_fields={'date': pd.to_datetime},
    remove_columns_and_indexes=['internal_id']
)
def get_stock_quotes():
    # Function implementation
    # Returns DataFrame
```

Sources: [efinance/utils/__init__.py:318-352]()

## Market Configuration

### add_market Function

The `add_market` function adds or updates market information in the global market dictionaries.

```python
# Example: Adding a new market
add_market(category='stock', market_number='123', market_name='New Market')
```

Key features:
- Updates global market configuration dictionaries
- Option to handle duplicates
- Supports market categorization

Sources: [efinance/utils/__init__.py:386-409]()

## Integration with Asset Modules

The utility functions integrate seamlessly with the asset-specific modules, providing essential infrastructure for data retrieval and processing.

```mermaid
flowchart LR
    Client([Client Code]) --> AssetModule["Asset Module\n(stock/fund/bond/futures)"]
    
    subgraph "efinance.utils"
        direction TB
        ToNumeric["to_numeric()"]
        RenameDF["rename_dataframe_and_series()"]
        ProcessDF["process_dataframe_and_series()"]
        QuoteSearch["search_quote()"]
        GetQuoteID["get_quote_id()"]
    end
    
    AssetModule --> |"1. Search Quote"| QuoteSearch
    QuoteSearch --> |"Return Quote"| AssetModule
    AssetModule --> |"2. Get Quote ID"| GetQuoteID
    GetQuoteID --> |"Return ID"| AssetModule
    AssetModule --> |"3. API Request"| EastmoneyAPI[("Eastmoney API")]
    EastmoneyAPI --> |"JSON Response"| AssetModule
    AssetModule --> |"4. Transform Data"| ToNumeric
    ToNumeric --> |"Pass"| RenameDF
    RenameDF --> |"Pass"| ProcessDF
    ProcessDF --> |"Return Processed DataFrame"| AssetModule
    AssetModule --> |"Return Clean DataFrame"| Client
```

Sources: [efinance/utils/__init__.py:1-413]()

## Caching Mechanism

The utils module implements a file-based caching system for search results to improve performance and reduce API calls.

```mermaid
flowchart TD
    subgraph "Runtime Cache"
        SEARCH_RESULT_DICT["SEARCH_RESULT_DICT\n(In-memory cache)"]
    end
    
    subgraph "Persistent Cache"
        CACHE_FILE["SEARCH_RESULT_CACHE_PATH\n(JSON file)"]
    end
    
    search_quote --> |"Cache miss"| EastmoneyAPI[("Eastmoney API")]
    EastmoneyAPI --> |"Return results"| save_search_result
    save_search_result --> |"Update"| SEARCH_RESULT_DICT
    save_search_result --> |"Write"| CACHE_FILE
    search_quote_locally --> |"Read"| SEARCH_RESULT_DICT
    
    subgraph "Startup"
        LoadCache["Load cache file"]
    end
    
    LoadCache --> |"Initialize"| SEARCH_RESULT_DICT
    CACHE_FILE --> |"Read"| LoadCache
```

Key features:
- In-memory dictionary for fast access
- JSON file persistence for data between sessions
- Timestamp-based cache expiration (3 days)
- Market type filtering

Sources: [efinance/utils/__init__.py:140-274]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efinance/common/config.py](efinance/common/config.py)
- [efinance/config/__init__.py](efinance/config/__init__.py)
- [efinance/shared/__init__.py](efinance/shared/__init__.py)
- [efinance/stock/config.py](efinance/stock/config.py)

</details>



## Overview

The Configuration System in efinance provides centralized settings, constants, and mappings used throughout the library. It defines market types, field mappings, request settings, and data structure definitions required for interacting with Eastmoney's financial data services. This system ensures consistency across asset-specific modules (stock, fund, bond, futures) while enabling specialized configurations for each asset type.

For information about utility functions that use these configurations, see [Utility Functions](#2.2).

Sources: [efinance/common/config.py:1-184](), [efinance/stock/config.py:1-38](), [efinance/config/__init__.py:1-12]()

## Configuration System Architecture

The configuration system is organized into multiple layers, with common configurations shared across all asset types and specialized configurations for specific asset modules.

```mermaid
graph TD
    subgraph "Configuration System"
        CommonConfig["common.config
        - Market types
        - Field mappings
        - Request settings"]
        
        AssetConfigs["Asset-Specific Configs
        - stock.config
        - fund.config
        - bond.config"]
        
        GlobalSettings["config.__init__
        - Cache settings
        - Connection limits"]
        
        CommonConfig --> AssetConfigs
        GlobalSettings --> SharedSession
    end
    
    subgraph "Asset Modules"
        Stock["stock module"] --> CommonConfig
        Stock --> AssetConfigs
        Fund["fund module"] --> CommonConfig
        Fund --> AssetConfigs
        Bond["bond module"] --> CommonConfig
        Bond --> AssetConfigs
        Futures["futures module"] --> CommonConfig
    end
    
    subgraph "Infrastructure"
        SharedSession["shared session
        - Connection pooling
        - Timeout settings"]
        Utils["utils
        - Search caching
        - Data processing"]
        
        GlobalSettings --> Utils
    end
    
    AssetModules["Asset-specific
    data retrieval"] --> CommonConfig
```

Sources: [efinance/common/config.py:1-184](), [efinance/stock/config.py:1-38](), [efinance/config/__init__.py:1-12]()

## Core Configuration Components

### Market Type Definitions

The `MarketType` enumeration defines various market categories available in the Eastmoney data platform. This allows for consistent market identification throughout the codebase.

```mermaid
classDiagram
    class MarketType {
        <<enum>>
        A_stock: "AStock"
        A_stock_index: "Index"
        B_stock: "BStock"
        index: "Index"
        STAR_market: "23"
        CSI_free_float: "24"
        NEEQ: "NEEQ"
        BK: "BK"
        Hongkong: "HK"
        US_stock: "UsStock"
        London_stock: "LSE"
        London_stock_IOB: "LSEIOB"
        universal_index: "UniversalIndex"
        SIX_Swiss: "SIX"
        has_value(value): bool
    }
```

Sources: [efinance/common/config.py:7-25]()

### Market Numbers and Financial Markets Mapping

The configuration system contains dictionaries mapping market numbers to human-readable names and financial search parameters:

1. `MARKET_NUMBER_DICT`: Maps numeric market codes to market names
2. `FS_DICT`: Maps market keywords to Eastmoney search parameters

These mappings enable conversion between internal API codes and user-friendly names, and construct appropriate queries for the Eastmoney API.

Sources: [efinance/common/config.py:36-97]()

### Field Mappings

The configuration system defines several field mapping dictionaries that translate between Eastmoney's API field codes and human-readable column names in returned DataFrames:

| Configuration Constant | Purpose | Example Fields |
|------------------------|---------|---------------|
| `EASTMONEY_KLINE_FIELDS` | Maps K-line data fields | 日期, 开盘, 收盘, 最高, etc. |
| `EASTMONEY_KLINE_NDAYS_FIELDS` | Maps minute-level K-line fields | 日期, 开盘, 收盘, 最高, etc. |
| `EASTMONEY_QUOTE_FIELDS` | Maps real-time quote fields | 代码, 名称, 涨跌幅, 最新价, etc. |
| `EASTMONEY_HISTORY_BILL_FIELDS` | Maps historical transaction data | 日期, 主力净流入, 小单净流入, etc. |
| `EASTMONEY_BASE_INFO_FIELDS` | Maps security basic information | 代码, 名称, 市盈率, 市净率, etc. |

These mappings are applied when processing API responses to transform raw field codes (f51, f52, etc.) into meaningful column names.

Sources: [efinance/common/config.py:99-183](), [efinance/stock/config.py:6-38]()

### Request Configuration

The configuration system includes HTTP request header settings that are used for all API calls to Eastmoney:

```python
EASTMONEY_REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 6.3; WOW64; Trident/7.0; Touch; rv:11.0) like Gecko",
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2",
}
```

Sources: [efinance/common/config.py:162-168]()

### Special Configuration Classes

The `MagicConfig` class defines configuration keys used throughout the codebase for controlling function behavior:

```mermaid
classDiagram
    class MagicConfig {
        <<class>>
        EXTRA_FIELDS: "extra_fields"
        QUOTE_ID_MODE: "quote_id_mode"
        QUOTE_SYMBOL_MODE: "quote_symbol_mode"
        RETURN_DF: "return_df"
    }
```

Sources: [efinance/common/config.py:28-33]()

## Asset-Specific Configurations

Each asset module (stock, fund, bond, futures) may have its own specific configuration file that extends the common configuration with asset-specific settings.

### Stock Configuration

The stock module contains specialized field mappings for stock-specific data:

- `EASTMONEY_STOCK_BASE_INFO_FIELDS`: Maps stock basic information fields
- `EASTMONEY_STOCK_DAILY_BILL_BOARD_FIELDS`: Maps stock daily bulletin board fields

These mappings contain stock-specific terminology and fields that aren't applicable to other asset types.

Sources: [efinance/stock/config.py:6-38]()

## Global Settings and Caching Configuration

The main configuration module (`config/__init__.py`) defines global settings for:

1. Data caching file locations
2. Cache directory creation
3. Search result cache paths
4. HTTP connection pooling limits

```mermaid
graph TD
    subgraph "Global Configuration"
        CONFIG["config.__init__"]
        DATA_DIR["DATA_DIR
        ../data/"]
        SEARCH_CACHE["SEARCH_RESULT_CACHE_PATH
        ../data/search-cache.json"]
        MAX_CONN["MAX_CONNECTIONS
        50"]
        
        CONFIG --> DATA_DIR
        CONFIG --> SEARCH_CACHE
        CONFIG --> MAX_CONN
    end
    
    subgraph "Session Management"
        SHARED["shared.__init__"]
        SESSION["CustomedSession
        timeout: 180s"]
        ADAPTER["HTTPAdapter
        pool_connections: 50
        pool_maxsize: 50
        max_retries: 5"]
        
        SHARED --> SESSION
        SHARED --> ADAPTER
        MAX_CONN --> ADAPTER
    end
    
    subgraph "Cache Usage"
        SEARCH_CACHE --> SEARCH_DICT["SEARCH_RESULT_DICT
        Keyword cache"]
        SEARCH_CACHE --> BASE_INFO["BASE_INFO_CACHE
        Quote ID cache"]
    end
```

Sources: [efinance/config/__init__.py:1-12](), [efinance/shared/__init__.py:1-39]()

## Configuration System Usage Flow

The configuration system is used throughout the efinance library in a consistent pattern:

```mermaid
flowchart LR
    User([Client Code]) --> |API Call| AssetModule["Asset Module Function
    (e.g., stock.get_quote_history)"]
    
    AssetModule --> |Uses| MarketConfig["MarketType
    Identifies markets"]
    
    AssetModule --> |Uses| FieldsConfig["Field Mappings
    Translates API fields"]
    
    AssetModule --> |Passes to| CommonGetter["common.getter
    Core data retrieval"]
    
    CommonGetter --> |Uses| RequestConfig["Request Headers
    HTTP settings"]
    
    CommonGetter --> |HTTP Request| Eastmoney[(Eastmoney API)]
    
    Eastmoney --> |JSON Response| CommonGetter
    
    CommonGetter --> |Applies| FieldsConfig
    
    CommonGetter --> |Returns| DataFrame["Pandas DataFrame
    with mapped columns"]
    
    DataFrame --> User
```

This flow demonstrates how the configuration components are integrated throughout the data retrieval and processing pipeline.

Sources: [efinance/common/config.py:1-184](), [efinance/stock/config.py:1-38](), [efinance/shared/__init__.py:1-39]()

## Configuration System Benefits

The centralized configuration system in efinance provides several advantages:

1. **Consistency**: Ensures uniform field names and market identifiers across the library
2. **Maintainability**: Centralizes API-specific details, making updates easier when Eastmoney changes their API
3. **Readability**: Translates cryptic API field codes to meaningful names
4. **Extensibility**: Allows for easy addition of new markets or field mappings
5. **Performance**: Enables connection pooling and request optimization

The design separates configuration concerns from retrieval logic, adhering to good software engineering practices.

Sources: [efinance/common/config.py:1-184](), [efinance/config/__init__.py:1-12](), [efinance/shared/__init__.py:1-39]()

---

# Page: Stock Module

# Stock Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efinance/stock/__init__.py](efinance/stock/__init__.py)
- [efinance/stock/getter.py](efinance/stock/getter.py)
- [examples/fund.ipynb](examples/fund.ipynb)
- [examples/futures.ipynb](examples/futures.ipynb)
- [examples/stock.ipynb](examples/stock.ipynb)

</details>



The Stock Module is a core component of the efinance library that provides comprehensive functionality for retrieving and analyzing stock market data from Eastmoney's financial data services. This module focuses specifically on stock-related data, including real-time quotes, historical prices, company performance metrics, and shareholder information.

For information about other asset types, see [Fund Module](#4), [Bond Module](#5), or [Futures Module](#6).

## 1. Overview

The Stock Module is designed to provide an easy-to-use interface for accessing various types of stock market data. It communicates with Eastmoney's APIs to retrieve data and returns it in convenient pandas DataFrame or Series formats that are ready for analysis.

```mermaid
graph TD
    subgraph "Stock Module Architecture"
        User([Client Code]) --> |"API Calls"| StockFunctions["Stock Module Functions"]
        
        StockFunctions --> |"Delegates to"| CommonInfra["Common Infrastructure"]
        CommonInfra --> |"HTTP Requests"| Eastmoney[(Eastmoney API)]
        Eastmoney --> |"JSON Response"| CommonInfra
        CommonInfra --> |"Data Processing"| PandasDF[(Pandas DataFrame)]
        PandasDF --> User
    end
```

Sources: [efinance/stock/getter.py:1-900](), [efinance/stock/__init__.py:1-37]()

## 2. Key Functions

The Stock Module provides various functions for retrieving different types of stock data:

| Function | Description |
|----------|-------------|
| `get_base_info` | Retrieves basic information about stocks (PE ratio, industry, etc.) |
| `get_quote_history` | Gets historical K-line data with various time intervals |
| `get_realtime_quotes` | Gets real-time quotes for stocks and other markets |
| `get_history_bill` | Gets historical fund inflow/outflow data |
| `get_today_bill` | Gets intraday minute-level fund flow data |
| `get_latest_quote` | Gets real-time price changes for multiple stocks |
| `get_top10_stock_holder_info` | Gets information about top shareholders |
| `get_all_report_dates` | Gets all stock report periods |
| `get_all_company_performance` | Gets company performance in a specific quarter |

Sources: [efinance/stock/__init__.py:1-37](), [efinance/stock/getter.py:51-900]()

### 2.1 Function Relationships and Dependencies

```mermaid
graph LR
    subgraph "Stock Module Function Dependencies"
        get_base_info --> get_base_info_single
        get_base_info --> get_base_info_muliti
        get_base_info_single --> get_quote_id
        get_base_info_muliti --> |"@multitasking.task"| start
        
        get_quote_history --> common_get_quote_history["get_quote_history_for_stock"]
        get_realtime_quotes --> get_realtime_quotes_by_fs
        
        get_history_bill --> get_history_bill_for_stock
        get_today_bill --> get_today_bill_for_stock
        get_latest_quote --> get_latest_quote_for_stock
        get_top10_stock_holder_info --> get_quote_id
        
        common_infrastructure[("Common Infrastructure\n(from common module)")]
        
        get_quote_history_for_stock --> common_infrastructure
        get_realtime_quotes_by_fs --> common_infrastructure
        get_history_bill_for_stock --> common_infrastructure
        get_today_bill_for_stock --> common_infrastructure
        get_latest_quote_for_stock --> common_infrastructure
    end
```

Sources: [efinance/stock/getter.py:19-28](), [efinance/stock/getter.py:28-34](), [efinance/stock/getter.py:110-162](), [efinance/stock/getter.py:165-317]()

## 3. Stock Data Retrieval Functions

### 3.1 Basic Stock Information

The `get_base_info` function retrieves fundamental information about stocks, including P/E ratio, market value, industry classification, and profitability metrics.

```python
get_base_info(stock_codes: Union[str, List[str]]) -> Union[pd.Series, pd.DataFrame]
```

**Parameters**:
- `stock_codes`: A single stock code as string or a list of stock codes

**Returns**:
- A pandas Series for a single stock, or a DataFrame for multiple stocks

**Example**:
```python
import efinance as ef

# Get info for a single stock
single_stock = ef.stock.get_base_info('600519')  # Kweichow Moutai

# Get info for multiple stocks
multiple_stocks = ef.stock.get_base_info(['600519', '300750'])  # Moutai and CATL
```

This function delegates to either `get_base_info_single` for a single stock code or `get_base_info_muliti` for multiple stock codes. The latter uses multitasking to fetch data for multiple stocks in parallel.

Sources: [efinance/stock/getter.py:110-162](), [examples/stock.ipynb:62-203]()

### 3.2 Historical Price Data

The `get_quote_history` function retrieves historical K-line data for stocks with various customization options:

```python
get_quote_history(
    stock_codes: Union[str, List[str]],
    beg: str = "19000101",
    end: str = "20500101",
    klt: int = 101,
    fqt: int = 1,
    market_type: Union[MarketType, None] = None,
    suppress_error: bool = False,
    use_id_cache: bool = True,
    **kwargs
) -> Union[pd.DataFrame, Dict[str, pd.DataFrame]]
```

**Parameters**:
- `stock_codes`: Single stock code or list of stock codes
- `beg`: Start date in format 'YYYYMMDD', default is '19000101'
- `end`: End date in format 'YYYYMMDD', default is '20500101'
- `klt`: Time interval between data points, default is 101 (daily)
  - 1: minute
  - 5: 5 minutes
  - 15: 15 minutes
  - 30: 30 minutes
  - 60: 60 minutes
  - 101: daily
  - 102: weekly
  - 103: monthly
- `fqt`: Adjustment method, default is 1 (forward adjustment)
  - 0: No adjustment
  - 1: Forward adjustment
  - 2: Backward adjustment
- `market_type`: Market type filter (A-shares, Hong Kong, US, London)
- `suppress_error`: Whether to suppress errors for unfound stock codes
- `use_id_cache`: Whether to use local cache for Eastmoney stock IDs

**Returns**:
- A DataFrame for a single stock or a dictionary mapping stock codes to DataFrames for multiple stocks

**Example**:
```python
import efinance as ef

# Get daily K-line data for a single stock
daily_data = ef.stock.get_quote_history('600519')

# Get 5-minute K-line data
five_min_data = ef.stock.get_quote_history('600519', klt=5)

# Get data for multiple stocks
stocks_data = ef.stock.get_quote_history(['600519', '300750'])
```

This function builds on the common getter infrastructure and adds stock-specific column renaming.

Sources: [efinance/stock/getter.py:165-317](), [examples/stock.ipynb:204-473]()

### 3.3 Real-time Market Data

The `get_realtime_quotes` function retrieves real-time quotes for various market types:

```python
get_realtime_quotes(fs: Union[str, List[str]] = None, **kwargs) -> pd.DataFrame
```

**Parameters**:
- `fs`: Market type name or list of market types. If None, defaults to A-shares
  - Common options include: '沪深A股', '沪A', '深A', '北A', '可转债', '期货', '创业板', '美股', '港股', 'ETF', 'LOF', etc.

**Returns**:
- DataFrame with real-time quotes for all stocks in the specified markets

**Example**:
```python
import efinance as ef

# Get real-time quotes for all A-shares
a_shares = ef.stock.get_realtime_quotes()

# Get real-time quotes for ChiNext (创业板) and Hong Kong stocks
mixed_market = ef.stock.get_realtime_quotes(['创业板', '港股'])

# Get real-time quotes for ETFs
etfs = ef.stock.get_realtime_quotes('ETF')
```

This function provides a powerful way to get snapshots of entire markets with a single call.

Sources: [efinance/stock/getter.py:320-436]()

### 3.4 Fund Flow Analysis

Two functions provide insights into fund flows for stocks:

**Historical fund flow**:
```python
get_history_bill(stock_code: str) -> pd.DataFrame
```

**Intraday fund flow**:
```python
get_today_bill(stock_code: str) -> pd.DataFrame
```

These functions help analyze institutional and retail investor behaviors by tracking money inflows and outflows.

Sources: [efinance/stock/getter.py:439-512]()

### 3.5 Latest Quotes for Multiple Stocks

```python
get_latest_quote(stock_codes: Union[str, List[str]], **kwargs) -> pd.DataFrame
```

This function efficiently retrieves the latest price quotes for a list of stocks, useful for monitoring a portfolio of stocks.

Sources: [efinance/stock/getter.py:515-554]()

### 3.6 Shareholder Analysis

```python
get_top10_stock_holder_info(stock_code: str, top: int = 4) -> pd.DataFrame
```

**Parameters**:
- `stock_code`: Stock code
- `top`: Number of top 10 shareholder disclosure periods to retrieve (default 4)

**Returns**:
- DataFrame with information about the top 10 shareholders

This function provides insights into major shareholders, useful for understanding ownership concentration and institutional interest.

Sources: [efinance/stock/getter.py:557-669]()

### 3.7 Company Performance Analysis

```python
get_all_company_performance(date: str = None) -> pd.DataFrame
```

**Parameters**:
- `date`: Reporting period date in format 'YYYY-MM-DD', e.g., '2021-06-30' for Q2 2021

**Returns**:
- DataFrame with performance metrics for all companies in the specified quarter

This function provides a comprehensive view of company performance across the market, useful for screening and comparison.

Sources: [efinance/stock/getter.py:742-900](), [examples/stock.ipynb:1080-1136]()

## 4. Data Flow and Processing

The Stock Module follows a consistent pattern for data retrieval and processing:

```mermaid
flowchart LR
    subgraph "Stock Module Data Flow"
        direction LR
        Client([Client Code]) -->|"Function Call"| StockFunc["Stock Function"]
        StockFunc -->|"API Parameters"| CommonGet["Common Getter"]
        CommonGet -->|"HTTP Request"| Eastmoney[(Eastmoney API)]
        Eastmoney -->|"JSON Response"| CommonGet
        CommonGet -->|"Extract Data"| JsonProc["JSON Processing"]
        JsonProc -->|"Raw Data"| DataFrame["Create DataFrame"]
        DataFrame -->|"Apply @to_numeric"| TypeConv["Type Conversion"]
        TypeConv -->|"Rename Columns"| FinalDF["Final DataFrame"]
        FinalDF --> Client
    end
```

Most functions in the Stock Module are decorated with `@to_numeric` which automatically converts appropriate columns to numeric data types, and some use `@process_dataframe_and_series` to clean up the result.

Sources: [efinance/stock/getter.py:51-62](), [efinance/stock/getter.py:110-162](), [efinance/stock/getter.py:320-436]()

## 5. Implementation Details

### 5.1 Multitasking for Parallel Processing

The Stock Module leverages the `multitasking` library to perform parallel data retrieval for multiple stocks. This is particularly evident in the `get_base_info_muliti` function and other functions that deal with multiple stock codes.

```python
@multitasking.task
@retry(tries=3, delay=1)
def start(stock_code: str):
    s = get_base_info_single(stock_code)
    series.append(s)
    pbar.update()
    pbar.set_description(f"Processing => {stock_code}")
```

This approach significantly improves performance when retrieving data for multiple stocks simultaneously.

Sources: [efinance/stock/getter.py:77-107]()

### 5.2 Error Handling and Retry Mechanism

The module incorporates robust error handling through the `retry` decorator, which automatically retries failed API requests up to a specified number of times with a delay between attempts.

Sources: [efinance/stock/getter.py:92-96]()

### 5.3 Integration with Common Infrastructure

The Stock Module builds upon the common infrastructure defined in the `common` module:

```python
from ..common import get_base_info as get_base_info_for_stock
from ..common import get_deal_detail as get_deal_detail_for_stock
from ..common import get_history_bill as get_history_bill_for_stock
from ..common import get_quote_history as get_quote_history_for_stock
from ..common import get_realtime_quotes_by_fs
from ..common import get_today_bill as get_today_bill_for_stock
from ..common.config import EASTMONEY_REQUEST_HEADERS, FS_DICT, MagicConfig, MarketType
from ..common.getter import get_latest_quote as get_latest_quote_for_stock
```

This design promotes code reuse and ensures consistent behavior across different asset modules.

Sources: [efinance/stock/getter.py:19-27]()

## 6. Usage Examples

The Stock Module is designed to be intuitive and easy to use. Here are some common usage patterns:

### 6.1 Basic Stock Analysis

```python
import efinance as ef
import matplotlib.pyplot as plt

# Get historical data
stock_data = ef.stock.get_quote_history('600519', beg='20200101', end='20210101')

# Plot closing prices
plt.figure(figsize=(12, 6))
plt.plot(stock_data['日期'], stock_data['收盘'])
plt.title('Kweichow Moutai (600519) Closing Prices')
plt.xlabel('Date')
plt.ylabel('Price (CNY)')
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
```

### 6.2 Market Screening

```python
import efinance as ef

# Get all company performance for the latest quarter
performance = ef.stock.get_all_company_performance()

# Filter for companies with high revenue growth and positive profits
high_growth = performance[
    (performance['营业收入同比增长'] > 30) & 
    (performance['净利润'] > 0) &
    (performance['净资产收益率'] > 10)
].sort_values('营业收入同比增长', ascending=False)

# Display top 10 companies
print(high_growth[['股票代码', '股票简称', '营业收入同比增长', '净利润同比增长', '净资产收益率']].head(10))
```

### 6.3 Portfolio Monitoring

```python
import efinance as ef

# Define a portfolio of stocks
portfolio = ['600519', '300750', '601398', '000333', '600276']

# Get latest quotes
latest_quotes = ef.stock.get_latest_quote(portfolio)

# Print current status
print(latest_quotes[['代码', '名称', '最新价', '涨跌幅', '涨跌额']])
```

Sources: [examples/stock.ipynb:40-1077]()

## 7. Related Modules

The Stock Module is part of the broader efinance ecosystem, working alongside other modules:

- **Common Module** ([Core Components](#2)): Provides shared infrastructure for data retrieval
- **Fund Module** ([Fund Module](#4)): Retrieves fund-related data
- **Bond Module** ([Bond Module](#5)): Retrieves bond-related data
- **Futures Module** ([Futures Module](#6)): Retrieves futures-related data
- **Utils** ([Utility Functions](#2.2)): Provides utility functions used across all modules

Sources: [efinance/stock/getter.py:19-34]()

---

# Page: Stock Data Retrieval

# Stock Data Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [efinance/stock/__init__.py](efinance/stock/__init__.py)
- [efinance/stock/getter.py](efinance/stock/getter.py)

</details>



## Purpose and Scope

This page documents the stock data retrieval functionality in the efinance library. It provides a comprehensive reference for retrieving various types of stock market data from the Eastmoney financial data platform. This module focuses specifically on stock market data; for other asset classes, see [Fund Module](#4) for mutual funds, [Bond Module](#5) for bonds, and [Futures Module](#6) for futures contracts.

Sources: [efinance/stock/__init__.py:1-37]()

## Overview

The stock data retrieval subsystem provides functions to access various types of stock market data, including basic stock information, historical price data, real-time quotes, financial performance metrics, and shareholder information. All data is sourced from Eastmoney, processed into standardized Pandas DataFrames, and returned to the user.

```mermaid
flowchart TB
    User["Client Code"] --> |"Function Call"| StockModule["Stock Module"]
    StockModule --> |"Processes Request"| DataRetrieval["Data Retrieval Functions"]
    DataRetrieval --> |"HTTP Request"| Eastmoney["Eastmoney API"]
    Eastmoney --> |"JSON Response"| DataRetrieval
    DataRetrieval --> |"JSON Processing"| Parsing["JSON Parsing\n(jsonpath)"]
    Parsing --> |"Raw Data"| DataTransform["Data Transformation"]
    DataTransform --> |"DataFrame Creation"| CleanData["Clean DataFrame"]
    CleanData --> |"Return Result"| User
    
    subgraph "Data Processing Pipeline"
        Parsing
        DataTransform
        CleanData
    end
```

Sources: [efinance/stock/getter.py:1-38]()

## Core Data Retrieval Functions

The stock module provides a wide range of functions for retrieving different types of stock data. These functions serve as the primary API for stock data retrieval.

### Basic Stock Information

Functions for retrieving fundamental stock data:

- `get_base_info()`: Retrieves basic stock information such as PE ratio, market cap, and industry classification
- `get_belong_board()`: Gets information about which industry sectors a stock belongs to

```python
# Retrieve basic information for a single stock
stock_info = efinance.stock.get_base_info('600519')

# Retrieve basic information for multiple stocks
stocks_info = efinance.stock.get_base_info(['600519', '300750'])
```

Sources: [efinance/stock/getter.py:51-162](), [efinance/stock/getter.py:1468-1537]()

### Price and Quote Data

Functions for retrieving historical and real-time price data:

- `get_quote_history()`: Retrieves historical price data (K-line data) with configurable time intervals and adjustments
- `get_realtime_quotes()`: Gets real-time quotes for stocks or various market segments
- `get_latest_quote()`: Gets the latest quotes for specific stocks
- `get_quote_snapshot()`: Gets detailed quote snapshots including bid/ask data

```python
# Get historical daily K-line data with front-adjusted prices
history_df = efinance.stock.get_quote_history('600519', klt=101, fqt=1)

# Get real-time quotes for all stocks in the market
quotes_df = efinance.stock.get_realtime_quotes()

# Get real-time quotes for specific market segments
etf_quotes = efinance.stock.get_realtime_quotes(['ETF'])
```

Sources: [efinance/stock/getter.py:165-317](), [efinance/stock/getter.py:321-435](), [efinance/stock/getter.py:515-553](), [efinance/stock/getter.py:1296-1416]()

### Transaction Flow Data

Functions for analyzing money flows and transaction details:

- `get_history_bill()`: Gets historical capital flow data for a stock
- `get_today_bill()`: Gets intraday capital flow data for a stock
- `get_deal_detail()`: Gets detailed transaction records for the latest trading day
- `get_daily_billboard()`: Gets unusual trading activity data ("dragon and tiger" list)

```python
# Get capital inflows/outflows for a stock
bill_df = efinance.stock.get_history_bill('600519')

# Get transaction details for a stock
details_df = efinance.stock.get_deal_detail('600519')
```

Sources: [efinance/stock/getter.py:439-474](), [efinance/stock/getter.py:477-512](), [efinance/stock/getter.py:1000-1130](), [efinance/stock/getter.py:1419-1465]()

### Financial and Corporate Data

Functions for retrieving financial performance and corporate information:

- `get_all_company_performance()`: Gets quarterly financial performance data
- `get_all_report_dates()`: Gets financial reporting dates
- `get_top10_stock_holder_info()`: Gets information about top shareholders
- `get_latest_holder_number()`: Gets shareholder count changes
- `get_latest_ipo_info()`: Gets IPO application status information
- `get_members()`: Gets component stocks of an index

```python
# Get financial performance for all companies in the latest quarter
performance_df = efinance.stock.get_all_company_performance()

# Get shareholder information
holders_df = efinance.stock.get_top10_stock_holder_info('600519')
```

Sources: [efinance/stock/getter.py:672-743](), [efinance/stock/getter.py:746-867](), [efinance/stock/getter.py:558-669](), [efinance/stock/getter.py:871-996](), [efinance/stock/getter.py:1223-1292](), [efinance/stock/getter.py:1133-1220]()

## Data Flow Architecture

The stock data retrieval process follows a consistent pattern across different functions:

```mermaid
sequenceDiagram
    title "Stock Data Retrieval Process"
    participant "User" as U
    participant "Stock Module" as SM
    participant "Common Infrastructure" as CI
    participant "Utils" as UT
    participant "Eastmoney API" as EA
    
    U->>SM: "Call function (e.g., get_realtime_quotes)"
    SM->>UT: "Resolve stock code to quote ID"
    UT-->>SM: "Return quote ID"
    SM->>CI: "Request data with parameters"
    CI->>EA: "HTTP request to API endpoint"
    EA-->>CI: "JSON response"
    CI->>UT: "Extract data paths (jsonpath)"
    UT-->>CI: "Extracted raw data"
    CI->>UT: "Convert data types (to_numeric)"
    UT-->>CI: "Processed data"
    CI->>SM: "Return processed DataFrame"
    SM-->>U: "Return result DataFrame"
```

Sources: [efinance/stock/getter.py:416-435](), [efinance/stock/getter.py:298-317]()

## Core Components and Dependencies

The stock data retrieval subsystem has several important dependencies and comprises multiple components working together:

```mermaid
graph TD
    subgraph "Stock Module"
        StockBaseInfo["get_base_info()"]
        StockQuoteHistory["get_quote_history()"]
        StockRealtime["get_realtime_quotes()"]
        StockBill["get_history_bill()/get_today_bill()"]
    end
    
    subgraph "Common Infrastructure"
        CommonGetter["common.getter"]
        CommonConfig["common.config"]
    end
    
    subgraph "Utilities"
        QuoteID["get_quote_id()"]
        QuoteSearch["search_quote()"]
        TypeConversion["to_numeric()"]
        DataProcessing["process_dataframe_and_series()"]
        Session["session"]
    end
    
    StockBaseInfo --> QuoteID
    StockBaseInfo --> TypeConversion
    
    StockQuoteHistory --> CommonGetter
    StockQuoteHistory --> QuoteID
    
    StockRealtime --> CommonGetter
    StockRealtime --> CommonConfig
    
    StockBill --> CommonGetter
    StockBill --> QuoteID
    
    CommonGetter --> Session
    CommonGetter --> QuoteID
    CommonGetter --> TypeConversion
```

Sources: [efinance/stock/getter.py:19-38]()

## Common Parameters and Return Types

Most functions in the stock module follow consistent parameter and return type patterns:

### Stock Code Parameter Formats

Functions typically accept stock codes in these formats:
- Single stock code string (e.g., `'600519'`)
- List of stock codes (e.g., `['600519', '300750']`)
- Stock name that will be resolved via search (e.g., `'贵州茅台'`)

### Return Types

Most functions return either:
- `pandas.DataFrame`: For multiple records or when querying multiple stocks
- `pandas.Series`: For single stock data points (e.g., a stock's basic information)

The table below summarizes the return types for key functions:

| Function | Single Stock | Multiple Stocks |
|----------|--------------|----------------|
| `get_base_info()` | Series | DataFrame |
| `get_quote_history()` | DataFrame | Dict[str, DataFrame] |
| `get_realtime_quotes()` | N/A | DataFrame |
| `get_latest_quote()` | N/A | DataFrame |
| `get_history_bill()` | DataFrame | N/A |
| `get_today_bill()` | DataFrame | N/A |
| `get_deal_detail()` | DataFrame | N/A |

Sources: [efinance/stock/getter.py:110-162](), [efinance/stock/getter.py:165-317](), [efinance/stock/getter.py:321-435]()

## Data Processing and Transformation

Stock data goes through several transformation steps:

```mermaid
flowchart LR
    Raw["Raw JSON Response"] --> Extract["Data Extraction\n(jsonpath)"]
    Extract --> Transform["Type Conversion\n(to_numeric)"]
    Transform --> Rename["Column Renaming"]
    Rename --> Clean["Post-Processing\n(process_dataframe_and_series)"]
    Clean --> Final["Final DataFrame"]
```

Common transformations applied to stock data:
1. Extraction from JSON using jsonpath
2. Numeric conversion for financial values
3. Standardized column naming
4. Removal of unnecessary columns or metadata

Sources: [efinance/stock/getter.py:29-33]()

## Key Implementation Details

### Pagination and Data Collection

For API endpoints that return large datasets, the implementation handles pagination internally:

```python
# Example implementation pattern for paginated data
page = 1
dfs = []
while True:
    # Get data for the current page
    # Break if no more data
    # Append to list of dataframes
    page += 1
# Concatenate all dataframes at the end
```

Sources: [efinance/stock/getter.py:977-995](), [efinance/stock/getter.py:847-866]()

### Multitasking for Parallel Requests

For functions that need to process multiple stocks, multitasking is used to make parallel requests:

```python
@multitasking.task
@retry(tries=3, delay=1)
def start(stock_code: str):
    # Process a single stock
    # Update results

# Start tasks for each stock code
for stock_code in stock_codes:
    start(stock_code)
# Wait for all tasks to complete
multitasking.wait_for_tasks()
```

Sources: [efinance/stock/getter.py:92-107]()

### Error Handling and Retry Mechanisms

Functions use retry decorators to handle temporary network failures and other transient errors:

```python
@retry(tries=3)
def get_daily_billboard(start_date: str = None, end_date: str = None) -> pd.DataFrame:
    # Implementation
```

Sources: [efinance/stock/getter.py:1000-1001](), [efinance/stock/getter.py:1296-1297]()

## Recent Changes and Updates

Notable recent changes to the stock data retrieval functions:

| Version | Change |
|---------|--------|
| v0.5.5 | Fixed duplicate data in `get_realtime_quotes` during trading hours |
| v0.5.4 | Improved pagination for `get_realtime_quotes` |
| v0.5.3 | Added automatic pagination to retrieve complete data in `get_realtime_quotes` |
| v0.5.1 | Added parameter for filtering stock markets |
| v0.4.8 | Fixed bug in `get_base_info` function |
| v0.4.7 | Added functionality to get 1-minute K-lines for recent days |
| v0.4.5 | Fixed stock code conversion in related modules |

Sources: [changelog.md:3-37](), [changelog.md:47-81]()

## Integration with Other Modules

The stock module integrates with the following components:

1. **Common Module**: For shared data retrieval functionality
   - `common.getter.get_quote_history` - Base implementation for historical quotes
   - `common.getter.get_latest_quote` - Base implementation for latest quotes

2. **Utils Module**: For utility functions
   - `utils.get_quote_id` - Converts stock codes to internal quote IDs
   - `utils.search_quote` - Searches for stock by name or code
   - `utils.to_numeric` - Converts string values to numeric types

3. **Shared Module**: For session management
   - `shared.session` - Manages HTTP connections with connection pooling

Sources: [efinance/stock/getter.py:19-38]()

---

# Page: Stock Examples

# Stock Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/example.md](docs/example.md)
- [examples/fund.ipynb](examples/fund.ipynb)
- [examples/futures.ipynb](examples/futures.ipynb)
- [examples/stock.ipynb](examples/stock.ipynb)

</details>



This document provides practical examples of using the efinance stock module to retrieve various types of stock data from Eastmoney's financial data services. It demonstrates how to use the key functions in the stock module for different use cases, from retrieving basic stock information to analyzing historical price data and capital flows.

For information about the underlying data retrieval mechanisms that power these functions, see [Common Data Retrieval](#2.1).

## Stock Data Retrieval Workflow

The following diagram illustrates the typical workflow when retrieving stock data with efinance:

```mermaid
flowchart TD
    User([Client Code]) --> |"API Call"| StockModule["Stock Module Functions"]
    StockModule --> |"Delegates Request"| CommonInfra["Common Infrastructure"]
    CommonInfra --> |"HTTP Request"| Eastmoney[("Eastmoney API")]
    Eastmoney --> |"JSON Response"| CommonInfra
    CommonInfra --> |"Data Processing"| PandasDF[("Pandas DataFrame")]
    PandasDF --> User
```

Sources: [README.md:55-156]()

## Basic Stock Information

### Retrieving Single Stock Information

To retrieve basic information for a single stock:

```python
import efinance as ef
stock_code = '600519'  # Kweichow Moutai
ef.stock.get_base_info(stock_code)
```

This returns a Pandas Series with key metrics including P/E ratio, P/B ratio, industry classification, market value, and financial indicators.

### Retrieving Multiple Stocks Information

To get information for multiple stocks at once:

```python
import efinance as ef
stock_codes = ['600519', '300750']  # Kweichow Moutai and CATL
ef.stock.get_base_info(stock_codes)
```

This returns a DataFrame with information for all requested stocks, making it easy to compare metrics across different companies.

Sources: [examples/stock.ipynb:62-96](), [examples/stock.ipynb:103-203]()

## Historical Price Data

### Daily K-Line Data

To retrieve historical daily price data:

```python
import efinance as ef
stock_code = '600519'  # Kweichow Moutai
# Optional date range
beg = '20200101'  # Start date
end = '20210101'  # End date
ef.stock.get_quote_history(stock_code, beg=beg, end=end)
```

The function returns a DataFrame with OHLC data, volume, turnover, and other metrics.

Sources: [README.md:59-80](), [examples/stock.ipynb:214-472]()

### Minute-Level K-Line Data

For intraday data with 5-minute intervals:

```python
import efinance as ef
stock_code = '600519'  # Kweichow Moutai
frequency = 5  # 5-minute intervals
ef.stock.get_quote_history(stock_code, klt=frequency)
```

The `klt` parameter controls the time interval for intraday data. This allows for detailed analysis of price movements within trading days.

Sources: [README.md:146-169](), [examples/stock.ipynb:487-747]()

### Working with Different Stock Types

#### International Stocks

The library supports international stocks:

```python
import efinance as ef
# By stock code
ef.stock.get_quote_history('AAPL')  # Apple Inc.

# Or by stock name in Chinese
ef.stock.get_quote_history('微软')  # Microsoft
```

#### ETF Data

ETF price history can be retrieved similarly:

```python
import efinance as ef
etf_code = '513050'  # China Internet ETF
ef.stock.get_quote_history(etf_code)
```

Sources: [README.md:82-144]()

### Multiple Stocks Historical Data

To retrieve data for multiple stocks (returns a dictionary with stock codes as keys):

```python
import efinance as ef
stock_codes = ['600519', '300750']
df_items = ef.stock.get_quote_history(stock_codes)
# Access individual stock data
df_items['600519']
```

Sources: [examples/stock.ipynb:762-816]()

## Stock Data Function Relationships

This diagram illustrates the relationships between different functions in the stock module and what types of data they provide:

```mermaid
graph TD
    Stock["efinance.stock"] --> BaseInfo["get_base_info()
    Basic Company Metrics"]
    Stock --> Historical["get_quote_history()
    Price History Data"]
    Stock --> RealTime["get_realtime_quotes()
    Current Market Status"]
    Stock --> Billboard["get_daily_billboard()
    Significant Trading Activity"]
    Stock --> Performance["get_all_company_performance()
    Quarterly Financial Results"]
    Stock --> CapitalFlow["Capital Flow Analysis"]
    
    Historical --> Daily["Daily K-lines"]
    Historical --> Minute["Minute K-lines"]
    Historical --> International["International Stocks"]
    Historical --> ETF["ETF Data"]
    
    CapitalFlow --> HistoryBill["get_history_bill()
    Historical Fund Flows"]
    CapitalFlow --> TodayBill["get_today_bill()
    Intraday Fund Flows"]
```

Sources: [README.md:55-296]()

## Real-time Market Data

### Getting Market-wide Real-time Quotes

To get real-time quotes for all A-shares:

```python
import efinance as ef
ef.stock.get_realtime_quotes()
```

This returns a DataFrame with current prices, changes, volumes, and other metrics for all stocks in the market.

Sources: [README.md:171-190]()

## Specialized Stock Data

### Daily Billboard (龙虎榜)

The "daily billboard" tracks stocks with significant trading activities:

```python
import efinance as ef
# Get latest billboard data
ef.stock.get_daily_billboard()

# With date range
start_date = '2021-08-20'
end_date = '2021-08-27'
ef.stock.get_daily_billboard(start_date=start_date, end_date=end_date)
```

The billboard shows stocks with unusual activities like significant price changes, high trading volumes, or heavy institutional trading.

Sources: [README.md:192-231]()

### Company Performance

To get quarterly performance metrics for all companies:

```python
import efinance as ef
# Latest quarter
ef.stock.get_all_company_performance()

# Specify quarter (example: 2020Q2)
ef.stock.get_all_company_performance(report_date='20200630')
```

This provides financial metrics including revenue growth, net profit, EPS, ROE, and gross margin.

Sources: [README.md:233-252]()

### Capital Flow Analysis

#### Historical Daily Capital Flow

```python
import efinance as ef
stock_code = '300750'  # CATL
ef.stock.get_history_bill(stock_code)
```

This returns data on capital inflows and outflows categorized by order size (small, medium, large, and extra-large orders).

Sources: [README.md:254-274]()

#### Intraday (Today's) Capital Flow

```python
import efinance as ef
stock_code = '300750'  # CATL
ef.stock.get_today_bill(stock_code)
```

This returns minute-by-minute capital flow data for the current trading day.

Sources: [README.md:276-295]()

## Stock Data Processing Pipeline

The following diagram shows the internal processing pipeline that transforms raw API data into usable Pandas DataFrames:

```mermaid
flowchart LR
    Request["API Request"] --> |"URL Construction"| Params["Request Parameters
    - Stock Code
    - Date Range
    - Frequency"]
    Params --> |"HTTP GET"| EastmoneyAPI["Eastmoney API"]
    EastmoneyAPI --> |"Response"| RawJSON["Raw JSON"]
    RawJSON --> |"Extraction"| JsonPath["JSON Path Processing"]
    JsonPath --> |"Array Data"| RawData["Raw Data"]
    RawData --> |"to_numeric"| TypeConversion["Type Conversion"]
    TypeConversion --> |"Rename Columns"| ColumnMapping["Column Standardization"]
    ColumnMapping --> |"Return to User"| DataFrame["Pandas DataFrame"]
```

Sources: [README.md:55-296]()

## Common Usage Patterns

### Combining Multiple Data Sources

You can combine different types of stock data for comprehensive analysis:

```python
import efinance as ef
import pandas as pd

# Get basic info
stock_code = '600519'
info = ef.stock.get_base_info(stock_code)

# Get historical prices
history = ef.stock.get_quote_history(stock_code, beg='20210101', end='20210630')

# Get capital flow
capital_flow = ef.stock.get_history_bill(stock_code)

# Analysis combining these datasets
# For example, correlating price movements with institutional money flow
```

### Filtering and Analysis

You can easily filter and analyze the returned DataFrames using Pandas:

```python
import efinance as ef

# Get all real-time quotes
all_quotes = ef.stock.get_realtime_quotes()

# Filter for stocks with specific characteristics
# E.g., stocks with >5% price increase today
rising_stocks = all_quotes[all_quotes['涨跌幅'] > 5]

# Sort by trading volume
high_volume = rising_stocks.sort_values(by='成交量', ascending=False)

# Top 10 stocks by volume
top_10 = high_volume.head(10)
```

Sources: [README.md:171-190]()

## Performance Considerations

When retrieving data for multiple stocks, the library uses a progress bar to track the status. For large requests, consider using appropriate filtering or batching to manage memory usage and API load.

Sources: [examples/stock.ipynb:767-775]()

---

# Page: Fund Module

# Fund Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efinance/fund/__init__.py](efinance/fund/__init__.py)
- [efinance/fund/getter.py](efinance/fund/getter.py)
- [examples/fund.ipynb](examples/fund.ipynb)
- [examples/futures.ipynb](examples/futures.ipynb)
- [examples/stock.ipynb](examples/stock.ipynb)

</details>



The Fund Module is a core component of the efinance package, designed to retrieve and process mutual fund data from Eastmoney's financial data services. This module provides a comprehensive set of functions to access various types of fund information including basic fund details, historical net values, real-time performance estimates, portfolio holdings, industry distributions, and fund manager information.

## Module Architecture and Position in the System

The Fund Module is one of the main asset-specific modules within the efinance package. It follows the same architectural pattern as the other asset modules (stock, bond, and futures), leveraging common infrastructure components for data retrieval and processing.

```mermaid
graph TD
    Client["Client Application"] --> |"import efinance as ef\nef.fund.get_quote_history()"| FundModule

    subgraph "Fund Module"
        FundModule["fund/__init__.py\n(API Exports)"] --> FundGetter["fund/getter.py\n(Core Functions)"]
        FundGetter --> FundConfig["fund/config.py\n(Eastmoney Fund Headers)"]
    end

    FundGetter --> |"Uses"| CommonInfra

    subgraph "Common Infrastructure"
        CommonInfra["common/\n(Shared Components)"] 
        CommonInfra --> CommonGetter["common/getter.py\n(Base Data Retrieval)"]
        CommonInfra --> CommonConfig["common/config.py\n(Magic Config)"]
        CommonInfra --> Utils["utils/\n(Data Processing)"]
        Utils --> ToNumeric["@to_numeric\n(Type Conversion)"]
        Utils --> Session["Session Management"]
        Utils --> Multitasking["Multitasking\n(Concurrent Requests)"]
    end

    FundGetter --> |"HTTP Requests"| Eastmoney[("Eastmoney API")]
    Eastmoney --> |"JSON Response"| FundGetter
```

Sources:
- [efinance/fund/__init__.py:1-29]()
- [efinance/fund/getter.py:1-940]()

## Core Functions and Capabilities

The Fund Module provides a rich set of functions to retrieve different types of fund data:

```mermaid
graph TD
    fundmodule["ef.fund\n(Fund Module)"]
    
    fundmodule --> base["get_base_info()\n(Fund Basic Information)"]
    fundmodule --> codes["get_fund_codes()\n(List of All Funds)"]
    fundmodule --> history["get_quote_history()\n(Historical Net Values)"]
    fundmodule --> realtime["get_realtime_increase_rate()\n(Realtime Rate Estimates)"]
    fundmodule --> position["get_invest_position()\n(Fund Holdings)"]
    fundmodule --> industry["get_industry_distribution()\n(Industry Allocations)"]
    fundmodule --> types["get_types_percentage()\n(Asset Type Percentages)"]
    fundmodule --> period["get_period_change()\n(Performance by Period)"]
    fundmodule --> dates["get_public_dates()\n(Disclosure Dates)"]
    fundmodule --> manager["get_fund_manager()\n(Fund Manager Info)"]
    fundmodule --> reports["get_pdf_reports()\n(Download Fund Reports)"]
    fundmodule --> multihistory["get_quote_history_multi()\n(Multiple Fund Histories)"]
```

Sources:
- [efinance/fund/__init__.py:1-29]()
- [efinance/fund/getter.py:31-940]()

### Data Flow Process

Each function in the Fund Module follows a consistent pattern for retrieving and processing data:

```mermaid
flowchart LR
    UserCode["Client Code\nef.fund.get_xxx()"] --> FundFunction["Fund Function\n(e.g. get_quote_history)"]
    
    FundFunction --> |"1. Prepare Request"| PrepareParams["Build Query Parameters\nand Headers"]
    PrepareParams --> |"2. Make Request"| HTTPRequest["HTTP Request to\nEastmoney API"]
    HTTPRequest --> |"3. Get Response"| JSONResponse["JSON Response"]
    JSONResponse --> |"4. Extract Data"| DataExtraction["Extract Data with\njsonpath or parsing"]
    DataExtraction --> |"5. Create DataFrame"| DataFrame["pandas DataFrame"]
    DataFrame --> |"6. Process Data"| DataProcessing["Type Conversion\n(@to_numeric)"]
    DataProcessing --> |"7. Return Result"| ReturnData["Return DataFrame\nor Series to User"]
```

Sources:
- [efinance/fund/getter.py:31-109]()
- [efinance/fund/getter.py:111-133]()
- [efinance/fund/getter.py:136-200]()

## Key Functions Reference

### Basic Fund Information

The module provides functions to retrieve basic fund information including net asset value, fund name, creation date, and fund company.

#### Single Fund Information

```python
# Get basic information for a single fund
import efinance as ef
fund_info = ef.fund.get_base_info('161725')
```

Returns a pandas Series with fund information like code, name, creation date, latest value, etc.

#### Multiple Funds Information

```python
# Get basic information for multiple funds
import efinance as ef
funds_info = ef.fund.get_base_info(['161725', '005827'])
```

Returns a pandas DataFrame with information for multiple funds.

Sources:
- [efinance/fund/getter.py:631-759]()
- [examples/fund.ipynb:35-60]()
- [examples/fund.ipynb:69-155]()

### Historical Fund Data

#### Net Value History

`get_quote_history()` retrieves the historical net values of a fund.

```python
# Get historical net values for a fund
import efinance as ef
history = ef.fund.get_quote_history('161725')
```

Returns a DataFrame with dates, unit net values, accumulated net values, and daily change rates.

#### Multiple Funds History

`get_quote_history_multi()` retrieves historical data for multiple funds simultaneously using multitasking.

```python
# Get historical data for multiple funds
import efinance as ef
histories = ef.fund.get_quote_history_multi(['161725', '005827'])
```

Sources:
- [efinance/fund/getter.py:31-109]()
- [efinance/fund/getter.py:111-133]()
- [examples/fund.ipynb:166-304]()

### Fund Holdings and Portfolio Analysis

The module provides functions to analyze a fund's holdings and portfolio allocations:

#### Position Information

`get_invest_position()` retrieves a fund's stock holdings:

```python
# Get fund's stock holdings
import efinance as ef
positions = ef.fund.get_invest_position('161725')
```

#### Industry Distribution

`get_industry_distribution()` shows how a fund's assets are distributed across industries:

```python
# Get industry distribution
import efinance as ef
industries = ef.fund.get_industry_distribution('161725')
```

#### Asset Type Percentages

`get_types_percentage()` shows the percentage allocation to different asset types (stocks, bonds, cash):

```python
# Get asset type percentages
import efinance as ef
types = ef.fund.get_types_percentage('161725')
```

Sources:
- [efinance/fund/getter.py:321-428]()
- [efinance/fund/getter.py:552-626]()
- [efinance/fund/getter.py:763-851]()
- [examples/fund.ipynb:426-653]()

### Performance Analysis

#### Period Performance

`get_period_change()` analyzes a fund's performance over different time periods:

```python
# Get performance by time period
import efinance as ef
performance = ef.fund.get_period_change('161725')
```

Returns a DataFrame with performance metrics for different periods (1 week, 1 month, 3 months, etc.)

#### Real-time Performance Estimation

`get_realtime_increase_rate()` provides real-time performance estimates:

```python
# Get real-time performance estimates
import efinance as ef
realtime = ef.fund.get_realtime_increase_rate(['161725', '005827'])
```

Sources:
- [efinance/fund/getter.py:433-505]()
- [efinance/fund/getter.py:136-200]()
- [examples/fund.ipynb:309-415]()

### Fund Management Information

#### Fund Manager

`get_fund_manager()` retrieves information about a fund's management:

```python
# Get fund manager information
import efinance as ef
manager = ef.fund.get_fund_manager('161725')
```

#### Public Disclosure Dates

`get_public_dates()` retrieves the dates when a fund disclosed its holdings:

```python
# Get public disclosure dates
import efinance as ef
dates = ef.fund.get_public_dates('161725')
```

Sources:
- [efinance/fund/getter.py:281-316]()
- [efinance/fund/getter.py:508-547]()
- [examples/fund.ipynb:662-726]()

### Fund Reports

`get_pdf_reports()` downloads PDF reports published by the fund:

```python
# Download PDF reports
import efinance as ef
ef.fund.get_pdf_reports('161725', max_count=2)
```

Sources:
- [efinance/fund/getter.py:854-939]()

## Implementation Details

### Data Structure and Return Types

The functions in the Fund Module typically return one of these data structures:

| Function | Input | Return Type | Description |
|----------|-------|-------------|-------------|
| `get_base_info` | String/List | Series/DataFrame | Basic fund information |
| `get_quote_history` | String | DataFrame | Historical net values |
| `get_quote_history_multi` | List | Dict[str, DataFrame] | Multiple fund histories |
| `get_realtime_increase_rate` | String/List | DataFrame | Real-time estimates |
| `get_invest_position` | String, (dates) | DataFrame | Stock holdings |
| `get_industry_distribution` | String, (dates) | DataFrame | Industry distribution |
| `get_types_percentage` | String, (dates) | DataFrame | Asset type percentages |
| `get_period_change` | String | DataFrame | Performance by period |
| `get_public_dates` | String | List[str] | Disclosure dates |
| `get_fund_manager` | String | DataFrame | Fund manager information |
| `get_fund_codes` | (ft) | DataFrame | List of fund codes |

Sources:
- [efinance/fund/__init__.py:1-29]()
- [efinance/fund/getter.py:1-940]()

### Request Handling and Processing

The Fund Module utilizes several key techniques for efficient and reliable data retrieval:

1. **HTTP Sessions**: Uses a persistent HTTP session via the `fund_session` object to improve performance for multiple requests.

2. **Retry Mechanism**: Most functions are decorated with `@retry(tries=3)` to automatically retry failed requests up to 3 times.

3. **Type Conversion**: The `@to_numeric` decorator converts string representations of numeric values to actual numeric types.

4. **Multitasking**: Functions like `get_quote_history_multi()` use the `multitasking` library to make concurrent API requests.

5. **Progress Tracking**: Operations on multiple funds show progress bars using the `tqdm` library.

```mermaid
flowchart LR
    subgraph "Request Processing"
        direction TB
        Request["Client Request"] --> |"@retry(tries=3)"| RetryWrapper["Retry Wrapper"]
        RetryWrapper --> |"@to_numeric"| TypeConversion["Type Conversion"]
        TypeConversion --> Function["Function Logic"]
        Function --> |"HTTP Request"| API["Eastmoney API"]
        API --> |"JSON Response"| Parse["JSON Parsing"]
        Parse --> DataFrame["DataFrame Creation"]
        DataFrame --> Return["Return Result"]
    end

    subgraph "Multitasking (for *_multi functions)"
        direction TB
        Items["Fund Codes List"] --> Tasks["Create Tasks"]
        Tasks --> |"@multitasking.task"| Parallel["Parallel Execution"]
        Parallel --> WaitForAll["Wait for All Tasks"]
        WaitForAll --> Combine["Combine Results"]
    end
```

Sources:
- [efinance/fund/getter.py:17-26]()
- [efinance/fund/getter.py:31-32]()
- [efinance/fund/getter.py:111-133]()

## API Endpoints

The Fund Module interacts with several Eastmoney API endpoints:

| Function | API Endpoint | Description |
|----------|--------------|-------------|
| `get_quote_history` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNHisNetList` | Historical net values |
| `get_realtime_increase_rate` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNFInfo` | Real-time estimates |
| `get_invest_position` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNInverstPosition` | Stock holdings |
| `get_period_change` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNPeriodIncrease` | Performance by period |
| `get_public_dates` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNIVInfoMultiple` | Disclosure dates |
| `get_types_percentage` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNAssetAllocationNew` | Asset type percentages |
| `get_base_info` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNNBasicInformation` | Basic fund information |
| `get_industry_distribution` | `fundmobapi.eastmoney.com/FundMNewApi/FundMNSectorAllocation` | Industry distribution |
| `get_fund_codes` | `fund.eastmoney.com/data/rankhandler.aspx` | List of fund codes |
| `get_pdf_reports` | `api.fund.eastmoney.com/f10/JJGG` | Fund reports list |

Sources:
- [efinance/fund/getter.py:85-88]()
- [efinance/fund/getter.py:192-194]()
- [efinance/fund/getter.py:412-415]()
- [efinance/fund/getter.py:476-478]()
- [efinance/fund/getter.py:542-544]()
- [efinance/fund/getter.py:615-618]()
- [efinance/fund/getter.py:654-656]()
- [efinance/fund/getter.py:842-844]()
- [efinance/fund/getter.py:272-273]()
- [efinance/fund/getter.py:923-925]()

## Module Dependencies

The Fund Module has the following dependencies:

- **Internal Dependencies**:
  - `efinance.utils`: For type conversion and data processing
  - `efinance.common.config`: For configuration constants
  - `efinance.shared`: For session management
  - `efinance.fund.config`: For fund-specific headers

- **External Dependencies**:
  - `pandas`: For data structures and manipulation
  - `requests`: For HTTP requests
  - `jsonpath`: For JSON data extraction
  - `multitasking`: For concurrent processing
  - `tqdm`: For progress bars
  - `retry`: For request retry logic
  - `BeautifulSoup`: For HTML parsing (used in `get_fund_manager`)

Sources:
- [efinance/fund/getter.py:1-21]()
- [efinance/fund/__init__.py:1-29]()

## Usage Examples

For detailed examples of how to use the Fund Module functions, see the [Fund Examples](#8) page.

---

# Page: Fund Data Retrieval

# Fund Data Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [efinance/fund/__init__.py](efinance/fund/__init__.py)
- [efinance/fund/getter.py](efinance/fund/getter.py)

</details>



This page documents the functions provided by the efinance library for retrieving and analyzing fund data from Eastmoney's data services. The Fund module allows users to access a wide range of fund information, including historical net values, real-time estimates, portfolio compositions, performance metrics, and fund management details.

For information about stock data retrieval, see [Stock Data Retrieval](#3.1).

## Overview of Fund Data Retrieval

The Fund module in efinance provides a comprehensive set of functions for retrieving various types of fund data. These functions interact with Eastmoney's API endpoints to fetch data and return it in structured Pandas DataFrames for easy analysis.

### Fund Data Retrieval Architecture

```mermaid
flowchart TD
    Client["Client Code"] --> |"Function calls"| FundModule["efinance.fund"]
    
    subgraph "Fund Module API"
        FundModule --> HistoricalData["Historical Data Functions
        get_quote_history
        get_quote_history_multi"]
        FundModule --> RealtimeData["Real-time Data Functions
        get_realtime_increase_rate"]
        FundModule --> FundInfo["Fund Information Functions
        get_fund_codes
        get_base_info
        get_fund_manager"]
        FundModule --> PortfolioData["Portfolio Analysis Functions
        get_invest_position
        get_types_percentage
        get_industry_distribution"]
        FundModule --> PerformanceData["Performance Analysis Functions
        get_period_change
        get_public_dates"]
        FundModule --> Reports["Documentation
        get_pdf_reports"]
    end
    
    subgraph "Data Processing Pipeline"
        direction LR
        HTTP["HTTP Request"] --> |"JSON Response"| Parsing["JSON Parsing"] 
        Parsing --> DataCleaning["Data Cleaning"] 
        DataCleaning --> TypeConversion["Type Conversion"] 
        TypeConversion --> DataFrame["Pandas DataFrame"]
    end
    
    FundModule --> |"Uses"| DataProcessing["Data Processing Pipeline"]
    DataProcessing --> Eastmoney["Eastmoney API"]
```

Sources: [efinance/fund/getter.py:1-940](), [efinance/fund/__init__.py:1-30]()

## Historical Fund Data Retrieval

The Fund module provides functions to retrieve historical net value data for funds, which is essential for analyzing fund performance over time.

### Getting Historical Net Values

The `get_quote_history` function retrieves historical net value data for a single fund. This includes the unit net value, accumulated net value, and daily change rate.

```python
import efinance as ef

# Get historical net values for a fund
historical_data = ef.fund.get_quote_history('161725')
```

Example output:

| 日期 | 单位净值 | 累计净值 | 涨跌幅 |
|------|---------|---------|-------|
| 2021-06-11 | 1.5188 | 3.1499 | -3.09 |
| 2021-06-10 | 1.5673 | 3.1984 | 1.69 |
| ... | ... | ... | ... |

For retrieving historical data for multiple funds simultaneously, the `get_quote_history_multi` function can be used:

```python
import efinance as ef

# Get historical net values for multiple funds
fund_codes = ['161725', '005827']
multi_historical_data = ef.fund.get_quote_history_multi(fund_codes)
```

Sources: [efinance/fund/getter.py:32-133]()

### Data Retrieval Process

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant FundGetter as "fund.getter"
    participant Session as "fund_session"
    participant API as "Eastmoney API"
    
    Client->>FundGetter: get_quote_history(fund_code)
    FundGetter->>FundGetter: Prepare request data
    FundGetter->>Session: HTTP GET request
    Session->>API: Request to FundMNHisNetList
    API->>Session: JSON response
    Session->>FundGetter: JSON data
    FundGetter->>FundGetter: Parse data
    FundGetter->>FundGetter: Create DataFrame
    FundGetter->>FundGetter: Apply to_numeric
    FundGetter->>Client: Return DataFrame
```

Sources: [efinance/fund/getter.py:32-108]()

## Real-time Fund Data Retrieval

### Getting Real-time Increase Rates

The `get_realtime_increase_rate` function provides real-time estimated increase rates for funds, which is useful for tracking intraday fund performance.

```python
import efinance as ef

# Get real-time increase rate for a single fund
realtime_data = ef.fund.get_realtime_increase_rate('161725')

# Get real-time increase rates for multiple funds
fund_codes = ['161725', '005827']
multi_realtime_data = ef.fund.get_realtime_increase_rate(fund_codes)
```

Example output:

| 基金代码 | 基金名称 | 最新净值 | 最新净值公开日期 | 估算时间 | 估算涨跌幅 |
|---------|---------|---------|----------------|---------|---------|
| 161725 | 招商中证白酒指数(LOF)A | 2.8856 | 2021-09-07 | 2021-09-07 15:00 | 0.64 |
| 005827 | 易方达蓝筹精选混合 | 2.5704 | 2021-09-07 | 2021-09-07 15:00 | 0.67 |

Sources: [efinance/fund/getter.py:136-200]()

## Fund Information Retrieval

### Getting Fund Codes

The `get_fund_codes` function retrieves a list of all public funds from Eastmoney, with optional filtering by fund type.

```python
import efinance as ef

# Get all fund codes
all_funds = ef.fund.get_fund_codes()

# Get only stock-type funds
stock_funds = ef.fund.get_fund_codes(ft='gp')
```

Available fund types:
- `'zq'` - Bond funds
- `'gp'` - Stock funds
- `'etf'` - ETF funds
- `'hh'` - Mixed funds
- `'zs'` - Index funds
- `'fof'` - FOF funds
- `'qdii'` - QDII funds

Sources: [efinance/fund/getter.py:203-278]()

### Getting Basic Fund Information

The `get_base_info` function retrieves basic information about funds, including the fund name, establishment date, latest net value, and fund manager.

```python
import efinance as ef

# Get basic info for a single fund
fund_info = ef.fund.get_base_info('161725')

# Get basic info for multiple funds
fund_codes = ['161725', '005827']
multi_fund_info = ef.fund.get_base_info(fund_codes)
```

Example output for a single fund:
```
基金代码                                 161725
基金简称                         招商中证白酒指数(LOF)A
成立日期                             2015-05-27
涨跌幅                                   -6.03
最新净值                                 1.1959
基金公司                                   招商基金
净值更新日期                           2021-07-30
简介        产品特色：布局白酒领域的指数基金，历史业绩优秀，外资偏爱白酒板块。
```

Sources: [efinance/fund/getter.py:631-759]()

### Getting Fund Manager Information

The `get_fund_manager` function retrieves information about fund managers.

```python
import efinance as ef

# Get fund manager information
manager_info = ef.fund.get_fund_manager('161725')
```

Sources: [efinance/fund/getter.py:281-316]()

## Fund Portfolio Analysis

### Getting Investment Positions

The `get_invest_position` function retrieves a fund's investment positions, showing the stocks held by the fund and their weightings.

```python
import efinance as ef

# Get the latest investment positions
positions = ef.fund.get_invest_position('161725')

# Get investment positions for specific dates
public_dates = ef.fund.get_public_dates('161725')
historical_positions = ef.fund.get_invest_position('161725', public_dates[:2])
```

Example output:

| 基金代码 | 股票代码 | 股票简称 | 持仓占比 | 较上期变化 | 公开日期 |
|---------|---------|---------|---------|---------|---------|
| 161725 | 600519 | 贵州茅台 | 16.78 | 1.36 | 2022-03-31 |
| 161725 | 600809 | 山西汾酒 | 15.20 | 0.52 | 2022-03-31 |
| ... | ... | ... | ... | ... | ... |

Sources: [efinance/fund/getter.py:320-428]()

### Getting Asset Type Distribution

The `get_types_percentage` function retrieves the percentage distribution of different asset types in a fund's portfolio, such as stocks, bonds, and cash.

```python
import efinance as ef

# Get the latest asset type distribution
type_distribution = ef.fund.get_types_percentage('005827')

# Get asset type distribution for specific dates
public_dates = ef.fund.get_public_dates('005827')
historical_distribution = ef.fund.get_types_percentage('005827', public_dates[:2])
```

Example output:

| 基金代码 | 股票比重 | 债券比重 | 现金比重 | 总规模(亿元) | 其他比重 |
|---------|---------|---------|---------|------------|---------|
| 005827 | 94.4 | -- | 6.06 | 880.1570625231 | 0 |
| 005827 | 94.09 | -- | 7.63 | 677.007455712 | 0 |

Sources: [efinance/fund/getter.py:551-626]()

### Getting Industry Distribution

The `get_industry_distribution` function retrieves the industry distribution of a fund's holdings, showing how the fund's investments are allocated across different industries.

```python
import efinance as ef

# Get the latest industry distribution
industry_distribution = ef.fund.get_industry_distribution('161725')

# Get industry distribution for specific dates
public_dates = ef.fund.get_public_dates('161725')
historical_industry_distribution = ef.fund.get_industry_distribution('161725', public_dates[:1])
```

Example output:

| 基金代码 | 行业名称 | 持仓比例 | 公布日期 | 市值 |
|---------|---------|---------|---------|------|
| 161725 | 制造业 | 93.07 | 2021-06-30 | 6492580.019556 |
| 161725 | 金融业 | 0.01 | 2021-06-30 | 485.060688 |
| ... | ... | ... | ... | ... |

Sources: [efinance/fund/getter.py:762-851]()

## Fund Performance Analysis

### Getting Period Change Data

The `get_period_change` function retrieves a fund's performance over different time periods, such as 1 week, 1 month, 3 months, etc.

```python
import efinance as ef

# Get period change data
period_change = ef.fund.get_period_change('161725')
```

Example output:

| 基金代码 | 收益率 | 同类平均 | 同类排行 | 同类总数 | 时间段 |
|---------|-------|---------|---------|---------|-------|
| 161725 | -6.28 | 0.07 | 1408 | 1409 | 近一周 |
| 161725 | 10.85 | 5.82 | 178 | 1382 | 近一月 |
| ... | ... | ... | ... | ... | ... |

Sources: [efinance/fund/getter.py:432-505]()

### Getting Public Disclosure Dates

The `get_public_dates` function retrieves a list of dates when a fund's holdings were publicly disclosed. This is useful for analyzing how a fund's portfolio has changed over time.

```python
import efinance as ef

# Get public disclosure dates
public_dates = ef.fund.get_public_dates('161725')
print(public_dates[:5])  # Show the 5 most recent disclosure dates
```

Example output:
```
['2021-03-31', '2021-01-08', '2020-12-31', '2020-09-30', '2020-06-30']
```

Sources: [efinance/fund/getter.py:507-547]()

## Fund Report Retrieval

### Getting PDF Reports

The `get_pdf_reports` function downloads PDF reports for a fund, such as quarterly reports, annual reports, and other disclosures.

```python
import efinance as ef

# Download the most recent 2 PDF reports
ef.fund.get_pdf_reports('161725', max_count=2)
```

Sources: [efinance/fund/getter.py:854-939]()

## Data Flow and Integration

```mermaid
flowchart TD
    subgraph "Function Categories"
        HistoricalData["Historical Data Functions"]
        RealtimeData["Real-time Data Functions"]
        FundInfo["Fund Information Functions"]
        PortfolioData["Portfolio Analysis Functions"]
        PerformanceData["Performance Analysis Functions"]
    end
    
    subgraph "Fund Analysis Workflow"
        direction TB
        FundSelection["Fund Selection"] --> HistoricalPerformance["Historical Performance Analysis"]
        HistoricalPerformance --> PortfolioComposition["Portfolio Composition Analysis"]
        PortfolioComposition --> IndustryExposure["Industry Exposure Analysis"]
        IndustryExposure --> PerformanceEvaluation["Performance Evaluation"]
        PerformanceEvaluation --> RealtimeMonitoring["Real-time Monitoring"]
    end
    
    FundInfo --> |"supports"| FundSelection
    HistoricalData --> |"supports"| HistoricalPerformance
    PortfolioData --> |"supports"| PortfolioComposition
    PortfolioData --> |"supports"| IndustryExposure
    PerformanceData --> |"supports"| PerformanceEvaluation
    RealtimeData --> |"supports"| RealtimeMonitoring
    
    Client["Client Code"] --> |"uses"| Functions["efinance.fund Functions"]
    Functions --> |"call"| EastmoneyAPI["Eastmoney API Endpoints"]
    EastmoneyAPI --> |"return"| JSONData["JSON Response"]
    JSONData --> |"processed into"| DataFrames["Pandas DataFrames"]
    DataFrames --> |"returned to"| Client
```

Sources: [efinance/fund/getter.py:1-940](), [efinance/fund/__init__.py:1-30]()

## Common Usage Patterns

### Comprehensive Fund Analysis

A typical workflow for comprehensive fund analysis might include:

1. Identifying funds of interest using `get_fund_codes`
2. Getting basic information about these funds using `get_base_info`
3. Analyzing historical performance using `get_quote_history` and `get_period_change`
4. Examining portfolio composition using `get_invest_position`, `get_types_percentage`, and `get_industry_distribution`
5. Monitoring real-time performance using `get_realtime_increase_rate`

### Integration with Pandas Ecosystem

Since all functions return Pandas DataFrames, the data can be easily integrated with the broader Pandas ecosystem for data analysis, visualization, and machine learning.

```python
import efinance as ef
import pandas as pd
import matplotlib.pyplot as plt

# Get historical data
historical_data = ef.fund.get_quote_history('161725')

# Convert date column to datetime
historical_data['日期'] = pd.to_datetime(historical_data['日期'])

# Set date as index
historical_data.set_index('日期', inplace=True)

# Plot unit net value over time
historical_data['单位净值'].plot(figsize=(12, 6), title='Fund 161725 Unit Net Value Over Time')
plt.ylabel('Unit Net Value')
plt.grid(True)
plt.show()
```

Sources: [efinance/fund/getter.py:1-940]()

---

# Page: Bond Module

# Bond Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [efinance/bond/__init__.py](efinance/bond/__init__.py)
- [efinance/bond/config.py](efinance/bond/config.py)
- [efinance/bond/getter.py](efinance/bond/getter.py)

</details>



## Purpose and Scope

The Bond Module provides a comprehensive set of functions for retrieving and analyzing bond data from the Eastmoney financial data service. It allows users to access basic bond information, historical price data, real-time quotes, capital flow data, and transaction details. The module is part of the efinance package and follows a similar structure to the other asset modules (stock, fund, and futures).

Sources: [efinance/bond/__init__.py:1-20]()

## Architecture Overview

The Bond Module integrates with the broader efinance architecture by leveraging common infrastructure components. It focuses on bond-specific functionality while delegating common operations to shared utilities.

### Bond Module in efinance Architecture

```mermaid
graph TD
    Client["Client Code"] --> BondModule["efinance.bond"]
    BondModule --> CommonInfra["efinance.common"]
    CommonInfra --> EastmoneyAPI["Eastmoney API"]
    EastmoneyAPI --> CommonInfra
    CommonInfra --> BondModule
    BondModule --> Client

    subgraph "Bond Module Functions (getter.py)"
        get_base_info["get_base_info()"]
        get_all_base_info["get_all_base_info()"]
        get_quote_history["get_quote_history()"]
        get_realtime_quotes["get_realtime_quotes()"]
        get_history_bill["get_history_bill()"]
        get_today_bill["get_today_bill()"]
        get_deal_detail["get_deal_detail()"]
    end

    subgraph "Common Infrastructure"
        CommonGetter["common.getter"]
        Utils["utils"]
        Config["config"]
    end
    
    BondModule --> get_base_info
    BondModule --> get_all_base_info
    BondModule --> get_quote_history
    BondModule --> get_realtime_quotes
    BondModule --> get_history_bill
    BondModule --> get_today_bill
    BondModule --> get_deal_detail
    
    CommonInfra --> CommonGetter
    CommonInfra --> Utils
    CommonInfra --> Config
```

Sources: [efinance/bond/__init__.py:1-20](), [efinance/bond/getter.py:1-15]()

### Data Flow Architecture

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant BondGetter as efinance.bond.getter
    participant CommonGetter as efinance.common.getter
    participant Utils as efinance.utils
    participant Eastmoney as Eastmoney API
    
    Client->>BondGetter: Call function (e.g., get_base_info)
    BondGetter->>Utils: get_quote_id (if needed)
    BondGetter->>CommonGetter: Delegate request
    CommonGetter->>Eastmoney: HTTP request with parameters
    Eastmoney->>CommonGetter: JSON response
    CommonGetter->>Utils: Process data with to_numeric decorators
    CommonGetter->>BondGetter: Return processed data
    BondGetter->>BondGetter: Rename columns using config mappings
    BondGetter->>Client: Return DataFrame/Series
```

Sources: [efinance/bond/getter.py:1-15](), [efinance/bond/getter.py:224-301]()

## Core Functions

The Bond Module provides seven main functions for accessing different types of bond data:

### Bond Information Retrieval

#### get_base_info

Retrieves basic information for single or multiple bonds.

```python
def get_base_info(bond_codes: Union[str, List[str]]) -> Union[pd.DataFrame, pd.Series]:
```

- Parameters:
  - `bond_codes`: Bond code(s) or name(s) as string or list of strings
- Returns:
  - Series (for single bond) or DataFrame (for multiple bonds) with bond information

Sources: [efinance/bond/getter.py:81-130]()

#### get_all_base_info

Retrieves basic information for all available bonds.

```python
def get_all_base_info() -> pd.DataFrame:
```

- Returns:
  - DataFrame with basic information for all bonds

Sources: [efinance/bond/getter.py:133-187]()

### Historical & Real-time Quotes

#### get_quote_history

Retrieves historical K-line data for bonds.

```python
def get_quote_history(bond_codes: Union[str, List[str]], beg: str = "19000101", 
                      end: str = "20500101", klt: int = 101, fqt: int = 1, 
                      **kwargs) -> Union[pd.DataFrame, Dict[str, pd.DataFrame]]:
```

- Parameters:
  - `bond_codes`: Bond code(s) or name(s)
  - `beg`: Start date in format 'YYYYMMDD'
  - `end`: End date in format 'YYYYMMDD'
  - `klt`: Time interval (1=minute, 5=5min, 15=15min, 30=30min, 60=60min, 101=daily, 102=weekly, 103=monthly)
  - `fqt`: Price adjustment method (0=none, 1=forward, 2=backward)
- Returns:
  - DataFrame or dict of DataFrames with K-line data

Sources: [efinance/bond/getter.py:224-301]()

#### get_realtime_quotes

Retrieves real-time quotes for all bonds in the market.

```python
def get_realtime_quotes(**kwargs) -> pd.DataFrame:
```

- Returns:
  - DataFrame with real-time quotes for all bonds

Sources: [efinance/bond/getter.py:190-221]()

### Capital Flow Data

#### get_history_bill

Retrieves historical capital flow data for a bond.

```python
def get_history_bill(bond_code: str) -> pd.DataFrame:
```

- Parameters:
  - `bond_code`: Bond code
- Returns:
  - DataFrame with historical capital flow data

Sources: [efinance/bond/getter.py:304-327]()

#### get_today_bill

Retrieves intraday minute-level capital flow data for a bond.

```python
def get_today_bill(bond_code: str) -> pd.DataFrame:
```

- Parameters:
  - `bond_code`: Bond code
- Returns:
  - DataFrame with intraday capital flow data

Sources: [efinance/bond/getter.py:330-365]()

### Transaction Details

#### get_deal_detail

Retrieves transaction details for a bond's latest trading day.

```python
def get_deal_detail(bond_code: str, max_count: int = 1000000, **kwargs) -> pd.DataFrame:
```

- Parameters:
  - `bond_code`: Bond code or name
  - `max_count`: Maximum number of records to retrieve
- Returns:
  - DataFrame with transaction details

Sources: [efinance/bond/getter.py:368-413]()

## Data Structures

### Bond Base Information Fields

The base information returned by `get_base_info` and `get_all_base_info` includes:

| Field | Description |
|-------|-------------|
| 债券代码 | Bond code |
| 债券名称 | Bond name |
| 正股代码 | Underlying stock code |
| 正股名称 | Underlying stock name |
| 债券评级 | Bond rating |
| 申购日期 | Subscription date |
| 发行规模(亿) | Issue size (billion yuan) |
| 网上发行中签率(%) | Online issue winning rate (%) |
| 上市日期 | Listing date |
| 到期日期 | Maturity date |
| 期限(年) | Duration (years) |
| 利率说明 | Interest rate description |

Sources: [efinance/bond/config.py:1-19]()

### Quote History Data Fields

The historical quotes returned by `get_quote_history` include:

| Field | Description |
|-------|-------------|
| 债券名称 | Bond name |
| 债券代码 | Bond code |
| 日期 | Date |
| 开盘 | Opening price |
| 收盘 | Closing price |
| 最高 | Highest price |
| 最低 | Lowest price |
| 成交量 | Trading volume |
| 成交额 | Trading amount |
| 振幅 | Amplitude |
| 涨跌幅 | Price change percentage |
| 涨跌额 | Price change amount |
| 换手率 | Turnover rate |

Sources: [efinance/bond/getter.py:224-301]()

### Real-time Quote Fields

The real-time quotes returned by `get_realtime_quotes` include:

| Field | Description |
|-------|-------------|
| 债券代码 | Bond code |
| 债券名称 | Bond name |
| 涨跌幅 | Price change percentage |
| 最新价 | Latest price |
| 最高 | Highest price |
| 最低 | Lowest price |
| 今开 | Opening price |
| 涨跌额 | Price change amount |
| 换手率 | Turnover rate |
| 量比 | Volume ratio |
| 成交量 | Trading volume |
| 成交额 | Trading amount |
| 昨日收盘 | Yesterday's closing price |
| 总市值 | Total market value |
| 流通市值 | Circulating market value |
| 市场类型 | Market type |

Sources: [efinance/bond/getter.py:190-221]()

## Implementation Details

### Field Mapping Configuration

The Bond Module uses the `EASTMONEY_BOND_BASE_INFO_FIELDS` configuration constant to map API response fields to user-friendly names:

```mermaid
graph TD
    ApiResponse["Eastmoney API Response"] --> JsonExtraction["JSON Extraction"]
    JsonExtraction --> FieldMapping["Field Mapping via EASTMONEY_BOND_BASE_INFO_FIELDS"]
    FieldMapping --> PandasDataFrame["Pandas DataFrame with User-Friendly Column Names"]
    
    subgraph "Field Mapping Examples"
        SECURITY_CODE["SECURITY_CODE"] --> BondCode["债券代码"]
        SECURITY_NAME_ABBR["SECURITY_NAME_ABBR"] --> BondName["债券名称"]
        CONVERT_STOCK_CODE["CONVERT_STOCK_CODE"] --> UnderlyingCode["正股代码"]
    end
```

Sources: [efinance/bond/config.py:5-19](), [efinance/bond/getter.py:32-50]()

### Multitasking for Parallel Requests

For retrieving data for multiple bonds, the module uses multitasking to parallelize HTTP requests:

```mermaid
graph TD
    get_base_info_multi["get_base_info_multi()"] --> ForEachBond["For each bond_code"]
    ForEachBond --> ParallelTask["@multitasking.task decorator"]
    ParallelTask --> StartFunction["start(bond_code)"]
    StartFunction --> SingleBondRequest["get_base_info_single(bond_code)"]
    SingleBondRequest --> AppendResult["Append Series to results list"]
    AppendResult --> WaitForCompletion["multitasking.wait_for_tasks()"]
    WaitForCompletion --> CombineResults["Combine Series into DataFrame"]
```

Sources: [efinance/bond/getter.py:53-78]()

### Integration with Common Infrastructure

The Bond Module delegates data retrieval operations to common infrastructure components:

| Bond Module Function | Common Module Delegate |
|----------------------|------------------------|
| `get_quote_history` | `get_quote_history_for_bond` |
| `get_realtime_quotes` | `get_realtime_quotes_by_fs` |
| `get_history_bill` | `get_history_bill_for_bond` |
| `get_today_bill` | `get_today_bill_for_bond` |
| `get_deal_detail` | `get_deal_detail_for_bond` |

Sources: [efinance/bond/getter.py:7-12](), [efinance/bond/getter.py:289-291](), [efinance/bond/getter.py:219](), [efinance/bond/getter.py:325-326](), [efinance/bond/getter.py:362-363](), [efinance/bond/getter.py:411-412]()

## Evolution History

Notable changes to the Bond Module over time include:

| Version | Date | Changes |
|---------|------|---------|
| v0.4.5 | 2022-06-05 | Fixed an issue in `get_base_info` when converting stock codes |
| v0.4.5 | 2022-06-05 | Added functionality to get the latest transaction details for bonds (`get_deal_detail`) |
| v0.3.5 | 2021-08-15 | Added functionality to get historical bill data for bonds (`get_history_bill`) |

Sources: [changelog.md:93-102]()

## Usage Examples

### Retrieving Bond Basic Information

```python
import efinance as ef

# Get information for a single bond
bond_info = ef.bond.get_base_info('123111')
print(bond_info['债券名称'], bond_info['正股名称'])

# Get information for multiple bonds
bonds_df = ef.bond.get_base_info(['123111', '113050'])
print(bonds_df[['债券代码', '债券名称', '正股名称']])

# Get information for all bonds
all_bonds = ef.bond.get_all_base_info()
```

### Retrieving Historical Price Data

```python
import efinance as ef

# Get daily K-line data
daily_data = ef.bond.get_quote_history('123111')

# Get 5-minute K-line data
intraday_data = ef.bond.get_quote_history('123111', klt=5)

# Get data for a specific date range
date_range_data = ef.bond.get_quote_history('123111', beg='20210101', end='20210630')
```

### Analyzing Capital Flow

```python
import efinance as ef

# Get historical capital flow data
history_bill = ef.bond.get_history_bill('123111')

# Get intraday capital flow data
today_bill = ef.bond.get_today_bill('123111')
```

### Retrieving Transaction Details

```python
import efinance as ef

# Get transaction details for the latest trading day
deal_detail = ef.bond.get_deal_detail('113050')

# Limit the number of records
limited_detail = ef.bond.get_deal_detail('113050', max_count=100)
```

## Summary

The Bond Module provides a comprehensive set of tools for retrieving and analyzing bond data from the Eastmoney financial data service. It follows a consistent design pattern with other asset modules in the efinance library, leveraging common infrastructure while providing bond-specific functionality. The module supports retrieving basic bond information, historical and real-time price data, capital flow data, and transaction details, making it suitable for a wide range of bond analysis tasks.

---

# Page: Futures Module

# Futures Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [efinance/futures/__init__.py](efinance/futures/__init__.py)
- [efinance/futures/getter.py](efinance/futures/getter.py)

</details>



## Overview

The Futures Module provides functionality for retrieving and analyzing futures market data from China's major futures exchanges. It enables users to access basic information about futures contracts, historical price data, real-time market quotes, and detailed transaction information.

This module is part of the broader efinance package, focusing specifically on futures markets. For information about other financial instruments, see [Stock Module](#3), [Fund Module](#4), or [Bond Module](#5).

## Module Structure and Functionality

The Futures Module exposes four primary functions for accessing futures market data:

```mermaid
flowchart TD
    Client([Client Code]) -->|"import efinance as ef"| efinance
    efinance -->|"ef.futures"| FuturesModule["Futures Module"]
    
    subgraph "Public API Functions"
        FuturesModule -->|"ef.futures.get_futures_base_info()"| GetBaseInfo["Get basic information\nabout all futures contracts"]
        FuturesModule -->|"ef.futures.get_quote_history()"| GetHistory["Get historical price data\nfor specific futures"]
        FuturesModule -->|"ef.futures.get_realtime_quotes()"| GetRealTime["Get real-time quotes\nfor all futures"]
        FuturesModule -->|"ef.futures.get_deal_detail()"| GetDeal["Get transaction details\nfor specific futures"]
    end
    
    GetBaseInfo -->|"Uses"| GetRealTime
    GetHistory -->|"Calls"| CommonHistory["common.get_quote_history_for_futures"]
    GetRealTime -->|"Calls"| CommonRealtime["common.get_realtime_quotes_by_fs"]
    GetDeal -->|"Calls"| CommonDeal["common.get_deal_detail_for_futures"]
    
    CommonHistory -->|"Requests"| Eastmoney[("Eastmoney API")]
    CommonRealtime -->|"Requests"| Eastmoney
    CommonDeal -->|"Requests"| Eastmoney
```

Sources: [efinance/futures/__init__.py:1-13](), [efinance/futures/getter.py:1-9]()

## Data Flow Architecture

The data flow in the Futures Module follows a consistent pattern:

```mermaid
flowchart LR
    Client([Client Code]) -->|"1. Function Call"| FuturesAPI["Futures API"]
    FuturesAPI -->|"2. Delegate Request"| CommonInfra["Common Infrastructure"]
    CommonInfra -->|"3. HTTP Request"| Eastmoney[("Eastmoney API")]
    Eastmoney -->|"4. JSON Response"| CommonInfra
    CommonInfra -->|"5. Process Data"| CommonDF["Common DataFrame"]
    CommonDF -->|"6. Futures-Specific Processing"| FuturesDF["Futures DataFrame"]
    FuturesDF -->|"7. Return Result"| Client
```

Sources: [efinance/futures/getter.py:1-231]()

## Function Reference

### get_futures_base_info()

Retrieves basic information about all futures contracts from four exchanges (ZCE, DCE, CFFEX, and SHFE).

**Signature:**
```python
def get_futures_base_info() -> pd.DataFrame:
```

**Returns:** DataFrame containing futures contract codes, names, market IDs, and market types.

**Implementation Details:**
- Internally calls `get_realtime_quotes()` and filters specific columns
- Returns a subset of columns: ["期货代码", "期货名称", "行情ID", "市场类型"]

**Example:**
```python
import efinance as ef
futures_info = ef.futures.get_futures_base_info()
```

**Sample Output:**
```
    期货代码   期货名称        行情ID    市场类型
0      ZCM  动力煤主力     115.ZCM     郑商所
1    ZC201 动力煤201   115.ZC201     郑商所
2       jm   焦炭主力      114.jm     大商所
...    ...    ...         ...     ...
```

Sources: [efinance/futures/getter.py:12-46]()

### get_quote_history()

Retrieves historical price data for one or more futures contracts.

**Signature:**
```python
def get_quote_history(
    quote_ids: Union[str, List[str]],
    beg: str = "19000101",
    end: str = "20500101",
    klt: int = 101,
    fqt: int = 1,
    **kwargs
) -> pd.DataFrame:
```

**Parameters:**
- `quote_ids`: Single or list of futures quote IDs (from `行情ID` column in `get_futures_base_info()`)
- `beg`: Start date (format: "YYYYMMDD")
- `end`: End date (format: "YYYYMMDD")
- `klt`: Time interval (1=minute, 5=5min, 15=15min, 30=30min, 60=60min, 101=daily, 102=weekly, 103=monthly)
- `fqt`: Adjustment method (0=no adjustment, 1=forward adjustment, 2=backward adjustment)

**Returns:** 
- For single quote ID: DataFrame with historical price data
- For multiple quote IDs: Dictionary of DataFrames, or single concatenated DataFrame if `return_df=True` in kwargs

**Implementation Details:**
- Delegates to `common.get_quote_history_for_futures` with `quote_id_mode=True`
- Renames general column names to futures-specific ones
- Offers extended functionality through kwargs (e.g., `return_df=True` to return a single DataFrame)

**Example:**
```python
import efinance as ef
# Get data for a single futures contract
quote_id = ef.futures.get_realtime_quotes()['行情ID'][0]
history = ef.futures.get_quote_history(quote_id)

# Get data for multiple contracts as a single DataFrame
quote_ids = ef.futures.get_realtime_quotes()['行情ID'][:3]
multiple_history = ef.futures.get_quote_history(quote_ids, return_df=True)
```

Sources: [efinance/futures/getter.py:49-156]()

### get_realtime_quotes()

Retrieves the latest market data for all futures contracts.

**Signature:**
```python
@process_dataframe_and_series(remove_columns_and_indexes=["市场编号"])
def get_realtime_quotes() -> pd.DataFrame:
```

**Returns:** DataFrame containing current market data for all futures contracts (prices, changes, volumes, etc.)

**Implementation Details:**
- Uses `common.get_realtime_quotes_by_fs` with futures-specific configuration from `FS_DICT["futures"]`
- Decorated with `process_dataframe_and_series` to remove certain columns and apply other processing
- Renames general column names to futures-specific ones ("代码" → "期货代码", "名称" → "期货名称")

**Example:**
```python
import efinance as ef
quotes = ef.futures.get_realtime_quotes()
```

**Sample Output:**
```
    期货代码   期货名称  涨跌幅    最新价    最高    最低    今开   涨跌额 换手率  量比 动态市盈率   成交量       成交额   昨日收盘  总市值 流通市值      行情ID    市场类型
0      ZCM  动力煤主力  6.28  836.6  843.8  796.8  796.8  49.4   -  2.82     -  82954  6850341376.0   793.0    -     -  115.ZCM     郑商所
...    ...    ...   ...    ...    ...    ...    ...   ...  ...   ...   ...    ...          ...     ...   ...   ...     ...     ...
```

Sources: [efinance/futures/getter.py:159-196]()

### get_deal_detail()

Retrieves detailed transaction information for a specific futures contract on the latest trading day.

**Signature:**
```python
def get_deal_detail(quote_id: str, max_count: int = 1000000) -> pd.DataFrame:
```

**Parameters:**
- `quote_id`: The quote ID of the futures contract (from `行情ID` column in `get_futures_base_info()`)
- `max_count`: The maximum number of transaction records to return (default: 1000000)

**Returns:** DataFrame containing transaction details (time, price, volume, etc.)

**Implementation Details:**
- Delegates to `common.get_deal_detail_for_futures`
- Renames general column names to futures-specific ones ("代码" → "期货代码", "名称" → "期货名称")

**Example:**
```python
import efinance as ef
quote_id = ef.futures.get_realtime_quotes()['行情ID'][0]
deals = ef.futures.get_deal_detail(quote_id, max_count=10)
```

**Sample Output:**
```
    期货名称 期货代码      时间   昨收   成交价 成交量    单数
0  动力煤主力  ZCM  21:00:00  0.0  879.0   23   0.0
1  动力煤主力  ZCM  21:00:00  0.0  879.0    0 -373.0
...
```

Sources: [efinance/futures/getter.py:199-231]()

## Integration with Common Infrastructure

The Futures Module relies heavily on the efinance common infrastructure, following a pattern where futures-specific functions delegate to common functions and then apply specialized processing.

```mermaid
flowchart TD
    subgraph "futures/getter.py"
        FGet1["get_futures_base_info()"]
        FGet2["get_quote_history()"]
        FGet3["get_realtime_quotes()"]
        FGet4["get_deal_detail()"]
    end
    
    subgraph "common Module"
        CGet1["get_quote_history_for_futures()"]
        CGet2["get_realtime_quotes_by_fs()"]
        CGet3["get_deal_detail_for_futures()"]
        CConfig["FS_DICT (from common.config)"]
    end
    
    subgraph "utils Module"
        UProc["process_dataframe_and_series() decorator"]
    end
    
    FGet1 -->|"Uses internally"| FGet3
    FGet2 -->|"Imports and calls"| CGet1
    FGet3 -->|"Imports and calls"| CGet2
    FGet3 -->|"Uses"| CConfig
    FGet3 -->|"Decorated by"| UProc
    FGet4 -->|"Imports and calls"| CGet3
```

Sources: [efinance/futures/getter.py:1-9]()

## Development History

The Futures Module has evolved through several versions with notable enhancements:

| Version | Date | Changes |
|---------|------|---------|
| v0.5.0 | 2023-01-08 | Added support for Guangzhou Futures Exchange (广期所) quotes |
| v0.4.6 | 2022-06-05 | Added functionality to get transaction details for futures (`get_deal_detail`) |
| v0.3.6 | 2021-08-21 | Added real-time quotes functionality for futures (`get_realtime_quotes`) |

Sources: [changelog.md:47-52](), [changelog.md:99-101](), [changelog.md:209-212]()

## Usage Examples

### Basic Usage Pattern

A typical workflow for working with futures data:

1. Get basic information about all futures contracts:
```python
import efinance as ef
futures_info = ef.futures.get_futures_base_info()
```

2. Extract quote IDs for specific contracts of interest:
```python
# Filter for specific futures (e.g., "动力煤主力")
coal_futures = futures_info[futures_info['期货名称'] == '动力煤主力']
quote_id = coal_futures['行情ID'].iloc[0]
```

3. Get historical price data:
```python
# Daily data for the past year
from datetime import datetime
end_date = datetime.now().strftime('%Y%m%d')
start_date = (datetime.now().replace(year=datetime.now().year-1)).strftime('%Y%m%d')
history = ef.futures.get_quote_history(quote_id, beg=start_date, end=end_date)
```

4. Get real-time quotes:
```python
real_time = ef.futures.get_realtime_quotes()
# Filter for contracts of interest
coal_real_time = real_time[real_time['期货名称'] == '动力煤主力']
```

5. Get transaction details:
```python
deals = ef.futures.get_deal_detail(quote_id, max_count=100)
```

Sources: [efinance/futures/getter.py:12-231]()

## Notes

- The `行情ID` parameter required by several functions follows a specific format (e.g., "115.ZCM") that combines a market code and the futures code.
- All data is sourced from Eastmoney's API and returned as Pandas DataFrames for easy analysis.
- The module supports various Chinese futures exchanges including ZCE (郑商所), DCE (大商所), CFFEX (中金所), SHFE (上期所), and Guangzhou Futures Exchange (广期所).

---

# Page: API Evolution

# API Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)

</details>



## Purpose and Scope

This document provides a detailed history of the efinance API development from version 0.3.0 (August 2021) to version 0.5.5 (March 2025). It covers additions, changes, improvements, and deprecations across all modules of the efinance system. For information about the overall system architecture, see [System Architecture](#1.2).

## Version Timeline

The following diagram illustrates the chronological evolution of the efinance API through its major versions:

```mermaid
timeline
    title efinance API Major Version Timeline
    section v0.3.x Series
        Aug 2021 : v0.3.0 : "Session mechanism & caching"
        Aug 2021 : v0.3.5 : "Common module introduction" 
        Aug 2021 : v0.3.6 : "Futures real-time quotes"
        Sep 2021 : v0.3.8 : "ETF/LOF support"
        Oct 2021 : v0.3.9 : "Index components & optimizations"
    section v0.4.x Series
        Dec 2021 : v0.4.0 : "North Exchange A-share support"
        Mar 2022 : v0.4.2 : "Quote snapshot"
        Apr 2022 : v0.4.4 : "Python 3.10+ support"
        Jun 2022 : v0.4.6 : "Common module enhancement"
        Jul 2022 : v0.4.9 : "Quote history options"
    section v0.5.x Series
        Jan 2023 : v0.5.0 : "Market extensions"
        Feb 2024 : v0.5.1 : "Stock market parameters"
        Mar 2025 : v0.5.5 : "Performance optimizations"
```

Sources: [changelog.md:1-274]()

## API Function Evolution

This diagram maps the key API functions to their implementation components, showing the relationship between the user-facing API and the internal code structure:

```mermaid
graph LR
    subgraph "Public API Functions"
        get_quote_history["get_quote_history()
        Historical price data"]
        
        get_realtime_quotes["get_realtime_quotes()
        Current market data"]
        
        get_base_info["get_base_info()
        Security fundamentals"]
        
        get_deal_detail["get_deal_detail()
        Transaction details"]
    end
    
    subgraph "Implementation Components"
        common_getter["common.getter
        Core data retrieval"]
        
        asset_modules["Asset-specific modules
        (stock/fund/bond/futures)"]
        
        utils["utils module
        Data processing"]
    end
    
    get_quote_history --> common_getter
    get_realtime_quotes --> common_getter
    get_base_info --> asset_modules
    get_deal_detail --> asset_modules
    
    asset_modules --> common_getter
    common_getter --> utils
```

Sources: [changelog.md:127-135](), [changelog.md:93-101]()

## Module-Specific Evolution

### Stock Module Evolution

The stock module has undergone significant expansion since its initial release:

```mermaid
graph TD
    stock_v3["Stock Module v0.3.x (2021)
    - Company performance data
    - Quarterly results
    - IPO information
    - Index members
    - Shareholder data
    - Top trader data"]
    
    stock_v4["Stock Module v0.4.x (2022)
    - get_quote_snapshot (3s snapshots)
    - get_deal_detail (transaction details)
    - get_belong_board (board information)
    - 1-minute K-line data
    - Extended quote history options"]
    
    stock_v5["Stock Module v0.5.x (2023-2025)
    - Market retrieval parameters
    - Optimized realtime_quotes pagination
    - Performance improvements for:
      - get_all_company_performance
      - get_latest_holder_number"]
    
    stock_v3 --> stock_v4 --> stock_v5
```

Sources: [changelog.md:27-28](), [changelog.md:76-77](), [changelog.md:121-122](), [changelog.md:134-135](), [changelog.md:159-161]()

### Fund, Bond, and Futures Modules Evolution

```mermaid
graph TD
    subgraph "Fund Module"
        fund_v3["Fund v0.3.x (2021)
        - ETF/LOF real-time quotes
        - Enhanced rate estimation
        - Optimized fund list retrieval"]
        
        fund_v4["Fund v0.4.x (2022)
        - Bug fixes in code retrieval
        - Bug fixes in rate estimation"]
    end
    
    subgraph "Bond Module"
        bond_v3["Bond v0.3.x (2021)
        - Historical order flow data"]
        
        bond_v4["Bond v0.4.x (2022)
        - Deal details functionality
        - Fixed stock code conversion in get_base_info"]
    end
    
    subgraph "Futures Module"
        futures_v3["Futures v0.3.x (2021)
        - Real-time quotes"]
        
        futures_v4["Futures v0.4.x (2022)
        - Deal details functionality"]
        
        futures_v5["Futures v0.5.x (2023)
        - Guangzhou Futures Exchange support"]
    end
    
    fund_v3 --> fund_v4
    bond_v3 --> bond_v4
    futures_v3 --> futures_v4 --> futures_v5
```

Sources: [changelog.md:175-176](), [changelog.md:97-101](), [changelog.md:51-52](), [changelog.md:210-212]()

## Common Infrastructure Evolution

The common infrastructure underlying all asset-specific modules has evolved as follows:

```mermaid
graph TD
    infra_v3["v0.3.x Infrastructure (2021)
    - Session mechanism
    - Search result caching
    - Cache expiration
    - Common module creation
    - JsonPath data parsing"]
    
    infra_v4["v0.4.x Infrastructure (2022)
    - North Exchange support
    - Python 3.10+ compatibility
    - Enhanced common module
    - Functions moved from stock to common"]
    
    infra_v5["v0.5.x Infrastructure (2023-2025)
    - Market extension functions
    - Improved pagination logic
    - Performance optimizations"]
    
    infra_v3 --> infra_v4 --> infra_v5
```

Sources: [changelog.md:219-222](), [changelog.md:86-90](), [changelog.md:52-53]()

## Breaking Changes and Deprecations

```mermaid
graph TD
    subgraph "Breaking Changes & API Deprecations"
        bc1["v0.4.4 (Apr 2022)
        Renamed function:
        get_belong_plate → get_belong_board"]
        
        bc2["v0.4.6 (Jun 2022)
        Structural change:
        Moved functions from stock module
        to common module"]
        
        bc3["v0.4.7 (Jun 2022)
        Fixed:
        Function name spelling errors"]
    end
    
    bc1 --> bc2 --> bc3
```

Sources: [changelog.md:112-114](), [changelog.md:86-90](), [changelog.md:80-81]()

## Performance Optimization Timeline

Performance improvements have been a key focus throughout the API's evolution:

| Version | Date | Performance Optimization |
|---------|------|--------------------------|
| v0.3.0 | Aug 2021 | Search result caching mechanism |
| v0.3.1 | Aug 2021 | Session mechanism for HTTP requests |
| v0.3.9 | Oct 2021 | Cache expiration time; Optimized fund list retrieval |
| v0.4.6 | Jun 2022 | Enhanced common module configuration |
| v0.5.3 | Feb 2025 | Automatic pagination for complete data retrieval |
| v0.5.4 | Mar 2025 | Enhanced smart pagination for real-time quotes |
| v0.5.5 | Mar 2025 | Optimized company performance and holder number retrieval |

Sources: [changelog.md:3-12](), [changelog.md:268-274](), [changelog.md:257-262]()

## API Function Growth by Version

The following table shows the expansion of key API functions across major versions:

| Function Category | v0.3.x | v0.4.x | v0.5.x | Description |
|-------------------|:------:|:------:|:------:|-------------|
| Historical Data   | ✓      | ✓+     | ✓+     | Enhanced with more options in v0.4.9 |
| Real-time Quotes  | ✓      | ✓      | ✓+     | Improved pagination in v0.5.3-v0.5.5 |
| Company Data      | ✓      | ✓      | ✓+     | Optimized in v0.5.5 |
| Board/Index Data  | ✓      | ✓+     | ✓+     | Added in v0.4.3, renamed in v0.4.4 |
| Shareholder Data  | ✓      | ✓      | ✓+     | Optimized in v0.5.5 |
| Transaction Details | -    | ✓      | ✓      | Added in v0.4.3 for stocks, v0.4.5 for others |
| Market Types      | ✓      | ✓+     | ✓++    | North Exchange in v0.4.0, extensible in v0.5.0 |
| Fund Features     | ✓      | ✓      | ✓      | ETF/LOF support added in v0.3.8 |
| Futures Markets   | ✓      | ✓      | ✓+     | Guangzhou Exchange added in v0.5.0 |

Sources: [changelog.md:1-274]()

## Detailed Version Changelog

### v0.5.x Series (2023-2025)

#### v0.5.5 (March 2025)
- **Fixed**: Eliminated duplicate data in `get_realtime_quotes` during trading hours
- **Changed**: Optimized speed for `get_all_company_performance` and `get_latest_holder_number`

#### v0.5.4 (March 2025)
- **Fixed**: Enhanced smart pagination for `get_realtime_quotes`

#### v0.5.3 (February 2025)
- **Fixed**: Implemented automatic pagination for `get_realtime_quotes` to retrieve complete data

#### v0.5.2 (April 2024)
- **Fixed**: Added missing dependencies in setup.py

#### v0.5.1 (February 2024)
- **Added**: Parameters for retrieving stock market data

#### v0.5.0 (January 2023)
- **Added**: Support for Guangzhou Futures Exchange quotes
- **Added**: Functions for extending market types

### v0.4.x Series (2021-2022)

#### v0.4.9 (July 2022)
- **Added**: More options for `get_quote_history`

#### v0.4.8 (June 2022)
- **Fixed**: Bug in stock module's `get_base_info` function

#### v0.4.7 (June 2022)
- **Added**: Functionality to get 1-minute K-lines for recent days
- **Fixed**: Function name spelling errors

#### v0.4.6 (June 2022)
- **Changed**: Extracted functions from `stock` module to `common` module
- **Changed**: Enhanced `common` module configuration to support custom attribute retrieval

#### v0.4.5 (June 2022)
- **Fixed**: Issues with stock code conversion in bond module's `get_base_info`
- **Added**: Deal detail functionality for `futures` and `bond` modules

#### v0.4.4 (April 2022)
- **Added**: Support for Python 3.10 and above
- **Changed**: Renamed `get_belong_plate` to `get_belong_board` in `stock` module

#### v0.4.3 (April 2022)
- **Added**: `get_belong_plate` function in `stock` module for retrieving board information
- **Added**: `get_deal_detail` function in `stock` module for retrieving latest trading day transaction details

#### v0.4.2 (March 2022)
- **Changed**: Extended `get_quote_history` to support return type specification via kwargs
- **Added**: `get_quote_snapshot` function in `stock` module for 3-second market snapshots

#### v0.4.0 (December 2021)
- **Fixed**: Naming errors and bugs in fund module
- **Added**: Support for North Exchange A-share market quotes

### v0.3.x Series (2021)

Key developments in the v0.3.x series included the establishment of the core infrastructure, introduction of the common module, and implementation of fundamental functionality across all asset modules.

Sources: [changelog.md:3-274]()

## Future API Direction

Based on the evolutionary trends observed in the changelog, future development of the efinance API is likely to focus on:

1. Further performance optimizations for high-volume data requests
2. Enhanced pagination and data retrieval mechanisms
3. Support for additional market types and exchanges
4. More granular data retrieval options
5. Continued modularization and code reuse through common infrastructure

Sources: [changelog.md:3-12](), [changelog.md:51-53]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/example.md](docs/example.md)
- [examples/fund.ipynb](examples/fund.ipynb)
- [examples/futures.ipynb](examples/futures.ipynb)
- [examples/stock.ipynb](examples/stock.ipynb)

</details>



## Purpose and Scope

This document provides comprehensive examples demonstrating how to use the `efinance` library for various financial data analysis tasks. It covers examples for all asset-specific modules (stock, fund, bond, and futures), ranging from basic data retrieval to more complex analytical scenarios. For detailed API documentation of specific modules, refer to the respective module pages: [Stock Module](#3), [Fund Module](#4), [Bond Module](#5), and [Futures Module](#6).

## Common Usage Pattern

Before diving into specific examples, let's understand the typical workflow when using `efinance`:

```mermaid
flowchart LR
    User(["User Code"]) --> |"import efinance as ef"| Library["efinance Package"]
    Library --> |"Function Call"| Module["Asset Module\n(stock/fund/bond/futures)"]
    Module --> |"HTTP Request"| API[("Eastmoney API")]
    API --> |"JSON Response"| Processing["Data Processing"]
    Processing --> |"Conversion"| DataFrame[("Pandas DataFrame")]
    DataFrame --> User
```

Sources: [README.md:1-548]()

## Stock Module Examples

### Historical Stock Data

```python
import efinance as ef

# Get historical daily K-line data for Guizhou Maotai
stock_code = '600519'
df = ef.stock.get_quote_history(stock_code)

# With date range filter
beg = '20200101'  # Start date
end = '20210101'  # End date
df = ef.stock.get_quote_history(stock_code, beg=beg, end=end)

# Get multiple stocks (returns a dictionary with stock codes as keys)
stock_codes = ['600519', '300750']
stock_data_dict = ef.stock.get_quote_history(stock_codes)
```

The result includes open/close prices, high/low prices, volume, amount, and other trading metrics.

Sources: [README.md:58-103](), [examples/stock.ipynb:62-817]()

### Intraday K-line Data

```python
# Get 5-minute K-line data
stock_code = '600519'
frequency = 5
df = ef.stock.get_quote_history(stock_code, klt=frequency)
```

Sources: [README.md:146-169](), [examples/stock.ipynb:486-493]()

### Stock Basic Information

```python
# Get basic info for a single stock
stock_code = '600519'
info = ef.stock.get_base_info(stock_code)

# Get basic info for multiple stocks
stock_codes = ['600519', '300750']
info_df = ef.stock.get_base_info(stock_codes)
```

Returns fundamental data like P/E ratio, market cap, industry, ROE, profit margin, etc.

Sources: [examples/stock.ipynb:66-202]()

### Real-time Market Data

```python
# Get real-time quotes for all A-shares
df = ef.stock.get_realtime_quotes()
```

Sources: [README.md:171-190]()

### Capital Flow Analysis

```python
# Get historical capital flows (daily)
stock_code = '300750'
df = ef.stock.get_history_bill(stock_code)

# Get intraday capital flows (minute-level)
df = ef.stock.get_today_bill(stock_code)
```

Sources: [README.md:255-295]()

### Stock Market Analytics

```python
# Get daily stock bulletin board (龙虎榜)
df = ef.stock.get_daily_billboard()

# Get with date range
start_date = '2021-08-20'
end_date = '2021-08-27'
df = ef.stock.get_daily_billboard(start_date=start_date, end_date=end_date)

# Get quarterly performance data for all companies
df = ef.stock.get_all_company_performance()
```

Sources: [README.md:192-253]()

## Fund Module Examples

### Fund Net Value History

```python
import efinance as ef

# Get historical net values for a fund
fund_code = '161725'  # 招商中证白酒指数(LOF)A
df = ef.fund.get_quote_history(fund_code)
```

Returns daily net value, accumulated net value, and daily change percentage.

Sources: [README.md:299-318](), [examples/fund.ipynb:302-303]()

### Fund Portfolio Analysis

```python
# Get fund stock holdings
fund_code = '161725'
holdings = ef.fund.get_invest_position(fund_code)
```

Returns the fund's stock holdings with percentages and change from previous period.

Sources: [README.md:320-336](), [examples/fund.ipynb:413-414]()

### Fund Real-time Estimates

```python
# Get real-time estimates for multiple funds
fund_codes = ['161725', '005827']
estimates = ef.fund.get_realtime_increase_rate(fund_codes)
```

Returns estimated current net values based on the performance of the fund's holdings.

Sources: [examples/fund.ipynb:413-414]()

### Fund Basic Information

```python
# Get basic info for multiple funds
fund_codes = ['161725', '005827']
info = ef.fund.get_base_info(fund_codes)
```

Returns fund information including name, inception date, latest NAV, fund company, etc.

Sources: [README.md:338-347](), [examples/fund.ipynb:154-155]()

## Bond Module Examples

### Bond Market Overview

```python
import efinance as ef

# Get real-time quotes for all convertible bonds
bonds = ef.bond.get_realtime_quotes()
```

Returns current trading data for all convertible bonds.

Sources: [README.md:352-368]()

### Bond Details

```python
# Get detailed information for all bonds
bond_info = ef.bond.get_all_base_info()
```

Returns comprehensive data about bonds including ratings, issue dates, maturity dates, etc.

Sources: [README.md:370-389]()

### Historical Bond Prices

```python
# Get historical data for a specific bond
bond_code = '123111'  # 东财转3
df = ef.bond.get_quote_history(bond_code)
```

Returns historical price data for the specified bond.

Sources: [README.md:391-415]()

## Futures Module Examples

### Futures Market Information

```python
import efinance as ef

# Get basic information for all futures
futures_info = ef.futures.get_futures_base_info()
```

Returns information about available futures contracts.

Sources: [README.md:419-436]()

### Historical Futures Prices

```python
# Get all futures quote IDs
quote_ids = ef.futures.get_realtime_quotes()['行情ID']

# Get historical data for a specific future
quote_id = '115.ZCM'  # Thermal coal futures
df = ef.futures.get_quote_history(quote_id)

# For multiple futures (returns a dictionary)
quote_ids = ['115.ZCM', '115.ZC109']
df_dict = ef.futures.get_quote_history(quote_ids)
```

Returns historical price data for futures contracts.

Sources: [README.md:438-488]()

## Advanced Usage Examples

### Data Integration Diagram

The following diagram illustrates how to integrate data from different modules for comprehensive analysis:

```mermaid
flowchart TD
    subgraph "Data Retrieval"
        Stock["ef.stock.get_quote_history()"] --> StockData[("Stock Price\nDataFrame")]
        Fund["ef.fund.get_quote_history()"] --> FundData[("Fund NAV\nDataFrame")]
        Holdings["ef.fund.get_invest_position()"] --> PortfolioData[("Fund Holdings\nDataFrame")]
        Market["ef.stock.get_realtime_quotes()"] --> MarketData[("Market Data\nDataFrame")]
    end
    
    subgraph "Data Processing"
        StockData --> Clean["Data Cleaning\n- Handle missing values\n- Convert dates\n- Format numbers"]
        FundData --> Clean
        PortfolioData --> Join["Data Integration\n- Merge holdings with prices\n- Calculate weighted returns\n- Compare fund vs holdings"]
        MarketData --> Filter["Filtering\n- Industry filter\n- Financial metrics\n- Performance thresholds"]
    end
    
    subgraph "Analysis"
        Clean --> Compare["Performance Comparison\n- Stock vs Fund\n- Benchmark analysis"]
        Join --> Attribution["Performance Attribution\n- Holdings contribution\n- Sector analysis"]
        Filter --> Screening["Stock Screening\n- Fundamental filters\n- Technical indicators"]
    end
```

Sources: [examples/stock.ipynb:1-817](), [examples/fund.ipynb:1-587]()

### Module Relationship and Usage Flow

This diagram shows the key functions across different modules and how they relate to typical analysis workflows:

```mermaid
graph TD
    User(["User Code"]) --> Import["import efinance as ef"]
    
    Import --> StockModule["Stock Module"]
    Import --> FundModule["Fund Module"]
    Import --> BondModule["Bond Module"]
    Import --> FuturesModule["Futures Module"]
    
    subgraph "Stock Analysis Flow"
        StockModule --> S1["get_quote_history()\nHistorical prices"]
        StockModule --> S2["get_realtime_quotes()\nCurrent market data"]
        StockModule --> S3["get_base_info()\nFundamentals"]
        S1 --> ST1["Technical Analysis\n- Moving averages\n- Volume analysis\n- Price patterns"]
        S2 --> ST2["Market Monitoring\n- Sector performance\n- Market breadth\n- Volatility"]
        S3 --> ST3["Fundamental Analysis\n- Valuation metrics\n- Financial health\n- Growth rates"]
    end
    
    subgraph "Fund Analysis Flow"
        FundModule --> F1["get_quote_history()\nHistorical NAV"]
        FundModule --> F2["get_invest_position()\nHoldings"]
        FundModule --> F3["get_industry_distribution()\nSector allocation"]
        F1 --> FT1["Performance Analysis\n- Returns\n- Volatility\n- Sharpe ratio"]
        F2 --> FT2["Holdings Analysis\n- Concentration\n- Top contributors\n- Position changes"]
        F3 --> FT3["Sector Analysis\n- Sector weights\n- Sector performance\n- Market trends"]
    end
    
    subgraph "Integrated Analysis"
        ST1 --> Combined["Comprehensive Analysis"]
        ST2 --> Combined
        ST3 --> Combined
        FT1 --> Combined
        FT2 --> Combined
        FT3 --> Combined
    end
```

Sources: [README.md:1-547]()

### Example: Comparing Stock and Fund Performance

This example shows how to compare a stock's performance with a fund that invests in it:

```python
import efinance as ef
import pandas as pd
import matplotlib.pyplot as plt

# Get stock data for Guizhou Maotai
maotai_df = ef.stock.get_quote_history('600519', beg='20200101', end='20210101')

# Get fund data for Baijiu Index Fund
baijiu_fund_df = ef.fund.get_quote_history('161725')

# Filter fund data to match stock data date range
baijiu_fund_df['日期'] = pd.to_datetime(baijiu_fund_df['日期'])
fund_filtered = baijiu_fund_df[(baijiu_fund_df['日期'] >= '2020-01-01') & 
                              (baijiu_fund_df['日期'] <= '2021-01-01')]

# Normalize data for comparison (starting value = 100)
first_stock_price = maotai_df.iloc[0]['收盘']
first_fund_nav = fund_filtered.iloc[-1]['单位净值']

maotai_df['normalized'] = maotai_df['收盘'] / first_stock_price * 100
fund_filtered['normalized'] = fund_filtered['单位净值'] / first_fund_nav * 100

# Plot comparison
plt.figure(figsize=(12, 6))
plt.plot(maotai_df['日期'], maotai_df['normalized'], label='Guizhou Maotai')
plt.plot(fund_filtered['日期'], fund_filtered['normalized'], label='Baijiu Index Fund')
plt.legend()
plt.title('Comparison: Stock vs Fund Performance (2020)')
plt.grid(True)
plt.show()
```

Sources: [examples/stock.ipynb:1-817](), [examples/fund.ipynb:1-587]()

### Example: Building a Simple Stock Screener

```python
import efinance as ef
import pandas as pd

# Get real-time market data
market_data = ef.stock.get_realtime_quotes()

# Get quarterly performance data
performance = ef.stock.get_all_company_performance()

# Merge datasets
merged = pd.merge(market_data, performance, on='股票代码', how='inner')

# Define screening criteria
criteria = (
    (merged['动态市盈率'] > 0) &  # Positive P/E
    (merged['动态市盈率'] < 30) &  # P/E below 30
    (merged['净利润同比增长'] > 20) &  # Profit growth > 20%
    (merged['换手率'] > 1) &  # Reasonable liquidity
    (merged['涨跌幅'] < 0)  # Currently down (potential opportunity)
)

# Apply filter and select columns
screened_stocks = merged[criteria][['股票代码', '股票名称', '最新价', '涨跌幅', 
                                  '动态市盈率', '净利润同比增长', '净利润']]

# Sort by profit growth
screened_stocks = screened_stocks.sort_values('净利润同比增长', ascending=False)

print(f"Found {len(screened_stocks)} stocks matching criteria")
print(screened_stocks.head(10))
```

Sources: [README.md:171-190](), [README.md:233-253]()

## Data Processing Flow

The following diagram illustrates how data is processed within the `efinance` system:

```mermaid
flowchart LR
    subgraph "User Request"
        UserCode["User Code"] --> |"API Call"| EfinanceFunc["efinance Function"]
    end
    
    subgraph "Data Acquisition"
        EfinanceFunc --> |"HTTP Request"| EastmoneyAPI[("Eastmoney API")]
        EastmoneyAPI --> |"JSON Response"| RawJSON["Raw JSON Data"]
    end
    
    subgraph "Data Processing"
        RawJSON --> ExtractData["Extract Data\n(jsonpath)"]
        ExtractData --> CleanData["Clean Data\n- Remove invalid entries\n- Format dates"]
        CleanData --> TypeConversion["Type Conversion\n(to_numeric)"]
        TypeConversion --> ColumnRename["Column Renaming"]
        ColumnRename --> FinalDF["Final DataFrame"]
    end
    
    FinalDF --> UserCode
```

Sources: [README.md:1-548]()

## Conclusion

The `efinance` library provides a comprehensive set of tools for retrieving and analyzing financial data from Chinese markets. By combining data from different modules, users can perform sophisticated analyses of stocks, funds, bonds, and futures. The examples in this document demonstrate the basic usage patterns as well as more advanced analytical techniques.

For more detailed information on each module's capabilities, refer to the specific module documentation pages.