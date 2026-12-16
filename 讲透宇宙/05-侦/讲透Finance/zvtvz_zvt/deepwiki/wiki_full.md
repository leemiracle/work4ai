# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



ZVT (Zhou Variable Trading) is a comprehensive quantitative finance framework designed for Chinese markets, with support for international markets such as US and Hong Kong stocks. It provides a unified, modular architecture for financial data acquisition, processing, analysis, and trading strategy development. This page offers a high-level understanding of the system's organization and key components.

## Purpose and Scope

ZVT aims to simplify quantitative trading by providing:

1. A unified data model for financial entities and events
2. Tools for collecting and managing financial data from multiple sources
3. A framework for building and testing trading strategies
4. Visualization and reporting capabilities for performance analysis
5. Multiple interfaces including CLI, web UI, and REST API

ZVT is built on a core philosophy of visual, unified, and extensible components that connect data to trading decisions.

Sources: [setup.py:16-20](), [README.md:11-13](), [README.md:47-50]()

## System Architecture

ZVT follows a layered architecture with several interconnected systems:

```mermaid
graph TD
    subgraph "External Data Sources"
        EastMoney["East Money"]
        JoinQuant["JoinQuant"]
        Sina["Sina"]
        Exchange["Stock Exchanges"]
        QMT["QMT Broker"]
        JQKA["JQKA"]
    end

    subgraph "Data Layer"
        DataRecorders["Data Recorders"]
        Database[("SQLite Database")]
        SchemaRegistry["Schema Registry"]
    end

    subgraph "Analysis Layer"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        Stats["Statistical Analysis"]
    end

    subgraph "Application Layer"
        Trading["Trading System"]
        Reporting["Reporting System"]
        API["REST API"]
        Visualization["Visualization"]
        Backtesting["Backtesting"]
    end

    subgraph "User Interfaces"
        CMD["Command Line Tools"]
        REST["REST API Clients"]
        EastMoneyGroups["Eastmoney Groups"]
        EmailReports["Email Reports"]
    end

    %% Data flow connections
    EastMoney & JoinQuant & Sina & Exchange & QMT & JQKA --> DataRecorders
    DataRecorders --> Database
    Database <--> SchemaRegistry
    
    Database --> Factors
    Database --> Selectors
    Database --> Stats
    
    Factors --> Trading
    Factors --> Reporting
    Selectors --> Trading
    Selectors --> Reporting
    Stats --> Reporting
    
    Trading & Reporting & Visualization & Database --> API
    Trading --> Backtesting
    
    API --> REST
    Reporting --> EmailReports
    Reporting --> EastMoneyGroups
    Trading & Backtesting & Reporting --> CMD
```

Sources: [README.md:1-446](), [README-cn.md:1-109](), [src/zvt/zvt_server.py:1-50]()

## Core Concepts

ZVT is built around three fundamental abstractions that model the financial market:

```mermaid
graph LR
    subgraph "Market Model"
        TradableEntity["TradableEntity (Stocks, ETFs, etc.)"]
        ActorEntity["ActorEntity (Investors, Funds, etc.)"]
        EntityEvent["EntityEvent (Data, Transactions, etc.)"]
    end

    TradableEntity --> EntityEvent
    ActorEntity --> EntityEvent
    EntityEvent --> TradableEntity
```

### TradableEntity

Represents anything that can be traded in a market, such as:

- Stocks (`Stock`, `Stockus`, `Stockhk`)
- ETFs (`ETF`)
- Indices (`Index`)
- Blocks/Sectors (`Block`)
- Funds (`Fund`)

Each entity is identified by a combination of `entity_type`, `exchange`, and `code`, forming a unique `entity_id` in the format `{entity_type}_{exchange}_{code}`.

### EntityEvent

Represents events that happen to tradable entities, such as:

- Price movements (Kdata)
- Financial reports (FinanceFactor, BalanceSheet, etc.)
- Corporate actions (Dividends, SPOs)

Events are tied to entities through the `entity_id` field and have a `timestamp` indicating when they occurred.

### Data Schema System

ZVT uses a schema registry to define and manage data structures:

```mermaid
flowchart TD
    subgraph "Schema Registry"
        RegisterSchema["register_schema()"]
        RegisterEntity["register_entity()"]
        ZvtContext["zvt_context.schemas"]
        SchemaMap["zvt_context.tradable_schema_map"]
    end

    subgraph "Data Access"
        QueryData["query_data()"]
        RecordData["record_data()"]
        DataAPI["Data API Functions"]
    end

    subgraph "Database"
        SQLiteDB["SQLite Files"]
        TableStructures["Table Structures"]
    end

    RegisterSchema --> ZvtContext
    RegisterEntity --> SchemaMap
    ZvtContext --> TableStructures
    SchemaMap --> TableStructures
    TableStructures --> SQLiteDB
    QueryData & RecordData --> SQLiteDB
    DataAPI --> QueryData & RecordData
```

Sources: [README.md:131-198](), [README.md:237-246](), [README-cn.md:130-204](), [docs/source/data/data_concepts.rst:1-104](), [docs/source/data/extending_data.rst:7-57]()

## Data Collection System

ZVT implements a flexible data collection system that can retrieve financial data from multiple sources:

```mermaid
flowchart TD
    subgraph "Data Recorders"
        Recorder["Recorder Base Class"]
        TimeSeriesDataRecorder["TimeSeriesDataRecorder"]
        FixedCycleDataRecorder["FixedCycleDataRecorder"]
    end

    subgraph "Specific Recorders"
        KdataRecorder["Kdata Recorders"]
        FinanceRecorder["Finance Recorders"]
        MetaRecorder["Metadata Recorders"]
    end

    subgraph "Data Providers"
        EastMoneyProvider["EastMoney"]
        JoinQuantProvider["JoinQuant"]
        SinaProvider["Sina"]
        ExchangeProvider["Exchange"]
        JQKAProvider["JQKA"]
        QMTProvider["QMT"]
    end

    subgraph "Data Storage"
        ProviderDB["Provider-specific DBs
        (em_*, joinquant_*, etc.)"]
    end

    Recorder --> TimeSeriesDataRecorder & FixedCycleDataRecorder
    TimeSeriesDataRecorder & FixedCycleDataRecorder --> KdataRecorder & FinanceRecorder & MetaRecorder
    
    KdataRecorder & FinanceRecorder & MetaRecorder --> ProviderDB
    
    EastMoneyProvider & JoinQuantProvider & SinaProvider & ExchangeProvider & JQKAProvider & QMTProvider --> KdataRecorder & FinanceRecorder & MetaRecorder
```

Data is recorded using the `record_data()` method, which handles incremental updates to avoid redundant data fetching.

Sources: [README.md:379-426](), [README-cn.md:378-426](), [docs/source/data/extending_data.rst:78-226]()

## Analysis and Trading System

ZVT provides a comprehensive framework for financial analysis and trading:

```mermaid
flowchart TD
    subgraph "Factor System"
        FactorBase["Factor Base Class"]
        TechnicalFactors["Technical Factors"]
        FundamentalFactors["Fundamental Factors"]
        MachineLearningFactors["ML Factors"]
    end

    subgraph "Stock Selection"
        Selectors["Stock Selectors"]
        TopPerformers["get_top_performance_entities()"]
        VolUp["get_vol_up_stocks()"]
        FilterByTag["get_entity_ids_by_filter()"]
    end

    subgraph "Trading System"
        Trader["Trader Base Class"]
        StockTrader["StockTrader"]
        BacktestEngine["Backtesting Engine"]
        TradingPlan["Trading Plan"]
    end

    subgraph "Data Input"
        KData["Stock*Kdata"]
        FinancialData["Finance Factors"]
        TagSystem["Stock Tags & Pools"]
    end

    KData & FinancialData & TagSystem --> FactorBase
    FactorBase --> TechnicalFactors & FundamentalFactors & MachineLearningFactors
    
    KData & FinancialData & TagSystem --> Selectors
    Selectors --> TopPerformers & VolUp & FilterByTag
    
    TechnicalFactors & FundamentalFactors & MachineLearningFactors --> Trader
    Selectors --> Trader
    
    Trader --> StockTrader
    StockTrader --> BacktestEngine & TradingPlan
```

The factor system processes raw data into meaningful signals using a two-dimensional structure, where one dimension is time and the other is entities (such as stocks). Trading strategies can then be built upon these factors.

Sources: [README.md:462-563](), [README-cn.md:461-562](), [src/zvt/factors/top_stocks.py:1-289]()

## Tag and Stock Pool System

ZVT includes a sophisticated tagging system for categorizing and filtering stocks:

```mermaid
flowchart TD
    subgraph "Tag Hierarchy"
        MainTags["Main Tags"]
        SubTags["Sub Tags"]
        HiddenTags["Hidden Tags"]
    end

    subgraph "Stock Pools"
        StockPoolDefinition["Stock Pool Definition"]
        StockPoolInfo["Stock Pool Info"]
        StockPoolStats["Stock Pool Statistics"]
    end

    subgraph "Tag Management"
        SetStockTags["set_stock_tags()"]
        BuildDefaultTags["build_default_main_tag()
        build_default_sub_tags()"]
        BuildStockPools["build_system_stock_pools()"]
    end

    subgraph "Data Sources"
        Industry["Industry Classification"]
        TopPerformance["Top Performance"]
        VolBreakout["Volume Breakout"]
    end

    Industry --> BuildDefaultTags
    TopPerformance --> BuildStockPools
    VolBreakout --> BuildStockPools
    
    BuildDefaultTags --> MainTags & SubTags & HiddenTags
    SetStockTags --> MainTags & SubTags & HiddenTags
    
    MainTags & SubTags & HiddenTags --> StockPoolDefinition
    StockPoolDefinition --> StockPoolInfo
    StockPoolInfo --> StockPoolStats
```

This system allows users to create customized stock selections based on various criteria and track their performance over time.

Sources: [src/zvt/tasks/init_tag_system.py:1-29](), [src/zvt/tasks/stock_pool_runner.py:1-132]()

## User Interfaces

ZVT provides multiple interfaces for users to interact with the system:

### Command Line Interface

The CLI provides tools for data management, strategy backtesting, and report generation:
- `zvt`: Main command line tool for data and backtesting
- `zvt_server`: Starts the REST API server
- `zvt_export`: Exports data from the system

### Web UI (Dash & Plotly)

The web UI offers interactive visualization of data, factors, and trading results:
- Factor visualization and analysis
- Trading performance evaluation
- Portfolio management

### REST API

The REST API allows programmatic access to ZVT functionality, enabling integration with external systems:
- Data access endpoints
- Factor calculation
- Trading plan management
- Tag and stock pool operations

```mermaid
flowchart TD
    subgraph "CLI Tools"
        ZVT["zvt (Main CLI)"]
        ZVTServer["zvt_server (API Server)"]
        ZVTExport["zvt_export (Data Export)"]
    end

    subgraph "Web UI"
        DashPlotly["Dash & Plotly UI"]
        NextJSUI["NextJS Frontend (zvt_ui)"]
    end

    subgraph "REST API"
        FastAPI["FastAPI Application"]
        DataRouter["data_router"]
        FactorRouter["factor_router"]
        TradingRouter["trading_router"]
        MiscRouter["misc_router"]
        WorkRouter["work_router"]
    end

    ZVT --> DashPlotly
    ZVTServer --> FastAPI
    
    FastAPI --> DataRouter & FactorRouter & TradingRouter & MiscRouter & WorkRouter
    
    DataRouter & FactorRouter & TradingRouter & MiscRouter & WorkRouter --> NextJSUI
```

Sources: [README.md:31-69](), [README.md:70-96](), [src/zvt/zvt_server.py:1-50](), [setup.py:71-77]()

## Data Storage Structure

ZVT stores data in SQLite databases organized by provider and schema:

```mermaid
flowchart TD
    subgraph "Storage Organization"
        ZvtHome["ZVT Home Directory"]
        DataPath["Data Path"]
        ProvidersDB["Provider-specific DBs"]
    end

    subgraph "Database Structure"
        MetaDB["Metadata DBs
        (em_stock_meta.db, etc.)"]
        KdataDB["Kdata DBs
        (em_stock_1d_kdata.db, etc.)"]
        FinanceDB["Finance DBs
        (em_stock_finance.db, etc.)"]
    end

    ZvtHome --> DataPath
    DataPath --> ProvidersDB
    ProvidersDB --> MetaDB & KdataDB & FinanceDB
```

Each database file follows the naming convention `{provider}_{db_name}.db`, where `provider` identifies the data source (e.g., "em" for East Money) and `db_name` identifies the type of data stored.

Sources: [README.md:615-621](), [docs/source/data/extending_data.rst:135-162]()

## Interaction With External Systems

ZVT integrates with various external systems for data acquisition and result sharing:

```mermaid
flowchart TD
    subgraph "ZVT Core"
        DataLayer["Data Layer"]
        AnalysisLayer["Analysis Layer"]
        TradingLayer["Trading Layer"]
        ReportingLayer["Reporting Layer"]
    end

    subgraph "External Data Sources"
        EastMoneyAPI["EastMoney API"]
        JoinQuantAPI["JoinQuant API"]
        QMT["QMT (Broker Data)"]
        ExchangeData["Exchange Data"]
    end

    subgraph "Result Distribution"
        EmailSystem["Email System"]
        EastMoneyGroups["EastMoney Groups"]
        WebInterface["Web Interface"]
    end

    EastMoneyAPI & JoinQuantAPI & QMT & ExchangeData --> DataLayer
    DataLayer --> AnalysisLayer
    AnalysisLayer --> TradingLayer & ReportingLayer
    ReportingLayer --> EmailSystem & EastMoneyGroups
    TradingLayer & AnalysisLayer --> WebInterface
```

This integration enables automated workflows from data collection to strategy execution and result reporting.

Sources: [README.md:622-638](), [src/zvt/tasks/stock_pool_runner.py:33-40](), [src/zvt/tasks/qmt_tick_runner.py:1-13](), [src/zvt/tasks/today_shoot_runner.py:21-52]()

## Summary

ZVT provides a complete ecosystem for quantitative finance, from data collection to trading strategy execution. Its modular design allows for extensibility in data sources, analysis methods, and trading strategies. The system's multiple interfaces cater to different user needs, from interactive exploration to automated trading.

The core principles of ZVT are:
1. **Unified data model** - Consistent representation of financial entities and events
2. **Modularity** - Independent components that can be combined flexibly
3. **Extensibility** - Easy addition of new data sources, factors, and strategies
4. **Automation** - Streamlined workflows from data to trading decisions

This overview provides a foundation for understanding the ZVT system. For more detailed information on specific components, refer to the other sections in the documentation.

Sources: [README.md:113-125](), [setup.py:16-40]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/package.yaml](.github/workflows/package.yaml)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [init_env.sh](init_env.sh)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/register.py](src/zvt/contract/register.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/domain/meta/stock_meta.py](src/zvt/domain/meta/stock_meta.py)
- [src/zvt/informer/inform_utils.py](src/zvt/informer/inform_utils.py)
- [src/zvt/recorders/exchange/exchange_stock_meta_recorder.py](src/zvt/recorders/exchange/exchange_stock_meta_recorder.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



This document provides detailed instructions for installing and configuring ZVT (Zhou Variable Trading), a comprehensive quantitative finance framework designed for Chinese markets. After completing these steps, you'll have a working ZVT installation ready for data collection, analysis, and trading strategy development.

For information about ZVT's fundamental concepts and design principles, see [Key Concepts](#1.2), and for an overview of the system's architecture, see [System Architecture](#1.3).

## System Requirements

Before installing ZVT, ensure your system meets the following requirements:

- Python 3.9, 3.10, 3.11, or 3.12 (Python 4.x is not supported)
- SQLite (included with Python)
- Sufficient disk space for financial data storage
- Internet connection for downloading market data

Sources: [setup.py:33-36](), [setup.py:41]()

## Installation Methods

ZVT can be installed using one of three methods, depending on your needs:

### Method 1: Installing from PyPI

The simplest installation method is using pip:

```bash
pip install zvt
```

This command installs the latest stable release of ZVT and all its dependencies.

Sources: [setup.py:16-71]()

### Method 2: Installing from Source

To get the latest development version or to modify the code, install from source:

```bash
git clone https://github.com/zvtvz/zvt.git
cd zvt
pip install -e .
```

This installs ZVT in development mode, allowing you to modify the source code as needed.

Sources: [setup.py:16-71]()

### Method 3: Development Environment

For a complete development environment, ZVT provides a shell script that sets up a virtual environment with all dependencies:

```bash
git clone https://github.com/zvtvz/zvt.git
cd zvt
./init_env.sh
source ./ve/bin/activate
```

This creates a virtual environment and installs all dependencies, including development tools like IPython and JupyterLab.

Sources: [init_env.sh:1-52]()

## ZVT Installation Architecture

The following diagram illustrates how ZVT's installation components are organized:

```mermaid
flowchart TD
    subgraph "Installation Methods"
        PyPI["PyPI Installation"]
        Source["Source Installation"]
        DevEnv["Development Environment"]
    end

    subgraph "Dependencies"
        DataProcessing["Data Processing Libraries"]
        DataProcessing_Detail["pandas, numpy, SQLAlchemy"]
        
        WebAPI["Web & API Libraries"]
        WebAPI_Detail["fastapi, dash, requests"]
        
        DataProviders["Data Provider Libraries"]
        DataProviders_Detail["jqdatapy, eastmoneypy"]
        
        Visualization["Visualization Libraries"]
        Visualization_Detail["plotly, dash-bootstrap-components"]
        
        Utils["Utility Libraries"]
        Utils_Detail["arrow, openpyxl, demjson3"]
    end

    subgraph "Runtime Components"
        CLI["Command Line Tools"]
        CLI_Detail["zvt, zvt_server, zvt_export"]
        
        DataDir["Data Directory"]
        DataDir_Detail["$ZVT_HOME"]
        
        DBFiles["SQLite Database Files"]
        DBFiles_Detail["provider_db_name.db"]
    end

    PyPI --> DataProcessing
    Source --> DataProcessing
    DevEnv --> DataProcessing
    
    DataProcessing --- DataProcessing_Detail
    WebAPI --- WebAPI_Detail
    DataProviders --- DataProviders_Detail
    Visualization --- Visualization_Detail
    Utils --- Utils_Detail
    CLI --- CLI_Detail
    DataDir --- DataDir_Detail
    DBFiles --- DBFiles_Detail
    
    DataProcessing --> CLI
    WebAPI --> CLI
    DataProviders --> CLI
    
    CLI --> DataDir
    DataDir --> DBFiles
```

Sources: [setup.py:43-62](), [setup.py:71-77](), [requirements.txt:1-19]()

## Dependencies

ZVT depends on several Python libraries, which are automatically installed when you install ZVT:

| Category | Libraries | Purpose |
|----------|-----------|---------|
| Data Processing | pandas 2.2.3, numpy 2.1.3, SQLAlchemy 2.0.36 | Data manipulation and storage |
| Web & API | fastapi 0.110.0, dash 2.18.2, requests 2.32.0 | Web interface and API functionality |
| Data Providers | jqdatapy 0.1.8, eastmoneypy 0.1.9 | Interfaces to financial data providers |
| Visualization | plotly 5.13.0, dash-bootstrap-components 1.3.1 | Data visualization components |
| Machine Learning | scikit-learn 1.5.2 | Statistical analysis and machine learning |
| Utilities | arrow 1.2.3, openpyxl 3.1.1, demjson3 3.0.6 | Various utility functions |

Sources: [setup.py:43-62](), [requirements.txt:1-19]()

## Configuration

After installation, you need to configure ZVT for your environment.

### Data Directory

ZVT stores data in SQLite databases in a dedicated directory. By default, this is a folder named `zvt-home` in your user's home directory.

You can customize this location by setting the `ZVT_HOME` environment variable:

```bash
# For Linux/Mac
export ZVT_HOME=/path/to/your/data/directory

# For Windows
set ZVT_HOME=C:\path\to\your\data\directory
```

Add this to your shell profile or environment configuration to make it permanent.

Sources: [src/zvt/contract/register.py:93-94]()

### Data System Architecture

The following diagram illustrates how ZVT's data system is organized:

```mermaid
flowchart TD
    subgraph "Registration System"
        RegisterEntity["register_entity()"]
        RegisterEntity_Detail["Registers TradableEntity types"]
        
        RegisterSchema["register_schema()"]
        RegisterSchema_Detail["Registers data schemas with providers"]
    end

    subgraph "Database System"
        Engines["Database Engines"]
        Engines_Detail["SQLite engines for each provider/db combination"]
        
        Tables["Database Tables"]
        Tables_Detail["Tables correspond to registered schemas"]
        
        Indices["Database Indices"]
        Indices_Detail["Automatically created for key columns"]
    end

    subgraph "Data Access API"
        RecordData["Schema.record_data()"]
        RecordData_Detail["Records data from providers to database"]
        
        QueryData["Schema.query_data()"]
        QueryData_Detail["Queries data from database"]
    end

    RegisterEntity --- RegisterEntity_Detail
    RegisterSchema --- RegisterSchema_Detail
    Engines --- Engines_Detail
    Tables --- Tables_Detail
    Indices --- Indices_Detail
    RecordData --- RecordData_Detail
    QueryData --- QueryData_Detail
    
    RegisterEntity --> RegisterSchema
    RegisterSchema --> Engines
    Engines --> Tables
    Tables --> Indices
    Tables --> QueryData
    RecordData --> Tables
```

Sources: [src/zvt/contract/register.py:19-159]()

## Command-Line Interface

ZVT installs several command-line tools:

```bash
# Start the ZVT server (for REST API)
zvt_server

# Run ZVT command-line tool
zvt

# Export ZVT plugin data
zvt_export
```

Sources: [setup.py:71-77]()

## Verifying Your Installation

To verify that ZVT is installed correctly, run the following Python code:

```python
from zvt.domain import Stock
from zvt.contract import zvt_context

# Print the registered entity types
print(zvt_context.tradable_entity_types)

# Record basic stock data (this will download data)
Stock.record_data(codes=['000001'], provider='em')

# Query and display the data
df = Stock.query_data(codes=['000001'])
print(df.head())
```

If this runs without errors and displays stock data, your installation is working correctly.

Sources: [src/zvt/domain/meta/stock_meta.py:1-63](), [src/zvt/contract/register.py:19-42]()

## Troubleshooting

### Common Issues

#### Database Errors

If you encounter database-related errors:
- Verify the `ZVT_HOME` directory exists and is writable
- Ensure you have sufficient disk space
- Check that SQLite is functioning properly

#### Data Provider Issues

If you have trouble downloading data:
- Verify your internet connection
- Check that the provider you're using is accessible and correctly configured
- Some providers may have rate limits or require authentication

#### Version Conflicts

If you encounter dependency version conflicts:
- Use a virtual environment for isolation
- Verify your Python version is supported (3.9-3.12)
- Check if there are conflicting packages in your environment

Sources: [src/zvt/contract/register.py:93-158]()

## Next Steps

Now that you have successfully installed ZVT, you can:

- Learn about [Key Concepts](#1.2) to understand ZVT's terminology and principles
- Explore the [Data System](#2) to understand how financial data is organized
- Set up [Data Recorders](#2.3) to collect various types of financial data
- Create and test [Trading Strategies](#6.1) using the collected data

Sources: [src/zvt/contract/register.py:19-159](), [src/zvt/domain/meta/stock_meta.py:1-63]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



This page explains the fundamental concepts and terminology used throughout the ZVT (Zhou Variable Trading) framework. Understanding these core concepts is essential for effective use of the system and for extending its functionality. For information about system architecture and component interactions, see [System Architecture](#1.3).

## Entity Model

ZVT is built on a conceptual model that views the market as a collection of entities and events. This model forms the foundation for data organization and system design.

```mermaid
graph TD
    subgraph "Core Entity Model"
        TE["TradableEntity"] --> Stock["Stock"]
        TE --> ETF["ETF"]
        TE --> Index["Index"]
        TE --> Block["Block (Industry/Concept)"]
        TE --> StockUS["StockUS"]
        TE --> StockHK["StockHK"]
        
        AE["ActorEntity"] --> Institution["Institution"]
        AE --> Fund["Fund/Investment"]
        AE --> Individual["Individual Investor"]
        
        EE["EntityEvent"] --> Kdata["Kdata (Price/Volume)"]
        EE --> FinanceFactor["FinanceFactor"]
        EE --> FinancialReport["Financial Reports"]
        EE --> DividendEvent["Dividend Events"]
    end
```

Sources: [src/zvt/contract/schema.py](). [README.md:25-48](), [README-cn.md:29-33]()

### TradableEntity

TradableEntity represents anything that can be traded in a market:

- **Stock**: Equity shares of companies (A-shares in China)
- **StockUS**: US market stocks (NYSE, NASDAQ)
- **StockHK**: Hong Kong market stocks
- **ETF**: Exchange-Traded Funds
- **Index**: Market indices (e.g., Shanghai Composite Index)
- **Block**: Industry or concept blocks/sectors
- **Fund**: Mutual funds

Each TradableEntity is identified by a unique `entity_id` in the format: `{entity_type}_{exchange}_{code}`. For example, "stock_sz_000001" represents Ping An Bank (code 000001) on the Shenzhen exchange.

```mermaid
graph LR
    subgraph "Entity ID Structure"
        entityType["entity_type"] --- exchange
        exchange --- code
    end
    
    subgraph "Examples"
        stockSZ["stock_sz_000001"] --- pingAn["Ping An Bank"]
        stockUS["stockus_nasdaq_AAPL"] --- apple["Apple Inc."]
        stockHK["stockhk_hk_00700"] --- tencent["Tencent Holdings"]
    end
```

Sources: [README.md:126-164](), [README-cn.md:141-214](), [docs/source/data/data_concepts.rst:16-102]()

### EntityEvent

EntityEvent represents events that happen to TradableEntity. Key event types include:

- **Kdata**: Price and volume data at different time intervals and adjustment types
- **Financial Reports**: Balance sheets, income statements, cash flow statements
- **Financial Factors**: Derived financial metrics (ROE, PE ratio, etc.)
- **Dividend Events**: Dividend announcements and payments
- **News & Announcements**: Company news and official announcements

Sources: [README.md:240-252](), [README-cn.md:254-265]()

## Data System

The data system in ZVT is responsible for collecting, storing, and retrieving financial data from various sources.

```mermaid
flowchart TD
    subgraph "Data Flow"
        DS["Data Sources (EastMoney, JoinQuant, etc.)"]
        Recorders["Data Recorders"]
        Schemas["Data Schemas"]
        DB[(SQLite Database)]
        Query["query_data()"]
        Analysis["Analysis & Trading"]
        
        DS --> Recorders
        Recorders -- "record_data()" --> Schemas
        Schemas -- "register_schema()" --> DB
        DB -- "query_data()" --> Query
        Query --> Analysis
    end
```

Sources: [README.md:117-125](), [README-cn.md:229-250](), [docs/source/data/extending_data.rst:8-56]()

### Data Schema and Registration

ZVT uses SQLAlchemy to define data schemas, which represent the structure of different types of financial data. These schemas are registered with the system to create database tables.

```python
# Example of schema registration (simplified)
register_schema(providers=["em"], db_name="stock_meta", schema_base=StockMetaBase)
```

Schema registration connects a database table to specific data providers, enabling seamless data recording and querying.

Sources: [docs/source/data/extending_data.rst:129-162]()

### Kdata Naming Convention

The K-line (candlestick) data follows a consistent naming convention:

| Schema Component | Description | Examples |
|-----------------|-------------|----------|
| Entity Schema | Tradable entity type | Stock, StockUS, Etf |
| Level | Time interval | 1d (daily), 1wk (weekly), 1mon (monthly) |
| Adjust Type | Price adjustment method | None (raw), qfq (forward adjusted), hfq (backward adjusted) |

Full schema name follows the pattern: `{entity_schema}{level}{adjust_type}Kdata`

Examples:
- `Stock1dKdata`: Daily stock data with forward adjustment
- `Stock1dHfqKdata`: Daily stock data with backward adjustment
- `Stockus1dKdata`: Daily US stock data with forward adjustment

Sources: [README.md:240-301](), [README-cn.md:255-337]()

### Data Providers and Recorders

ZVT supports multiple data providers to ensure data reliability:

| Provider | Description |
|----------|-------------|
| EastMoney (em) | Major Chinese financial data provider |
| JoinQuant (jq) | Quantitative research platform |
| Sina | Financial data from Sina Finance |
| Exchange | Direct exchange data |
| QMT | Broker data source |

For each provider, "recorders" are implemented to fetch and store data:

```python
# Recording full market data
Stock.record_data(provider="em")

# Recording specific stocks
Stock1dHfqKdata.record_data(provider="em", entity_ids=entity_ids, sleeping_time=1)
```

Supporting multiple providers enhances system reliability through data source redundancy.

Sources: [README.md:379-425](), [README-cn.md:391-426](), [src/zvt/tasks/stock_pool_runner.py:43-97]()

### Data Access and Query

ZVT provides a unified API for querying data using the `query_data()` method:

```python
# Basic query
df = Stock.query_data(provider="em", index='code')

# Advanced query with filters
df = FinanceFactor.query_data(
    filters=[FinanceFactor.roe > 0.08, FinanceFactor.report_period == 'year'],
    start_timestamp='2019-01-01',
    order=FinanceFactor.roe.desc(),
    limit=20
)
```

This method supports filtering, sorting, and aggregation for complex data access needs.

Sources: [README.md:429-456](), [README-cn.md:428-456]()

## Analysis Framework

The analysis framework provides tools for analyzing financial data and developing trading strategies.

```mermaid
flowchart TB
    RawData["Raw Data (data_df)"]
    FactorData["Transformed Data (factor_df)"]
    ResultData["Result Data (result_df)"]
    
    RawData -- "Transformer" --> FactorData
    FactorData -- "compute()" --> ResultData
    
    ResultData -- "get_targets()" --> TradingDecisions["Trading Decisions"]
```

Sources: [README.md:536-562](), [README-cn.md:537-562]()

### Factor System

The factor system is a core component for strategy development, following a two-dimensional index calculation model:

1. **data_df**: Raw data queried from the database with entity_id and timestamp as indices
2. **factor_df**: Data transformed by a Transformer (e.g., MacdTransformer)
3. **result_df**: Final calculation results used for decision making (filter_result or score_result)

Factors can be technical (price/volume-based) or fundamental (financial metric-based).

Sources: [README.md:542-608](), [README-cn.md:542-608]()

### Stock Selection

Stock selection is performed using various criteria and methods:

- **Filter-based**: Select stocks based on specific conditions (e.g., `FinanceFactor.roe > 0.08`)
- **Ranking-based**: Rank stocks by metrics and select top performers
- **Factor-based**: Select stocks based on factor signals
- **Tag-based**: Select stocks from specific categories or pools

Sources: [src/zvt/factors/top_stocks.py:55-100](), [README.md:429-456](), [README-cn.md:428-456]()

## Trading System

The trading system executes trading strategies based on signals from the analysis framework.

```mermaid
flowchart TD
    subgraph "Trading System Components"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        Strategy["Trading Strategy"]
        Backtest["Backtesting Engine"]
        Performance["Performance Visualization"]
        
        Factors --> Strategy
        Selectors --> Strategy
        Strategy --> Backtest
        Backtest --> Performance
    end
```

Sources: [README.md:462-474](), [README-cn.md:463-475]()

### Trading Strategies

Strategies define when and what to trade. ZVT supports two modes:

1. **Solo mode (freestyle)**: 
   - Custom logic for entry and exit points
   - Direct implementation of trading ideas
   - Example: Institutional following strategy

2. **Factor-based mode (formal)**:
   - Systematic approach using the factor framework
   - Standardized signal generation and execution
   - Example: MACD crossover strategy with BullFactor

A simple institutional following strategy example:

```python
class FollowIITrader(StockTrader):
    def on_time(self, timestamp):
        # Find stocks where institutions increased positions by >5%
        long_df = df[df['change_ratio'] > 0.05]
        # Find stocks where institutions decreased positions by >50%
        short_df = df[df['change_ratio'] < -0.5]
        # Execute trades
        self.trade_the_targets(
            long_selected=set(long_df['entity_id'].to_list()),
            short_selected=set(short_df['entity_id'].to_list())
        )
```

Sources: [README.md:475-532](), [README-cn.md:476-532]()

### Backtesting

Backtesting simulates trading strategies using historical data to evaluate their performance:

- Position management: Track positions and calculate portfolio value
- Transaction costs: Account for trading fees and slippage
- Performance metrics: Calculate returns, drawdowns, and other metrics

The backtesting results can be visualized through the UI.

Sources: [README.md:40-46](), [README-cn.md:56-62]()

## Tag and Stock Pool System

The tag and stock pool system helps categorize stocks and create portfolios for trading and analysis.

```mermaid
flowchart TD
    subgraph "Tag and Pool System"
        MainTags["Main Tags"]
        SubTags["Sub Tags"]
        HiddenTags["Hidden Tags"]
        
        MainTags --> Industries["Industry Classifications"]
        MainTags --> Market["Market Categories"]
        
        SubTags --> Growth["Growth Stocks"]
        SubTags --> Value["Value Stocks"]
        
        SystemPools["System Stock Pools"]
        CustomPools["Custom Stock Pools"]
        
        MainTags --> StockSelection["Stock Selection"]
        SubTags --> StockSelection
        HiddenTags --> StockSelection
        
        StockSelection --> SystemPools
        StockSelection --> CustomPools
    end
```

Sources: [src/zvt/tasks/init_tag_system.py:1-29](), [src/zvt/tasks/stock_pool_runner.py:121-125]()

### Stock Tags

Tags categorize stocks by various attributes:

- **Main Tags**: Primary categories (e.g., industry, size)
- **Sub Tags**: Secondary attributes (e.g., high growth, value)
- **Hidden Tags**: Internal classifications

Tags are used for filtering and selecting stocks for analysis and trading.

Sources: [src/zvt/tasks/init_tag_system.py:13-29]()

### Stock Pools

Stock pools are collections of stocks meeting specific criteria:

- **System Pools**: Built-in pools like "main_line", "vol_up" (volume breakout stocks)
- **Custom Pools**: User-defined collections for strategy implementation

Pools can be constructed based on various factors and then used for building trading strategies.

Sources: [src/zvt/tasks/stock_pool_runner.py:115-125](), [src/zvt/factors/top_stocks.py:237-263]()

## User Interfaces

ZVT provides multiple interfaces for user interaction:

### Dash & Plotly UI

A web-based interface for data visualization and backtesting results, launched with the `zvt` command:

```
zvt  # Launch the Dash & Plotly UI at http://127.0.0.1:8050/
```

This interface is suitable for research and backtesting but not designed for real-time market data and interactive trading.

Sources: [README.md:32-46](), [README-cn.md:46-62](), [setup.py:71-77]()

### REST API

A RESTful API for remote access to ZVT functionality, started with the `zvt_server` command:

```
zvt_server  # Start the REST API server at http://127.0.0.1:8090/
```

This interface is more suitable for handling real-time market data and user interaction, especially when combined with the dynamic tag system.

Sources: [README.md:51-96](), [README-cn.md:64-108](), [src/zvt/zvt_server.py:1-50]()

### Intent API for Data Visualization

ZVT provides a high-level Intent API for easily visualizing financial data:

```python
# Compare multiple stocks or metrics
compare(entity_ids=["stock_sz_000001", "stock_sh_601318"], 
        schema_map_columns={FinanceFactor: [FinanceFactor.roe]})

# Examine distribution of values
distribute(data_schema=FinanceFactor, columns=["roe"])

# Analyze composition of values
composite(entity_id="stock_sz_000338", 
          data_schema=CashFlowStatement,
          columns=[CashFlowStatement.net_op_cash_flows,
                   CashFlowStatement.net_investing_cash_flows])
```

Sources: [src/zvt/api/intent.py:12-151](), [tests/api/test_intent.py:1-74]()

## Machine Learning Support

ZVT includes machine learning capabilities for predictive analytics:

```python
# Example of using machine learning for price prediction
machine = MaStockMLMachine(entity_ids=["stock_sz_000001"], data_provider="em")
machine.train()
machine.predict()
machine.draw_result(entity_id="stock_sz_000001")
```

The ML system enables prediction of financial metrics and can be integrated with trading strategies.

Sources: [README.md:113-127](), [README-cn.md:113-127]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/package.yaml](.github/workflows/package.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/register.py](src/zvt/contract/register.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/domain/meta/stock_meta.py](src/zvt/domain/meta/stock_meta.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/informer/inform_utils.py](src/zvt/informer/inform_utils.py)
- [src/zvt/recorders/exchange/exchange_stock_meta_recorder.py](src/zvt/recorders/exchange/exchange_stock_meta_recorder.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



The ZVT (Zhou Variable Trading) system architecture document provides a high-level overview of the framework's components and their interactions. This document explains the core architectural elements of ZVT, a unified and modular quantitative finance framework designed for Chinese markets with support for US and Hong Kong markets.

For information about installation and setup, see [Installation and Setup](#1.1). For key concepts and terminology, see [Key Concepts](#1.2).

## Core System Components

ZVT follows a layered architecture with clear separation of concerns. The system is organized into four main layers:

```mermaid
graph TD
    subgraph "External Data Sources"
        EastMoney["East Money"]
        JoinQuant["JoinQuant"]
        Sina["Sina"]
        Exchange["Stock Exchanges"]
        QMT["QMT Broker"]
        JQKA["JQKA"]
    end

    subgraph "Data Layer"
        DataRecorders["Data Recorders"]
        Database[("SQLite Database")]
        SchemaRegistry["Schema Registry"]
    end

    subgraph "Analysis Layer"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        Stats["Statistical Analysis"]
    end

    subgraph "Application Layer"
        Trading["Trading System"]
        Reporting["Reporting System"]
        API["REST API"]
        Visualization["Visualization"]
        Backtesting["Backtesting"]
    end

    subgraph "User Interfaces"
        CMD["Command Line Tools"]
        REST["REST API Clients"]
        EastMoneyGroups["Eastmoney Groups"]
        EmailReports["Email Reports"]
    end

    %% Data flow connections
    EastMoney & JoinQuant & Sina & Exchange & QMT & JQKA --> DataRecorders
    DataRecorders --> Database
    Database <--> SchemaRegistry
    
    Database --> Factors
    Database --> Selectors
    Database --> Stats
    
    Factors --> Trading
    Factors --> Reporting
    Selectors --> Trading
    Selectors --> Reporting
    Stats --> Reporting
    
    Trading & Reporting & Visualization & Database --> API
    Trading --> Backtesting
    
    API --> REST
    Reporting --> EmailReports
    Reporting --> EastMoneyGroups
    Trading & Backtesting & Reporting --> CMD
```

Sources: [README.md:95-119](README.md:95-119), [setup.py:16-69](setup.py:16-69), [requirements.txt:1-19](requirements.txt:1-19)

The architecture consists of:

1. **Data Layer**: Responsible for collecting, storing, and providing access to financial data
2. **Analysis Layer**: Handles data processing, factor calculation, and stock selection
3. **Application Layer**: Implements trading strategies, backtesting, reporting, and visualization
4. **User Interfaces**: Provides different ways to interact with the system

## Data System Architecture

The Data System is the foundation of ZVT, responsible for collecting, processing, and storing financial data from various sources.

```mermaid
flowchart TD
    subgraph "Data Sources"
        EM["East Money"]
        JQ["JoinQuant"]
        QMT["QMT"]
        Exchange["Stock Exchanges"]
        JQKA["JQKA"]
    end

    subgraph "Recorder System"
        KdataRecorder["Kdata Recorder"]
        MetaRecorder["Metadata Recorder"]
        FinanceRecorder["Finance Recorder"]
        NewsRecorder["News Recorder"]
        EmotionRecorder["Emotion Recorder"]
    end

    subgraph "Data Registry"
        registerSchema["register_schema()"]
        registerEntity["register_entity()"]
        schemas["zvt_context.schemas"]
    end

    subgraph "Data Storage"
        stockDB[("Stock DB")]
        kdataDB[("Kdata DB")]
        financeDB[("Finance DB")]
        newsDB[("News DB")]
        emotionDB[("Emotion DB")]
    end

    subgraph "Data Access API"
        get_entities["get_entities()"]
        query_data["query_data()"]
        record_data["record_data()"]
    end

    %% Connect the components
    EM & JQ & QMT & Exchange & JQKA --> Recorder System
    
    registerSchema --> schemas
    registerEntity --> schemas
    
    KdataRecorder --> kdataDB
    MetaRecorder --> stockDB
    FinanceRecorder --> financeDB
    NewsRecorder --> newsDB
    EmotionRecorder --> emotionDB
    
    schemas -.-> stockDB & kdataDB & financeDB & newsDB & emotionDB
    
    stockDB & kdataDB & financeDB & newsDB & emotionDB --> get_entities & query_data
    record_data --> KdataRecorder & MetaRecorder & FinanceRecorder & NewsRecorder & EmotionRecorder
```

Sources: [src/zvt/contract/register.py:19-43](src/zvt/contract/register.py:19-43), [src/zvt/contract/register.py:45-159](src/zvt/contract/register.py:45-159), [src/zvt/domain/meta/stock_meta.py:1-63](src/zvt/domain/meta/stock_meta.py:1-63), [src/zvt/recorders/exchange/exchange_stock_meta_recorder.py:1-99](src/zvt/recorders/exchange/exchange_stock_meta_recorder.py:1-99)

### Schema Registry System

The Schema Registry is a core component that defines the data structure and relationships. ZVT uses SQLAlchemy ORM to define schemas and SQLite for storage.

```mermaid
graph TD
    subgraph "Schema Registration"
        register_entity["register_entity()"]
        register_schema["register_schema()"]
    end

    subgraph "Core Schema Types"
        TradableEntity["TradableEntity"]
        ActorEntity["ActorEntity"]
        EntityEvent["EntityEvent"]
        Mixin["Mixin"]
    end

    subgraph "Entity Types"
        Stock["Stock"]
        Stockus["Stockus"]
        Stockhk["Stockhk"]
        ETF["ETF"]
        Index["Index"]
        Block["Block"]
        Fund["Fund"]
    end

    subgraph "Event Types"
        Kdata["Kdata"]
        FinanceFactor["FinanceFactor"]
        BalanceSheet["BalanceSheet"]
        IncomeStatement["IncomeStatement"]
        CashFlowStatement["CashFlowStatement"]
        DividendFinancing["DividendFinancing"]
    end

    register_entity --> TradableEntity
    register_schema --> EntityEvent
    register_schema --> Mixin

    TradableEntity --> Stock & Stockus & Stockhk & ETF & Index & Block & Fund
    EntityEvent --> Kdata & FinanceFactor & BalanceSheet & IncomeStatement & CashFlowStatement & DividendFinancing
```

Sources: [src/zvt/contract/zvt_info.py:1-48](src/zvt/contract/zvt_info.py:1-48), [src/zvt/contract/register.py:19-43](src/zvt/contract/register.py:19-43), [src/zvt/contract/register.py:45-159](src/zvt/contract/register.py:45-159)

### Data Recorder System

The Data Recorder System is responsible for fetching data from various sources and storing it in the database.

Table: Data Provider and Recorders

| Provider | Description | Recorder Examples |
|----------|-------------|-------------------|
| East Money | Chinese financial data provider | `EMStockRecorder`, `EMFinanceRecorder` |
| JoinQuant | Chinese financial data service | `JqChinaStockRecorder`, `JqChinaKdataRecorder` |
| Sina | Chinese financial news and data | `SinaBlockRecorder`, `SinaIndexRecorder` |
| Exchange | Direct exchange data | `ExchangeStockMetaRecorder` |
| QMT | Quantitative trading platform | `QMTTickRecorder` |
| JQKA | Financial data provider | `JQKAStockRecorder` |

Sources: [src/zvt/tasks/qmt_tick_runner.py:1-14](src/zvt/tasks/qmt_tick_runner.py:1-14), [src/zvt/tasks/stock_pool_runner.py:1-133](src/zvt/tasks/stock_pool_runner.py:1-133)

## Analysis System Architecture

The Analysis System is responsible for processing and analyzing financial data to identify trading opportunities.

```mermaid
flowchart LR
    subgraph "Data Access"
        get_entities["get_entities()"]
        query_data["query_data()"]
        DataAPI["Data API"]
    end

    subgraph "Factor System"
        TechnicalFactors["Technical Factors"]
        FundamentalFactors["Fundamental Factors"]
        CustomFactors["Custom Factors"]
        TransformerSystem["Data Transformers"]
    end

    subgraph "Selection System"
        get_top_performance["get_top_performance_entities()"]
        get_vol_up["get_vol_up_stocks()"]
        get_limit_up["get_limit_up_stocks()"]
        get_entity_list_by_cap["get_entity_list_by_cap()"]
    end

    subgraph "Reporting System"
        report_targets["report_targets()"]
        report_top_entities["report_top_entities()"]
        inform["inform()"]
    end

    subgraph "Distribution"
        EmailInformer["Email Notifications"]
        EastMoneyGroups["Eastmoney Groups"]
    end

    %% Connect the components
    DataAPI --> get_entities & query_data
    
    get_entities & query_data --> Factor System
    Factor System --> Selection System
    
    Selection System --> Reporting System
    
    report_targets & report_top_entities --> inform
    inform --> EmailInformer & EastMoneyGroups
```

Sources: [src/zvt/informer/inform_utils.py:1-77](src/zvt/informer/inform_utils.py:1-77), [src/zvt/factors/top_stocks.py:1-290](src/zvt/factors/top_stocks.py:1-290)

### Factor Calculation System

Factors are calculated metrics that can be used for analysis and decision-making. ZVT implements a two-dimensional index multi-entity calculation model.

```mermaid
graph TD
    subgraph "Raw Data"
        data_df["data_df (Raw Data)"]
    end

    subgraph "Transformer"
        MacdTransformer["MacdTransformer"]
        VolUpTransformer["VolUpTransformer"]
        MaTransformer["MaTransformer"]
    end

    subgraph "Factor Processing"
        factor_df["factor_df (Transformed Data)"]
        result_df["result_df (Filtering Results)"]
    end

    subgraph "Target Selection"
        filter_result["filter_result (True/False)"]
        score_result["score_result (0-1)"]
        get_targets["get_targets()"]
    end

    data_df --> Transformer
    Transformer --> factor_df
    factor_df --> result_df
    result_df --> filter_result & score_result
    filter_result & score_result --> get_targets
```

Sources: [README.md:524-572](README.md:524-572), [src/zvt/api/intent.py:1-207](src/zvt/api/intent.py:1-207), [tests/api/test_intent.py:1-75](tests/api/test_intent.py:1-75)

## Tagging and Stock Pool System

The Tagging and Stock Pool System provides a way to categorize and group stocks based on various criteria.

```mermaid
graph TD
    subgraph "Tag System"
        MainTags["Main Tags"]
        SubTags["Sub Tags"]
        HiddenTags["Hidden Tags"]
        IndustryInfo["Industry Info"]
    end

    subgraph "Stock Pool System"
        StockPools["Stock Pools"]
        build_stock_pool["build_stock_pool()"]
        build_stock_pool_info["build_stock_pool_info()"]
    end

    subgraph "Tag Management"
        set_stock_tags["set_stock_tags()"]
        build_stock_tags["build_stock_tags()"]
        batch_set_stock_tags["batch_set_stock_tags()"]
        build_default_main_tag["build_default_main_tag()"]
        build_default_sub_tags["build_default_sub_tags()"]
    end

    subgraph "REST API"
        tag_routes["Tag Routes"]
        pool_routes["Stock Pool Routes"]
        stats_routes["Tag Stats Routes"]
    end

    subgraph "Usage"
        stock_selection["Stock Selection"]
        reporting["Reporting"]
        visualization["Visualization"]
    end

    %% Connect the components
    MainTags & SubTags & HiddenTags <--> Tag Management
    IndustryInfo --> build_default_main_tag
    
    Tag Management --> StockPools
    build_stock_pool & build_stock_pool_info --> StockPools
    
    Tag Management & StockPools --> tag_routes & pool_routes & stats_routes
    
    StockPools --> stock_selection & reporting & visualization
    MainTags & SubTags & HiddenTags --> stock_selection & reporting & visualization
```

Sources: [src/zvt/tasks/init_tag_system.py:1-30](src/zvt/tasks/init_tag_system.py:1-30), [src/zvt/tasks/stock_pool_runner.py:1-133](src/zvt/tasks/stock_pool_runner.py:1-133), [src/zvt/tasks/today_shoot_runner.py:1-63](src/zvt/tasks/today_shoot_runner.py:1-63)

## Trading and Strategy System

The Trading and Strategy System implements the logic for making trading decisions based on the analyzed data.

```mermaid
flowchart TD
    subgraph "Data Access"
        Kdata["Kdata"]
        Fundamentals["Fundamental Data"]
        StockPools["Stock Pools"]
        StockTags["Stock Tags"]
    end

    subgraph "Factor System"
        TechnicalFactors["Technical Factors"]
        FundamentalFactors["Fundamental Factors"]
        BullFactor["BullFactor"]
        MacdTransformer["MacdTransformer"]
    end

    subgraph "Strategy Components"
        TargetSelector["Target Selector"]
        get_open_long_targets["get_open_long_targets()"]
        StockTrader["StockTrader"]
        FollowIITrader["FollowIITrader"]
    end

    subgraph "Trading System"
        BacktestEngine["Backtesting Engine"]
        TradingPlan["Trading Plan"]
        build_trading_plan["build_trading_plan()"]
        query_trading_plan["query_trading_plan()"]
    end

    subgraph "Interfaces"
        DashPlotlyUI["Dash & Plotly UI"]
        RESTApi["REST API"]
        zvt_command["zvt Command"]
        zvt_server_command["zvt_server Command"]
    end

    %% Connect the components
    Kdata & Fundamentals & StockPools & StockTags --> Factor System
    Factor System --> Strategy Components
    Strategy Components --> Trading System
    
    Trading System --> DashPlotlyUI & RESTApi
    DashPlotlyUI --> zvt_command
    RESTApi --> zvt_server_command
```

Sources: [README.md:478-513](README.md:478-513), [src/zvt/zvt_server.py:1-51](src/zvt/zvt_server.py:1-51)

## API and Interface Architecture

ZVT provides multiple interfaces for users to interact with the system:

```mermaid
graph TD
    subgraph "Core API"
        ApiModules["API Modules"]
        intent["intent.py"]
        kdata["kdata.py"]
        selector["selector.py"]
        stats["stats.py"]
    end

    subgraph "REST API"
        zvt_server["zvt_server.py"]
        data_router["data_router"]
        factor_router["factor_router"]
        work_router["work_router"]
        trading_router["trading_router"]
        misc_router["misc_router"]
    end

    subgraph "Command Line Interface"
        zvt_command["zvt"]
        zvt_server_command["zvt_server"]
        zvt_export_command["zvt_export"]
    end

    subgraph "User Interface"
        dash_ui["Dash & Plotly UI"]
        frontend["React Frontend"]
    end

    ApiModules --> intent & kdata & selector & stats
    
    zvt_server --> data_router & factor_router & work_router & trading_router & misc_router
    
    zvt_command --> dash_ui
    zvt_server_command --> REST API
    
    REST API --> frontend
```

Sources: [src/zvt/zvt_server.py:1-51](src/zvt/zvt_server.py:1-51), [src/zvt/api/__init__.py:1-6](src/zvt/api/__init__.py:1-6), [src/zvt/api/intent.py:1-207](src/zvt/api/intent.py:1-207), [setup.py:71-77](setup.py:71-77)

### REST API

The REST API is implemented using FastAPI and provides access to most of ZVT's functionality:

Table: Main API Endpoints

| Router | Description | Example Endpoints |
|--------|-------------|-------------------|
| data_router | Access to data entities and events | `/api/entities`, `/api/kdata` |
| factor_router | Factor calculation and analysis | `/api/factors`, `/api/selectors` |
| work_router | Task and job management | `/api/jobs`, `/api/tasks` |
| trading_router | Trading operations | `/api/trading-plans`, `/api/positions` |
| misc_router | Miscellaneous operations | `/api/tags`, `/api/stock-pools` |

Sources: [src/zvt/zvt_server.py:1-51](src/zvt/zvt_server.py:1-51), [README.md:77-83](README.md:77-83)

### Visualization Interfaces

ZVT offers two main visualization interfaces:

1. **Dash & Plotly UI**: A web-based interface for backtesting and research
   - Available by running the `zvt` command
   - Accessible at http://127.0.0.1:8050/
   - Good for analyzing data, factors, and backtesting results

2. **Frontend UI**: A more flexible React-based interface
   - Connects to the REST API server (zvt_server)
   - Accessible at http://127.0.0.1:3000/trade
   - Better for real-time market data and user interaction

Sources: [README.md:30-97](README.md:30-97)

## Key Dependencies and Technology Stack

ZVT relies on several key technologies and libraries:

Table: Core Dependencies

| Category | Libraries | Purpose |
|----------|-----------|---------|
| Data Processing | Pandas, NumPy | Data manipulation and analysis |
| Database | SQLAlchemy | ORM for database operations |
| Visualization | Plotly, Dash | Data visualization and UI |
| API | FastAPI | REST API implementation |
| Machine Learning | Scikit-learn | Machine learning capabilities |
| Scheduling | APScheduler | Task scheduling |
| Data Validation | Pydantic | Data validation and settings |
| External Data | EastmoneyPy, JQDataPy | Integration with data providers |

Sources: [requirements.txt:1-19](requirements.txt:1-19), [setup.py:43-63](setup.py:43-63)

## System State Management

ZVT includes mechanisms for managing system state, allowing components to persist their state between runs:

```mermaid
graph TD
    subgraph "State Storage"
        RecorderState["RecorderState"]
        TaggerState["TaggerState"]
        FactorState["FactorState"]
    end

    subgraph "Components"
        Recorders["Data Recorders"]
        Taggers["Stock Taggers"]
        Factors["Factor Calculators"]
    end

    subgraph "State Management"
        StateMixin["StateMixin"]
        zvt_info_db["zvt_info.db"]
    end

    StateMixin --> RecorderState & TaggerState & FactorState
    RecorderState --> Recorders
    TaggerState --> Taggers
    FactorState --> Factors
    
    RecorderState & TaggerState & FactorState --> zvt_info_db
```

Sources: [src/zvt/contract/zvt_info.py:1-48](src/zvt/contract/zvt_info.py:1-48)

## Conclusion

ZVT provides a comprehensive framework for quantitative finance, with a focus on data collection, analysis, and trading strategy development. The modular architecture allows for flexibility and extensibility, while the various interfaces cater to different use cases.

Key architectural strengths include:
1. Clear separation of concerns between data, analysis, and application layers
2. Modular design that allows components to be replaced or extended
3. Multiple interfaces for different use cases
4. Support for multiple data sources for redundancy
5. Comprehensive tagging and stock pool management

This architecture enables users to perform the full lifecycle of quantitative trading, from data collection to strategy development, backtesting, and potentially live trading, with a focus on Chinese markets but also supporting international markets.

---

# Page: Data System

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/package.yaml](.github/workflows/package.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/register.py](src/zvt/contract/register.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/domain/meta/stock_meta.py](src/zvt/domain/meta/stock_meta.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/informer/inform_utils.py](src/zvt/informer/inform_utils.py)
- [src/zvt/recorders/exchange/exchange_stock_meta_recorder.py](src/zvt/recorders/exchange/exchange_stock_meta_recorder.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



The Data System is the foundation of ZVT (Zhou Variable Trading), providing a unified framework for financial data acquisition, storage, and access. It abstracts away the complexities of dealing with multiple data sources and formats, offering a consistent interface for working with financial data from diverse sources.

The Data System manages the entire lifecycle of financial data, from fetching from external providers to standardized storage and retrieval. It supports incremental updates, multiple data providers, and a flexible schema registration mechanism.

For information about using this data for analysis, see [Analysis System](#3).

## Architecture Overview

The Data System consists of several interconnected components that work together to provide a seamless data experience.

```mermaid
flowchart TD
    subgraph "External Data Sources"
        EM["East Money API"]
        JQ["JoinQuant API"]
        SN["Sina Financial"]
        EX["Stock Exchanges"]
        QT["QMT Broker"]
        JK["JQKA"]
    end

    subgraph "Data Layer"
        DR["Data Recorders"]
        DB["SQLite Databases"]
        SR["Schema Registry"]
    end

    subgraph "Data Access API"
        QA["query_data()"]
        RA["record_data()"]
    end

    EM & JQ & SN & EX & QT & JK --> DR
    DR --> DB
    SR -- "registers schemas" --> DB
    DB -- "provides data" --> QA
    RA -- "triggers" --> DR
```

Sources: [setup.py:43-63](), [README.md:117-238]()

## Core Concepts

### Entity Model

The Data System revolves around two primary concepts:

```mermaid
classDiagram
    class TradableEntity {
        +entity_type: str
        +exchange: str
        +code: str
        +name: str
        +list_date: date
        +end_date: date
    }
    
    class Mixin {
        +id: str
        +entity_id: str
        +timestamp: datetime
        +created_timestamp: datetime
        +updated_timestamp: datetime
    }
    
    class EntityEvent {
        +entity_id: str
        +timestamp: datetime
    }
    
    TradableEntity <|-- Stock
    TradableEntity <|-- Etf
    TradableEntity <|-- Index
    TradableEntity <|-- Stockus
    TradableEntity <|-- Stockhk
    
    Mixin <|-- EntityEvent
    Mixin <|-- TradableEntity
    
    EntityEvent <|-- Stock1dKdata
    EntityEvent <|-- FinanceFactor
    EntityEvent <|-- BalanceSheet
```

1. **TradableEntity**: Anything that can be traded in markets (stocks, ETFs, indices)
   - Uniquely identified by `entity_type`, `exchange`, and `code`
   - Example: A stock with code "000001" on the Shenzhen exchange is identified as `stock_sz_000001`

2. **EntityEvent**: Any data point or event related to a tradable entity (price data, financial data)
   - Always associated with an entity through `entity_id`
   - Always has a `timestamp` indicating when the event occurred
   - Example: Daily price data for stock "000001" on January 1, 2021 is identified as `stock_sz_000001_2021-01-01`

Sources: [src/zvt/domain/meta/stock_meta.py:12-20](), [README.md:240-253]()

### Standardized IDs

All entities and events in the system use standardized ID formats:

- **Entity ID**: `{entity_type}_{exchange}_{code}`
  
  Examples: 
  - `stock_sz_000001` (Ping An Bank, A-share)
  - `stockus_nasdaq_AAPL` (Apple Inc., US stock)
  - `stockhk_hk_00700` (Tencent Holdings, Hong Kong stock)

- **Event ID**: Typically `{entity_id}_{timestamp}`
  
  Example: `stock_sz_000001_2021-01-01` (Event for Ping An Bank on January 1, 2021)

Sources: [README.md:126-163]()

## Schema Registry System

The Schema Registry is responsible for managing all data schemas and their relationships in the system.

### Registration Mechanism

ZVT provides two key functions for registering entities and schemas:

1. `register_entity`: Registers a tradable entity type

```python
@register_entity(entity_type="stock")
class Stock(StockMetaBase, TradableEntity):
    __tablename__ = "stock"
    # Fields specific to stocks
```

2. `register_schema`: Registers a data schema for specific providers and databases

```python
register_schema(
    providers=["exchange", "joinquant", "eastmoney", "em", "qmt"], 
    db_name="stock_meta", 
    schema_base=StockMetaBase
)
```

Sources: [src/zvt/contract/register.py:19-95]()

### Context Management

The `zvt_context` object maintains the global registry of all schemas and providers:

- `zvt_context.schemas`: All registered schemas
- `zvt_context.providers`: All registered data providers
- `zvt_context.tradable_entity_types`: All registered tradable entity types
- `zvt_context.tradable_schema_map`: Maps entity types to their schemas
- `zvt_context.dbname_map_schemas`: Maps database names to their schemas
- `zvt_context.provider_map_dbnames`: Maps providers to their database names

This context is automatically populated when schemas are registered and allows for easy discovery of available data types.

```python
# Example of accessing registered tradable entity types
from zvt.contract import zvt_context
zvt_context.tradable_schema_map
# {'stock': Stock, 'etf': Etf, 'index': Index, 'stockus': Stockus, ...}
```

Sources: [README.md:215-230](), [src/zvt/contract/register.py:34-38]()

## Data Storage System

ZVT stores all data in SQLite databases, with automatic management of database files, tables, and indexes.

### Database Organization

Databases are organized by provider and data type:

```
{zvt_home}/data/
├── em_stock_meta.db       # Stock metadata from Eastmoney
├── em_stock_1d_kdata.db   # Daily stock data from Eastmoney
├── joinquant_finance.db   # Financial data from JoinQuant
└── ...
```

Each database file follows the naming pattern: `{provider}_{db_name}.db`

Sources: [src/zvt/contract/register.py:92-97]()

### Automatic Schema Migration

The system automatically:
- Creates tables for new schemas
- Adds indexes for commonly queried fields (`timestamp`, `entity_id`, `code`, etc.)
- Adds new columns to existing tables when schemas are updated

```python
# Indexes are created automatically for fields like:
# timestamp, entity_id, code, report_period, created_timestamp, updated_timestamp
```

Sources: [src/zvt/contract/register.py:101-158]()

## Data Providers

The system supports multiple data providers, allowing for redundancy and comprehensive coverage.

| Provider | Description |
|----------|-------------|
| `em`, `eastmoney` | Popular Chinese financial data provider |
| `joinquant` | Chinese quantitative trading platform |
| `exchange` | Direct stock exchange data |
| `sina` | Chinese financial news and data provider |
| `jqka` | Another Chinese financial data provider |
| `qmt` | Broker's trading platform |

Each schema can be associated with multiple providers, and you can query data from any provider:

```python
# Query stock data from Eastmoney
df = Stock.query_data(provider="em")

# Query the same schema from JoinQuant
df = Stock.query_data(provider="joinquant")
```

Sources: [requirements.txt:1-19](), [README.md:395-406]()

## Data Recorders

Recorders are responsible for fetching data from external sources and storing it in the database.

### Recorder Structure

Each recorder is associated with:
- A specific schema (what type of data it records)
- A specific provider (where it gets the data from)
- An implementation of data fetching logic

```python
class ExchangeStockMetaRecorder(Recorder):
    data_schema = Stock
    provider = "exchange"
    
    def run(self):
        # Implementation to fetch stock list from the exchange
        # and store it in the database
```

Sources: [src/zvt/recorders/exchange/exchange_stock_meta_recorder.py:15-95]()

### Incremental Updates

The system supports incremental updates, meaning recorders only fetch and store new data, saving bandwidth and time.

```python
# This will only fetch and store data that hasn't been recorded yet
Stock1dKdata.record_data(code='000338', provider='em')
```

Sources: [README.md:426-427]()

## Data Types

The Data System supports various types of financial data:

### Market Data

Market data (price quotes) follows a standardized naming convention:

```
{entity_schema}{level}{adjust_type}Kdata
```

Where:
- `entity_schema`: The type of entity (Stock, Index, Etf)
- `level`: The time interval (1d for daily, 1wk for weekly)
- `adjust_type`: The price adjustment type (empty for pre-adjustment, Hfq for post-adjustment)

Examples:
- `Stock1dKdata`: Daily stock data with pre-adjustment
- `Stock1dHfqKdata`: Daily stock data with post-adjustment
- `Index1wkKdata`: Weekly index data

Sources: [README.md:240-301]()

### Financial Data

Financial data includes:

- `FinanceFactor`: Financial ratios and indicators (ROE, profit margin, etc.)
- `BalanceSheet`: Balance sheet data (assets, liabilities, equity)
- `IncomeStatement`: Income statement data (revenue, expenses, profit)
- `CashFlowStatement`: Cash flow statement data (operating, investing, financing cash flows)

Sources: [README.md:325-370]()

### Other Data Types

The system also supports:
- `DividendFinancing`: Dividend and financing events
- `StockActorSummary`: Institutional investor holdings
- `Block`: Stock sectors and industry classifications
- Various other event types

Sources: [README.md:371-377]()

## Data Access API

ZVT provides a unified API for recording and querying data.

### Recording Data

To record data, use the `record_data` method on the schema class:

```python
# Record all A-share stocks
Stock.record_data(provider="em")

# Record data for a specific stock
Stock1dHfqKdata.record_data(code='000338', provider='em')

# Record data for multiple stocks
entity_ids = ["stock_sz_000001", "stock_sz_000338", "stock_sh_601318"]
Stock1dHfqKdata.record_data(provider="em", entity_ids=entity_ids)
```

Sources: [README.md:116-123](), [README.md:378-392]()

### Querying Data

To query data, use the `query_data` method on the schema class:

```python
# Query all stocks
df = Stock.query_data(provider="em", index='code')

# Query specific stock data
df = Stock1dHfqKdata.query_data(code='000338', provider='em')

# Query with filters
df = FinanceFactor.query_data(
    filters=[
        FinanceFactor.roe > 0.08,
        FinanceFactor.report_period == 'year',
        FinanceFactor.op_income_growth_yoy > 0.08
    ],
    start_timestamp='2019-01-01',
    order=FinanceFactor.roe.desc(),
    limit=20,
    columns=["code"] + FinanceFactor.important_cols(),
    index='code'
)
```

Sources: [README.md:432-447]()

## Data Flow

The following diagram illustrates the data flow through the system:

```mermaid
sequenceDiagram
    participant User
    participant Schema
    participant Recorder
    participant Provider
    participant Database
    
    User->>Schema: record_data(provider, codes)
    Schema->>Schema: Find recorder for provider
    Schema->>Recorder: Trigger recording
    Recorder->>Provider: Fetch data
    Provider-->>Recorder: Return data
    Recorder->>Database: Store data
    Database-->>Schema: Confirm storage
    Schema-->>User: Done
    
    User->>Schema: query_data(filters, columns)
    Schema->>Database: Query with filters
    Database-->>Schema: Return raw data
    Schema-->>User: Return DataFrame
```

Sources: [src/zvt/tasks/stock_pool_runner.py:43-97](), [README.md:378-392](), [README.md:432-447]()

## Extending the Data System

### Adding a New Data Schema

To add a new data schema:

1. Define a new SQLAlchemy model class that inherits from `Mixin`
2. Register the schema using `register_schema`

Example:

```python
from sqlalchemy import Column, String
from sqlalchemy.orm import declarative_base
from zvt.contract import Mixin
from zvt.contract.register import register_schema

NewsBase = declarative_base()

class StockNews(NewsBase, Mixin):
    __tablename__ = "stock_news"
    news_title = Column(String)

register_schema(
    providers=["em"], 
    db_name="stock_news", 
    schema_base=NewsBase, 
    entity_type="stock"
)
```

Sources: [docs/source/data/extending_data.rst:122-162]()

### Adding a New Data Recorder

To add a new data recorder:

1. Create a new recorder class that implements the `Recorder` interface
2. Implement the data fetching and processing logic

Example:

```python
from zvt.contract.recorder import FixedCycleDataRecorder
from zvt.domain import Stock

class EMStockNewsRecorder(FixedCycleDataRecorder):
    entity_schema = Stock
    data_schema = StockNews
    provider = "em"
    
    def record(self, entity, start, end, size, timestamps):
        # Implementation to fetch and store news data
        pass
```

Sources: [docs/source/data/extending_data.rst:168-202]()

### Adding a New TradableEntity

To add a new tradable entity type:

1. Define a new entity class that inherits from `TradableEntity`
2. Register it using `register_entity`

Example:

```python
@register_entity(entity_type="country")
class Country(CountryMetaBase, TradableEntity):
    __tablename__ = "country"
    region = Column(String(length=128))
    capital_city = Column(String(length=128))
    # ...

register_schema(providers=["wb"], db_name="country_meta", schema_base=CountryMetaBase)
```

Sources: [docs/source/data/extending_data.rst:244-279]()

## Summary

The Data System in ZVT provides a robust foundation for financial data management with the following key features:

- Unified interfaces for recording and querying data
- Support for multiple data providers and data types
- Standardized entity and event identification
- Incremental updates to minimize network usage
- Automatic schema migration and index creation
- Extensible architecture for adding new data types and sources

This modular, well-organized system enables efficient data management for quantitative financial analysis and trading strategies, forming the backbone of the entire ZVT framework.

Sources: [README.md:112-115](), [requirements.txt:1-19](), [src/zvt/contract/register.py:19-95]()

---

# Page: Data Schema and Registration

# Data Schema and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/package.yaml](.github/workflows/package.yaml)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/register.py](src/zvt/contract/register.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/domain/meta/stock_meta.py](src/zvt/domain/meta/stock_meta.py)
- [src/zvt/informer/inform_utils.py](src/zvt/informer/inform_utils.py)
- [src/zvt/recorders/exchange/exchange_stock_meta_recorder.py](src/zvt/recorders/exchange/exchange_stock_meta_recorder.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



## Purpose and Overview

The Data Schema and Registration system is the foundation of ZVT's data infrastructure. It defines how financial data is structured, stored, and accessed throughout the framework. This page explains how data schemas are defined and registered with the ZVT system, enabling them to be used for data collection, analysis, and trading strategies.

For information on how to use these schemas to record and query data, see [Data API](#2.4).

The schema and registration system in ZVT enables:
- Consistent data structure across different financial instruments
- Unified access patterns regardless of data source
- Automatic database management and schema migration
- Easy extensibility for new data types and providers

## Data Schema Architecture

Title: Data Schema Architecture
```mermaid
flowchart TD
    subgraph "Schema Definition"
        DeclarativeBase["SQLAlchemy DeclarativeBase"]
        TradableEntity["TradableEntity Base Class"]
        Mixin["Mixin Base Class"]
        CustomSchema["Custom Schema Classes"]
    end
    
    subgraph "Registration Functions"
        RegisterEntity["register_entity()"]
        RegisterSchema["register_schema()"]
    end
    
    subgraph "ZVT Context"
        EntityTypes["tradable_entity_types"]
        EntitySchemas["tradable_entity_schemas"]
        SchemaList["schemas"]
        DbSchemaMap["dbname_map_schemas"]
        ProviderDbMap["provider_map_dbnames"]
        EntityMapSchemas["entity_map_schemas"]
    end
    
    subgraph "Database Layer"
        DBEngine["Database Engines"]
        DBTables["Database Tables"]
        DBIndexes["Database Indexes"]
    end
    
    DeclarativeBase --> CustomSchema
    TradableEntity --> CustomSchema
    Mixin --> CustomSchema
    
    CustomSchema --> RegisterEntity
    CustomSchema --> RegisterSchema
    
    RegisterEntity --> EntityTypes
    RegisterEntity --> EntitySchemas
    
    RegisterSchema --> SchemaList
    RegisterSchema --> DbSchemaMap
    RegisterSchema --> ProviderDbMap
    RegisterSchema --> EntityMapSchemas
    RegisterSchema --> DBEngine
    
    DBEngine --> DBTables
    DBEngine --> DBIndexes
```

Sources: [src/zvt/contract/register.py]()

## Schema Base Classes

ZVT provides two main base classes for schema definition:

1. **TradableEntity**: Base class for entities that can be traded (stocks, ETFs, indices, etc.)
2. **Mixin**: Base class for data events or attributes related to entities (prices, financials, news, etc.)

Title: Schema Class Hierarchy
```mermaid
classDiagram
    class DeclarativeBase {
        SQLAlchemy Base Class
    }
    
    class TradableEntity {
        +entity_id: String
        +entity_type: String
        +exchange: String
        +code: String
        +name: String
        +list_date: DateTime
        +end_date: DateTime
    }
    
    class Mixin {
        +id: String
        +entity_id: String
        +timestamp: DateTime
        +created_timestamp: DateTime
        +updated_timestamp: DateTime
    }
    
    class Stock {
        +holder_modified_date: DateTime
        +controlling_holder: String
        +controlling_holder_parent: String
        +top_ten_ratio: Float
    }
    
    class StockKdata {
        +level: String
        +open: Float
        +close: Float
        +high: Float
        +low: Float
        +volume: Float
        +turnover: Float
    }
    
    DeclarativeBase <|-- Stock
    TradableEntity <|-- Stock
    
    DeclarativeBase <|-- StockKdata
    Mixin <|-- StockKdata
```

Sources: [src/zvt/domain/meta/stock_meta.py]()

## Registration Functions

### register_entity Function

The `register_entity` decorator registers a class as a tradable entity type:

```python
@register_entity(entity_type="stock")
class Stock(StockMetaBase, TradableEntity):
    __tablename__ = "stock"
    # Fields definition...
```

This function registers the entity in the ZVT context:
- Adds the entity type to `tradable_entity_types`
- Adds the schema class to `tradable_entity_schemas`
- Maps the entity type to its schema class in `tradable_schema_map`

Sources: [src/zvt/contract/register.py:19-42]()

### register_schema Function

The `register_schema` function registers all schemas defined in a SQLAlchemy base:

```python
register_schema(
    providers=["exchange", "joinquant", "eastmoney", "em", "qmt"], 
    db_name="stock_meta", 
    schema_base=StockMetaBase,
    entity_type="stock"
)
```

This function performs several key operations:
1. Registers each schema with ZVT's context
2. Registers providers in `zvt_context.providers`
3. Maps databases to providers in `provider_map_dbnames`
4. Creates database engines and tables
5. Creates indexes for common columns (timestamp, entity_id, code)
6. Handles schema migrations (adding new columns to existing tables)

Sources: [src/zvt/contract/register.py:45-159]()

## Database Management

The schema registration system automatically manages database files, tables, and indexes.

Title: Database Organization
```mermaid
flowchart LR
    subgraph "Database Files"
        EM_StockMeta["em_stock_meta.db"]
        JQ_StockMeta["joinquant_stock_meta.db"]
        EM_StockKdata["em_stock_1d_kdata.db"]
    end
    
    subgraph "Tables"
        StockTable["stock"]
        StockDetailTable["stock_detail"]
        KdataTable["stock_1d_kdata"]
    end
    
    subgraph "Indexes"
        EntityIdIdx["entity_id_index"]
        TimestampIdx["timestamp_index"]
        CodeIdx["code_index"]
    end
    
    EM_StockMeta --> StockTable & StockDetailTable
    JQ_StockMeta --> StockTable & StockDetailTable
    EM_StockKdata --> KdataTable
    
    StockTable --> EntityIdIdx & TimestampIdx & CodeIdx
    StockDetailTable --> EntityIdIdx & CodeIdx
    KdataTable --> EntityIdIdx & TimestampIdx & CodeIdx
```

Database files follow this naming pattern:
```
{provider}_{db_name}.db
```

For example:
- `em_stock_meta.db`: Stock metadata from East Money
- `joinquant_stock_1d_kdata.db`: Daily stock price data from JoinQuant

ZVT automatically creates indexes for common query fields like:
- `timestamp`
- `entity_id`
- `code`
- `report_period`
- `updated_timestamp`

Sources: [src/zvt/contract/register.py:98-158]()

## ZVT Context Registries

ZVT maintains several context variables to track registered schemas and their relationships:

| Context Variable | Description |
|------------------|-------------|
| `schemas` | List of all registered schema classes |
| `tradable_entity_types` | List of all tradable entity types |
| `tradable_entity_schemas` | List of all tradable entity schema classes |
| `tradable_schema_map` | Maps entity types to their schema classes |
| `dbname_map_schemas` | Maps database names to their schema classes |
| `provider_map_dbnames` | Maps providers to the databases they supply |
| `entity_map_schemas` | Maps entity types to their related schema classes |

Sources: [src/zvt/contract/register.py:45-91]()

## Integration with ZVT Data Flow

The schema registration system is integrated with ZVT's overall data flow:

Title: Data Flow Architecture
```mermaid
flowchart TD
    subgraph "Data Sources"
        EM["East Money"]
        JQ["JoinQuant"]
        Exchange["Stock Exchanges"]
        OtherSources["Other Data Sources"]
    end
    
    subgraph "Registration System"
        RegisterEntity["register_entity()"]
        RegisterSchema["register_schema()"]
        SchemaRegistry["ZVT Context"]
    end
    
    subgraph "Data Storage"
        DBFiles["Database Files\n{provider}_{db_name}.db"]
        Tables["Database Tables"]
        Indexes["Table Indexes"]
    end
    
    subgraph "Data Access API"
        RecordData["record_data()"]
        QueryData["query_data()"]
        GetEntities["get_entities()"]
    end
    
    subgraph "Analysis & Trading"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        Trading["Trading System"]
        Reporting["Reporting System"]
    end
    
    EM & JQ & Exchange & OtherSources --> RecordData
    
    RegisterEntity & RegisterSchema --> SchemaRegistry
    SchemaRegistry --> DBFiles
    DBFiles --> Tables
    Tables --> Indexes
    
    RecordData --> DBFiles
    DBFiles --> QueryData & GetEntities
    QueryData & GetEntities --> Factors & Selectors & Trading & Reporting
```

Sources: [src/zvt/contract/register.py](), [docs/source/data/extending_data.rst]()

## Example: Defining and Registering a Schema

Here's a complete example of defining and registering a stock schema:

```python
from sqlalchemy import Column, String, DateTime, Float
from sqlalchemy.orm import declarative_base
from zvt.contract import TradableEntity
from zvt.contract.register import register_entity, register_schema

# Create a base for stock-related schemas
StockMetaBase = declarative_base()

# Define the stock entity schema
@register_entity(entity_type="stock")
class Stock(StockMetaBase, TradableEntity):
    __tablename__ = "stock"
    #: Last update time for shareholder information
    holder_modified_date = Column(DateTime)
    #: Controlling shareholder
    controlling_holder = Column(String)
    #: Parent of controlling shareholder
    controlling_holder_parent = Column(String)
    #: Percentage held by top ten shareholders
    top_ten_ratio = Column(Float)

# Register all schemas in StockMetaBase
register_schema(
    providers=["exchange", "joinquant", "eastmoney", "em", "qmt"], 
    db_name="stock_meta", 
    schema_base=StockMetaBase
)
```

After registration, database files are created and the schema can be used to record and query data:

```python
# Check available storages for the registered schema
Stock.get_storages()
# [Engine(sqlite:////path/to/data/em_stock_meta.db), 
#  Engine(sqlite:////path/to/data/joinquant_stock_meta.db), ...]
```

Sources: [src/zvt/domain/meta/stock_meta.py:1-61](), [docs/source/data/extending_data.rst:115-162]()

## Adding New Data Types

Adding new data types to ZVT involves three steps:

1. **Define a new schema class**
2. **Register it with `register_schema`**
3. **Create a recorder to fetch and store the data**

Here's an example of adding a news data schema for stocks:

```python
from sqlalchemy import Column, String
from sqlalchemy.orm import declarative_base
from zvt.contract import Mixin
from zvt.contract.register import register_schema

# Create a base for news-related schemas
NewsBase = declarative_base()

# Define the news schema
class StockNews(NewsBase, Mixin):
    __tablename__ = "stock_news"
    #: news title
    news_title = Column(String)

# Register the schema
register_schema(providers=["em"], db_name="stock_news", schema_base=NewsBase, entity_type="stock")
```

Then implement a recorder to fetch and store the data:

```python
import pandas as pd
from zvt.contract.api import df_to_db
from zvt.contract.recorder import FixedCycleDataRecorder
from zvt.domain import Stock

class EMStockNewsRecorder(FixedCycleDataRecorder):
    entity_schema = Stock
    data_schema = StockNews
    provider = "em"
    
    def record(self, entity, start, end, size, timestamps):
        # Fetch news data
        news_data = self.fetch_news(entity.id)
        df = pd.DataFrame.from_records(news_data)
        
        # Save to database
        df_to_db(df=df, data_schema=self.data_schema, provider=self.provider)
```

Sources: [docs/source/data/extending_data.rst:115-225]()

## Adding New Tradable Entities

You can also add entirely new tradable entity types to the system:

```python
from sqlalchemy import Column, String, Float
from sqlalchemy.orm import declarative_base
from zvt.contract.schema import TradableEntity
from zvt.contract.register import register_schema, register_entity

CountryMetaBase = declarative_base()

@register_entity(entity_type="country")
class Country(CountryMetaBase, TradableEntity):
    __tablename__ = "country"
    #: region
    region = Column(String(length=128))
    #: capital city
    capital_city = Column(String(length=128))
    #: income level
    income_level = Column(String(length=64))
    #: longitude
    longitude = Column(Float)
    #: latitude
    latitude = Column(Float)

register_schema(providers=["wb"], db_name="country_meta", schema_base=CountryMetaBase)
```

Entity IDs for new tradable entities follow this pattern:
```
{entity_type}_{exchange}_{code}
```

For example: `country_galaxy_US` for the United States.

Sources: [docs/source/data/extending_data.rst:227-290]()

## Schema Migration and Index Management

The registration system handles:

1. **Automatic schema migration**: When you add new columns to a schema, they're automatically added to the existing database tables.

2. **Index creation**: Common query fields are automatically indexed for better performance.

This snippet from `register_schema` shows how new columns are added:

```python
if added_columns:
    ddl_c = engine.dialect.ddl_compiler(engine.dialect, CreateTable(table))
    for added_column in added_columns:
        stmt = text(
            f"ALTER TABLE {table_name} ADD COLUMN {ddl_c.get_column_specification(added_column)}"
        )
        logger.info(f"{engine.url} migrations:\n {stmt}")
        con.execute(stmt)
```

And this shows how indexes are created:

```python
for col in ["timestamp", "entity_id", "code", "report_period", "created_timestamp", "updated_timestamp"]:
    if col in table.c:
        column = eval("table.c.{}".format(col))
        index_name = "{}_{}_index".format(table_name, col)
        if index_name not in index_list:
            index = sqlalchemy.schema.Index(index_name, column)
            index.create(engine)
```

Sources: [src/zvt/contract/register.py:122-158]()

## Best Practices

When defining and registering schemas, follow these best practices:

1. **Use appropriate base classes**:
   - `TradableEntity` for entities that can be traded
   - `Mixin` for data events or attributes related to entities

2. **Document your schemas**:
   - Add docstrings to classes and columns (using the `#:` prefix format)
   - Be specific about column data types and meanings

3. **Choose appropriate column types**:
   - Use the right SQLAlchemy column types for your data
   - Consider storage efficiency and query performance

4. **Register with appropriate providers**:
   - Only register with providers that can actually supply the data
   - Use consistent provider names across the system

5. **Schema design considerations**:
   - Keep schemas focused on a specific data concept
   - Use appropriate field names that match the underlying data sources
   - Include all necessary fields for analysis

Sources: [docs/source/data/extending_data.rst]()

---

# Page: Data Providers

# Data Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-tests/tag/change_main_tag.http](api-tests/tag/change_main_tag.http)
- [src/zvt/api/utils.py](src/zvt/api/utils.py)
- [src/zvt/contract/__init__.py](src/zvt/contract/__init__.py)
- [src/zvt/fill_project.py](src/zvt/fill_project.py)
- [src/zvt/recorders/__init__.py](src/zvt/recorders/__init__.py)
- [src/zvt/recorders/em/__init__.py](src/zvt/recorders/em/__init__.py)
- [src/zvt/recorders/em/em_api.py](src/zvt/recorders/em/em_api.py)
- [src/zvt/recorders/em/meta/__init__.py](src/zvt/recorders/em/meta/__init__.py)
- [src/zvt/recorders/em/meta/em_stock_meta_recorder.py](src/zvt/recorders/em/meta/em_stock_meta_recorder.py)
- [src/zvt/recorders/em/quotes/em_kdata_recorder.py](src/zvt/recorders/em/quotes/em_kdata_recorder.py)
- [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py](src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py)
- [src/zvt/recorders/jqka/jqka_api.py](src/zvt/recorders/jqka/jqka_api.py)
- [src/zvt/recorders/wb/__init__.py](src/zvt/recorders/wb/__init__.py)
- [tests/contract/test_add_provider_plugin.py](tests/contract/test_add_provider_plugin.py)
- [tests/recorders/joinquant/test_quote_recorder.py](tests/recorders/joinquant/test_quote_recorder.py)
- [tests/utils/test_utils.py](tests/utils/test_utils.py)

</details>



## Purpose and Scope

This document details the data providers supported by ZVT and how they integrate with the system. Data providers are essential components that fetch financial data from external sources and make it available for analysis and trading. For information about how data is stored and accessed, see [Data Schema and Registration](#2.1) and [Data API](#2.4).

## Overview

ZVT interfaces with multiple financial data providers to collect various types of financial information, including market quotes, fundamental data, and metadata. The system uses a plugin architecture that allows for easy integration of different data sources through a standardized interface.

```mermaid
flowchart TD
    subgraph "External Data Sources"
        EM["East Money (EM)"]
        JQ["JoinQuant"]
        JQKA["JQKA (10jqka)"]
        QMT["QMT"]
        Sina["Sina"]
        Exchange["Exchange"]
    end

    subgraph "ZVT Data Provider System"
        API["Provider APIs"]
        Recorders["Data Recorders"]
        Schema["Schema Registration"]
    end

    subgraph "Data Storage"
        DB[(SQLite Database)]
    end

    EM --> |"em_api.py"| API
    JQ --> |"jq_api.py"| API
    JQKA --> |"jqka_api.py"| API
    QMT --> |"qmt_api.py"| API
    Sina --> |"sina_api.py"| API
    Exchange --> |"exchange_api.py"| API
    
    API --> Recorders
    Recorders --> |"record_data()"| DB
    Schema --> |"register_schema()"| DB
```

Sources: [src/zvt/recorders/em/em_api.py:1-384](), [src/zvt/recorders/jqka/jqka_api.py:1-108]()

## Supported Data Providers

ZVT currently integrates with the following data providers:

| Provider | Description | Data Types | Coverage |
|----------|-------------|------------|----------|
| East Money (EM) | Major Chinese financial data provider | Stock, Index, Block, Fund, Future, Forex, US & HK Stocks | Comprehensive coverage of Chinese markets and global assets |
| JoinQuant | Quantitative trading platform | Stock, Index | A-share market data |
| JQKA (10jqka) | Financial news and data platform | Market sentiment, Limit-up/down stocks | Market emotion indicators |
| QMT | Broker data platform | Stock | Trading data |
| Sina | Financial data provider | Stock, ETF, Index | Real-time quotes |
| Exchange | Direct exchange data | Stock | Market data |

Sources: [src/zvt/fill_project.py:1-108](), [src/zvt/recorders/__init__.py:67-123]()

## Provider Integration Architecture

Each data provider in ZVT is integrated through a standardized architecture consisting of:

1. **API Module**: Handles communication with the external data source
2. **Recorders**: Fetches and persists data into the database
3. **Entity Schemas**: Defines the structure of the data

```mermaid
classDiagram
    class Recorder {
        +provider: str
        +data_schema: Type
        +entity_schema: Type
        +run()
        +record()
    }
    
    class ApiModule {
        +get_data()
        +transform_data()
    }
    
    class DataSchema {
        +register_schema()
        +create_table()
    }
    
    Recorder --> ApiModule: uses
    Recorder --> DataSchema: stores data in
    
    class EMStockRecorder {
        +provider = "em"
        +data_schema = Stock
        +run()
    }
    
    class JQStockRecorder {
        +provider = "joinquant"
        +data_schema = Stock
        +run()
    }
    
    class JQKAEmotionRecorder {
        +provider = "jqka"
        +data_schema = Emotion
        +run()
    }
    
    Recorder <|-- EMStockRecorder
    Recorder <|-- JQStockRecorder
    Recorder <|-- JQKAEmotionRecorder
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:1-211](), [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:1-214]()

## East Money (EM) Provider

East Money is one of the primary data providers in ZVT, offering comprehensive coverage of Chinese and global financial markets.

### Features and Coverage

- A-share stocks (Shanghai, Shenzhen, Beijing exchanges)
- Hong Kong stocks
- US stocks and indices
- Futures contracts
- Market blocks and sectors
- Currencies
- Financial statements
- Institutional holdings
- Trading data

### API and Implementation

The East Money API module (`em_api.py`) provides functions to retrieve various types of financial data:

```mermaid
flowchart LR
    subgraph "EM API Functions"
        get_tradable_list["get_tradable_list()"]
        get_kdata["get_kdata()"]
        get_quotes["get_quotes()"]
        get_block_stocks["get_block_stocks()"]
        get_holders["get_holders()"]
        get_ii_holder["get_ii_holder()"]
        get_news["get_news()"]
        get_hot_topic["get_hot_topic()"]
    end

    subgraph "Recorders"
        EMStockRecorder["EMStockRecorder"]
        EMStockKdataRecorder["EMStockKdataRecorder"]
        EMIndexKdataRecorder["EMIndexKdataRecorder"]
        EMBlockKdataRecorder["EMBlockKdataRecorder"]
        EMFutureKdataRecorder["EMFutureKdataRecorder"]
    end

    get_tradable_list --> EMStockRecorder
    get_kdata --> EMStockKdataRecorder
    get_kdata --> EMIndexKdataRecorder
    get_kdata --> EMBlockKdataRecorder
    get_kdata --> EMFutureKdataRecorder
```

Sources: [src/zvt/recorders/em/em_api.py:385-1004](), [src/zvt/recorders/em/quotes/em_kdata_recorder.py:30-211]()

### EM Data Recorders

East Money data is fetched and stored using specialized recorders for different data types:

| Recorder | Data Type | Entity Type |
|----------|-----------|-------------|
| EMStockRecorder | Stock metadata | Stock |
| EMStockKdataRecorder | Stock price data | Stock |
| EMStockusKdataRecorder | US stock price data | Stockus |
| EMStockhkKdataRecorder | HK stock price data | Stockhk |
| EMIndexKdataRecorder | Index data | Index |
| EMBlockKdataRecorder | Block/sector data | Block |
| EMFutureKdataRecorder | Futures data | Future |
| EMCurrencyKdataRecorder | Currency data | Currency |

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:118-188](), [src/zvt/recorders/em/meta/em_stock_meta_recorder.py:1-39]()

## JQKA (10jqka) Provider

JQKA is specialized for market sentiment data, focusing on limit-up and limit-down stocks.

### Features and Coverage

- Limit-up stock information
- Limit-down stock information
- Market emotion indicators
- Continuous limit-up statistics

### API and Implementation

The JQKA API module provides functions to fetch market sentiment data:

```mermaid
flowchart LR
    subgraph "JQKA API Functions"
        get_limit_up["get_limit_up()"]
        get_limit_down["get_limit_down()"]
        get_limit_stats["get_limit_stats()"]
        get_continuous_limit_up["get_continuous_limit_up()"]
    end

    subgraph "Recorders"
        JqkaLimitUpRecorder["JqkaLimitUpRecorder"]
        JqkaLimitDownRecorder["JqkaLimitDownRecorder"]
        JqkaEmotionRecorder["JqkaEmotionRecorder"]
    end

    get_limit_up --> JqkaLimitUpRecorder
    get_limit_down --> JqkaLimitDownRecorder
    get_limit_stats --> JqkaEmotionRecorder
    get_continuous_limit_up --> JqkaEmotionRecorder
```

Sources: [src/zvt/recorders/jqka/jqka_api.py:27-91](), [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204]()

## JoinQuant Provider

JoinQuant provides comprehensive A-share market data, including historical prices and fundamental data.

### Features and Coverage

- A-share stock prices at various intervals
- Fundamental financial data
- Index data

### Integration

JoinQuant integration is demonstrated in the test files which show how to record data at different interval levels:

- 1-minute data
- 5-minute data
- 15-minute data
- 1-hour data
- 1-day data (with and without adjustment)
- 1-week data
- 1-month data

Sources: [tests/recorders/joinquant/test_quote_recorder.py:1-74](), [src/zvt/fill_project.py:13-22]()

## Data Provider Configuration

The system is configured to use specific providers for different types of data. This configuration is established during schema generation:

```mermaid
flowchart TD
    subgraph "Provider Configuration"
        gen_kdata_schema["gen_kdata_schema()"]
    end

    subgraph "Schema Generation"
        StockKdataSchema["Stock KData Schema"]
        IndexKdataSchema["Index KData Schema"]
        StockhkKdataSchema["HK Stock KData Schema"]
        StockusKdataSchema["US Stock KData Schema"]
        FutureKdataSchema["Future KData Schema"]
        BlockKdataSchema["Block KData Schema"]
        CurrencyKdataSchema["Currency KData Schema"]
        EtfKdataSchema["ETF KData Schema"]
    end

    gen_kdata_schema -->|"providers=['em', 'qmt', 'joinquant']"| StockKdataSchema
    gen_kdata_schema -->|"providers=['em', 'sina']"| IndexKdataSchema
    gen_kdata_schema -->|"providers=['em']"| StockhkKdataSchema
    gen_kdata_schema -->|"providers=['em']"| StockusKdataSchema
    gen_kdata_schema -->|"providers=['em']"| FutureKdataSchema
    gen_kdata_schema -->|"providers=['em']"| BlockKdataSchema
    gen_kdata_schema -->|"providers=['em']"| CurrencyKdataSchema
    gen_kdata_schema -->|"providers=['sina']"| EtfKdataSchema
```

Sources: [src/zvt/fill_project.py:7-86]()

## Provider Selection in Records

When recording data, you can specify which provider to use:

```python
# Record stock data from East Money
Stock.record_data(provider="em")

# Record stock K-data from JoinQuant
Stock.record_kdata(provider="joinquant", level=IntervalLevel.LEVEL_1DAY)

# Record market emotion data from JQKA
Emotion.record_data(provider="jqka")
```

## Adding New Data Providers

The plugin architecture of ZVT allows for extending the system with new data providers. This involves:

1. Creating an API module to communicate with the data source
2. Implementing recorders for different data types
3. Registering the provider with the schema system

```mermaid
flowchart TD
    subgraph "New Provider Steps"
        API["1. Create API Module"]
        Recorders["2. Implement Recorders"]
        Schema["3. Register Schema"]
        Test["4. Test Integration"]
    end

    API --> Recorders
    Recorders --> Schema
    Schema --> Test
    Test --> |"Feedback"| API
```

The commented test file `test_add_tushare_provider.py` suggests that adding providers like Tushare (another financial data provider) is possible but would require implementing the necessary integration code.

Sources: [tests/contract/test_add_provider_plugin.py:1-16]()

## Cross-Provider Data Handling

In some cases, recorders from one provider might use entity data from another provider. For example, the JQKA emotion recorder uses stock entities from East Money:

```python
class JqkaEmotionRecorder(TimestampsDataRecorder):
    entity_provider = "em"  # Entities come from East Money
    entity_schema = Stock
    
    provider = "jqka"  # But data comes from JQKA
    data_schema = Emotion
```

This allows for flexibility in combining data from different sources while maintaining consistency in the entity representation.

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:151-204]()

## Provider Constants and Enumerations

ZVT uses enumerations to standardize the representation of exchanges, tradable types, intervals, and adjustment types across all providers:

| Enumeration | Purpose | Examples |
|-------------|---------|----------|
| Exchange | Defines supported exchanges | sh, sz, bj, nasdaq, nyse, hk |
| TradableType | Defines types of tradable entities | stock, index, block, future, currency |
| IntervalLevel | Defines time intervals for data | 1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mon |
| AdjustType | Defines price adjustment methods | bfq (no adjustment), qfq (forward), hfq (backward) |

Sources: [src/zvt/contract/__init__.py:5-260]()

## Summary

The data provider system in ZVT offers a flexible and extensible framework for integrating financial data from various sources. By standardizing the interface between external data providers and the internal data storage and processing systems, ZVT enables users to access a wide range of financial data through a unified API while abstracting away the complexities of dealing with different data sources.

---

# Page: Data Recorders

# Data Recorders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [api-tests/tag/change_main_tag.http](api-tests/tag/change_main_tag.http)
- [src/zvt/contract/__init__.py](src/zvt/contract/__init__.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/fill_project.py](src/zvt/fill_project.py)
- [src/zvt/recorders/__init__.py](src/zvt/recorders/__init__.py)
- [src/zvt/recorders/em/__init__.py](src/zvt/recorders/em/__init__.py)
- [src/zvt/recorders/em/em_api.py](src/zvt/recorders/em/em_api.py)
- [src/zvt/recorders/em/meta/__init__.py](src/zvt/recorders/em/meta/__init__.py)
- [src/zvt/recorders/em/quotes/em_kdata_recorder.py](src/zvt/recorders/em/quotes/em_kdata_recorder.py)
- [src/zvt/recorders/wb/__init__.py](src/zvt/recorders/wb/__init__.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/contract/test_add_provider_plugin.py](tests/contract/test_add_provider_plugin.py)
- [tests/recorders/common/test_china_stock_list_recorder.py](tests/recorders/common/test_china_stock_list_recorder.py)
- [tests/utils/test_utils.py](tests/utils/test_utils.py)

</details>



Data Recorders in ZVT are components responsible for fetching data from external providers, transforming it to ZVT's internal data models, and persisting it to a local database. These recorders form the foundation of the data pipeline, enabling the rest of the system to perform analysis, backtesting, and trading operations with up-to-date financial data.

## Recorder System Architecture

The data recorder system in ZVT follows a well-defined hierarchical structure designed for extensibility and maintainability.

### Recorder Class Hierarchy

```mermaid
classDiagram
    class FixedCycleDataRecorder {
        +entity_schema
        +data_schema
        +provider
        +__init__(force_update, sleeping_time, etc.)
        +run()
        +record(entity, start, end, size, timestamps)
        +on_finish_entity(entity)
    }
    
    class BaseEMStockKdataRecorder {
        +entity_provider: "em"
        +provider: "em"
        +record(entity, start, end, size, timestamps)
        +on_finish_entity(entity)
    }
    
    class EMStockKdataRecorder {
        +entity_schema = Stock
        +data_schema = StockKdataCommon
    }
    
    class EMIndexKdataRecorder {
        +entity_schema = Index
        +data_schema = IndexKdataCommon
    }
    
    class EMStockusKdataRecorder {
        +entity_schema = Stockus
        +data_schema = StockusKdataCommon
    }
    
    FixedCycleDataRecorder <|-- BaseEMStockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMIndexKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockusKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockhkKdataRecorder
    BaseEMStockKdataRecorder <|-- EMBlockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMFutureKdataRecorder
    BaseEMStockKdataRecorder <|-- EMCurrencyKdataRecorder
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:30-93](), [src/zvt/recorders/em/quotes/em_kdata_recorder.py:118-188]()

### Data Recording Flow

```mermaid
flowchart TD
    subgraph "External Data Sources"
        EM["Eastmoney API"]
        JQ["JoinQuant API"]
        Sina["Sina API"]
        Exchange["Stock Exchanges"]
        QMT["QMT Broker"]
        JQKA["JQKA"]
    end

    subgraph "Schema Registration"
        register_schema["register_schema()"]
        schemas["zvt_context.schemas"]
    end
    
    subgraph "Recorder System"
        record_data["Schema.record_data()"]
        provider_map["provider_map_recorder"]
        recorder_instance["Recorder instance"]
        run["recorder_instance.run()"]
        record["record() method"]
        em_api["em_api.get_kdata()"]
    end

    subgraph "Data Storage"
        df_to_db["df_to_db()"]
        DB[(SQLite Database)]
    end
    
    EM & JQ & Sina & Exchange & QMT & JQKA --> record
    register_schema --> schemas
    record_data --> provider_map
    provider_map --> recorder_instance
    recorder_instance --> run
    run --> record
    record --> em_api
    em_api --> |"pandas DataFrame"| df_to_db
    df_to_db --> DB
```

Sources: [src/zvt/recorders/em/em_api.py:313-383](), [src/zvt/recorders/em/quotes/em_kdata_recorder.py:85-92]()

## Recorder Types

ZVT provides specialized recorders for different data types and sources. The main categories are:

### Entity Metadata Recorders

These recorders fetch basic information about tradable entities:

| Entity Type | Provider | Recorder Class | Description |
|-------------|----------|----------------|-------------|
| Stock | em | EMStockRecorder | China A-share stocks metadata |
| Index | em | EMIndexRecorder | Market indices metadata |
| Block | em | EMBlockRecorder | Industry/concept blocks metadata |
| Stockus | em | EMStockusRecorder | US stocks metadata |
| Stockhk | em | EMStockhkRecorder | Hong Kong stocks metadata |
| Future | em | EMFutureRecorder | Futures contracts metadata |
| Currency | em | EMCurrencyRecorder | Currency exchange rates metadata |

### K-line Data Recorders

These recorders fetch price and volume data at various time intervals:

| Entity Type | Provider | Recorder Class | Description |
|-------------|----------|----------------|-------------|
| Stock | em | EMStockKdataRecorder | China A-share stock quotes |
| Index | em | EMIndexKdataRecorder | Market indices quotes |
| Block | em | EMBlockKdataRecorder | Industry/concept blocks quotes |
| Stockus | em | EMStockusKdataRecorder | US stock quotes |
| Stockhk | em | EMStockhkKdataRecorder | Hong Kong stock quotes |
| Future | em | EMFutureKdataRecorder | Futures contract quotes |
| Currency | em | EMCurrencyKdataRecorder | Currency exchange rate data |

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:118-188](), [src/zvt/recorders/em/meta/__init__.py:1-63]()

## Data Recording Mechanics

The `BaseEMStockKdataRecorder` class provides a unified implementation for all Eastmoney K-line data recorders. Its `record` method fetches data using `em_api.get_kdata` and persists it to the database using `df_to_db`.

```mermaid
flowchart LR
    subgraph "BaseEMStockKdataRecorder.record()"
        get_kdata["em_api.get_kdata()"]
        check["pd_is_not_null(df)"]
        save["df_to_db()"]
        log["logger.info()"]
    end

    get_kdata --> check
    check -->|"Yes"| save
    check -->|"No"| log
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:85-92](), [src/zvt/recorders/em/em_api.py:500-569]()

## Recorder Configuration

Data recorders accept various parameters to control their behavior:

| Parameter | Description |
|-----------|-------------|
| `provider` | Data provider (e.g., "em", "joinquant", "sina") |
| `force_update` | Whether to update existing records |
| `sleeping_time` | Time to sleep between API requests |
| `exchanges` | Filter entities by exchange |
| `entity_id` / `entity_ids` | Specific entities to record |
| `code` / `codes` | Specific entity codes to record |
| `start_timestamp` / `end_timestamp` | Date range for data |
| `level` | Time interval level for K-line data |
| `adjust_type` | Price adjustment type for K-line data |

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:36-57]()

## Using Recorders

### Basic Usage

The most common way to use recorders is through the `record_data` method on schema classes:

```python
from zvt.domain import Stock, Stock1dKdata, Stock1dHfqKdata

# Record stock metadata
Stock.record_data(provider="em")

# Record stock K-line data with default adjustment
Stock1dKdata.record_data(code='000338', provider='em')

# Record stock K-line data with post-adjustment
Stock1dHfqKdata.record_data(code='000338', provider='em')
```

Sources: [README.md:100-111](), [README.md:265-298]()

### Using Recorder Utilities

The `run_data_recorder` utility simplifies the process of running recorders:

```python
from zvt.utils.recorder_utils import run_data_recorder
from zvt.domain import Stock, Stock1dHfqKdata

# Record stock metadata
run_data_recorder(domain=Stock, data_provider='em', force_update=False)

# Record stock K-line data
run_data_recorder(
    domain=Stock1dHfqKdata,
    data_provider='em',
    entity_provider='em',
    day_data=True,
    sleeping_time=5
)
```

Sources: [src/zvt/tasks/stock_pool_runner.py:43-97]()

### Scheduled Recording

For production use, it's common to schedule recorders to run periodically:

```python
from apscheduler.schedulers.background import BackgroundScheduler
from zvt.utils.recorder_utils import run_data_recorder
from zvt.domain import Stock, Stock1dHfqKdata

sched = BackgroundScheduler()

def record_stock_data():
    # Record stock metadata
    run_data_recorder(domain=Stock, data_provider='em', force_update=False)
    
    # Record stock K-line data
    run_data_recorder(
        domain=Stock1dHfqKdata,
        data_provider='em',
        entity_provider='em',
        day_data=True
    )

sched.add_job(func=record_stock_data, trigger='cron', hour=16, minute=00, day_of_week='mon-fri')
sched.start()
```

For examples of scheduled data recording, see:
- [src/zvt/tasks/stock_pool_runner.py:130-132]()
- [src/zvt/tasks/qmt_tick_runner.py:11-13]()

## Supported Entity Types and Data Types

ZVT supports various entity types and corresponding data types, which are automatically generated using the `gen_kdata_schema` function:

```mermaid
flowchart TD
    subgraph "Entity Types"
        Stock["Stock (A-share)"]
        Index["Index"]
        Block["Block"]
        Stockus["Stockus (US stocks)"]
        Stockhk["Stockhk (HK stocks)"]
        Future["Future"]
        Currency["Currency"]
        ETF["ETF"]
    end

    subgraph "Interval Levels"
        LEVEL_1MIN["LEVEL_1MIN (1m)"]
        LEVEL_5MIN["LEVEL_5MIN (5m)"]
        LEVEL_15MIN["LEVEL_15MIN (15m)"]
        LEVEL_30MIN["LEVEL_30MIN (30m)"]
        LEVEL_1HOUR["LEVEL_1HOUR (1h)"]
        LEVEL_4HOUR["LEVEL_4HOUR (4h)"]
        LEVEL_1DAY["LEVEL_1DAY (1d)"]
        LEVEL_1WEEK["LEVEL_1WEEK (1wk)"]
        LEVEL_1MON["LEVEL_1MON (1mon)"]
    end

    subgraph "Adjustment Types"
        bfq["bfq (不复权)"]
        qfq["qfq (前复权)"]
        hfq["hfq (后复权)"]
    end

    subgraph "Generated Schema Examples"
        Stock1dKdata["Stock1dKdata"]
        Stock1dHfqKdata["Stock1dHfqKdata"]
        Index1dKdata["Index1dKdata"]
        Block1dKdata["Block1dKdata"]
        Stockus1dKdata["Stockus1dKdata"]
    end

    Stock --> Stock1dKdata & Stock1dHfqKdata
    Index --> Index1dKdata
    Block --> Block1dKdata
    Stockus --> Stockus1dKdata
    
    LEVEL_1DAY --> Stock1dKdata & Stock1dHfqKdata & Index1dKdata & Block1dKdata & Stockus1dKdata
    
    bfq --> Stock1dKdata & Index1dKdata & Block1dKdata & Stockus1dKdata
    hfq --> Stock1dHfqKdata
```

Sources: [src/zvt/fill_project.py:13-86](), [src/zvt/contract/__init__.py:4-120]()

## Integration with ZVT System

Data recorders are integrated with other ZVT components:

```mermaid
flowchart TD
    subgraph "Data Sources"
        EM["Eastmoney"]
        JQ["JoinQuant"]
        Sina["Sina"]
        Exchange["Exchanges"]
        QMT["QMT"]
        JQKA["JQKA"]
    end

    subgraph "Data Layer"
        DataRecorders["Data Recorders"]
        Database[(SQLite Database)]
        SchemaRegistry["Schema Registry"]
    end

    subgraph "Analysis Layer"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        Stats["Statistical Analysis"]
    end

    subgraph "Application Layer"
        Trading["Trading System"]
        Reporting["Reporting System"]
        Visualization["Visualization"]
    end

    EM & JQ & Sina & Exchange & QMT & JQKA --> DataRecorders
    DataRecorders --> Database
    Database <--> SchemaRegistry
    
    Database --> Factors & Selectors & Stats
    Factors & Selectors & Stats --> Trading & Reporting & Visualization
```

Sources: [README.md:11-51]()

## Implementing Custom Recorders

To implement a custom recorder for a new data source:

1. Create a new class extending `FixedCycleDataRecorder` or an appropriate base class
2. Set the `entity_schema`, `data_schema`, and `provider` attributes
3. Implement the `record` method to fetch and transform data
4. Register the recorder with the entity schema

For an example of adding a custom provider, see [tests/contract/test_add_provider_plugin.py:4-15]().

## Understanding Recorder Parameters

Here's a more detailed breakdown of key recorder parameters:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `force_update` | Update existing records | `True` | Set to `False` for incremental updates |
| `sleeping_time` | Sleep between API calls | `10` | Higher values reduce API rate limits |
| `level` | Time interval for K-data | `IntervalLevel.LEVEL_1DAY` | Options include 1m, 5m, 15m, 30m, 1h, 4h, 1d, 1wk, 1mon |
| `adjust_type` | Price adjustment type | `AdjustType.qfq` | Options are bfq (no adjustment), qfq (pre-adjustment), hfq (post-adjustment) |
| `day_data` | Only record daily data | `False` | Set to `True` for daily data only |
| `entity_filters` | Filters for entities | `None` | SQL Alchemy filters to select entities |
| `ignore_failed` | Continue on errors | `True` | Set to `False` to stop on errors |
| `real_time` | Record real-time data | `False` | For real-time data collection |

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:36-57](), [src/zvt/contract/__init__.py:121-136]()

---

# Page: Eastmoney Recorders

# Eastmoney Recorders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-tests/tag/change_main_tag.http](api-tests/tag/change_main_tag.http)
- [src/zvt/contract/__init__.py](src/zvt/contract/__init__.py)
- [src/zvt/fill_project.py](src/zvt/fill_project.py)
- [src/zvt/recorders/__init__.py](src/zvt/recorders/__init__.py)
- [src/zvt/recorders/em/__init__.py](src/zvt/recorders/em/__init__.py)
- [src/zvt/recorders/em/em_api.py](src/zvt/recorders/em/em_api.py)
- [src/zvt/recorders/em/meta/__init__.py](src/zvt/recorders/em/meta/__init__.py)
- [src/zvt/recorders/em/quotes/em_kdata_recorder.py](src/zvt/recorders/em/quotes/em_kdata_recorder.py)
- [src/zvt/recorders/wb/__init__.py](src/zvt/recorders/wb/__init__.py)
- [tests/contract/test_add_provider_plugin.py](tests/contract/test_add_provider_plugin.py)
- [tests/recorders/common/test_china_stock_list_recorder.py](tests/recorders/common/test_china_stock_list_recorder.py)
- [tests/utils/test_utils.py](tests/utils/test_utils.py)

</details>



## Overview

Eastmoney Recorders are a collection of data acquisition components within the ZVT (Zhou Variable Trading) framework that interact with the Eastmoney financial data platform to fetch, process, and store various types of financial data. These recorders are specialized for the Chinese financial markets and provide comprehensive data for stocks, indices, blocks (sectors/industries), futures, currencies, and more.

This page documents the Eastmoney recorder system, including its architecture, available recorders, data flow, and implementation. For information about other data providers' recorders, see [JoinQuant Recorders](#2.3.2), [JQKA Recorders](#2.3.3), and [QMT Recorders](#2.3.4).

Sources: [src/zvt/recorders/em/__init__.py]()

## Eastmoney Recorders Architecture

Eastmoney Recorders follow the standard recorder architecture in ZVT but are specifically designed to interface with Eastmoney's API endpoints. The system consists of an API layer that handles HTTP communication with Eastmoney, and specialized recorder classes that transform and store the data.

```mermaid
flowchart TD
    subgraph "External Data Source"
        Eastmoney[["Eastmoney API"]]
    end

    subgraph "API Layer"
        EM_API["em_api.py"]
        ApiFunctions["get_kdata()\nget_tradable_list()\nget_holders()\netc."]
    end

    subgraph "Recorder Layer"
        MetaRecorders["Meta Recorders"]
        KdataRecorders["KData Recorders"]
        OtherRecorders["Other Recorders"]
    end

    subgraph "Storage Layer"
        Database[("SQLite Database")]
    end

    Eastmoney --> EM_API
    EM_API --> ApiFunctions
    ApiFunctions --> MetaRecorders & KdataRecorders & OtherRecorders
    MetaRecorders & KdataRecorders & OtherRecorders --> Database
```

Sources: [src/zvt/recorders/em/em_api.py](), [src/zvt/recorders/em/quotes/em_kdata_recorder.py]()

## Main Components

### 1. Eastmoney API Module

The Eastmoney API module (`em_api.py`) provides functions for fetching various types of data from Eastmoney. It handles HTTP requests, response parsing, and basic data transformation. Key functions include:

- `get_kdata()`: Fetches price and trading data
- `get_tradable_list()`: Fetches lists of tradable entities
- `get_block_stocks()`: Fetches stocks within a block/sector
- `get_holders()`: Fetches shareholder information
- `get_ii_holder()`: Fetches institutional investor holdings
- `get_news()`: Fetches news data

Sources: [src/zvt/recorders/em/em_api.py:313-383]()

### 2. KData Recorders

KData (price and trading data) recorders are used to fetch and store price and trading data for various entity types. They extend the base `BaseEMStockKdataRecorder` class:

```mermaid
classDiagram
    FixedCycleDataRecorder <|-- BaseEMStockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockusKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockhkKdataRecorder
    BaseEMStockKdataRecorder <|-- EMIndexKdataRecorder
    BaseEMStockKdataRecorder <|-- EMIndexusKdataRecorder
    BaseEMStockKdataRecorder <|-- EMBlockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMFutureKdataRecorder
    BaseEMStockKdataRecorder <|-- EMCurrencyKdataRecorder
    
    class BaseEMStockKdataRecorder {
        +entity_provider: str
        +provider: str
        +record(entity, start, end, size, timestamps)
        +on_finish_entity(entity)
    }
    
    class EMStockKdataRecorder {
        +entity_schema: Stock
        +data_schema: StockKdataCommon
    }
    
    class EMStockusKdataRecorder {
        +entity_schema: Stockus
        +data_schema: StockusKdataCommon
    }
    
    class EMStockhkKdataRecorder {
        +entity_schema: Stockhk
        +data_schema: StockhkKdataCommon
    }
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:30-188]()

### 3. Metadata Recorders

Metadata recorders fetch and store basic information about entities, such as their name, listing date, and other attributes. They are organized by entity type in the `meta` package:

- `em_stock_meta_recorder.py`: Stock metadata
- `em_index_meta_recorder.py`: Index metadata
- `em_block_meta_recorder.py`: Block/sector metadata
- `em_future_meta_recorder.py`: Future metadata
- And others for different entity types

Sources: [src/zvt/recorders/em/meta/__init__.py]()

## Data Types and Schemas

Eastmoney recorders support a variety of entity types and data schemas:

| Entity Type | Description | KData Schema | Recorder Class |
|-------------|-------------|--------------|----------------|
| Stock       | A-shares (China) | StockKdataCommon | EMStockKdataRecorder |
| Stockus     | US stocks | StockusKdataCommon | EMStockusKdataRecorder |
| Stockhk     | Hong Kong stocks | StockhkKdataCommon | EMStockhkKdataRecorder |
| Index       | Market indices | IndexKdataCommon | EMIndexKdataRecorder |
| Indexus     | US market indices | IndexusKdataCommon | EMIndexusKdataRecorder |
| Block       | Industry/concept blocks | BlockKdataCommon | EMBlockKdataRecorder |
| Future      | Futures contracts | FutureKdataCommon | EMFutureKdataRecorder |
| Currency    | Currency exchange rates | CurrencyKdataCommon | EMCurrencyKdataRecorder |

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:119-188](), [src/zvt/fill_project.py:13-86]()

## Data Flow Process

The process of data acquisition through Eastmoney recorders follows this sequence:

```mermaid
sequenceDiagram
    participant Recorder as "EMKdataRecorder"
    participant EMAPI as "em_api"
    participant Eastmoney as "Eastmoney API"
    participant DB as "SQLite Database"
    
    Recorder->>Recorder: Initialize with entity_ids, timeframe, etc.
    Recorder->>EMAPI: get_kdata(entity_id, adjust_type, level)
    EMAPI->>Eastmoney: HTTP Request
    Eastmoney-->>EMAPI: JSON Response
    EMAPI->>EMAPI: Transform to DataFrame
    EMAPI-->>Recorder: Return DataFrame
    Recorder->>DB: df_to_db(DataFrame, schema)
    Recorder->>Recorder: on_finish_entity() updates entity metadata
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:85-92](), [src/zvt/recorders/em/em_api.py:500-569]()

## Interval Levels and Adjustment Types

Eastmoney recorders support various interval levels and adjustment types for price data:

### Interval Levels

- `LEVEL_1DAY`: Daily data
- `LEVEL_1WEEK`: Weekly data
- `LEVEL_1MON`: Monthly data
- And others defined in the `IntervalLevel` enum

### Adjustment Types

- `bfq`: No adjustment
- `qfq`: Pre-adjusted (forward adjustment)
- `hfq`: Post-adjusted (backward adjustment)

Sources: [src/zvt/contract/__init__.py:5-119](), [src/zvt/contract/__init__.py:121-136]()

## Example Usage

Here's an example of using the `EMStockKdataRecorder` to fetch daily price data for stocks on the Beijing Stock Exchange:

```python
from zvt.domain import Stock
from zvt.recorders.em.quotes.em_kdata_recorder import EMStockKdataRecorder
from zvt.contract import IntervalLevel, AdjustType

# Query stocks on the Beijing Stock Exchange
df = Stock.query_data(filters=[Stock.exchange == "bj"], provider="em")
entity_ids = df["entity_id"].tolist()

# Create and run the recorder
recorder = EMStockKdataRecorder(
    level=IntervalLevel.LEVEL_1DAY,
    entity_ids=entity_ids,
    sleeping_time=0,
    adjust_type=AdjustType.hfq
)
recorder.run()
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:191-197]()

## Implementation Details

### API Interaction

The Eastmoney API module uses specific URL patterns and parameters to fetch data. For KData, it uses the following pattern:

```
https://push2his.eastmoney.com/api/qt/stock/kline/get?secid={sec_id}&klt={level_flag}&fqt={fq_flag}&lmt={limit}&end=20500000&iscca=1&fields1=f1,f2,f3,f4,f5,f6,f7,f8&fields2=f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61,f62,f63,f64&ut=f057cbcbce2a86e2866ab8877db1d059&forcect=1
```

The function transforms the responses into pandas DataFrames with standard column names for storage.

Sources: [src/zvt/recorders/em/em_api.py:500-569]()

### Entity Type and Exchange Mapping

Eastmoney uses specific codes for different entity types and exchanges. The `em_api` module provides utility functions to convert between ZVT's entity IDs and Eastmoney's codes:

- `to_em_sec_id()`: Converts a ZVT entity ID to an Eastmoney security ID
- `get_exchange()`: Maps a stock code to its exchange
- `generate_filters()`: Generates filter strings for Eastmoney API requests

Sources: [src/zvt/recorders/em/em_api.py:264-309]()

## Extended Features

Besides basic price data, Eastmoney recorders can fetch additional information:

### Holder Information

The `EMStockKdataRecorder` fetches and updates controlling shareholder information when processing entities:

```python
# In on_finish_entity method
holder = em_api.get_controlling_shareholder(code=entity.code)
if holder:
    entity.controlling_holder = holder.get("holder")
    if holder.get("parent"):
        entity.controlling_holder_parent = holder.get("parent")
    else:
        entity.controlling_holder_parent = holder.get("holder")
    entity.holder_modified_date = current_date()
    self.entity_session.add(entity)
    self.entity_session.commit()
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:124-141]()

### Hot Topics and News

Eastmoney recorders can fetch hot topics and news related to stocks:

- `get_hot_topic()`: Fetches current hot topics in the market
- `get_news()`: Fetches news related to a specific entity

Sources: [src/zvt/recorders/em/em_api.py:877-983]()

## Conclusion

Eastmoney Recorders form a comprehensive system for fetching financial data from the Eastmoney platform for the Chinese markets and beyond. They support various entity types, data frequencies, and adjustment methods, making them a versatile tool within the ZVT framework for data acquisition. The modular design allows for easy extension to support additional data types or entity types as needed.

---

# Page: JoinQuant Recorders

# JoinQuant Recorders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [init_env.sh](init_env.sh)
- [tests/recorders/joinquant/test_quote_recorder.py](tests/recorders/joinquant/test_quote_recorder.py)

</details>



## Overview

This document details the recorders specific to the JoinQuant data provider within the ZVT (Zhou Variable Trading) framework. JoinQuant recorders are responsible for fetching financial data from the JoinQuant platform and storing it in the ZVT database system. These recorders are a crucial part of the data acquisition pipeline in ZVT, specifically designed to interface with the JoinQuant API.

For information about other data provider recorders, see [Eastmoney Recorders](#2.3.1), [JQKA Recorders](#2.3.3), or [QMT Recorders](#2.3.4). For a general overview of the recorder system, see [Data Recorders](#2.3).

## JoinQuant Integration in ZVT

JoinQuant is a popular Chinese quantitative trading platform that provides comprehensive financial data. The ZVT framework leverages this data source through a set of specialized recorders that fetch different types of financial information.

```mermaid
flowchart TD
    subgraph "JoinQuant Data Source"
        JQApi["JoinQuant API"]
        StockData["Stock Data"]
        KData["K-line Data"]
        FinancialData["Financial Statements"]
        ValuationData["Valuation Data"]
    end

    subgraph "ZVT JoinQuant Recorders"
        JqChinaStockKdataRecorder["JqChinaStockKdataRecorder"]
        JqChinaStockListRecorder["JqChinaStockListRecorder"]
        JqChinaStockBalanceSheetRecorder["JqChinaStockBalanceSheetRecorder"]
        JqChinaStockIncomeStatementRecorder["JqChinaStockIncomeStatementRecorder"]
        JqChinaStockValuationRecorder["JqChinaStockValuationRecorder"]
    end

    subgraph "ZVT Database"
        StockMetaDB[("Stock Metadata DB")]
        KDataDB[("K-line Data DB")]
        FinancialDB[("Financial Data DB")]
        ValuationDB[("Valuation Data DB")]
    end

    JQApi --> StockData & KData & FinancialData & ValuationData
    
    StockData --> JqChinaStockListRecorder
    KData --> JqChinaStockKdataRecorder
    FinancialData --> JqChinaStockBalanceSheetRecorder & JqChinaStockIncomeStatementRecorder
    ValuationData --> JqChinaStockValuationRecorder
    
    JqChinaStockListRecorder --> StockMetaDB
    JqChinaStockKdataRecorder --> KDataDB
    JqChinaStockBalanceSheetRecorder & JqChinaStockIncomeStatementRecorder --> FinancialDB
    JqChinaStockValuationRecorder --> ValuationDB
```

Sources: [tests/recorders/joinquant/test_quote_recorder.py]()

## JqChinaStockKdataRecorder

The `JqChinaStockKdataRecorder` is the primary class for recording stock price data (K-line data) from JoinQuant. This recorder supports various time intervals and adjustment types.

### Features and Capabilities

- Records K-line data (price and volume information) for Chinese stocks
- Supports multiple time intervals: 5 minutes, 1 hour, 1 day, 1 week, 1 month
- Supports different adjustment types (e.g., hfq - forward adjustment)
- Can fetch historical data based on specified start and end dates
- Supports real-time data recording option

### Usage Example

The `JqChinaStockKdataRecorder` can be configured with different parameters to fetch data at various granularities:

```python
# Example for daily data recording
recorder = JqChinaStockKdataRecorder(
    codes=["000338"], 
    sleeping_time=0, 
    level=IntervalLevel.LEVEL_1DAY, 
    real_time=False
)
recorder.run()

# Example for hourly data with specific start date
recorder = JqChinaStockKdataRecorder(
    codes=["000338"],
    sleeping_time=0,
    level=IntervalLevel.LEVEL_1HOUR,
    real_time=False,
    start_timestamp="2019-01-01"
)
recorder.run()
```

Sources: [tests/recorders/joinquant/test_quote_recorder.py:32-63]()

## JoinQuant Recorder Architecture

The following diagram illustrates the architecture of the JoinQuant recorders and their relationship with the broader ZVT system:

```mermaid
classDiagram
    class DataRecorder {
        <<abstract>>
        +entity_schema
        +provider
        +data_schema
        +run()
        +record_data()
    }
    
    class TimeSeriesDataRecorder {
        <<abstract>>
        +start_timestamp
        +end_timestamp
        +process_items()
    }
    
    class JqChinaStockKdataRecorder {
        +level: IntervalLevel
        +adjust_type: str
        +real_time: bool
        +init_entities()
        +record()
        +format_kdata()
    }
    
    class IntervalLevel {
        <<enum>>
        +LEVEL_5MIN
        +LEVEL_15MIN
        +LEVEL_30MIN
        +LEVEL_1HOUR
        +LEVEL_4HOUR
        +LEVEL_1DAY
        +LEVEL_1WEEK
        +LEVEL_1MON
    }

    DataRecorder <|-- TimeSeriesDataRecorder
    TimeSeriesDataRecorder <|-- JqChinaStockKdataRecorder
    JqChinaStockKdataRecorder --> IntervalLevel
```

Sources: [tests/recorders/joinquant/test_quote_recorder.py:6-9]()

## Supported Time Intervals

The JoinQuant recorders support multiple time intervals for K-line data, as defined in the `IntervalLevel` enumeration. This allows for flexible data gathering based on the trading strategy requirements.

| Interval Level | Description | Use Case |
|----------------|-------------|----------|
| LEVEL_5MIN     | 5-minute intervals | Short-term trading, intraday patterns |
| LEVEL_1HOUR    | 1-hour intervals | Intraday trends, momentum strategies |
| LEVEL_1DAY     | Daily data | Swing trading, technical analysis |
| LEVEL_1WEEK    | Weekly data | Medium-term trends, sector rotation |
| LEVEL_1MON     | Monthly data | Long-term analysis, market cycles |

Sources: [tests/recorders/joinquant/test_quote_recorder.py:12-73]()

## Data Adjustment Options

When recording stock price data, it's often necessary to adjust historical prices to account for corporate actions like dividends and splits. The `JqChinaStockKdataRecorder` supports different adjustment types:

| Adjustment Type | Description |
|-----------------|-------------|
| None (default)  | Raw price data without adjustments |
| hfq             | Forward adjustment (prices adjusted based on latest corporate actions) |
| qfq             | Backward adjustment (historical corporate actions applied to current prices) |

Sources: [tests/recorders/joinquant/test_quote_recorder.py:42-49]()

## Integration with ZVT Data System

JoinQuant recorders integrate with the broader ZVT data system by:

1. Using the entity and schema registration system to define data structures
2. Storing recorded data in SQLite databases
3. Making data available through the ZVT data API for analysis components

```mermaid
flowchart LR
    subgraph "JoinQuant Recorders"
        JqRecorders["JoinQuant Recorders"]
    end
    
    subgraph "ZVT Core"
        DataSchema["Data Schema System"]
        EntityRegistry["Entity Registry"]
        DataAPI["ZVT Data API"]
    end
    
    subgraph "Analysis & Trading"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        TradingSystem["Trading System"]
    end
    
    JqRecorders --> DataSchema
    JqRecorders --> EntityRegistry
    
    DataSchema --> DataAPI
    EntityRegistry --> DataAPI
    
    DataAPI --> Factors
    DataAPI --> Selectors
    
    Factors --> TradingSystem
    Selectors --> TradingSystem
```

Sources: [tests/recorders/joinquant/test_quote_recorder.py:6-9]()

## Configuration and Setup

To use JoinQuant recorders in ZVT, you need to:

1. Have a valid JoinQuant account with API access
2. Configure your JoinQuant credentials in the ZVT system
3. Install the required dependencies through the provided setup script

The initialization environment script handles most of the dependency installation:

Sources: [init_env.sh]()

## Performance Considerations

When using JoinQuant recorders, consider the following performance aspects:

1. **API Rate Limits**: JoinQuant imposes rate limits on API calls, so setting appropriate `sleeping_time` is important
2. **Data Volume**: Recording high-frequency data (e.g., 5-minute intervals) generates large volumes of data
3. **Historical Range**: Specifying appropriate `start_timestamp` and `end_timestamp` helps optimize data retrieval
4. **Real-time Mode**: Setting `real_time=True` configures the recorder for continuous operation, which requires stable network connection

## Conclusion

JoinQuant recorders are essential components of the ZVT data pipeline, providing access to comprehensive Chinese market data. They support various data types and time intervals, making them versatile tools for different trading strategies and analysis requirements.

For implementing custom recorders or extending the existing ones, see [Custom Recorder Development](#9.3).

---

# Page: JQKA Recorders

# JQKA Recorders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/zvt/api/utils.py](src/zvt/api/utils.py)
- [src/zvt/recorders/em/meta/em_stock_meta_recorder.py](src/zvt/recorders/em/meta/em_stock_meta_recorder.py)
- [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py](src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py)
- [src/zvt/recorders/jqka/jqka_api.py](src/zvt/recorders/jqka/jqka_api.py)

</details>



## Purpose and Scope

This document describes the JQKA Recorders subsystem in ZVT, which is responsible for fetching and storing market emotion data from the JQKA (同花顺) financial data provider. JQKA Recorders focus primarily on limit-up and limit-down stock information, which serves as indicators of market sentiment and trading opportunities.

For information about other data providers in ZVT, see:
- [Eastmoney Recorders](#2.3.1)
- [JoinQuant Recorders](#2.3.2)
- [QMT Recorders](#2.3.4)

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204]()

## System Overview

JQKA Recorders are specialized components within ZVT's data recording infrastructure that fetch data from the JQKA (同花顺) financial data platform. These recorders focus on market emotion data, primarily capturing information about limit-up (涨停) and limit-down (跌停) stocks, which are valuable indicators of market sentiment in Chinese stock markets.

### Architecture of JQKA Recorders

```mermaid
flowchart TD
    subgraph "JQKA Data Sources"
        jqkaAPI["JQKA Web API"]
    end

    subgraph "JQKA API Client"
        getLimit["get_limit_up()"]
        getLimitDown["get_limit_down()"]
        getLimitStats["get_limit_stats()"]
        getContinuous["get_continuous_limit_up()"]
        getJQKAData["get_jqka_data()"]
    end

    subgraph "Recorder Classes"
        JqkaLimitUpRecorder["JqkaLimitUpRecorder"]
        JqkaLimitDownRecorder["JqkaLimitDownRecorder"]
        JqkaEmotionRecorder["JqkaEmotionRecorder"]
    end

    subgraph "Data Schemas"
        LimitUpInfo["LimitUpInfo"]
        LimitDownInfo["LimitDownInfo"]
        Emotion["Emotion"]
    end

    subgraph "ZVT Database"
        emotionDB[("Emotion DB")]
    end

    %% Connections
    jqkaAPI --> getLimit & getLimitDown & getLimitStats & getContinuous
    getLimit & getLimitDown & getLimitStats & getContinuous --> getJQKAData
    
    getLimit --> JqkaLimitUpRecorder
    getLimitDown --> JqkaLimitDownRecorder
    getLimitStats --> JqkaEmotionRecorder
    getContinuous --> JqkaEmotionRecorder
    
    JqkaLimitUpRecorder --> LimitUpInfo
    JqkaLimitDownRecorder --> LimitDownInfo
    JqkaEmotionRecorder --> Emotion
    
    LimitUpInfo & LimitDownInfo & Emotion --> emotionDB
```

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204](), [src/zvt/recorders/jqka/jqka_api.py:27-92]()

## JQKA API Client

The JQKA API client provides functions for fetching different types of market emotion data from the JQKA platform.

### Core API Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `get_limit_up(date)` | Fetches stocks that hit the upper price limit on a given date | Used by `JqkaLimitUpRecorder` |
| `get_limit_down(date)` | Fetches stocks that hit the lower price limit on a given date | Used by `JqkaLimitDownRecorder` |
| `get_limit_stats(date)` | Fetches statistics about limit up/down stocks on a given date | Used by `JqkaEmotionRecorder` |
| `get_continuous_limit_up(date)` | Fetches data on stocks with continuous limit-up days | Used by `JqkaEmotionRecorder` |
| `get_jqka_data(url, pn, ps, fetch_all, headers)` | Generic function to fetch paginated data from any JQKA API endpoint | Used by all specific API functions |

### API Request Flow

```mermaid
sequenceDiagram
    participant Recorder as "JQKA Recorder"
    participant API as "JQKA API Client"
    participant Server as "JQKA Server"
    
    Recorder->>API: Call specific fetch function (e.g., get_limit_up(date))
    API->>API: Format date and construct URL
    API->>API: Call get_jqka_data()
    
    API->>Server: HTTP GET request with custom headers
    Note over API,Server: Custom headers include referrer and user agent
    
    Server->>API: JSON response with paginated data
    
    loop For each page if fetch_all=True
        API->>Server: Request next page
        Server->>API: Next page JSON data
        API->>API: Combine with existing data
    end
    
    API->>Recorder: Return processed data array
    Recorder->>Recorder: Transform to DataFrame and store in database
```

Sources: [src/zvt/recorders/jqka/jqka_api.py:27-92]()

## Recorder Classes

### Common Traits

All JQKA Recorders share these common characteristics:

1. They inherit from `TimestampsDataRecorder`
2. They use a fake entity (stock_sz_000001) to trigger data recording
3. They define a provider ("jqka") and target data schema
4. They implement intelligent timestamp initialization to avoid redundant data fetching
5. They transform API data into DataFrame records and store them in the database

### JqkaLimitUpRecorder

Records information about stocks that hit their upper price limit on a given trading day. This includes:

- Basic stock info (code, name)
- Limit-up statistics (first limit-up time, last limit-up time, open count)
- Trading statistics (order amount, turnover rate, currency value)
- Analysis data (success rate, reason, high days count)

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-85]()

### JqkaLimitDownRecorder

Records information about stocks that hit their lower price limit. Data captured includes:

- Basic stock info (code, name)
- Whether it's a new stock or has multiple limit-downs
- Trading statistics (currency value, change percentage, turnover rate)

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:87-138]()

### JqkaEmotionRecorder

Records overall market emotion data based on limit-up/down statistics:

- Limit-up count and open count
- Limit-up success rate
- Limit-down count and open count
- Limit-down success rate
- Maximum "height" of continuous limit-ups
- Continuous limit-up power (a derived metric)

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:151-204]()

## Data Processing Flow

The recorders follow a consistent pattern for data processing and storage, as illustrated below:

```mermaid
flowchart TD
    subgraph "Initialization"
        init["init_entities()"]
        initTimestamps["init_timestamps()"]
    end
    
    subgraph "Data Fetching and Processing"
        record["record(entity, start, end, size, timestamps)"]
        getAPI["jqka_api function calls"]
        transform["Transform to DataFrame"]
    end
    
    subgraph "Data Storage"
        dfToDB["df_to_db()"]
        database[("SQLite Database")]
    end
    
    init --> initTimestamps
    initTimestamps --> record
    record --> getAPI
    getAPI --> transform
    transform --> dfToDB
    dfToDB --> database
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class init,initTimestamps,record,getAPI,transform,dfToDB process;
```

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204]()

## Data Models

The JQKA Recorders use three primary data schemas to store the fetched information:

1. **LimitUpInfo**: Stores information about stocks hitting their upper price limit
2. **LimitDownInfo**: Stores information about stocks hitting their lower price limit
3. **Emotion**: Stores aggregate market emotion data

### Entity ID Generation

Stock entity IDs are generated using the `china_stock_code_to_id` function which converts a stock code to the format `stock_<exchange>_<code>`:

```
Entity ID = "stock_" + get_china_exchange(code) + "_" + code
```

For example, stock code "600000" becomes `stock_sh_600000`.

Sources: [src/zvt/api/utils.py:57-58]()

## Usage Examples

To manually run JQKA recorders, you can use the following examples:

### Recording Limit Down Information for a Specific Date Range

```python
from zvt.domain.emotion.emotion import LimitDownInfo

# Record data from Feb 2 to Feb 16, 2024 (force update even if already exists)
LimitDownInfo.record_data(start_timestamp="2024-02-02", end_timestamp="2024-02-16", force_update=True)
```

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:207-209]()

## Integration with ZVT System

JQKA Recorders integrate with the broader ZVT data system as follows:

```mermaid
flowchart LR
    subgraph "External Data Sources"
        JQKA["JQKA Platform"]
    end
    
    subgraph "Data Recorders"
        JqkaAPI["JQKA API Client"]
        JqkaRecorders["JQKA Recorders"]
    end
    
    subgraph "Data Storage"
        EmotionData["Emotion & Limit Data"]
    end
    
    subgraph "Analysis Layer"
        TechnicalFactors["Technical Factors"]
        EmotionAnalysis["Market Emotion Analysis"]
    end
    
    subgraph "Application Layer"
        Reporting["Reporting System"]
        TradingStrategy["Trading Strategies"]
    end
    
    JQKA --> JqkaAPI
    JqkaAPI --> JqkaRecorders
    JqkaRecorders --> EmotionData
    EmotionData --> TechnicalFactors & EmotionAnalysis
    EmotionAnalysis --> Reporting & TradingStrategy
    TechnicalFactors --> Reporting & TradingStrategy
```

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204](), [src/zvt/recorders/jqka/jqka_api.py:27-92]()

## Best Practices

1. **Error Handling**: The JQKA API client implements error handling by raising RuntimeError when requests fail, which should be caught at a higher level.

2. **Timestamp Management**: All recorders implement intelligent timestamp initialization to avoid redundant fetching of data. They only fetch data for days not already in the database (unless `force_update=True`).

3. **Data Deduplication**: All database write operations use `drop_duplicates=True` to prevent duplicate records based on their ID.

4. **Date Formatting**: When working with JQKA APIs, dates are consistently formatted using the `to_time_str` function to ensure compatibility.

Sources: [src/zvt/recorders/jqka/emotion/JqkaEmotionRecorder.py:24-204](), [src/zvt/recorders/jqka/jqka_api.py:27-92]()

---

# Page: QMT Recorders

# QMT Recorders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/zvt/contract/recorder.py](src/zvt/contract/recorder.py)
- [src/zvt/domain/quotes/index/__init__.py](src/zvt/domain/quotes/index/__init__.py)
- [src/zvt/domain/quotes/index/index_1m_kdata.py](src/zvt/domain/quotes/index/index_1m_kdata.py)
- [src/zvt/recorders/qmt/__init__.py](src/zvt/recorders/qmt/__init__.py)
- [src/zvt/recorders/qmt/index/__init__.py](src/zvt/recorders/qmt/index/__init__.py)
- [src/zvt/recorders/qmt/index/qmt_index_recorder.py](src/zvt/recorders/qmt/index/qmt_index_recorder.py)
- [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py](src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py)
- [src/zvt/tasks/qmt_data_runner.py](src/zvt/tasks/qmt_data_runner.py)

</details>



## Overview

QMT Recorders are a specialized set of data collection components within ZVT (Zhou Variable Trading) that fetch financial data from QMT (Quantitative Master Trader), a third-party broker/data provider widely used in Chinese markets. These recorders download, transform, and persist various market data including stock prices (K-line data) and index values for use in the ZVT analysis and trading systems.

For information about other data provider recorders, see the documentation for [Eastmoney Recorders](#2.3.1), [JoinQuant Recorders](#2.3.2), and [JQKA Recorders](#2.3.3).

## QMT Recorders Architecture

QMT Recorders are implemented as subclasses of `FixedCycleDataRecorder`, which itself is part of ZVT's general data recording framework. This architecture enables consistent data collection patterns across different data providers.

### Class Hierarchy

```mermaid
classDiagram
    class "Recorder" {
        +provider: str
        +data_schema: Mixin
        +run()
    }
    class "EntityEventRecorder" {
        +entity_provider: str
        +entity_schema: TradableEntity
        +init_entities()
    }
    class "TimeSeriesDataRecorder" {
        +evaluate_start_end_size_timestamps()
        +record()
        +get_latest_saved_record()
    }
    class "FixedCycleDataRecorder" {
        +level: IntervalLevel
        +kdata_use_begin_time: bool
        +one_day_trading_minutes: int
    }
    class "BaseQmtKdataRecorder" {
        +provider = "qmt"
        +entity_provider = "qmt"
        +adjust_type: AdjustType
        +record()
    }
    class "QMTStockKdataRecorder" {
        +entity_schema = Stock
        +data_schema = StockKdataCommon
    }
    class "QmtIndexRecorder" {
        +provider = "qmt"
        +entity_provider = "em"
        +data_schema = IndexKdataCommon
        +download_history_data: bool
    }
    
    Recorder <|-- EntityEventRecorder
    EntityEventRecorder <|-- TimeSeriesDataRecorder
    TimeSeriesDataRecorder <|-- FixedCycleDataRecorder
    FixedCycleDataRecorder <|-- BaseQmtKdataRecorder
    FixedCycleDataRecorder <|-- QmtIndexRecorder
    BaseQmtKdataRecorder <|-- QMTStockKdataRecorder
```

Sources: [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:17-171](), [src/zvt/recorders/qmt/index/qmt_index_recorder.py:16-151](), [src/zvt/contract/recorder.py:40-542](), [src/zvt/contract/recorder.py:544-640]()

## Key QMT Recorder Components

ZVT implements two primary QMT recorders:

1. **QMTStockKdataRecorder**: Records stock K-line data (price, volume, etc.)
2. **QmtIndexRecorder**: Records market index data (e.g., Shanghai Composite Index)

### Data Flow

```mermaid
flowchart TD
    subgraph "Data Source"
        QMT["QMT Broker API"]
    end

    subgraph "QMT Recorders"
        QMTStock["QMTStockKdataRecorder"]
        QMTIndex["QmtIndexRecorder"]
    end

    subgraph "Database Storage"
        StockDB[("Stock K-data DB\n(stock_1d_kdata)")]
        IndexDB[("Index K-data DB\n(index_1m_kdata, index_1d_kdata)")]
    end

    QMT -->|"get_kdata()"| QMTStock
    QMT -->|"get_kdata()"| QMTIndex
    
    QMTStock -->|"df_to_db()"| StockDB
    QMTIndex -->|"df_to_db()"| IndexDB
```

Sources: [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:144-162](), [src/zvt/recorders/qmt/index/qmt_index_recorder.py:86-107]()

## QMTStockKdataRecorder

The `QMTStockKdataRecorder` is responsible for fetching and storing stock price data from QMT.

### Implementation Details

- Base class: `BaseQmtKdataRecorder` (which extends `FixedCycleDataRecorder`)
- Entity schema: `Stock`
- Data schema: `StockKdataCommon`
- Supports different adjustment types (qfq = forward adjusted price)

### Key Features

1. **Automatic Data Adjustment Detection**: Checks if previously downloaded forward-adjusted (qfq) data needs to be recalculated due to corporate actions like dividends or splits
2. **Incremental Updates**: Only downloads new data since the last recorded timestamp
3. **Data Transformation**: Converts QMT's data format to ZVT's standardized schema

### Usage Example

```python
# Record data for a specific stock with forward price adjustment
QMTStockKdataRecorder(
    entity_id="stock_sz_301611",
    adjust_type=AdjustType.qfq
).run()
```

Sources: [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:168-170](), [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:106-138]()

## QmtIndexRecorder

The `QmtIndexRecorder` captures market index data from QMT.

### Implementation Details

- Directly extends `FixedCycleDataRecorder`
- Entity provider: "em" (Eastmoney)
- Entity schema: `Index`
- Data schema: `IndexKdataCommon`
- Supports both historical data download and incremental updates

### Key Features

1. **Multi-timeframe Support**: Can record 1-minute or daily index data
2. **Historical Data Download**: Option to download complete historical data
3. **Configurable Entity Selection**: Can focus on specific indices (e.g., major market indices)

### Usage Example

```python
# Record 1-minute data for important indices
QmtIndexRecorder(
    codes=IMPORTANT_INDEX,
    level=IntervalLevel.LEVEL_1MIN,
    download_history_data=True
).run()
```

Sources: [src/zvt/recorders/qmt/index/qmt_index_recorder.py:174-185](), [src/zvt/domain/quotes/index/index_1m_kdata.py:12-16]()

## Integration with ZVT Data System

QMT Recorders integrate with ZVT's data registry system. The data they collect is registered with specific providers and database schemas:

```mermaid
flowchart TD
    subgraph "QMT Recorders"
        QMTStockKdataRecorder
        QmtIndexRecorder
    end

    subgraph "Schema Registration"
        register_schema
    end

    subgraph "Domain Models"
        IndexKdataCommon
        StockKdataCommon
        Index1mKdata["Index1mKdata\n(table: index_1m_kdata)"]
    end

    QMTStockKdataRecorder -->|"Uses data schema"| StockKdataCommon
    QmtIndexRecorder -->|"Uses data schema"| IndexKdataCommon
    
    IndexKdataCommon -->|"Base for"| Index1mKdata
    register_schema -->|"Registers"| Index1mKdata
    register_schema -->|"providers=['em', 'sina', 'qmt']"| Index1mKdata
```

Sources: [src/zvt/domain/quotes/index/index_1m_kdata.py:12-16](), [src/zvt/recorders/qmt/index/__init__.py:1-15](), [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:168-170]()

## Data Download Process

The QMT recorders are typically used in a scheduled data download process. The module `qmt_data_runner.py` implements an automated download workflow:

1. Download sector (industry classification) data
2. Get list of all stocks via `get_qmt_stocks()`
3. Download daily K-line data with progress tracking
4. Record stock metadata via `QMTStockRecorder`
5. Record stock K-line data via `QMTStockKdataRecorder`
6. Download financial data (capital structure)
7. Optionally download tick data

This process can be scheduled to run automatically after market close.

### Task Scheduling Example

```python
# Set up scheduled daily data download
sched = BackgroundScheduler()
download_data()  # Run immediately once
sched.add_job(
    func=download_data, 
    trigger="cron", 
    hour=15, 
    minute=30, 
    day_of_week="mon-fri"  # Run at 15:30 on weekdays
)
```

Sources: [src/zvt/tasks/qmt_data_runner.py:17-77](), [src/zvt/tasks/qmt_data_runner.py:83-87]()

## Handling Data Consistency and Updates

QMT recorders implement several mechanisms for maintaining data consistency:

### Forward-Adjusted Price Validation

For `QMTStockKdataRecorder` with `adjust_type=AdjustType.qfq`, the recorder checks if previously recorded data needs adjustment:

1. Fetch a sample point from both the database and QMT
2. Compare the close prices (rounded to 2 decimal places)
3. If they differ, delete all existing data for that stock and re-download

This ensures that corporate actions (like dividends or splits) are correctly reflected in historical prices.

### Incremental Updates

Both recorders track the latest timestamp of recorded data and only request new data from that point forward, optimizing the data download process and reducing redundant operations.

Sources: [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:110-138](), [src/zvt/contract/recorder.py:612-641]()

## Data Schema and Storage

The QMT recorders persist data to the following database tables:

| Recorder | Entity Type | Table(s) | Provider | 
|----------|-------------|----------|----------|
| QMTStockKdataRecorder | stock | stock_1d_kdata | qmt |
| QmtIndexRecorder | index | index_1m_kdata, index_1d_kdata | qmt |

The data includes standard OHLCV fields (Open, High, Low, Close, Volume) along with additional fields like turnover and change percentage.

Sources: [src/zvt/domain/quotes/index/index_1m_kdata.py:12-16](), [src/zvt/recorders/qmt/quotes/qmt_kdata_recorder.py:155-162]()

---

# Page: Data API

# Data API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/utils.py](examples/utils.py)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)
- [tests/api/test_technical.py](tests/api/test_technical.py)

</details>



The Data API is the primary interface for accessing and manipulating financial data within ZVT. It provides a unified set of functions for querying various types of financial data, selecting entities based on specific criteria, and performing statistical analysis - all while abstracting away the underlying database implementation details.

## Overview of Data API

The Data API serves as the bridge between the data storage layer and the higher-level components such as factors, selectors, and trading strategies. It follows an entity-centric design where most operations revolve around entities like stocks, indices, and other financial instruments.

```mermaid
flowchart TD
    subgraph "Data Storage"
        DB[(SQLite Databases)]
    end

    subgraph "Data API Layer"
        direction LR
        CoreAPI["Core API\nget_data()\nget_entities()"]
        KdataAPI["Kdata API\nget_kdata()\nget_latest_kdata_date()"]
        SelectorAPI["Selector API\nget_entity_ids_by_filter()\nget_entity_list_by_cap()"]
        StatsAPI["Stats API\nget_top_performance_entities()\nget_top_volume_entities()"]
    end

    subgraph "Higher Level Components"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        Strategies["Trading Strategies"]
        Reports["Automated Reports"]
    end

    DB --> CoreAPI
    DB --> KdataAPI
    DB --> SelectorAPI
    DB --> StatsAPI

    CoreAPI --> Factors
    CoreAPI --> Selectors
    CoreAPI --> Strategies
    CoreAPI --> Reports

    KdataAPI --> Factors
    KdataAPI --> Strategies

    SelectorAPI --> Selectors
    SelectorAPI --> Reports

    StatsAPI --> Reports
    StatsAPI --> Selectors
```

Sources: [src/zvt/contract/api.py:266-392](), [src/zvt/api/kdata.py:78-118](), [src/zvt/api/selector.py:29-64](), [src/zvt/api/stats.py:431-525]()

## Core Data Functions

The core of the Data API centers around entity-centric data access functions. These functions allow you to retrieve and manipulate data for various financial entities.

### Query Data Functions

The most important query functions are:

```mermaid
classDiagram
    class DataQueryFunctions {
        get_data(data_schema, entity_ids, start_timestamp, end_timestamp, filters, etc.)
        get_entities(entity_type, exchanges, codes, provider, filters, etc.)
        get_entity_ids(entity_type, exchanges, codes, provider, filters, etc.)
        get_kdata(entity_id, level, provider, start_timestamp, end_timestamp, etc.)
        get_latest_kdata_date(entity_type, provider, level, adjust_type)
        get_trade_dates(start, end)
    }
```

Sources: [src/zvt/contract/api.py:266-392](), [src/zvt/api/kdata.py:22-53](), [src/zvt/api/kdata.py:78-118]()

#### `get_data()`

The `get_data()` function is the most versatile data retrieval method in ZVT. It can query any type of data based on the data schema provided.

Key parameters:
- `data_schema`: The schema that defines the data structure
- `entity_ids`/`entity_id`: Filter data for specific entities
- `codes`/`code`: Filter data for specific codes
- `start_timestamp`/`end_timestamp`: Time range filters
- `filters`: Additional SQLAlchemy filters
- `return_type`: Control the return format ("df", "domain", or "dict")

Example usage patterns:

1. Query data for a specific entity over a time range:
```python
df = get_data(data_schema=Stock1dHfqKdata, 
              entity_id="stock_sz_000338",
              start_timestamp="2020-01-01",
              end_timestamp="2020-12-31")
```

2. Apply custom filters with SQLAlchemy:
```python
filters = [Stock1dHfqKdata.turnover >= 100000000]
df = get_data(data_schema=Stock1dHfqKdata,
              filters=filters,
              start_timestamp="2020-01-01")
```

Sources: [src/zvt/contract/api.py:266-392]()

#### `get_entities()` and `get_entity_ids()`

These functions retrieve entity information or just the entity IDs based on various filters:

```python
# Get all stocks from Shanghai exchange
stocks_df = get_entities(entity_type="stock", exchanges=["sh"])

# Get entity IDs for tech stocks
tech_stock_ids = get_entity_ids(entity_type="stock", 
                               filters=[Stock.industry == "Technology"])
```

Sources: [src/zvt/contract/api.py:573-687]()

### Data Storage Functions

ZVT also provides functions to store data:

```mermaid
classDiagram
    class DataStorageFunctions {
        df_to_db(df, data_schema, provider, force_update)
        record_data() [Method on schema classes]
    }
```

The `df_to_db()` function converts a pandas DataFrame to database records:

```python
# Store the DataFrame to database
saved_count = df_to_db(df=data_df, 
                       data_schema=StockValuation,
                       provider="em",
                       force_update=False)
```

Sources: [src/zvt/contract/api.py:485-570]()

## K-line Data API

The K-line (candlestick) Data API provides specialized functions for working with time series price data.

### Key Functions

```mermaid
classDiagram
    class KdataFunctions {
        get_kdata(entity_id, level, provider, adjust_type, etc.)
        get_kdata_schema(entity_type, level, adjust_type)
        get_latest_kdata_date(entity_type, provider, level, adjust_type)
        get_trade_dates(start, end)
        to_high_level_kdata(kdata_df, to_level)
    }
```

Sources: [src/zvt/api/kdata.py:22-118](), [src/zvt/api/kdata.py:137-197]()

#### Working with Different Time Frequencies

ZVT supports different time frequencies through the `IntervalLevel` enum:

```python
from zvt.contract import IntervalLevel

# Get daily K-line data
daily_data = get_kdata(entity_id="stock_sz_000338", 
                      level=IntervalLevel.LEVEL_1DAY)

# Get weekly K-line data
weekly_data = get_kdata(entity_id="stock_sz_000338",
                       level=IntervalLevel.LEVEL_1WEEK)
```

You can also convert between different time frequencies:

```python
from zvt.api.kdata import to_high_level_kdata

# Convert daily data to weekly data
weekly_df = to_high_level_kdata(daily_df, IntervalLevel.LEVEL_1WEEK)
```

Sources: [src/zvt/api/kdata.py:137-197]()

#### Price Adjustments

For stocks, ZVT supports different price adjustment types through the `AdjustType` enum:

```python
from zvt.contract import AdjustType

# Get forward-adjusted prices
forward_data = get_kdata(entity_id="stock_sz_000338", 
                         adjust_type=AdjustType.qfq)

# Get backward-adjusted prices
backward_data = get_kdata(entity_id="stock_sz_000338",
                          adjust_type=AdjustType.hfq)
```

Sources: [src/zvt/api/kdata.py:121-127]()

## Entity Selection API

The Entity Selection API provides functions to filter and select entities based on specific criteria.

```mermaid
classDiagram
    class EntitySelectionFunctions {
        get_entity_ids_by_filter(provider, ignore_delist, ignore_st, ignore_new_stock, etc.)
        get_limit_up_stocks(timestamp)
        get_entity_list_by_cap(timestamp, cap_start, cap_end, entity_type, provider, etc.)
        get_big_cap_stock(timestamp, provider)
        get_middle_cap_stock(timestamp, provider)
        get_small_cap_stock(timestamp, provider)
    }
```

Sources: [src/zvt/api/selector.py:29-290]()

### Filtering Entities

The `get_entity_ids_by_filter()` function provides a convenient way to filter entities:

```python
# Get active stocks, excluding ST stocks and newly listed stocks
active_stock_ids = get_entity_ids_by_filter(
    provider="em",
    ignore_delist=True,
    ignore_st=True,
    ignore_new_stock=True
)
```

Sources: [src/zvt/api/selector.py:29-62]()

### Market Cap Based Selection

ZVT provides several functions to select stocks based on their market capitalization:

```python
# Get large-cap stocks
large_cap_stocks = get_big_cap_stock(timestamp="2021-12-31")

# Get mid-cap stocks
mid_cap_stocks = get_middle_cap_stock(timestamp="2021-12-31")

# Get small-cap stocks
small_cap_stocks = get_small_cap_stock(timestamp="2021-12-31")
```

Sources: [src/zvt/api/selector.py:223-290]()

## Statistical API

The Statistical API provides functions for analyzing and ranking entities based on performance metrics.

```mermaid
classDiagram
    class StatisticalFunctions {
        get_top_performance_entities(entity_type, start_timestamp, end_timestamp, etc.)
        get_top_performance_entities_by_periods(entity_provider, data_provider, periods, etc.)
        get_top_volume_entities(entity_type, start_timestamp, end_timestamp, etc.)
        get_top_turnover_rate_entities(entity_type, start_timestamp, end_timestamp, etc.)
        get_performance(entity_ids, start_timestamp, end_timestamp, etc.)
    }
```

Sources: [src/zvt/api/stats.py:163-206](), [src/zvt/api/stats.py:357-429](), [src/zvt/api/stats.py:431-525]()

### Performance Analysis

You can identify top-performing entities using functions like `get_top_performance_entities()`:

```python
# Get top-performing stocks over a specific period
top_stocks, _ = get_top_performance_entities(
    entity_type="stock",
    start_timestamp="2021-01-01",
    end_timestamp="2021-12-31",
    pct=0.1  # Top 10%
)
```

For a more comprehensive analysis across multiple time periods:

```python
# Get stocks that consistently perform well across different time periods
top_consistent_performers, _ = get_top_performance_entities_by_periods(
    entity_provider="em",
    data_provider="em",
    periods=[7, 30, 90],  # 1 week, 1 month, 3 months
    top_count=20
)
```

Sources: [src/zvt/api/stats.py:62-160](), [src/zvt/api/stats.py:163-206]()

### Volume and Turnover Analysis

Functions like `get_top_volume_entities()` and `get_top_turnover_rate_entities()` help identify liquid stocks:

```python
# Get high-volume stocks
high_volume_stocks = get_top_volume_entities(
    entity_type="stock",
    start_timestamp="2021-12-01",
    end_timestamp="2021-12-31",
    pct=0.1  # Top 10%
)

# Get high-turnover stocks
high_turnover_stocks = get_top_turnover_rate_entities(
    entity_type="stock",
    start_timestamp="2021-12-01",
    end_timestamp="2021-12-31",
    pct=0.1  # Top 10%
)
```

Sources: [src/zvt/api/stats.py:357-429]()

## Data API Usage Table

Below is a reference table of common data access patterns and the corresponding API functions:

| Task | API Function | Example |
|------|-------------|---------|
| Get entity information | `get_entities()` | `get_entities(entity_type='stock')` |
| Get entity IDs | `get_entity_ids()` | `get_entity_ids(entity_type='stock', exchanges=['sh'])` |
| Query K-line data | `get_kdata()` | `get_kdata(entity_id='stock_sz_000338')` |
| Get latest trading date | `get_latest_kdata_date()` | `get_latest_kdata_date(entity_type='stock')` |
| Filter entities | `get_entity_ids_by_filter()` | `get_entity_ids_by_filter(ignore_st=True)` |
| Select by market cap | `get_entity_list_by_cap()` | `get_entity_list_by_cap(timestamp='2021-12-31', cap_start=50000000000)` |
| Find top performers | `get_top_performance_entities()` | `get_top_performance_entities(entity_type='stock')` |
| Find high-volume stocks | `get_top_volume_entities()` | `get_top_volume_entities(entity_type='stock')` |

Sources: [src/zvt/contract/api.py:573-687](), [src/zvt/api/kdata.py:78-118](), [src/zvt/api/selector.py:29-290](), [src/zvt/api/stats.py:357-429]()

## Data API in the ZVT Ecosystem

The Data API is used throughout ZVT by higher-level components like the Factor System, Selectors, and Trading Strategies. Understanding how the Data API fits into the broader ZVT ecosystem can help you use it more effectively.

```mermaid
flowchart TD
    subgraph "External Data Sources"
        EastMoney["East Money"]
        JoinQuant["JoinQuant"]
        Exchange["Exchanges"]
    end

    subgraph "Data Recorders"
        Recorders["Data Recorders"]
    end

    subgraph "Data Storage"
        DB[(SQLite Database)]
    end

    subgraph "Data API"
        CoreAPI["Core API"]
        KdataAPI["Kdata API"]
        SelectorAPI["Selector API"]
        StatsAPI["Stats API"]
    end

    subgraph "Analysis Systems"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
    end

    subgraph "Applications"
        TradingSystem["Trading System"]
        ReportSystem["Report System"]
        REST["REST API"]
    end

    EastMoney & JoinQuant & Exchange --> Recorders
    Recorders --> DB
    DB --> CoreAPI & KdataAPI & SelectorAPI & StatsAPI
    
    CoreAPI & KdataAPI --> Factors
    CoreAPI & SelectorAPI --> Selectors
    
    Factors --> TradingSystem & ReportSystem
    Selectors --> TradingSystem & ReportSystem
    
    CoreAPI & KdataAPI & SelectorAPI & StatsAPI --> REST
```

Sources: [examples/report_utils.py:23-226](), [examples/reports/report_tops.py:1-185](), [examples/reports/report_vol_up.py:1-85](), [examples/data_runner/kdata_runner.py:1-182]()

## Conclusion

The Data API is a core component of ZVT that provides a unified interface for accessing and manipulating financial data. By abstracting away the details of data storage and retrieval, it enables higher-level components to focus on analysis and strategy development.

The entity-centric design, where most operations revolve around entities like stocks, makes the API intuitive and easy to use. The various specialized functions for K-line data, entity selection, and statistical analysis provide powerful tools for developing trading strategies and generating reports.

---

# Page: Analysis System

# Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



The Analysis System in ZVT provides tools and components for deriving insights and investment signals from financial data. It serves as the bridge between raw data collection and trading decisions, transforming market data into actionable intelligence through factors, statistical analysis, stock selection, and performance evaluation.

This page explains the key components and usage of the Analysis System. For information about data collection and storage, see [Data System](#2). For details on implementing trading strategies based on analysis results, see [Trading System](#6).

## System Overview

The Analysis System sits between the Data Layer, which collects and stores financial information, and the Application Layer, which uses analysis results for trading and reporting. It processes raw data through various analytical components to identify trading opportunities.

```mermaid
flowchart TD
    subgraph "Data Layer"
        Database[(SQLite Database)]
        query_data[query_data()]
    end

    subgraph "Analysis System"
        FactorSystem["Factor System"]
        Selectors["Stock Selectors"]
        Stats["Performance Statistics"]
        TimeSeriesAnalysis["Time Series Analysis"]
    end

    subgraph "Application Layer"
        TradingDecisions["Trading Decisions"]
        Reports["Reports"]
        Visualization["Visualization"]
    end

    Database --> query_data
    query_data --> FactorSystem
    query_data --> Selectors
    query_data --> Stats
    query_data --> TimeSeriesAnalysis
    
    FactorSystem --> TradingDecisions
    FactorSystem --> Reports
    Selectors --> TradingDecisions
    Selectors --> Reports
    Stats --> Reports
    TimeSeriesAnalysis --> TradingDecisions
    TimeSeriesAnalysis --> Reports
```

Sources: [README.md:102-111](), [README-cn.md:26-29]()

## Factor System

The Factor System forms the core of the analysis capabilities, providing a framework for calculating technical and fundamental indicators across multiple entities (stocks, indices, etc.) over time.

### Factor Architecture

ZVT factors use a two-dimensional index multi-entity calculation model, which enables efficient computation of indicators across multiple securities and time periods simultaneously.

```mermaid
flowchart LR
    subgraph "Factor Calculation Process"
        data_df["data_df
        (Raw Data)"]
        
        factor_df["factor_df
        (Calculated Indicators)"]
        
        result_df["result_df
        (Filter Results/Scores)"]
        
        targets["Selected Targets"]
    end
    
    data_df -->|"transformer()"| factor_df
    factor_df -->|"compute_result()"| result_df
    result_df -->|"get_targets()"| targets
```

Sources: [README.md:532-607]()

The factor calculation process follows these steps:

1. **data_df**: Raw data retrieved from the database using `query_data()`
2. **factor_df**: Data transformed by factor-specific calculations (e.g., MACD, moving averages)
3. **result_df**: Results indicating whether entities meet factor criteria (filter_result) or how strongly they match (score_result)
4. **targets**: Final selected entities based on factor results

### Key Factor Types

The system supports various factor types:

| Factor Type | Description | Examples |
|-------------|-------------|----------|
| Technical Factors | Based on price and volume patterns | MACD, Moving Averages, Bull Factors |
| Fundamental Factors | Based on company financials | ROE, Profit Growth, Valuation |
| Custom Factors | User-defined calculations | Machine Learning Models, Multi-factor Models |

Sources: [examples/report_utils.py:122-225](), [src/zvt/factors/top_stocks.py]()

### Factor Usage Example

The following shows how to create and use a factor to find stocks with volume breakouts above their moving averages:

```python
# Create a volume-up factor to find stocks breaking above their moving averages
factor = VolumeUpMaFactor(
    entity_schema=Stock,
    entity_provider="em",
    provider="em",
    entity_ids=current_entity_pool,
    start_timestamp=date_time_by_interval(target_date, -600),
    end_timestamp=target_date,
    adjust_type=AdjustType.hfq,
    windows=[120, 250],  # 120-day and 250-day moving averages
    over_mode="or",
    up_intervals=60,
    turnover_threshold=300000000,
    turnover_rate_threshold=0.02,
)

# Get positive targets (stocks breaking above their MAs)
selected_stocks = factor.get_targets(timestamp=target_date, target_type=TargetType.positive)
```

Sources: [src/zvt/factors/top_stocks.py:84-100](), [examples/reports/report_vol_up.py:56-74]()

## Stock Selection

The Stock Selection system provides methods for identifying stocks based on various criteria, which can be used independently or in conjunction with the Factor System.

### Selection Architecture

```mermaid
flowchart TD
    subgraph "Selection Methods"
        FilterBased["Filter-Based Selection"]
        PerformanceBased["Performance-Based Selection"]
        VolumeBased["Volume-Based Selection"]
        MarketCapBased["Market Cap-Based Selection"]
    end

    subgraph "Selection Functions"
        get_entity_ids_by_filter["get_entity_ids_by_filter()"]
        get_limit_up_stocks["get_limit_up_stocks()"]
        get_top_performance_entities["get_top_performance_entities_by_periods()"]
        get_top_vol["get_top_vol()"]
        get_vol_up_stocks["get_vol_up_stocks()"]
        get_entity_list_by_cap["get_entity_list_by_cap()"]
    end

    FilterBased --> get_entity_ids_by_filter
    FilterBased --> get_limit_up_stocks
    PerformanceBased --> get_top_performance_entities
    VolumeBased --> get_top_vol
    VolumeBased --> get_vol_up_stocks
    MarketCapBased --> get_entity_list_by_cap
```

Sources: [src/zvt/api/selector.py:29-291]()

### Key Selection Methods

ZVT provides several approaches for selecting stocks:

1. **Filter-based Selection**:
   - `get_entity_ids_by_filter()`: Filter stocks based on criteria like ignoring delisted stocks, ST stocks, or new stocks
   - `get_limit_up_stocks()`: Get stocks that hit their limit up price

2. **Market Cap-based Selection**:
   - `get_entity_list_by_cap()`: General function for filtering by market capitalization
   - Specialized functions like `get_big_cap_stock()`, `get_middle_cap_stock()`, `get_small_cap_stock()`

3. **Volume-based Selection**:
   - `get_top_vol()`: Get stocks with highest trading volumes
   - `get_shoot_today()`: Get stocks with sudden price movements in recent intervals

4. **Performance-based Selection**:
   - `get_top_performance_entities_by_periods()`: Find top performers across multiple time periods

Sources: [src/zvt/api/selector.py:29-376]()

### Selection Usage Example

```python
# Get high-quality small-cap stocks
# 1. Get small-cap stocks
small_caps = get_mini_and_small_stock(timestamp=target_date, provider="em")

# 2. Filter by turnover and turnover rate
kdata_schema = Stock1dHfqKdata
filters = [
    kdata_schema.timestamp == to_pd_timestamp(target_date),
    kdata_schema.turnover >= 300000000,
    kdata_schema.turnover_rate >= 0.02,
]
kdata_df = kdata_schema.query_data(
    provider="em", 
    filters=filters, 
    columns=["entity_id", "timestamp"], 
    index="entity_id"
)

# 3. Combine the filters
filtered_stocks = set(small_caps) & set(kdata_df.index.tolist())
```

Sources: [src/zvt/factors/top_stocks.py:55-82]()

## Performance Statistics

The Performance Statistics system enables analysis of historical performance, helping identify trends and potential opportunities.

### Key Statistical Functions

```mermaid
flowchart TD
    subgraph "Performance Statistics"
        TopEntities["Top Entities Analysis"]
        PerformanceMetrics["Performance Metrics"]
        VolumeAnalysis["Volume Analysis"]
        InstitutionalActivity["Institutional Activity"]
    end

    subgraph "Analysis Functions"
        get_top_performance_entities["get_top_performance_entities()"]
        get_performance_stats["get_performance_stats()"]
        get_top_volume_entities["get_top_volume_entities()"]
        get_dragon_and_tigger_player["get_dragon_and_tigger_player()"]
        get_player_performance["get_player_performance()"]
    end

    TopEntities --> get_top_performance_entities
    PerformanceMetrics --> get_performance_stats
    VolumeAnalysis --> get_top_volume_entities
    InstitutionalActivity --> get_dragon_and_tigger_player
    InstitutionalActivity --> get_player_performance
```

Sources: [src/zvt/api/stats.py:62-268]()

The system provides several types of statistical analyses:

1. **Performance Analysis**:
   - `get_performance_stats()`: Calculate performance statistics for a given period
   - `get_performance_stats_by_month()`: Calculate monthly performance statistics

2. **Top Performers**:
   - `get_top_performance_entities()`: Find top-performing entities over a given period
   - `get_top_performance_entities_by_periods()`: Find top performers over multiple periods

3. **Volume Analysis**:
   - `get_top_volume_entities()`: Find entities with highest trading volumes

4. **Institutional Analysis**:
   - `get_top_fund_holding_stocks()`: Find stocks with highest fund holdings
   - `get_dragon_and_tigger_player()`: Analyze market participant performance

Sources: [src/zvt/api/stats.py:39-163](), [src/zvt/api/selector.py:71-220]()

### Statistics Usage Example

Finding top-performing stocks across multiple time periods:

```python
selected, period = get_top_performance_entities_by_periods(
    entity_provider="em",
    data_provider="em",
    target_date=target_date,
    periods=[*range(1, 20)],      # Check performance across 1-19 day periods
    ignore_new_stock=False,
    ignore_st=True,
    entity_ids=filtered_entity_ids,
    entity_type="stock",
    adjust_type=AdjustType.hfq,
    top_count=30,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02,
    return_type=TopType.positive,  # Look for positive performers
)
```

Sources: [src/zvt/factors/top_stocks.py:180-194](), [examples/reports/report_tops.py:30-52]()

## Reporting System

The Reporting System facilitates the creation and distribution of analysis reports based on the insights derived from the Analysis System.

### Report Generation and Distribution

```mermaid
flowchart TD
    subgraph "Analysis Results"
        FactorResults["Factor Results"]
        StockSelections["Stock Selections"]
        PerformanceStats["Performance Statistics"]
    end

    subgraph "Reporting Functions"
        report_targets["report_targets()"]
        report_top_entities["report_top_entities()"]
        inform["inform()"]
    end

    subgraph "Distribution Channels"
        EmailInformer["Email Notifications"]
        EastmoneyGroups["Eastmoney Groups"]
    end

    FactorResults --> report_targets
    StockSelections --> report_targets
    StockSelections --> report_top_entities
    PerformanceStats --> report_top_entities
    
    report_targets --> inform
    report_top_entities --> inform
    
    inform --> EmailInformer
    inform --> EastmoneyGroups
```

Sources: [examples/report_utils.py:23-119](), [examples/report_utils.py:122-226](), [examples/report_utils.py:228-296]()

The reporting workflow typically involves:

1. **Data Analysis**: Calculating factors, selecting stocks, or generating statistics
2. **Report Generation**: Creating reports using `report_targets()` or `report_top_entities()`
3. **Distribution**: Sending reports via email or posting to Eastmoney groups using `inform()`

### Grouping Reports by Tags

Reports can be organized by tags to provide better insights:

```python
# Group stocks by tag for more insightful reports
main_line_hidden_tags = get_main_line_hidden_tags()
sorted_entities = group_stocks_by_tag(
    entities=entities, 
    hidden_tags=main_line_hidden_tags + [special_hidden_tag]
)

# Create structured report sections by tag
msg = ""
for index, (tag, stocks) in enumerate(sorted_entities):
    msg = msg + f"^^^^^^ {tag}[{len(stocks)}/{len(entities)}] ^^^^^^\n"
    msg = msg + "\n".join([f"{stock.name}({stock.code})" for stock in stocks]) + "\n"
```

Sources: [examples/report_utils.py:60-83]()

### Report Usage Example

Generating a report on stocks breaking above their moving averages:

```python
report_targets(
    factor_cls=VolumeUpMaFactor,
    entity_provider="em",
    data_provider="em",
    informer=email_informer,
    em_group="年线股票",
    title="放量突破(半)年线港股",
    entity_type="stockhk",
    em_group_over_write=False,
    filter_by_volume=False,
    adjust_type=AdjustType.hfq,
    start_timestamp="2021-01-01",
    # factor args
    windows=[120, 250],
    over_mode="or",
    up_intervals=60,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.01,
)
```

Sources: [examples/reports/report_vol_up.py:56-74]()

## Time Series Analysis

Time series analysis tools allow for more sophisticated processing of financial data sequences.

### Key Time Series Features

1. **Machine Learning Integration**:
   - Training models on historical price and volume data
   - Predicting future values using trained models

2. **Pattern Recognition**:
   - Identifying chart patterns
   - Detecting trend reversals

3. **Seasonality Analysis**:
   - Detecting cyclical patterns
   - Adjusting for seasonal effects

4. **Volatility Analysis**:
   - Measuring price volatility
   - Identifying volatility regimes

Sources: [README.md:102-111]()

### Time Series Usage Example

Using machine learning to predict stock prices:

```python
# Example from README showing ML application
from zvt.domain import Stock, Stock1dHfqKdata
from zvt.ml import MaStockMLMachine

Stock.record_data(provider="em")
entity_ids = ["stock_sz_000001", "stock_sz_000338", "stock_sh_601318"]
Stock1dHfqKdata.record_data(provider="em", entity_ids=entity_ids, sleeping_time=1)
machine = MaStockMLMachine(entity_ids=["stock_sz_000001"], data_provider="em")
machine.train()
machine.predict()
machine.draw_result(entity_id="stock_sz_000001")
```

Sources: [README.md:102-111]()

## Integration with Other Systems

The Analysis System seamlessly integrates with other ZVT components, enabling a comprehensive financial analysis and trading workflow.

```mermaid
flowchart TD
    subgraph "ZVT Ecosystem"
        DataSystem["Data System"]
        AnalysisSystem["Analysis System"]
        TaggingSystem["Tagging System"]
        TradingSystem["Trading System"]
        ReportingSystem["Reporting System"]
        REST_API["REST API"]
    end
    
    DataSystem -->|"provides data"| AnalysisSystem
    AnalysisSystem -->|"generates signals"| TradingSystem
    AnalysisSystem -->|"categorizes assets"| TaggingSystem
    AnalysisSystem -->|"produces insights"| ReportingSystem
    AnalysisSystem -->|"exposes functionality"| REST_API
    TaggingSystem -->|"enhances selection"| AnalysisSystem
```

Sources: [README.md:26-48](), [src/zvt/zvt_server.py:35-39]()

### Key Integration Points

1. **Data System**: Retrieves financial data required for analysis
2. **Tagging System**: Uses tags to categorize and filter stocks
3. **Trading System**: Uses analysis results to make trading decisions
4. **Reporting System**: Distributes analysis results through reports
5. **REST API**: Exposes analysis capabilities through API endpoints

### REST API Integration

The factor API endpoints expose analysis capabilities:

```python
# API integration in zvt_server.py
app.include_router(factor_router)
```

Sources: [src/zvt/zvt_server.py:36]()

## Scheduled Analysis Tasks

ZVT supports automated analysis through scheduled tasks that run on a predetermined schedule.

```mermaid
flowchart TD
    subgraph "Scheduled Tasks"
        report_vol_up_stocks["report_vol_up_stocks()\n(daily 17:00)"]
        report_vol_up_stockhks["report_vol_up_stockhks()\n(daily 17:30)"]
        report_top_stocks["report_top_stocks()\n(daily 17:00)"]
        report_top_blocks["report_top_blocks()\n(daily 17:30)"]
        report_top_stockhks["report_top_stockhks()\n(daily 17:30)"]
    end
    
    subgraph "Analysis Functions"
        VolumeUpMaFactor["VolumeUpMaFactor"]
        get_top_stocks["get_top_stocks()"]
        get_top_performance_entities_by_periods["get_top_performance_entities_by_periods()"]
    end
    
    subgraph "Report Distribution"
        inform["inform()"]
        EmailInformer["EmailInformer"]
        EastmoneyGroups["Eastmoney Groups"]
    end
    
    report_vol_up_stocks --> get_top_stocks
    report_vol_up_stockhks --> VolumeUpMaFactor
    report_top_stocks --> get_top_stocks
    report_top_blocks --> get_top_performance_entities_by_periods
    report_top_stockhks --> get_top_performance_entities_by_periods
    
    VolumeUpMaFactor --> inform
    get_top_stocks --> inform
    get_top_performance_entities_by_periods --> inform
    
    inform --> EmailInformer
    inform --> EastmoneyGroups
```

Sources: [examples/reports/report_vol_up.py:21-74](), [examples/reports/report_tops.py:21-155](), [src/zvt/tasks/stock_pool_runner.py:115-124]()

### Key Scheduled Tasks

1. **Performance Reports**:
   - `report_top_stocks()`: Reports on top-performing stocks
   - `report_top_blocks()`: Reports on top-performing sectors/concepts

2. **Technical Analysis Reports**:
   - `report_vol_up_stocks()`: Reports on stocks breaking above their moving averages

3. **System Maintenance**:
   - `record_data_and_build_stock_pools()`: Updates data and rebuilds stock pools
   - `calculate_top()`: Updates top stocks for today

Sources: [examples/reports/report_tops.py:21-54](), [examples/reports/report_vol_up.py:21-74](), [src/zvt/tasks/stock_pool_runner.py:115-124](), [src/zvt/tasks/today_shoot_runner.py:22-52]()

## Conclusion

The Analysis System forms the analytical backbone of ZVT, transforming raw financial data into actionable insights through factors, statistical analysis, stock selection, and reporting. By leveraging these capabilities, users can develop sophisticated trading strategies, identify market opportunities, and make data-driven investment decisions.

For information about data collection and management, see [Data System](#2). For details on implementing trading strategies using the analysis results, see [Trading System](#6).

Sources: [README.md:26-48](), [README-cn.md:26-29]()

---

# Page: Factor System

# Factor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [examples/factors/__init__.py](examples/factors/__init__.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



The Factor System is a core component of ZVT's Analysis layer that provides a unified framework for calculating technical and fundamental indicators for financial securities. These computed factors form the foundation for stock selection, technical analysis, and trading strategy development. 

For information about how these factors are used in stock selection, see [Stock Selection](#3.2). For details on trading strategies using factors, see [Trading System](#6).

## Overview of the Factor System

The Factor System transforms raw financial data into actionable insights through a structured calculation model. It bridges the gap between raw data and trading decisions by providing quantifiable metrics that can be used for security selection and strategy development.

```mermaid
flowchart TD
    subgraph "Data Layer"
        DB[(Database)]
        DataAPI["Data API"]
    end

    subgraph "Factor System"
        FactorBase["Factor Base Classes"]
        Transformers["Data Transformers"]
        TechnicalFactors["Technical Factors"]
        FundamentalFactors["Fundamental Factors"]
        CustomFactors["Custom Factors"]
    end

    subgraph "Usage"
        StockSelection["Stock Selection"]
        SignalGeneration["Signal Generation"]
        PerformanceEvaluation["Performance Evaluation"]
    end

    DB --> DataAPI
    DataAPI --> FactorBase
    FactorBase --> TechnicalFactors & FundamentalFactors & CustomFactors
    Transformers --> TechnicalFactors & FundamentalFactors & CustomFactors
    TechnicalFactors & FundamentalFactors & CustomFactors --> StockSelection & SignalGeneration & PerformanceEvaluation
```

Sources: [README.md:522-608]()

## Two-Dimensional Index Multi-Entity Calculation Model

The core of the Factor System is its two-dimensional index multi-entity calculation model, which allows for efficient computation of factors across multiple securities and time periods simultaneously.

```mermaid
flowchart LR
    subgraph "Raw Data (data_df)"
        DataDF["DataFrame with\nentity_id and timestamp\nas multi-index"]
    end

    subgraph "Transformation (via transformer)"
        Transform["Apply calculations\n(e.g., MACD, RSI)"]
    end

    subgraph "Factor Data (factor_df)"
        FactorDF["Original data +\nCalculated factors"]
    end

    subgraph "Results (result_df)"
        ResultDF["Boolean signals or\nscores for each entity\nat each timestamp"]
    end

    DataDF --> Transform
    Transform --> FactorDF
    FactorDF --> ResultDF
```

Sources: [README.md:542-572]()

### Data Structure

The Factor System uses pandas DataFrames with multi-level indexes to organize and process data:

1. **data_df**: Raw data from database with entity_id and timestamp as multi-index
2. **factor_df**: Transformed data with additional calculated columns
3. **result_df**: Final results, typically containing filter_result (boolean) or score_result (0-1) columns

Example structure of factor_df:

```
entity_id       timestamp  level   high  id        entity_id   open    low  timestamp  close  diff       dea      macd
stock_sh_601318 2019-01-02  1d    54.91  stock_sh_601318_2019-01-02  stock_sh_601318  54.78  53.70 2019-01-02  53.94  NaN       NaN       NaN
                2019-01-03  1d    55.06  stock_sh_601318_2019-01-03  stock_sh_601318  53.91  53.82 2019-01-03  54.42  NaN       NaN       NaN
```

Example structure of result_df:

```
entity_id       timestamp  filter_result
stock_sh_601318 2019-01-02  False
                2019-01-03  False
```

Sources: [README.md:534-599]()

## Factor System Components

The Factor System consists of several key components that work together to transform raw data into actionable insights.

```mermaid
classDiagram
    class Factor {
        +data_df: DataFrame
        +factor_df: DataFrame
        +result_df: DataFrame
        +get_targets()
        +run()
    }
    
    class Transformer {
        +transform(df: DataFrame)
    }
    
    class TechnicalFactor {
        +compute_factors()
    }
    
    class FundamentalFactor {
        +compute_factors()
    }
    
    class MacdTransformer {
        +transform(df: DataFrame)
    }
    
    class BullFactor {
        +compute_result()
    }
    
    class VolumeUpMaFactor {
        +compute_result()
    }
    
    Factor <|-- TechnicalFactor
    Factor <|-- FundamentalFactor
    TechnicalFactor <|-- BullFactor
    TechnicalFactor <|-- VolumeUpMaFactor
    Transformer <|-- MacdTransformer
    Factor --> Transformer: uses
```

Sources: [README.md:528-531](), [src/zvt/factors/top_stocks.py:84-97]()

### Base Classes

The Factor System provides base classes that define the core functionality:

- **Factor**: The base class for all factors, providing the fundamental structure and methods
- **Transformer**: Interface for transforming raw data into calculated factors

### Transformers

Transformers are responsible for converting raw data into calculated factors. They implement specific calculations and add the results as new columns to the DataFrame.

Example of creating a factor with a transformer:

```python
from zvt.factors import *
factor = BullFactor(
    codes=['000338','601318'],
    start_timestamp='2019-01-01',
    end_timestamp='2019-06-10', 
    transformer=MacdTransformer(count_live_dead=True)
)
```

Sources: [README.md:528-531](), [README.md:539-541]()

## Technical Factors

Technical factors analyze price, volume, and other market data to identify patterns and generate signals. These factors are commonly used for technical analysis and momentum-based strategies.

### Common Technical Factors

- **BullFactor**: Identifies bullish patterns in stock prices
- **VolumeUpMaFactor**: Detects volume increases above moving averages
- **MacdFactor**: Implements the Moving Average Convergence Divergence indicator

Example of VolumeUpMaFactor from top_stocks.py:

```python
factor = VolumeUpMaFactor(
    entity_schema=Stock,
    entity_provider=provider,
    provider=provider,
    entity_ids=current_entity_pool,
    start_timestamp=date_time_by_interval(target_date, -600),
    end_timestamp=target_date,
    adjust_type=AdjustType.hfq,
    windows=[120, 250],
    over_mode="or",
    up_intervals=60,
    turnover_threshold=turnover_threshold,
    turnover_rate_threshold=turnover_rate_threshold,
)
```

This factor identifies stocks with volume increases above their 120-day or 250-day moving averages in the last 60 days, with turnover and turnover rate above specified thresholds.

Sources: [src/zvt/factors/top_stocks.py:84-97]()

## Fundamental Factors

Fundamental factors analyze financial statement data, valuation metrics, and other fundamental indicators to assess a company's financial health and intrinsic value.

While not explicitly shown in the provided code snippets, the system likely supports fundamental factors such as:

- Price-to-Earnings (P/E) ratios
- Revenue and earnings growth rates
- Return on Equity (ROE)
- Debt-to-Equity ratios

## Using the Factor System

The Factor System can be used for various purposes in the ZVT framework.

```mermaid
flowchart TD
    subgraph "Factor Creation"
        FC1["Define Factor Parameters"]
        FC2["Instantiate Factor"]
        FC3["Run Calculations"]
    end

    subgraph "Stock Selection"
        SS1["Get Targets"]
        SS2["Filter by Criteria"]
    end

    subgraph "Strategy Integration"
        SI1["Generate Buy/Sell Signals"]
        SI2["Incorporate in Trading Strategy"]
    end

    FC1 --> FC2
    FC2 --> FC3
    FC3 --> SS1
    SS1 --> SS2
    SS2 --> SI1
    SI1 --> SI2
```

Sources: [README.md:604-608](), [src/zvt/factors/top_stocks.py:99-100]()

### Creating and Running Factors

To create and run a factor:

1. Import the necessary factor classes
2. Instantiate a factor with appropriate parameters (entity IDs, time range, etc.)
3. Access the factor's properties (data_df, factor_df, result_df) for analysis

### Getting Targets from Factors

Factors can generate target entities that meet specified criteria using the `get_targets()` method:

```python
stocks = factor.get_targets(timestamp=target_date, target_type=TargetType.positive)
```

This retrieves entities that have positive signals at the specified timestamp.

Sources: [src/zvt/factors/top_stocks.py:99-100]()

### Integration with Stock Selection

The Factor System integrates with the Stock Selection system to identify securities that meet specific criteria.

Example from top_stocks.py:

```python
small_vol_up_stocks = get_vol_up_stocks(
    target_date=target_date, provider=provider, stock_type="small", entity_ids=entity_ids
)
```

This function uses VolumeUpMaFactor to identify small-cap stocks with significant volume increases.

Sources: [src/zvt/factors/top_stocks.py:219-223]()

### Integration with Trading Strategies

Factors are also used in trading strategies to generate buy and sell signals:

```python
self.trade_the_targets(
    due_timestamp=timestamp, 
    happen_timestamp=timestamp,
    long_selected=set(long_df['entity_id'].to_list()),
    short_selected=set(short_df['entity_id'].to_list())
)
```

This executes trades based on the selected entities from factor analysis.

Sources: [README.md:500-514]()

## Example: Computing Top Stocks

The `compute_top_stocks()` function demonstrates how the Factor System is used to identify top-performing stocks based on various criteria.

```python
def compute_top_stocks(provider="em", start="2024-01-01"):
    # Get top short-term performers
    short_selected, short_period = get_top_performance_entities_by_periods(
        entity_provider=provider,
        data_provider=provider,
        target_date=target_date,
        periods=[*range(1, 20)],
        # Additional parameters...
    )
    
    # Get top long-term performers
    long_selected, long_period = get_top_performance_entities_by_periods(
        entity_provider=provider,
        data_provider=provider,
        target_date=target_date,
        periods=[*range(long_period_start, long_period_start + 30)],
        # Additional parameters...
    )
    
    # Get stocks with volume breakouts
    small_vol_up_stocks = get_vol_up_stocks(
        target_date=target_date, provider=provider, stock_type="small", entity_ids=entity_ids
    )
    
    big_vol_up_stocks = get_vol_up_stocks(
        target_date=target_date, provider=provider, stock_type="big", entity_ids=entity_ids
    )
    
    # Store results
    # ...
```

This function:
1. Identifies top performers in the short term (1-20 days)
2. Identifies top performers in the longer term
3. Identifies small-cap and large-cap stocks with volume breakouts
4. Stores the results for later use

Sources: [src/zvt/factors/top_stocks.py:154-236]()

## Extending the Factor System

The Factor System is designed to be extensible, allowing users to create custom factors for specific analysis needs.

To create a custom factor:

1. Extend one of the base factor classes (Factor, TechnicalFactor, etc.)
2. Implement the `compute_result()` method to define how the factor calculates results
3. Optionally create a custom transformer if needed

For more information on creating custom factors, see [Custom Factor Development](#9.2).

## Conclusion

The Factor System is a powerful component of ZVT that enables sophisticated financial analysis through a flexible and extensible framework. By providing a standardized way to calculate and use factors, it forms the foundation for stock selection, signal generation, and trading strategy development.

The two-dimensional index multi-entity calculation model allows for efficient processing of time series data across multiple securities, making it suitable for analyzing large datasets of financial information.

---

# Page: Stock Selection

# Stock Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/normal_data.png](docs/source/_static/normal_data.png)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_bull.py](examples/reports/report_bull.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/requirements.txt](examples/requirements.txt)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py](src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)

</details>



This page documents the stock selection mechanisms in ZVT, which allow users to filter and identify trading opportunities based on various criteria including performance metrics, technical indicators, market capitalization, and trading activity. The stock selection system is a key component that bridges the data layer with higher-level components like reporting and trading strategies.

For information about the Factor System that powers some selection mechanisms, see [Factor System](#3.1).

## Overview

Stock selection in ZVT refers to the process of filtering and selecting stocks based on specific criteria to identify potential trading opportunities. The selection system is designed to be flexible, allowing users to combine different criteria to create sophisticated selection strategies.

### Stock Selection Architecture

```mermaid
graph TD
    subgraph "Data Sources"
        DB[(SQLite Database)]
        DataAPI[Data API]
    end

    subgraph "Selection System"
        BasicFiltering["Basic Filtering"]
        MarketCapSelection["Market Cap Selection"]
        PerformanceSelection["Performance Selection"]
        VolumeSelection["Volume Selection"]
        FactorSelection["Factor-based Selection"]
        SpecialEventSelection["Special Event Selection"]
    end

    subgraph "Selection APIs"
        get_entity_ids_by_filter["get_entity_ids_by_filter()"]
        get_entity_list_by_cap["get_entity_list_by_cap()"]
        get_top_performance_entities["get_top_performance_entities()"]
        get_top_volume_entities["get_top_volume_entities()"]
        factor_get_targets["factor.get_targets()"]
        get_limit_up_stocks["get_limit_up_stocks()"]
    end

    subgraph "Application"
        Reporting["Reporting System"]
        Trading["Trading Strategies"]
        Tagging["Stock Tagging"]
    end

    DB --> DataAPI
    DataAPI --> BasicFiltering & MarketCapSelection & PerformanceSelection & VolumeSelection & FactorSelection & SpecialEventSelection
    
    BasicFiltering --> get_entity_ids_by_filter
    MarketCapSelection --> get_entity_list_by_cap
    PerformanceSelection --> get_top_performance_entities
    VolumeSelection --> get_top_volume_entities
    FactorSelection --> factor_get_targets
    SpecialEventSelection --> get_limit_up_stocks
    
    get_entity_ids_by_filter & get_entity_list_by_cap & get_top_performance_entities & get_top_volume_entities & factor_get_targets & get_limit_up_stocks --> Reporting & Trading & Tagging
```

Sources: [src/zvt/api/selector.py](), [src/zvt/api/stats.py](), [examples/report_utils.py]()

## Stock Selection Mechanisms

ZVT provides several mechanisms for selecting stocks based on different criteria:

### 1. Basic Filtering

The most fundamental selection mechanism allows filtering stocks based on basic criteria such as listing status, stock type, and exchange.

```python
# Example: Get normal stock IDs (ignoring delisted and ST stocks)
normal_stock_ids = get_entity_ids_by_filter(
    provider="em", 
    ignore_delist=True, 
    ignore_st=True, 
    ignore_new_stock=False
)
```

The `get_entity_ids_by_filter()` function in [src/zvt/api/selector.py:29-62]() provides filters for:
- Delisted stocks (`ignore_delist`)
- Special Treatment stocks (`ignore_st`)
- Newly listed stocks (`ignore_new_stock`)
- Beijing exchange stocks (`ignore_bj`)

Sources: [src/zvt/api/selector.py]()

### 2. Market Cap-Based Selection

ZVT provides functions to select stocks based on market capitalization categories:

| Function | Market Cap Range | Description |
|----------|------------------|-------------|
| `get_big_cap_stock()` | > 50 billion | Large-cap stocks |
| `get_middle_cap_stock()` | 15-50 billion | Mid-cap stocks |
| `get_small_cap_stock()` | 4-15 billion | Small-cap stocks |
| `get_mini_cap_stock()` | < 4 billion | Micro-cap stocks |
| `get_mini_and_small_stock()` | < 15 billion | Micro and small-cap stocks |
| `get_middle_and_big_stock()` | > 15 billion | Mid and large-cap stocks |

All these functions rely on the underlying `get_entity_list_by_cap()` function, which calculates market cap as:
```
market_cap = turnover / turnover_rate
```

Sources: [src/zvt/api/selector.py:223-290]()

### 3. Performance-Based Selection

Performance-based selection identifies stocks with strong or weak performance over specified time periods.

#### Performance Selection Architecture

```mermaid
graph TD
    subgraph "Performance Selection"
        get_top_performance_entities_by_periods["get_top_performance_entities_by_periods()"]
        get_top_performance_entities["get_top_performance_entities()"]
        get_top_entities["get_top_entities()"]
        TopType["TopType Enum (positive/negative)"]
    end

    subgraph "Reporting"
        report_top_entities["report_top_entities()"]
    end

    get_top_performance_entities_by_periods --> get_top_performance_entities
    get_top_performance_entities --> get_top_entities
    TopType --> get_top_entities
    get_top_performance_entities_by_periods --> report_top_entities
```

Sources: [src/zvt/api/stats.py:62-160](), [examples/report_utils.py:228-295]()

The key function `get_top_performance_entities_by_periods()` supports:
- Selection across multiple time periods
- Filtering by turnover and turnover rate
- Return of positive (best performers) or negative (worst performers) results

Example:
```python
# Get top-performing stocks over periods of 1-20 days
selected, real_period = get_top_performance_entities_by_periods(
    entity_provider="em",
    data_provider="em",
    periods=range(1, 21),
    ignore_new_stock=True,
    ignore_st=True,
    entity_type="stock",
    top_count=30,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02,
    return_type=TopType.positive
)
```

Sources: [src/zvt/api/stats.py](), [examples/reports/report_tops.py]()

### 4. Volume-Based Selection

Volume-based selection identifies stocks with high trading activity, which can indicate potential breakouts or significant market interest.

The primary functions are:
- `get_top_volume_entities()`: Select entities with the highest trading volume
- `get_top_turnover_rate_entities()`: Select entities with the highest turnover rate

Example:
```python
# Get high volume stocks (top 40%)
vol_df = get_top_volume_entities(
    entity_type="stock",
    start_timestamp=date_time_by_interval(target_date, -30),
    end_timestamp=target_date,
    adjust_type=adjust_type,
    pct=0.4,
    data_provider=data_provider
)
```

Sources: [src/zvt/api/stats.py:357-428]()

### 5. Factor-Based Selection

Factor-based selection uses technical or fundamental factors to identify stocks that meet specific criteria. Factors implement a `get_targets()` method that returns entity IDs meeting the factor criteria.

Example from [examples/report_utils.py:122-226]():
```python
def report_targets(
    factor_cls: Type[Factor],
    entity_provider,
    data_provider,
    title,
    entity_type="stock",
    informer: EmailInformer = None,
    em_group=None,
    em_group_over_write=True,
    em_group_over_write_tag=False,
    filter_by_volume=True,
    adjust_type=None,
    start_timestamp="2019-01-01",
    **factor_kv,
):
    # Add the factor
    tech_factor = factor_cls(
        entity_schema=entity_schema,
        entity_provider=entity_provider,
        provider=data_provider,
        entity_ids=current_entity_pool,
        start_timestamp=start_timestamp,
        end_timestamp=target_date,
        adjust_type=adjust_type,
        **factor_kv,
    )

    # Get targets that meet the factor criteria
    long_stocks = tech_factor.get_targets(
        timestamp=target_date, 
        target_type=TargetType.positive
    )
```

Sources: [examples/report_utils.py](), [examples/reports/report_bull.py]()

### 6. Special Event Selection

Special event selection identifies stocks based on specific market events, such as limit-up days or sharp price movements.

Key functions include:
- `get_limit_up_stocks()`: Get stocks that hit the limit up on a given day
- `get_limit_down_stocks()`: Get stocks that hit the limit down on a given day
- `get_shoot_today()`: Get stocks with sharp price movements in a short interval

Sources: [src/zvt/api/selector.py:65-376]()

## Selection Reporting Integration

ZVT integrates stock selection with a reporting system to generate and distribute reports on selected stocks.

### Selection to Reporting Flow

```mermaid
sequenceDiagram
    participant User
    participant Selection as "Stock Selection"
    participant Reporter as "report_targets()/report_top_entities()"
    participant Inform as "inform()"
    participant Email as "EmailInformer"
    participant EM as "Eastmoney Groups"

    User->>Selection: Select stock entities
    Selection-->>User: Return entity_ids
    User->>Reporter: Pass entity_ids for reporting
    Reporter->>Inform: Pass entity_ids, title, metadata
    Inform->>Selection: Get entity details
    Selection-->>Inform: Return entity details
    
    Inform->>Inform: Group stocks by tag (optional)
    Inform->>Email: send_message(report)
    Inform->>EM: add_to_eastmoney(codes)
    
    Email-->>User: Email notification
    EM-->>User: Eastmoney group update
```

Sources: [examples/report_utils.py:23-119](), [examples/report_utils.py:122-226](), [examples/report_utils.py:228-295]()

Two main reporting functions:

1. `report_targets()`: Reports targets selected by a factor
   - Uses a factor to select stocks based on technical or fundamental criteria
   - Reports the selected stocks via email and/or Eastmoney groups

2. `report_top_entities()`: Reports top-performing entities
   - Uses performance metrics to identify top entities
   - Supports selection across multiple time periods
   - Reports the selected entities via email and/or Eastmoney groups

Both functions use the `inform()` utility, which:
- Groups stocks by tag (optional)
- Sends reports via email
- Adds selected stocks to Eastmoney groups

Sources: [examples/report_utils.py]()

## Example Use Cases

### 1. Reporting Top Performing Stocks

The [examples/reports/report_tops.py]() file demonstrates how to report top-performing stocks over different time periods:

```python
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_top_stocks():
    provider = "em"
    entity_type = "stock"
    target_date = get_latest_kdata_date(provider=provider, entity_type=entity_type, adjust_type=AdjustType.hfq)
    
    # Get short-term top performers
    selected = get_top_stocks(target_date=target_date, return_type="short")
    inform(
        email_informer,
        entity_ids=selected,
        target_date=target_date,
        title=f"stock 短期最强({len(selected)})",
        entity_provider=provider,
        entity_type=entity_type,
        em_group="短期最强",
        em_group_over_write=True,
        em_group_over_write_tag=True,
    )
    
    # Get long-term top performers
    selected = get_top_stocks(target_date=target_date, return_type="long")
    inform(
        email_informer,
        entity_ids=selected,
        target_date=target_date,
        title=f"stock 中期最强({len(selected)})",
        entity_provider=provider,
        entity_type=entity_type,
        em_group="中期最强",
        em_group_over_write=True,
        em_group_over_write_tag=False,
    )
```

Sources: [examples/reports/report_tops.py:21-52]()

### 2. Reporting Volume Breakout Stocks

The [examples/reports/report_vol_up.py]() file demonstrates how to identify and report stocks that have broken out with high volume:

```python
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_vol_up_stocks():
    provider = "em"
    entity_type = "stock"
    target_date = get_latest_kdata_date(provider=provider, entity_type=entity_type, adjust_type=AdjustType.hfq)
    
    # Small cap volume breakout stocks
    selected = get_top_stocks(target_date=target_date, return_type="small_vol_up")
    inform(
        email_informer,
        entity_ids=selected,
        target_date=target_date,
        title=f"stock 放量突破(半)年线小市值股票({len(selected)})",
        entity_provider=provider,
        entity_type=entity_type,
        em_group="年线股票",
        em_group_over_write=True,
        em_group_over_write_tag=False,
    )
    
    # Large cap volume breakout stocks
    selected = get_top_stocks(target_date=target_date, return_type="big_vol_up")
    inform(
        email_informer,
        entity_ids=selected,
        target_date=target_date,
        title=f"stock 放量突破(半)年线大市值股票({len(selected)})",
        entity_provider=provider,
        entity_type=entity_type,
        em_group="年线股票",
        em_group_over_write=False,
        em_group_over_write_tag=False,
    )
```

Sources: [examples/reports/report_vol_up.py:21-51]()

### 3. Reporting Bull Stocks

The [examples/reports/report_bull.py]() file demonstrates how to identify and report stocks with bullish technical patterns:

```python
@sched.scheduled_job("cron", hour=18, minute=0, day_of_week="mon-fri")
def report_bull():
    target_date = get_latest_kdata_date(entity_type="stock", adjust_type=AdjustType.hfq, provider="em")
    
    # Filter by market cap
    entity_ids = get_middle_and_big_stock(timestamp=target_date)
    
    # Use BullAndUpFactor to select stocks
    report_targets(
        factor_cls=BullAndUpFactor,
        entity_provider="em",
        data_provider="em",
        title="bull股票",
        entity_type="stock",
        informer=email_informer,
        em_group="bull股票",
        em_group_over_write=False,
        filter_by_volume=False,
        adjust_type=AdjustType.hfq,
        start_timestamp="2019-01-01",
        turnover_threshold=300000000,
        turnover_rate_threshold=0.02,
        entity_ids=entity_ids,
    )
```

Sources: [examples/reports/report_bull.py:20-40]()

## Common Selection Parameters

The following table summarizes common parameters used in stock selection functions:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `provider` / `data_provider` | Data provider (e.g., "em", "jq") | "em" |
| `entity_type` | Type of entity (e.g., "stock", "block") | "stock" |
| `entity_ids` | Specific entity IDs to filter | None |
| `ignore_delist` | Ignore delisted stocks | True |
| `ignore_st` | Ignore Special Treatment stocks | True |
| `ignore_new_stock` | Ignore newly listed stocks | False |
| `turnover_threshold` | Minimum turnover to consider | 100000000 |
| `turnover_rate_threshold` | Minimum turnover rate to consider | 0.02 |
| `adjust_type` | Price adjustment type (hfq, qfq) | None (auto) |
| `top_count` | Number of top entities to return | 30 |
| `return_type` | Type of results (TopType.positive/negative) | TopType.positive |

Sources: [src/zvt/api/selector.py](), [src/zvt/api/stats.py](), [examples/report_utils.py]()

## Conclusion

ZVT provides a comprehensive stock selection system that allows users to identify trading opportunities based on various criteria. The selection mechanisms are flexible and can be combined to create sophisticated selection strategies. The integration with the reporting system makes it easy to generate and distribute reports on selected stocks.

For extending the selection system with custom factors, see [Factor System](#3.1).

---

# Page: Performance Statistics

# Performance Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)
- [tests/factors/test_algorithm.py](tests/factors/test_algorithm.py)

</details>



## Purpose and Scope

The Performance Statistics module in ZVT provides tools for calculating and analyzing the performance of financial instruments over different time periods. It enables users to identify top-performing entities based on metrics like price change, trading volume, and turnover rate. This module is a critical component of the Analysis System, serving as the foundation for stock selection, reporting, and decision-making processes in trading strategies.

Sources: [src/zvt/api/stats.py:2-26]()

## Core Components

```mermaid
flowchart TD
    subgraph "Performance Statistics API"
        WindowMethod["WindowMethod Enum"]
        TopType["TopType Enum"]
        TopEntities["get_top_entities()"]
        PerfEntities["get_top_performance_entities()"]
        VolEntities["get_top_volume_entities()"]
        TurnoverEntities["get_top_turnover_rate_entities()"]
        PerformanceStats["get_performance_stats()"]
        PerformanceByPeriods["get_top_performance_entities_by_periods()"]
    end

    subgraph "Data Access Layer"
        KdataAPI["get_kdata_schema()"]
        EntityAPI["get_entity_schema()"]
        QueryAPI["query_data()"]
        FilterAPI["get_entity_ids_by_filter()"]
    end

    subgraph "Reporting Integration"
        ReportTopEntities["report_top_entities()"]
        ReportTargets["report_targets()"]
        Inform["inform()"]
    end

    TopEntities --> QueryAPI
    PerfEntities --> TopEntities
    VolEntities --> TopEntities
    TurnoverEntities --> TopEntities
    
    PerformanceByPeriods --> PerfEntities
    PerformanceByPeriods --> FilterAPI
    PerformanceStats --> TopEntities
    
    ReportTopEntities --> PerformanceByPeriods
    ReportTargets --> Inform
    PerformanceByPeriods --> Inform
```

Sources: 
- [src/zvt/api/stats.py:28-38]()
- [src/zvt/api/stats.py:432-525]()
- [examples/report_utils.py:228-289]()

### Calculation Methods

The module provides two key enums that define how performance statistics are calculated:

1. **WindowMethod**: Defines how values are aggregated over a time period:
   - `change`: Calculates percentage change between the first and last value
   - `avg`: Calculates the average value over the period
   - `sum`: Calculates the sum of values over the period

2. **TopType**: Defines the direction of sorting:
   - `positive`: Returns top performers (highest values first)
   - `negative`: Returns worst performers (lowest values first)

Sources: [src/zvt/api/stats.py:28-38]()

## Performance Analysis Workflow

```mermaid
flowchart LR
    RawData["Financial Data"]
    FilterEntities["Filter Entities"]
    CalculateMetrics["Calculate Performance Metrics"]
    SortEntities["Sort Entities"]
    SelectTop["Select Top Entities"]
    GenerateReport["Generate Report"]

    RawData --> FilterEntities
    FilterEntities --> CalculateMetrics
    CalculateMetrics --> SortEntities
    SortEntities --> SelectTop
    SelectTop --> GenerateReport
    
    subgraph "Filtering Options"
        TurnoverFilter["Turnover Threshold"]
        TurnoverRateFilter["Turnover Rate Threshold"]
        EntityTypeFilter["Entity Type"]
        TimeRangeFilter["Time Range"]
    end
    
    TurnoverFilter -.-> FilterEntities
    TurnoverRateFilter -.-> FilterEntities
    EntityTypeFilter -.-> FilterEntities
    TimeRangeFilter -.-> FilterEntities
```

Sources:
- [src/zvt/api/stats.py:62-160]()
- [src/zvt/api/stats.py:163-212]()

## Key Functions

### Entity Selection Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `get_top_entities` | Base function for selecting top entities based on a metric | `data_schema`, `column`, `method`, `pct`, `return_type` |
| `get_top_performance_entities` | Select entities based on price performance | `entity_type`, `start_timestamp`, `end_timestamp`, `pct` |
| `get_top_volume_entities` | Select entities based on trading volume | `entity_type`, `pct`, `threshold` |
| `get_top_turnover_rate_entities` | Select entities based on turnover rate | `entity_type`, `pct`, `threshold` |
| `get_top_performance_entities_by_periods` | Select entities over multiple time periods | `periods`, `top_count`, `turnover_threshold` |

Sources:
- [src/zvt/api/stats.py:432-525]() 
- [src/zvt/api/stats.py:163-212]()
- [src/zvt/api/stats.py:357-392]()
- [src/zvt/api/stats.py:394-428]()
- [src/zvt/api/stats.py:62-160]()

### Performance Statistics Functions

| Function | Purpose |
|----------|---------|
| `get_performance_stats` | Calculate performance distribution statistics across different ranges |
| `get_performance_stats_by_month` | Calculate monthly performance statistics |
| `get_performance` | Get performance for specific entities |
| `get_change_ratio` | Calculate the ratio of positive to negative changers |

Sources:
- [src/zvt/api/stats.py:323-354]()
- [src/zvt/api/stats.py:296-320]()
- [src/zvt/api/stats.py:270-293]()
- [src/zvt/api/stats.py:559-577]()

## Implementation Details

### Top Entity Selection

The `get_top_entities` function is the core function for selecting top-performing entities. It:

1. Queries data for the specified schema, column, and time range
2. Groups data by entity_id
3. Applies the appropriate calculation method (change, avg, or sum)
4. Sorts entities based on the calculated metric
5. Returns the top percentage of entities as specified by the `pct` parameter

```python
# Example simplified implementation logic
def get_top_entities(data_schema, column, method, pct, return_type):
    # Query data
    all_df = data_schema.query_data(columns=["entity_id", column])
    
    # Group by entity_id
    g = all_df.groupby("entity_id")
    
    # Apply calculation method to each group
    if method == WindowMethod.change:
        metric = (end_value - start_value) / start_value
    elif method == WindowMethod.avg:
        metric = average_value
    elif method == WindowMethod.sum:
        metric = sum_of_values
    
    # Sort and select top entities
    if return_type == TopType.positive:
        top_entities = sort_descending(entities_with_metrics)[:top_count]
    else:
        top_entities = sort_ascending(entities_with_metrics)[:top_count]
        
    return top_entities
```

Sources: [src/zvt/api/stats.py:432-525]()

### Filtering Entities

The `get_top_performance_entities_by_periods` function demonstrates how entities are filtered:

1. Get entity IDs based on provider, entity type, and other filters
2. Apply additional filters like turnover threshold and turnover rate threshold
3. For each period, calculate the top performers
4. Combine the results from all periods

This approach identifies entities that consistently perform well across different time frames.

Sources: [src/zvt/api/stats.py:62-160]()

## Integration with Reporting System

The performance statistics module integrates with the reporting system through functions like:

1. `report_top_entities`: Reports top-performing entities based on performance metrics
2. `report_targets`: Reports targets identified by a factor based on performance

```mermaid
flowchart TD
    subgraph "Performance Statistics"
        GetTopPerformance["get_top_performance_entities_by_periods()"]
    end
    
    subgraph "Reporting System"
        ReportTopEntities["report_top_entities()"]
        Inform["inform()"]
        EmailInformer["EmailInformer"]
        EastmoneyGroups["Eastmoney Groups"]
    end
    
    GetTopPerformance --> ReportTopEntities
    ReportTopEntities --> Inform
    Inform --> EmailInformer
    Inform --> EastmoneyGroups
```

Sources:
- [examples/report_utils.py:122-225]()
- [examples/report_utils.py:228-295]()
- [examples/reports/report_tops.py:22-52]()

## Example Usage

### Reporting Top Stocks

The following example shows how to use the performance statistics system to report top-performing stocks:

```python
# Get top short-term performing stocks
report_top_entities(
    entity_type="stock",
    entity_provider="em",
    data_provider="em", 
    periods=[*range(1, 15)],  # Short-term periods (1-14 days)
    ignore_new_stock=True,
    ignore_st=True,
    adjust_type=None,
    top_count=10,
    turnover_threshold=100000000,  # Minimum turnover (100M)
    turnover_rate_threshold=0.01,  # Minimum turnover rate (1%)
    informer=email_informer,
    em_group="短期最强",
    title="短期最强",
    return_type=TopType.positive
)
```

Sources: [examples/reports/report_tops.py:77-94]()

### Finding Stocks with Volume Breakouts

The following example shows how to identify stocks with significant volume increases:

```python
# Get stocks with volume breakouts
selected = get_top_stocks(target_date=target_date, return_type="vol_up")

inform(
    email_informer,
    entity_ids=selected,
    target_date=target_date,
    title=f"stock 放量突破(半)年线股票({len(selected)})",
    entity_provider=provider,
    entity_type=entity_type,
    em_group="年线股票",
    em_group_over_write=True
)
```

Sources: [examples/reports/report_vol_up.py:21-51]()

## Performance Visualization

Performance statistics can be visualized to provide insights into market trends. The `get_performance_stats` and `get_performance_stats_by_month` functions provide data suitable for visualization, showing how different assets perform within specified performance ranges.

```python
# Example of performance statistics visualization data
performance_ranges = [(-1, -0.5), (-0.5, -0.2), (-0.2, 0), (0, 0.2), (0.2, 0.5), (0.5, 1), (1, 1000)]
stats = get_performance_stats(
    entity_type="stock",
    start_timestamp=start_date,
    end_timestamp=end_date,
    changes=performance_ranges
)
# Result: {
#   "pct_-1_-0.5": 25,    # 25 stocks declined 50-100%
#   "pct_-0.5_-0.2": 120, # 120 stocks declined 20-50%
#   "pct_-0.2_0": 150,    # 150 stocks declined 0-20%
#   "pct_0_0.2": 200,     # 200 stocks gained 0-20%
#   "pct_0.2_0.5": 100,   # 100 stocks gained 20-50%
#   "pct_0.5_1": 50,      # 50 stocks gained 50-100%
#   "pct_1_1000": 10      # 10 stocks gained >100%
# }
```

Sources: [src/zvt/api/stats.py:323-354]()

## Conclusion

The Performance Statistics module provides a comprehensive set of tools for analyzing the performance of financial instruments. By leveraging these tools, users can identify top-performing entities, analyze performance across different time frames, and generate reports for decision-making. The module's integration with the reporting system enables automated dissemination of performance insights through email and other channels.

---

# Page: Time Series Analysis

# Time Series Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/factors/test_algorithm.py](tests/factors/test_algorithm.py)

</details>



This document describes the time series analysis utilities in the ZVT framework. These utilities provide tools for analyzing financial time series data, manipulating time ranges, and working with temporal data patterns. For information about factor calculations based on time series data, see [Factor System](#3.1); for statistical performance measurements, see [Performance Statistics](#3.3).

## Overview

Time series analysis in ZVT provides core algorithms for manipulating and analyzing temporal ranges, which is essential when working with financial data that has specific time dimensions. These utilities help in identifying patterns, intersections, and relationships between different time periods in financial data.

```mermaid
flowchart LR
    subgraph "Financial Data"
        TimeSeriesData["Time Series Data"]
    end

    subgraph "Time Series Analysis Components"
        RangeManipulation["Range Manipulation Utilities"]
        TimeSeriesPatterns["Time Series Pattern Recognition"]
        DistanceCalculation["Distance Calculation"]
    end

    subgraph "Applications"
        TechnicalAnalysis["Technical Analysis"]
        PatternRecognition["Pattern Recognition"]
        EventDetection["Event Detection"]
    end

    TimeSeriesData --> RangeManipulation
    TimeSeriesData --> TimeSeriesPatterns
    TimeSeriesData --> DistanceCalculation
    
    RangeManipulation & TimeSeriesPatterns & DistanceCalculation --> TechnicalAnalysis
    RangeManipulation & TimeSeriesPatterns --> PatternRecognition
    DistanceCalculation & TimeSeriesPatterns --> EventDetection
```

Sources: [tests/factors/test_algorithm.py](tests/factors/test_algorithm.py)

## Range Manipulation Utilities

ZVT provides a set of functions for manipulating and analyzing ranges, which are particularly useful for time series analysis. These functions are defined in the `algorithm` module and operate on range tuples in the form of `(start, end)`.

### Core Range Functions

The following table summarizes the key range manipulation functions:

| Function | Description | Use Case |
|---|---|---|
| `point_in_range(point, range)` | Checks if a point is within a given range | Verifying if a timestamp falls within a specific period |
| `intersect(range1, range2)` | Finds the intersection between two ranges | Finding overlap between two time periods |
| `intersect_ranges(ranges)` | Finds the common intersection among multiple ranges | Identifying time periods common to multiple events |
| `combine(range1, range2)` | Combines two ranges if they overlap or are adjacent | Merging related time periods |
| `distance(range1, range2, use_max=False)` | Calculates the normalized distance between ranges | Measuring similarity between time periods |

Sources: [tests/factors/test_algorithm.py](tests/factors/test_algorithm.py)

### Range Operations Visualization

```mermaid
graph TD
    subgraph "Original Ranges"
        Range1["Range 1 (1,4)"]
        Range2["Range 2 (2,6)"]
        Range3["Range 3 (5,8)"]
    end
    
    subgraph "Range Operations"
        Intersect["Intersect(Range1, Range2) = (2,4)"]
        Combine["Combine(Range1, Range2) = (1,6)"]
        IntersectRanges["IntersectRanges([Range1, Range2, Range3]) = None"]
        PointCheck1["PointInRange(3, Range1) = True"]
        PointCheck2["PointInRange(7, Range1) = False"]
        Distance["Distance(Range1, Range2) = Normalized difference"]
    end
    
    Range1 --> Intersect
    Range2 --> Intersect
    
    Range1 --> Combine
    Range2 --> Combine
    
    Range1 --> IntersectRanges
    Range2 --> IntersectRanges
    Range3 --> IntersectRanges
    
    Range1 --> PointCheck1
    Range1 --> PointCheck2
    
    Range1 --> Distance
    Range2 --> Distance
```

Sources: [tests/factors/test_algorithm.py](tests/factors/test_algorithm.py)

## Implementation Details

### Point in Range

The `point_in_range` function checks if a point is contained within a specified range. This is useful for determining if a specific timestamp is within a time period of interest.

```python
# point_in_range(point, range_tuple) checks if point is in range_tuple
# A point is in range if: range_tuple[0] <= point <= range_tuple[1]
```

Based on the test cases, the function returns `True` if the point is greater than or equal to the start of the range and less than or equal to the end of the range.

Sources: [tests/factors/test_algorithm.py:5-11](tests/factors/test_algorithm.py)

### Range Intersection

The `intersect` function finds the intersection between two ranges, while `intersect_ranges` extends this to find the common intersection among multiple ranges. These are particularly useful for finding common time periods across different datasets or events.

```python
# intersect(range1, range2) returns the intersection range or None
# intersect_ranges([range1, range2, ...]) returns the common intersection or None
```

If there is no intersection, these functions return `None`. Otherwise, they return a new range tuple representing the intersection.

Sources: [tests/factors/test_algorithm.py:14-51](tests/factors/test_algorithm.py)

### Range Combination

The `combine` function attempts to merge two ranges if they overlap or are adjacent. This is useful for consolidating related time periods.

```python
# combine(range1, range2) returns a combined range if possible, otherwise None
```

If the ranges cannot be combined (no overlap or adjacency), the function returns `None`.

Sources: [tests/factors/test_algorithm.py:54-68](tests/factors/test_algorithm.py)

### Range Distance

The `distance` function calculates a normalized distance metric between two ranges. This can be useful for comparing time periods and determining their similarity or relationship.

```python
# distance(range1, range2, use_max=False) calculates normalized distance between ranges
```

The function provides two different distance calculation methods:
- Default method: Uses a normalization based on range midpoints and sizes
- `use_max=True`: Uses a simpler calculation based on maximum values

Sources: [tests/factors/test_algorithm.py:71-88](tests/factors/test_algorithm.py)

## Applications in Financial Analysis

The range manipulation utilities provided by ZVT's time series analysis module can be applied to various financial analysis tasks:

```mermaid
flowchart TD
    subgraph "Time Series Utilities"
        point_in_range["point_in_range()"]
        intersect["intersect()"]
        combine["combine()"]
        distance["distance()"]
    end
    
    subgraph "Financial Applications"
        PatternDetection["Pattern Detection"]
        EventWindow["Event Window Analysis"]
        RegimeIdentification["Market Regime Identification"]
        AnomalyDetection["Anomaly Detection"]
        TimeAlignedComparison["Time-Aligned Comparison"]
    end
    
    point_in_range --> EventWindow
    point_in_range --> TimeAlignedComparison
    
    intersect --> PatternDetection
    intersect --> RegimeIdentification
    intersect --> TimeAlignedComparison
    
    combine --> PatternDetection
    combine --> RegimeIdentification
    
    distance --> AnomalyDetection
    distance --> PatternDetection
```

Sources: [tests/factors/test_algorithm.py](tests/factors/test_algorithm.py)

### Common Use Cases

1. **Pattern Detection**
   - Using `intersect` and `combine` to identify when multiple conditions are met simultaneously
   - Applying `distance` to find similar patterns across different time periods

2. **Event Window Analysis**
   - Using `point_in_range` to determine if specific events fall within analysis windows
   - Applying `intersect` to find when events overlap with specific market conditions

3. **Market Regime Identification**
   - Using `intersect_ranges` to find periods when multiple market indicators align
   - Applying `combine` to merge adjacent periods with similar market characteristics

4. **Time-Aligned Comparison**
   - Using range functions to ensure proper temporal alignment when comparing different financial instruments or markets
   - Applying `intersect` to find common trading periods between different markets

## Integration with ZVT Components

The time series analysis utilities integrate with other ZVT components to provide comprehensive analytical capabilities:

```mermaid
flowchart LR
    subgraph "Time Series Analysis"
        RangeUtils["Range Utilities"]
    end
    
    subgraph "ZVT Components"
        FactorSystem["Factor System"]
        StockSelection["Stock Selection"]
        Performance["Performance Statistics"]
        TradingStrategies["Trading Strategies"]
    end
    
    RangeUtils --> FactorSystem
    RangeUtils --> StockSelection
    RangeUtils --> Performance
    RangeUtils --> TradingStrategies
    
    FactorSystem --> TradingStrategies
    StockSelection --> TradingStrategies
    Performance --> TradingStrategies
```

Sources: [tests/factors/test_algorithm.py](tests/factors/test_algorithm.py)

### Key Integrations

1. **With Factor System**
   - Time range utilities are used to define temporal windows for factor calculation
   - Intersection functions help identify when multiple factors align

2. **With Stock Selection**
   - Range functions help define time-based selection criteria
   - Distance metrics can be used to compare stock behavior over time

3. **With Performance Statistics**
   - Range utilities define measurement periods for performance calculation
   - Intersection functions align performance windows across different instruments

4. **With Trading Strategies**
   - Time series utilities help define entry and exit conditions based on temporal patterns
   - Range distance metrics can be used for similarity-based strategy development

## Conclusion

The time series analysis utilities in ZVT provide foundational tools for working with temporal data in financial analysis. These range manipulation functions enable sophisticated analysis of time-dependent patterns, relationships, and events in financial markets. By leveraging these utilities, users can develop more advanced trading strategies and gain deeper insights into market behavior.

For more advanced analysis techniques using these time series utilities, see the [Factor System](#3.1) documentation which builds upon these fundamental operations.

---

# Page: Tagging and Stock Pool System

# Tagging and Stock Pool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [src/zvt/broker/qmt/qmt_quote.py](src/zvt/broker/qmt/qmt_quote.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/rest/work.py](src/zvt/rest/work.py)
- [src/zvt/tag/tag_models.py](src/zvt/tag/tag_models.py)
- [src/zvt/tag/tag_service.py](src/zvt/tag/tag_service.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/trading/trading_service.py](src/zvt/trading/trading_service.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



## Purpose and Scope

The Tagging and Stock Pool System is a core component of ZVT that provides flexible categorization and grouping mechanisms for stocks. It enables users to categorize stocks beyond traditional industry classifications and to create custom collections of stocks for analysis, trading, and reporting. This system plays a critical role in filtering the market universe, managing watchlists, and supporting trading strategies.

For information about using these stock pools within the Trading System, see [Trading System](#6).

## System Overview

The Tagging and Stock Pool System consists of two interconnected subsystems:

1. **Tag System**: Provides hierarchical categorization of stocks with main tags, sub tags, and hidden tags
2. **Stock Pool System**: Manages collections of stocks based on various criteria, including tags

```mermaid
graph TD
    subgraph "Tag System"
        MainTags["Main Tag Info"]
        SubTags["Sub Tag Info"]
        HiddenTags["Hidden Tag Info"]
        IndustryInfo["Industry Info"]
        StockTags["Stock Tags"]
    end

    subgraph "Stock Pool System"
        StockPoolInfo["Stock Pool Info"]
        StockPools["Stock Pools"]
        TagStats["Tag Statistics"]
    end

    subgraph "Services"
        TagService["Tag Service API"]
        WorkRouter["REST API Endpoints"]
    end

    subgraph "Integration"
        Trading["Trading System"]
        Reporting["Reporting System"]
        UI["Web UI"]
    end

    IndustryInfo -->|"maps to"| MainTags
    MainTags -->|"has many"| SubTags
    MainTags & SubTags & HiddenTags -->|"applied to"| StockTags
    
    StockTags -->|"filtered into"| StockPools
    StockPools -->|"categorized by"| TagStats
    
    TagService -->|"manages"| StockTags & StockPools & TagStats
    WorkRouter -->|"exposes"| TagService
    
    StockPools -->|"used by"| Trading
    TagStats -->|"used by"| Reporting
    WorkRouter -->|"accessed by"| UI
```

Sources: [src/zvt/tag/tag_service.py](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py), [src/zvt/rest/work.py](https://github.com/zvtvz/zvt/blob/master/src/zvt/rest/work.py)

## Tag System Architecture

The Tag System uses a hierarchical approach to categorize stocks with three levels of tags:

1. **Main Tags**: Primary categorization, often aligned with industry sectors
2. **Sub Tags**: Secondary categorization, often based on business concepts or themes
3. **Hidden Tags**: Additional attributes that can be activated as needed

Each stock is assigned one main tag, one sub tag, and can have multiple hidden tags activated.

```mermaid
classDiagram
    class MainTagInfo {
        +String tag
        +String tag_reason
    }
    
    class SubTagInfo {
        +String tag
        +String tag_reason
    }
    
    class HiddenTagInfo {
        +String tag
        +String tag_reason
    }
    
    class IndustryInfo {
        +String industry_name
        +String description
        +String main_tag
    }
    
    class StockTags {
        +String entity_id
        +String main_tag
        +String main_tag_reason
        +Dict main_tags
        +String sub_tag
        +String sub_tag_reason
        +Dict sub_tags
        +Dict active_hidden_tags
        +Dict hidden_tags
        +Boolean set_by_user
    }
    
    IndustryInfo "1" --> "1" MainTagInfo: maps to
    MainTagInfo "1" --> "*" SubTagInfo: relates to
    MainTagInfo "1" <-- "1" StockTags: has main tag
    SubTagInfo "1" <-- "1" StockTags: has sub tag
    HiddenTagInfo "*" <-- "1" StockTags: has hidden tags
```

Sources: [src/zvt/tag/tag_models.py:12-47](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_models.py#L12-L47), [src/zvt/tag/tag_service.py:44-120](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L44-L120)

### Tag Relationships

Main tags and sub tags have defined relationships:

1. **Industry to Main Tag**: Industries from external data providers are mapped to main tags
2. **Main Tag to Sub Tag**: Each main tag can have multiple related sub tags

The system maintains these relationships to ensure consistency when tags are applied to stocks.

```mermaid
graph TD
    subgraph "External Data"
        Industry["Industry Categories"]
    end
    
    subgraph "Tag System"
        MainTag["Main Tags"]
        SubTag["Sub Tags"]
        HiddenTag["Hidden Tags"]
    end
    
    subgraph "Tag Application"
        Stock["Stock"]
        StockPool["Stock Pool"]
    end
    
    Industry -->|"build_main_tag_industry_relation"| MainTag
    MainTag -->|"build_main_tag_sub_tag_relation"| SubTag
    
    Stock -->|"has one"| MainTag
    Stock -->|"has one"| SubTag
    Stock -->|"has many"| HiddenTag
    
    MainTag & SubTag & HiddenTag -->|"filter into"| StockPool
```

Sources: [src/zvt/tag/tag_service.py:252-269](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L252-L269), [src/zvt/rest/work.py:108-126](https://github.com/zvtvz/zvt/blob/master/src/zvt/rest/work.py#L108-L126)

### Tag Management Functions

The system provides several functions for managing tags:

| Function | Description |
|----------|-------------|
| `build_tag_info` | Creates tag information for main, sub, or hidden tags |
| `build_stock_tags` | Applies tags to a specific stock |
| `batch_set_stock_tags` | Applies the same tag to multiple stocks |
| `build_default_main_tag` | Automatically builds main tags based on industry |
| `build_default_sub_tags` | Automatically builds sub tags based on concepts |
| `refresh_main_tag_by_sub_tag` | Updates main tag based on the sub tag |
| `activate_sub_tags` | Activates specific sub tags for stocks |

Sources: [src/zvt/tag/tag_service.py:137-262](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L137-L262), [src/zvt/tag/tag_service.py:339-454](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L339-L454)

## Stock Pool System Architecture

The Stock Pool System manages collections of stocks based on various criteria, including tags. Stock pools are used for analysis, trading strategy development, and reporting.

```mermaid
classDiagram
    class StockPoolInfo {
        +String stock_pool_name
        +StockPoolType stock_pool_type
    }
    
    class StockPools {
        +String stock_pool_name
        +List[String] entity_ids
        +Timestamp timestamp
    }
    
    class TagStats {
        +String stock_pool_name
        +String main_tag
        +Integer entity_count
        +Float turnover
        +Integer position
        +Boolean is_main_line
        +Integer main_line_continuous_days
        +List[String] entity_ids
    }
    
    StockPoolInfo "1" --> "1..*" StockPools: defines
    StockPools "1" --> "1..*" TagStats: analyzed by
```

Sources: [src/zvt/tag/tag_models.py:139-178](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_models.py#L139-L178), [src/zvt/tag/tag_service.py:505-573](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L505-L573)

### Stock Pool Types

Stock pools can be categorized into two types:

1. **System Pools**: Automatically generated based on system criteria
   - Examples: "main_line" (main trend stocks), "vol_up" (volume breakthrough)
2. **Custom Pools**: Created by users for specific purposes
   - Examples: Watchlists, sector-specific pools, strategy-specific pools

Sources: [src/zvt/tasks/stock_pool_runner.py:115-124](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/stock_pool_runner.py#L115-L124), [src/zvt/rest/work.py:51-70](https://github.com/zvtvz/zvt/blob/master/src/zvt/rest/work.py#L51-L70)

### Stock Pool Management

The system provides functions for creating and managing stock pools:

```mermaid
flowchart TD
    A["build_stock_pool_info"]
    B["build_stock_pool"]
    C["build_stock_pool_tag_stats"]
    D["query_stock_tag_stats"]
    E["build_system_stock_pools"]
    
    A -->|"Creates pool metadata"| B
    B -->|"Adds stocks to pool"| C
    C -->|"Analyzes tag distribution"| D
    E -->|"Creates system pools"| B
```

Sources: [src/zvt/tag/tag_service.py:505-648](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L505-L648), [src/zvt/tasks/stock_pool_runner.py:115-124](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/stock_pool_runner.py#L115-L124)

## Rest API Integration

The tag and stock pool system is exposed through REST API endpoints in the `work_router`:

| Endpoint | Function | Description |
|----------|----------|-------------|
| `/api/work/create_stock_pool_info` | `create_stock_pool_info` | Creates stock pool metadata |
| `/api/work/create_stock_pools` | `create_stock_pools` | Creates a stock pool with stocks |
| `/api/work/get_stock_pools` | `get_stock_pools` | Retrieves stock pool data |
| `/api/work/del_stock_pool` | `del_stock_pool` | Deletes a stock pool |
| `/api/work/get_main_tag_info` | `get_main_tag_info` | Gets available main tags |
| `/api/work/get_sub_tag_info` | `get_sub_tag_info` | Gets available sub tags |
| `/api/work/get_hidden_tag_info` | `get_hidden_tag_info` | Gets available hidden tags |
| `/api/work/set_stock_tags` | `set_stock_tags` | Sets tags for a stock |
| `/api/work/batch_set_stock_tags` | `batch_set_stock_tags` | Sets tags for multiple stocks |
| `/api/work/query_stock_tag_stats` | `query_stock_tag_stats` | Gets tag statistics for a pool |

These endpoints enable the web UI to interact with the tag and stock pool system.

Sources: [src/zvt/rest/work.py:44-273](https://github.com/zvtvz/zvt/blob/master/src/zvt/rest/work.py#L44-L273), [src/zvt/zvt_server.py:36-39](https://github.com/zvtvz/zvt/blob/master/src/zvt/zvt_server.py#L36-L39)

## Integration with Trading System

The tag and stock pool system integrates with the trading system in several ways:

1. **Stock Selection**: Stock pools provide filtered universes for trading strategies
2. **Tag-Based Trading**: Tags are used to identify stocks with specific characteristics
3. **Quote Analysis**: The system can analyze quote data by tag categories

```mermaid
flowchart TD
    A["Stock Pools"]
    B["Tag Statistics"]
    C["Trading System"]
    D["Query Stock Quotes"]
    E["Query Tag Quotes"]
    F["Build Trading Plan"]
    
    A -->|"provides universe"| C
    B -->|"provides insights"| C
    C -->|"query_stock_quotes"| D
    C -->|"query_tag_quotes"| E
    C -->|"build_trading_plan"| F
```

Key trading service functions that use the tag system:

- `query_tag_quotes`: Gets quotes for stocks with specific tags in a pool
- `query_stock_quotes`: Gets quotes for stocks in a pool with tag filtering
- `cal_tag_quote_stats`: Calculates quote statistics by tag category

Sources: [src/zvt/trading/trading_service.py:288-329](https://github.com/zvtvz/zvt/blob/master/src/zvt/trading/trading_service.py#L288-L329), [src/zvt/trading/trading_service.py:331-399](https://github.com/zvtvz/zvt/blob/master/src/zvt/trading/trading_service.py#L331-L399)

## System Initialization and Maintenance

The tag and stock pool system requires initialization and regular maintenance:

### Initialization

The initialization process sets up the base tag and pool structures:

```mermaid
flowchart TD
    A["init_tag_system.py"]
    B["build_initial_industry_info"]
    C["build_initial_main_tag_info"]
    D["build_initial_sub_tag_info"]
    E["build_initial_stock_pool_info"]
    F["build_default_main_tag"]
    G["build_default_sub_tags"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

Sources: [src/zvt/tasks/init_tag_system.py:12-29](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/init_tag_system.py#L12-L29)

### Scheduled Maintenance

The system is regularly updated to reflect market changes:

```mermaid
flowchart TD
    A["stock_pool_runner.py"]
    B["record_stock_data"]
    C["compute_top_stocks"]
    D["build_system_stock_pools"]
    E["build_stock_pool_tag_stats"]
    
    A -->|"daily 16:00"| B
    B --> C
    C --> D
    D --> E
```

Sources: [src/zvt/tasks/stock_pool_runner.py:115-132](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/stock_pool_runner.py#L115-L132)

## Real-time Market Integration

The system also integrates with real-time market data for intraday tag-based analysis:

```mermaid
flowchart TD
    A["qmt_tick_runner.py"]
    B["record_tick"]
    C["tick_to_quote"]
    D["StockQuote"]
    E["build_stock_pool_and_tag_stats"]
    F["today_shoot_runner.py"]
    G["get_shoot_today"]
    
    A -->|"9:18 daily"| B
    B --> C
    C -->|"updates"| D
    F -->|"detects anomalies"| G
    G --> E
```

The system can detect market anomalies in real-time and automatically create stock pools for stocks with unusual movements.

Sources: [src/zvt/tasks/qmt_tick_runner.py:5-13](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/qmt_tick_runner.py#L5-L13), [src/zvt/broker/qmt/qmt_quote.py:190-290](https://github.com/zvtvz/zvt/blob/master/src/zvt/broker/qmt/qmt_quote.py#L190-L290), [src/zvt/tasks/today_shoot_runner.py:22-55](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/today_shoot_runner.py#L22-L55)

## Common Workflows

### Adding Tags to Stocks

1. Get available tag options:
   ```python
   tag_options = get_stock_tag_options(entity_id="stock_sz_000001")
   ```

2. Set tags for a stock:
   ```python
   set_stock_tags_model = SetStockTagsModel(
       entity_id="stock_sz_000001",
       main_tag="科技",
       main_tag_reason="主营业务为技术服务",
       sub_tag="人工智能",
       sub_tag_reason="有AI相关业务",
       active_hidden_tags={"成长": "收入增长超过30%"}
   )
   build_stock_tags(set_stock_tags_model, timestamp=now_pd_timestamp(), set_by_user=True)
   ```

3. Set the same tag for multiple stocks:
   ```python
   batch_set_stock_tags_model = BatchSetStockTagsModel(
       entity_ids=["stock_sz_000001", "stock_sz_000002"],
       tag="人工智能",
       tag_reason="AI业务",
       tag_type=TagType.sub_tag
   )
   batch_set_stock_tags(batch_set_stock_tags_model)
   ```

Sources: [src/zvt/tag/tag_service.py:62-224](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L62-L224), [src/zvt/tag/tag_service.py:272-336](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L272-L336)

### Creating and Using Stock Pools

1. Create a stock pool:
   ```python
   create_stock_pool_info_model = CreateStockPoolInfoModel(
       stock_pool_type=StockPoolType.custom,
       stock_pool_name="my_watchlist"
   )
   build_stock_pool_info(create_stock_pool_info_model, timestamp=current_date())
   
   create_stock_pools_model = CreateStockPoolsModel(
       stock_pool_name="my_watchlist",
       entity_ids=["stock_sz_000001", "stock_sz_000002"],
       insert_mode=InsertMode.overwrite
   )
   build_stock_pool(create_stock_pools_model, target_date=current_date())
   ```

2. Query tag statistics for a stock pool:
   ```python
   query_model = QueryStockTagStatsModel(
       stock_pool_name="my_watchlist",
       query_type=TagStatsQueryType.details
   )
   stats = query_stock_tag_stats(query_model)
   ```

3. Use the pool in trading:
   ```python
   quote_model = QueryTagQuoteModel(
       stock_pool_name="my_watchlist",
       main_tags=["科技", "消费"]
   )
   quotes = query_tag_quotes(quote_model)
   ```

Sources: [src/zvt/tag/tag_service.py:505-648](https://github.com/zvtvz/zvt/blob/master/src/zvt/tag/tag_service.py#L505-L648), [src/zvt/trading/trading_service.py:288-399](https://github.com/zvtvz/zvt/blob/master/src/zvt/trading/trading_service.py#L288-L399)

### System-Generated Stock Pools

The system automatically generates several stock pools:

1. **Main Line Stocks**: Stocks showing strong trend following characteristics
2. **Volume Up Stocks**: Stocks with significant volume increases
3. **Limit Up Stocks**: Stocks that hit their daily price limit
4. **Top Performing Stocks**: Stocks with the best performance over different periods

These pools are generated daily after market close and are available for trading strategies the next day.

```python
# Example of system pool generation
compute_top_stocks()  # Calculate top performing and volume up stocks
build_system_stock_pools()  # Build system stock pools
build_stock_pool_tag_stats(stock_pool_name="main_line", force_rebuild_latest=True)
```

Sources: [src/zvt/tasks/stock_pool_runner.py:115-124](https://github.com/zvtvz/zvt/blob/master/src/zvt/tasks/stock_pool_runner.py#L115-L124), [src/zvt/factors/top_stocks.py:154-236](https://github.com/zvtvz/zvt/blob/master/src/zvt/factors/top_stocks.py#L154-L236)

## Conclusion

The Tagging and Stock Pool System provides powerful capabilities for organizing, filtering, and analyzing stocks in the Chinese market. It serves as a foundation for trading strategies, reporting, and market analysis within the ZVT framework. The hierarchical tag structure and flexible stock pool management enable both systematic and discretionary approaches to trading and investment.

---

# Page: Stock Tags

# Stock Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/zvt/broker/qmt/qmt_quote.py](src/zvt/broker/qmt/qmt_quote.py)
- [src/zvt/rest/work.py](src/zvt/rest/work.py)
- [src/zvt/tag/tag_models.py](src/zvt/tag/tag_models.py)
- [src/zvt/tag/tag_service.py](src/zvt/tag/tag_service.py)
- [src/zvt/trading/trading_service.py](src/zvt/trading/trading_service.py)

</details>



The Stock Tags system in ZVT provides a structured methodology for categorizing and filtering stocks based on different classification levels. This system serves as the foundation for building stock pools, developing trading strategies, and generating analytical reports. 

For information about how tags are used to create specific stock pools, see [Stock Pools](#4.2).

## 1. Tag System Overview

The ZVT tag system uses a hierarchical approach to classify stocks with three distinct tag types:

1. **Main Tags**: Primary categorization, typically representing broad sectors or investment themes
2. **Sub Tags**: Secondary categorization providing more specific classification within a main tag
3. **Hidden Tags**: Additional attributes that can be selectively activated for special analysis

Each stock must have one main tag, may have one active sub tag (selected from multiple possible sub tags), and can have multiple active hidden tags.

### Tag System Structure

```mermaid
graph TD
    subgraph "Tag Types"
        MainTag["Main Tag"]
        SubTag["Sub Tag"]
        HiddenTag["Hidden Tag"]
    end
    
    subgraph "Stock Entity"
        Stock["Stock"]
    end
    
    subgraph "Relationship Constraints"
        Stock -->|"must have one"| MainTag
        Stock -->|"may have one active"| SubTag
        Stock -->|"may have multiple active"| HiddenTag
        SubTag -->|"belongs to"| MainTag
    end
    
    subgraph "Data Sources"
        Industry["Industry Classification"]
        ConceptBoard["Concept Boards"]
    end
    
    Industry -->|"maps to"| MainTag
    ConceptBoard -->|"maps to"| SubTag
```

Sources: [src/zvt/tag/tag_service.py:136-149](), [src/zvt/tag/tag_service.py:45-60]()

## 2. Tag Data Model

The tag system uses several interrelated schemas to store and manage stock tags:

```mermaid
classDiagram
    class StockTags {
        +entity_id: str
        +main_tag: str
        +main_tag_reason: str
        +main_tags: Dict[str, str]
        +sub_tag: str
        +sub_tag_reason: str
        +sub_tags: Dict[str, str]
        +active_hidden_tags: Dict[str, str]
        +hidden_tags: Dict[str, str]
        +set_by_user: bool
    }
    
    class MainTagInfo {
        +entity_id: str
        +tag: str
        +tag_reason: str
    }
    
    class SubTagInfo {
        +entity_id: str
        +tag: str
        +tag_reason: str
        +main_tag: str
    }
    
    class HiddenTagInfo {
        +entity_id: str
        +tag: str
        +tag_reason: str
    }
    
    class IndustryInfo {
        +entity_id: str
        +industry_name: str
        +description: str
        +main_tag: str
    }
    
    StockTags -- MainTagInfo: references
    StockTags -- SubTagInfo: references
    StockTags -- HiddenTagInfo: references
    SubTagInfo -- MainTagInfo: belongs to
    IndustryInfo -- MainTagInfo: maps to
```

Sources: [src/zvt/tag/tag_schemas.py](), [src/zvt/tag/tag_models.py:45-57]()

Key aspects of the data model:

- **StockTags**: Core schema storing tag associations for each stock, including:
  - Active tags (main_tag, sub_tag, active_hidden_tags)
  - Tag histories (main_tags, sub_tags, hidden_tags)
  - Tag reasons documenting why tags were applied

- **TagInfo Schemas**: Store available tags and their descriptions:
  - MainTagInfo for main tag definitions
  - SubTagInfo for sub tag definitions with main tag relationships
  - HiddenTagInfo for hidden tag definitions

- **IndustryInfo**: Maps industry classifications to main tags

Sources: [src/zvt/tag/tag_service.py:470-482](), [src/zvt/tag/tag_service.py:26-37]()

## 3. Tag Management Functions

The system provides a comprehensive set of functions for managing stock tags:

### Core Tag Management Functions

```mermaid
flowchart TD
    subgraph "Tag Management API"
        buildStockTags["build_stock_tags()"]
        batchSetStockTags["batch_set_stock_tags()"]
        buildTagInfo["build_tag_info()"]
    end
    
    subgraph "Automatic Tagging"
        buildDefaultMainTag["build_default_main_tag()"]
        buildDefaultSubTags["build_default_sub_tags()"]
        activateSubTags["activate_sub_tags()"]
        activateIndustryList["activate_industry_list()"]
    end
    
    subgraph "Tag Relationship Management"
        buildMainTagIndustryRelation["build_main_tag_industry_relation()"]
        buildMainTagSubTagRelation["build_main_tag_sub_tag_relation()"]
        refreshMainTagBySubTag["refresh_main_tag_by_sub_tag()"]
    end
    
    buildStockTags -->|"called by"| batchSetStockTags
    buildTagInfo -->|"validates tags for"| buildStockTags
    buildDefaultMainTag -->|"uses"| buildStockTags
    buildDefaultSubTags -->|"uses"| buildStockTags
    
    activateSubTags -->|"calls"| refreshMainTagBySubTag
    refreshMainTagBySubTag -->|"uses"| buildStockTags
    
    buildMainTagIndustryRelation -->|"used by"| activateIndustryList
    activateIndustryList -->|"calls"| buildDefaultMainTag
    
    buildMainTagSubTagRelation -->|"affects"| refreshMainTagBySubTag
```

Sources: [src/zvt/tag/tag_service.py:137-223](), [src/zvt/tag/tag_service.py:272-336](), [src/zvt/tag/tag_service.py:339-388](), [src/zvt/tag/tag_service.py:391-454]()

### Key Functions Explained

1. **Manual Tag Management**:
   - `build_stock_tags()`: Core function to create or update tags for an individual stock
   - `batch_set_stock_tags()`: Sets the same tag for multiple stocks
   - `build_tag_info()`: Creates new tag definitions in the respective tag info schema

2. **Automatic Tag Generation**:
   - `build_default_main_tag()`: Assigns main tags based on industry classifications
   - `build_default_sub_tags()`: Assigns sub tags based on concept boards
   - `activate_sub_tags()`: Activates specific sub tags, updating main tags as needed

3. **Tag Relationship Management**:
   - `build_main_tag_industry_relation()`: Maps industries to main tags
   - `build_main_tag_sub_tag_relation()`: Maps sub tags to main tags
   - `refresh_main_tag_by_sub_tag()`: Updates a stock's main tag based on its active sub tag

Sources: [src/zvt/tag/tag_service.py:457-502](), [src/zvt/tag/tag_service.py:651-680](), [src/zvt/tag/tag_service.py:799-870]()

## 4. Tag Usage Workflow

The typical workflow for using the stock tag system includes:

```mermaid
flowchart TB
    Start([Start]) --> CreateTags["Create Tag Definitions\n(MainTagInfo, SubTagInfo, HiddenTagInfo)"]
    CreateTags --> SetupRelations["Setup Tag Relationships\n(Main Tag ↔ Industry, Main Tag ↔ Sub Tag)"]
    SetupRelations --> DefaultTags["Generate Default Tags\n(From Industry and Concept Data)"]
    DefaultTags --> ManualTagging["Apply Manual Tags\n(For Specific Analysis)"]
    ManualTagging --> ActivateTags["Activate Tags\n(Refresh Main Tags, Activate Sub Tags)"]
    ActivateTags --> UseInSystems["Use in Other Systems\n(Stock Pools, Trading, Reporting)"]
    UseInSystems --> End([End])
```

Sources: [src/zvt/tag/tag_service.py:338-454](), [src/zvt/rest/work.py:138-268]()

## 5. REST API for Tag Management

The tag system exposes a comprehensive REST API through the `/api/work` endpoints:

### Tag Info Management
- GET `/api/work/get_main_tag_info` - Retrieve all main tags
- GET `/api/work/get_sub_tag_info` - Retrieve all sub tags
- GET `/api/work/get_hidden_tag_info` - Retrieve all hidden tags
- POST `/api/work/create_main_tag_info` - Create a new main tag
- POST `/api/work/create_sub_tag_info` - Create a new sub tag
- POST `/api/work/create_hidden_tag_info` - Create a new hidden tag

### Stock Tag Operations
- GET `/api/work/get_stock_tag_options` - Get available tag options for a stock
- POST `/api/work/set_stock_tags` - Set tags for an individual stock
- POST `/api/work/batch_set_stock_tags` - Apply the same tag to multiple stocks
- POST `/api/work/query_stock_tags` - Query tags for specific stocks
- POST `/api/work/query_stock_tag_stats` - Get tag statistics

### Tag Relationship Management
- GET `/api/work/get_main_tag_industry_relation` - Get industries mapped to a main tag
- GET `/api/work/get_main_tag_sub_tag_relation` - Get sub tags for a main tag
- POST `/api/work/build_main_tag_industry_relation` - Define industry to main tag mappings
- POST `/api/work/build_main_tag_sub_tag_relation` - Define sub tag to main tag mappings
- POST `/api/work/change_main_tag` - Change a main tag
- POST `/api/work/activate_sub_tags` - Activate specific sub tags

Sources: [src/zvt/rest/work.py:44-274]()

## 6. Integration with Trading and Analysis Systems

The tag system integrates with other ZVT components to enable sophisticated stock filtering and analysis:

```mermaid
flowchart TD
    subgraph "Tag System"
        StockTags["StockTags"]
        TagInfo["TagInfo Schemas"]
    end
    
    subgraph "Stock Pool System"
        StockPools["StockPools"]
        StockPoolInfo["StockPoolInfo"]
        buildStockPool["build_stock_pool()"]
    end
    
    subgraph "Trading System"
        queryTagQuotes["query_tag_quotes()"]
        queryStockQuotes["query_stock_quotes()"]
        calTagQuoteStats["cal_tag_quote_stats()"]
        TagQuoteStats["TagQuoteStats"]
    end
    
    subgraph "Quote Data"
        StockQuote["StockQuote"]
        Stock1mQuote["Stock1mQuote"]
    end
    
    StockTags -->|"filter entities for"| StockPools
    StockPools -->|"provides entity_ids for"| queryTagQuotes
    StockPools -->|"provides entity_ids for"| queryStockQuotes
    
    StockTags -->|"provides classification for"| queryTagQuotes
    StockTags -->|"provides classification for"| queryStockQuotes
    StockTags -->|"provides grouping for"| calTagQuoteStats
    
    calTagQuoteStats -->|"generates"| TagQuoteStats
    
    StockQuote -.->|"data source for"| queryTagQuotes
    StockQuote -.->|"data source for"| queryStockQuotes
    StockQuote -.->|"data source for"| calTagQuoteStats
```

Sources: [src/zvt/trading/trading_service.py:288-327](), [src/zvt/trading/trading_service.py:330-399]()

Key integration points:

1. **Stock Pool Integration**:
   - Tags define the criteria for including stocks in pools
   - Stock pools can be created based on specific tag combinations

2. **Trading Analysis**:
   - `query_tag_quotes()`: Groups quotes by main tag for comparative analysis
   - `query_stock_quotes()`: Filters quotes by tag for detailed stock investigation
   - `cal_tag_quote_stats()`: Calculates statistics by tag category

3. **Quote Data Analysis**:
   - Tags enable grouping and filtering of real-time and historical quote data
   - Quote statistics can be aggregated by tag categories

Sources: [src/zvt/trading/trading_service.py:232-286](), [src/zvt/broker/qmt/qmt_quote.py:210-285]()

## 7. Practical Usage Examples

### Default Tag Generation

```python
# Generate main tags based on industry classification
build_default_main_tag(entity_ids=None, force_rebuild=False)

# Generate sub tags based on concept boards
build_default_sub_tags(entity_ids=None)
```

### Manual Tag Setting

```python
# Set tags for a specific stock
set_stock_tags_model = SetStockTagsModel(
    entity_id="stock_sh_600000",
    main_tag="金融",
    main_tag_reason="银行业龙头",
    sub_tag="银行",
    sub_tag_reason="商业银行",
    active_hidden_tags={"高股息": "分红稳定"}
)
build_stock_tags(set_stock_tags_model, timestamp=now_pd_timestamp(), set_by_user=True)

# Apply a tag to multiple stocks
batch_set_stock_tags_model = BatchSetStockTagsModel(
    entity_ids=["stock_sh_600000", "stock_sh_601398"],
    tag="银行",
    tag_reason="商业银行",
    tag_type=TagType.sub_tag
)
batch_set_stock_tags(batch_set_stock_tags_model)
```

### Tag-Based Stock Querying

```python
# Query stocks with a specific main tag
query_stock_quotes(QueryStockQuoteModel(
    stock_pool_name="all",
    main_tag="半导体"
))

# Group stocks by main tag and calculate statistics
query_tag_quotes(QueryTagQuoteModel(
    stock_pool_name="all",
    main_tags=["半导体", "消费电子", "化工"]
))
```

Sources: [src/zvt/tag/tag_service.py:272-336](), [src/zvt/trading/trading_service.py:288-328]()

## 8. Implementation Details

### StockTags Schema

The `StockTags` schema is the core data structure storing tag associations:

- `main_tag`: Currently active main tag
- `main_tags`: Dictionary of all main tags and reasons ever applied
- `sub_tag`: Currently active sub tag
- `sub_tags`: Dictionary of all sub tags and reasons ever applied
- `active_hidden_tags`: Dictionary of currently active hidden tags and reasons
- `hidden_tags`: Dictionary of all hidden tags and reasons ever applied
- `set_by_user`: Flag indicating if tags were manually set (affects automatic updates)

Sources: [src/zvt/tag/tag_models.py:45-57]()

### Tag Information Schemas

These schemas store the definitions of available tags:

- `MainTagInfo`: Defines available main tags
- `SubTagInfo`: Defines sub tags and their relationship to main tags
- `HiddenTagInfo`: Defines available hidden tags
- `IndustryInfo`: Maps industry classifications to main tags

Sources: [src/zvt/tag/tag_models.py:12-27]()

## Summary

The Stock Tags system is a fundamental component of ZVT that enables sophisticated stock categorization, filtering, and analysis. By providing a hierarchical tagging structure with main tags, sub tags, and hidden tags, it supports a wide range of use cases from building custom stock pools to developing targeted trading strategies and generating analytical reports.

The system works closely with other ZVT components, particularly the Stock Pool system and Trading system, to provide a comprehensive framework for stock market analysis and trading.

Sources: [src/zvt/tag/tag_service.py](), [src/zvt/tag/tag_models.py](), [src/zvt/rest/work.py]()

---

# Page: Stock Pools

# Stock Pools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [src/zvt/broker/qmt/qmt_quote.py](src/zvt/broker/qmt/qmt_quote.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/rest/work.py](src/zvt/rest/work.py)
- [src/zvt/tag/tag_models.py](src/zvt/tag/tag_models.py)
- [src/zvt/tag/tag_service.py](src/zvt/tag/tag_service.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/trading/trading_service.py](src/zvt/trading/trading_service.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



Stock Pools in ZVT provide a mechanism for organizing and managing collections of stocks that share certain characteristics or meet specific criteria. These pools serve as the foundation for various analyses, backtesting, trading strategies, and reporting in the ZVT system.

For information about tagging individual stocks, see [Stock Tags](#4.1).

## Stock Pool Data Model

Stock pools consist of two main data schemas that work together:

```mermaid
classDiagram
    class StockPoolInfo {
        id: String
        entity_id: String
        timestamp: DateTime
        stock_pool_type: StockPoolType
        stock_pool_name: String
    }
    
    class StockPools {
        id: String
        entity_id: String
        timestamp: DateTime
        stock_pool_name: String
        entity_ids: List[String]
    }
    
    StockPoolInfo "1" -- "many" StockPools : defines
```

- **StockPoolInfo**: Contains metadata about a stock pool, including its type and name.
- **StockPools**: Stores the actual collection of entity_ids (stock IDs) for a specific pool at a specific timestamp.

Sources: [src/zvt/tag/tag_models.py:139-164](), [src/zvt/tag/tag_service.py:505-517](), [src/zvt/tag/tag_service.py:520-556]()

### Stock Pool Types

Stock pools can be categorized into different types:

| Type | Description |
|------|-------------|
| System | Created and managed automatically by the ZVT system based on predefined criteria |
| Custom | Created by users for their specific analysis needs |

Stock pools must have unique names to avoid conflicts, and they are typically created for specific dates. The system automatically creates daily snapshots of certain stock pools.

Sources: [src/zvt/tag/tag_models.py:145-146](). [src/zvt/tag/tag_models.py:149-158]()

## Creating and Managing Stock Pools

### Stock Pool Creation Workflow

```mermaid
flowchart TD
    A["Create StockPoolInfo"] --> B["Build StockPool"]
    B --> C["Calculate Statistics"]
    
    subgraph "API Routes"
    D["/api/work/create_stock_pool_info"] --> A
    E["/api/work/create_stock_pools"] --> B
    end

    subgraph "Service Functions"
    A --> F["build_stock_pool_info()"]
    B --> G["build_stock_pool()"]
    C --> H["build_stock_pool_tag_stats()"]
    end
```

Sources: [src/zvt/rest/work.py:51-53](), [src/zvt/rest/work.py:63-65](), [src/zvt/tag/tag_service.py:505-517](), [src/zvt/tag/tag_service.py:520-556]()

### Creating Stock Pool Metadata

To create a stock pool, you first need to create its metadata:

```python
create_stock_pool_info_model = CreateStockPoolInfoModel(
    stock_pool_type=StockPoolType.custom,
    stock_pool_name="my_pool"
)
```

The system validates that the stock pool name is unique before creating it.

Sources: [src/zvt/tag/tag_models.py:149-158](), [src/zvt/tag/tag_service.py:505-517]()

### Building Stock Pools

After creating the metadata, you can populate the stock pool with entity IDs:

```python
create_stock_pools_model = CreateStockPoolsModel(
    stock_pool_name="my_pool",
    entity_ids=["stock_sh_600519", "stock_sz_000001"],
    insert_mode=InsertMode.overwrite
)
```

The `insert_mode` parameter determines whether to replace the existing entities (`overwrite`) or add to them (`append`).

Sources: [src/zvt/tag/tag_models.py:166-177](), [src/zvt/tag/tag_service.py:520-556]()

### Deleting Stock Pools

Stock pools can be deleted by name:

```python
del_stock_pool("my_pool")
```

This removes both the stock pool entries and its metadata.

Sources: [src/zvt/tag/tag_service.py:559-573](), [src/zvt/rest/work.py:68-70]()

## System Stock Pools

The ZVT system automatically creates and maintains several stock pools based on market data and analysis. These are updated regularly through scheduled tasks.

### Types of System Stock Pools

| Pool Name | Description | Source |
|-----------|-------------|--------|
| Short | Short-term top performers based on recent price movements | `get_top_stocks(target_date, "short")` |
| Long | Long-term top performers over extended periods | `get_top_stocks(target_date, "long")` |
| Vol Up (Small) | Small-cap stocks with significant volume increases | `get_vol_up_stocks(target_date, "small")` |
| Vol Up (Big) | Larger stocks with significant volume increases | `get_vol_up_stocks(target_date, "big")` |
| Main Line | Stocks following the main market trend | `build_system_stock_pools()` |
| 今日异动 (Today's Movers) | Stocks with significant price movements today | `get_shoot_today()` |

Sources: [src/zvt/factors/top_stocks.py:154-236](), [src/zvt/tasks/stock_pool_runner.py:115-124](), [src/zvt/tasks/today_shoot_runner.py:22-51]()

### Automated Updates

System stock pools are updated through scheduled tasks:

```mermaid
flowchart TD
    A["stock_pool_runner.py"] -->|"Daily @ 16:00"| B["record_data_and_build_stock_pools()"]
    C["today_shoot_runner.py"] -->|"Every trading day @ 9:30"| D["calculate_top()"]
    
    B --> E["record_stock_data()"]
    B --> F["compute_top_stocks()"]
    B --> G["build_system_stock_pools()"]
    B --> H["build_stock_pool_tag_stats()"]
    
    D --> I["get_shoot_today()"]
    D --> J["build_stock_pool_and_tag_stats()"]
```

Sources: [src/zvt/tasks/stock_pool_runner.py:115-132](), [src/zvt/tasks/today_shoot_runner.py:22-62]()

## Stock Pool Statistics

Stock pools can be analyzed to generate statistics, which provide insights into the composition and performance of the stocks in the pool.

### Tag-Based Statistics

The system calculates statistics about tag distributions within a stock pool:

```mermaid
flowchart LR
    A["StockPools"] --> B["get entity_ids"]
    B --> C["Query StockTags"]
    C --> D["Group by main_tag"]
    D --> E["Calculate stats"]
    E --> F["Store in TagStats"]
```

These statistics include:
- Distribution of main tags
- Count of stocks in each tag category
- Aggregated performance metrics for each tag

Sources: [src/zvt/trading/trading_service.py:232-286]()

### Performance Metrics

For each main tag category within a stock pool, the system calculates:

| Metric | Description |
|--------|-------------|
| up_count | Number of stocks with positive change |
| down_count | Number of stocks with negative change |
| turnover | Total trading volume in value |
| change_pct | Average percentage change |
| limit_up_count | Number of stocks hitting the upper price limit |
| limit_down_count | Number of stocks hitting the lower price limit |

Sources: [src/zvt/trading/trading_service.py:257-270]()

## Stock Pool API

The stock pool system is exposed through a REST API, making it accessible for various applications.

### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/work/create_stock_pool_info` | POST | Create metadata for a new stock pool |
| `/api/work/get_stock_pool_info` | GET | Retrieve all stock pool metadata |
| `/api/work/create_stock_pools` | POST | Create or update a stock pool with entity IDs |
| `/api/work/del_stock_pool` | DELETE | Delete a stock pool and its metadata |
| `/api/work/get_stock_pools` | GET | Retrieve stocks in a specific pool |
| `/api/work/query_stock_tag_stats` | POST | Get tag statistics for a stock pool |
| `/api/trading/query_tag_quotes` | POST | Get real-time quotes grouped by tags |
| `/api/trading/query_stock_quotes` | POST | Get detailed stock quotes for a pool |

Sources: [src/zvt/rest/work.py:51-70](), [src/zvt/rest/work.py:229-235](), [src/zvt/zvt_server.py:35-39]()

## Integration with Trading System

Stock pools are tightly integrated with the trading and analysis systems in ZVT:

```mermaid
flowchart TD
    A["Stock Pools"] --> B["Stock Selection"]
    A --> C["Real-time Monitoring"]
    A --> D["Backtesting"]
    A --> E["Reporting"]
    
    subgraph "Usage Scenarios"
        B --> F["Performance Analysis"]
        C --> G["Market Trend Analysis"]
        D --> H["Strategy Testing"]
        E --> I["Tag-based Statistics"]
    end
```

### Real-time Market Monitoring

Stock pools can be used to monitor specific groups of stocks in real-time, with statistics calculated for the group as a whole:

1. The system subscribes to real-time quotes for stocks in the pool
2. Calculates aggregate statistics like average change percentage and turnover
3. Groups stocks by their tags for more detailed analysis

Sources: [src/zvt/broker/qmt/qmt_quote.py:210-290](), [src/zvt/trading/trading_service.py:288-334]()

### Trading Strategy Development

Stock pools serve as filtering mechanisms for trading strategies:

1. Define a universe of stocks through a stock pool
2. Apply technical or fundamental analysis to this filtered set
3. Generate trading signals based on the analysis
4. Backtest or execute trades for the selected stocks

Sources: [src/zvt/tasks/stock_pool_runner.py:115-124]()

## Usage Examples

### Creating and Using a Custom Stock Pool

1. Create stock pool metadata:
```python
build_stock_pool_info(
    CreateStockPoolInfoModel(
        stock_pool_type=StockPoolType.custom,
        stock_pool_name="blue_chips"
    ),
    timestamp=current_date()
)
```

2. Populate the stock pool:
```python
build_stock_pool(
    CreateStockPoolsModel(
        stock_pool_name="blue_chips",
        entity_ids=["stock_sh_601318", "stock_sh_600519", "stock_sz_000001"],
        insert_mode=InsertMode.overwrite
    ),
    target_date=current_date()
)
```

3. Calculate statistics for the pool:
```python
build_stock_pool_tag_stats(
    stock_pool_name="blue_chips",
    force_rebuild_latest=True
)
```

4. Query statistics:
```python
query_stock_tag_stats(
    QueryStockTagStatsModel(
        stock_pool_name="blue_chips",
        query_type=TagStatsQueryType.details
    )
)
```

Sources: [src/zvt/tag/tag_service.py:505-556](), [src/zvt/rest/work.py:229-235]()

### Utilizing System Stock Pools

The system automatically creates and updates various stock pools that can be directly used:

```python
# Get top performers for today
short_term_stocks = get_top_stocks(current_date(), "short")

# Get stocks with significant volume increases
vol_up_stocks = get_top_stocks(current_date(), "big_vol_up")

# Query real-time data for main line stocks
query_stock_quotes(
    QueryStockQuoteModel(
        stock_pool_name="main_line",
        order_by_field="change_pct",
        order_by_type=OrderByType.desc,
        limit=20
    )
)
```

Sources: [src/zvt/factors/top_stocks.py:238-263](), [src/zvt/trading/trading_service.py:331-398]()

---

# Page: Industry Classification

# Industry Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/reports/__init__.py](examples/reports/__init__.py)
- [examples/reports/report_core_compay.py](examples/reports/report_core_compay.py)
- [src/zvt/broker/qmt/qmt_quote.py](src/zvt/broker/qmt/qmt_quote.py)
- [src/zvt/rest/work.py](src/zvt/rest/work.py)
- [src/zvt/tag/tag_models.py](src/zvt/tag/tag_models.py)
- [src/zvt/tag/tag_service.py](src/zvt/tag/tag_service.py)
- [src/zvt/trading/trading_service.py](src/zvt/trading/trading_service.py)

</details>



## Purpose and Scope

This document describes the industry classification system in ZVT (Zhou Variable Trading), which is used to categorize stocks based on their industry sectors. Industry classification forms the foundation of the tagging system and influences stock selection, portfolio management, and market analysis processes. For information on the broader tagging system, see [Stock Tags](#4.1) and [Stock Pools](#4.2).

## Overview of Industry Classification

The industry classification system in ZVT provides a structured way to categorize stocks based on their business activities. This classification is fundamental to:

1. Assign default main tags to stocks
2. Group stocks for sector-based analysis
3. Create industry-based stock pools
4. Support sector rotation strategies
5. Generate industry-specific reports

Sources: [src/zvt/tag/tag_service.py:339-388](), [src/zvt/tag/tag_models.py:23-28]()

## Data Model

### Industry Classification Diagram

```mermaid
classDiagram
    class IndustryInfo {
        +entity_id: str
        +timestamp: pd.Timestamp
        +id: str
        +industry_name: str
        +description: str
        +main_tag: str
    }
    
    class Block {
        +entity_id: str
        +timestamp: pd.Timestamp
        +id: str
        +code: str
        +name: str
        +category: str
    }
    
    class BlockStock {
        +entity_id: str
        +timestamp: pd.Timestamp
        +id: str
        +stock_id: str
        +stock_code: str
        +stock_name: str
        +code: str
        +name: str
    }
    
    class MainTagInfo {
        +entity_id: str
        +timestamp: pd.Timestamp
        +id: str
        +tag: str
        +tag_reason: str
    }
    
    class StockTags {
        +entity_id: str
        +timestamp: pd.Timestamp
        +id: str
        +main_tag: str
        +main_tag_reason: str
        +main_tags: Dict[str, str]
        +sub_tag: str
        +sub_tag_reason: str
        +sub_tags: Dict[str, str]
        +active_hidden_tags: Dict[str, str]
        +hidden_tags: Dict[str, str]
        +set_by_user: bool
    }
    
    IndustryInfo --> MainTagInfo : maps to
    Block --> BlockStock : contains
    MainTagInfo --> StockTags : used in
    BlockStock --> StockTags : influences
```

Sources: [src/zvt/tag/tag_models.py:23-28](), [src/zvt/tag/tag_service.py:339-388](), [src/zvt/tag/tag_service.py:799-845]()

The data model for industry classification in ZVT involves several key schemas:

1. **IndustryInfo**: Stores industry classifications and their mappings to main tags
2. **Block**: Represents different groupings of stocks, including industries
3. **BlockStock**: Maps individual stocks to their respective blocks (including industry blocks)
4. **MainTagInfo**: Stores the main tag definitions that industries map to
5. **StockTags**: Contains the tag assignments for stocks, including their main tag derived from industry

### Key Fields

| Schema | Field | Description |
|--------|-------|-------------|
| IndustryInfo | industry_name | Name of the industry |
| IndustryInfo | description | Description of the industry |
| IndustryInfo | main_tag | The main tag associated with this industry |
| Block | category | Category of the block ("industry" for industry blocks) |
| Block | name | Name of the industry block |
| BlockStock | stock_id | ID of the stock in this industry |
| MainTagInfo | tag | The tag name |
| StockTags | main_tag | The primary classification tag for a stock |
| StockTags | main_tag_reason | Reason for the main tag assignment |

Sources: [src/zvt/tag/tag_models.py:23-28](), [src/zvt/tag/tag_service.py:339-388]()

## Industry Classification Process

### Industry to Main Tag Mapping Flow

```mermaid
flowchart TD
    subgraph "Data Sources"
        EM["Eastmoney (em)"]
    end

    subgraph "Industry Classification"
        B["Block (category='industry')"]
        BS["BlockStock"]
        II["IndustryInfo"]
        MTI["MainTagInfo"]
    end

    subgraph "Tag Assignment"
        ST["StockTags"]
        MT_I["get_main_tag_by_industry()"]
        BDMT["build_default_main_tag()"]
        BMTIR["build_main_tag_industry_relation()"]
    end

    EM --> B
    B --> BS
    BS --> BDMT
    II --> MT_I
    MT_I --> BDMT
    BDMT --> ST
    BMTIR --> II
    MTI --> BMTIR
```

Sources: [src/zvt/tag/tag_service.py:339-388](), [src/zvt/tag/tag_service.py:706-720](), [src/zvt/tag/tag_service.py:799-845]()

### Process Description

1. **Industry Data Collection**:
   - Industry data is collected from Eastmoney data provider
   - Stored in `Block` schema with category = "industry"
   - Individual stock mappings stored in `BlockStock`

2. **Industry to Main Tag Mapping**:
   - Each industry is mapped to a main tag
   - Mapping is stored in `IndustryInfo.main_tag`
   - The `get_main_tag_by_industry()` function retrieves this mapping

3. **Default Main Tag Assignment**:
   - `build_default_main_tag()` function assigns default main tags to stocks based on their industry
   - For stocks where industry is not found, the default main tag "其他" (Other) is assigned

4. **Main Tag-Industry Relationship Management**:
   - `build_main_tag_industry_relation()` function manages the relationship between main tags and industries
   - Updates the `IndustryInfo` records to reflect the current mapping

Sources: [src/zvt/tag/tag_service.py:339-388](), [src/zvt/tag/tag_service.py:706-720](), [src/zvt/tag/tag_service.py:799-845]()

## API and Usage

### REST API Endpoints

ZVT provides several REST API endpoints for working with industry classifications:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| /api/work/get_industry_info | GET | Retrieve all industry information |
| /api/work/get_main_tag_industry_relation | GET | Get industries mapped to a specific main tag |
| /api/work/build_main_tag_industry_relation | POST | Update the mapping between a main tag and industries |

Sources: [src/zvt/rest/work.py:113-120](), [src/zvt/rest/work.py:123-125](), [src/zvt/rest/work.py:252-256]()

### Service Functions

Key functions for working with industry classifications:

| Function | Purpose |
|----------|---------|
| build_default_main_tag() | Assigns default main tags to stocks based on their industry |
| activate_industry_list() | Sets main tags for stocks in the specified industries |
| get_main_tag_by_industry() | Returns the main tag mapped to a given industry |
| build_main_tag_industry_relation() | Updates the relationship between a main tag and industries |

Sources: [src/zvt/tag/tag_service.py:339-388](), [src/zvt/tag/tag_service.py:706-720](), [src/zvt/tag/tag_service.py:799-845]()

### Example Usage

To update the mapping between a main tag and industries:

```python
# Build a relationship between the "半导体" (Semiconductor) main tag and related industries
relation = MainTagIndustryRelation(
    main_tag="半导体",
    industry_list=["集成电路", "半导体材料", "半导体设备"]
)
build_main_tag_industry_relation(main_tag_industry_relation=relation)
```

To assign default main tags based on industry:

```python
# Build default main tags for all stocks
build_default_main_tag()

# Build default main tags for specific stocks
build_default_main_tag(entity_ids=["stock_sh_600000", "stock_sz_000001"])
```

Sources: [src/zvt/tag/tag_service.py:339-388](), [src/zvt/tag/tag_service.py:799-845]()

## Integration with Other Components

### Industry Classification Integration Diagram

```mermaid
flowchart TD
    subgraph "Industry Classification"
        II["IndustryInfo"]
        B["Block (industry)"]
        BS["BlockStock"]
    end

    subgraph "Tagging System"
        MT["MainTagInfo"]
        ST["StockTags"]
        SP["StockPools"]
    end

    subgraph "Analysis & Reports"
        TQS["TagQuoteStats"]
        QSQ["query_stock_quotes()"]
        QTQ["query_tag_quotes()"]
        RCC["report_core_company()"]
    end

    II --> MT
    B --> BS
    BS --> ST
    MT --> ST
    ST --> SP
    ST --> TQS
    TQS --> QTQ
    ST --> QSQ
    SP --> QSQ
    SP --> QTQ
    QSQ --> RCC
```

Sources: [src/zvt/trading/trading_service.py:232-286](), [src/zvt/trading/trading_service.py:288-328](), [examples/reports/report_core_compay.py:22-74]()

### Integration Details

1. **Stock Pool Creation**:
   - Industry classifications can be used to create stock pools
   - Stocks in the same industry can be grouped for analysis

2. **Market Sector Analysis**:
   - The `query_tag_quotes()` function uses industry-based main tags to analyze sector performance
   - Provides statistics like turnover, change_pct, limit_up_count by sector

3. **Stock Filtering**:
   - Industry classification is used in stock filtering processes
   - Helps in creating industry-focused strategies

4. **Reporting**:
   - Industry classifications are used in reports like "Core Company Report"
   - Helps organize stocks by sector for better analysis

Sources: [src/zvt/trading/trading_service.py:232-286](), [examples/reports/report_core_compay.py:22-74]()

## Practical Examples

### Building Industry Classification

When new industry classifications are received from data providers:

1. Update the `Block` and `BlockStock` tables with new industry data
2. Use `build_main_tag_industry_relation()` to map industries to main tags
3. Run `build_default_main_tag()` to update stock tags based on industry

### Using Industry Classification in Analysis

Industry classification enables sector-based analysis:

```python
# Get quotes for stocks in the semiconductor sector
quotes = query_stock_quotes(QueryStockQuoteModel(
    stock_pool_name="all",
    main_tag="半导体"
))

# Compare performance across different sectors
sector_stats = query_tag_quotes(QueryTagQuoteModel(
    stock_pool_name="all",
    main_tags=["半导体", "消费电子", "新能源", "医药"]
))
```

Sources: [src/zvt/trading/trading_service.py:288-328](), [src/zvt/trading/trading_service.py:331-399]()

## Conclusion

The industry classification system in ZVT provides a structured foundation for categorizing stocks based on their business activities. It seamlessly integrates with the tagging system to automate main tag assignment based on industry information retrieved from external data providers. This classification supports various analytical processes, including sector analysis, stock pool creation, and sector-specific reporting, making it a crucial component of the ZVT framework.

---

# Page: Reporting System

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/domain.png](docs/imgs/domain.png)
- [docs/imgs/pytest.jpg](docs/imgs/pytest.jpg)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/reports/subscriber_emails.json](examples/reports/subscriber_emails.json)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)
- [tests/recorders/eastmoney/test_meta_recorder.py](tests/recorders/eastmoney/test_meta_recorder.py)

</details>



The ZVT Reporting System is designed to automatically generate and distribute financial market insights based on data analysis. It provides mechanisms to identify significant market movements, top-performing securities, and other actionable insights, then deliver these reports to users through various channels like email and financial platforms. This forms a critical component of the ZVT framework's output layer, converting raw data and analysis into actionable information.

## Architecture Overview

The Reporting System serves as a bridge between ZVT's analysis capabilities and end users. It sits on top of the data and analysis layers, consuming their outputs to produce meaningful reports.

### Reporting System Architecture

```mermaid
flowchart TD
    subgraph "Data Sources"
        Data[("SQLite Database")]
    end

    subgraph "Analysis Components"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        Stats["Statistical Analysis"]
    end

    subgraph "Report Generation"
        RTargets["report_targets()"]
        RTopEntities["report_top_entities()"]
        InformUtil["inform()"]
    end

    subgraph "Distribution Channels"
        Email["EmailInformer"]
        Eastmoney["Eastmoney Groups"]
    end

    Data --> Factors
    Data --> Selectors
    Data --> Stats
    
    Factors --> RTargets
    Selectors --> RTargets
    Stats --> RTopEntities
    
    RTargets --> InformUtil
    RTopEntities --> InformUtil
    
    InformUtil --> Email
    InformUtil --> Eastmoney
```

Sources: [examples/report_utils.py:23-119](), [examples/report_utils.py:122-225](), [examples/report_utils.py:228-295]()

## Core Components

### Report Generation Functions

The reporting system is built around three primary functions that work together to generate and distribute reports:

```mermaid
flowchart LR
    subgraph "Core Functions"
        direction TB
        inform["inform()"] --> |"Formats and sends\nreport content"| dist
        report_targets["report_targets()"] --> |"Uses factors to\nidentify targets"| inform
        report_top_entities["report_top_entities()"] --> |"Finds top performers\nby statistics"| inform
        
        subgraph dist["Distribution Methods"]
            email["Email"]
            eastmoney["Eastmoney Groups"]
        end
    end
```

Sources: [examples/report_utils.py:23-119](), [examples/report_utils.py:122-225](), [examples/report_utils.py:228-295]()

#### inform()

The `inform()` function is the central message formatting and distribution component. It takes entity data, formats it according to specified parameters, and sends it through configured channels.

Key features:
- Groups stocks by tag or topic
- Formats messages with entity names and codes
- Distributes to email and Eastmoney platforms
- Handles errors gracefully

Sources: [examples/report_utils.py:23-119]()

#### report_targets()

The `report_targets()` function uses the Factor System to identify trading targets and generate reports:

```
report_targets(
    factor_cls: Type[Factor],  # The factor class used to identify targets
    entity_provider,           # Data provider for entity information
    data_provider,             # Data provider for market data
    title,                     # Report title
    entity_type="stock",       # Type of entity (stock, stockhk, etc.)
    informer: EmailInformer,   # Distribution channel
    em_group=None,             # Eastmoney group name
    ...                        # Additional parameters
)
```

This function:
1. Gets the latest market data
2. Applies filters (volume, turnover, etc.)
3. Creates and applies the specified factor
4. Gets targets identified by the factor
5. Calls `inform()` to distribute the report

Sources: [examples/report_utils.py:122-225]()

#### report_top_entities()

The `report_top_entities()` function uses statistical analysis to identify top-performing entities:

```
report_top_entities(
    entity_provider,           # Data provider for entity information
    data_provider,             # Data provider for market data
    periods=None,              # Time periods to analyze
    ignore_new_stock=True,     # Whether to ignore newly listed stocks
    ignore_st=True,            # Whether to ignore ST stocks (special treatment)
    entity_type="stock",       # Type of entity
    top_count=30,              # Number of top entities to return
    turnover_threshold=100000000,  # Minimum turnover requirement
    ...                        # Additional parameters
)
```

This function:
1. Gets the latest market data
2. Calls `get_top_performance_entities_by_periods()` to identify top performers
3. Optionally includes limit-up stocks
4. Calls `inform()` to distribute the report

Sources: [examples/report_utils.py:228-295]()

### Distribution Channels

The reporting system supports two primary distribution channels:

1. **Email**: Uses the `EmailInformer` class to send reports via email to subscribers
2. **Eastmoney Groups**: Uses the `add_to_eastmoney()` function to share reports to Eastmoney platform groups

#### Email Distribution

The email distribution is configured by:
- Email username and credentials in ZVT configuration
- Subscriber list in JSON format

Sources: [examples/reports/subscriber_emails.json:1-4]()

#### Eastmoney Integration

Reports can be shared to Eastmoney Groups through the `add_to_eastmoney()` function, which organizes entities by groups and shares them to the platform.

Sources: [examples/report_utils.py:87-99]()

## Report Types

The reporting system can generate several types of reports:

### Top Performance Reports

Reports on the best-performing entities (stocks, blocks, etc.) over various time periods:

- Short-term top performers
- Medium-term top performers 
- Industry and concept leaders

```mermaid
flowchart TD
    TopStats["get_top_performance_entities_by_periods()"] --> |"Identifies top performers"| Report["Top Performance Report"]
    Report --> Short["Short-term Top Stocks"]
    Report --> Medium["Medium-term Top Stocks"]
    Report --> Industry["Top Industries"]
    Report --> Concept["Top Concepts"]
```

Sources: [examples/reports/report_tops.py:21-54](), [examples/reports/report_tops.py:72-116]()

### Volume Up Reports

Reports on stocks that have broken through important moving averages with increased volume:

- Volume up small-cap stocks
- Volume up large-cap stocks
- Hong Kong stocks with volume breakouts

Sources: [examples/reports/report_vol_up.py:21-51](), [examples/reports/report_vol_up.py:54-74]()

### Bull Reports

Reports focused on identifying bullish stocks and market trends based on technical indicators.

### Core Company Reports

Reports providing fundamental analysis of core companies based on factors like financial performance, valuation metrics, etc.

## Scheduling and Automation

The reporting system uses `BackgroundScheduler` from the APScheduler library to automate the generation and distribution of reports at specified times:

```python
# Schedule top stocks report on weekdays at 17:00
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_top_stocks():
    # Report generation code
```

Sources: [examples/reports/report_tops.py:21-21](), [examples/reports/report_vol_up.py:21-21]()

## Integration with Other ZVT Systems

The Reporting System integrates with several other systems in the ZVT framework:

```mermaid
flowchart TD
    subgraph "Data System"
        DB[("SQLite Database")]
        DataAPI["Data API"]
    end
    
    subgraph "Analysis System"
        Factors["Factor System"]
        Selectors["Stock Selection"]
        Stats["Performance Statistics"]
    end
    
    subgraph "Tagging System"
        Tags["Stock Tags"]
        Topics["Hot Topics"]
    end
    
    subgraph "Reporting System"
        RTargets["report_targets()"]
        RTopEntities["report_top_entities()"]
        Inform["inform()"]
        Distribution["Distribution Channels"]
    end
    
    DB --> DataAPI
    DataAPI --> Factors
    DataAPI --> Selectors
    DataAPI --> Stats
    
    Factors --> RTargets
    Selectors --> RTargets
    Stats --> RTopEntities
    
    Tags --> Inform
    Topics --> Inform
    
    RTargets --> Inform
    RTopEntities --> Inform
    Inform --> Distribution
```

Sources: [examples/report_utils.py:122-225](), [examples/report_utils.py:228-295](), [examples/report_utils.py:23-119]()

### Data System Integration

The Reporting System queries data from the ZVT Data System using:
- `get_latest_kdata_date()` - To get the latest available data date
- `get_entities()` - To retrieve entity information
- `query_data()` - To fetch specific data points

Sources: [src/zvt/contract/api.py:573-652](), [src/zvt/api/kdata.py:41-52]()

### Analysis System Integration

The Reporting System leverages the Analysis System through:
- Using factors to identify trading targets
- Utilizing stock selectors to filter entities
- Employing statistical functions to measure performance

Sources: [src/zvt/api/stats.py:62-161](), [src/zvt/api/stats.py:431-525]()

### Tagging System Integration

The Reporting System uses the Tagging System to:
- Group stocks by tags in reports
- Organize stocks by topics for more meaningful insights

Sources: [examples/report_utils.py:61-83](), [examples/utils.py:37-137]()

## Usage Examples

### Basic Usage Example

To generate and send a report on top-performing stocks:

```python
from zvt.informer import EmailInformer
from examples.report_utils import report_top_entities

# Create an email informer
email_informer = EmailInformer()

# Generate and send a report on top-performing stocks
report_top_entities(
    entity_type="stock",
    entity_provider="em",
    data_provider="em",
    periods=[*range(1, 15)],  # Analyze performance over 1-15 days
    ignore_new_stock=True,
    ignore_st=True,
    top_count=30,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02,
    informer=email_informer,
    title="Top Performing Stocks",
    em_group="Top Stocks"
)
```

### Scheduled Report Example

To schedule automated reports:

```python
from apscheduler.schedulers.background import BackgroundScheduler
from zvt.informer import EmailInformer
from examples.report_utils import report_top_entities

# Create scheduler
sched = BackgroundScheduler()

# Create email informer
email_informer = EmailInformer()

# Schedule daily report at 17:00 on weekdays
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def daily_top_stocks_report():
    report_top_entities(
        entity_type="stock",
        entity_provider="em",
        data_provider="em",
        periods=[*range(1, 15)],
        top_count=30,
        informer=email_informer,
        title="Daily Top Stocks"
    )

# Start the scheduler
sched.start()
```

## Summary

The ZVT Reporting System transforms data and analysis into actionable insights through automated report generation and distribution. It integrates with other systems in the ZVT framework to provide comprehensive market analysis and trading signals to users through email and financial platforms. The system is highly customizable, allowing users to create various types of reports based on different criteria and distribute them through multiple channels.

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/normal_data.png](docs/source/_static/normal_data.png)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_bull.py](examples/reports/report_bull.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/requirements.txt](examples/requirements.txt)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py](src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)

</details>



The Report Generation system in ZVT (Zhou Variable Trading) provides functionality for automatically generating and distributing analytical reports about stock performance, market trends, and financial metrics. These reports can be scheduled to run at specific times and distributed via email or the Eastmoney platform (a Chinese financial information portal).

For information about email subscription configuration, see [Email Subscription](#5.2). For information about Eastmoney integration details, see [Eastmoney Integration](#5.3).

## Architecture Overview

The Report Generation system employs a pipeline architecture that flows from data selection through analysis to distribution.

### Report Generation Workflow

```mermaid
flowchart TD
    subgraph "Data Selection"
        getLatestKdataDate["get_latest_kdata_date()"]
        getEntityIds["get_entity_ids_by_filter()"]
        getTopEntities["get_top_performance_entities_by_periods()"]
        getLimitUpStocks["get_limit_up_stocks()"]
        getEntityListByCap["get_entity_list_by_cap()"]
    end
    
    subgraph "Analysis"
        factorAnalysis["Factor.get_targets()"]
        performanceStats["get_top_entities()"]
    end
    
    subgraph "Report Generation"
        reportTargets["report_targets()"]
        reportTopEntities["report_top_entities()"]
        inform["inform()"]
    end
    
    subgraph "Distribution"
        emailInformer["EmailInformer.send_message()"]
        addToEastmoney["add_to_eastmoney()"]
    end
    
    getLatestKdataDate --> getEntityIds
    getLatestKdataDate --> getTopEntities
    getLatestKdataDate --> getLimitUpStocks
    getLatestKdataDate --> getEntityListByCap
    
    getEntityIds & getTopEntities & getLimitUpStocks & getEntityListByCap --> reportTargets
    getEntityIds & getTopEntities & getLimitUpStocks & getEntityListByCap --> reportTopEntities
    
    reportTargets --> factorAnalysis
    reportTopEntities --> performanceStats
    
    factorAnalysis & performanceStats --> inform
    
    inform --> emailInformer
    inform --> addToEastmoney
```

Sources:
- [examples/report_utils.py:122-226]()
- [examples/report_utils.py:228-295]()
- [src/zvt/api/kdata.py:41-52]()
- [src/zvt/api/selector.py:29-62]()
- [src/zvt/api/stats.py:62-160]()

### Code Component Relationships

```mermaid
flowchart TD
    subgraph "Report Generators"
        reportTops["report_tops.py"]
        reportVolUp["report_vol_up.py"]
        reportBull["report_bull.py"]
    end
    
    subgraph "Report Utilities"
        reportUtils["report_utils.py"]
        inform["inform()"]
        reportTargets["report_targets()"] 
        reportTopEntities["report_top_entities()"]
    end
    
    subgraph "Data APIs"
        statsAPI["stats.py"]
        selectorAPI["selector.py"]
        kdataAPI["kdata.py"]
    end
    
    subgraph "Distribution"
        informer["EmailInformer"]
        eastmoneyUtils["inform_utils.py"]
    end
    
    reportTops -->|"calls"| reportTopEntities
    reportVolUp -->|"calls"| reportTargets
    reportBull -->|"calls"| reportTargets
    
    reportTargets -->|"uses"| statsAPI
    reportTargets -->|"uses"| inform
    reportTopEntities -->|"uses"| statsAPI
    reportTopEntities -->|"uses"| inform
    
    inform -->|"uses"| informer
    inform -->|"calls"| eastmoneyUtils
    
    statsAPI -->|"uses"| kdataAPI
    selectorAPI -->|"uses"| kdataAPI
    
    reportUtils -.->|"contains"| inform & reportTargets & reportTopEntities
```

Sources:
- [examples/reports/report_tops.py]()
- [examples/reports/report_vol_up.py]()
- [examples/reports/report_bull.py]()
- [examples/report_utils.py]()
- [src/zvt/api/stats.py]()
- [src/zvt/api/selector.py]()

## Core Report Generation Functions

The report generation system revolves around three key functions:

### 1. report_targets()

```python
def report_targets(
    factor_cls: Type[Factor],
    entity_provider,
    data_provider,
    title,
    entity_type="stock",
    informer: EmailInformer = None,
    em_group=None,
    em_group_over_write=True,
    filter_by_volume=True,
    adjust_type=None,
    start_timestamp="2019-01-01",
    **factor_kv
)
```

This function:
1. Retrieves the latest data date using `get_latest_kdata_date()`
2. Optionally filters entities by volume
3. Creates and applies a factor to identify target entities
4. Calls `inform()` to format and distribute the report

Sources:
- [examples/report_utils.py:122-226]()

### 2. report_top_entities()

```python
def report_top_entities(
    entity_provider,
    data_provider,
    periods=None,
    ignore_new_stock=True,
    ignore_st=True,
    entity_ids=None,
    entity_type="stock",
    adjust_type=None,
    top_count=30,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02,
    informer: EmailInformer = None,
    title="最强",
    em_group=None,
    em_group_over_write=True,
    return_type=TopType.positive,
    include_limit_up=False
)
```

This function:
1. Gets the latest data date
2. Calls `get_top_performance_entities_by_periods()` to find top-performing entities
3. Optionally includes limit-up stocks
4. Calls `inform()` to format and distribute the report

Sources:
- [examples/report_utils.py:228-295]()

### 3. inform()

```python
def inform(
    action: EmailInformer,
    entity_ids,
    target_date,
    title,
    entity_provider,
    entity_type,
    em_group,
    em_group_over_write,
    em_group_over_write_tag=False,
    group_by_topic=False,
    group_by_tag=True,
    special_hidden_tag="北交所"
)
```

This function:
1. Fetches entity details using `get_entities()`
2. Optionally groups entities by topic or tag
3. Formats the report message
4. Sends the message via email using `EmailInformer.send_message()`
5. Adds entities to Eastmoney groups using `add_to_eastmoney()` if specified

Sources:
- [examples/report_utils.py:23-119]()

## Entity Selection Methods

The system uses various methods to select entities for reporting:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `get_top_performance_entities_by_periods()` | Identifies top-performing entities across multiple time periods | `periods`, `top_count`, `return_type` |
| `get_entity_list_by_cap()` | Selects entities by market capitalization | `cap_start`, `cap_end` |
| `get_limit_up_stocks()` | Gets stocks that hit the upper limit | `timestamp` |
| `get_top_volume_entities()` | Gets entities with highest trading volume | `pct`, `threshold` |

Sources:
- [src/zvt/api/stats.py:62-160]()
- [src/zvt/api/stats.py:357-391]()
- [src/zvt/api/selector.py:65-68]()
- [src/zvt/api/selector.py:223-254]()

## Report Types

The framework includes several specialized report generators:

### 1. Top Performance Reports

Generated by `report_tops.py`, these reports identify the best-performing stocks and blocks over various time periods.

Example function:
```python
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_top_stocks():
    # Get latest data date
    target_date = get_latest_kdata_date(provider="em", entity_type="stock", adjust_type=AdjustType.hfq)
    
    # Get short-term top performers
    selected = get_top_stocks(target_date=target_date, return_type="short")
    
    # Generate and send report
    inform(
        email_informer,
        entity_ids=selected,
        target_date=target_date,
        title=f"stock 短期最强({len(selected)})",
        entity_provider="em",
        entity_type="stock",
        em_group="短期最强",
        em_group_over_write=True,
        em_group_over_write_tag=True,
    )
```

Sources:
- [examples/reports/report_tops.py:21-52]()

### 2. Volume-Up Reports

Generated by `report_vol_up.py`, these reports identify stocks with significant volume increases that break through moving averages.

Example function:
```python
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_vol_up_stocks():
    provider = "em"
    entity_type = "stock"
    target_date = get_latest_kdata_date(provider=provider, entity_type=entity_type, adjust_type=AdjustType.hfq)
    selected = get_top_stocks(target_date=target_date, return_type="small_vol_up")

    inform(
        email_informer,
        entity_ids=selected,
        target_date=target_date,
        title=f"stock 放量突破(半)年线小市值股票({len(selected)})",
        entity_provider=provider,
        entity_type=entity_type,
        em_group="年线股票",
        em_group_over_write=True,
        em_group_over_write_tag=False,
    )
```

Sources:
- [examples/reports/report_vol_up.py:21-51]()

### 3. Bull Reports

Generated by `report_bull.py`, these reports identify stocks and blocks with bullish patterns using the `BullAndUpFactor`.

Example function:
```python
@sched.scheduled_job("cron", hour=18, minute=0, day_of_week="mon-fri")
def report_bull():
    target_date = get_latest_kdata_date(entity_type="stock", adjust_type=AdjustType.hfq, provider="em")
    entity_ids = get_middle_and_big_stock(timestamp=target_date)

    report_targets(
        factor_cls=BullAndUpFactor,
        entity_provider="em",
        data_provider="em",
        title="bull股票",
        entity_type="stock",
        informer=email_informer,
        em_group="bull股票",
        em_group_over_write=False,
        filter_by_volume=False,
        adjust_type=AdjustType.hfq,
        start_timestamp="2019-01-01",
        turnover_threshold=300000000,
        turnover_rate_threshold=0.02,
        entity_ids=entity_ids,
    )
```

Sources:
- [examples/reports/report_bull.py:20-40]()

## Grouping and Classification

The report generation system provides two ways to group entities for better organization:

### 1. Grouping by Tag

The `inform()` function can group entities by tags using the `group_by_tag` parameter. This uses the tagging system defined in ZVT to categorize stocks by industry, theme, or other classifications.

```python
sorted_entities = group_stocks_by_tag(entities=entities, hidden_tags=main_line_hidden_tags)
```

Sources:
- [examples/report_utils.py:61-68]()

### 2. Grouping by Topic

When `group_by_topic` is set to True, stocks are grouped by news topics by analyzing recent news. This uses the `StockNews` entity and the `msg_group_stocks_by_topic()` function.

```python
if group_by_topic and (entity_type == "stock"):
    StockNews.record_data(
        entity_ids=entity_ids,
        provider="em",
        force_update=False,
        sleeping_time=0.05,
        day_data=True,
    )
    msg = msg_group_stocks_by_topic(entities=entities, threshold=1, days_ago=60)
```

Sources:
- [examples/report_utils.py:47-58]()
- [examples/utils.py:118-137]()

## Scheduling and Automation

Reports are generated on a schedule using `BackgroundScheduler` from APScheduler:

| Report Type | Schedule | Function |
|-------------|----------|----------|
| Top Stocks | Weekdays at 17:00 | `report_top_stocks()` |
| Top Blocks/Industries | Weekdays at 17:30 | `report_top_blocks()` |
| Top Hong Kong Stocks | Weekdays at 17:30 | `report_top_stockhks()` |
| Volume-Up Stocks | Weekdays at 17:00 | `report_vol_up_stocks()` |
| Volume-Up Hong Kong Stocks | Weekdays at 17:30 | `report_vol_up_stockhks()` |
| Bull Stocks and Blocks | Weekdays at 18:00 | `report_bull()` |

Example scheduler setup:
```python
sched = BackgroundScheduler()

@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_top_stocks():
    # Report generation code

sched.start()
```

Sources:
- [examples/reports/report_tops.py:16-22]()
- [examples/reports/report_vol_up.py:16-22]()
- [examples/reports/report_bull.py:16-20]()

## Distribution Methods

The report generation system supports two primary distribution methods:

### 1. Email Distribution

Reports are sent via email using the `EmailInformer` class:

```python
action.send_message(zvt_config["email_username"], f"{target_date} {title}", msg)
```

Sources:
- [examples/report_utils.py:118-119]()

### 2. Eastmoney Groups

Reports can be posted to Eastmoney groups (a feature of the Eastmoney platform) using `add_to_eastmoney()`:

```python
add_to_eastmoney(codes=codes, entity_type=entity_type, group=em_group, over_write=em_group_over_write)
```

Sources:
- [examples/report_utils.py:87-107]()

## Usage Examples

### Example 1: Generating a Top Performance Report

```python
report_top_entities(
    entity_type="block",
    entity_provider="em",
    data_provider="em",
    periods=[*range(2, 30)],
    ignore_new_stock=False,
    ignore_st=False,
    adjust_type=None,
    top_count=10,
    turnover_threshold=0,
    turnover_rate_threshold=0,
    informer=email_informer,
    em_group="最强行业",
    title="最强行业",
    em_group_over_write=True,
    return_type=TopType.positive,
    entity_ids=entity_ids,
)
```

Sources:
- [examples/reports/report_tops.py:76-94]()

### Example 2: Using a Technical Factor for Report Generation

```python
report_targets(
    factor_cls=VolumeUpMaFactor,
    entity_provider="em",
    data_provider="em",
    informer=email_informer,
    em_group="年线股票",
    title="放量突破(半)年线港股",
    entity_type="stockhk",
    em_group_over_write=False,
    filter_by_volume=False,
    adjust_type=AdjustType.hfq,
    start_timestamp="2021-01-01",
    # factor args
    windows=[120, 250],
    over_mode="or",
    up_intervals=60,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.01,
)
```

Sources:
- [examples/reports/report_vol_up.py:56-74]()

This comprehensive report generation system enables ZVT users to receive timely, automated analysis of stock market trends and opportunities across different market segments and time horizons.

---

# Page: Email Subscription

# Email Subscription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/domain.png](docs/imgs/domain.png)
- [docs/imgs/pytest.jpg](docs/imgs/pytest.jpg)
- [examples/reports/subscriber_emails.json](examples/reports/subscriber_emails.json)
- [tests/recorders/eastmoney/test_meta_recorder.py](tests/recorders/eastmoney/test_meta_recorder.py)

</details>



The Email Subscription system in ZVT provides a mechanism for distributing automatically generated financial analysis reports to users via email. This page documents the design, configuration, and usage of the email subscription functionality within ZVT's reporting architecture. For information about report generation, see [Report Generation](#5.1), and for details on Eastmoney platform distribution, see [Eastmoney Integration](#5.3).

## System Overview

The Email Subscription system is integrated into ZVT's broader reporting architecture, enabling automatic distribution of various financial reports to subscribed users. It serves as one of the primary distribution channels for the platform's analytical outputs.

```mermaid
flowchart TD
    subgraph "Reporting System"
        report_targets["report_targets()"]
        report_top_entities["report_top_entities()"]
        inform["inform()"]
    end

    subgraph "Distribution Channels"
        EmailInformer["EmailInformer"]
        EastMoneyGroups["Eastmoney Groups"]
    end

    subgraph "Configuration"
        subscriber_emails["subscriber_emails.json"]
        email_settings["Email Settings"]
    end

    report_targets --> inform
    report_top_entities --> inform
    inform --> EmailInformer
    inform --> EastMoneyGroups
    subscriber_emails --> EmailInformer
    email_settings --> EmailInformer
```

Sources: `examples/reports/subscriber_emails.json`

## Subscription Management

The Email Subscription system manages subscribers through a simple JSON file that contains a list of email addresses to which reports will be distributed.

```mermaid
flowchart LR
    subgraph "Subscription Configuration"
        JSON["subscriber_emails.json"]
    end

    subgraph "User Management"
        add_subscriber["Add Subscriber"]
        remove_subscriber["Remove Subscriber"]
        list_subscribers["List Subscribers"]
    end

    add_subscriber --> JSON
    JSON --> list_subscribers
    remove_subscriber --> JSON
```

Sources: `examples/reports/subscriber_emails.json`

### Subscriber List Configuration

Subscribers are configured in a JSON file that contains an array of email addresses. This file is typically located at `examples/reports/subscriber_emails.json` and follows this format:

```json
[
  "user1@example.com",
  "user2@example.com"
]
```

To add or remove subscribers, you simply need to edit this JSON file, adding or removing email addresses as needed.

Sources: `examples/reports/subscriber_emails.json`

## Email Report Distribution Process

The email report distribution process is handled by the reporting system's `inform()` function, which is responsible for sending generated reports to subscribers through the configured distribution channels.

```mermaid
sequenceDiagram
    participant Reporter as "Reporting System"
    participant Informer as "inform()"
    participant EmailInformer as "EmailInformer"
    participant Subscribers as "Subscribers"
    
    Reporter->>Informer: "Generate report"
    Informer->>EmailInformer: "Distribute report"
    EmailInformer->>EmailInformer: "Load subscriber list"
    loop For each subscriber
        EmailInformer->>Subscribers: "Send report email"
    end
```

Sources: System Overview diagrams

## Integration with Report Types

The Email Subscription system is designed to distribute various types of reports generated by ZVT. The system integrates with different report types to provide comprehensive analysis to subscribers.

```mermaid
flowchart TD
    subgraph "Report Types"
        top_performance["Top Performance Reports"]
        bull_reports["Bull Reports"]
        core_company["Core Company Reports"]
    end

    subgraph "Reporting System"
        report_targets["report_targets()"]
        report_top_entities["report_top_entities()"]
        inform["inform()"]
    end

    subgraph "Distribution"
        EmailInformer["EmailInformer"]
    end

    top_performance --> report_top_entities
    bull_reports --> report_targets
    core_company --> report_targets
    
    report_targets --> inform
    report_top_entities --> inform
    
    inform --> EmailInformer
```

Sources: System Overview diagrams

### Supported Report Types

The Email Subscription system supports distribution of various report types:

| Report Type | Description | Related Wiki Page |
|-------------|-------------|------------------|
| Top Performance Reports | Reports focusing on top-performing stocks based on various metrics | [Top Performance Reports](#5.4.1) |
| Bull Reports | Reports focused on bullish stocks and market trends | [Bull Reports](#5.4.2) |
| Core Company Reports | Reports focused on fundamental analysis of core companies | [Core Company Reports](#5.4.3) |

## Usage Examples

Here are some common usage scenarios for the Email Subscription system:

### Adding a Subscriber

To add a new subscriber, edit the `subscriber_emails.json` file to include the new email address:

1. Open `examples/reports/subscriber_emails.json`
2. Add the new email address to the array
3. Save the file

### Setting Up Automated Report Distribution

To set up automated report distribution using the Email Subscription system:

1. Configure the subscriber list in `subscriber_emails.json`
2. Set up a scheduled task to run the reporting functions
3. The reports will be automatically sent to all subscribers via email

## Architecture Details

The Email Subscription system is built on a simple but effective architecture that integrates with ZVT's broader reporting framework.

```mermaid
classDiagram
    class EmailInformer {
        +send_email()
        +load_subscribers()
        +format_report()
    }
    
    class ReportingSystem {
        +report_targets()
        +report_top_entities()
        +inform()
    }
    
    class SubscriberManager {
        +add_subscriber()
        +remove_subscriber()
        +list_subscribers()
    }
    
    ReportingSystem --> EmailInformer: uses
    SubscriberManager --> EmailInformer: configures
```

Sources: System Overview diagrams

## Summary

The Email Subscription system in ZVT provides a straightforward mechanism for distributing financial analysis reports to users via email. By managing a simple list of subscriber email addresses in a JSON file, the system enables automated distribution of various report types to interested users. The system integrates with ZVT's reporting framework, particularly the `inform()` function, to ensure that generated reports reach their intended audience efficiently.

To extend or modify the Email Subscription system, developers should focus on the interaction between the reporting functions and the email distribution mechanism, as well as the management of the subscriber list.

---

# Page: Eastmoney Integration

# Eastmoney Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/domain.png](docs/imgs/domain.png)
- [docs/imgs/pytest.jpg](docs/imgs/pytest.jpg)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/reports/subscriber_emails.json](examples/reports/subscriber_emails.json)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)
- [tests/recorders/eastmoney/test_meta_recorder.py](tests/recorders/eastmoney/test_meta_recorder.py)

</details>



This document explains how ZVT (Zhou Variable Trading) integrates with Eastmoney, a major financial data provider and community platform in Chinese markets. The integration serves two primary purposes:

1. Using Eastmoney as a data source for market information
2. Distributing analysis results to Eastmoney Groups for sharing and collaboration

For information about other data providers, see [Data Providers](#2.2).

## Overview of Eastmoney Integration

Eastmoney integration enables ZVT to both collect market data and share analysis results. The following diagram illustrates how Eastmoney fits into the ZVT architecture:

```mermaid
flowchart TD
    subgraph "Data Collection"
        EM["Eastmoney Data API"]
        EMR["Eastmoney Recorders"]
        DB[(SQLite Database)]
    end
    
    subgraph "Analysis System"
        Factors["Factor System"]
        Selectors["Stock Selectors"]
        Stats["Statistical Analysis"]
    end
    
    subgraph "Report Distribution"
        ReportUtils["inform() & report_utils.py"]
        AddToEM["add_to_eastmoney()"]
        EMGroups["Eastmoney Groups"]
    end
    
    EM --> EMR
    EMR --> DB
    DB --> Factors
    DB --> Selectors
    DB --> Stats
    Factors & Selectors & Stats --> ReportUtils
    ReportUtils --> AddToEM
    AddToEM --> EMGroups
```

Sources: [examples/report_utils.py:17-17](), [examples/report_utils.py:87-99]()

## Eastmoney Report Distribution System

A key capability of ZVT is its ability to share analysis results with Eastmoney Groups. This allows analysts to distribute their insights to a community of traders and investors on the Eastmoney platform.

### Report Distribution Flow

The following sequence diagram shows how analysis results flow from ZVT to Eastmoney Groups:

```mermaid
sequenceDiagram
    participant U as "User"
    participant RT as "report_tops.py"
    participant RU as "report_utils.py"
    participant I as "inform()"
    participant ATE as "add_to_eastmoney()"
    participant EMG as "Eastmoney Groups"
    
    U->>RT: Run report_top_stocks()
    RT->>RU: Call report_top_entities()
    RU->>I: Call inform() with entity_ids
    I->>ATE: Call add_to_eastmoney() with codes
    Note over I,ATE: For specific groups
    ATE->>EMG: Add stocks to Eastmoney Group
    Note over ATE,EMG: With grouping options
```

Sources: [examples/reports/report_tops.py:21-52](), [examples/report_utils.py:87-100](), [examples/report_utils.py:227-295]()

### The `inform` Function

The `inform` function in `report_utils.py` is the primary mechanism for distributing reports to Eastmoney Groups. It processes lists of entities (typically stocks) and organizes them for distribution.

Key parameters include:

| Parameter | Description |
|-----------|-------------|
| `action` | EmailInformer instance to handle notifications |
| `entity_ids` | List of entity IDs to include in the report |
| `target_date` | Date for the report |
| `title` | Report title |
| `entity_provider` | Data provider (e.g., "em" for Eastmoney) |
| `entity_type` | Type of entity (e.g., "stock", "block") |
| `em_group` | Target Eastmoney Group name |
| `em_group_over_write` | Whether to overwrite existing data |
| `em_group_over_write_tag` | Whether to overwrite existing tags |
| `group_by_tag` | Whether to group entities by tag |
| `group_by_topic` | Whether to group by topic |

The function can organize stocks by tags ("main line", "others", "special") or by topics based on news, allowing for structured presentation of analysis results.

Sources: [examples/report_utils.py:23-119]()

### The `add_to_eastmoney` Function

The `add_to_eastmoney` function handles the actual communication with Eastmoney's platform to add stocks to groups. It's imported from `zvt.informer.inform_utils` and is called by the `inform` function.

Basic usage pattern:

```python
add_to_eastmoney(
    codes=[entity.code for entity in entities],  # List of stock codes
    entity_type="stock",                         # Entity type
    group="Top Performers",                      # Eastmoney Group name
    over_write=True                              # Whether to overwrite
)
```

Sources: [examples/report_utils.py:17-17](), [examples/report_utils.py:87-106]()

## Report Types

ZVT supports sharing various types of analyses with Eastmoney Groups through dedicated report modules:

### Top Performance Reports

Reports top-performing entities based on price change over specified periods:

```python
report_top_entities(
    entity_type="stock",
    entity_provider="em",
    data_provider="em",
    periods=[30, 60],
    top_count=20,
    informer=email_informer,
    em_group="Short-term Top Performers",
    em_group_over_write=True
)
```

Sources: [examples/reports/report_tops.py:21-52](), [examples/report_utils.py:228-295]()

### Volume Breakout Reports

Reports stocks with significant volume increases that are breaking through moving averages:

```python
report_targets(
    factor_cls=VolumeUpMaFactor,
    entity_provider="em",
    data_provider="em",
    informer=email_informer,
    em_group="Volume Breakout Stocks",
    title="Volume Breaking MA",
    entity_type="stock",
    em_group_over_write=True
)
```

Sources: [examples/reports/report_vol_up.py:21-51](), [examples/report_utils.py:122-225]()

## Scheduled Reporting

ZVT includes scheduled tasks for automatic reporting to Eastmoney Groups. These use `BackgroundScheduler` from the `apscheduler` library to run at specified times:

```python
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_top_stocks():
    # Report top-performing stocks to Eastmoney Groups
    ...

@sched.scheduled_job("cron", hour=17, minute=30, day_of_week="mon-fri") 
def report_top_blocks():
    # Report top-performing industry and concept blocks
    ...
```

This allows for automated daily updates to Eastmoney Groups with fresh analysis results.

Sources: [examples/reports/report_tops.py:21-22](), [examples/reports/report_tops.py:72-73](), [examples/reports/report_vol_up.py:21-22](), [examples/reports/report_vol_up.py:54-55]()

## Advanced Grouping Options

ZVT offers sophisticated ways to group stocks when sharing to Eastmoney Groups:

### Grouping by Tags

When `group_by_tag=True`, stocks are sorted into categories:
- "Main line" stocks go to the "主线" (Main Line) group
- "Special" stocks go to a designated special group
- Others go to a general group

```python
inform(
    email_informer,
    entity_ids=selected,
    target_date=target_date,
    title=f"stock 中期最强({len(selected)})",
    entity_provider=provider,
    entity_type=entity_type,
    em_group="中期最强",
    em_group_over_write=True,
    em_group_over_write_tag=False,
    group_by_tag=True
)
```

Sources: [examples/report_utils.py:60-100]()

### Grouping by Topics

When `group_by_topic=True`, stocks are grouped based on news sentiment analysis using the `StockNews` recorder and the `msg_group_stocks_by_topic` function.

This creates thematic groupings based on recent news trends, making it easier to identify sector rotations and emerging themes.

Sources: [examples/report_utils.py:47-58](), [examples/utils.py:118-137]()

## Configuration

To enable Eastmoney integration, you need to configure:

1. Email settings for the `EmailInformer` used during reporting
2. Subscriber emails (for receiving notifications)

Email configuration is set in the ZVT configuration file, while subscribers are defined in a JSON file:

```json
[
  "test@qq.com",
  "test1@qq.com"
]
```

Sources: [examples/reports/subscriber_emails.json:1-4]()

## Usage Examples

### Example 1: Basic Report to Eastmoney Group

```python
from zvt.informer import EmailInformer
from examples.report_utils import inform

# Create an email informer
email_informer = EmailInformer()

# Share a list of stocks with an Eastmoney Group
inform(
    action=email_informer,
    entity_ids=['stock_sh_600000', 'stock_sh_601318'],
    target_date='2023-01-01',
    title="Recommended Stocks",
    entity_provider="em",
    entity_type="stock",
    em_group="Recommendations",
    em_group_over_write=True
)
```

### Example 2: Scheduled Reports for Top Performers

```python
from apscheduler.schedulers.background import BackgroundScheduler
from zvt.informer import EmailInformer
from examples.report_utils import report_top_entities
from zvt.api.stats import TopType

sched = BackgroundScheduler()
email_informer = EmailInformer()

@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def daily_report():
    report_top_entities(
        entity_type="stock",
        entity_provider="em",
        data_provider="em",
        periods=[1, 3, 5],  # Check 1, 3, and 5 day performance
        top_count=20,
        informer=email_informer,
        em_group="Daily Top Performers",
        title="Daily Top Stocks",
        em_group_over_write=True,
        return_type=TopType.positive
    )

sched.start()
```

Sources: [examples/reports/report_tops.py:20-53]()

### Example 3: Reporting Industry and Concept Groups

```python
from zvt.domain import Block, BlockCategory
from zvt.informer import EmailInformer
from examples.report_utils import report_top_entities

email_informer = EmailInformer()

# Get industry block IDs
df = Block.query_data(
    filters=[Block.category == BlockCategory.industry.value], 
    index="entity_id"
)
entity_ids = df.index.tolist()

# Report top performing industries
report_top_entities(
    entity_type="block",
    entity_provider="em",
    data_provider="em",
    periods=range(2, 30),
    top_count=10,
    informer=email_informer,
    em_group="Top Industries",
    title="Top Industries",
    em_group_over_write=True,
    entity_ids=entity_ids
)
```

Sources: [examples/reports/report_tops.py:76-94]()

## Summary

The Eastmoney integration in ZVT provides a comprehensive system for both data collection and report distribution. By automating the distribution of analysis results to Eastmoney Groups, ZVT enables a streamlined workflow where insights can be regularly shared with a community of traders and investors. The flexible grouping options and scheduled reporting capabilities make this integration particularly powerful for professional analysts and fund managers who want to distribute their research efficiently.

---

# Page: Report Types

# Report Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/normal_data.png](docs/source/_static/normal_data.png)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/__init__.py](examples/reports/__init__.py)
- [examples/reports/report_bull.py](examples/reports/report_bull.py)
- [examples/reports/report_core_compay.py](examples/reports/report_core_compay.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/requirements.txt](examples/requirements.txt)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py](src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)

</details>



This page documents the various report types available in the ZVT (Zhou Variable Trading) framework. Reports in ZVT transform financial analysis results into structured, distributable insights that can be delivered via email or shared through platforms like Eastmoney. For information about report generation mechanisms, see [Report Generation](#5.1), and for distribution methods, see [Email Subscription](#5.2) and [Eastmoney Integration](#5.3).

## Report Generation Architecture

The following diagram illustrates how reports are generated and distributed within ZVT:

```mermaid
graph TD
    subgraph "Data Sources"
        KdataDB[("Kdata Database")]
        FundamentalDB[("Fundamental Database")]
        StockPool["Stock Pools"]
        TagSystem["Stock Tags"]
        NewsDB[("News Database")]
    end

    subgraph "Analysis Components"
        FactorSystem["Factor System"]
        Selectors["Entity Selectors"]
        Statistics["Statistics Functions"]
    end

    subgraph "Report Generation Functions"
        report_targets["report_targets()"]
        report_top_entities["report_top_entities()"]
        inform["inform()"]
    end

    subgraph "Distribution Methods"
        EmailInformer["EmailInformer"]
        EastmoneyGroups["add_to_eastmoney()"]
    end

    KdataDB --> FactorSystem
    FundamentalDB --> FactorSystem
    StockPool --> Selectors
    TagSystem --> Selectors
    NewsDB --> Selectors

    FactorSystem --> report_targets
    Selectors --> report_targets
    Statistics --> report_top_entities

    report_targets --> inform
    report_top_entities --> inform

    inform --> EmailInformer
    inform --> EastmoneyGroups
```

Sources: [examples/report_utils.py:23-119](), [examples/report_utils.py:228-295]()

## Primary Report Types

ZVT supports the following major categories of reports:

```mermaid
graph TD
    Reports["Report Types"]
    
    Reports --> Performance["Performance Reports"]
    Reports --> Technical["Technical Analysis Reports"]
    Reports --> Fundamental["Fundamental Analysis Reports"]
    Reports --> Thematic["Thematic Reports"]
    
    Performance --> TopShort["Short-term Top Performers"]
    Performance --> TopMedium["Medium-term Top Performers"]
    Performance --> TopIndustry["Top Industries/Concepts"]
    
    Technical --> VolumeBreakout["Volume Breakout Reports"]
    Technical --> BullPattern["Bull Pattern Reports"]
    
    Fundamental --> CoreCompany["Core Company Reports"]
    
    Thematic --> TopicBased["Topic-based Reports"]
    Thematic --> LimitUpCategorized["Limit-up Categorized"]
```

Sources: [examples/reports/report_tops.py](), [examples/reports/report_vol_up.py](), [examples/reports/report_bull.py](), [examples/reports/report_core_compay.py]()

### Performance Reports

Performance reports identify top-performing entities (stocks, sectors) over specified time periods. ZVT generates these using the `report_top_entities()` function.

#### Top Performance Reports

These reports highlight entities with the strongest price performance across different time frames:

| Report Type | Description | Implementation |
|-------------|-------------|----------------|
| Short-term Strongest | Stocks with best performance over days to weeks | `report_top_stocks()` |
| Medium-term Strongest | Stocks with best performance over weeks to months | `report_top_stocks()` |
| Strongest Industries | Industry sectors with best performance | `report_top_blocks()` |
| Strongest Concepts | Concept groups with best performance | `report_top_blocks()` |

The performance reports use the following configuration options:

```
entity_type      - Type of entity to report (stock, stockhk, block)
entity_provider  - Data source provider for entity information
data_provider    - Data source provider for price/performance data
periods          - Time periods for performance analysis
top_count        - Number of top entities to include
turnover_threshold - Minimum trading volume requirement
return_type      - Positive (best performers) or negative (worst performers)
```

Sources: [examples/reports/report_tops.py:21-155](), [examples/report_utils.py:228-295](), [src/zvt/api/stats.py:62-160]()

### Technical Analysis Reports

Technical analysis reports identify stocks showing specific technical patterns that may indicate future price movements.

#### Volume Breakout Reports

These reports identify stocks with significant volume increases, particularly those breaking through important moving averages:

| Report Type | Description | Implementation |
|-------------|-------------|----------------|
| Volume Breakout - Small Cap | Small market cap stocks breaking (half) year lines with increased volume | `report_vol_up_stocks()` |
| Volume Breakout - Large Cap | Large market cap stocks breaking (half) year lines with increased volume | `report_vol_up_stocks()` |
| Volume Breakout - Hong Kong | Hong Kong stocks breaking (half) year lines with increased volume | `report_vol_up_stockhks()` |

Example from report_vol_up.py:
```python
report_targets(
    factor_cls=VolumeUpMaFactor,
    entity_provider="em",
    data_provider="em",
    informer=email_informer,
    em_group="年线股票",
    title="放量突破(半)年线港股",
    entity_type="stockhk",
    windows=[120, 250],  # ~half year and year in trading days
    over_mode="or",
    up_intervals=60,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.01,
)
```

Sources: [examples/reports/report_vol_up.py:21-74](), [examples/report_utils.py:122-226]()

#### Bull Reports

These reports identify stocks and sectors showing bullish technical patterns:

| Report Type | Description | Implementation |
|-------------|-------------|----------------|
| Bull Stocks | Stocks showing bullish technical patterns | `report_bull()` |
| Bull Sectors | Sectors showing bullish technical patterns | `report_bull()` |

The bull reports use the `BullAndUpFactor` to identify entities with bullish price patterns and momentum characteristics.

Sources: [examples/reports/report_bull.py:20-55](), [examples/report_utils.py:122-226]()

### Fundamental Analysis Reports

Fundamental reports focus on identifying entities with strong fundamental characteristics like financial health, profitability, and growth potential.

#### Core Company Reports

These reports identify companies with strong fundamental metrics that may represent core assets for long-term investment:

| Report Type | Description | Implementation |
|-------------|-------------|----------------|
| Core Asset Selection | Companies with strong fundamental factors | `report_core_company()` |

The report includes additional fund holding information for each selected stock, showing the percentage held by mutual funds and QFIIs (Qualified Foreign Institutional Investors).

Example core company report format:
```
StockName(StockCode)([ReportDate]共X家基金持股占比:Y%, 变化: Z%)([ReportDate]共X家qfii持股占比:Y%, 变化: Z%)
```

Sources: [examples/reports/report_core_compay.py:22-73](), [examples/reports/__init__.py:73-104]()

### Thematic Reports

Thematic reports group entities based on common themes, topics, or news sentiment. These help identify investment opportunities related to specific market narratives or emerging trends.

#### Topic-based Reports

These reports group stocks by topic based on news titles and keywords, helping identify thematic investment opportunities:

```
^^^^^^ 主题(数量) ^^^^^^
关键词(出现次数)
股票1(代码) 相关度
股票2(代码) 相关度
...
```

The topic definitions are stored in a JSON configuration file with keyword mappings for various themes like weight loss drugs, Huawei, new energy, etc. New topics can be added by updating the configuration file.

Example topic structure from hot.json:
```json
{
  "华为": [
    "华为",
    "mate60 pro,mate",
    "星闪",
    "问界",
    "麒麟",
    "昇腾",
    "鸿蒙"
  ],
  "新能源": [
    "新能源",
    "锂电,锂电池",
    "钠离子电池",
    "光伏",
    "太阳能",
    "储能",
    "TOPCON电池",
    "风电",
    "核电"
  ]
}
```

Sources: [examples/utils.py:118-137](), [examples/hot.json](), [examples/report_utils.py:46-69]()

#### Limit-up Categorized Reports

These reports analyze and categorize stocks that hit their daily price limit, grouping them by reason or concept:

```python
def report_limit_up():
    latest_data = LimitUpInfo.query_data(order=LimitUpInfo.timestamp.desc(), limit=1, return_type="domain")
    timestamp = latest_data[0].timestamp
    df = LimitUpInfo.query_data(start_timestamp=timestamp, end_timestamp=timestamp, columns=["code", "name", "reason"])
    df["reason"] = df["reason"].str.split("+")
    EmailInformer().send_message(zvt_config["email_username"], f"{timestamp} 热门报告", f"{df}")
```

Sources: [examples/data_runner/kdata_runner.py:48-54](), [examples/utils.py:140-150]()

## Report Formatting and Grouping

Reports in ZVT can be formatted in different ways depending on the needs:

1. **Simple Lists**: Plain lists of entities with basic information
   ```
   StockName1(StockCode1)
   StockName2(StockCode2)
   ...
   ```

2. **Tag-Based Grouping**: Entities grouped by their tags
   ```
   ^^^^^^ Tag1[count/total] ^^^^^^
   StockName1(StockCode1)
   StockName2(StockCode2)
   ...
   ^^^^^^ Tag2[count/total] ^^^^^^
   ...
   ```

3. **Topic-Based Grouping**: Entities grouped by topics derived from news analysis
   ```
   ^^^^^^ Topic1(count) ^^^^^^
   Keyword1(frequency)
   StockName1(StockCode1) relevance
   ...
   ```

The `inform()` function in `report_utils.py` handles these formatting options based on parameters like `group_by_topic` and `group_by_tag`.

Sources: [examples/report_utils.py:23-119](), [examples/utils.py:118-137]()

## Report Distribution Flow

```mermaid
sequenceDiagram
    participant ReportGen as "Report Generation"
    participant Inform as "inform()"
    participant Format as "Format Report"
    participant Email as "EmailInformer"
    participant EastMoney as "add_to_eastmoney()"
    
    ReportGen->>Inform: report_targets() or report_top_entities()
    Inform->>Format: Process entities
    
    alt group_by_topic == True
        Format->>Format: Group by news topics
    else group_by_tag == True
        Format->>Format: Group by stock tags
    else
        Format->>Format: Simple entity list
    end
    
    Format->>Email: send_message()
    Format->>EastMoney: Add entities to groups
```

Sources: [examples/report_utils.py:23-119](), [zvt/informer/inform_utils.py]()

## Report Scheduling

ZVT reports are typically scheduled to run automatically using the `BackgroundScheduler` from the `apscheduler` library:

| Report | Schedule | Description |
|--------|----------|-------------|
| Top Stocks | Weekdays 17:00 | Short and medium-term strongest stocks |
| Top Blocks | Weekdays 17:30 | Strongest industry sectors and concepts |
| Volume Breakout | Weekdays 17:00 | Stocks breaking through (half) year lines |
| Bull Stocks | Weekdays 18:00 | Stocks with bullish patterns |
| Core Companies | Saturday 16:00 | Fundamentally strong companies |

Example scheduler configuration:
```python
sched = BackgroundScheduler()

@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_top_stocks():
    # Report generation code...

@sched.scheduled_job("cron", hour=16, minute=0, day_of_week="6")
def report_core_company():
    # Report generation code...
```

Sources: [examples/reports/report_tops.py:16-22](), [examples/reports/report_vol_up.py:16-22](), [examples/reports/report_bull.py:16-20](), [examples/reports/report_core_compay.py:19-23]()

## Report Configuration Options

Reports in ZVT are highly configurable, with options to control:

1. **Entity Selection**:
   - Entity type (stock, stockhk, block)
   - Entity provider (em, joinquant)
   - Filters (ignore_st, ignore_new_stock, etc.)
   - Market cap filters
   - Volume/turnover thresholds

2. **Analysis Parameters**:
   - Time periods
   - Technical indicators
   - Fundamental metrics
   - Performance thresholds

3. **Output Formatting**:
   - Grouping method (by tag, by topic)
   - Custom titles
   - Eastmoney group assignment
   - Overwrite options

Example configuration for a top performers report:
```python
report_top_entities(
    entity_type="stockhk",
    entity_provider="em",
    data_provider="em",
    top_count=10,
    periods=[*range(1, 15)],
    ignore_new_stock=False,
    ignore_st=False,
    adjust_type=None,
    turnover_threshold=30000000,
    turnover_rate_threshold=0.01,
    informer=email_informer,
    em_group="短期最强",
    title="短期最强",
    em_group_over_write=False,
    return_type=TopType.positive,
)
```

Sources: [examples/reports/report_tops.py:121-155](), [examples/report_utils.py:228-295]()

---

# Page: Top Performance Reports

# Top Performance Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)

</details>



## Purpose and Scope

Top Performance Reports in ZVT provide automated identification and reporting of top-performing financial instruments based on various metrics and time periods. These reports help traders and analysts quickly identify market leaders across different categories such as stocks (A-shares), Hong Kong stocks, and market sectors. This page documents the components, workflow, and customization options for generating and distributing top performance reports.

For reports focusing on bullish market trends, see [Bull Reports](#5.4.2). For reports analyzing core companies based on fundamentals, see [Core Company Reports](#5.4.3).

## Report Types

ZVT supports several types of top performance reports:

| Report Type | Description | Time Periods | Default Output |
|-------------|-------------|--------------|----------------|
| Short-term Top Stocks | Stocks with best performance over short periods | 1-15 days | Email + Eastmoney group "短期最强" |
| Medium-term Top Stocks | Stocks with best performance over medium periods | 30-50+ days | Email + Eastmoney group "中期最强" |
| Top Industries | Industry sectors with best performance | 2-30 days | Email + Eastmoney group "最强行业" |
| Top Concepts | Concept sectors with best performance | 2-30 days | Email + Eastmoney group "最强概念" |
| Volume Breakout Stocks | Stocks breaking through MA lines with high volume | Variable | Email + Eastmoney group "年线股票" |
| Hong Kong Top Stocks | Top Hong Kong stocks by performance | Short/medium term | Email + Various Eastmoney groups |

Sources: 
- [examples/reports/report_tops.py:22-169]()
- [examples/reports/report_vol_up.py:21-74]()

## Report Generation Workflow

### Top Performance Report Generation Flow

```mermaid
flowchart TD
    subgraph "Input Data Sources"
        KData[("Stock/Index\nPrice Data")]
        EntityInfo[("Entity\nInformation")]
        TradeCalendar[("Trading\nCalendar")]
    end

    subgraph "Selection Process"
        GetEntities["get_entity_ids_by_filter()"]
        GetTopPerformance["get_top_performance_entities_by_periods()"]
        GetLimitUp["get_limit_up_stocks()"]
        FilterByVolume["get_top_volume_entities()"]
    end

    subgraph "Report Generation"
        ReportTopEntities["report_top_entities()"]
        GetTopStocks["get_top_stocks()"]
        Inform["inform()"]
    end
    
    subgraph "Distribution"
        Email["EmailInformer"]
        EastmoneyGroups["Eastmoney Groups"]
        TagGrouping["Group by Tag"]
    end

    KData --> GetTopPerformance
    EntityInfo --> GetEntities
    TradeCalendar --> GetTopPerformance
    
    GetEntities --> GetTopPerformance
    FilterByVolume --> GetTopPerformance
    
    GetTopPerformance --> ReportTopEntities
    GetLimitUp --> ReportTopEntities
    
    ReportTopEntities --> Inform
    GetTopStocks --> Inform
    
    Inform --> Email
    Inform --> EastmoneyGroups
    Inform --> TagGrouping
    TagGrouping --> EastmoneyGroups
```

Sources:
- [examples/report_utils.py:23-119]()
- [examples/report_utils.py:228-295]()
- [src/zvt/api/stats.py:62-160]()

### Key Components in Report Generation

```mermaid
classDiagram
    class TopType {
        <<enum>>
        positive
        negative
    }
    
    class WindowMethod {
        <<enum>>
        change
        avg
        sum
    }
    
    class EmailInformer {
        send_message()
    }
    
    class TopEntitiesAPI {
        get_top_performance_entities_by_periods()
        get_top_performance_entities()
        get_top_entities()
        get_top_volume_entities()
    }
    
    class ReportUtils {
        report_top_entities()
        report_targets()
        inform()
    }
    
    class ScheduledReports {
        report_top_stocks()
        report_top_blocks()
        report_top_stockhks()
        report_vol_up_stocks()
    }
    
    TopEntitiesAPI --> TopType
    TopEntitiesAPI --> WindowMethod
    ReportUtils --> TopEntitiesAPI
    ReportUtils --> EmailInformer
    ScheduledReports --> ReportUtils
```

Sources:
- [src/zvt/api/stats.py:28-601]()
- [examples/report_utils.py:23-295]()
- [examples/reports/report_tops.py:21-182]()

## Selection Criteria and Parameters

Top performance reports use sophisticated metrics and filters to identify leading financial instruments:

### Performance Metrics

1. **Price Change Percentage**: Primary metric for determining top performance
2. **Volume**: Used for filtering or as a primary metric for volume-related reports
3. **Turnover Rate**: Used as a filter to ensure adequate trading activity
4. **Market Capitalization**: Used for categorizing stocks (e.g., small vs. large cap)

### Filtering Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `periods` | Time periods to evaluate | `[*range(1, 15)]` for short-term, `[30, 50]` for mid-term |
| `top_count` | Number of top entities to select | 10-30 |
| `turnover_threshold` | Minimum trading volume | 100,000,000 for A-shares |
| `turnover_rate_threshold` | Minimum turnover rate | 0.01-0.02 |
| `ignore_new_stock` | Exclude newly listed stocks | `True` for medium/long term |
| `ignore_st` | Exclude Special Treatment stocks | `True` |
| `return_type` | Performance direction (TopType) | `TopType.positive` or `TopType.negative` |

Sources:
- [src/zvt/api/stats.py:62-160]()
- [examples/reports/report_tops.py:121-155]()
- [examples/report_utils.py:228-295]()

## Report Distribution Process

### Distribution Channels and Grouping

```mermaid
flowchart TD
    subgraph "Report Generation"
        ReportTopEntities["report_top_entities()"]
        ReportTargets["report_targets()"]
    end
    
    subgraph "Message Formatting"
        Inform["inform()"]
        GroupByTag["group_stocks_by_tag()"]
        GroupByTopic["msg_group_stocks_by_topic()"]
    end
    
    subgraph "Distribution Channels"
        SendEmail["EmailInformer.send_message()"]
        AddToEastmoney["add_to_eastmoney()"]
    end
    
    subgraph "Recipient Organization"
        MainLine["Main line stocks\n(主线)"]
        StrongShortTerm["Short-term\nleaders\n(短期最强)"]
        StrongMidTerm["Medium-term\nleaders\n(中期最强)"]
        StrongIndustry["Strong\nindustries\n(最强行业)"]
        StrongConcept["Strong\nconcepts\n(最强概念)"]
        Others["Other\ncategories"]
    end
    
    ReportTopEntities --> Inform
    ReportTargets --> Inform
    
    Inform --> GroupByTag
    Inform --> GroupByTopic
    Inform --> SendEmail
    
    GroupByTag --> AddToEastmoney
    GroupByTopic --> SendEmail
    
    AddToEastmoney --> MainLine
    AddToEastmoney --> StrongShortTerm
    AddToEastmoney --> StrongMidTerm
    AddToEastmoney --> StrongIndustry
    AddToEastmoney --> StrongConcept
    AddToEastmoney --> Others
```

Sources:
- [examples/report_utils.py:23-119]()
- [examples/tag_utils.py]() (referenced in report_utils.py)
- [examples/utils.py:118-137]()
- [zvt/informer/inform_utils.py]() (referenced in report_utils.py)

## Scheduled Execution

Top performance reports are automatically generated on a schedule using the `apscheduler` library. The schedule is configured as follows:

| Report | Schedule | Configuration |
|--------|----------|---------------|
| Top Stocks | Mon-Fri at 17:00 | `@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")` |
| Top Industry/Concept | Mon-Fri at 17:30 | `@sched.scheduled_job("cron", hour=17, minute=30, day_of_week="mon-fri")` |
| Top HK Stocks | Mon-Fri at 17:30 | `@sched.scheduled_job("cron", hour=17, minute=30, day_of_week="mon-fri")` |
| Volume Breakout | Mon-Fri at 17:00 | `@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")` |

The scheduler runs as a background process that executes these jobs at the specified times.

Sources:
- [examples/reports/report_tops.py:21-120]()
- [examples/reports/report_vol_up.py:21-51]()

## Implementation Details

### Core Statistical Functions

The top performance reports rely on several key statistical functions:

1. `get_top_performance_entities_by_periods()`: Identifies top performers across multiple time periods
   - Combines results from different time windows
   - Filters by trading volume and turnover rate
   - Returns entity IDs for top performers

2. `get_top_performance_entities()`: Identifies top performers for a specific time period
   - Uses `get_top_entities()` with a focus on price change

3. `get_top_entities()`: General purpose function for finding top entities
   - Supports different metrics (close price, turnover, etc.)
   - Supports different calculation methods (change, average, sum)
   - Can return both positive and negative top performers

These functions are used by the report generation functions to create the lists of top-performing entities.

Sources:
- [src/zvt/api/stats.py:62-160]()
- [src/zvt/api/stats.py:163-225]()
- [src/zvt/api/stats.py:431-525]()

### Report Generation Functions

Two main functions handle the report generation:

1. `report_top_entities()`: For reports based on historical performance
   - Takes parameters for entity type, providers, time periods, and filters
   - Uses statistical functions to identify top performers
   - Sends results to the informer

2. `report_targets()`: For reports based on factor analysis
   - Takes a factor class as input
   - Uses the factor to identify target entities
   - Sends results to the informer

Both functions ultimately use the `inform()` function to distribute the results.

Sources:
- [examples/report_utils.py:228-295]()
- [examples/report_utils.py:122-225]()
- [examples/report_utils.py:23-119]()

## Customization

Users can customize top performance reports in several ways:

1. **Time Periods**: Modify the `periods` parameter to analyze different time horizons
2. **Selection Count**: Adjust `top_count` to get more or fewer results
3. **Filtering Criteria**: Modify turnover thresholds, cap requirements, and other filters
4. **Distribution Groups**: Change the Eastmoney group names and overwrite settings
5. **Report Scheduling**: Modify the scheduled job timing
6. **Custom Reports**: Create new report types by combining existing functions with different parameters

Example for creating a custom top performance report:

```python
from examples.report_utils import report_top_entities
from zvt.api.stats import TopType
from zvt.informer import EmailInformer

# Create a custom report for top small-cap stocks
report_top_entities(
    entity_type="stock",
    entity_provider="em",
    data_provider="em",
    periods=[7, 14, 21],  # Look at 7, 14, and 21-day performance
    ignore_new_stock=False,
    ignore_st=True,
    adjust_type=None,
    top_count=15,  # Get top 15 stocks
    turnover_threshold=50000000,  # Lower threshold for small caps
    turnover_rate_threshold=0.03,  # Higher turnover rate for more activity
    informer=EmailInformer(),
    em_group="Small Cap Leaders",
    title="Small Cap Leaders",
    em_group_over_write=True,
    return_type=TopType.positive,
)
```

Sources:
- [examples/reports/report_tops.py:22-169]()
- [examples/reports/report_vol_up.py:21-74]()
- [examples/report_utils.py:228-295]()

## Integration with Other ZVT Systems

Top Performance Reports integrate with several other components of the ZVT system:

```mermaid
flowchart TB
    subgraph "Data System"
        DataAPI["ZVT Data API"]
        KDATA["KData System"]
        Entity["Entity System"]
    end
    
    subgraph "Analysis System"
        Factor["Factor System"]
        Selector["Stock Selection"]
        PerformanceStats["Performance Statistics"]
    end
    
    subgraph "Tagging System"
        StockTags["Stock Tags"]
        StockPools["Stock Pools"]
    end
    
    subgraph "Reporting System"
        TopPerformance["Top Performance\nReports"]
        BullReports["Bull Reports"]
        CoreCompany["Core Company\nReports"]
    end
    
    subgraph "Distribution System"
        Email["Email Informer"]
        Eastmoney["Eastmoney Groups"]
    end
    
    DataAPI --> KDATA
    DataAPI --> Entity
    
    KDATA --> PerformanceStats
    Entity --> Selector
    
    PerformanceStats --> TopPerformance
    Selector --> TopPerformance
    Factor --> TopPerformance
    
    StockTags --> TopPerformance
    
    TopPerformance --> Email
    TopPerformance --> Eastmoney
    
    TopPerformance -.-> BullReports
    TopPerformance -.-> CoreCompany
```

Sources:
- [examples/report_utils.py:23-119]()
- [examples/reports/report_tops.py:22-169]()
- [src/zvt/api/stats.py:62-160]()

### Key Interactions

1. **Data System**: Top performance reports use the ZVT data API to access entity information and kdata (price data).

2. **Analysis System**: 
   - Uses the performance statistics module to calculate entity performance
   - Can use factors for more complex selection criteria
   - Uses selectors to filter entities based on various criteria

3. **Tagging System**:
   - Uses tags to group reported entities
   - May filter entities based on tags

4. **Distribution System**:
   - Sends reports via email using the EmailInformer
   - Organizes entities into Eastmoney groups for easy access

5. **Reporting System**:
   - Shares infrastructure with other report types
   - May provide input to other report types

Sources:
- [examples/report_utils.py:23-119]()
- [src/zvt/api/stats.py:62-160]()
- [examples/utils.py:118-137]()

## Usage Examples

### Running Top Performance Reports

To run all top performance reports:

```python
from examples.reports.report_tops import report_top_stocks, report_top_blocks, report_top_stockhks
from zvt import init_log

init_log("report_tops.log")

# Run individual reports
report_top_stocks()
report_top_blocks()
report_top_stockhks()
```

### Setting Up Scheduled Reporting

To schedule top performance reports:

```python
from apscheduler.schedulers.background import BackgroundScheduler
from examples.reports.report_tops import report_top_stocks, report_top_blocks, report_top_stockhks
from zvt import init_log

init_log("report_tops.log")

sched = BackgroundScheduler()

# Add jobs to scheduler
sched.add_job(report_top_stocks, 'cron', hour=17, minute=0, day_of_week='mon-fri')
sched.add_job(report_top_blocks, 'cron', hour=17, minute=30, day_of_week='mon-fri')
sched.add_job(report_top_stockhks, 'cron', hour=17, minute=30, day_of_week='mon-fri')

# Start the scheduler
sched.start()
```

Sources:
- [examples/reports/report_tops.py:175-184]()
- [examples/reports/report_vol_up.py:77-84]()

## Conclusion

The Top Performance Reports in ZVT provide a systematic way to identify and track market leaders across different asset classes and time periods. By combining statistical analysis with automated reporting and distribution, these reports help traders and analysts maintain awareness of market opportunities and trends.

The modular design allows for customization to meet specific analytical needs, while integration with other ZVT systems provides context and enriches the value of the reports.

---

# Page: Bull Reports

# Bull Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/normal_data.png](docs/source/_static/normal_data.png)
- [examples/reports/report_bull.py](examples/reports/report_bull.py)
- [examples/requirements.txt](examples/requirements.txt)
- [src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py](src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py)

</details>



## Purpose and Scope
Bull Reports is a specialized reporting module in the ZVT (Zhou Variable Trading) system that automatically identifies and reports on stocks and market sectors (blocks) exhibiting bullish technical patterns. These reports help investors identify potential uptrend opportunities in the Chinese markets based on technical analysis factors.

The module serves to:
1. Identify stocks and market sectors showing bullish patterns
2. Generate regular reports on these opportunities 
3. Distribute reports via email and the Eastmoney platform
4. Focus specifically on medium and large-cap stocks with sufficient liquidity

This documentation covers the implementation, configuration, and execution of the Bull Reports system. For information about other types of reports in ZVT, see [Top Performance Reports](#5.4.1) and [Core Company Reports](#5.4.3).

Sources: [examples/reports/report_bull.py]()

## Implementation Components

### Key Files and Classes

- **report_bull.py**: The main script defining the report generation logic
- **BullAndUpFactor**: Technical factor class that identifies bullish patterns
- **report_targets()**: Utility function that generates reports
- **BackgroundScheduler**: Schedules the report generation
- **EmailInformer**: Delivers reports via email

### Bull Reports Architecture

```mermaid
flowchart TD
    subgraph "Data Collection"
        EMProvider["em Provider"]
        KData["Stock/Block KData"]
        EntityInfo["Entity Information"]
    end
    
    subgraph "Analysis"
        BullAndUpFactor["BullAndUpFactor"]
        Selector["get_middle_and_big_stock()"]
    end
    
    subgraph "Report Generation"
        ReportBull["report_bull()"]
        ReportTargets["report_targets()"]
    end
    
    subgraph "Report Delivery"
        EmailInformer["EmailInformer"]
        EMGroup["Eastmoney 'bull股票' Group"]
    end
    
    EMProvider --> KData
    EMProvider --> EntityInfo
    
    KData --> BullAndUpFactor
    EntityInfo --> Selector
    
    BullAndUpFactor --> ReportTargets
    Selector --> ReportBull
    
    ReportBull --> ReportTargets
    ReportTargets --> EmailInformer
    ReportTargets --> EMGroup
```

Sources: [examples/reports/report_bull.py](), [examples/factors/tech_factor.py]()

### Report Generation Process

```mermaid
sequenceDiagram
    participant Scheduler as "BackgroundScheduler"
    participant ReportBull as "report_bull()"
    participant KDataAPI as "get_latest_kdata_date()"
    participant Selector as "get_middle_and_big_stock()"
    participant ReportTargets as "report_targets()"
    participant BullFactorClass as "BullAndUpFactor"
    participant Email as "EmailInformer"
    participant EMGroup as "Eastmoney Group"
    
    Note over Scheduler: Triggers at 18:00 on weekdays
    
    Scheduler->>ReportBull: Execute scheduled job
    ReportBull->>KDataAPI: Get latest market data date
    Note right of KDataAPI: Uses entity_type="stock", adjust_type=AdjustType.hfq, provider="em"
    
    ReportBull->>Selector: Get medium/large-cap stocks
    Note right of Selector: Uses timestamp=target_date
    
    ReportBull->>ReportTargets: Generate stock report
    ReportTargets->>BullFactorClass: Analyze with BullAndUpFactor
    ReportTargets->>Email: Send via EmailInformer
    ReportTargets->>EMGroup: Post to "bull股票" group
    
    ReportBull->>ReportTargets: Generate block/sector report
    ReportTargets->>BullFactorClass: Analyze with BullAndUpFactor
    ReportTargets->>Email: Send via EmailInformer
    ReportTargets->>EMGroup: Post to "bull股票" group
```

Sources: [examples/reports/report_bull.py:20-55]()

## Configuration

### Stock Report Configuration
The configuration for stock analysis specifies which stocks are included and the criteria for identifying bullish patterns:

```python
report_targets(
    factor_cls=BullAndUpFactor,
    entity_provider="em",
    data_provider="em",
    title="bull股票",
    entity_type="stock",
    informer=email_informer,
    em_group="bull股票",
    em_group_over_write=False,
    filter_by_volume=False,
    adjust_type=AdjustType.hfq,
    start_timestamp="2019-01-01",
    turnover_threshold=300000000,
    turnover_rate_threshold=0.02,
    entity_ids=entity_ids,
)
```

Source: [examples/reports/report_bull.py:25-40]()

### Block/Sector Report Configuration
Similar configuration is used for market sectors, with different thresholds for trading volume:

```python
report_targets(
    factor_cls=BullAndUpFactor,
    entity_provider="em",
    data_provider="em",
    title="bull板块",
    entity_type="block",
    informer=email_informer,
    em_group="bull股票",
    em_group_over_write=False,
    filter_by_volume=False,
    adjust_type=AdjustType.qfq,
    start_timestamp="2019-01-01",
    turnover_threshold=10000000000,
    turnover_rate_threshold=0.02,
)
```

Source: [examples/reports/report_bull.py:41-55]()

### Configuration Parameters
The key parameters controlling Bull Reports behavior:

| Parameter | Description |
|-----------|-------------|
| `factor_cls` | The factor class used for analysis (BullAndUpFactor) |
| `entity_provider` | The data provider for entity information (em = Eastmoney) |
| `data_provider` | The data provider for market data (em = Eastmoney) |
| `title` | The title of the generated report |
| `entity_type` | The type of entity to analyze (stock or block) |
| `informer` | The mechanism for delivering reports (EmailInformer) |
| `em_group` | The Eastmoney group to post reports to |
| `em_group_over_write` | Whether to overwrite existing posts or append |
| `filter_by_volume` | Whether to filter entities by trading volume |
| `adjust_type` | The price adjustment type (hfq or qfq) |
| `start_timestamp` | The starting date for analysis |
| `turnover_threshold` | The minimum trading volume threshold |
| `turnover_rate_threshold` | The minimum turnover rate threshold |
| `entity_ids` | The specific entities to analyze (if provided) |

Sources: [examples/reports/report_bull.py:25-55]()

## Scheduling
Bull Reports uses the APScheduler library to schedule report generation at specific times:

```python
sched = BackgroundScheduler()

@sched.scheduled_job("cron", hour=18, minute=0, day_of_week="mon-fri")
def report_bull():
    # Report generation logic
```

Source: [examples/reports/report_bull.py:16-21]()

The reports are generated every weekday at 18:00 (6 PM), typically after market close. This ensures that the analysis is performed using the most recent trading day's data.

Sources: [examples/reports/report_bull.py:16-21](), [examples/requirements.txt:2]()

## Report Delivery
The generated reports are delivered through two channels:

1. **Email**: Reports are sent via the `EmailInformer` class to subscribed users
2. **Eastmoney Group**: Reports are posted to the "bull股票" group on the Eastmoney platform, with new reports appended to existing content

The report delivery is handled by the `report_targets` function, which takes an `informer` parameter (the `EmailInformer` instance) and Eastmoney group parameters (`em_group` and `em_group_over_write`).

Sources: [examples/reports/report_bull.py:17](), [examples/reports/report_bull.py:31-33](), [examples/reports/report_bull.py:47-49]()

## Running the Reporter
The Bull Reports script can be executed in two ways:

1. **Direct execution**: Running the script directly triggers an immediate report generation
2. **Scheduled execution**: Starting the scheduler and letting it run in the background

```python
if __name__ == "__main__":
    init_log("report_bull.log")
    
    # Generate reports immediately
    report_bull()
    
    # Start scheduler for regular reports
    sched.start()
    sched._thread.join()
```

Source: [examples/reports/report_bull.py:58-65]()

When executed as a standalone script, it first initializes logging to "report_bull.log", immediately generates reports by calling `report_bull()`, and then starts the scheduler to handle future automated report generation.

---

# Page: Core Company Reports

# Core Company Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/reports/__init__.py](examples/reports/__init__.py)
- [examples/reports/report_core_compay.py](examples/reports/report_core_compay.py)

</details>



This document details the Core Company Reports module in ZVT, which identifies fundamentally strong companies based on a set of financial criteria and generates reports for distribution to subscribers. The focus is on selecting "core assets" (核心资产) - companies with solid fundamentals that represent potential long-term investment opportunities.

For information about other report types, see [Top Performance Reports](#5.4.1) or [Bull Reports](#5.4.2).

## Overview

The Core Company Reports subsystem runs as a scheduled task that selects companies with strong fundamental indicators, creates a formatted report, and distributes it via email and the Eastmoney platform. It leverages the Fundamental Selection system to identify companies meeting predefined financial criteria.

```mermaid
flowchart TB
    subgraph "Data Sources"
        stock["Stock Data"]
        financial["Financial Data"]
        actor["Institutional Holdings"]
    end

    subgraph "Core Company Reporting System"
        selector["FundamentalSelector"]
        report_function["report_core_company()"]
        formatter["stocks_with_info()"]
    end

    subgraph "Distribution Channels"
        email_informer["EmailInformer"]
        eastmoney["Eastmoney Groups"]
    end

    stock --> selector
    financial --> selector
    selector --> report_function
    actor --> formatter
    report_function --> formatter
    formatter --> email_informer
    formatter --> eastmoney
```

Sources: [examples/reports/report_core_compay.py:24-74]()</a>, [examples/reports/__init__.py:73-104]()

## Implementation Details

### Report Generator

The core functionality is implemented in the `report_core_company()` function which:

1. Initializes the `FundamentalSelector` with a start date and current date range
2. Runs the selector to identify companies meeting fundamental criteria
3. Retrieves the long targets (companies to potentially invest in)
4. Adds selected stocks to an Eastmoney group named "core"
5. Enriches stock data with institutional holding information
6. Formats and distributes the report via email

```mermaid
sequenceDiagram
    participant Scheduler as "Background Scheduler"
    participant Generator as "report_core_company()"
    participant Selector as "FundamentalSelector"
    participant DB as "Database"
    participant Formatter as "stocks_with_info()"
    participant Eastmoney as "Eastmoney Platform"
    participant Email as "Email System"

    Scheduler->>Generator: Schedule (Saturday 16:00)
    Generator->>Selector: Initialize(2016-01-01, current_date)
    Selector->>DB: Query financial data
    DB-->>Selector: Return financial data
    Selector->>Selector: Apply selection criteria
    Selector-->>Generator: Return long targets
    Generator->>DB: Get stock entities
    DB-->>Generator: Return stock details
    Generator->>Eastmoney: Add stocks to "core" group
    Generator->>Formatter: Enrich stock data
    Formatter->>DB: Query institutional holdings
    DB-->>Formatter: Return holdings data
    Formatter-->>Generator: Return formatted stock info
    Generator->>Email: Send report to subscribers
```

Sources: [examples/reports/report_core_compay.py:24-74]()

### Scheduler Configuration

The Core Company Reports are generated weekly on Saturdays at 16:00 using APScheduler's cron system:

```python
@sched.scheduled_job("cron", hour=16, minute=0, day_of_week="6")
def report_core_company():
    # Implementation details...
```

Sources: [examples/reports/report_core_compay.py:23-24]()

### Stock Information Enrichment

The `stocks_with_info()` function enriches the basic stock information with institutional holdings data:

1. For each stock, it retrieves the latest fund (raised_fund) holdings data
2. It also retrieves QFII (Qualified Foreign Institutional Investor) holdings data
3. Formats this information including:
   - Number of institutions holding the stock
   - Percentage of total holdings
   - Changes in holdings ratio

This provides valuable context about institutional interest in the selected companies.

```mermaid
flowchart LR
    subgraph "Input"
        stocks["List[Stock]"]
    end
    
    subgraph "Processing"
        iteration["For each stock:"]
        query_fund["Query fund holdings"]
        query_qfii["Query QFII holdings"]
        format["Format information"]
    end
    
    subgraph "Output"
        infos["List of formatted strings"]
    end
    
    stocks --> iteration
    iteration --> query_fund
    iteration --> query_qfii
    query_fund --> format
    query_qfii --> format
    format --> infos
```

Sources: [examples/reports/__init__.py:73-104]()

## Database Interactions

The Core Company Reports system interacts with the following database entities:

1. **Stock**: Basic stock information (code, name)
2. **StockActorSummary**: Institutional holding information
   - Fund (raised_fund) holdings
   - QFII holdings

It queries these entities using the ZVT data query API to build comprehensive reports.

## Distribution System

Reports are distributed through two channels:

1. **Email**: Sent to subscribers retrieved from a JSON configuration file
2. **Eastmoney Platform**: Selected stocks are added to a group named "core"

### Email Format

The email format includes:
- Subject: "{date} 核心资产选股结果" (Core asset stock selection results for {date})
- Body: List of stocks with their code, name, and institutional holding information

### Error Handling

The system includes robust error handling:
- Retries up to 10 times with 3-minute intervals between attempts
- Sends error notifications to the administrator email specified in configuration
- Logs errors for debugging purposes

Sources: [examples/reports/report_core_compay.py:66-73]()

## Usage

The Core Company Reports system runs automatically when scheduled, but can also be run manually:

```python
# Initialize logging
init_log("report_core_company.log")

# Run the report generation
report_core_company()

# Start the scheduler (for continuous operation)
sched.start()
```

Sources: [examples/reports/report_core_compay.py:76-83]()

## Integration with Other Systems

Core Company Reports integrates with:

1. **Analysis System**: Uses `FundamentalSelector` from the factor system to identify stocks (see [Factor System](#3.1))
2. **Data System**: Retrieves stock and financial data from the database
3. **Informer System**: Utilizes `EmailInformer` for sending reports and `add_to_eastmoney` for sharing on the Eastmoney platform

This report type is part of the broader reporting ecosystem in ZVT that helps users identify investment opportunities using different methodologies.

---

# Page: Trading System

# Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [src/zvt/broker/qmt/qmt_quote.py](src/zvt/broker/qmt/qmt_quote.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/rest/work.py](src/zvt/rest/work.py)
- [src/zvt/tag/tag_models.py](src/zvt/tag/tag_models.py)
- [src/zvt/tag/tag_service.py](src/zvt/tag/tag_service.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/trading/trading_service.py](src/zvt/trading/trading_service.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



The Trading System in ZVT provides a comprehensive framework for creating, executing, and monitoring trading strategies. It bridges the gap between analytical components (Factor System, Stock Selection) and actual market interaction, offering mechanisms for both backtesting strategies and executing real trades through broker integration.

For information about trading strategies implementation details, see [Trading Strategies](#6.1). For backtesting configuration, see [Backtesting](#6.2).

## Overview and Architecture

The Trading System is positioned as a key component in ZVT's application layer, taking inputs from the Factor System and Stock Selection components to generate actionable trading decisions.

```mermaid
flowchart TD
    subgraph "Data Layer"
        KdataDB[(Kdata Database)]
        StockDB[(Stock Database)]
        PoolDB[(Stock Pool Database)]
    end

    subgraph "Analysis Layer"
        Factors["Factor System"]
        Selectors["Stock Selection"]
    end

    subgraph "Trading System"
        TradingPlan["TradingPlan Schema"]
        TradingService["Trading Service"]
        QMTIntegration["QMT Broker Integration"]
    end

    subgraph "Interfaces"
        REST["REST API"]
        DashUI["Dash & Plotly UI"]
        ScheduledTasks["Scheduled Tasks"]
    end

    KdataDB --> Factors
    StockDB --> Selectors
    Factors --> Selectors
    
    Factors --> TradingPlan
    Selectors --> TradingPlan
    
    TradingPlan --> TradingService
    QMTIntegration --> TradingService
    PoolDB --> TradingService
    
    TradingService --> REST
    TradingService --> DashUI
    ScheduledTasks --> TradingService
```

Sources:
- [src/zvt/trading/trading_service.py:36-121]()
- [src/zvt/broker/qmt/qmt_quote.py:31-44]()
- [README.md:40-63]()

## Core Components

### Trading Plan

The TradingPlan is the central entity of the Trading System, representing a specific trading intent for a particular stock on a given date. It contains details such as:

- Target stock information
- Trading date
- Buy and sell price targets
- Expected opening percentage
- Trading reason and signal type
- Execution status (init, pending, completed, etc.)

Trading plans can be created manually through the API or generated programmatically by strategies.

```mermaid
classDiagram
    class TradingPlan {
        id: String
        entity_id: String
        stock_id: String
        stock_code: String
        stock_name: String
        trading_date: Timestamp
        expected_open_pct: Float
        buy_price: Float
        sell_price: Float
        trading_reason: String
        trading_signal_type: String
        status: ExecutionStatus
        timestamp: Timestamp
    }
    
    class ExecutionStatus {
        <<enumeration>>
        init
        pending
        completed
        cancelled
        partial
    }
    
    TradingPlan --> ExecutionStatus
```

Sources:
- [src/zvt/trading/trading_service.py:86-121]()

### Trading Service

The Trading Service is the operational core of the Trading System, providing functions to:

1. Build and query trading plans
2. Process market quotes and calculate statistics
3. Analyze tag-based stock performance
4. Execute trading operations through broker integrations

```mermaid
flowchart LR
    subgraph "Trading Service Functions"
        buildPlan["build_trading_plan()"]
        queryPlan["query_trading_plan()"]
        getCurrentPlan["get_current_trading_plan()"]
        getFuturePlan["get_future_trading_plan()"]
        checkPlan["check_trading_plan()"]
        
        queryQuoteStats["query_quote_stats()"]
        calTagQuoteStats["cal_tag_quote_stats()"]
        queryTagQuotes["query_tag_quotes()"]
        queryStockQuotes["query_stock_quotes()"]
        
        queryKdata["query_kdata()"]
        queryTS["query_ts()"]
    end
    
    subgraph "External Components"
        TradingPlanSchema[("TradingPlan Schema")]
        StockQuoteSchema[("StockQuote Schema")]
        TagSystem["Tag System"]
        QMTBroker["QMT Broker"]
    end
    
    buildPlan --> TradingPlanSchema
    queryPlan --> TradingPlanSchema
    getCurrentPlan --> TradingPlanSchema
    getFuturePlan --> TradingPlanSchema
    checkPlan --> TradingPlanSchema
    
    queryQuoteStats --> StockQuoteSchema
    calTagQuoteStats --> StockQuoteSchema
    calTagQuoteStats --> TagSystem
    queryTagQuotes --> StockQuoteSchema
    queryTagQuotes --> TagSystem
    queryStockQuotes --> StockQuoteSchema
    
    queryKdata --> QMTBroker
    queryTS --> QMTBroker
```

Sources:
- [src/zvt/trading/trading_service.py:36-121]()
- [src/zvt/trading/trading_service.py:122-162]()
- [src/zvt/trading/trading_service.py:173-229]()
- [src/zvt/trading/trading_service.py:230-399]()

### QMT Broker Integration

ZVT integrates with QMT (Quantitative Trading Platform) to provide real-time market data and trading capabilities. The integration enables:

1. Real-time market ticks collection
2. Historical data retrieval
3. Quote and order processing

```mermaid
flowchart TD
    subgraph "QMT Broker Integration"
        recordTick["record_tick()"]
        tickToQuote["tick_to_quote()"]
        getKdata["get_kdata()"]
        getQmtStocks["get_qmt_stocks()"]
        getEntityList["get_entity_list()"]
    end
    
    subgraph "External Systems"
        QMTClient["QMT Client"]
        XTData["xtdata API"]
    end
    
    subgraph "ZVT Database"
        StockQuote[("StockQuote")]
        Stock1dKdata[("Stock1dKdata")]
        Stock1mQuote[("Stock1mQuote")]
        StockQuoteLog[("StockQuoteLog")]
    end
    
    QMTClient --> XTData
    XTData --> recordTick
    
    recordTick --> tickToQuote
    tickToQuote --> StockQuote
    tickToQuote --> Stock1dKdata
    tickToQuote --> Stock1mQuote
    tickToQuote --> StockQuoteLog
    
    getQmtStocks --> XTData
    getEntityList --> XTData
    getKdata --> XTData
```

Sources:
- [src/zvt/broker/qmt/qmt_quote.py:31-151]()
- [src/zvt/broker/qmt/qmt_quote.py:152-188]()
- [src/zvt/broker/qmt/qmt_quote.py:191-288]()
- [src/zvt/tasks/qmt_tick_runner.py:1-14]()

## Trading Plan Workflow

The Trading System operates through a defined workflow for creating, managing, and executing trading plans:

```mermaid
sequenceDiagram
    participant FS as Factor System
    participant TS as Trading System
    participant DB as Database
    participant Broker as QMT Broker
    participant UI as User Interface
    
    Note over FS,UI: Plan Creation Phase
    FS->>TS: Identify trading targets
    TS->>TS: build_trading_plan()
    TS->>DB: Store trading plan (status: init)
    
    Note over FS,UI: Plan Execution Phase
    TS->>DB: query_trading_plan()
    TS->>TS: check_trading_plan()
    TS->>TS: Update plan status to pending
    
    alt Manual Execution
        UI->>TS: Request execution
        TS->>Broker: Execute order
    else Automated Execution
        TS->>Broker: Execute order based on plan
    end
    
    Broker-->>TS: Order execution confirmation
    TS->>DB: Update plan status to completed/partial
    TS->>UI: Update UI with execution result
```

Sources:
- [src/zvt/trading/trading_service.py:86-121]()
- [src/zvt/trading/trading_service.py:122-162]()

## Market Data Processing

A critical function of the Trading System is processing market data to support trading decisions:

### Quote Statistics and Analysis

The system calculates various statistics from market quotes to analyze overall market conditions and specific stock groups:

| Function | Description |
|----------|-------------|
| `query_quote_stats()` | Calculates market-wide statistics (up/down counts, turnover, average change) |
| `cal_tag_quote_stats()` | Calculates statistics for stocks grouped by tags |
| `query_tag_quotes()` | Retrieves quotes for stocks with specific tags |
| `query_stock_quotes()` | Retrieves quotes for specific stocks with filtering options |

These functions enable the system to track market trends and identify opportunities based on tag-based stock groupings.

```mermaid
flowchart TD
    subgraph "Market Data Flow"
        QMTSource["QMT Data Source"]
        TickProcessing["Tick Processing"]
        QuoteStorage["Quote Storage"]
        StatsCalculation["Statistics Calculation"]
        
        subgraph "Quote Types"
            RealTimeQuote["StockQuote (real-time)"]
            MinuteQuote["Stock1mQuote (1-min)"]
            DailyQuote["Stock1dKdata (daily)"]
            HistoricalLog["StockQuoteLog (history)"]
        end
        
        subgraph "Statistics"
            MarketStats["Market Statistics"]
            TagStats["Tag-based Statistics"]
            PoolStats["Stock Pool Statistics"]
        end
    end
    
    QMTSource -->|"record_tick()"| TickProcessing
    TickProcessing -->|"tick_to_quote()"| QuoteStorage
    
    QuoteStorage --> RealTimeQuote
    QuoteStorage --> MinuteQuote
    QuoteStorage --> DailyQuote
    QuoteStorage --> HistoricalLog
    
    RealTimeQuote --> StatsCalculation
    MinuteQuote --> StatsCalculation
    
    StatsCalculation -->|"query_quote_stats()"| MarketStats
    StatsCalculation -->|"cal_tag_quote_stats()"| TagStats
    StatsCalculation -->|"query_tag_quotes()"| PoolStats
```

Sources:
- [src/zvt/trading/trading_service.py:173-229]()
- [src/zvt/trading/trading_service.py:230-287]()
- [src/zvt/broker/qmt/qmt_quote.py:191-288]()

## Stock Pool Integration

The Trading System works closely with ZVT's Stock Pool and Tag System to enable targeted trading strategies:

```mermaid
flowchart TD
    subgraph "Tag System"
        TagManagement["Tag Management"]
        StockTags["Stock Tags"]
        TagStats["Tag Statistics"]
    end
    
    subgraph "Stock Pool System"
        PoolCreation["Stock Pool Creation"]
        PoolQuery["Stock Pool Query"]
    end
    
    subgraph "Trading System"
        TradingPlan["Trading Plan"]
        QuoteAnalysis["Quote Analysis"]
    end
    
    TagManagement --> StockTags
    StockTags --> TagStats
    
    PoolCreation -->|"build_stock_pool()"| PoolQuery
    StockTags --> PoolCreation
    
    PoolQuery -->|"stock_pool_name"| QuoteAnalysis
    TagStats -->|"main_tag"| QuoteAnalysis
    QuoteAnalysis --> TradingPlan
```

The system allows:
1. Creating stock pools based on various criteria
2. Analyzing quote statistics by stock pool and tag
3. Generating trading plans for stocks in specific pools

Sources:
- [src/zvt/trading/trading_service.py:230-287]()
- [src/zvt/tag/tag_service.py:519-556]()
- [src/zvt/tasks/stock_pool_runner.py:115-125]()

## REST API Interface

The Trading System exposes its functionality through a REST API, allowing external applications to interact with it:

| Endpoint | Function | Description |
|----------|----------|-------------|
| `/api/trading/build_trading_plan` | `build_trading_plan` | Creates a new trading plan |
| `/api/trading/query_trading_plan` | `query_trading_plan` | Retrieves trading plans with pagination |
| `/api/trading/query_kdata` | `query_kdata` | Retrieves historical price data |
| `/api/trading/query_ts` | `query_ts` | Retrieves time series data |
| `/api/trading/query_tag_quotes` | `query_tag_quotes` | Retrieves quotes for tagged stocks |
| `/api/trading/query_stock_quotes` | `query_stock_quotes` | Retrieves stock quotes with filtering |

This API is essential for the frontend UI and allows integration with external trading systems.

Sources:
- [src/zvt/zvt_server.py:10-41]()
- [src/zvt/rest/trading.py]()

## Scheduled Tasks

The Trading System relies on several scheduled tasks to maintain up-to-date data and perform regular analyses:

```mermaid
flowchart LR
    subgraph "Scheduled Tasks"
        QmtTickRunner["QMT Tick Runner"]
        StockPoolRunner["Stock Pool Runner"]
        TodayShootRunner["Today Shoot Runner"]
    end
    
    subgraph "Functions"
        RecordTick["record_tick()"]
        RecordData["record_data_and_build_stock_pools()"]
        ComputeTop["compute_top_stocks()"]
        CalculateTop["calculate_top()"]
    end
    
    QmtTickRunner -->|"Every trading day 9:18"| RecordTick
    StockPoolRunner -->|"Every trading day 16:00"| RecordData
    RecordData --> ComputeTop
    TodayShootRunner -->|"Every trading day 9:30"| CalculateTop
```

These tasks ensure:
1. Real-time market data is captured (QMT Tick Runner)
2. Stock pools are updated with the latest data (Stock Pool Runner)
3. Notable market movements are identified (Today Shoot Runner)

Sources:
- [src/zvt/tasks/qmt_tick_runner.py:1-14]()
- [src/zvt/tasks/stock_pool_runner.py:115-132]()
- [src/zvt/tasks/today_shoot_runner.py:18-62]()
- [src/zvt/factors/top_stocks.py:154-236]()

## Integration with Tagging System

The Trading System leverages ZVT's tagging system to create more targeted and context-aware trading strategies:

```mermaid
flowchart TD
    subgraph "Tagging System"
        MainTag["Main Tags"]
        SubTag["Sub Tags"]
        HiddenTag["Hidden Tags"]
        StockTag["Stock Tags"]
    end
    
    subgraph "Trading System"
        StockPools["Stock Pools"]
        TagQuoteStats["Tag Quote Statistics"]
        TradingPlan["Trading Plans"]
    end
    
    MainTag --> StockTag
    SubTag --> StockTag
    HiddenTag --> StockTag
    
    StockTag -->|"build_stock_pools()"| StockPools
    StockTag -->|"cal_tag_quote_stats()"| TagQuoteStats
    
    StockPools --> TradingPlan
    TagQuoteStats --> TradingPlan
```

This integration allows:
1. Grouping stocks based on multiple tag dimensions (main, sub, hidden)
2. Analyzing market behavior by tag category
3. Creating trading plans targeting specific tag groups

Sources:
- [src/zvt/trading/trading_service.py:230-287]()
- [src/zvt/tag/tag_service.py:137-223]()
- [src/zvt/tag/tag_models.py:45-57]()

## Summary

The Trading System is a critical component of ZVT, bridging the gap between data analysis and market action. It provides a structured approach to creating, managing, and executing trading plans based on factors, stock selection, and market conditions. Through its integration with QMT, it offers real-time market data and trading capabilities, while its connection to the tagging system enables more nuanced trading strategies.

The system is highly flexible, supporting both automated and manual trading approaches, and exposing its functionality through a comprehensive REST API that can be accessed by various user interfaces.

Sources:
- [README.md:40-63]()
- [README.md:441-521]()
- [src/zvt/trading/trading_service.py]()
- [src/zvt/broker/qmt/qmt_quote.py]()

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [examples/factors/__init__.py](examples/factors/__init__.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



Trading strategies in ZVT (Zhou Variable Trading) are systematic methods for selecting trading targets, generating signals, and executing trades. This document explains how to define and implement trading strategies within the ZVT framework. For information about backtesting strategies, see [Backtesting](#6.2), and for details on executing trading plans, see [Trading Plans](#6.3).

## Overview of Trading Strategy Architecture

Trading strategies in ZVT operate within a broader system architecture that connects data sources, factors, and execution mechanisms. The following diagram illustrates this relationship:

```mermaid
flowchart TD
    subgraph "Data Sources"
        Kdata["Kdata (price)"]
        FinancialData["Financial Data"]
        StockPools["Stock Pools"]
        TagSystem["Stock Tags"]
    end

    subgraph "Factor System"
        TechnicalFactors["Technical Factors"]
        FundamentalFactors["Fundamental Factors"]
        CustomFactors["Custom Factors"]
        Transformers["Data Transformers"]
    end

    subgraph "Strategy Components"
        TargetSelector["Target Selector"]
        SignalGenerator["Signal Generator"]
        RiskManager["Risk Manager"]
    end

    subgraph "Trading System"
        StockTrader["StockTrader"]
        FollowIITrader["FollowIITrader"]
        OtherTraders["Custom Traders"]
        BacktestEngine["Backtesting Engine"]
    end

    subgraph "Outputs"
        TradingPlan["Trading Plan"]
        Performance["Performance Metrics"]
        Visualization["Strategy Visualization"]
    end

    Kdata & FinancialData & StockPools & TagSystem --> Factor System
    Factor System --> Strategy Components
    Strategy Components --> Trading System
    Trading System --> Outputs
```

Sources: [README.md:478-513](), [README.md:462-470]()

## Strategy Types

ZVT supports two primary approaches to implementing trading strategies:

### 1. Solo (Free Style) Strategies

Solo strategies provide a flexible approach where you can define custom logic for each time step. These strategies typically:

- Operate at specific time points (e.g., daily, weekly)
- Calculate conditions based on events or data
- Make buy/sell decisions using custom logic
- Are implemented by extending base trader classes like `StockTrader`

### 2. Formal (Structured) Strategies

Formal strategies use ZVT's two-dimensional index multi-entity calculation model. These strategies:

- Use a structured approach with reusable components
- Leverage factors and transformers for signal generation
- Follow a well-defined process flow
- Support complex multi-entity analysis

```mermaid
flowchart LR
    subgraph "Solo Strategy Approach"
        SoloStart["Start"]
        SoloEvents["Handle Time Events"]
        SoloCalculate["Calculate Conditions"]
        SoloBuySell["Execute Buy/Sell"]
        SoloEnd["End"]

        SoloStart --> SoloEvents --> SoloCalculate --> SoloBuySell --> SoloEnd
    end

    subgraph "Formal Strategy Approach"
        FormalStart["Start"]
        FormalDataDF["Create data_df"]
        FormalFactorDF["Transform to factor_df"]
        FormalResultDF["Generate result_df"]
        FormalTargets["Select Targets"]
        FormalTrade["Trade Targets"]
        FormalEnd["End"]

        FormalStart --> FormalDataDF --> FormalFactorDF --> FormalResultDF --> FormalTargets --> FormalTrade --> FormalEnd
    end
```

Sources: [README.md:451-463](), [README.md:522-607]()

## Strategy Implementation

### Solo Strategy Implementation

Solo strategies are implemented by extending the `StockTrader` class and overriding the `on_time` method. This method is called at each time step of the backtest and contains the strategy logic.

A simple example is the `FollowIITrader` strategy that follows institutional investors:

```
class FollowIITrader(StockTrader):
    # Implement logic to buy when institutions increase position by >5%
    # and sell when they reduce position by >50%
    def on_time(self, timestamp: pd.Timestamp):
        # Get recent report date
        # Query institutional activity
        # Make buy/sell decisions
        # Execute trades
```

Key methods to implement or override:
- `on_time(timestamp)`: Called at each time step to execute strategy logic
- `trade_the_targets(...)`: Executes trades based on selected targets

Sources: [README.md:479-513]()

### Formal Strategy Implementation

Formal strategies use ZVT's factor system and follow a structured approach:

1. Create a factor using historical data (`data_df`)
2. Transform the data using a transformer (`factor_df`)
3. Generate trading signals (`result_df`)
4. Select trading targets based on signals
5. Execute trades on the selected targets

Here's the typical workflow:

```mermaid
flowchart TD
    QueryData["query_data()"] --> DataDF["data_df"]
    DataDF --> |"Transform"| FactorDF["factor_df"]
    FactorDF --> |"Apply logic"| ResultDF["result_df"]
    ResultDF --> |"get_targets()"| SelectedTargets["Selected Targets"]
    SelectedTargets --> |"trade_the_targets()"| ExecuteTrades["Execute Trades"]
```

Sources: [README.md:539-608]()

## Key Components

### Factors and Transformers

Factors are the building blocks of trading strategies in ZVT. They transform raw data into meaningful signals that can be used for trading decisions.

Common factors and transformers include:

- `BullFactor`: Identifies bullish patterns
- `MacdTransformer`: Calculates MACD technical indicator 
- `VolumeUpMaFactor`: Identifies volume breakouts above moving averages

Factors are structured with three main components:
- `data_df`: Original two-dimensional indexed data from the database
- `factor_df`: Transformed data with calculated indicators
- `result_df`: Final trading signals (filter_result as True/False or score_result as 0-1)

Sources: [src/zvt/factors/top_stocks.py:54-100](), [README.md:531-573]()

### Target Selection

The target selection process identifies which securities to trade based on factor signals. There are several built-in functions for target selection:

- `get_top_performance_entities_by_periods()`: Selects top-performing entities
- `get_vol_up_stocks()`: Selects stocks with volume breakouts
- `get_limit_up_stocks()`: Selects stocks hitting limit up
- `get_entity_ids_by_filter()`: Selects entities based on custom filters

```mermaid
flowchart LR
    subgraph "Target Selection Process"
        FactorResults["Factor Results"]
        FilterCriteria["Filter Criteria"]
        PerformanceCriteria["Performance Criteria"]
        CustomLogic["Custom Logic"]
        
        FactorResults & FilterCriteria & PerformanceCriteria & CustomLogic --> TargetSelector["Target Selector"]
        TargetSelector --> SelectedTargets["Selected Targets"]
    end
    
    subgraph "Target Types"
        LongTargets["Long Targets"]
        ShortTargets["Short Targets"]
        HoldTargets["Hold Targets"]
    end
    
    SelectedTargets --> LongTargets & ShortTargets & HoldTargets
```

Sources: [src/zvt/factors/top_stocks.py:155-232](), [README.md:573-601]()

### Trading Execution

Once targets are selected, the trading system executes trades through the `trade_the_targets()` method. This method:

1. Receives the set of long and short targets
2. Calculates position sizes based on the strategy's position sizing logic
3. Generates trading orders
4. Updates the portfolio state

Example from `FollowIITrader`:
```python
self.trade_the_targets(
    due_timestamp=timestamp, 
    happen_timestamp=timestamp,
    long_selected=set(long_df['entity_id'].to_list()),
    short_selected=set(short_df['entity_id'].to_list())
)
```

Sources: [README.md:500-502]()

## Example Strategies

### Institutional Investor Follower

The `FollowIITrader` strategy follows institutional investors' actions:

1. At each time step, it gets the most recent report date
2. Queries the summary of institutional activities
3. Selects stocks where institutions have increased their position by >5% for long positions
4. Selects stocks where institutions have decreased their position by >50% for short positions
5. Executes trades on these targets

```python
# Buy when institutions increase position by >5%
long_df = df[df['change_ratio'] > 0.05]
# Sell when institutions reduce position by >50%
short_df = df[df['change_ratio'] < -0.5]
```

Sources: [README.md:479-513]()

### Volume Breakout Strategy

The `VolumeUpMaFactor` strategy identifies stocks with volume breakouts:

1. Filters stocks based on market cap (small or big)
2. Applies turnover and turnover rate thresholds
3. Identifies stocks where price has broken above moving averages
4. Selects stocks with significant volume increases
5. Trades these targets when they meet the criteria

Sources: [src/zvt/factors/top_stocks.py:55-100]()

## Running and Testing Strategies

After implementing a strategy, you can:

1. Run it with historical data to backtest performance
2. Visualize results through the Dash & Plotly UI
3. Generate trading plans for actual execution

Example of running a strategy:

```python
FollowIITrader(
    start_timestamp='2002-01-01', 
    end_timestamp='2021-01-01', 
    entity_ids=[entity_id],
    provider='em', 
    adjust_type=AdjustType.qfq, 
    profit_threshold=None
).run()
```

After running, you can view the results at http://127.0.0.1:8050/ (if using the included UI).

Sources: [README.md:521-524](), [README.md:32-50]()

## Integration with ZVT Components

Trading strategies in ZVT integrate with multiple system components:

```mermaid
flowchart TD
    subgraph "Trading Strategy Ecosystem"
        TS["Trading Strategies"]
    end
    
    subgraph "Supporting Systems"
        DS["Data System"]
        AS["Analysis System"]
        TS --> |"Uses"| DS
        TS --> |"Uses"| AS
        
        subgraph "Data System Components"
            Recorders["Data Recorders"]
            Storage["Database Storage"]
            API["Data API"]
            DS --> Recorders --> Storage --> API
        end
        
        subgraph "Analysis System Components"
            Factors["Factor System"]
            Selectors["Stock Selectors"]
            Stats["Statistical Analysis"]
            AS --> Factors & Selectors & Stats
        end
    end
    
    subgraph "Output Systems"
        BS["Backtesting System"]
        RS["Reporting System"]
        VS["Visualization System"]
        TS --> BS
        TS --> RS
        TS --> VS
    end
```

### Data System Integration

Strategies access data through:
- Direct schema queries: `Stock1dKdata.query_data()`
- Helper functions: `get_entities()`, `query_data()`
- Factor data frames: `factor.data_df`, `factor.factor_df`

### Factor System Integration

Strategies use factors for:
- Technical analysis: MA, MACD, etc.
- Fundamental analysis: Finance factors, growth rates
- Custom factors: Combined or specialized indicators

### Tag and Stock Pool Integration

Strategies can use the tag system and stock pools for target filtering:
- Use predefined pools like `main_line`, `vol_up`
- Filter by tags (industry, concept, etc.)
- Build specialized pools for strategy execution

Sources: [src/zvt/tasks/stock_pool_runner.py:115-124](), [README.md:462-470]()

## Summary

Trading strategies in ZVT provide a flexible yet structured approach to systematic trading. Whether using the free-style "solo" approach or the more formal factor-based approach, ZVT offers comprehensive tools for developing, testing, and implementing trading strategies.

For backtesting your strategies, refer to the [Backtesting](#6.2) documentation. For implementing trading plans based on your strategies, see [Trading Plans](#6.3).

---

# Page: Backtesting

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



Backtesting is a crucial component of ZVT (Zhou Variable Trading) that allows users to evaluate trading strategies using historical data before deploying them in live trading. This document explains the backtesting system's architecture, implementation approaches, and how to use it effectively.

For information about specific trading strategies, see [Trading Strategies](#6.1). For information about trading plans derived from backtesting, see [Trading Plans](#6.3).

## Overview

The backtesting system in ZVT simulates how a trading strategy would have performed over a specified historical period. It provides a framework for defining strategies, applying them to historical data, simulating buy/sell decisions, and evaluating performance metrics.

```mermaid
flowchart TD
    subgraph "Data Sources"
        HistoricalData["Historical Data"]
        FactorData["Factor Data"]
        EntityEvents["Entity Events"]
    end

    subgraph "Strategy Definition"
        SoloMode["Solo Mode (Free Style)"]
        FormalMode["Formal Mode (Factor-Based)"]
    end

    subgraph "Backtesting Engine"
        DataLoader["Data Loader"]
        SignalGenerator["Signal Generator"]
        PositionManager["Position Manager"]
        PerformanceCalculator["Performance Calculator"]
    end

    subgraph "Analysis & Visualization"
        DashUI["Dash & Plotly UI"]
        PerformanceMetrics["Performance Metrics"]
        TradeAnalysis["Trade Analysis"]
    end

    HistoricalData & FactorData & EntityEvents --> DataLoader
    SoloMode & FormalMode --> SignalGenerator
    DataLoader --> SignalGenerator
    SignalGenerator --> PositionManager
    PositionManager --> PerformanceCalculator
    PerformanceCalculator --> DashUI & PerformanceMetrics & TradeAnalysis
```

Sources: [README.md:34-50](), [README.md:446-520]()

## Strategy Implementation Approaches

ZVT supports two main approaches for implementing trading strategies for backtesting:

### 1. Solo Mode (Free Style)

In this approach, you create a custom trader class that inherits from `StockTrader` and implement the `on_time` method to define your trading logic. This provides flexibility for intuitive and custom strategies.

```mermaid
classDiagram
    class StockTrader {
        +entity_ids: List
        +provider: str
        +adjust_type: AdjustType
        +start_timestamp: str
        +end_timestamp: str
        +run()
        +on_time(timestamp)
        +trade_the_targets(due_timestamp, happen_timestamp, long_selected, short_selected)
    }
    
    class FollowIITrader {
        +finish_date: date
        +on_time(timestamp)
    }
    
    StockTrader <|-- FollowIITrader
```

Sources: [README.md:468-513]()

### 2. Formal Mode (Factor-Based)

This approach uses a structured two-dimensional index multi-entity calculation model with factors and transformers. It's more systematic and suitable for complex strategies.

```mermaid
classDiagram
    class Factor {
        +entity_schema: EntityType
        +data_schema: DataSchema
        +entity_ids: List
        +start_timestamp: str
        +end_timestamp: str
        +data_df: DataFrame
        +factor_df: DataFrame
        +result_df: DataFrame
        +get_targets(timestamp, target_type)
    }
    
    class Transformer {
        +transform(df_or_dfs)
    }
    
    class BullFactor {
        +transformer: Transformer
    }
    
    class MacdTransformer {
        +count_live_dead: bool
        +transform(df_or_dfs)
    }
    
    Factor <|-- BullFactor
    Transformer <|-- MacdTransformer
    BullFactor o-- MacdTransformer
```

Sources: [README.md:528-538]()

## Running a Backtest

To run a backtest using the Solo Mode approach:

1. Ensure you have the necessary historical data
2. Create an instance of your strategy class
3. Call the `run()` method

Example from the README:

```python
if __name__ == '__main__':
    entity_id = 'stock_sh_600519'
    Stock1dKdata.record_data(entity_id=entity_id, provider='em')
    StockActorSummary.record_data(entity_id=entity_id, provider='em')
    FollowIITrader(start_timestamp='2002-01-01', end_timestamp='2021-01-01', entity_ids=[entity_id],
                  provider='em', adjust_type=AdjustType.qfq, profit_threshold=None).run()
```

Key parameters for backtest configuration:

| Parameter | Description |
|-----------|-------------|
| `start_timestamp` | Start date of the backtest period |
| `end_timestamp` | End date of the backtest period |
| `entity_ids` | List of stock codes to trade |
| `provider` | Data provider (e.g., 'em' for EastMoney) |
| `adjust_type` | Price adjustment type (e.g., AdjustType.qfq for forward adjustment) |
| `profit_threshold` | Optional threshold for taking profits |

Sources: [README.md:507-513]()

## Backtesting Workflow

```mermaid
flowchart LR
    DataPrep["Data Preparation"]
    StrategyDef["Strategy Definition"]
    Execution["Backtest Execution"]
    Analysis["Results Analysis"]
    Refinement["Strategy Refinement"]
    
    DataPrep --> StrategyDef
    StrategyDef --> Execution
    Execution --> Analysis
    Analysis --> Refinement
    Refinement -.-> StrategyDef
    
    subgraph "Data Preparation Steps"
        direction TB
        RecordMeta["Record Metadata"]
        RecordKdata["Record Historical Prices"]
        RecordEvents["Record Entity Events"]
    end
    
    subgraph "Analysis Steps"
        direction TB
        ViewFactor["View Factor Performance"]
        ViewSignals["View Buy/Sell Signals"]
        ViewMetrics["View Performance Metrics"]
    end
    
    DataPrep --- RecordMeta & RecordKdata & RecordEvents
    Analysis --- ViewFactor & ViewSignals & ViewMetrics
```

Sources: [README.md:446-520]()

## Visualizing Results

After running a backtest, you can visualize and analyze the results using the Dash & Plotly UI:

1. Run the UI server:
   ```bash
   zvt
   ```

2. Open [http://127.0.0.1:8050/](http://127.0.0.1:8050/) in your browser

The UI provides comprehensive visualizations:

- Factor values and buy/sell signals
- Trade entry and exit points
- Equity curve and drawdowns
- Performance metrics

```mermaid
flowchart TD
    subgraph "Dash & Plotly UI"
        FactorView["Factor View"]
        TraderView["Trader View"]
        
        subgraph "Factor View Components"
            FactorChart["Factor Chart"]
            SignalIndicators["Signal Indicators"]
            EntitySelection["Entity Selection"]
        end
        
        subgraph "Trader View Components"
            EquityCurve["Equity Curve"]
            TradeTable["Trade Table"]
            PerformanceStats["Performance Statistics"]
            DrawdownChart["Drawdown Chart"]
        end
        
        FactorView --- FactorChart & SignalIndicators & EntitySelection
        TraderView --- EquityCurve & TradeTable & PerformanceStats & DrawdownChart
    end
```

Sources: [README.md:42-46](), [README.md:517-518]()

## Example: FollowIITrader Strategy

The FollowIITrader strategy is a simple example that follows institutional investors:

- **Buy Signal**: When institutions increase their position by more than 5%
- **Sell Signal**: When institutions reduce their position by more than 50%

Implementation:

```python
class FollowIITrader(StockTrader):
    finish_date = None

    def on_time(self, timestamp: pd.Timestamp):
        recent_report_date = to_pd_timestamp(get_recent_report_date(timestamp))
        if self.finish_date and is_same_date(recent_report_date, self.finish_date):
            return
        filters = [StockActorSummary.actor_type == ActorType.raised_fund.value,
                   StockActorSummary.report_date == recent_report_date]

        if self.entity_ids:
            filters = filters + [StockActorSummary.entity_id.in_(self.entity_ids)]

        df = StockActorSummary.query_data(filters=filters)

        if pd_is_not_null(df):
            self.logger.info(f'{df}')
            self.finish_date = recent_report_date

        long_df = df[df['change_ratio'] > 0.05]
        short_df = df[df['change_ratio'] < -0.5]
        try:
            self.trade_the_targets(due_timestamp=timestamp, happen_timestamp=timestamp,
                                   long_selected=set(long_df['entity_id'].to_list()),
                                   short_selected=set(short_df['entity_id'].to_list()))
        except Exception as e:
            self.logger.error(e)
```

Sources: [README.md:478-504]()

## System Integration

The backtesting component is well-integrated with other ZVT systems:

```mermaid
flowchart TD
    subgraph "Data System"
        Database[(SQLite Database)]
        DataAPI["Data API"]
        EntityEvents["Entity Events"]
    end
    
    subgraph "Analysis System"
        FactorSystem["Factor System"]
        StockSelection["Stock Selection"]
        Stats["Statistical Analysis"]
    end
    
    subgraph "Backtesting System"
        BacktestEngine["Backtest Engine"]
        PerformanceAnalysis["Performance Analysis"]
        Visualization["Visualization"]
    end
    
    subgraph "Trading System"
        TradingPlans["Trading Plans"]
        RealTimeExecution["Real-time Execution"]
    end
    
    Database --> DataAPI
    DataAPI --> EntityEvents
    
    EntityEvents --> FactorSystem
    EntityEvents --> BacktestEngine
    
    FactorSystem --> StockSelection
    FactorSystem --> BacktestEngine
    StockSelection --> BacktestEngine
    
    BacktestEngine --> PerformanceAnalysis
    PerformanceAnalysis --> Visualization
    PerformanceAnalysis --> Stats
    
    BacktestEngine --> TradingPlans
    TradingPlans --> RealTimeExecution
```

Sources: [README.md:606-611]()

## Performance Metrics

The backtesting system calculates various performance metrics to evaluate strategy effectiveness:

| Metric | Description |
|--------|-------------|
| Total Return | Overall percentage return for the backtest period |
| Annualized Return | Return normalized to a yearly basis |
| Max Drawdown | Largest percentage drop from peak to trough |
| Sharpe Ratio | Risk-adjusted return metric |
| Win Rate | Percentage of profitable trades |
| Profit/Loss Ratio | Average profit of winning trades divided by average loss of losing trades |
| Avg Holding Period | Average duration of positions |
| Number of Trades | Total number of trades executed |

Sources: [README.md:44-45]()

## Extending the Backtesting System

ZVT's backtesting system is designed to be extensible:

1. **Custom Factors**: Implement your own factors by extending the `Factor` base class
2. **Custom Transformers**: Create new transformers to calculate technical indicators
3. **Custom Traders**: Implement specialized trading logic by extending `StockTrader`
4. **Custom Performance Metrics**: Define additional metrics for strategy evaluation

For more examples of custom strategies, refer to the examples in the repository: [https://github.com/zvtvz/zvt/tree/master/examples/trader](https://github.com/zvtvz/zvt/tree/master/examples/trader)

Sources: [README.md:520]()

## Best Practices

1. **Data Quality**: Ensure your historical data is accurate and complete before backtesting
2. **Avoid Overfitting**: Test your strategy across different time periods and market conditions
3. **Include Transaction Costs**: Factor in realistic transaction costs for more accurate results
4. **Validation**: Split your historical data into training and validation periods
5. **Multiple Assets**: Test your strategy on a diverse set of assets to assess robustness
6. **Parameter Sensitivity**: Test how sensitive your strategy is to parameter changes

---

# Page: Trading Plans

# Trading Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/zvt/broker/qmt/qmt_quote.py](src/zvt/broker/qmt/qmt_quote.py)
- [src/zvt/rest/work.py](src/zvt/rest/work.py)
- [src/zvt/tag/tag_models.py](src/zvt/tag/tag_models.py)
- [src/zvt/tag/tag_service.py](src/zvt/tag/tag_service.py)
- [src/zvt/trading/trading_service.py](src/zvt/trading/trading_service.py)

</details>



## Purpose and Scope

The Trading Plans system in ZVT provides a structured way to define, track, and execute trading intentions. A trading plan encapsulates all the information needed to perform a trade, including the target stock, entry and exit prices, and trading rationale. This document covers how trading plans are created, stored, and used within the ZVT framework.

For information about implementing specific trading strategies that might generate trading plans, see [Trading Strategies](#6.1). For information about testing these strategies, see [Backtesting](#6.2).

## Trading Plan Structure

Trading plans in ZVT are stored as database records that capture all the details needed to execute a trade.

### Trading Plan Structure

```mermaid
classDiagram
    class TradingPlan {
        +id: string
        +entity_id: string
        +stock_id: string
        +stock_code: string
        +stock_name: string
        +trading_date: timestamp
        +expected_open_pct: float
        +buy_price: float
        +sell_price: float
        +trading_reason: string
        +trading_signal_type: string
        +status: string
        +timestamp: timestamp
    }
```

The key attributes include:
- **Stock identifiers**: `stock_id`, `stock_code`, and `stock_name` identify the target stock
- **Price parameters**: `expected_open_pct`, `buy_price`, and `sell_price` set the trade boundaries
- **Execution timing**: `trading_date` indicates when the plan should be activated
- **Trading logic**: `trading_reason` and `trading_signal_type` document the rationale
- **State tracking**: `status` tracks the plan's execution state

Sources: [src/zvt/trading/trading_service.py:86-121]()

## Creating Trading Plans

Trading plans are created using the `build_trading_plan` function, which accepts a `BuildTradingPlanModel` containing all the necessary trade details.

```mermaid
flowchart LR
    BuildTradingPlanModel["BuildTradingPlanModel"] -->|Input to| BuildTradingPlan["build_trading_plan()"]
    BuildTradingPlan -->|Creates or updates| TradingPlan["TradingPlan record"]
    
    subgraph "Required inputs"
        StockID["stock_id"]
        TradingDate["trading_date"]
        TradingSignalType["trading_signal_type"]
        TradingReason["trading_reason (optional)"]
        BuyPrice["buy_price (optional)"]
        SellPrice["sell_price (optional)"]
        ExpectedOpenPct["expected_open_pct (optional)"]
    end
    
    subgraph "Initial values"
        InitStatus["status = 'init'"]
    end
```

The function creates a unique ID for the trading plan based on the stock ID, trading date, and signal type. If a plan with the same ID already exists, it updates the existing plan rather than creating a new one.

Sources: [src/zvt/trading/trading_service.py:86-121]()

## Trading Plan Lifecycle

Trading plans go through several states as they are created, activated, and executed.

```mermaid
stateDiagram-v2
    [*] --> init: build_trading_plan()
    init --> pending: When trading date arrives
    pending --> InProgress: When buy order is placed
    InProgress --> Completed: When sell order completes
    InProgress --> Failed: Error/stop-loss hit
    Completed --> [*]
    Failed --> [*]
    
    note right of init
        Plan created but not active yet
    end note
    
    note right of pending
        Plan is active and waiting for 
        execution conditions
    end note
```

The lifecycle is managed through the following functions:
- `check_trading_plan()`: Identifies plans scheduled for the current date
- `get_current_trading_plan()`: Retrieves plans in the "pending" state
- `get_future_trading_plan()`: Retrieves plans in the "init" state

Sources: [src/zvt/trading/trading_service.py:141-171]()

## Querying Trading Plans

The system provides several ways to query and retrieve trading plans:

```mermaid
flowchart TD
    TradingPlans[(TradingPlan DB)] --> QueryFunctions
    
    subgraph "QueryFunctions"
        QueryTradingPlan["query_trading_plan()"]
        GetCurrentTradingPlan["get_current_trading_plan()"]
        GetFutureTradingPlan["get_future_trading_plan()"]
    end
    
    QueryTradingPlan -- "Filter by time range" --> FilteredPlans["Filtered Plans"]
    GetCurrentTradingPlan -- "status='pending'" --> CurrentPlans["Current Plans"]
    GetFutureTradingPlan -- "status='init'" --> FuturePlans["Future Plans"]
```

The `query_trading_plan` function supports both relative and absolute time ranges for flexible querying.

Sources: [src/zvt/trading/trading_service.py:124-138](), [src/zvt/trading/trading_service.py:141-158]()

## Integration with Other ZVT Systems

Trading plans integrate with various other components of the ZVT framework:

```mermaid
flowchart TD
    subgraph "Data Selection System"
        StockTags["StockTags"] --> StockPools["StockPools"]
        SetStockTags["set_stock_tags()"] --> StockTags
        BuildStockPool["build_stock_pool()"] --> StockPools
    end
    
    subgraph "Market Data System"
        QMTQuote["QMT Quote Provider"] -->|"tick_to_quote()"| StockQuote["StockQuote/Stock1mQuote"]
    end
    
    subgraph "Trading Plan System"
        StockPools -->|"query_stock_quotes()"| StockSelection["Stock Selection"]
        StockSelection -->|"Selected stocks"| BuildTradingPlan["build_trading_plan()"]
        BuildTradingPlan --> TradingPlan["TradingPlan"]
        
        StockQuote -->|"Price data"| CheckTradingPlan["check_trading_plan()"]
        CheckTradingPlan -->|"Activate plans"| TradingPlan
    end
    
    subgraph "Execution System"
        TradingPlan -->|"Pending plans"| TradeExecution["Trade Execution"]
        TradeExecution -->|"buy_stocks()"| BuyTransaction["Buy Transaction"]
        TradeExecution -->|"sell_stocks()"| SellTransaction["Sell Transaction"]
        BuyTransaction -->|"Update status"| TradingPlan
        SellTransaction -->|"Update status"| TradingPlan
    end
```

Key integration points:
1. **Stock Tags and Pools**: Used to select stocks for trading plans 
2. **Market Data**: Provides price information for plan execution timing
3. **Execution**: Handles the actual buying and selling of stocks based on plan parameters

Sources: [src/zvt/trading/trading_service.py:330-448](), [src/zvt/broker/qmt/qmt_quote.py:210-290](), [src/zvt/tag/tag_service.py:520-556]()

## Creating Trading Plans Programmatically

Here's how to create a trading plan programmatically:

```python
# Import the necessary modules
from zvt.trading.trading_models import BuildTradingPlanModel
from zvt.trading.trading_service import build_trading_plan
from zvt.trading.common import TradingSignalType
from zvt.utils.time_utils import current_date

# Create a trading plan
plan = build_trading_plan(
    BuildTradingPlanModel(
        stock_id="stock_sh_600000",  # Example: Shanghai Pudong Development Bank
        trading_date=current_date(),
        trading_signal_type=TradingSignalType.open_long,
        buy_price=10.5,
        sell_price=11.2,
        trading_reason="Breakout from resistance level",
        expected_open_pct=0.02
    )
)
```

Sources: [src/zvt/trading/trading_service.py:86-121]()

## Trading Plan REST API

The ZVT system provides REST API endpoints for working with trading plans. These can be accessed through the ZVT server.

| Endpoint | Method | Description | Parameters |
|----------|--------|-------------|------------|
| `/api/trading/build_trading_plan` | POST | Creates a new trading plan | `BuildTradingPlanModel` |
| `/api/trading/query_trading_plan` | POST | Retrieves trading plans | `QueryTradingPlanModel` |
| `/api/trading/current_trading_plan` | GET | Gets current trading plans | None |
| `/api/trading/future_trading_plan` | GET | Gets future trading plans | None |

Sources: [src/zvt/rest/work.py:50-273]()

## Execution Status Flow

The execution status field (`status`) in the trading plan tracks the plan's progression through its lifecycle:

```mermaid
flowchart LR
    Init["init"] -->|"check_trading_plan()"| Pending["pending"]
    Pending -->|"buy_stocks()"| InProgress["in_progress"]
    InProgress -->|"sell_stocks()"| Completed["completed"]
    InProgress -->|"Error/Stop-loss"| Failed["failed"]
    
    style Init stroke-width:2px
    style Pending stroke-width:2px
    style InProgress stroke-width:2px
    style Completed stroke-width:2px
    style Failed stroke-width:2px
```

The current implementation has placeholders for the `buy_stocks()` and `sell_stocks()` functions, which would handle the actual trade execution.

Sources: [src/zvt/trading/trading_service.py:402-407]()

## Future Development

The trading plan system is designed with hooks for future expansion. In particular:

1. **Trade Execution**: The `buy_stocks()` and `sell_stocks()` functions are currently placeholders that could be implemented to connect with brokerage APIs.

2. **Performance Tracking**: There's potential to extend the system to track the performance of executed trading plans.

3. **Automated Plan Generation**: Connecting with the backtesting system could allow for automated generation of trading plans based on strategy signals.

Sources: [src/zvt/trading/trading_service.py:402-407]()

## Summary

Trading plans in ZVT provide a structured way to define and track trades from creation to execution. They integrate with the stock tagging, market data, and (potentially) trade execution systems to form a complete trading workflow. The current implementation focuses on plan definition and management, with execution capabilities designed as extension points for future development.

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



The REST API component in ZVT (Zhou Variable Trading) provides a standardized interface for accessing ZVT's data, analysis, and trading capabilities through HTTP requests. It enables integration with custom applications, third-party systems, and the included web UI, allowing for flexible interaction with the framework's functionality.

## Server Setup and Configuration

### Prerequisites

Before starting the API server, you need to initialize the tag system by running these scripts in sequence:

```shell
python src/zvt/tasks/init_tag_system.py
python src/zvt/tasks/stock_pool_runner.py
python src/zvt/tasks/qmt_data_runner.py
python src/zvt/tasks/qmt_tick_runner.py
```

Sources: [src/zvt/tasks/init_tag_system.py](), [src/zvt/tasks/stock_pool_runner.py](), [src/zvt/tasks/qmt_data_runner.py](), [src/zvt/tasks/qmt_tick_runner.py]()

### Installing Dependencies

Make sure Uvicorn is installed:

```shell
pip install uvicorn
```

Sources: [README.md:65-67]()

### Starting the Server

Start the server using the `zvt_server` command:

```shell
zvt_server
```

Or run it directly from the source code:

```shell
python src/zvt/zvt_server.py
```

The server runs on port 8090 by default. You can access the API documentation at:

```
http://127.0.0.1:8090/docs
```

Sources: [src/zvt/zvt_server.py:44-46](), [README.md:68-79]()

## API Architecture

### API Router Structure

```mermaid
graph TD
    subgraph "REST API Server"
        FastAPI["FastAPI Application"]
        
        subgraph "Routers"
            DataRouter["Data Router (zvt.rest.data)"]
            FactorRouter["Factor Router (zvt.rest.factor)"]
            TradingRouter["Trading Router (zvt.rest.trading)"]
            WorkRouter["Work Router (zvt.rest.work)"]
            MiscRouter["Misc Router (zvt.rest.misc)"]
        end
    end

    FastAPI --> DataRouter
    FastAPI --> FactorRouter
    FastAPI --> TradingRouter
    FastAPI --> WorkRouter
    FastAPI --> MiscRouter

    DataRouter --> DataEndpoints["Data Endpoints (/data/*)"]
    FactorRouter --> FactorEndpoints["Factor Endpoints (/factor/*)"]
    TradingRouter --> TradingEndpoints["Trading Endpoints (/trading/*)"]
    WorkRouter --> WorkEndpoints["Work Endpoints (/work/*)"]
    MiscRouter --> MiscEndpoints["Misc Endpoints (/misc/*)"]
```

Sources: [src/zvt/zvt_server.py:11-39]()

### Client-Server Interaction

```mermaid
graph TD
    subgraph "Client Applications"
        WebUI["Web UI"]
        Scripts["Python Scripts"]
        OtherClients["Other Clients"]
    end

    subgraph "REST API Server"
        FastAPI["FastAPI Application"]
        DataRouter["Data Router"]
        FactorRouter["Factor Router"]
        TradingRouter["Trading Router"]
        WorkRouter["Work Router"]
        MiscRouter["Misc Router"]
    end

    subgraph "Backend Services"
        DataLayer["Data Layer"]
        AnalysisLayer["Analysis Layer"]
        TradingSystem["Trading System"]
    end

    WebUI --> FastAPI
    Scripts --> FastAPI
    OtherClients --> FastAPI

    FastAPI --> DataRouter
    FastAPI --> FactorRouter
    FastAPI --> TradingRouter
    FastAPI --> WorkRouter
    FastAPI --> MiscRouter

    DataRouter --> DataLayer
    FactorRouter --> AnalysisLayer
    TradingRouter --> TradingSystem
    WorkRouter --> DataLayer
    WorkRouter --> AnalysisLayer
    WorkRouter --> TradingSystem
    MiscRouter --> DataLayer
```

Sources: [src/zvt/zvt_server.py]()

### Data Flow Through the API

```mermaid
sequenceDiagram
    participant ClientApp as "Client Application"
    participant APIServer as "REST API Server"
    participant DataLayer as "Data Layer"
    participant AnalysisLayer as "Analysis Layer"
    participant TradingSystem as "Trading System"

    ClientApp->>APIServer: GET /data/entities/stock
    APIServer->>DataLayer: Query Stock Entities
    DataLayer-->>APIServer: Return Stock Data
    APIServer-->>ClientApp: JSON Response

    ClientApp->>APIServer: GET /data/kdata/stock_sz_000001
    APIServer->>DataLayer: Query Price Data
    DataLayer-->>APIServer: Return Price Data
    APIServer-->>ClientApp: JSON Response

    ClientApp->>APIServer: POST /factor/calculate
    APIServer->>DataLayer: Get Raw Data
    DataLayer-->>APIServer: Return Raw Data
    APIServer->>AnalysisLayer: Calculate Factor
    AnalysisLayer-->>APIServer: Return Factor Data
    APIServer-->>ClientApp: JSON Response

    ClientApp->>APIServer: POST /trading/execute
    APIServer->>DataLayer: Get Market Data
    DataLayer-->>APIServer: Return Market Data
    APIServer->>AnalysisLayer: Get Trading Signals
    AnalysisLayer-->>APIServer: Return Signals
    APIServer->>TradingSystem: Execute Trade
    TradingSystem-->>APIServer: Trade Result
    APIServer-->>ClientApp: JSON Response
```

Sources: [src/zvt/zvt_server.py]()

## API Components to Code Mapping

```mermaid
graph TD
    subgraph "REST API"
        DataRouter["Data Router (zvt.rest.data)"]
        FactorRouter["Factor Router (zvt.rest.factor)"]
        TradingRouter["Trading Router (zvt.rest.trading)"]
        WorkRouter["Work Router (zvt.rest.work)"]
    end

    subgraph "Core Code Entities"
        EntitySchemas["Entity Schemas (zvt.domain.*)"]
        FactorClasses["Factor Classes (zvt.factors.*)"]
        TraderClasses["Trader Classes (zvt.trader.*)"] 
        TaskClasses["Task Classes (zvt.contract.zvt_info)"]
    end

    DataRouter --> EntitySchemas
    FactorRouter --> FactorClasses
    TradingRouter --> TraderClasses
    WorkRouter --> TaskClasses

    EntitySchemas --> Stock["Stock (zvt.domain.meta.stock_meta)"]
    EntitySchemas --> Kdata["Kdata (Stock1dHfqKdata)"]
    EntitySchemas --> FinanceFactor["FinanceFactor"]
    
    FactorClasses --> TechnicalFactor["TechnicalFactor"]
    FactorClasses --> BullFactor["BullFactor"]
    
    TraderClasses --> StockTrader["StockTrader"]
    TraderClasses --> FollowIITrader["FollowIITrader"]
    
    TaskClasses --> RecorderState["RecorderState"]
    TaskClasses --> TaggerState["TaggerState"]
    TaskClasses --> FactorState["FactorState"]
```

Sources: [src/zvt/zvt_server.py:11-15](), [src/zvt/contract/zvt_info.py:19-41]()

## API Endpoints

The ZVT REST API provides access to various components of the system through organized endpoint categories:

### Data Endpoints

The data endpoints provide access to the ZVT database:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/data/entities/{entity_type}` | Retrieve entities of a specific type (stock, etf, index) |
| `/data/kdata/{entity_id}` | Get price data for a specific entity |
| `/data/fundamentals/{entity_id}` | Get fundamental data for an entity |
| `/data/tags/{entity_id}` | Get tags for a specific entity |
| `/data/stock_pools` | Get stock pools and their constituents |

Sources: [src/zvt/zvt_server.py:35](), [README.md:79]()

### Factor Endpoints

The factor endpoints allow calculation and retrieval of trading factors:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/factor/calculate` | Calculate a factor based on provided parameters |
| `/factor/query/{factor_type}` | Query calculated factors of a specific type |
| `/factor/technical/{entity_id}` | Calculate technical factors for an entity |
| `/factor/fundamentals/{entity_id}` | Calculate fundamental factors for an entity |

Sources: [src/zvt/zvt_server.py:36](), [src/zvt/factors/top_stocks.py]()

### Trading Endpoints

The trading endpoints enable interaction with the trading system:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/trading/plans` | Manage trading plans |
| `/trading/execute` | Execute a trade |
| `/trading/performance` | Monitor trading performance |
| `/trading/backtests` | Run and manage backtests |

Sources: [src/zvt/zvt_server.py:38](), [README.md:96]()

### Work Endpoints

The work endpoints manage background tasks and workflows:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/work/schedule` | Schedule a task |
| `/work/status` | Check status of a task |
| `/work/data_updates` | Schedule and manage data updates |
| `/work/reports` | Generate and manage reports |

Sources: [src/zvt/zvt_server.py:37]()

### Misc Endpoints

The misc endpoints provide utility functions:

| Endpoint Pattern | Description |
|-----------------|-------------|
| `/misc/health` | Check the health of the API |
| `/misc/version` | Get the version of the ZVT system |
| `/misc/stats` | Get statistics about the system |

Sources: [src/zvt/zvt_server.py:39]()

## Example Usage

### Querying Stock Data

```python
import requests

# Get all stock entities
response = requests.get("http://127.0.0.1:8090/data/entities/stock")
stocks = response.json()

# Print the first 5 stocks
for stock in stocks["items"][:5]:
    print(f"Code: {stock['code']}, Name: {stock['name']}")

# Get daily price data for a specific stock
entity_id = "stock_sz_000001"
response = requests.get(
    f"http://127.0.0.1:8090/data/kdata/{entity_id}",
    params={"level": "1d", "adjust_type": "hfq"}
)
kdata = response.json()

# Print the most recent price data
for bar in kdata["items"][-5:]:
    print(f"Date: {bar['timestamp']}, Close: {bar['close']}")
```

### Calculating a Factor

```python
import requests

# Calculate a technical factor for a stock
entity_id = "stock_sz_000001"
params = {
    "factor_type": "macd",
    "start_timestamp": "2021-01-01",
    "end_timestamp": "2021-12-31",
    "level": "1d",
    "adjust_type": "hfq"
}
response = requests.post(
    f"http://127.0.0.1:8090/factor/calculate/{entity_id}",
    json=params
)
factor_data = response.json()

# Print the factor data
for item in factor_data["items"][-5:]:
    print(f"Date: {item['timestamp']}, MACD: {item['macd']}")
```

## Integrating with the Frontend

The ZVT system includes a frontend UI that interacts with the REST API:

1. Clone the frontend repository:
   ```shell
   git clone https://github.com/zvtvz/zvt_ui.git
   ```

2. Configure the server address in the `.env` file:
   ```
   NEXT_PUBLIC_SERVER = {your_server_ip}
   ```

3. Start the frontend service following the instructions in its README.

4. Access the trading interface at `http://127.0.0.1:3000/trade`

Sources: [README.md:86-96]()

## Technical Implementation Details

The REST API server is implemented using FastAPI with the following key features:

- ORJSON for high-performance JSON serialization
- CORS middleware enabled for all origins
- FastAPI-pagination for handling paginated responses
- Uvicorn as the ASGI server with hot reload enabled during development

The server is designed to be run as a standalone service, accessible via HTTP on port 8090. It's registered as a console script entry point in the package's setup.py, making it easily executable with the `zvt_server` command after installation.

Sources: [setup.py:72-76](), [src/zvt/zvt_server.py:10-46]()

## Conclusion

The REST API provides a flexible interface to the ZVT system, making it suitable for handling real-time market data and user interaction. Combined with the dynamic tag system provided by ZVT, it offers a trading approach that blends AI-driven analysis with human intervention.

For detailed documentation on specific endpoints, parameters, and responses, refer to the interactive API documentation at `http://127.0.0.1:8090/docs`.

Sources: [README.md:52-53](), [src/zvt/zvt_server.py]()

---

# Page: Server Setup

# Server Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



This page provides a comprehensive guide for setting up and running the ZVT API server. The REST API server is an essential component of the ZVT system, providing programmatic access to data, factors, trading, and other functionality through HTTP endpoints.

## Overview

The ZVT server is built using FastAPI and provides a RESTful interface to the underlying ZVT functionality. Unlike the Dash & Plotly UI (which you can learn about in the [User Interfaces](#8.2) section), the REST API server is specifically designed for handling real-time market data and user interaction, making it more flexible and scalable for production environments.

```mermaid
flowchart TD
    subgraph "ZVT Server Architecture"
        app["FastAPI Application"]
        
        subgraph "API Routers"
            data["data_router"]
            factor["factor_router"]
            work["work_router"]
            trading["trading_router"] 
            misc["misc_router"]
        end
        
        subgraph "Middleware"
            cors["CORS Middleware"]
            pagination["Pagination"]
        end
        
        app --> cors
        app --> pagination
        app --> data
        app --> factor
        app --> work
        app --> trading
        app --> misc
        
        data --> Database[("SQLite Database")]
        factor --> Database
        work --> Database
        trading --> Database
        misc --> Database
    end
    
    Client["Client Applications"] --> app
    Frontend["ZVT UI Frontend"] --> app
```

Sources: [src/zvt/zvt_server.py:1-51](), [README.md:51-96]()

## Prerequisites

Before setting up the ZVT server, ensure you have the following prerequisites:

1. Python 3.9 or higher (supports up to Python 3.12)
2. ZVT package installed
3. SQLite database (included with ZVT)

## Installation

### Install ZVT

If you haven't already installed ZVT, you can do so using pip:

```bash
python3 -m pip install -U zvt
```

### Install Additional Dependencies

The server requires uvicorn to run:

```bash
pip install uvicorn
```

Sources: [README.md:65-67](), [setup.py:43-62]()

## Initialization

Before running the server for the first time, you need to initialize the tag system and prepare the data. This involves running several scripts:

```mermaid
flowchart TD
    subgraph "Initialization Process"
        init["init_tag_system.py"]
        stock_pool["stock_pool_runner.py"]
        qmt_data["qmt_data_runner.py"]
        qmt_tick["qmt_tick_runner.py"]
    end
    
    init --> |"Initialize tags<br>and industry info"| A["Industry and Tag Database"]
    stock_pool --> |"Build stock pools<br>and record market data"| B["Stock Pool Database"]
    qmt_data --> |"Fetch QMT<br>market data"| C["Market Data"]
    qmt_tick --> |"Schedule tick<br>data recording"| D["Tick Data"]
    
    A --> server["ZVT Server"]
    B --> server
    C --> server
    D --> server
```

### 1. Initialize Tag System

Run the following script to set up the tag system:

```bash
python -m zvt.tasks.init_tag_system
```

This script initializes:
- Industry information
- Main and sub tag information
- Stock pool information
- Default stock quote settings
- Records basic stock and block data

Sources: [src/zvt/tasks/init_tag_system.py:1-30](), [README.md:55-63]()

### 2. Build Stock Pools

Run the stock pool builder:

```bash
python -m zvt.tasks.stock_pool_runner
```

This script:
- Records stock data including indices, blocks, and individual stocks
- Computes top-performing stocks
- Builds system stock pools with statistics

Sources: [src/zvt/tasks/stock_pool_runner.py:1-133](), [README.md:55-63]()

### 3. Initialize QMT Data (Optional)

If you have access to QMT data source:

```bash
python -m zvt.tasks.qmt_data_runner
python -m zvt.tasks.qmt_tick_runner
```

These scripts set up scheduled tasks to record market data from QMT.

Sources: [src/zvt/tasks/qmt_tick_runner.py:1-14](), [README.md:55-63]()

## Running the Server

Once initialization is complete, you can run the server using one of the following methods:

### Method 1: Using the Command Line Tool

After installing ZVT, you can start the server using the provided command-line tool:

```bash
zvt_server
```

This command runs the FastAPI application using uvicorn, binding to all network interfaces (0.0.0.0) on port 8090.

Sources: [README.md:72-73](), [src/zvt/zvt_server.py:44-47](), [setup.py:71-77]()

### Method 2: Running from Source Code

Alternatively, you can run the server directly from the source code:

```bash
python -m zvt.zvt_server
```

Sources: [README.md:74-76]()

## Server Configuration

The ZVT server uses the following default configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Host | 0.0.0.0 | Binds to all network interfaces |
| Port | 8090 | Default HTTP port |
| Reload | True | Enables auto-reload for development |
| Log Config | from zvt_env["resource_path"] | Uses ZVT's logging configuration |

These settings are defined in the `main()` function in [src/zvt/zvt_server.py]().

Sources: [src/zvt/zvt_server.py:44-47]()

## API Documentation

Once the server is running, you can access the automatically generated API documentation at:

```
http://127.0.0.1:8090/docs
```

This interactive documentation allows you to:
- Browse all available endpoints
- Test API calls directly from the browser
- View request and response schemas

Sources: [README.md:79-80]()

## REST API Architecture

The ZVT server is organized into several router modules, each handling different aspects of the system:

```mermaid
flowchart LR
    client["Client"]
    
    subgraph "ZVT REST API"
        app["FastAPI App<br>zvt_server.py"]
        
        subgraph "Routers"
            data["data_router<br>Data Access"]
            factor["factor_router<br>Factor Calculations"]
            work["work_router<br>Background Tasks"]
            trading["trading_router<br>Trading Operations"]
            misc["misc_router<br>Miscellaneous"]
        end
        
        app --> data
        app --> factor 
        app --> work
        app --> trading
        app --> misc
    end
    
    client --> app
    
    data --> db[("Database<br>SQLite")]
    factor --> db
    trading --> db
    work --> db
    misc --> db
```

### API Endpoints Overview

The ZVT REST API organizes functionality into these main areas:

1. **Data Router**: Endpoints for querying financial data
2. **Factor Router**: Endpoints for factor calculations and analysis
3. **Work Router**: Endpoints for managing background tasks
4. **Trading Router**: Endpoints for trading operations
5. **Misc Router**: Miscellaneous utility endpoints

Sources: [src/zvt/zvt_server.py:11-16](), [src/zvt/zvt_server.py:35-39]()

## Frontend Integration

ZVT provides a separate frontend UI that can be connected to the REST API server.

### Setting Up the Frontend

1. Clone the frontend repository:
   ```bash
   git clone https://github.com/zvtvz/zvt_ui
   ```

2. Configure the frontend to point to your ZVT server by modifying the `.env` file:
   ```
   NEXT_PUBLIC_SERVER = {your server IP}
   ```
   Replace `{your server IP}` with the IP address or hostname where the ZVT server is running.

3. Follow the frontend repository's README to start the frontend service.

4. Access the UI at:
   ```
   http://127.0.0.1:3000/trade
   ```

Sources: [README.md:81-96]()

## Troubleshooting

### Common Issues

1. **Port Conflicts**: If port 8090 is already in use, you'll need to modify the port in the server code or terminate the conflicting application.

2. **Database Access**: Ensure the SQLite database files have appropriate read/write permissions.

3. **Missing Initialization**: If you encounter errors about missing data or tags, ensure you've run all the initialization scripts mentioned in the Initialization section.

### Logging

The server uses a logging configuration defined in `log_conf.yaml` located in the ZVT resource path. Logs can help diagnose issues when running the server.

Sources: [src/zvt/zvt_server.py:45]()

## Security Considerations

The default configuration allows CORS from all origins (`origins = ["*"]`), which is suitable for development but may need to be restricted in production environments.

Sources: [src/zvt/zvt_server.py:19-27]()

## Next Steps

After setting up the server, you might want to:
- Learn about the available [API Endpoints](#7.2)
- Explore how to use the [Command Line Interface](#8.1)
- Understand the [Data System](#2) that powers ZVT

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [src/zvt/broker/qmt/qmt_quote.py](src/zvt/broker/qmt/qmt_quote.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/rest/work.py](src/zvt/rest/work.py)
- [src/zvt/tag/tag_models.py](src/zvt/tag/tag_models.py)
- [src/zvt/tag/tag_service.py](src/zvt/tag/tag_service.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/trading/trading_service.py](src/zvt/trading/trading_service.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



This document outlines the REST API endpoints available in ZVT (Zhou Variable Trading), providing access to the system's functionality through HTTP requests. The API server allows you to interact with the data, trading, tagging, and analysis features of ZVT programmatically.

For information about setting up the server, see [Server Setup](#7.1).

## Overview

ZVT provides a REST API server that exposes various endpoints for interacting with the system. The server is built using FastAPI and includes several routers for different categories of functionality.

```mermaid
flowchart TD
    subgraph "API Server"
        zvt_server["zvt_server.py"]
        data_router["data_router"]
        factor_router["factor_router"]
        work_router["work_router"]
        trading_router["trading_router"]
        misc_router["misc_router"]
    end

    subgraph "Client Applications"
        web_ui["Web UI"]
        cli["Command Line Tools"]
        custom_apps["Custom Applications"]
    end

    zvt_server --> data_router
    zvt_server --> factor_router
    zvt_server --> work_router
    zvt_server --> trading_router
    zvt_server --> misc_router

    data_router <--> web_ui
    factor_router <--> web_ui
    work_router <--> web_ui
    trading_router <--> web_ui
    misc_router <--> web_ui

    data_router <--> cli
    factor_router <--> cli
    work_router <--> cli
    trading_router <--> cli
    misc_router <--> cli

    data_router <--> custom_apps
    factor_router <--> custom_apps
    work_router <--> custom_apps
    trading_router <--> custom_apps
    misc_router <--> custom_apps
```

Sources: [src/zvt/zvt_server.py:35-39]()

## Server Information

- Base URL: `http://127.0.0.1:8090`
- API Documentation: `http://127.0.0.1:8090/docs`
- Default Response Format: JSON (using ORJSONResponse)
- CORS: Enabled for all origins

Sources: [src/zvt/zvt_server.py:17-27](), [README.md:77-79]()

## API Categories

### Work API Endpoints (/api/work)

The Work API provides endpoints for managing stock pools, tags, and related information.

```mermaid
flowchart TD
    subgraph "Work API"
        direction LR
        work_router["work_router (/api/work)"]
        
        subgraph "Stock Pool Management"
            create_stock_pool_info["POST /create_stock_pool_info"]
            get_stock_pool_info["GET /get_stock_pool_info"]
            create_stock_pools["POST /create_stock_pools"]
            del_stock_pool["DELETE /del_stock_pool"]
            get_stock_pools["GET /get_stock_pools"]
        end
        
        subgraph "Tag Management"
            get_main_tag_info["GET /get_main_tag_info"]
            get_sub_tag_info["GET /get_sub_tag_info"]
            get_hidden_tag_info["GET /get_hidden_tag_info"]
            create_main_tag_info["POST /create_main_tag_info"]
            create_sub_tag_info["POST /create_sub_tag_info"]
            create_hidden_tag_info["POST /create_hidden_tag_info"]
            get_main_tag_sub_tag_relation["GET /get_main_tag_sub_tag_relation"]
            get_main_tag_industry_relation["GET /get_main_tag_industry_relation"]
        end
        
        subgraph "Stock Tags"
            query_stock_tags["POST /query_stock_tags"]
            query_simple_stock_tags["POST /query_simple_stock_tags"]
            get_stock_tag_options["GET /get_stock_tag_options"]
            set_stock_tags["POST /set_stock_tags"]
            build_stock_tags["POST /build_stock_tags"]
            batch_set_stock_tags["POST /batch_set_stock_tags"]
        end
        
        subgraph "Tag Statistics"
            query_stock_tag_stats["POST /query_stock_tag_stats"]
            activate_sub_tags["POST /activate_sub_tags"]
        end
        
        subgraph "Industry & Relations"
            get_industry_info["GET /get_industry_info"]
            build_main_tag_industry_relation["POST /build_main_tag_industry_relation"]
            build_main_tag_sub_tag_relation["POST /build_main_tag_sub_tag_relation"]
            change_main_tag["POST /change_main_tag"]
            del_hidden_tag["DELETE /del_hidden_tag"]
        end
        
        work_router --> create_stock_pool_info
        work_router --> get_stock_pool_info
        work_router --> create_stock_pools
        work_router --> del_stock_pool
        work_router --> get_stock_pools
        
        work_router --> get_main_tag_info
        work_router --> get_sub_tag_info
        work_router --> get_hidden_tag_info
        work_router --> create_main_tag_info
        work_router --> create_sub_tag_info
        work_router --> create_hidden_tag_info
        work_router --> get_main_tag_sub_tag_relation
        work_router --> get_main_tag_industry_relation
        
        work_router --> query_stock_tags
        work_router --> query_simple_stock_tags
        work_router --> get_stock_tag_options
        work_router --> set_stock_tags
        work_router --> build_stock_tags
        work_router --> batch_set_stock_tags
        
        work_router --> query_stock_tag_stats
        work_router --> activate_sub_tags
        
        work_router --> get_industry_info
        work_router --> build_main_tag_industry_relation
        work_router --> build_main_tag_sub_tag_relation
        work_router --> change_main_tag
        work_router --> del_hidden_tag
    end
```

Sources: [src/zvt/rest/work.py:44-48](), [src/zvt/rest/work.py:51-274]()

#### Stock Pool Endpoints

| Endpoint | Method | Description | Request Payload | Response |
|----------|--------|-------------|----------------|----------|
| `/api/work/create_stock_pool_info` | POST | Creates a new stock pool info | `CreateStockPoolInfoModel` | `StockPoolInfoModel` |
| `/api/work/get_stock_pool_info` | GET | Retrieves all stock pool info | - | List of `StockPoolInfoModel` |
| `/api/work/create_stock_pools` | POST | Creates a new stock pool | `CreateStockPoolsModel` | `StockPoolsModel` |
| `/api/work/del_stock_pool` | DELETE | Deletes a stock pool | `stock_pool_name` (query) | `"success"` or `"not found"` |
| `/api/work/get_stock_pools` | GET | Gets a stock pool by name | `stock_pool_name` (query) | `StockPoolsModel` or `null` |

Sources: [src/zvt/rest/work.py:51-86](), [src/zvt/tag/tag_service.py:505-574]()

#### Tag Management Endpoints

| Endpoint | Method | Description | Request Payload | Response |
|----------|--------|-------------|----------------|----------|
| `/api/work/get_main_tag_info` | GET | Gets all main tag info | - | List of `TagInfoModel` |
| `/api/work/get_sub_tag_info` | GET | Gets all sub tag info | - | List of `TagInfoModel` |
| `/api/work/get_hidden_tag_info` | GET | Gets all hidden tag info | - | List of `TagInfoModel` |
| `/api/work/create_main_tag_info` | POST | Creates a main tag | `CreateTagInfoModel` | `TagInfoModel` |
| `/api/work/create_sub_tag_info` | POST | Creates a sub tag | `CreateTagInfoModel` | `TagInfoModel` |
| `/api/work/create_hidden_tag_info` | POST | Creates a hidden tag | `CreateTagInfoModel` | `TagInfoModel` |
| `/api/work/get_main_tag_sub_tag_relation` | GET | Gets sub tags for a main tag | `main_tag` (query) | `MainTagSubTagRelation` |
| `/api/work/get_main_tag_industry_relation` | GET | Gets industries for a main tag | `main_tag` (query) | `MainTagIndustryRelation` |

Sources: [src/zvt/rest/work.py:88-126](), [src/zvt/tag/tag_service.py:457-502]()

#### Stock Tags Endpoints

| Endpoint | Method | Description | Request Payload | Response |
|----------|--------|-------------|----------------|----------|
| `/api/work/query_stock_tags` | POST | Queries tags for stocks | `QueryStockTagsModel` | List of `StockTagsModel` |
| `/api/work/query_simple_stock_tags` | POST | Queries simplified tags | `QuerySimpleStockTagsModel` | List of `SimpleStockTagsModel` |
| `/api/work/get_stock_tag_options` | GET | Gets tag options for a stock | `entity_id` (query) | `StockTagOptions` |
| `/api/work/set_stock_tags` | POST | Sets tags for a stock | `SetStockTagsModel` | `StockTagsModel` |
| `/api/work/build_stock_tags` | POST | Builds tags for multiple stocks | List of `SetStockTagsModel` | List of `StockTagsModel` |
| `/api/work/batch_set_stock_tags` | POST | Sets same tag for multiple stocks | `BatchSetStockTagsModel` | List of `StockTagsModel` |

Sources: [src/zvt/rest/work.py:153-226](), [src/zvt/tag/tag_service.py:62-224](), [src/zvt/tag/tag_service.py:272-336]()

#### Tag Statistics Endpoints

| Endpoint | Method | Description | Request Payload | Response |
|----------|--------|-------------|----------------|----------|
| `/api/work/query_stock_tag_stats` | POST | Queries tag statistics | `QueryStockTagStatsModel` | List of `StockTagStatsModel` |
| `/api/work/activate_sub_tags` | POST | Activates sub tags | `ActivateSubTagsModel` | `ActivateSubTagsResultModel` |

Sources: [src/zvt/rest/work.py:229-244](), [src/zvt/tag/tag_service.py:576-648](), [src/zvt/tag/tag_service.py:723-778]()

#### Industry & Relations Endpoints

| Endpoint | Method | Description | Request Payload | Response |
|----------|--------|-------------|----------------|----------|
| `/api/work/get_industry_info` | GET | Gets industry information | - | List of `IndustryInfoModel` |
| `/api/work/build_main_tag_industry_relation` | POST | Links main tag to industries | `MainTagIndustryRelation` | `"success"` |
| `/api/work/build_main_tag_sub_tag_relation` | POST | Links main tag to sub tags | `MainTagSubTagRelation` | `"success"` |
| `/api/work/change_main_tag` | POST | Changes main tag | `ChangeMainTagModel` | List of `StockTagsModel` |
| `/api/work/del_hidden_tag` | DELETE | Deletes a hidden tag | `tag` (query) | List of `StockTagsModel` |

Sources: [src/zvt/rest/work.py:113-126](), [src/zvt/rest/work.py:252-274]()

### Trading API Endpoints (/api/trading)

The Trading API provides endpoints for managing trading plans and market data.

```mermaid
flowchart TD
    subgraph "Trading API"
        direction LR
        trading_router["trading_router (/api/trading)"]
        
        subgraph "Market Data"
            query_kdata["POST /query_kdata"]
            query_ts["POST /query_ts"]
            query_quote_stats["GET /query_quote_stats"]
            query_tag_quotes["POST /query_tag_quotes"]
            query_stock_quotes["POST /query_stock_quotes"]
        end
        
        subgraph "Trading Plans"
            build_trading_plan["POST /build_trading_plan"]
            query_trading_plan["POST /query_trading_plan"]
            get_current_trading_plan["GET /get_current_trading_plan"]
            get_future_trading_plan["GET /get_future_trading_plan"]
        end
        
        subgraph "Trading Execution"
            buy_stocks["POST /buy_stocks"]
            sell_stocks["POST /sell_stocks"]
        end
        
        trading_router --> query_kdata
        trading_router --> query_ts
        trading_router --> query_quote_stats
        trading_router --> query_tag_quotes
        trading_router --> query_stock_quotes
        
        trading_router --> build_trading_plan
        trading_router --> query_trading_plan
        trading_router --> get_current_trading_plan
        trading_router --> get_future_trading_plan
        
        trading_router --> buy_stocks
        trading_router --> sell_stocks
    end
```

Sources: [src/zvt/trading/trading_service.py:37-408]()

#### Market Data Endpoints

| Endpoint | Method | Description | Request Payload | Response |
|----------|--------|-------------|----------------|----------|
| `/api/trading/query_kdata` | POST | Queries K-line data | `KdataRequestModel` | List of K-line data |
| `/api/trading/query_ts` | POST | Queries time series data | `TSRequestModel` | List of time series data |
| `/api/trading/query_quote_stats` | GET | Gets quote statistics | - | Quote statistics |
| `/api/trading/query_tag_quotes` | POST | Queries quotes by tag | `QueryTagQuoteModel` | Tag quote statistics |
| `/api/trading/query_stock_quotes` | POST | Queries stock quotes | `QueryStockQuoteModel` | Stock quote data |

Sources: [src/zvt/trading/trading_service.py:37-84](), [src/zvt/trading/trading_service.py:174-398]()

#### Trading Plan Endpoints

| Endpoint | Method | Description | Request Payload | Response |
|----------|--------|-------------|----------------|----------|
| `/api/trading/build_trading_plan` | POST | Creates a trading plan | `BuildTradingPlanModel` | `TradingPlan` |
| `/api/trading/query_trading_plan` | POST | Queries trading plans | `QueryTradingPlanModel` | Paginated list of `TradingPlan` |
| `/api/trading/get_current_trading_plan` | GET | Gets current trading plans | - | List of current `TradingPlan` |
| `/api/trading/get_future_trading_plan` | GET | Gets future trading plans | - | List of future `TradingPlan` |

Sources: [src/zvt/trading/trading_service.py:86-158]()

#### Trading Execution Endpoints

| Endpoint | Method | Description | Request Payload | Response |
|----------|--------|-------------|----------------|----------|
| `/api/trading/buy_stocks` | POST | Executes buy orders | Buy order details | Trade execution result |
| `/api/trading/sell_stocks` | POST | Executes sell orders | Sell order details | Trade execution result |

Sources: [src/zvt/trading/trading_service.py:402-407]()

### Data API Endpoints (/api/data)

The Data API provides endpoints for querying and manipulating financial data.

```mermaid
flowchart TD
    subgraph "Data API"
        direction LR
        data_router["data_router (/api/data)"]
        
        subgraph "Entity Data"
            query_entities["POST /query_entities"]
            get_entity_meta["GET /get_entity_meta"]
        end
        
        subgraph "Financial Data"
            query_finance_data["POST /query_finance_data"]
            query_balance_sheet["POST /query_balance_sheet"]
            query_income_statement["POST /query_income_statement"]
            query_cash_flow_statement["POST /query_cash_flow_statement"]
        end
        
        subgraph "Market Data"
            query_kdata["POST /query_kdata"]
            get_real_time_quotes["GET /get_real_time_quotes"]
        end
        
        data_router --> query_entities
        data_router --> get_entity_meta
        
        data_router --> query_finance_data
        data_router --> query_balance_sheet
        data_router --> query_income_statement
        data_router --> query_cash_flow_statement
        
        data_router --> query_kdata
        data_router --> get_real_time_quotes
    end
```

Note: While specific details of the Data API endpoints are not fully available in the provided code snippets, this diagram represents the likely structure based on the system architecture and other endpoints.

### Factor API Endpoints (/api/factor)

The Factor API provides endpoints for factor analysis and computation.

```mermaid
flowchart TD
    subgraph "Factor API"
        direction LR
        factor_router["factor_router (/api/factor)"]
        
        subgraph "Factor Computation"
            compute_factors["POST /compute_factors"]
            get_factor_data["POST /get_factor_data"]
        end
        
        subgraph "Stock Selection"
            get_top_stocks["POST /get_top_stocks"]
            compute_top_stocks["POST /compute_top_stocks"]
            get_vol_up_stocks["POST /get_vol_up_stocks"]
        end
        
        factor_router --> compute_factors
        factor_router --> get_factor_data
        
        factor_router --> get_top_stocks
        factor_router --> compute_top_stocks
        factor_router --> get_vol_up_stocks
    end
```

Sources: [src/zvt/factors/top_stocks.py:55-263]()

Note: While specific details of the Factor API endpoints are not fully available in the provided code snippets, this diagram represents the likely structure based on the system architecture and the top_stocks.py file.

### Misc API Endpoints (/api/misc)

The Misc API provides miscellaneous endpoints for utility functions.

```mermaid
flowchart TD
    subgraph "Misc API"
        direction LR
        misc_router["misc_router (/api/misc)"]
        
        subgraph "System Information"
            get_system_info["GET /get_system_info"]
            get_data_providers["GET /get_data_providers"]
        end
        
        subgraph "Utilities"
            get_trading_dates["POST /get_trading_dates"]
            is_trading_day["GET /is_trading_day"]
        end
        
        misc_router --> get_system_info
        misc_router --> get_data_providers
        
        misc_router --> get_trading_dates
        misc_router --> is_trading_day
    end
```

Note: While specific details of the Misc API endpoints are not fully available in the provided code snippets, this diagram represents the likely structure based on the system architecture.

## Models

### Tag Models

The following models are used for request and response payloads in the tag-related endpoints:

| Model | Description | Key Fields |
|-------|-------------|------------|
| `TagInfoModel` | Base model for tag information | `tag`, `tag_reason`, `main_tag` |
| `CreateTagInfoModel` | Model for creating a tag | `tag`, `tag_reason` |
| `StockTagsModel` | Full stock tags model | `main_tag`, `main_tags`, `sub_tag`, `sub_tags`, `active_hidden_tags`, `hidden_tags`, `set_by_user` |
| `SimpleStockTagsModel` | Simplified stock tags model | `entity_id`, `name`, `main_tag`, `sub_tag`, `active_hidden_tags` |
| `SetStockTagsModel` | Model for setting stock tags | `entity_id`, `main_tag`, `main_tag_reason`, `sub_tag`, `sub_tag_reason`, `active_hidden_tags` |
| `BatchSetStockTagsModel` | Model for batch setting tags | `entity_ids`, `tag`, `tag_reason`, `tag_type` |
| `StockPoolModel` | Model for stock pools | `stock_pool_name`, `entity_ids` |
| `StockPoolInfoModel` | Model for stock pool info | `stock_pool_type`, `stock_pool_name` |
| `CreateStockPoolsModel` | Model for creating stock pools | `stock_pool_name`, `entity_ids`, `insert_mode` |
| `QueryStockTagStatsModel` | Model for querying tag stats | `stock_pool_name`, `entity_ids`, `query_type` |

Sources: [src/zvt/tag/tag_models.py:12-261]()

### Trading Models

The following models are used for request and response payloads in the trading-related endpoints:

| Model | Description | Key Fields |
|-------|-------------|------------|
| `BuildTradingPlanModel` | Model for creating a trading plan | `stock_id`, `trading_date`, `trading_signal_type`, `expected_open_pct`, `buy_price`, `sell_price`, `trading_reason` |
| `QueryTradingPlanModel` | Model for querying trading plans | `time_range` |
| `QueryTagQuoteModel` | Model for querying tag quotes | `stock_pool_name`, `main_tags` |
| `QueryStockQuoteModel` | Model for querying stock quotes | `stock_pool_name`, `entity_ids`, `main_tag`, `order_by_field`, `order_by_type`, `limit` |
| `KdataRequestModel` | Model for K-line data requests | `entity_ids`, `data_provider`, `start_timestamp`, `end_timestamp`, `adjust_type` |
| `TSRequestModel` | Model for time series requests | `entity_ids`, `data_provider`, `days_count` |

Sources: [src/zvt/trading/trading_service.py:14-22]()

## Integration with QMT

ZVT includes integration with QMT (Quantitative Modeling Tools) for real-time market data. The `qmt_quote.py` module provides functions for:

- Getting the list of QMT stocks
- Converting between ZVT entity IDs and QMT codes
- Getting K-line data from QMT
- Converting tick data to quotes
- Recording tick data

```mermaid
flowchart TD
    subgraph "QMT Integration"
        direction LR
        record_tick["record_tick()"]
        tick_to_quote["tick_to_quote()"]
        get_qmt_stocks["get_qmt_stocks()"]
        get_entity_list["get_entity_list()"]
        get_kdata["get_kdata()"]
        
        record_tick --> get_qmt_stocks
        record_tick --> tick_to_quote
        get_entity_list --> get_qmt_stocks
        tick_to_quote --> get_entity_list
    end
    
    subgraph "Data Flow"
        direction LR
        QMT --> record_tick
        record_tick --> StockQuote[("StockQuote DB")]
        record_tick --> Stock1dKdata[("Stock1dKdata DB")]
        record_tick --> Stock1mQuote[("Stock1mQuote DB")]
        record_tick --> StockQuoteLog[("StockQuoteLog DB")]
    end
```

Sources: [src/zvt/broker/qmt/qmt_quote.py:32-348](), [src/zvt/tasks/qmt_tick_runner.py:1-14]()

## Automated Tasks

ZVT includes several automated tasks that interact with the API endpoints:

1. `stock_pool_runner.py`: Records stock data and builds stock pools
2. `qmt_tick_runner.py`: Records tick data from QMT
3. `init_tag_system.py`: Initializes the tag system
4. `today_shoot_runner.py`: Calculates and tracks stocks with significant movement

These tasks use the API endpoints to perform their operations and can be scheduled to run at specific times.

Sources: [src/zvt/tasks/stock_pool_runner.py:34-132](), [src/zvt/tasks/qmt_tick_runner.py:1-14](), [src/zvt/tasks/init_tag_system.py:1-30](), [src/zvt/tasks/today_shoot_runner.py:18-62]()

## Server Configuration

The API server is configured with the following settings:

- Host: 0.0.0.0 (all interfaces)
- Port: 8090
- CORS: Enabled for all origins
- Default response format: ORJSONResponse
- Hot reload: Enabled

Example of running the server:

```bash
zvt_server
```

or

```bash
python -m uvicorn zvt_server:app --host 0.0.0.0 --port 8090 --reload
```

Sources: [src/zvt/zvt_server.py:42-46](), [README.md:77-79]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



This page documents the various user interfaces provided by the ZVT (Zhou Variable Trading) framework for interacting with the system, visualizing data, and managing trading strategies. ZVT offers multiple interfaces to accommodate different workflows, from research and development to production trading systems.

For information about the data systems these interfaces interact with, see [Data System](#2).

## Interface Types Overview

ZVT provides several distinct user interface types:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        DashPlotly["Dash & Plotly UI"]
        RestAPI["REST API Server"]
        StandaloneUI["Standalone UI"]
        VisAPI["Programmatic Visualization API"]
        Reports["Reporting Interfaces"]
    end

    subgraph "Core ZVT Systems"
        DataSystem["Data System"]
        Analysis["Analysis System"]
        Trading["Trading System"]
        TagSystem["Tag System"]
    end

    CLI --> DashPlotly
    CLI --> RestAPI
    CLI --> DataSystem
    
    DashPlotly --> Analysis
    DashPlotly --> Trading
    
    RestAPI --> DataSystem
    RestAPI --> Analysis
    RestAPI --> Trading
    RestAPI --> TagSystem
    
    StandaloneUI --> RestAPI
    
    VisAPI --> DataSystem
    VisAPI --> Analysis
    
    Reports --> Analysis
    Reports --> Trading
```

Sources: [setup.py](), [README.md](), [src/zvt/zvt_server.py]()

## Command Line Interface

ZVT provides several command-line tools defined in [setup.py:71-75]():

| Command | Description |
|---------|-------------|
| `zvt` | Main CLI tool that launches the Dash & Plotly UI |
| `zvt_server` | Starts the REST API server |
| `zvt_export` | Utility for exporting data |

### Usage Examples

```bash
# Start the Dash & Plotly UI
zvt

# Start the REST API server
zvt_server
```

Sources: [setup.py:71-75]()

## Dash & Plotly UI

The Dash & Plotly UI is a web-based interface primarily designed for backtesting and research. According to the README, it's "good for backtest and research, but it is not applicable for real-time market data and user interaction."

### Dash & Plotly Architecture

```mermaid
graph TD
    subgraph "Client Interface"
        Browser["Web Browser\nhttp://127.0.0.1:8050/"]
    end

    subgraph "Server Components"
        DashServer["Dash Server"]
        Plotly["Plotly Visualization"]
        FactorTab["Factor Tab"]
        TraderTab["Trader Tab"]
    end

    subgraph "ZVT Core"
        Factors["Factor System"]
        Traders["Trading System"]
        Backtesting["Backtesting Engine"]
        Data["Data System"]
    end

    Browser --> DashServer
    DashServer --> Plotly
    Plotly --> FactorTab
    Plotly --> TraderTab
    
    FactorTab --> Factors
    TraderTab --> Traders
    
    Factors --> Data
    Traders --> Backtesting
    Backtesting --> Data
```

### Accessing the UI

After installation, run the `zvt` command and open http://127.0.0.1:8050/ in a web browser.

### Key Features

- Factor visualization (technical indicators, signals)
- Trading strategy performance visualization
- Backtesting results analysis
- Interactive charts for data exploration

Sources: [README.md:30-50](), [setup.py:52-55]()

## REST API and Standalone UI

The REST API provides a more flexible interface designed to handle real-time market data and user interaction, making it suitable for production trading systems.

### REST API Architecture

```mermaid
graph TD
    subgraph "REST API Server"
        FastAPI["FastAPI Application"]
        subgraph "Endpoint Routers"
            DataRouter["data_router"]
            FactorRouter["factor_router"]
            TradingRouter["trading_router"]
            WorkRouter["work_router"]
            MiscRouter["misc_router"]
        end
        CORS["CORS Middleware"]
        Documentation["API Docs\n/docs endpoint"]
    end

    subgraph "Client Applications"
        StandaloneUI["Standalone UI\n(React Frontend)"]
        CustomApps["Custom Applications"]
    end

    subgraph "ZVT Modules"
        DataSystem["Data System"]
        FactorSystem["Factor System"]
        TradingSystem["Trading System"]
        TagSystem["Tag System"]
    end

    FastAPI --> CORS
    CORS --> DataRouter
    CORS --> FactorRouter
    CORS --> TradingRouter
    CORS --> WorkRouter
    CORS --> MiscRouter
    FastAPI --> Documentation
    
    DataRouter --> DataSystem
    FactorRouter --> FactorSystem
    TradingRouter --> TradingSystem
    WorkRouter --> DataSystem
    MiscRouter --> TagSystem
    
    StandaloneUI --> DataRouter
    StandaloneUI --> FactorRouter
    StandaloneUI --> TradingRouter
    StandaloneUI --> MiscRouter
    CustomApps --> FastAPI
```

### Starting the REST API Server

```bash
# Install uvicorn (if not already installed)
pip install uvicorn

# Start the server
zvt_server
```

After starting the server, API documentation is available at http://127.0.0.1:8090/docs.

### Standalone UI

The standalone UI is a separate React-based frontend application that connects to the REST API. It's available at https://github.com/zvtvz/zvt_ui.

### Setup Process for Standalone UI

1. **Initialize the tag system** by running these scripts:
   - [src/zvt/tasks/init_tag_system.py]()
   - [src/zvt/tasks/stock_pool_runner.py]()
   - [src/zvt/tasks/qmt_data_runner.py]()
   - [src/zvt/tasks/qmt_tick_runner.py]()

2. **Run the ZVT server**:
   ```bash
   zvt_server
   ```

3. **Deploy the frontend**:
   - Clone the repository: https://github.com/zvtvz/zvt_ui
   - Configure the `.env` file to point to your ZVT server
   - Start the frontend service according to the frontend's README

Sources: [README.md:51-98](), [src/zvt/zvt_server.py](), [src/zvt/tasks/init_tag_system.py](), [src/zvt/tasks/stock_pool_runner.py](), [src/zvt/tasks/qmt_data_runner.py](), [src/zvt/tasks/qmt_tick_runner.py]()

## Programmatic Visualization API

ZVT provides programmatic interfaces for creating visualizations through the `zvt.api.intent` module. These functions allow you to generate visualizations directly from code without using the web interfaces.

### Visualization Function Hierarchy

```mermaid
graph TD
    subgraph "API Functions"
        Compare["compare()"]
        CompareDf["compare_df()"]
        Distribute["distribute()"]
        DistributeDf["distribute_df()"]
        Composite["composite()"]
        CompositeDf["composite_df()"]
        CompositeAll["composite_all()"]
    end

    subgraph "Drawer System"
        Drawer["Drawer Class"]
        ChartType["ChartType Enum"]
    end

    subgraph "Rendering Methods"
        DrawKline["draw_kline()"]
        Draw["draw()"]
        DrawHistogram["draw_histogram()"]
        DrawPie["draw_pie()"]
    end

    Compare --> Drawer
    CompareDf --> Drawer
    Distribute --> Drawer
    DistributeDf --> Drawer
    Composite --> Drawer
    CompositeDf --> Drawer
    CompositeAll --> Drawer
    
    Drawer --> DrawKline
    Drawer --> Draw
    Drawer --> DrawHistogram
    Drawer --> DrawPie
    
    ChartType --> Draw
```

### Key Visualization Functions

| Function | Description | Key Parameters |
|----------|-------------|----------------|
| `compare()` | Compare indicators across entities | `entity_ids`, `schema`, `columns`, `chart_type` |
| `distribute()` | Show distribution of indicator values | `data_schema`, `columns`, `histnorm` |
| `composite()` | Show composition of indicators for an entity | `entity_id`, `data_schema`, `columns` |
| `composite_all()` | Show composition of indicators across all entities | `data_schema`, `column`, `timestamp` |

### Example Usage

```python
from zvt.api.intent import compare, distribute, composite
from zvt.domain import Stock1dHfqKdata, FinanceFactor, CashFlowStatement
from zvt.contract.drawer import ChartType
from zvt.utils.time_utils import to_pd_timestamp

# Compare stock prices
compare(entity_ids=["stock_sz_000001", "stock_sh_601318"])

# Compare ROE as scatter plot
compare(
    entity_ids=["stock_sz_000001", "stock_sh_601318"],
    schema_map_columns={FinanceFactor: [FinanceFactor.roe]},
    chart_type=ChartType.scatter
)

# Show ROE distribution
distribute(data_schema=FinanceFactor, columns=["roe"])

# Show cash flow composition
composite(
    entity_id="stock_sz_000338",
    data_schema=CashFlowStatement,
    columns=[
        CashFlowStatement.net_op_cash_flows,
        CashFlowStatement.net_investing_cash_flows,
        CashFlowStatement.net_financing_cash_flows,
    ],
    filters=[
        CashFlowStatement.report_period == "year",
        CashFlowStatement.report_date == to_pd_timestamp("2015-12-31"),
    ]
)
```

Sources: [src/zvt/api/intent.py](), [tests/api/test_intent.py]()

## Reporting Interfaces

ZVT can generate and distribute reports through different channels, including email and the EastMoney platform.

### Reporting System Architecture

```mermaid
graph TD
    subgraph "Report Generation"
        Reporter["Reporter Functions"]
        ReportTargets["report_targets()"]
        ReportTopEntities["report_top_entities()"]
        Inform["inform()"]
    end

    subgraph "Distribution Channels"
        EmailInformer["EmailInformer"]
        EastMoneyGroups["EastMoney Groups"]
    end

    subgraph "Scheduled Tasks"
        LimitUpReport["report_limit_up()"]
        ShootReport["calculate_top()"]
    end

    Reporter --> ReportTargets
    Reporter --> ReportTopEntities
    ReportTargets --> Inform
    ReportTopEntities --> Inform
    
    Inform --> EmailInformer
    Inform --> EastMoneyGroups
    
    LimitUpReport --> EmailInformer
    ShootReport --> EastMoneyGroups
```

### Email Reports

Email reporting is implemented using the `EmailInformer` class. The system can send reports about various insights such as limit-up stocks, new concepts, or top-performing stocks.

### EastMoney Integration

ZVT can share reports with the EastMoney platform using functions like `add_to_eastmoney()`. This allows for wider distribution of insights to users of the EastMoney platform.

Sources: [src/zvt/tasks/stock_pool_runner.py](), [src/zvt/tasks/today_shoot_runner.py]()

## Data Flow Across Interfaces

All ZVT interfaces interact with the same underlying data system, ensuring consistency across different interfaces.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        DashUI["Dash & Plotly UI"]
        RestAPI["REST API"]
        VisAPI["Visualization API"]
        Reports["Reporting Interfaces"]
    end

    subgraph "Data Access Layer"
        QueryData["query_data()"]
        RecordData["record_data()"]
    end

    subgraph "Data Storage"
        SQLite[(SQLite Database)]
    end

    CLI --> QueryData
    CLI --> RecordData
    DashUI --> QueryData
    RestAPI --> QueryData
    RestAPI --> RecordData
    VisAPI --> QueryData
    Reports --> QueryData
    
    QueryData --> SQLite
    RecordData --> SQLite
```

This shared data architecture ensures that:
- Data recorded through any interface is immediately available to all others
- The same query methods work consistently across all interfaces
- Analysis and visualization can be performed on any data in the system

Sources: [README.md](), [src/zvt/contract/zvt_info.py]()

## Interface Selection Guidelines

| Interface | Best For | Not Suitable For |
|-----------|----------|------------------|
| Dash & Plotly UI | Backtesting, strategy research, historical data analysis | Real-time trading, user interaction |
| REST API & Standalone UI | Real-time trading, custom applications, user interaction | Quick prototyping |
| Command Line | Basic operations, automation | Complex visualization |
| Visualization API | Programmatic data analysis, custom reports | User interaction |
| Reporting | Automated insights, sharing with users | Interactive analysis |

## Summary

ZVT provides multiple user interfaces to accommodate different workflows and use cases:

1. The **Command Line Interface** provides basic operations and access to other interfaces
2. The **Dash & Plotly UI** offers visualization tools for backtesting and research
3. The **REST API and Standalone UI** enable real-time trading and custom applications
4. The **Visualization API** allows for programmatic creation of visualizations
5. The **Reporting Interfaces** facilitate sharing insights with users

These interfaces work together to provide a comprehensive environment for financial data analysis and trading.

Sources: [setup.py](), [README.md](), [src/zvt/zvt_server.py](), [src/zvt/api/intent.py]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [docs/imgs/big-picture.jpg](docs/imgs/big-picture.jpg)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/data/data_concepts.rst](docs/source/data/data_concepts.rst)
- [docs/source/data/extending_data.rst](docs/source/data/extending_data.rst)
- [docs/source/data/index.rst](docs/source/data/index.rst)
- [docs/source/data/record_and_query.rst](docs/source/data/record_and_query.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.MD](examples/README.MD)
- [setup.py](setup.py)
- [src/zvt/api/__init__.py](src/zvt/api/__init__.py)
- [src/zvt/api/intent.py](src/zvt/api/intent.py)
- [src/zvt/contract/zvt_info.py](src/zvt/contract/zvt_info.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)
- [tests/api/test_intent.py](tests/api/test_intent.py)

</details>



The ZVT (Zhou Variable Trading) framework provides a set of command-line tools that enable users to interact with various components of the system. These tools serve as convenient entry points to launch different interfaces, process data, and manage the system's functionality.

## Overview

ZVT offers three primary command-line tools:

- `zvt` - Launches the Dash & Plotly web interface for data visualization, backtesting, and research
- `zvt_server` - Starts the REST API server that provides programmatic access to ZVT's functionality
- `zvt_export` - Exports plugin-related functionality

```mermaid
flowchart TD
    subgraph "Command Line Tools"
        zvt["zvt command"]
        zvt_server["zvt_server command"]
        zvt_export["zvt_export command"]
    end

    subgraph "User Interfaces"
        dash_ui["Dash & Plotly UI\nhttp://127.0.0.1:8050"]
        rest_api["REST API\nhttp://127.0.0.1:8090"]
        frontend["Next.js Frontend\nhttp://127.0.0.1:3000"]
    end

    subgraph "Core Functionality"
        data["Data System"]
        factor["Factor System"]
        trading["Trading System"]
        tag["Tag System"]
        reporting["Reporting System"]
    end

    zvt --> dash_ui
    zvt_server --> rest_api
    rest_api --> frontend
    zvt_export --> plugins["Plugins"]

    dash_ui --> data
    dash_ui --> factor
    dash_ui --> trading

    rest_api --> data
    rest_api --> factor
    rest_api --> trading
    rest_api --> tag
    rest_api --> reporting
```

Sources: [setup.py:71-77](), [README.md:30-41](), [README.md:67-74]()

## The `zvt` Command

The `zvt` command launches the Dash & Plotly web interface, which is primarily designed for data visualization, backtesting, and research purposes.

### Usage

```
zvt
```

After running the command, you can access the web interface by opening `http://127.0.0.1:8050/` in your browser.

### Features

The Dash & Plotly UI provides a visual interface for:

- Analyzing factors and their performance
- Running and visualizing trading strategies
- Exploring backtest results
- Viewing market data and indicators

### Data Flow

```mermaid
flowchart LR
    subgraph "zvt Command"
        cli["zvt CLI"]
        server["Dash Server"]
        callbacks["Dash Callbacks"]
    end

    subgraph "Data Sources"
        db[(SQLite Database)]
        factors["Factor Calculations"]
        backtest["Backtest Results"]
    end

    subgraph "UI Components"
        factor_view["Factor View"]
        trader_view["Trader View"]
        data_view["Data View"]
    end

    cli --> server
    server --> callbacks
    callbacks --> db
    callbacks --> factors
    callbacks --> backtest
    
    db --> factor_view
    factors --> factor_view
    backtest --> trader_view
    db --> data_view
```

Sources: [README.md:32-42](), [README.md:43-50]()

## The `zvt_server` Command

The `zvt_server` command starts a FastAPI-based REST API server that provides programmatic access to ZVT's functionality. This server is more flexible and scalable than the Dash UI, making it suitable for handling real-time market data and user interactions.

### Usage

```
zvt_server
```

After running the command, the API server will be available at `http://127.0.0.1:8090/`. You can view the API documentation at `http://127.0.0.1:8090/docs`.

### API Endpoints

The server exposes several routers for different aspects of the system:

1. **Data Router**: Endpoints for accessing market data
2. **Factor Router**: Endpoints for factor calculation and analysis
3. **Trading Router**: Endpoints for trading and backtesting
4. **Work Router**: Endpoints for task management
5. **Misc Router**: Miscellaneous endpoints

```mermaid
flowchart TD
    subgraph "zvt_server Command"
        cli["zvt_server CLI"]
        app["FastAPI App"]
    end

    subgraph "Routers"
        data_router["data_router"]
        factor_router["factor_router"]
        trading_router["trading_router"]
        work_router["work_router"]
        misc_router["misc_router"]
    end

    subgraph "Frontend"
        frontend["Next.js Frontend\nhttp://127.0.0.1:3000"]
    end

    cli --> app
    app --> data_router
    app --> factor_router
    app --> trading_router
    app --> work_router
    app --> misc_router

    data_router --> db[(SQLite Database)]
    factor_router --> factors["Factor System"]
    trading_router --> trading["Trading System"]
    work_router --> tasks["Task System"]
    misc_router --> others["Other Components"]

    frontend --> app
```

Sources: [src/zvt/zvt_server.py:1-50](), [README.md:67-96]()

### Integration with Frontend

The REST API server can be integrated with a separate frontend application. The ZVT project provides a Next.js-based frontend in a separate repository (`zvt_ui`).

## The `zvt_export` Command

The `zvt_export` command is used for exporting plugin-related functionality. This command is less commonly used than the other two main commands.

## Common Tasks and Data Processing

The ZVT system includes several predefined tasks that can be run from the command line to perform data processing, build stock pools, and update various components of the system.

### Initializing the Tag System

```
python -m zvt.tasks.init_tag_system
```

This script initializes the tag system by:
1. Building initial industry information
2. Setting up main and sub tag information
3. Initializing stock pool information
4. Setting up default query settings for stock quotes
5. Recording stock and block data
6. Building default main and sub tags

Sources: [src/zvt/tasks/init_tag_system.py:1-30]()

### Running Stock Pool Builder

```
python -m zvt.tasks.stock_pool_runner
```

This script:
1. Records various market data (indices, blocks, stock quotes)
2. Computes top-performing stocks
3. Builds system stock pools
4. Generates tag statistics for stock pools

Sources: [src/zvt/tasks/stock_pool_runner.py:1-132]()

### Data Processing Flow

```mermaid
flowchart TD
    subgraph "Command Line Tasks"
        init_tag["init_tag_system.py"]
        stock_pool["stock_pool_runner.py"]
        qmt_tick["qmt_tick_runner.py"]
        top_stocks["top_stocks.py"]
        today_shoot["today_shoot_runner.py"]
    end

    subgraph "Data System"
        recorders["Data Recorders"]
        db[(SQLite Database)]
    end

    subgraph "Analysis System"
        factors["Factor Calculations"]
        selectors["Stock Selectors"]
    end

    subgraph "Tag System"
        tag_service["Tag Service"]
        stock_pools["Stock Pools"]
    end

    init_tag --> tag_service
    init_tag --> recorders
    stock_pool --> recorders
    stock_pool --> factors
    stock_pool --> stock_pools
    qmt_tick --> recorders
    top_stocks --> factors
    top_stocks --> stock_pools
    today_shoot --> selectors
    today_shoot --> stock_pools

    recorders --> db
    db --> factors
    db --> selectors
    factors --> stock_pools
    selectors --> stock_pools
```

Sources: [src/zvt/tasks/init_tag_system.py:1-30](), [src/zvt/tasks/stock_pool_runner.py:1-132](), [src/zvt/tasks/qmt_tick_runner.py:1-14](), [src/zvt/factors/top_stocks.py:1-289](), [src/zvt/tasks/today_shoot_runner.py:1-63]()

## Data Visualization Commands

ZVT provides several command-line functions (via Python API) for visualizing data and running comparative analyses. These can be executed from a Python environment but are mentioned here because they complement the command-line tools.

### Comparison Functions

```python
from zvt.api.intent import compare

# Compare multiple stocks
compare(entity_ids=["stock_sz_000001", "stock_sh_601318"])

# Compare specific indicators
compare(
    entity_ids=["stock_sz_000338", "stock_sh_601318"], 
    schema_map_columns={FinanceFactor: [FinanceFactor.roe]}
)
```

### Distribution and Composite Analysis

```python
from zvt.api.intent import distribute, composite

# Distribution of ROE across stocks
distribute(entity_ids=None, data_schema=FinanceFactor, columns=["roe"])

# Composite analysis of cash flows
composite(
    entity_id="stock_sz_000338",
    data_schema=CashFlowStatement,
    columns=[
        CashFlowStatement.net_op_cash_flows,
        CashFlowStatement.net_investing_cash_flows,
        CashFlowStatement.net_financing_cash_flows,
    ]
)
```

Sources: [src/zvt/api/intent.py:1-206](), [tests/api/test_intent.py:1-75]()

## Command Registration and Entry Points

ZVT registers its command-line tools in the package's setup.py file, which makes them available after installation:

```python
entry_points={
    "console_scripts": [
        "zvt = zvt.main:main",
        "zvt_server = zvt.zvt_server:main",
        "zvt_export = zvt.plugin:export",
    ],
}
```

This configuration maps the command names to their corresponding implementation functions.

Sources: [setup.py:71-77]()

## Storage and Configuration

ZVT commands access and manipulate data stored in a local directory structure. The default locations are defined in the environment settings:

```python
zvt_env = {
    'zvt_home': '/Users/foolcage/zvt-home',
    'data_path': '/Users/foolcage/zvt-home/data',
    'tmp_path': '/Users/foolcage/zvt-home/tmp',
    'ui_path': '/Users/foolcage/zvt-home/ui',
    'log_path': '/Users/foolcage/zvt-home/logs'
}
```

Configuration settings for data providers, email, and other services can be initialized using the `init_config` function.

Sources: [README.md:612-638]()

## Summary

The ZVT command-line interface provides three main entry points:
- `zvt` for data visualization and backtesting through a Dash UI
- `zvt_server` for REST API access to ZVT functionality
- `zvt_export` for plugin functionality

Additionally, various Python scripts in the tasks directory can be executed to perform data processing, build stock pools, and update system components.

The CLI tools integrate with ZVT's core systems for data management, factor calculation, trading, and reporting, providing a comprehensive interface for interacting with the framework.

---

# Page: Dash & Plotly UI

# Dash & Plotly UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



The Dash & Plotly UI is ZVT's web-based interface for visualizing backtesting results and supporting strategy research. This interface is designed primarily for retrospective analysis rather than real-time trading or user interaction. It provides a visual representation of factors, signals, and trading performance that corresponds directly to the underlying concepts in the ZVT system.

For information about the alternative REST API-based interface designed for real-time trading, see [REST API](#7).

Sources: [README.md:32-50]()

## Overview and Purpose

The Dash & Plotly UI serves as the primary visualization tool for:

1. Viewing factor calculations and signals
2. Analyzing backtesting results
3. Evaluating trading strategy performance
4. Visualizing historical data patterns

This interface is optimized for research workflows where you develop strategies in your IDE of choice and then use the UI to evaluate their performance and characteristics.

### Architectural Position

```mermaid
flowchart TD
    subgraph "User Development Environment"
        IDE["IDE (Strategy Development)"]
    end

    subgraph "ZVT System"
        subgraph "Data Layer"
            DB[(SQLite Database)]
        end

        subgraph "Analysis Layer"
            Factors["Factor System"]
            TargetSelector["Target Selector"]
        end

        subgraph "Trading Layer" 
            Trader["StockTrader & Derivatives"]
            BacktestEngine["Backtesting Engine"]
        end

        subgraph "UI Layer"
            DashApp["Dash Application (zvt command)"]
            Layouts["Plotly Layouts & Figures"]
            Callbacks["Interactive Callbacks"]
        end
    end

    IDE --> |"Run Strategy\nBacktest"| Trader
    Factors --> TargetSelector
    TargetSelector --> Trader
    Trader --> BacktestEngine
    DB <--> Factors
    DB <--> Trader
    BacktestEngine --> DashApp
    Factors --> DashApp
    DashApp --> |"Creates"| Layouts
    Layouts <--> Callbacks
```

Sources: [README.md:32-50]()

## Starting the UI

### Requirements

Before using the Dash & Plotly UI, you need to:

1. Install ZVT properly
2. Record necessary data for the entities you want to analyze
3. Run at least one strategy or factor calculation

### Launch Process

To start the UI:

1. Open a terminal or command prompt
2. Execute the `zvt` command
3. Open a web browser and navigate to http://127.0.0.1:8050/

```bash
# Terminal command to start the UI
zvt
```

The UI will automatically load data from your ZVT data directory and display any strategies or factors you've run.

Sources: [README.md:36-40]()

## UI Components

The Dash & Plotly UI provides several visual components for analyzing different aspects of your trading strategies.

### Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Data Sources"
        DataRecorders["Data Recorders"]
        DB[(SQLite Database)]
    end

    subgraph "Analysis Components"
        FactorCalc["Factor Calculations\n(data_df, factor_df, result_df)"]
        Selector["Target Selector\n(filter_result, score_result)"]
        Trader["Trader\n(position, portfolio value)"]
    end

    subgraph "Dash & Plotly UI"
        FactorUI["Factor View"]
        TraderUI["Trader Performance View"]
        KdataUI["K-Line Charts"]
        SignalUI["Signal Overlays"]
    end

    DataRecorders --> DB
    DB --> FactorCalc
    FactorCalc --> Selector
    Selector --> Trader
    DB --> Trader
    
    FactorCalc --> FactorUI
    Trader --> TraderUI
    DB --> KdataUI
    Selector --> SignalUI
    SignalUI --> KdataUI
```

Sources: [README.md:44-50](), [README-cn.md:57-62]()

### Factor View

The Factor View displays the calculation results of various factors, including:

- Raw data values from `data_df`
- Transformed factor values from `factor_df`
- Selection signals from `result_df`

This view helps you understand how the factor behaves over time and visually validate its effectiveness.

![Factor View Screenshot]

Sources: [README.md:44]()

### Trader Performance View

The Trader Performance View shows backtesting results of trading strategies, including:

- Portfolio value over time
- Individual trade entries and exits
- Profit/loss metrics
- Drawdown analysis

This view is essential for evaluating the effectiveness of a strategy and identifying potential improvements.

![Trader View Screenshot]

Sources: [README.md:45]()

## Using with Trading Strategies

The Dash & Plotly UI is designed to seamlessly integrate with the strategies you develop. This workflow generally follows these steps:

1. Develop and run your strategy in your preferred IDE
2. The strategy execution stores results in the ZVT database
3. Start the Dash & Plotly UI
4. Navigate to the appropriate view to analyze your strategy results

### Example Integration

When you run a strategy like `FollowIITrader` (which buys stocks when institutions increase positions by more than 5% and sells when they reduce positions by more than 50%), the results are automatically stored in the database. The Dash & Plotly UI will then display these results when you start it.

Table: Strategy-UI Integration Points

| Strategy Component | UI Visualization |
|--------------------|------------------|
| Factor calculation | Factor View: Technical indicators, transformations |
| Target selection | Factor View: Buy/sell signals |
| Trade execution | Trader View: Entry/exit points |
| Position management | Trader View: Position sizes, allocation |
| Performance metrics | Trader View: Returns, drawdowns, Sharpe ratio |

Sources: [README.md:47-49](), [README-cn.md:60-62]()

## Limitations and Use Cases

The Dash & Plotly UI is optimized for backtesting and research but has some limitations:

- **Not suitable for real-time market data**: The UI isn't designed to handle streaming data or provide real-time updates.
- **Limited user interaction**: While you can view and analyze data, the UI doesn't provide extensive interactive features for active trading.
- **Research-oriented**: The primary focus is on analysis and visualization rather than execution.

For real-time trading and more interactive features, consider using the REST API-based UI described in [REST API](#7).

### Comparison with REST API UI

Table: UI Solution Comparison

| Feature | Dash & Plotly UI | REST API UI |
|---------|------------------|-------------|
| Primary use case | Backtesting and research | Real-time trading |
| Data handling | Historical data | Real-time market data |
| User interaction | Limited | Extensive |
| Deployment | Local only | Supports remote deployment |
| Scalability | Limited | More scalable |
| Integration | Tightly coupled with ZVT | Loosely coupled (via API) |

Sources: [README.md:34-35](), [README-cn.md:47-48](), [README.md:51-97]()

## Example Workflow

A typical workflow using the Dash & Plotly UI involves:

1. **Data Collection**: Record necessary market data
    ```python
    from zvt.domain import Stock, Stock1dHfqKdata
    
    # Record stock metadata
    Stock.record_data(provider="em")
    
    # Record price data for specific stocks
    entity_ids = ["stock_sz_000001", "stock_sz_000338", "stock_sh_601318"]
    Stock1dHfqKdata.record_data(provider="em", entity_ids=entity_ids)
    ```

2. **Strategy Implementation**: Create and run a trading strategy
    ```python
    from zvt.trader import StockTrader
    from zvt.contract import AdjustType
    
    # Run backtest
    your_trader = YourCustomTrader(
        start_timestamp='2020-01-01', 
        end_timestamp='2021-01-01',
        entity_ids=entity_ids,
        provider='em', 
        adjust_type=AdjustType.qfq
    ).run()
    ```

3. **Visualization**: Launch the UI and analyze results
    ```bash
    zvt
    ```

4. **Iteration**: Refine your strategy based on visual insights and repeat

Sources: [README.md:36-50](), [README.md:469-520]()

## Summary

The Dash & Plotly UI provides a powerful visualization layer for ZVT's backtesting and factor analysis capabilities. While not suitable for real-time trading, it offers comprehensive views of historical performance that help researchers and traders develop and refine their strategies. The UI maintains a direct correspondence between visual elements and the underlying system concepts, making it intuitive for users familiar with ZVT's architecture.

For real-time trading needs, users should consider the REST API UI covered in [REST API](#7) and [User Interfaces](#8).

Sources: [README.md:32-50](), [README-cn.md:46-62]()

---

# Page: Examples and Usage

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/normal_data.png](docs/source/_static/normal_data.png)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/__init__.py](examples/reports/__init__.py)
- [examples/reports/report_bull.py](examples/reports/report_bull.py)
- [examples/reports/report_core_compay.py](examples/reports/report_core_compay.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/requirements.txt](examples/requirements.txt)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py](src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)

</details>



This document provides practical examples and use cases for ZVT (Zhou Variable Trading), a quantitative finance framework for Chinese markets. It demonstrates common workflows, from data querying to report generation and analysis. For information about system architecture, see [System Architecture](#1.3), and for details about the data system fundamentals, see [Data System](#2).

## Query and Data Selection Examples

ZVT provides a rich API for querying financial data and selecting entities based on various criteria. This section demonstrates common data access patterns.

### Basic Entity Queries

The most basic operation in ZVT is querying entities (stocks, indices, etc.) using the `get_entities` function:

```python
from zvt.contract.api import get_entities
from zvt.domain import Stock

# Get all stocks from eastmoney provider
stocks = get_entities(entity_type="stock", provider="em", return_type="df")

# Get stocks with specific codes
target_stocks = get_entities(
    entity_type="stock", 
    provider="em", 
    codes=["000001", "600000"], 
    return_type="domain"
)
```

Sources: [src/zvt/contract/api.py:573-616](). 

### Filtering Entities

The `get_entity_ids_by_filter` function allows applying complex filters to find entities:

```python
from zvt.api.selector import get_entity_ids_by_filter

# Get non-ST, non-delisted stocks
normal_stocks = get_entity_ids_by_filter(
    provider="em", 
    ignore_st=True, 
    ignore_delist=True
)

# Get stocks by market cap size
from zvt.api.selector import get_entity_list_by_cap, get_middle_and_big_stock
large_stocks = get_middle_and_big_stock(timestamp="2023-01-01", provider="em")
```

Sources: [src/zvt/api/selector.py:29-62](), [src/zvt/api/selector.py:258-290]().

### K-data Queries

The `get_kdata` function allows fetching time-series data for financial instruments:

```python
from zvt.api.kdata import get_kdata
from zvt.contract import IntervalLevel, AdjustType

# Get daily HFQ kdata for a stock
kdata = get_kdata(
    entity_id="stock_sh_600000", 
    provider="em", 
    level=IntervalLevel.LEVEL_1DAY.value,
    adjust_type=AdjustType.hfq,
    start_timestamp="2022-01-01",
    end_timestamp="2022-12-31"
)
```

Sources: [src/zvt/api/kdata.py:78-118]().

### Data Flow Diagram

The following diagram illustrates the typical data query flow in ZVT:

```mermaid
flowchart LR
    subgraph "Filter and Selection"
        get_entity_ids_by_filter["get_entity_ids_by_filter()"]
        get_entity_list_by_cap["get_entity_list_by_cap()"]
        get_middle_and_big_stock["get_middle_and_big_stock()"]
        get_limit_up_stocks["get_limit_up_stocks()"]
    end

    subgraph "Data Access API"
        get_entities["get_entities()"]
        get_kdata["get_kdata()"]
        query_data["query_data()"]
    end

    subgraph "Database"
        Stock[("Stock")]
        StockKdata[("Stock1dHfqKdata")]
    end

    Filter["Filter & Selection Functions"] --> get_entity_ids_by_filter
    get_entity_ids_by_filter --> get_entities
    get_entity_list_by_cap --> get_entities
    get_middle_and_big_stock --> get_entity_list_by_cap
    
    get_entities --> Stock
    get_kdata --> StockKdata
    query_data --> Stock
    query_data --> StockKdata
    
    Application["User Application"] --> Filter
    Application --> get_entities
    Application --> get_kdata
```

Sources: [src/zvt/api/selector.py](), [src/zvt/contract/api.py](), [src/zvt/api/kdata.py]().

## Statistical Analysis Examples

ZVT includes functions for performance analysis and statistical calculations on financial data.

### Performance Analysis

The `get_top_performance_entities` function identifies top-performing entities over a period:

```python
from zvt.api.stats import get_top_performance_entities, TopType

# Get top 10% performing stocks in a time window
top_stocks, _ = get_top_performance_entities(
    entity_type="stock",
    start_timestamp="2023-01-01",
    end_timestamp="2023-06-30",
    pct=0.1,
    return_type=TopType.positive,
    data_provider="em"
)
```

Sources: [src/zvt/api/stats.py:163-212]().

### Period-Based Performance

To get top performers across multiple time periods:

```python
from zvt.api.stats import get_top_performance_entities_by_periods

# Get top stocks across multiple time periods (1-20 days)
selected, real_period = get_top_performance_entities_by_periods(
    entity_provider="em",
    data_provider="em",
    periods=range(1, 21),
    top_count=30,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02
)
```

Sources: [src/zvt/api/stats.py:62-160]().

### Volume Analysis

The `get_top_volume_entities` function finds entities with highest trading volumes:

```python
from zvt.api.stats import get_top_volume_entities, WindowMethod

# Get top 10% stocks by average trading volume
high_volume_stocks = get_top_volume_entities(
    entity_type="stock",
    start_timestamp="2023-01-01",
    end_timestamp="2023-06-30",
    pct=0.1,
    method=WindowMethod.avg,
    data_provider="em"
)
```

Sources: [src/zvt/api/stats.py:357-391]().

### Statistical Analysis Flow

```mermaid
flowchart TD
    subgraph "Statistical Functions"
        get_top_performance_entities["get_top_performance_entities()"]
        get_top_performance_entities_by_periods["get_top_performance_entities_by_periods()"]
        get_top_volume_entities["get_top_volume_entities()"]
        get_top_turnover_rate_entities["get_top_turnover_rate_entities()"]
    end

    subgraph "Internal Functions"
        get_top_entities["get_top_entities()"]
    end

    subgraph "Data Access"
        get_kdata_schema["get_kdata_schema()"]
        query_data["query_data()"]
    end

    subgraph "Processing"
        WindowMethod["WindowMethod (change/avg/sum)"]
        TopType["TopType (positive/negative)"]
        groupby["pandas.groupby()"]
        sort["sorting & filtering"]
    end

    get_top_performance_entities --> get_top_entities
    get_top_performance_entities_by_periods --> get_top_performance_entities
    get_top_volume_entities --> get_top_entities
    get_top_turnover_rate_entities --> get_top_entities
    
    get_top_entities --> get_kdata_schema
    get_kdata_schema --> query_data
    
    get_top_entities --> WindowMethod
    get_top_entities --> TopType
    
    query_data --> groupby
    groupby --> sort
```

Sources: [src/zvt/api/stats.py]().

## Report Generation Examples

ZVT includes utilities for generating various types of financial reports and distributing them via email or to platforms like Eastmoney.

### Basic Report Generation

The `report_utils.py` file contains functions for generating and distributing reports:

```python
from examples.report_utils import report_targets, report_top_entities
from zvt.informer import EmailInformer

# Create an email informer
email_informer = EmailInformer()

# Report top performing entities
report_top_entities(
    entity_type="stock",
    entity_provider="em",
    data_provider="em",
    periods=range(1, 15),  # Look at multiple periods
    top_count=10,
    turnover_threshold=100000000,
    turnover_rate_threshold=0.02,
    informer=email_informer,
    title="Top Performing Stocks"
)
```

Sources: [examples/report_utils.py:228-295]().

### Types of Report Examples

ZVT includes several pre-built report examples:

1. **Top Performers Report**: Reports stocks with highest performance over periods

```python
# From examples/reports/report_tops.py
report_top_stocks()  # Reports short-term and mid-term strongest stocks
report_top_blocks()  # Reports strongest industry and concept blocks
```

2. **Bull Market Report**: Reports stocks showing bullish patterns

```python
# From examples/reports/report_bull.py
report_bull()  # Reports stocks with bull market characteristics
```

3. **Volume Breakthrough Report**: Reports stocks with volume breakouts

```python
# From examples/reports/report_vol_up.py
report_vol_up_stocks()  # Reports stocks breaking moving averages with volume
```

4. **Core Company Report**: Reports fundamentally strong core companies

```python
# From examples/reports/report_core_compay.py
report_core_company()  # Reports core asset stocks based on fundamentals
```

Sources: [examples/reports/report_tops.py](), [examples/reports/report_bull.py](), [examples/reports/report_vol_up.py](), [examples/reports/report_core_compay.py]().

### Scheduled Reports

Reports can be scheduled using the `apscheduler` library:

```python
from apscheduler.schedulers.background import BackgroundScheduler

sched = BackgroundScheduler()

# Schedule daily top stock report at 5:00 PM on weekdays
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def scheduled_top_stocks_report():
    report_top_stocks()

# Start the scheduler
sched.start()
```

Sources: [examples/reports/report_tops.py:21-22](), [examples/reports/report_bull.py:20-21]().

### Report Generation Flow

```mermaid
flowchart TD
    subgraph "Report Types"
        report_top_stocks["report_top_stocks()"]
        report_bull["report_bull()"]
        report_vol_up_stocks["report_vol_up_stocks()"]
        report_core_company["report_core_company()"]
    end

    subgraph "Report Utilities"
        report_top_entities["report_top_entities()"]
        report_targets["report_targets()"]
        inform["inform()"]
    end

    subgraph "Data and Analysis"
        get_top_stocks["get_top_stocks()"]
        get_top_performance_entities_by_periods["get_top_performance_entities_by_periods()"]
        FundamentalSelector["FundamentalSelector"]
        BullAndUpFactor["BullAndUpFactor"]
        VolumeUpMaFactor["VolumeUpMaFactor"]
    end

    subgraph "Distribution"
        EmailInformer["EmailInformer"]
        add_to_eastmoney["add_to_eastmoney()"]
    end

    report_top_stocks --> report_top_entities
    report_top_stocks --> get_top_stocks
    report_bull --> report_targets
    report_bull --> BullAndUpFactor
    report_vol_up_stocks --> inform
    report_vol_up_stocks --> get_top_stocks
    report_core_company --> FundamentalSelector
    
    report_top_entities --> get_top_performance_entities_by_periods
    report_top_entities --> inform
    report_targets --> inform
    
    inform --> EmailInformer
    inform --> add_to_eastmoney
```

Sources: [examples/reports/report_tops.py](), [examples/reports/report_bull.py](), [examples/reports/report_vol_up.py](), [examples/reports/report_core_compay.py](), [examples/report_utils.py]().

## Data Collection Examples

ZVT includes functionality for collecting financial data from various sources.

### Data Recorder Examples

The `kdata_runner.py` file demonstrates how to set up and run data recorders:

```python
from zvt.utils.recorder_utils import run_data_recorder
from zvt.domain import Stock, Stock1dHfqKdata
from zvt.api.selector import get_entity_ids_by_filter

# Record stock metadata
run_data_recorder(domain=Stock, data_provider="em", force_update=False)

# Record stock price data for normal stocks
normal_stock_ids = get_entity_ids_by_filter(
    provider="em", 
    ignore_delist=True, 
    ignore_st=False
)

# Record daily HFQ kdata for those stocks
run_data_recorder(
    entity_ids=normal_stock_ids,
    domain=Stock1dHfqKdata,
    data_provider="em",
    entity_provider="em",
    day_data=True,
    sleeping_time=0
)
```

Sources: [examples/data_runner/kdata_runner.py:85-154]().

### Scheduled Data Collection

Data collection can be scheduled using `apscheduler`:

```python
from apscheduler.schedulers.background import BackgroundScheduler

sched = BackgroundScheduler()

# Schedule daily stock data collection at 3:30 PM on weekdays
@sched.scheduled_job("cron", hour=15, minute=30, day_of_week="mon-fri")
def scheduled_stock_data_collection():
    record_stock_data()

# Start the scheduler
sched.start()
```

Sources: [examples/data_runner/kdata_runner.py:85-86]().

### Data Collection Flow

```mermaid
flowchart TD
    subgraph "Scheduled Jobs"
        record_stock_data["record_stock_data()"]
        record_stockhk_data["record_stockhk_data()"]
        record_stock_news["record_stock_news()"]
    end

    subgraph "Data Recorder API"
        run_data_recorder["run_data_recorder()"]
    end

    subgraph "Domain Schemas"
        Stock["Stock"]
        Stock1dHfqKdata["Stock1dHfqKdata"]
        Stockhk["Stockhk"]
        Stockhk1dHfqKdata["Stockhk1dHfqKdata"]
        Block["Block"]
        Block1dKdata["Block1dKdata"]
        Index["Index"]
        Index1dKdata["Index1dKdata"]
        StockNews["StockNews"]
        LimitUpInfo["LimitUpInfo"]
    end

    subgraph "Filtering"
        get_entity_ids_by_filter["get_entity_ids_by_filter()"]
    end

    record_stock_data --> Index & Block & Stock
    record_stock_data --> Index1dKdata & Block1dKdata & Stock1dHfqKdata
    record_stock_data --> get_entity_ids_by_filter
    record_stock_data --> run_data_recorder
    
    record_stockhk_data --> Stockhk & Stockhk1dHfqKdata
    record_stockhk_data --> run_data_recorder
    
    record_stock_news --> StockNews
    record_stock_news --> get_entity_ids_by_filter
    record_stock_news --> run_data_recorder
    
    get_entity_ids_by_filter --> Stock
```

Sources: [examples/data_runner/kdata_runner.py]().

## Custom Factor Development

ZVT provides a framework for developing custom technical and fundamental factors.

### Technical Factor Example

Technical factors analyze price, volume, and other technical metrics:

```python
from zvt.contract.factor import Factor
from zvt.factors.ma.ma_factor import MaFactor
from zvt.utils.pd_utils import pd_is_not_null

# Example of a volume breakout factor
class VolumeUpMaFactor(MaFactor):
    def __init__(
        self,
        entity_schema=None,
        entity_provider=None,
        entity_ids=None,
        exchanges=None,
        codes=None,
        start_timestamp=None,
        end_timestamp=None,
        columns=None,
        filters=None,
        order=None,
        provider=None,
        level=IntervalLevel.LEVEL_1DAY,
        category_field=None,
        time_field="timestamp",
        computing_window=None,
        keep_all_timestamp=False,
        fill_value=None,
        effective_number=None,
        transformer=None,
        windows=[120, 250],
        over_mode="or",
        up_intervals=60,
        **kwargs
    ):
        # Initialize parent class and set properties
        super().__init__(
            entity_schema=entity_schema,
            entity_provider=entity_provider,
            entity_ids=entity_ids,
            # ... other parameters
        )
        self.windows = windows
        self.over_mode = over_mode
        self.up_intervals = up_intervals

    def do_compute(self):
        # Check if target data exists
        if pd_is_not_null(self.pipe_df):
            # Implement factor computation logic
            # ...
```

### Fundamental Factor Example

Fundamental factors analyze financial statements and company data:

```python
class FundamentalSelector(TargetSelector):
    def __init__(
        self,
        entity_schema=Stock,
        entity_provider="joinquant",
        entity_ids=None,
        exchanges=None,
        codes=None,
        start_timestamp=None,
        end_timestamp=None,
        filter_by=None,
        # ... other parameters
    ):
        # Initialize parent class
        super().__init__(
            entity_schema=entity_schema,
            entity_provider=entity_provider,
            entity_ids=entity_ids,
            # ... other parameters
        )
        # Set up fundamental screening criteria
        self.filter_by = filter_by
```

### Factor Development Flow

```mermaid
flowchart TD
    subgraph "Factor Base Classes"
        Factor["Factor"]
        ScoreFactor["ScoreFactor"]
        MaFactor["MaFactor"]
        TargetSelector["TargetSelector"]
    end

    subgraph "Custom Factors"
        BullAndUpFactor["BullAndUpFactor"]
        VolumeUpMaFactor["VolumeUpMaFactor"]
        FundamentalSelector["FundamentalSelector"]
    end

    subgraph "Factor Lifecycle"
        init["Constructor (init parameters)"]
        compute["do_compute() (calculate factor)"]
        transform["transform() (apply transformations)"]
        get_targets["get_targets() (select targets)"]
    end

    Factor --> ScoreFactor
    Factor --> MaFactor
    Factor --> TargetSelector
    
    MaFactor --> VolumeUpMaFactor
    ScoreFactor --> BullAndUpFactor
    TargetSelector --> FundamentalSelector
    
    init --> compute
    compute --> transform
    transform --> get_targets
    
    VolumeUpMaFactor & BullAndUpFactor & FundamentalSelector --> init
```

## Integration with External Systems

ZVT can integrate with external systems for reporting and data sharing.

### Email Integration

The `EmailInformer` class allows sending reports via email:

```python
from zvt.informer import EmailInformer
from zvt import zvt_config

# Create email informer
email_informer = EmailInformer()

# Send a report by email
email_informer.send_message(
    zvt_config["email_username"],
    "Daily Stock Report - 2023-07-01",
    "This is the report content...\n" + stock_list
)
```

Sources: [examples/report_utils.py:23-119]().

### Eastmoney Integration

ZVT can add stocks to Eastmoney groups for tracking:

```python
from zvt.informer.inform_utils import add_to_eastmoney

# Add stocks to an Eastmoney group
add_to_eastmoney(
    codes=["000001", "600000"],
    entity_type="stock",
    group="Strong Stocks",
    over_write=True
)
```

Sources: [examples/report_utils.py:105-107]().

### Topic-Based Grouping

ZVT can group stocks by news topics:

```python
from examples.utils import msg_group_stocks_by_topic

# Group stocks by news topics
msg = msg_group_stocks_by_topic(
    entities=entities,
    threshold=1,
    days_ago=60
)
```

Sources: [examples/utils.py:118-137](), [examples/report_utils.py:56-58]().

### External Integration Flow

```mermaid
flowchart TD
    subgraph "Report Generation"
        inform["inform()"]
        report_targets["report_targets()"]
        report_top_entities["report_top_entities()"]
    end

    subgraph "Topic Analysis"
        msg_group_stocks_by_topic["msg_group_stocks_by_topic()"]
        group_stocks_by_topic["group_stocks_by_topic()"]
        count_hot_words["count_hot_words()"]
    end

    subgraph "External Systems"
        EmailInformer["EmailInformer.send_message()"]
        add_to_eastmoney["add_to_eastmoney()"]
    end

    inform --> EmailInformer
    inform --> msg_group_stocks_by_topic
    inform --> add_to_eastmoney
    
    report_targets --> inform
    report_top_entities --> inform
    
    msg_group_stocks_by_topic --> group_stocks_by_topic
    group_stocks_by_topic --> count_hot_words
    
    group_stocks_by_topic --> StockNews["StockNews"]
```

Sources: [examples/report_utils.py](), [examples/utils.py]().

## Summary

This page has covered the main examples and usage patterns of the ZVT framework, including:

1. Querying and selecting financial data
2. Performing statistical analysis
3. Generating and scheduling reports
4. Collecting data from various sources
5. Developing custom factors
6. Integrating with external systems

These examples provide a foundation for building quantitative finance applications with ZVT. For more detailed information about specific components, refer to the corresponding wiki pages.

---

# Page: Example Scripts

# Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/normal_data.png](docs/source/_static/normal_data.png)
- [examples/data_runner/kdata_runner.py](examples/data_runner/kdata_runner.py)
- [examples/hot.json](examples/hot.json)
- [examples/report_utils.py](examples/report_utils.py)
- [examples/reports/report_bull.py](examples/reports/report_bull.py)
- [examples/reports/report_tops.py](examples/reports/report_tops.py)
- [examples/reports/report_vol_up.py](examples/reports/report_vol_up.py)
- [examples/requirements.txt](examples/requirements.txt)
- [examples/utils.py](examples/utils.py)
- [src/zvt/api/kdata.py](src/zvt/api/kdata.py)
- [src/zvt/api/selector.py](src/zvt/api/selector.py)
- [src/zvt/api/stats.py](src/zvt/api/stats.py)
- [src/zvt/contract/api.py](src/zvt/contract/api.py)
- [src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py](src/zvt/recorders/eastmoney/finance/base_china_stock_finance_recorder.py)
- [src/zvt/recorders/exchange/exchange_stock_summary_recorder.py](src/zvt/recorders/exchange/exchange_stock_summary_recorder.py)

</details>



The ZVT (Zhou Variable Trading) framework includes a collection of example scripts that demonstrate practical applications and usage patterns. These scripts serve as both functional tools and educational resources for users, showing how to leverage ZVT's capabilities for financial data analysis, reporting, and trading.

## Purpose and Overview

The example scripts demonstrate how to:
- Generate automated reports on stock performance
- Schedule and run data collection tasks
- Process and analyze market trends
- Send notifications through different channels (email, Eastmoney groups)

These scripts are primarily located in the `/examples/` directory of the repository and represent real-world applications of the ZVT framework.

## Example Scripts Organization

```mermaid
graph TD
    subgraph "Example Scripts"
        direction LR
        ReportUtils["Report Utilities<br>(report_utils.py)"] --- Utils["Utility Functions<br>(utils.py)"]
        
        subgraph "Reports"
            direction TB
            TopReports["Top Performance<br>(report_tops.py)"]
            VolReports["Volume Breakout<br>(report_vol_up.py)"]
            BullReports["Bull Pattern<br>(report_bull.py)"]
        end
        
        subgraph "Data Runners"
            KDataRunner["K-Data Runner<br>(kdata_runner.py)"]
        end
        
        ReportUtils --> TopReports
        ReportUtils --> VolReports
        ReportUtils --> BullReports
    end
```

Sources: [examples/report_utils.py:1-316](), [examples/reports/report_tops.py:1-185](), [examples/reports/report_vol_up.py:1-85](), [examples/reports/report_bull.py:1-66](), [examples/data_runner/kdata_runner.py:1-182](), [examples/utils.py:1-160]()

## Report Utility Scripts

The core reporting functionality is encapsulated in `report_utils.py`, which provides functions for generating and distributing reports on stock performance.

### Key Functions

```mermaid
flowchart TD
    subgraph "report_utils.py"
        inform["inform()"] --> report_targets["report_targets()"]
        inform --> report_top_entities["report_top_entities()"]
    end
    
    subgraph "Input Data"
        factors["Factor Analysis"] --> report_targets
        stats["Statistical Analysis"] --> report_top_entities
        selectors["Stock Selectors"] --> report_targets
    end
    
    subgraph "Distribution Channels"
        inform --> email["Email Notifications"]
        inform --> eastmoney["Eastmoney Groups"]
    end
```

Sources: [examples/report_utils.py:23-120](), [examples/report_utils.py:122-226](), [examples/report_utils.py:228-295]()

- **`inform()`**: Sends notifications about selected entities (stocks, blocks) through specified channels. It can group stocks by tag or topic for better organization in reports.

- **`report_targets()`**: Generates reports on trading targets identified by factor analysis. This function applies a specified factor class to filter entities and identify potential targets.

- **`report_top_entities()`**: Generates reports on top-performing entities based on statistical analysis over different time periods.

## Report Generation Scripts

The repository includes several example scripts that generate specific types of reports:

### Top Performers Report (`report_tops.py`)

This script identifies and reports on the top-performing stocks and market sectors:

```python
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_top_stocks():
    # Identifies and reports short-term and medium-term top-performing stocks
```

```python
@sched.scheduled_job("cron", hour=17, minute=30, day_of_week="mon-fri")
def report_top_blocks():
    # Reports on the best-performing industry and concept blocks
```

Sources: [examples/reports/report_tops.py:21-52](), [examples/reports/report_tops.py:72-116]()

### Volume Breakout Report (`report_vol_up.py`)

Identifies stocks with volume breakouts above moving averages:

```python
@sched.scheduled_job("cron", hour=17, minute=0, day_of_week="mon-fri")
def report_vol_up_stocks():
    # Reports on mainland Chinese stocks with volume breakouts
```

Sources: [examples/reports/report_vol_up.py:21-51]()

### Bull Stocks Report (`report_bull.py`)

Identifies stocks showing bullish technical patterns:

```python
@sched.scheduled_job("cron", hour=18, minute=0, day_of_week="mon-fri")
def report_bull():
    # Reports on bullish stocks and blocks based on technical indicators
```

Sources: [examples/reports/report_bull.py:20-55]()

All these report scripts use `BackgroundScheduler` from the `apscheduler` library to schedule automatic report generation at specified times.

## Report Script Workflow

The following diagram illustrates how report scripts interact with ZVT core components:

```mermaid
flowchart TD
    subgraph "ZVT Core Components"
        api["get_entity_ids_by_filter()"]
        stats["get_top_performance_entities_by_periods()"]
        kdata["get_latest_kdata_date()"]
        factor["BullAndUpFactor"]
    end
    
    subgraph "Report Scripts"
        tops["report_tops.py"]
        vol["report_vol_up.py"]
        bull["report_bull.py"]
    end
    
    subgraph "Report Utilities"
        inform["inform()"]
        report_targets["report_targets()"]
        report_top_entities["report_top_entities()"]
    end
    
    api --> tops
    api --> vol
    api --> bull
    
    stats --> report_top_entities
    kdata --> tops
    kdata --> vol
    kdata --> bull
    
    factor --> report_targets
    
    tops --> inform
    tops --> report_top_entities
    vol --> inform
    bull --> report_targets
    
    report_targets --> inform
    report_top_entities --> inform
```

Sources: [examples/report_utils.py:122-226](), [examples/reports/report_tops.py:21-52](), [examples/reports/report_vol_up.py:21-51](), [examples/reports/report_bull.py:20-55]()

## Data Runner Scripts

The data runner scripts automate the process of collecting and recording financial data. The main data runner is `kdata_runner.py`.

### Key Functions

```mermaid
flowchart TD
    subgraph "Schedulers"
        sched["BackgroundScheduler"]
    end
    
    subgraph "Data Runner Functions"
        record_stock_data["record_stock_data()"]
        record_stockhk_data["record_stockhk_data()"]
        record_stock_news["record_stock_news()"]
    end
    
    subgraph "Data Collection"
        run_recorder["run_data_recorder()"]
    end
    
    subgraph "Data Domains"
        Stock["Stock"]
        Index["Index1dKdata"]
        Block["Block1dKdata"]
        News["StockNews"]
        LimitUp["LimitUpInfo"]
    end
    
    sched --> record_stock_data
    sched --> record_stockhk_data
    sched --> record_stock_news
    
    record_stock_data --> run_recorder
    record_stockhk_data --> run_recorder
    record_stock_news --> run_recorder
    
    run_recorder --> Stock
    run_recorder --> Index
    run_recorder --> Block
    run_recorder --> News
    run_recorder --> LimitUp
```

Sources: [examples/data_runner/kdata_runner.py:32-45](), [examples/data_runner/kdata_runner.py:85-154](), [examples/data_runner/kdata_runner.py:157-170]()

- **`record_stock_news()`**: Records news related to stocks
- **`record_stock_data()`**: Records data for mainland Chinese stocks, indices, and blocks
- **`record_stockhk_data()`**: Records data for Hong Kong stocks

These functions use the scheduler to run at specified times and call `run_data_recorder()` to execute the appropriate data recorders.

## Utility Functions

The `utils.py` file contains various utility functions that support the example scripts:

### Key Utilities

- **`group_stocks_by_topic()`**: Groups stocks by news topics using keyword analysis
- **`msg_group_stocks_by_topic()`**: Formats grouped stocks into a readable message
- **`get_hot_topics()`**: Retrieves trending topics from limit-up stock reasons

These utilities help in analyzing market trends and organizing report content.

Sources: [examples/utils.py:37-115](), [examples/utils.py:118-137](), [examples/utils.py:140-150]()

## Configuration Example

Below is an example of how the report functions can be configured:

```python
report_top_entities(
    entity_type="block",
    entity_provider="em",
    data_provider="em",
    periods=[*range(2, 30)],  # Range of periods to analyze
    ignore_new_stock=False,
    ignore_st=False,
    adjust_type=None,
    top_count=10,
    turnover_threshold=0,
    turnover_rate_threshold=0,
    informer=email_informer,
    em_group="最强行业",
    title="最强行业",
    em_group_over_write=True,
    return_type=TopType.positive,
    entity_ids=entity_ids,
)
```

This configures a report of the top 10 best-performing industry blocks across multiple timeframes.

Sources: [examples/reports/report_tops.py:77-94]()

## Running Example Scripts

The example scripts require the ZVT package and additional dependencies:

```
pip install zvt
pip install -r examples/requirements.txt
```

A typical script can then be run directly:

```
python -m examples.reports.report_tops
```

Or imported and used programmatically in your own applications.

## Example Script Integration

The following diagram illustrates how the example scripts integrate with the broader ZVT ecosystem:

```mermaid
graph TD
    subgraph "ZVT Core Systems"
        DB[(SQLite Database)]
        DataAPI["Data API"]
        FactorSystem["Factor System"]
        Selectors["Stock Selectors"]
        Stats["Stats System"]
    end

    subgraph "Example Scripts"
        ReportUtils["report_utils.py"]
        ReportScripts["Report Scripts"]
        DataRunners["Data Runner Scripts"]
        Utils["utils.py"]
    end

    subgraph "External Systems"
        Email["Email Notifications"]
        EastmoneyGroups["Eastmoney Groups"]
        DataProviders["Data Providers"]
    end

    DB <--> DataAPI
    DataAPI --> FactorSystem
    DataAPI --> Selectors
    DataAPI --> Stats
    
    FactorSystem --> ReportUtils
    Selectors --> ReportUtils
    Stats --> ReportUtils
    
    ReportUtils --> ReportScripts
    Utils --> ReportScripts
    Utils --> ReportUtils
    
    DataRunners --> DB
    DataProviders --> DataRunners
    
    ReportScripts --> Email
    ReportScripts --> EastmoneyGroups
```

Sources: [examples/report_utils.py:1-316](), [examples/reports/report_tops.py:1-185](), [examples/reports/report_vol_up.py:1-85](), [examples/reports/report_bull.py:1-66](), [examples/data_runner/kdata_runner.py:1-182](), [examples/utils.py:1-160]()

## Summary

The example scripts in ZVT demonstrate practical applications of the framework's capabilities for financial data analysis and trading. They show how to:

1. Collect and process financial data efficiently
2. Identify trading opportunities using various strategies
3. Generate automated reports on market performance
4. Schedule recurring tasks for data collection and analysis
5. Distribute information through multiple channels

These scripts serve as both functional tools for traders and investors, as well as educational resources for those learning to use the ZVT framework.

---

# Page: Custom Factor Development

# Custom Factor Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README-cn.md](README-cn.md)
- [README.md](README.md)
- [examples/factors/__init__.py](examples/factors/__init__.py)
- [src/zvt/factors/top_stocks.py](src/zvt/factors/top_stocks.py)
- [src/zvt/tasks/init_tag_system.py](src/zvt/tasks/init_tag_system.py)
- [src/zvt/tasks/qmt_tick_runner.py](src/zvt/tasks/qmt_tick_runner.py)
- [src/zvt/tasks/stock_pool_runner.py](src/zvt/tasks/stock_pool_runner.py)
- [src/zvt/tasks/today_shoot_runner.py](src/zvt/tasks/today_shoot_runner.py)
- [src/zvt/zvt_server.py](src/zvt/zvt_server.py)

</details>



This page provides a comprehensive guide for developing custom factors in the ZVT (Zhou Variable Trading) framework. Factors are a core component of ZVT's analysis system, allowing users to calculate and evaluate various metrics across multiple securities over time. For information about using existing factors, see [Analysis System](#3) and for details on creating custom recorders for new data sources, see [Custom Recorder Development](#9.3).

## Understanding the Factor System

The factor system in ZVT is designed to provide a standardized way to calculate technical and fundamental indicators across multiple securities. Factors implement a two-dimensional index multi-entity calculation model that processes time series data for multiple entities simultaneously.

```mermaid
flowchart TD
    subgraph "Factor System Architecture"
        direction TB
        
        subgraph "Data Sources"
            DB[("SQLite Database")]
        end
        
        subgraph "Factor Framework"
            Factor["Factor Base Class"]
            TechnicalFactor["Technical Factors"]
            FundamentalFactor["Fundamental Factors"]
            CustomFactor["Custom Factors"]
            
            Factor --> TechnicalFactor
            Factor --> FundamentalFactor
            Factor --> CustomFactor
        end
        
        subgraph "Transformers"
            MacdTransformer["MacdTransformer"]
            MaTransformer["MaTransformer"]
            CustomTransformer["Custom Transformers"]
        end
        
        subgraph "Output"
            data_df["data_df (raw data)"]
            factor_df["factor_df (transformed data)"]
            result_df["result_df (trading signals)"]
        end
        
        DB --> Factor
        Factor --> data_df
        data_df --> Transformers
        Transformers --> factor_df
        factor_df --> result_df
    end
```

Sources: [README.md:525-576]()

### Key Concepts

The factor calculation process involves three main data structures:

1. **data_df**: The raw data fetched from the database, organized as a two-dimensional index DataFrame
2. **factor_df**: Data processed by transformers, containing calculated metrics
3. **result_df**: The final output containing trading signals (filter_result or score_result)

Factors work with multiple entities (e.g., stocks) and calculate various metrics over time, enabling comprehensive analysis and comparison.

Sources: [README.md:531-539](), [README.md:542-562](), [README.md:564-577]()

## Factor Components

```mermaid
classDiagram
    class Factor {
        +data_schema
        +entity_schema
        +transformer
        +data_df
        +factor_df
        +result_df
        +compute()
        +get_targets()
    }
    
    class Transformer {
        +transform()
    }
    
    class TechnicalFactor {
        +specific technical methods
    }
    
    class FundamentalFactor {
        +specific fundamental methods
    }
    
    class CustomFactor {
        +custom calculation logic
    }
    
    Factor <|-- TechnicalFactor
    Factor <|-- FundamentalFactor
    Factor <|-- CustomFactor
    Transformer -- Factor: uses
```

### Transformers

Transformers are a critical component in the factor system, responsible for converting raw data into meaningful metrics. ZVT provides several built-in transformers:

- **MacdTransformer**: Calculates MACD (Moving Average Convergence Divergence)
- **MaTransformer**: Calculates Moving Averages

Transformers operate on the `data_df` to produce the `factor_df`, which contains the calculated metrics for each entity at each timestamp.

Sources: [README.md:556-562]()

## Creating a Custom Factor

To develop a custom factor, you need to understand the inheritance structure and implement specific methods. Here's the general approach:

1. Decide whether your factor is based on technical or fundamental data
2. Inherit from the appropriate base class
3. Implement required methods
4. (Optional) Create a custom transformer if needed

### Basic Structure of a Custom Factor

Custom factors typically follow this structure:

```python
class MyCustomFactor(TechnicalFactor):
    def __init__(self, entity_schema=Stock, entity_provider=None, entity_ids=None, 
                 exchanges=None, codes=None, the_timestamp=None, start_timestamp=None, 
                 end_timestamp=None, columns=None, filters=None, order=None, limit=None, 
                 provider=None, level=IntervalLevel.LEVEL_1DAY, category_field=None, 
                 time_field=None, computing_window=None, keep_all_timestamp=False, 
                 fill_method=None, effective_number=None, transformer=None, 
                 accumulator=None, need_persist=False, dry_run=False, 
                 adjust_type=None, keep_window=None, **kwargs):
        super().__init__(entity_schema, entity_provider, entity_ids, exchanges, codes, 
                         the_timestamp, start_timestamp, end_timestamp, columns, filters, 
                         order, limit, provider, level, category_field, time_field, 
                         computing_window, keep_all_timestamp, fill_method, 
                         effective_number, transformer, accumulator, need_persist, 
                         dry_run, adjust_type, keep_window, **kwargs)
    
    def compute_result(self):
        # Implement the factor calculation logic here
        # This method should set self.result_df
        pass
```

### Example: Creating a Volume-Based Factor

Let's look at the structure of a volume-based factor similar to `VolumeUpMaFactor` used in the system:

```mermaid
flowchart TD
    subgraph "Volume-Based Factor Implementation"
        init["1. Initialize Factor"]
        fetchData["2. Fetch Price & Volume Data"]
        calculateMA["3. Calculate Moving Averages"]
        evaluateConditions["4. Evaluate Conditions"]
        generateSignals["5. Generate Trading Signals"]
        
        init --> fetchData
        fetchData --> calculateMA
        calculateMA --> evaluateConditions
        evaluateConditions --> generateSignals
    end
```

Sources: [src/zvt/factors/top_stocks.py:84-97]()

## Working with Transformers

Transformers are powerful components that process raw data to calculate indicators. You can either use built-in transformers or create custom ones.

### Using Built-in Transformers

```python
from zvt.factors import BullFactor
from zvt.factors.ma.ma_transformer import MacdTransformer

# Using a built-in transformer with a factor
factor = BullFactor(
    codes=['000338','601318'],
    start_timestamp='2019-01-01',
    end_timestamp='2019-06-10', 
    transformer=MacdTransformer(count_live_dead=True)
)
```

### Creating a Custom Transformer

Custom transformers must implement the `transform` method to process data:

```python
from zvt.contract.factor import Transformer

class MyCustomTransformer(Transformer):
    def __init__(self, params=None):
        super().__init__(params)
        # Initialize your parameters
    
    def transform(self, df):
        # Implement your transformation logic
        # Process the input dataframe and return the transformed dataframe
        return transformed_df
```

## Using Custom Factors in Trading Strategies

Once you've developed your custom factor, you can use it in trading strategies through the ZVT framework:

```mermaid
flowchart LR
    subgraph "Custom Factor in Trading Pipeline"
        CustomFactor["Custom Factor"]
        TargetSelector["Target Selector"]
        Trader["Trader"]
        Backtester["Backtesting Engine"]
        
        CustomFactor -->|"get_targets()"| TargetSelector
        TargetSelector -->|"selected stocks"| Trader
        Trader --> Backtester
    end
```

### Integration with Target Selection

Factors produce `result_df` with either filter results (True/False) or score results (0-1). These can be used to select trading targets:

```python
# Get targets from your factor
targets = my_factor.get_targets(timestamp='2022-01-01', target_type=TargetType.positive)

# Use in trading strategy
trader.trade_the_targets(
    due_timestamp=timestamp, 
    happen_timestamp=timestamp,
    long_selected=targets
)
```

Sources: [README.md:585-608]()

## Advanced Factor Development

### Performance Optimization

When developing custom factors that process large datasets, consider these optimization strategies:

1. Use appropriate computing_window to limit data processing
2. Implement incremental calculations where possible
3. Leverage vectorized operations with pandas and numpy
4. Use the keep_window parameter to manage memory usage

### Factor Persistence

Factors can be configured to persist their results to the database, which is useful for reusing calculations:

```python
my_factor = MyCustomFactor(
    # other parameters
    need_persist=True
)
```

### Multi-Factor Models

You can combine multiple custom factors to create more sophisticated models:

```python
from zvt.factor.composite import CompositeFactor

class MyCompositeFactor(CompositeFactor):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Initialize component factors
        
    def compute_result(self):
        # Combine results from component factors
        pass
```

## Example Implementation

Here's a simplified example of how a custom factor for volume breakout might be implemented:

```python
from zvt.contract.factor import TechnicalFactor
from zvt.domain import Stock, Stock1dHfqKdata
from zvt.contract import AdjustType
from zvt.factors.ma.ma_transformer import MaTransformer

class VolumeBreakoutFactor(TechnicalFactor):
    def __init__(self, entity_schema=Stock, entity_provider=None, entity_ids=None, 
                 exchanges=None, codes=None, the_timestamp=None, start_timestamp=None, 
                 end_timestamp=None, provider='em', level=IntervalLevel.LEVEL_1DAY, 
                 volume_windows=20, price_windows=50, volume_multiplier=3,
                 adjust_type=AdjustType.hfq, **kwargs):
        
        self.volume_windows = volume_windows
        self.price_windows = price_windows
        self.volume_multiplier = volume_multiplier
        
        transformer = MaTransformer(
            windows=[volume_windows, price_windows],
            cal_cols=['volume', 'close']
        )
        
        super().__init__(entity_schema=entity_schema, entity_provider=entity_provider,
                         entity_ids=entity_ids, exchanges=exchanges, codes=codes, 
                         the_timestamp=the_timestamp, start_timestamp=start_timestamp,
                         end_timestamp=end_timestamp, provider=provider, level=level,
                         adjust_type=adjust_type, transformer=transformer, **kwargs)
    
    def compute_result(self):
        # Get column names
        vol_ma_col = f'volume_ma{self.volume_windows}'
        price_ma_col = f'close_ma{self.price_windows}'
        
        # Define conditions for volume breakout
        s = pd.Series(index=self.factor_df.index)
        
        # Volume greater than X times its moving average
        vol_cond = self.factor_df['volume'] > self.factor_df[vol_ma_col] * self.volume_multiplier
        
        # Price above its moving average
        price_cond = self.factor_df['close'] > self.factor_df[price_ma_col]
        
        # Combined condition
        combined_cond = vol_cond & price_cond
        
        s = combined_cond
        
        self.result_df = pd.DataFrame({'filter_result': s})
```

This example demonstrates a custom factor that identifies volume breakouts by looking for stocks with:
1. Volume greater than X times its moving average
2. Price above its moving average

## Conclusion

Developing custom factors in ZVT allows you to implement your own trading strategies based on technical or fundamental analysis. The flexible architecture enables you to create complex indicators while leveraging the system's built-in data management and backtesting capabilities.

When developing custom factors, focus on:
- Clear definition of the calculation logic
- Efficient data processing
- Integration with the ZVT ecosystem
- Proper testing using the backtesting framework

By following these guidelines, you can extend ZVT's capabilities and implement your unique trading strategies.

Sources: [README.md:525-608](), [src/zvt/factors/top_stocks.py:55-100]()

---

# Page: Custom Recorder Development

# Custom Recorder Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-tests/tag/change_main_tag.http](api-tests/tag/change_main_tag.http)
- [src/zvt/contract/__init__.py](src/zvt/contract/__init__.py)
- [src/zvt/fill_project.py](src/zvt/fill_project.py)
- [src/zvt/recorders/__init__.py](src/zvt/recorders/__init__.py)
- [src/zvt/recorders/em/__init__.py](src/zvt/recorders/em/__init__.py)
- [src/zvt/recorders/em/em_api.py](src/zvt/recorders/em/em_api.py)
- [src/zvt/recorders/em/meta/__init__.py](src/zvt/recorders/em/meta/__init__.py)
- [src/zvt/recorders/em/quotes/em_kdata_recorder.py](src/zvt/recorders/em/quotes/em_kdata_recorder.py)
- [src/zvt/recorders/wb/__init__.py](src/zvt/recorders/wb/__init__.py)
- [tests/contract/test_add_provider_plugin.py](tests/contract/test_add_provider_plugin.py)
- [tests/recorders/common/test_china_stock_list_recorder.py](tests/recorders/common/test_china_stock_list_recorder.py)
- [tests/utils/test_utils.py](tests/utils/test_utils.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide for developing custom data recorders in the ZVT framework. Recorders are a fundamental component responsible for fetching financial data from various sources and storing it in the database. While ZVT includes recorders for many common data providers, you may need to create custom recorders to integrate additional data sources or specialized data types.

For information about developing custom factors, please see [Custom Factor Development](#9.2).

## Recorder System Overview

Recorders in ZVT are responsible for fetching data from external sources (like Eastmoney, JoinQuant, etc.) and inserting it into the database according to predefined schemas. The recorder system is modular, allowing for easy addition of new data sources.

### Recorder Architecture

```mermaid
classDiagram
    class "RecorderBase" {
        +run()
        +sleep()
    }
    class "TimeSeriesDataRecorder" {
        +record()
        +get_latest_saved_record()
    }
    class "FixedCycleDataRecorder" {
        +get_data_map()
        +on_finish_entity()
    }
    class "EMStockKdataRecorder" {
        +entity_schema: Stock
        +data_schema: StockKdataCommon
    }
    class "CustomRecorder" {
        +entity_schema: YourEntityType
        +data_schema: YourDataSchema
        +record()
    }
    
    RecorderBase <|-- TimeSeriesDataRecorder
    TimeSeriesDataRecorder <|-- FixedCycleDataRecorder
    FixedCycleDataRecorder <|-- EMStockKdataRecorder
    FixedCycleDataRecorder <|-- CustomRecorder
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:30-183]()

### Data Flow

```mermaid
flowchart TD
    subgraph "External Data Sources"
        A["External API"]
        B["Financial Website"]
        C["Your Data Source"]
    end

    subgraph "Recorder System"
        D["BaseRecorder"]
        E["FixedCycleDataRecorder"]
        F["Your Custom Recorder"]
    end

    subgraph "Data Storage"
        G["SQLite Database"]
        H["Entity Tables"]
        I["Data Tables"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G
    G --> H
    G --> I
```

Sources: [src/zvt/recorders/em/em_api.py:38-919](), [src/zvt/recorders/em/quotes/em_kdata_recorder.py:30-183]()

## Creating a Custom Recorder

### Understanding Base Classes

ZVT provides base recorder classes that handle most of the complexity of data fetching and storage. The main base classes are:

1. `RecorderBase` - The root class for all recorders
2. `TimeSeriesDataRecorder` - For time-series data like prices
3. `FixedCycleDataRecorder` - For data with fixed intervals (like daily, weekly data)

Most custom recorders will inherit from `FixedCycleDataRecorder` which provides a powerful framework for fetching periodic data.

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:30-183]()

### Step 1: Define Your Recorder Class

Create a new class that inherits from the appropriate base class, typically `FixedCycleDataRecorder`:

```mermaid
classDiagram
    class "FixedCycleDataRecorder" {
        +entity_provider: str
        +provider: str
        +record()
        +run()
    }
    class "YourCustomRecorder" {
        +entity_schema: YourEntityType
        +data_schema: YourDataSchema
        +entity_provider: str = "your_provider"
        +provider: str = "your_provider"
        +record()
    }
    
    FixedCycleDataRecorder <|-- YourCustomRecorder
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:30-183]()

### Step 2: Define Required Class Properties

Your custom recorder must define these key properties:

- `entity_schema`: The entity type this recorder works with (e.g., Stock, Index)
- `data_schema`: The schema for the data being recorded
- `provider`: The data provider identifier (your custom provider name)
- `entity_provider`: The provider of entity data (often the same as `provider`)

```python
class YourCustomRecorder(FixedCycleDataRecorder):
    entity_schema = YourEntityType
    data_schema = YourDataSchema
    provider = "your_provider"
    entity_provider = "your_provider"
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:118-142]()

### Step 3: Implement the Record Method

The `record` method is the heart of your custom recorder. It's responsible for:

1. Fetching data from your data source
2. Transforming the data to match your schema
3. Saving the data to the database

Here's a simplified implementation pattern:

```python
def record(self, entity, start, end, size, timestamps):
    # 1. Fetch data from your source
    df = your_api.get_data(entity_id=entity.id, start=start, end=end)
    
    # 2. Process the data if necessary
    
    # 3. Save to database
    if pd_is_not_null(df):
        df_to_db(df=df, data_schema=self.data_schema, provider=self.provider, force_update=self.force_update)
    else:
        self.logger.info(f"no data for {entity.id}")
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:85-92]()

### Step 4: Optional Customizations

#### Initialize Method

You can customize initialization parameters by overriding the `__init__` method:

```python
def __init__(
    self,
    force_update=False,
    sleeping_time=5,
    exchanges=None,
    entity_id=None,
    entity_ids=None,
    code=None,
    codes=None,
    day_data=False,
    entity_filters=None,
    ignore_failed=True,
    real_time=False,
    fix_duplicate_way="ignore",
    start_timestamp=None,
    end_timestamp=None,
    level=IntervalLevel.LEVEL_1DAY,
    kdata_use_begin_time=False,
    one_day_trading_minutes=24 * 60,
    your_custom_param=None,
) -> None:
    super().__init__(
        force_update,
        sleeping_time,
        exchanges,
        entity_id,
        entity_ids,
        code,
        codes,
        day_data,
        entity_filters,
        ignore_failed,
        real_time,
        fix_duplicate_way,
        start_timestamp,
        end_timestamp,
        level,
        kdata_use_begin_time,
        one_day_trading_minutes,
    )
    self.your_custom_param = your_custom_param
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:36-83]()

#### Entity Finishing Actions

If you need to perform additional actions after processing each entity, override the `on_finish_entity` method:

```python
def on_finish_entity(self, entity):
    # Call the parent method if needed
    super().on_finish_entity(entity)
    
    # Your custom finishing logic
    # For example, updating entity metadata
    if some_condition:
        entity.your_field = your_value
        self.entity_session.add(entity)
        self.entity_session.commit()
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:94-115](), [src/zvt/recorders/em/quotes/em_kdata_recorder.py:122-141]()

## API Integration and Data Fetching

Most custom recorders will need to fetch data from an external API. It's recommended to create a separate API module to isolate the external data fetching logic from your recorder.

### Creating an API Module

Follow these steps to create a well-structured API module:

1. Create a new file (e.g., `your_provider_api.py`)
2. Define functions to fetch different types of data
3. Handle authentication, rate limits, and errors

Example structure based on the EM API implementation:

```mermaid
flowchart TD
    A["your_provider_api.py"] --> B["get_data()"]
    A --> C["get_entities()"]
    A --> D["Utils (authentication, formatting)"]
    E["YourCustomRecorder"] --> A
```

Sources: [src/zvt/recorders/em/em_api.py:38-919]()

### API Function Pattern

When implementing your API functions, follow this general pattern:

1. Accept parameters for filtering and pagination
2. Make HTTP requests to the external API
3. Transform the response to a standardized format (typically DataFrame)
4. Handle errors and retries

Example based on EM API implementation:

```python
def get_your_data(entity_id, session=None, start_date=None, end_date=None, limit=1000):
    # Prepare request parameters
    params = {
        "entity_id": entity_id,
        "start_date": start_date,
        "end_date": end_date,
        "limit": limit
    }
    
    # Make request
    if session:
        resp = session.get(URL, params=params)
    else:
        resp = requests.get(URL, params=params)
    
    # Handle response
    if resp.status_code == 200:
        data = resp.json()
        # Transform to DataFrame
        records = []
        for item in data["items"]:
            records.append({
                "id": f"{entity_id}_{item['date']}",
                "entity_id": entity_id,
                "timestamp": to_pd_timestamp(item["date"]),
                "value1": item["value1"],
                "value2": item["value2"]
            })
        if records:
            return pd.DataFrame.from_records(records)
    return None
```

Sources: [src/zvt/recorders/em/em_api.py:313-383]()

## Data Schema Integration

To properly store the data fetched by your recorder, you need to integrate with the ZVT schema system.

### Two Approaches for Schema

1. **Use existing schemas**: If your data fits into an existing schema (like stock prices), you can use predefined schemas
2. **Create custom schemas**: For new data types, create custom schemas using the ZVT schema system

### Using Existing Schemas

For common financial data like price series, ZVT provides ready-to-use schemas:

```python
from zvt.api.kdata import get_kdata_schema
from zvt.contract import IntervalLevel, AdjustType

# Get the appropriate schema for your data
data_schema = get_kdata_schema(
    entity_type="your_entity_type",
    level=IntervalLevel.LEVEL_1DAY,
    adjust_type=AdjustType.hfq
)
```

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:62](), [src/zvt/fill_project.py:13-86]()

### Creating Custom Schemas

For unique data types, you'll need to create custom schemas:

1. Define your schema class 
2. Register it with the ZVT schema system

You can also use the schema generator for common patterns:

```python
from zvt.autocode.generator import gen_kdata_schema

gen_kdata_schema(
    pkg="your_package",
    providers=["your_provider"],
    entity_type="your_entity_type",
    levels=[IntervalLevel.LEVEL_1DAY],
    adjust_types=[None, AdjustType.hfq],
    entity_in_submodule=True,
)
```

Sources: [src/zvt/fill_project.py:13-86]()

## Example: Custom Recorder Implementation

Let's examine a complete example based on the EMStockKdataRecorder:

```mermaid
classDiagram
    class "FixedCycleDataRecorder" {
        +run()
        +record()
    }
    class "BaseEMStockKdataRecorder" {
        +entity_provider: str = "em"
        +provider: str = "em"
        +record()
        +on_finish_entity()
    }
    class "EMStockKdataRecorder" {
        +entity_schema = Stock
        +data_schema = StockKdataCommon
        +on_finish_entity()
    }
    
    FixedCycleDataRecorder <|-- BaseEMStockKdataRecorder
    BaseEMStockKdataRecorder <|-- EMStockKdataRecorder
```

The implementation consists of three key parts:

1. **Base recorder class** that handles common functionality
2. **Specific recorder implementation** for a particular entity type
3. **API functions** to fetch the actual data

Sources: [src/zvt/recorders/em/quotes/em_kdata_recorder.py:30-142]()

## Testing Your Custom Recorder

It's important to test your custom recorder to ensure it fetches and stores data correctly. Here's a recommended testing approach:

1. Create a simple test script that initializes and runs your recorder
2. Verify the data is stored correctly in the database
3. Test edge cases (empty data, error responses, etc.)

Example test pattern:

```python
def test_your_custom_recorder():
    recorder = YourCustomRecorder()
    
    try:
        recorder.run()
        # Verify data was recorded
        data = YourDataSchema.query_data(provider="your_provider")
        assert len(data) > 0
    except Exception as e:
        assert False, f"Recorder failed with error: {e}"
```

Sources: [tests/recorders/common/test_china_stock_list_recorder.py:1-15]()

## Best Practices for Custom Recorders

### 1. Error Handling

Implement robust error handling for API requests:
- Catch and log specific exceptions
- Implement retries for transient failures
- Skip problematic entities rather than failing the entire run

### 2. Performance Optimization

Consider these performance aspects:
- Use sessions for HTTP requests to reuse connections
- Implement batch processing for multiple entities
- Properly handle pagination for large datasets

### 3. Maintainability

For better maintainability:
- Separate API code from recorder logic
- Add clear logging at appropriate levels
- Document the data source and any quirks

### 4. Rate Limiting

Many APIs have rate limits:
- Implement proper waiting mechanisms
- Spread requests over time
- Use the `sleeping_time` parameter to control request frequency

Sources: [src/zvt/recorders/em/em_api.py:313-383]()

## Integration with ZVT Framework

### Register Your Provider

To make your custom recorder fully integrated:

1. Create a package structure for your provider
2. Create `__init__.py` files with proper exports
3. Register your schemas with the ZVT context

```python
# In your provider's __init__.py
from .your_custom_recorder import *

__all__ = ["YourCustomRecorder"]
```

Sources: [src/zvt/recorders/em/__init__.py:1-51](), [src/zvt/recorders/em/meta/__init__.py:1-63]()

### Import Chain

Ensure your recorders are properly imported through the ZVT import chain:

```mermaid
flowchart TD
    A["zvt/__init__.py"] --> B["zvt/recorders/__init__.py"]
    B --> C["zvt/recorders/your_provider/__init__.py"]
    C --> D["zvt/recorders/your_provider/your_custom_recorder.py"]
```

Sources: [src/zvt/recorders/__init__.py:1-122]()

## Conclusion

Developing custom recorders allows you to extend ZVT's capabilities to work with new data sources. By following the patterns established in the framework and implementing the required methods, you can seamlessly integrate additional financial data into your ZVT workflows.

For additional guidance, examine the implementation of existing recorders such as the EM (Eastmoney) recorders, which provide good examples of how to structure your code and handle various data types.