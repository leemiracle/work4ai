<!-- source: DeepWiki mcp.deepwiki.com · repo zvtvz/zvt · page 6 Trading System · fetched 2026-11-12 -->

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

