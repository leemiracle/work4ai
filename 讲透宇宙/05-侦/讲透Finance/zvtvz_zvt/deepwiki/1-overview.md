<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · page 1 Overview · fetched 2026-11-12 -->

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

