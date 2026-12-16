<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 2 Core API · fetched 2026-11-12 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/advanced/index.rst](doc/advanced/index.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)
- [doc/intro.rst](doc/intro.rst)
- [doc/profession.rst](doc/profession.rst)
- [doc/quickstart.rst](doc/quickstart.rst)
- [doc/tq_trading_unit.rst](doc/tq_trading_unit.rst)
- [doc/usage/backtest.rst](doc/usage/backtest.rst)
- [doc/usage/trade.rst](doc/usage/trade.rst)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)

</details>



The Core API documentation covers the `TqApi` class, which serves as the central interface for all TqSdk operations. The `TqApi` class orchestrates market data access, trading operations, account management, and event handling within a unified programming interface.

For detailed coverage of specific functionality areas, see [TqApi Basics](#2.1), [Data Access](#2.2), [Trading Functions](#2.3), [Event Model](#2.4), and [Utility Functions](#2.5). For account system components, see [Account System](#3). For backtesting and simulation features, see [Backtesting and Simulation](#6).

## TqApi Class Architecture

The `TqApi` class inherits from `TqBaseApi` and serves as the primary orchestrator for all TqSdk functionality. It maintains network connections, manages data storage, handles authentication, and provides the programming interface for trading strategies.

### Core API System Overview

```mermaid
graph TB
    subgraph "TqApi Core"
        TqApi["TqApi<br/>Central Orchestrator"]
        TqBaseApi["TqBaseApi<br/>Base Infrastructure"]
        TqAuth["TqAuth<br/>Authentication Manager"]
        DataEntity["_data: Entity<br/>In-Memory Data Store"]
        RiskManager["_risk_manager: TqRiskManager<br/>Risk Control"]
    end
    
    subgraph "Network Layer"
        SendChan["_send_chan: TqChan<br/>Outbound Messages"]
        RecvChan["_recv_chan: TqChan<br/>Inbound Messages"]
        TqConnect["TqConnect<br/>WebSocket Handler"]
    end
    
    subgraph "Account Management"
        AccountVar["_account: UnionTradeable<br/>Trading Account"]
        TqMultiAccount["TqMultiAccount<br/>Multi-Account Support"]
        TqSim["TqSim, TqAccount, etc.<br/>Account Types"]
    end
    
    subgraph "Data Management"
        Requests["_requests: dict<br/>Active Subscriptions"]
        Serials["_serials: dict<br/>Data Series Cache"]
        Prototype["_prototype: dict<br/>Data Structure Templates"]
    end
    
    TqApi --> TqBaseApi
    TqApi --> TqAuth
    TqApi --> DataEntity
    TqApi --> RiskManager
    TqApi --> SendChan
    TqApi --> RecvChan
    TqApi --> AccountVar
    
    SendChan --> TqConnect
    RecvChan --> TqConnect
    AccountVar --> TqMultiAccount
    AccountVar --> TqSim
    
    TqApi --> Requests
    TqApi --> Serials
    TqApi --> Prototype
```

Sources: [tqsdk/api.py:92-104](), [tqsdk/api.py:244-267](), [tqsdk/api.py:51-75]()

### Key Components and Responsibilities

| Component | Type | Purpose |
|-----------|------|---------|
| `_data` | `Entity` | Central in-memory data store for quotes, klines, accounts, orders |
| `_auth` | `TqAuth` | User authentication and permission management |
| `_account` | `UnionTradeable` | Trading account interface (TqSim, TqAccount, etc.) |
| `_requests` | `dict` | Tracks active subscriptions for quotes, klines, ticks |
| `_serials` | `dict` | Caches pandas DataFrames for time series data |
| `_send_chan` | `TqChan` | Message queue for outbound WebSocket messages |
| `_recv_chan` | `TqChan` | Message queue for inbound WebSocket messages |
| `_risk_manager` | `TqRiskManager` | Local risk control and validation |

Sources: [tqsdk/api.py:244-267](), [tqsdk/api.py:51-81]()

## Functional Architecture

The `TqApi` class organizes functionality into several key areas, each handling specific aspects of quantitative trading operations.

### TqApi Functional Areas

```mermaid
graph LR
    subgraph "Market Data Functions"
        GetQuote["get_quote()<br/>get_quote_list()"]
        GetKline["get_kline_serial()<br/>get_tick_serial()"]
        GetData["get_kline_data_series()<br/>get_tick_data_series()"]
        QueryFuncs["query_quotes()<br/>query_options()"]
    end
    
    subgraph "Trading Functions"  
        InsertOrder["insert_order()"]
        CancelOrder["cancel_order()"]
        GetAccount["get_account()<br/>get_position()"]
        GetTrade["get_order()<br/>get_trade()"]
    end
    
    subgraph "Event Handling"
        WaitUpdate["wait_update()"]
        IsChanging["is_changing()"]
        RegisterUpdate["register_update_notify()"]
    end
    
    subgraph "System Functions"
        Close["close()"]
        Copy["copy()"]
        CreateTask["create_task()"]
    end
    
    subgraph "Data Storage"
        DataEntity["_data: Entity"]
        RequestsDict["_requests: dict"]
        SerialsDict["_serials: dict"]
    end
    
    GetQuote --> DataEntity
    GetKline --> SerialsDict
    InsertOrder --> RequestsDict
    WaitUpdate --> DataEntity
    
    GetQuote -.-> WaitUpdate
    InsertOrder -.-> IsChanging
    GetKline -.-> RegisterUpdate
```

Sources: [tqsdk/api.py:371-436](), [tqsdk/api.py:592-831](), [tqsdk/api.py:1081-1205](), [tqsdk/api.py:1757-1820]()

## Data Flow and Message Processing

The `TqApi` class implements an event-driven architecture where data flows through WebSocket connections, gets processed and stored in the central data entity, and triggers updates that user code can respond to.

### TqApi Data Flow

```mermaid
sequenceDiagram
    participant User as "User Strategy"
    participant TqApi as "TqApi"
    participant SendChan as "_send_chan"
    participant TqConnect as "TqConnect"
    participant RecvChan as "_recv_chan"
    participant DataEntity as "_data: Entity"
    
    User->>TqApi: get_quote("SHFE.cu2401")
    TqApi->>SendChan: subscribe_quote message
    SendChan->>TqConnect: WebSocket send
    TqConnect->>RecvChan: Market data received
    RecvChan->>TqApi: Process incoming data
    TqApi->>DataEntity: Update quote data
    
    User->>TqApi: wait_update()
    TqApi->>DataEntity: Check for changes
    DataEntity->>TqApi: Changes detected
    TqApi->>User: Return from wait_update()
    
    User->>TqApi: is_changing(quote)
    TqApi->>User: True/False based on diffs
```

Sources: [tqsdk/api.py:371-436](), [tqsdk/api.py:1757-1820](), [tqsdk/connect.py:91-147]()

## Initialization and Lifecycle

The `TqApi` initialization process sets up all necessary components and establishes connections before becoming ready for user operations.

### TqApi Initialization Flow

```mermaid
graph TD
    Init["TqApi.__init__()"] --> ValidateParams["Validate Parameters<br/>auth, account, backtest"]
    ValidateParams --> SetupLogger["Setup Logging<br/>debug, disable_print"]
    SetupLogger --> CreateLoop["Create Event Loop<br/>TqBaseApi.__init__()"]
    CreateLoop --> InitComponents["Initialize Components<br/>_data, _requests, _serials"]
    InitComponents --> SetupConnection["_setup_connection()<br/>WebSocket, channels"]
    SetupConnection --> WaitInit["Wait for Initial Data<br/>mdhis_more_data, trade_more_data"]
    WaitInit --> Ready["TqApi Ready for Use"]
    
    Ready --> WaitUpdate["wait_update() calls"]
    Ready --> GetQuote["get_quote() calls"]
    Ready --> InsertOrder["insert_order() calls"]
    
    Ready --> Close["close() called"]
    Close --> Cleanup["Release Resources<br/>Cancel tasks, close connections"]
```

Sources: [tqsdk/api.py:99-104](), [tqsdk/api.py:244-267](), [tqsdk/api.py:285-302]()

## Key Interface Methods

The `TqApi` class exposes its functionality through well-defined method categories, each serving specific use cases in quantitative trading strategies.

### Primary Interface Methods

| Category | Methods | Purpose |
|----------|---------|---------|
| **Market Data** | `get_quote()`, `get_quote_list()` | Real-time market data access |
| **Time Series** | `get_kline_serial()`, `get_tick_serial()` | Historical and streaming data series |
| **Trading** | `insert_order()`, `cancel_order()` | Order management and execution |
| **Account Data** | `get_account()`, `get_position()`, `get_order()`, `get_trade()` | Trading state information |
| **Event Loop** | `wait_update()`, `is_changing()` | Event-driven programming support |
| **Queries** | `query_quotes()`, `query_options()`, `query_edb_data()` | Instrument and non-price data discovery |

Sources: [tqsdk/api.py:371-491](), [tqsdk/api.py:592-831](), [tqsdk/api.py:1081-1205](), [tqsdk/api.py:1757-1820](), [tqsdk/api.py:20-22]()

## Error Handling and Resource Management

The `TqApi` class implements comprehensive error handling and automatic resource management to ensure robust operation in production trading environments.

### Resource Management Pattern

```mermaid
graph LR
    subgraph "Automatic Management"
        TaskTracking["Task Tracking<br/>create_task()"]
        ChannelCleanup["Channel Cleanup<br/>TqChan management"]
        ConnectionMgmt["Connection Management<br/>WebSocket lifecycle"]
    end
    
    subgraph "Error Recovery"
        ReconnectTimer["ReconnectTimer<br/>Exponential backoff"]
        DataValidation["Data Validation<br/>_prototype checking"]
        RiskChecks["Risk Validation<br/>_risk_manager"]
    end
    
    subgraph "User Interface"
        ContextManager["with TqApi() as api:<br/>Context manager support"]
        ExplicitClose["api.close()<br/>Explicit cleanup"]
        ExceptionHandling["Exception propagation<br/>Timeout, network errors"]
    end
    
    ContextManager --> TaskTracking
    ExplicitClose --> ChannelCleanup
    ReconnectTimer --> ConnectionMgmt
    DataValidation --> RiskChecks
```

Sources: [tqsdk/api.py:331-368](), [tqsdk/connect.py:50-60](), [tqsdk/connect.py:148-178]()

The `TqApi` class serves as the cornerstone of the TqSdk framework, providing a unified, event-driven interface that abstracts the complexities of market data access, order management, and real-time data processing while maintaining the flexibility needed for sophisticated quantitative trading strategies.

---

