<!-- source: DeepWiki mcp.deepwiki.com · repo vnpy/vnpy · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vnpy/event/engine.py](vnpy/event/engine.py)
- [vnpy/rpc/client.py](vnpy/rpc/client.py)
- [vnpy/rpc/common.py](vnpy/rpc/common.py)
- [vnpy/rpc/server.py](vnpy/rpc/server.py)
- [vnpy/trader/app.py](vnpy/trader/app.py)
- [vnpy/trader/engine.py](vnpy/trader/engine.py)
- [vnpy/trader/gateway.py](vnpy/trader/gateway.py)
- [vnpy/trader/object.py](vnpy/trader/object.py)

</details>



This document covers VeighNa's core architectural components and their interactions, providing a high-level overview of the central orchestration system, event-driven communication backbone, core engines, data structures, and user interface framework. 

For detailed explorations of each subsystem, refer to the respective child pages linked throughout this document.

## Central Orchestrator: MainEngine

The `MainEngine` class serves as the primary coordinator for the entire VeighNa platform [vnpy/trader/engine.py:89-92](). It manages all registered gateways, engines, and applications, and provides a unified interface for system operations like order routing and market data subscription. Upon instantiation, it initializes the `EventEngine` and built-in system engines [vnpy/trader/engine.py:94-110]().

Title: MainEngine Architecture and Component Registration
```mermaid
graph TB
    subgraph "MainEngine [vnpy/trader/engine.py:89-196]"
        ME["MainEngine"]
        ME --> GWM["Gateway Management<br/>add_gateway()"]
        ME --> EM["Engine Management<br/>add_engine()"]
        ME --> AM["App Management<br/>add_app()"]
        ME --> TF["Trading Functions<br/>send_order()<br/>cancel_order()<br/>subscribe()"]
        ME --> QF["Query Functions<br/>get_tick()<br/>get_order()<br/>get_position()"]
    end
    
    subgraph "Managed Components"
        GW["BaseGateway [vnpy/trader/gateway.py:37-279]<br/>Instances"]
        ENG["BaseEngine [vnpy/trader/engine.py:63-88]<br/>Instances"]
        APP["BaseApp [vnpy/trader/app.py:14-26]<br/>Instances"]
    end
    
    GWM --> GW
    EM --> ENG
    AM --> APP
```

For complete details on system orchestration, see [MainEngine and System Orchestration](#2.2).

Sources: [vnpy/trader/engine.py:89-196](), [vnpy/trader/gateway.py:37-278](), [vnpy/trader/app.py:14-25]()

## Event-Driven Communication: EventEngine

VeighNa uses a publish-subscribe event system for all inter-component communication [vnpy/event/engine.py:35-42](). The `EventEngine` serves as the message broker, enabling loose coupling between components by running a dedicated background thread for event dispatching and another for timer generation [vnpy/event/engine.py:51-54]().

Title: EventEngine Publish-Subscribe Flow
```mermaid
graph LR
    subgraph "Event Publishers"
        GW["BaseGateway"]
        ENG["Engines"]
        UI["UI Components"]
    end
    
    subgraph "EventEngine Core [vnpy/event/engine.py:35-148]"
        EE["EventEngine<br/>put()<br/>register()"]
        EQ["_queue: Queue"]
        ED["_process()"]
    end
    
    subgraph "Event Subscribers"
        OMS["OmsEngine"]
        LOG["LogEngine"]
        MON["Monitors"]
        STRAT["Strategy Engines"]
    end
    
    subgraph "Event Types [vnpy/trader/event]"
        ET["EVENT_TICK<br/>EVENT_ORDER<br/>EVENT_TRADE<br/>EVENT_POSITION<br/>EVENT_ACCOUNT<br/>EVENT_CONTRACT<br/>EVENT_LOG"]
    end
    
    GW --> EE
    ENG --> EE
    UI --> EE
    
    EE --> EQ
    EQ --> ED
    ED --> OMS
    ED --> LOG
    ED --> MON
    ED --> STRAT
    
    ET -.-> EE
```

For details on event types, timers, and asynchronous workflows, see [Event-Driven Architecture](#2.1).

Sources: [vnpy/event/engine.py:35-147](), [vnpy/trader/engine.py:89-186](), [vnpy/trader/gateway.py:37-165]()

## State Management and Core Engines

The platform relies on several built-in engines instantiated by `MainEngine`:
- **OmsEngine**: Manages trading entity states (`TickData`, `OrderData`, `TradeData`, `PositionData`, `AccountData`, `ContractData`), tracks active orders, and provides query APIs [vnpy/trader/engine.py:155-174]().
- **LogEngine & Notification Engines**: Handles `EVENT_LOG` events and pushes alerts via email or WeChat [vnpy/trader/engine.py:153-177]().

For details, see [OmsEngine and State Management](#2.3).

Sources: [vnpy/trader/engine.py:89-196]()

## Data Structures and Constants

VeighNa defines a comprehensive set of dataclasses inheriting from `BaseData` [vnpy/trader/object.py:17-255]() and enumerations (such as `Direction`, `Offset`, `Exchange`, `Status`, and `Interval`) [vnpy/trader/object.py:8]() to standardize market and trading entities across different gateways.

Title: Core Data Object Hierarchy
```mermaid
graph TB
    subgraph "Data Object Hierarchy [vnpy/trader/object.py:17-255]"
        BD["BaseData<br/>gateway_name: str"]
        BD --> TD["TickData<br/>Market data snapshot"]
        BD --> BAR["BarData<br/>OHLCV candlestick"]
        BD --> OD["OrderData<br/>Order information"]
        BD --> TRD["TradeData<br/>Fill information"]
        BD --> PD["PositionData<br/>Position holding"]
        BD --> AD["AccountData<br/>Account balance"]
        BD --> CD["ContractData<br/>Instrument details"]
    end
    
    subgraph "Auto-Generated Identifiers"
        VS["vt_symbol<br/>symbol.exchange"]
        VT["vt_orderid<br/>gateway.orderid"]
        VTR["vt_tradeid<br/>gateway.tradeid"]
        VP["vt_positionid<br/>gateway.symbol.direction"]
    end
    
    TD --> VS
    OD --> VT
    TRD --> VTR
    PD --> VP
```

For a complete reference guide on data structures and constants, see [Data Structures and Constants](#2.4).

Sources: [vnpy/trader/object.py:1-255]()

## Gateway System

The `BaseGateway` abstract class defines the standard interface for connecting to external brokerages and exchanges [vnpy/trader/gateway.py:37-278](). Gateways manage the connection lifecycle, handle subscription requests (`SubscribeRequest`), route order execution requests (`OrderRequest`, `CancelRequest`), and translate incoming data into standardized events [vnpy/trader/gateway.py:92-165]().

For details on gateway integration and connection patterns, see [Gateway System](#2.5).

Sources: [vnpy/trader/gateway.py:37-278]()

## User Interface Components

Built on PySide6, VeighNa provides a modular desktop user interface anchored by `MainWindow` and complemented by monitor widgets (`BaseMonitor`), trading widgets, and dialogs. These components bind directly to the `EventEngine` to reflect real-time updates without polling.

For details, see [User Interface Components](#2.6).

Sources: [vnpy/trader/engine.py:89-196]()

## Data Processing Utilities

For strategy development and quantitative analysis, VeighNa provides robust utility classes:
- **BarGenerator**: Aggregates tick data into multi-timeframe candlestick bars (`BarData`) [vnpy/trader/utility.py:166-203]().
- **ArrayManager**: Maintains historical price arrays and integrates with TA-Lib for technical indicator calculations [vnpy/trader/utility.py:614-650]().

For details, see [Data Processing Utilities](#2.7).

Sources: [vnpy/trader/utility.py:166-650]()

---

