<!-- source: DeepWiki mcp.deepwiki.com · repo mementum/backtrader · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [backtrader/__init__.py](backtrader/__init__.py)
- [backtrader/broker.py](backtrader/broker.py)
- [backtrader/cerebro.py](backtrader/cerebro.py)
- [backtrader/dataseries.py](backtrader/dataseries.py)
- [backtrader/indicator.py](backtrader/indicator.py)
- [backtrader/linebuffer.py](backtrader/linebuffer.py)
- [backtrader/lineiterator.py](backtrader/lineiterator.py)
- [backtrader/lineroot.py](backtrader/lineroot.py)
- [backtrader/lineseries.py](backtrader/lineseries.py)
- [backtrader/metabase.py](backtrader/metabase.py)
- [backtrader/order.py](backtrader/order.py)
- [backtrader/signal.py](backtrader/signal.py)
- [backtrader/strategy.py](backtrader/strategy.py)
- [backtrader/trade.py](backtrader/trade.py)
- [backtrader/version.py](backtrader/version.py)
- [changelog.txt](changelog.txt)
- [pypi.sh](pypi.sh)
- [samples/stop-trading/stop-loss-approaches.py](samples/stop-trading/stop-loss-approaches.py)
- [tests/test_metaclass.py](tests/test_metaclass.py)
- [tests/test_order.py](tests/test_order.py)

</details>



This page provides an overview of the high-level architecture of the Backtrader framework, explaining the core components and how they interact to facilitate backtesting and live trading. For detailed information about specific components, please refer to their dedicated wiki pages like [Cerebro](#2.1), [Strategy](#2.2), or [Broker](#2.3).

## System Architecture Overview

Backtrader follows a modular architecture with clear separation of concerns, centered around a few key abstractions that work together to implement the backtesting and trading logic.

```mermaid
classDiagram
    direction TB
    class Cerebro {
        +run()
        +addstrategy()
        +adddata()
        +addanalyzer()
        +addobserver()
        +setbroker()
    }
    class Strategy {
        +next()
        +buy()/sell()
        +notify_order()
        +notify_trade()
    }
    class DataFeeds {
        +next()
        +get_notifications()
    }
    class LineBuffer {
        +__getitem__()
        +__setitem__()
        +forward()/backwards()
    }
    class LineIterator {
        +prenext()/next()/nextstart()
        +_minperiod
    }
    class Broker {
        +submit()
        +buy()/sell()
        +getposition()
        +getcash()/getvalue()
    }
    class Order {
        +execute()
        +isbuy()/issell()
        +Status~Submitted/Accepted/Completed~
    }
    class Trade {
        +update()
        +isclosed/isopen
    }
    class Analyzer {
        +next()
        +get_analysis()
    }
    class Observer {
        +next()
        +lines
    }
    
    Cerebro --> Strategy: runs
    Cerebro --> DataFeeds: provides data to
    Cerebro --> Broker: manages
    Cerebro --> Analyzer: evaluates
    Cerebro --> Observer: monitors
    Strategy --> Broker: places orders through
    Strategy --|> LineIterator: extends
    Observer --|> LineIterator: extends
    Analyzer --|> LineIterator: extends
    DataFeeds ..|> LineBuffer: uses for data storage
    LineIterator ..|> LineBuffer: uses for data storage
    Broker ..> Order: creates and manages
    Broker ..> Trade: tracks
```

Sources: [backtrader/cerebro.py:60-1836](), [backtrader/strategy.py:107-1161](), [backtrader/broker.py:49-168](), [backtrader/lineiterator.py:148-489](), [backtrader/linebuffer.py:50-530](), [backtrader/order.py:222-809](), [backtrader/trade.py:94-340]()

## Central Orchestration Model

At the core of Backtrader is the Cerebro class, which serves as the central orchestrator for the entire system. It coordinates all components and manages the execution flow.

```mermaid
flowchart TB
    subgraph "Cerebro"
        C["Cerebro Instance"]
        C -->|"runs"| S["Strategies"]
        C -->|"manages"| B["Broker"]
        C -->|"supplies data to"| S
        C -->|"attaches"| A["Analyzers"]
        C -->|"attaches"| O["Observers"]
        C -->|"controls"| T["Timer"]
        C -->|"runs"| R["run() method"]
        
        R -->|"1. preloads"| D["Data"]
        R -->|"2. initializes"| S
        R -->|"3. runs loop until"| E["end of data/live feed"]
        R -->|"4. returns"| Results["results"]
    end
    
    subgraph "Components"
        S -->|"uses"| I["Indicators"]
        S -->|"places"| Orders["Orders"]
        B -->|"processes"| Orders
        B -->|"manages"| P["Positions"]
        B -->|"tracks"| Cash["Cash/Value"]
        A -->|"calculates"| M["Metrics"]
        O -->|"tracks"| V["Visual elements"]
    end
```

Sources: [backtrader/cerebro.py:296-1836](), [backtrader/__init__.py:62-63]()

Cerebro instantiates and manages all system components. Using its `run()` method, it:

1. Loads and preloads data feeds
2. Initializes strategies and their indicators
3. Manages the broker which handles orders and positions
4. Coordinates analyzers and observers
5. Controls the main execution loop

Cerebro can be configured to operate in different execution modes (runonce=True/False), optimization modes, and with various parameters that affect the behavior of the entire system.

## The Line System: A Foundational Abstraction

Backtrader's most distinctive architectural feature is its line-based data structure system, which provides a consistent interface for working with time series data.

```mermaid
classDiagram
    direction TB
    
    class LineRoot {
        +_minperiod
        +__getitem__()
    }
    
    class LineSingle {
        +lines
    }
    
    class LineMultiple {
        +lines
    }
    
    class LineBuffer {
        +array
        +idx
        +__getitem__()
        +__setitem__()
        +forward()
        +backwards()
    }
    
    class LineSeries {
        +lines
        +__getattr__()
        +plotinfo
    }
    
    class LineIterator {
        +_next()
        +next()
        +prenext()
        +nextstart()
        +_clock
    }
    
    class DataSeries {
        +datetime
        +open/high/low/close
        +volume/openinterest
    }
    
    class Indicator {
        +lines
        +params
    }
    
    class Strategy {
        +next()
        +buy()/sell()
    }
    
    class Observer {
        +lines
    }
    
    LineRoot <|-- LineSingle
    LineRoot <|-- LineMultiple
    LineSingle <|-- LineBuffer
    LineMultiple <|-- LineSeries
    LineSeries <|-- DataSeries
    LineSeries <|-- LineIterator
    LineIterator <|-- Indicator
    LineIterator <|-- Strategy
    LineIterator <|-- Observer
```

Sources: [backtrader/lineroot.py:61-412](), [backtrader/linebuffer.py:50-530](), [backtrader/lineseries.py:84-290](), [backtrader/lineiterator.py:148-365](), [backtrader/dataseries.py:60-96](), [backtrader/indicator.py:90-140](), [backtrader/strategy.py:107-354]()

This line system architecture enables several key features:

1. **Consistent Data Indexing**: All time series data (prices, indicators, strategies) use a consistent indexing mechanism where `[0]` represents the current bar's value and negative indices access past values.

2. **Automated Period Management**: The system automatically keeps track of the minimum periods required for indicators to produce valid values.

3. **Vectorized Operations**: Enables mathematical operations on entire data series rather than just single values, improving performance.

4. **Synchronization**: Handles the synchronization of multiple data feeds with different timeframes.

## Data Flow Architecture

The following diagram illustrates how data flows through the Backtrader system during backtesting:

```mermaid
flowchart TD
    Data["Data Feeds"] -->|"loads data"| DF["DataFeeds"]
    DF -->|"provides to"| C["Cerebro"]
    C -->|"feeds to"| S["Strategy"]
    S -->|"calculates"| I["Indicators"]
    S -->|"generates"| O["Orders"]
    O -->|"sent to"| B["Broker"]
    B -->|"executes"| O
    B -->|"updates"| P["Positions"]
    B -->|"notifies"| S
    S -->|"updates"| A["Analyzers"]
    S -->|"updates"| OB["Observers"]
    
    subgraph "Execution Flow"
        direction TB
        Start["Start"]
        Loop["For each bar"]
        Process["Process data/indicators"]
        Strategy["Run strategy logic"]
        Orders["Process orders"]
        Notifications["Process notifications"]
        End["End"]
        
        Start --> Loop
        Loop --> Process
        Process --> Strategy
        Strategy --> Orders
        Orders --> Notifications
        Notifications --> Loop
        Loop --> End
    end
```

Sources: [backtrader/cerebro.py:883-1059](), [backtrader/lineiterator.py:259-285]()

## Execution Model: Clock-Driven Processing

Backtrader implements a clock-driven execution model where the main "clock" dictates when components process data.

```mermaid
sequenceDiagram
    participant C as Cerebro
    participant D as DataFeed
    participant I as Indicators
    participant S as Strategy
    participant B as Broker
    participant O as Observers
    participant A as Analyzers
    
    C->>D: Load data
    
    loop For each bar
        C->>D: next()
        D-->>C: new data point
        
        C->>I: _next()
        I-->>I: calculate indicators
        
        C->>S: _next()
        S->>S: next() or prenext()
        
        alt Order generated
            S->>B: submit order
            B-->>S: order notification
        end
        
        C->>O: _next()
        C->>A: _next()
    end
    
    C->>C: Calculate final results
```

Sources: [backtrader/cerebro.py:883-1059](), [backtrader/lineiterator.py:259-285](), [backtrader/strategy.py:275-380]()

This clock-driven model ensures that all components process data in a synchronized manner. The execution follows these key principles:

1. **Time Synchronization**: All components are driven by the same clock signal
2. **Period Management**: Components respect their minimum periods before producing values
3. **Staged Processing**: Processing occurs in stages (data → indicators → strategy → orders → analyzers/observers)
4. **Notification System**: Orders and trades generate notifications that flow back to strategies

## Operational Modes

Backtrader supports several operational modes that affect execution:

| Mode | Description | Configuration Parameters |
|------|-------------|--------------------------|
| **Runonce Mode** | Indicators run vectorized calculations for performance | `cerebro.runonce = True` (default) |
| **Next Mode** | Bar-by-bar processing for more flexibility | `cerebro.runonce = False` |
| **Live Mode** | Used for live trading with real-time data | `cerebro.live = True` |
| **Optimization Mode** | For parameter optimization | `cerebro.optimize()` |
| **Exact Bars Mode** | Memory optimization mode | `cerebro.exactbars = True` |
| **Cheat-on-Open/Close** | For special order timing | `cerebro.broker_coo = True` or `cerebro.broker.set_coc(True)` |

Sources: [backtrader/cerebro.py:61-226](), [backtrader/cerebro.py:242-294]()

## Extensibility Architecture

Backtrader is designed with extensibility in mind. The framework provides several mechanisms for extending functionality:

```mermaid
classDiagram
    direction TB
    
    class MetaBase {
        +__call__()
        +donew()/dopreinit()/doinit()/dopostinit()
    }
    
    class MetaParams {
        +params
    }
    
    class MetaLineRoot {
        +donew()
    }
    
    class MetaLineSeries {
        +__new__()
    }
    
    class MetaLineIterator {
        +donew()/dopreinit()/dopostinit()
    }
    
    class MetaStrategy {
        +donew()/dopreinit()/dopostinit()
    }
    
    class MetaIndicator {
        +__call__()
    }
    
    MetaBase <|-- MetaParams
    MetaParams <|-- MetaLineRoot
    MetaLineRoot <|-- MetaLineSeries
    MetaLineSeries <|-- MetaLineIterator
    MetaLineIterator <|-- MetaStrategy
    MetaLineIterator <|-- MetaIndicator
```

Sources: [backtrader/metabase.py:66-90](), [backtrader/metabase.py:203-300](), [backtrader/lineroot.py:41-59](), [backtrader/lineseries.py:305-428](), [backtrader/lineiterator.py:38-146](), [backtrader/strategy.py:43-75](), [backtrader/indicator.py:32-65]()

Key extension mechanisms include:

1. **Metaclass Hierarchy**: Metaclasses manage object creation and initialization
2. **Parameter System**: Declarative parameter system using `params` class attribute
3. **Lines System**: Declarative line definitions using `lines` class attribute
4. **Plotting System**: Declarative plotting specifications with `plotinfo` and `plotlines`
5. **Callbacks**: Various notification callbacks like `notify_order` and `notify_trade`

## Version and Compatibility

Backtrader follows a versioning scheme X.Y.Z.I where:

- X: Major version (breaking changes)
- Y: Minor version (new features)
- Z: Revision (small changes, bug fixes)
- I: Number of indicators built into the platform

The current version is 1.9.78.123 (as of the latest version in the codebase).

Sources: [backtrader/version.py:25-27](), [README.rst:160-170]()

## Core Component Relationships

The following diagram shows the key relationships between core components:

```mermaid
classDiagram
    direction TB
    
    class Cerebro {
        +run()
        +addstrategy()/adddata()
        +addanalyzer()/addobserver()
    }
    
    class Strategy {
        +next()/prenext()/nextstart()
        +buy()/sell()
        +notify_order()/notify_trade()
    }
    
    class Order {
        +Status~Created/Submitted/Accepted/Completed~
        +ExecType~Market/Limit/Stop/etc~
        +execute()
    }
    
    class Position {
        +size
        +price
        +update()
    }
    
    class Broker {
        +getcash()/getvalue()
        +getposition()
        +submit()/cancel()
        +buy()/sell()
    }
    
    class Trade {
        +size/price/value
        +commission/pnl/pnlcomm
        +update()
    }
    
    class DataSeries {
        +open/high/low/close
        +volume/openinterest
        +datetime
    }
    
    class Analyzer {
        +next()
        +get_analysis()
    }
    
    class Observer {
        +next()
        +lines
    }
    
    Cerebro -->|"runs"| Strategy
    Cerebro -->|"provides"| DataSeries
    Cerebro -->|"manages"| Broker
    
    Strategy -->|"places orders via"| Broker
    Strategy -->|"receives"| Order
    Strategy -->|"receives"| Trade
    Strategy -->|"uses"| DataSeries
    
    Broker -->|"creates"| Order
    Broker -->|"manages"| Position
    Broker -->|"tracks"| Trade
    
    Cerebro -->|"attaches"| Analyzer
    Cerebro -->|"attaches"| Observer
    
    Analyzer -->|"analyzes"| Strategy
    Observer -->|"observes"| Strategy
```

Sources: [backtrader/cerebro.py:60-294](), [backtrader/strategy.py:107-354](), [backtrader/broker.py:49-135](), [backtrader/order.py:222-328](), [backtrader/trade.py:94-147]()

## Summary

Backtrader's core architecture is built around a few fundamental concepts:

1. **Cerebro** as the central orchestrator
2. **Line-based data structures** for time series data
3. **Strategy** for implementing trading logic
4. **Broker** for order execution and position management
5. **Indicators** for technical analysis
6. **Analyzers and Observers** for performance measurement and monitoring

This modular, extensible architecture allows for a wide range of trading strategy implementations and testing scenarios while providing a consistent interface for working with time series data.

---

