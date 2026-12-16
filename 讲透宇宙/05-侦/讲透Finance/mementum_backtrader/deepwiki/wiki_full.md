# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.rst](README.rst)
- [backtrader/__init__.py](backtrader/__init__.py)
- [backtrader/broker.py](backtrader/broker.py)
- [backtrader/cerebro.py](backtrader/cerebro.py)
- [backtrader/order.py](backtrader/order.py)
- [backtrader/plot/__init__.py](backtrader/plot/__init__.py)
- [backtrader/signal.py](backtrader/signal.py)
- [backtrader/strategy.py](backtrader/strategy.py)
- [backtrader/trade.py](backtrader/trade.py)
- [backtrader/version.py](backtrader/version.py)
- [changelog.txt](changelog.txt)
- [pypi.sh](pypi.sh)
- [samples/stop-trading/stop-loss-approaches.py](samples/stop-trading/stop-loss-approaches.py)
- [setup.py](setup.py)
- [tests/test_order.py](tests/test_order.py)

</details>



Backtrader is a feature-rich Python framework for developing, testing, and executing financial trading strategies. It provides a complete environment for backtesting strategies against historical data, optimizing parameters, and running strategies in live trading environments.

This wiki covers the key components, architecture, and features of the Backtrader framework. For detailed information about specific subsystems, refer to the respective wiki pages like [Core Architecture](#2), [Data Handling System](#3), or [Technical Indicators](#4).

## Framework Purpose

Backtrader allows traders and developers to:
- Develop and test trading strategies against historical market data
- Perform strategy optimization through parameter variations
- Execute strategies in real-time with live market data
- Analyze trading performance with built-in metrics
- Visualize results with customizable plots

The framework supports both backtesting on historical data and live trading through various broker integrations.

Sources: [README.rst:69-101](backtrader/README.rst:69-101), [backtrader/version.py](backtrader/version.py)

## Core Components

```mermaid
classDiagram
    direction TB
    Cerebro --> Strategy: "runs"
    Cerebro --> DataFeed: "provides data to"
    Cerebro --> Broker: "manages"
    Cerebro --> Analyzer: "evaluates"
    Cerebro --> Observer: "monitors"
    Strategy --> Indicator: "uses"
    Strategy --> Broker: "places orders through"
    DataFeed --> LineBuffer: "stores data in"
    Indicator --> LineBuffer: "stores results in"
    Observer --> LineBuffer: "stores observations in"
    
    class Cerebro {
        +run()
        +plot()
        +addstrategy()
        +adddata()
        +addanalyzer()
        +addobserver()
        +setbroker()
    }
    
    class Strategy {
        +next()
        +buy()
        +sell()
        +notify_order()
        +notify_trade()
    }
    
    class DataFeed {
        +start()
        +_load()
        +next()
    }
    
    class Broker {
        +buy()
        +sell()
        +getcash()
        +getvalue()
        +getposition()
    }
    
    class LineBuffer {
        +__getitem__()
        +__setitem__()
        +forward()
        +backwards()
    }
    
    class Indicator {
        +next()
        +lines
    }
    
    class Observer {
        +next()
        +lines
    }
    
    class Analyzer {
        +start()
        +stop()
        +get_analysis()
    }
```

The main components of Backtrader include:

1. **Cerebro**: The central orchestrator that manages the entire backtesting or live trading process. It connects all other components and controls execution flow.

2. **Strategy**: Contains the trading logic defined by the user. Strategies analyze data and indicators to determine when to enter or exit positions.

3. **Data Feed**: Provides market data (prices, volume, etc.) from various sources like CSV files, databases, or live feeds from brokers.

4. **Broker**: Simulates or connects to real brokers for order execution. Handles order management, position tracking, and cash calculations.

5. **Indicator**: Technical analysis tools that transform raw data into trading signals or visualization aids.

6. **Analyzer**: Evaluates strategy performance with metrics like Sharpe ratio, returns, drawdowns, etc.

7. **Observer**: Monitors and records the state of the system during execution (e.g., cash levels, equity value, trades).

8. **Line Buffer**: Core data structure that handles time-series data storage and access throughout the system.

Sources: [backtrader/cerebro.py:60-294](backtrader/cerebro.py:60-294), [backtrader/strategy.py:107-168](backtrader/strategy.py:107-168), [backtrader/broker.py:49-167](backtrader/broker.py:49-167)

## Data Flow Architecture

```mermaid
flowchart TD
    subgraph "Data Sources"
        CSV["CSV Files"]
        Yahoo["Yahoo Finance"]
        Oanda["Oanda API"]
        IB["Interactive Brokers"]
        Others["Other Sources"]
    end
    
    subgraph "Data Processing"
        Feed["Data Feed"]
        Filter["Filters"]
        Resample["Resampler"]
        Replay["Replayer"]
    end
    
    subgraph "Core Engine"
        Cerebro["Cerebro"]
        DataSeries["DataSeries"]
        Strategy["Strategy"]
        Broker["Broker"]
    end
    
    subgraph "Analysis & Output"
        Indicators["Indicators"]
        Observers["Observers"]
        Analyzers["Analyzers"]
        Plot["Plot"]
        Writer["Writer"]
    end
    
    CSV --> Feed
    Yahoo --> Feed
    Oanda --> Feed
    IB --> Feed
    Others --> Feed
    
    Feed --> Filter
    Filter --> Resample
    Filter --> Replay
    Resample --> DataSeries
    Replay --> DataSeries
    Filter --> DataSeries
    
    DataSeries --> Cerebro
    Cerebro --> Strategy
    Strategy --> Indicators
    Strategy --> Broker
    
    Broker --> Observers
    Strategy --> Analyzers
    DataSeries --> Plot
    Indicators --> Plot
    Observers --> Plot
    Analyzers --> Writer
```

The diagram above illustrates how data flows through the Backtrader system:

1. **Data sources** provide market information through various data feeds
2. **Data processing** components transform and prepare the data (filtering, resampling)
3. The **core engine** (Cerebro) coordinates the interaction between data, strategy, and broker
4. **Analysis and output** components evaluate performance and generate visualizations

Sources: [backtrader/__init__.py:30-91](backtrader/__init__.py:30-91), [backtrader/cerebro.py:752-775](backtrader/cerebro.py:752-775)

## Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Cerebro
    participant DataFeed
    participant Strategy
    participant Broker
    participant Analyzers
    
    User->>Cerebro: create
    User->>Cerebro: adddata(DataFeed)
    User->>Cerebro: addstrategy(Strategy)
    User->>Cerebro: addanalyzer(Analyzer)
    User->>Cerebro: run()
    
    Cerebro->>DataFeed: preload()
    DataFeed-->>Cerebro: data loaded
    
    Cerebro->>Strategy: start()
    
    loop For each bar
        Cerebro->>DataFeed: next()
        DataFeed-->>Cerebro: new bar
        Cerebro->>Strategy: next()
        Strategy->>Broker: buy()/sell()
        Broker->>Strategy: notify_order()
        Broker->>Strategy: notify_trade()
    end
    
    Cerebro->>Strategy: stop()
    Cerebro->>Analyzers: get_analysis()
    Analyzers-->>Cerebro: results
    Cerebro-->>User: return results
    
    User->>Cerebro: plot()
    Cerebro->>User: display charts
```

The sequence diagram above shows how a typical backtest executes:

1. The user creates a Cerebro instance and adds components (data, strategy, analyzers)
2. Cerebro loads the data and initializes the strategy
3. For each bar of data, Cerebro calls the strategy's `next()` method
4. The strategy analyzes data and may place orders through the broker
5. The broker executes orders and notifies the strategy
6. After all data is processed, Cerebro collects results from analyzers
7. The user can then plot the results or process them further

Sources: [backtrader/cerebro.py:1574-1662](backtrader/cerebro.py:1574-1662), [backtrader/strategy.py:346-353](backtrader/strategy.py:346-353)

## Order Types and Handling

Backtrader supports a variety of order types for both backtesting and live trading:

| Order Type | Description | Class Constant |
|------------|-------------|----------------|
| Market | Execute at next available price | Order.Market |
| Limit | Execute at specified price or better | Order.Limit |
| Stop | Trigger when price reaches stop price | Order.Stop |
| StopLimit | Combination of Stop and Limit | Order.StopLimit |
| Close | Execute at session closing price | Order.Close |
| StopTrail | Stop that trails the price by amount/percent | Order.StopTrail |
| StopTrailLimit | Combination of StopTrail and Limit | Order.StopTrailLimit |
| OCO | One-Cancels-Other orders | (Parameter) |
| Bracket | Set of entry, target and stop orders | (Method) |

The broker component handles order execution according to the order type and current market conditions.

Sources: [backtrader/order.py:242-245](backtrader/order.py:242-245), [samples/stop-trading/stop-loss-approaches.py](samples/stop-trading/stop-loss-approaches.py)

## System Features

Key features that make Backtrader a powerful trading platform:

1. **Multiple Data Feeds**: Support for various data sources and the ability to use multiple data feeds simultaneously.

2. **Line-based Data Management**: Efficient handling of time series data through a specialized line-based system.

3. **Rich Indicator Library**: Over 100 built-in technical indicators with support for custom indicators.

4. **Strategy Development**: Flexible framework for creating and testing trading strategies.

5. **Performance Analysis**: Comprehensive tools for analyzing trading performance.

6. **Visualization**: Built-in plotting capabilities for strategies, indicators, and results.

7. **Optimization**: Parameter optimization through parallel processing.

8. **Live Trading**: Integration with brokers for real-time trading.

9. **Customization**: Extensible architecture that allows for customization at various levels.

Sources: [README.rst:66-101](README.rst:66-101), [changelog.txt:1-50](changelog.txt:1-50)

## System Requirements and Installation

Backtrader supports:

- Python 3.2 and above
- Optional dependency on matplotlib (version 1.4.1 or higher) for plotting capabilities
- Additional dependencies for specific functionality:
  - IbPy for Interactive Brokers integration
  - oandapy for Oanda integration
  - pytz for timezone support
  - pandas/blaze for additional data handling

Installation:
```
pip install backtrader           # Basic installation
pip install backtrader[plotting] # With plotting support
```

Sources: [README.rst:118-153](README.rst:118-153), [setup.py:43-137](setup.py:43-137)

## Version Information

Backtrader uses a version numbering scheme: X.Y.Z.I
- X: Major version number (changes for significant alterations)
- Y: Minor version number (new features or API changes)
- Z: Revision number (documentation updates, small changes, bug fixes)
- I: Number of indicators built into the platform

The current version is defined in the version.py file.

Sources: [README.rst:159-170](README.rst:159-170), [backtrader/version.py:25-27](backtrader/version.py:25-27)

---

# Page: Core Architecture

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

# Page: Cerebro

# Cerebro

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [backtrader/__init__.py](backtrader/__init__.py)
- [backtrader/broker.py](backtrader/broker.py)
- [backtrader/cerebro.py](backtrader/cerebro.py)
- [backtrader/order.py](backtrader/order.py)
- [backtrader/signal.py](backtrader/signal.py)
- [backtrader/strategy.py](backtrader/strategy.py)
- [backtrader/trade.py](backtrader/trade.py)
- [backtrader/version.py](backtrader/version.py)
- [changelog.txt](changelog.txt)
- [pypi.sh](pypi.sh)
- [samples/stop-trading/stop-loss-approaches.py](samples/stop-trading/stop-loss-approaches.py)
- [tests/test_order.py](tests/test_order.py)

</details>



Cerebro is the central orchestrator of the Backtrader framework, responsible for coordinating backtesting, optimization, and live trading workflows. It manages data feeds, strategies, brokers, analyzers, observers, and other components essential to the trading system.

For information about creating strategies, see [Strategy](#2.2).
For information about data handling, see [Data Handling System](#3).

## Overview

Cerebro's primary responsibilities include:

1. **Component Management**: Adding and orchestrating various components like data feeds, strategies, analyzers, observers, etc.
2. **Execution Control**: Managing the execution flow of backtesting or live trading
3. **Memory Optimization**: Providing mechanisms for optimizing memory usage
4. **Plotting and Reporting**: Coordinating visualization and reporting of results
5. **Optimization Support**: Facilitating parameter optimization with parallelization

The name "Cerebro" (Spanish for "brain") reflects its role as the thinking center of the entire system, making decisions about when and how to execute different parts of the trading workflow.

Sources: [backtrader/cerebro.py:60-294]()), [backtrader/__init__.py:62-62]()

## Architecture

### Component Relationships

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
        +plot()
    }
    
    class Strategy {
        +next()
        +buy()
        +sell()
        +notify_order()
        +notify_trade()
    }
    
    class DataFeed {
        +start()
        +_load()
        +next()
    }
    
    class Broker {
        +buy()
        +sell()
        +getcash()
        +getvalue()
        +getposition()
    }
    
    class Analyzer {
        +start()
        +stop()
        +get_analysis()
    }
    
    class Observer {
        +next()
        +plot()
    }
    
    class Writer {
        +start()
        +stop()
        +write()
    }
    
    class Sizer {
        +_getsizing()
    }
    
    Cerebro --> Strategy: runs
    Cerebro --> DataFeed: provides data to
    Cerebro --> Broker: manages
    Cerebro --> Analyzer: evaluates
    Cerebro --> Observer: monitors
    Cerebro --> Writer: outputs
    Cerebro --> Sizer: sizes orders
    
    Strategy --> Broker: places orders through
    Strategy --> DataFeed: receives data from
```

Sources: [backtrader/cerebro.py:296-626]()), [backtrader/strategy.py:107-117]()

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Cerebro
    participant DataFeed
    participant Strategy
    participant Broker
    participant Analyzers
    
    User->>Cerebro: create
    User->>Cerebro: adddata(DataFeed)
    User->>Cerebro: addstrategy(Strategy)
    User->>Cerebro: addanalyzer(Analyzer)
    User->>Cerebro: run()
    
    Cerebro->>DataFeed: preload()
    DataFeed-->>Cerebro: data loaded
    
    Cerebro->>Strategy: _start()
    Strategy->>Strategy: start()
    
    loop For each bar
        Cerebro->>DataFeed: next()
        DataFeed-->>Cerebro: new bar
        Cerebro->>Strategy: next()
        Strategy->>Broker: buy()/sell()
        Broker->>Strategy: notify_order()
        Broker->>Strategy: notify_trade()
    end
    
    Cerebro->>Strategy: _stop()
    Strategy->>Strategy: stop()
    Cerebro->>Analyzers: get_analysis()
    Analyzers-->>Cerebro: results
    Cerebro-->>User: return results
    
    User->>Cerebro: plot()
    Cerebro->>User: display charts
```

Sources: [backtrader/cerebro.py:1527-1804]()), [backtrader/strategy.py:483-493]()

## Key Components

### Internal Data Structures

Cerebro maintains various internal collections to manage the components of the backtesting system:

- `stores`: List of store instances for data/broker connections
- `feeds`: List of feed instances
- `datas`: List of data instances
- `datasbyname`: Dictionary of data instances by name
- `strats`: List of strategy instances
- `observers`: List of observer instances
- `analyzers`: List of analyzer instances
- `indicators`: List of indicator instances
- `sizers`: Dictionary of sizer instances
- `writers`: List of writer instances

Sources: [backtrader/cerebro.py:296-317]()

### Broker

Cerebro creates and manages a broker instance responsible for executing orders and managing cash and positions. By default, it uses `BackBroker`, but can be replaced with custom brokers.

```python
# Default broker creation in Cerebro
self._broker = BackBroker()
self._broker.cerebro = self
```

Sources: [backtrader/cerebro.py:320-321]()), [backtrader/broker.py:49-168]()

## Key Parameters

Cerebro offers extensive configuration through parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `preload` | `True` | Whether to preload data feeds |
| `runonce` | `True` | Run indicators in vectorized mode for speed |
| `live` | `False` | Run in live mode |
| `maxcpus` | `None` | Maximum cores for optimization (None = all available) |
| `stdstats` | `True` | Add default observers (Broker, Trades, BuySell) |
| `exactbars` | `False` | Memory saving scheme |
| `objcache` | `False` | Cache line objects to reduce memory usage |
| `writer` | `False` | Add default writer to stdout |
| `tradehistory` | `False` | Log update events in trades |
| `optreturn` | `True` | Return lightweight objects during optimization |
| `tz` | `None` | Global timezone for strategies |
| `cheat_on_open` | `False` | Allow strategies to act on open prices before broker |

Sources: [backtrader/cerebro.py:61-272]()), [backtrader/cerebro.py:274-294]()

## Adding Components

### Data Feeds

Cerebro supports multiple data feeds which can be added using the `adddata` method:

```python
def adddata(self, data, name=None):
    '''
    Adds a ``Data Feed`` instance to the mix.

    If ``name`` is not None it will be put into ``data._name`` which is
    meant for decoration/plotting purposes.
    '''
    if name is not None:
        data._name = name

    data._id = next(self._dataid)
    data.setenvironment(self)

    self.datas.append(data)
    self.datasbyname[data._name] = data
    feed = data.getfeed()
    if feed and feed not in self.feeds:
        self.feeds.append(feed)

    if data.islive():
        self._dolive = True

    return data
```

Sources: [backtrader/cerebro.py:752-770]()

### Strategies

Strategies define the trading logic and are added using the `addstrategy` method:

```python
def addstrategy(self, strategy, *args, **kwargs):
    '''
    Adds a ``Strategy`` class to the mix.
    
    Arguments:
      - ``strategy``: The strategy class to add
      
      - ``*args``, ``**kwargs``: additional arguments for the strategy
    '''
    self.strats.append((strategy, args, kwargs))
    return len(self.strats) - 1  # position in the strategy array
```

Sources: [backtrader/cerebro.py:1322-1337]()

### Observers and Analyzers

Observers monitor the system during execution and are added using `addobserver`:

```python
def addobserver(self, obscls, *args, **kwargs):
    '''
    Adds an ``Observer`` class to the mix. Instantiation will be done at
    ``run`` time
    '''
    self.observers.append((False, obscls, args, kwargs))
```

Analyzers calculate performance metrics and are added using `addanalyzer`:

```python
def addanalyzer(self, ancls, *args, **kwargs):
    '''
    Adds an ``Analyzer`` class to the mix. Instantiation will be done at
    ``run`` time
    '''
    self.analyzers.append((ancls, args, kwargs))
```

Sources: [backtrader/cerebro.py:650-668]()), [backtrader/cerebro.py:643-648]()

## Running Backtests and Optimizations

### Basic Execution

Cerebro's `run` method is the main entry point for executing backtests:

```python
def run(self, **kwargs):
    '''The core method to perform backtesting. Any ``kwargs`` passed to it will
    affect the value of the standard parameters ``Cerebro`` was instantiated
    with.

    If ``cerebro`` has not datas the method will immediately bail out.

    Returns:
        A list containing instances of the Strategy classes added with
        ``addstrategy``
    '''
    # ...
    return self.runstrategies(stdstats=self.p.stdstats, **kwargs)
```

Sources: [backtrader/cerebro.py:1527-1542]()

### Optimization

Cerebro supports parameter optimization with optional parallelization:

```python
def optstrategy(self, strategy, *args, **kwargs):
    '''
    Adds a ``Strategy`` class to the mix for optimization. Instantiation will be
    done at ``run`` time.

    Arguments:
      - ``strategy``: The strategy class to add

      - ``*args``, ``**kwargs``: additional arguments for the strategy

    Returns:
      A list containing the position in the strategy array and a reference to
      the name of the parameter
    '''
    # ...
```

Sources: [backtrader/cerebro.py:1338-1373]()

### Optimization Execution Flow

```mermaid
flowchart TD
    A["User: Create Cerebro"] --> B["User: Add Data"]
    B --> C["User: Add Strategy with Parameters to Optimize"]
    C --> D["User: Run Optimization"]
    D --> E["Cerebro: Create Parameter Combinations"]
    E --> F["Cerebro: Split Work among CPUs"]
    
    subgraph Optimization["Parallel Optimization"]
        G1["Worker Process 1: Run Parameter Set 1"] 
        G2["Worker Process 2: Run Parameter Set 2"]
        G3["Worker Process N: Run Parameter Set N"]
    end
    
    F --> Optimization
    Optimization --> H["Cerebro: Collect Results"]
    H --> I["User: Analyze Optimization Results"]
```

Sources: [backtrader/cerebro.py:1835-1917]()), [backtrader/cerebro.py:1918-2157]()

## Additional Features

### Timers

Cerebro provides a timer mechanism for scheduling callbacks:

```python
def add_timer(self, when,
              offset=datetime.timedelta(), repeat=datetime.timedelta(),
              weekdays=[], weekcarry=False,
              monthdays=[], monthcarry=True,
              allow=None,
              tzdata=None, strats=False, cheat=False,
              *args, **kwargs):
    '''
    Schedules a timer to invoke ``notify_timer``
    '''
    # ...
```

Sources: [backtrader/cerebro.py:446-543]()

### Trading Calendars

Trading calendars can be added to control which days are considered trading days:

```python
def addcalendar(self, cal):
    '''Adds a global trading calendar to the system. Individual data feeds
    may have separate calendars which override the global one

    ``cal`` can be an instance of ``TradingCalendar`` a string or an
    instance of ``pandas_market_calendars``. A string will be will be
    instantiated as a ``PandasMarketCalendar`` (which needs the module
    ``pandas_market_calendar`` installed in the system.

    If a subclass of `TradingCalendarBase` is passed (not an instance) it
    will be instantiated
    '''
    # ...
```

Sources: [backtrader/cerebro.py:566-590]()

### Order and Fund History

Cerebro can replay historical orders and fund data:

```python
def add_order_history(self, orders, notify=True):
    '''
    Add a history of orders to be directly executed in the broker for
    performance evaluation
    '''
    # ...

def set_fund_history(self, fund):
    '''
    Add a history of orders to be directly executed in the broker for
    performance evaluation
    '''
    # ...
```

Sources: [backtrader/cerebro.py:369-408]()), [backtrader/cerebro.py:345-367]()

## Example Usage

Below is a basic example of using Cerebro for backtesting:

```python
import backtrader as bt
import datetime

# Create a Cerebro instance
cerebro = bt.Cerebro()

# Add data feed
data = bt.feeds.YahooFinanceData(
    dataname='MSFT',
    fromdate=datetime.datetime(2020, 1, 1),
    todate=datetime.datetime(2020, 12, 31)
)
cerebro.adddata(data)

# Add strategy
class MyStrategy(bt.Strategy):
    def next(self):
        if not self.position:
            self.buy()
        elif len(self.datas[0]) % 10 == 0:
            self.sell()

cerebro.addstrategy(MyStrategy)

# Add analyzer
cerebro.addanalyzer(bt.analyzers.SharpeRatio)

# Run the backtest
results = cerebro.run()

# Plot the results
cerebro.plot()
```

## Working with Multiple Data Feeds

Cerebro allows working with multiple data feeds, potentially with different timeframes:

```mermaid
flowchart TD
    A["Cerebro"] --> B["Data Feed 1 (e.g., Daily MSFT)"]
    A --> C["Data Feed 2 (e.g., Hourly MSFT)"]
    A --> D["Data Feed 3 (e.g., Daily AAPL)"]
    
    E["Strategy"] --> B
    E --> C
    E --> D
    
    A --> E
    
    F["Resampler"] --> G["Data Feed 2.1 (e.g., Weekly MSFT from Daily)"]
    B --> F
    A --> G
```

Sources: [backtrader/cerebro.py:771-844]()), [backtrader/cerebro.py:845-1052]()

## Advanced Features

### Memory Optimization

Cerebro provides memory optimization strategies through the `exactbars` parameter:

- `exactbars=True` or `1`: Reduces memory usage to minimum period
- `exactbars=-1`: Data feeds and top-level indicators keep all data
- `exactbars=-2`: Data feeds and strategy-level indicators keep all data

Sources: [backtrader/cerebro.py:121-162]()

### Cheat on Open

Allows strategies to issue orders based on opening prices before the broker evaluates orders:

```python
# Enable cheat-on-open
cerebro = bt.Cerebro(cheat_on_open=True)

# Strategy with next_open method
class MyStrategy(bt.Strategy):
    def next_open(self):
        # Act on open prices before broker processes orders
        if some_condition:
            self.buy()
```

Sources: [backtrader/cerebro.py:242-257]()

## Conclusion

Cerebro is the central orchestration component of the Backtrader framework, managing the interaction between data feeds, strategies, brokers, and analysis tools. Through its extensive configuration options and methods for adding various components, it provides a flexible and powerful interface for designing, executing, and analyzing trading strategies.

For more details on specific components, refer to the related documentation pages:
- [Strategy](#2.2)
- [Broker](#2.3)
- [Data Handling System](#3)
- [Technical Indicators](#4)
- [Performance Analysis](#5)

---

# Page: Strategy

# Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [backtrader/__init__.py](backtrader/__init__.py)
- [backtrader/broker.py](backtrader/broker.py)
- [backtrader/cerebro.py](backtrader/cerebro.py)
- [backtrader/order.py](backtrader/order.py)
- [backtrader/signal.py](backtrader/signal.py)
- [backtrader/strategy.py](backtrader/strategy.py)
- [backtrader/trade.py](backtrader/trade.py)
- [backtrader/version.py](backtrader/version.py)
- [changelog.txt](changelog.txt)
- [pypi.sh](pypi.sh)
- [samples/stop-trading/stop-loss-approaches.py](samples/stop-trading/stop-loss-approaches.py)
- [tests/test_order.py](tests/test_order.py)

</details>



## Purpose and Scope

This document details the Strategy component of the Backtrader framework. A Strategy is the core element that contains trading logic and decision-making processes for a trading system. This document explains how to create strategies, the strategy lifecycle, and how to implement various trading operations.

For information about technical indicators used within strategies, see [Technical Indicators](#4), and for information about the Cerebro engine that runs strategies, see [Cerebro](#2.1).

## Overview

In Backtrader, a Strategy encapsulates the trading logic of a system. It defines when to enter or exit the market, how to manage positions, and how to react to various market events. Strategies interact with data feeds, place orders through the broker, and can use indicators, analyzers, and observers for decision-making and performance measurement.

```mermaid
classDiagram
    Cerebro --> Strategy: runs
    Strategy --> Indicator: uses
    Strategy --> Broker: places orders via
    Strategy --> Observer: hosts
    Strategy --> Analyzer: hosts
    Strategy --> DataFeed: accesses
    
    class Strategy {
        +datas: DataFeeds
        +broker: Broker
        +__init__()
        +start()
        +prenext()
        +nextstart()
        +next()
        +stop()
        +notify_order()
        +notify_trade()
        +buy()
        +sell()
        +close()
    }
```

Sources: [backtrader/strategy.py:107-1074](backtrader/strategy.py:107-1074)

## Strategy Lifecycle

A Strategy goes through several distinct phases during a backtest:

```mermaid
sequenceDiagram
    participant Cerebro
    participant Strategy
    participant Broker
    participant DataFeed
    
    Cerebro->>Strategy: create
    Cerebro->>Strategy: initialize (call __init__)
    Cerebro->>Strategy: start()
    loop For each bar in data
        DataFeed->>Strategy: new data point
        alt Not enough bars for indicators
            Strategy->>Strategy: prenext()
        else First bar with enough data
            Strategy->>Strategy: nextstart()
        else All other bars
            Strategy->>Strategy: next()
        end
        Strategy->>Broker: buy()/sell()/close()
        Broker->>Strategy: notify_order()
        Broker->>Strategy: notify_trade()
    end
    Cerebro->>Strategy: stop()
```

Sources: [backtrader/strategy.py:413-493](backtrader/strategy.py:413-493), [backtrader/cerebro.py:272-289](backtrader/cerebro.py:272-289)

## Creating a Strategy

To create a strategy, subclass `bt.Strategy` and implement at minimum the `__init__` and `next` methods:

```python
class MyStrategy(bt.Strategy):
    params = (
        ('fast_period', 10),
        ('slow_period', 30),
    )

    def __init__(self):
        # Initialize indicators
        self.fast_ma = bt.indicators.SMA(self.data, period=self.p.fast_period)
        self.slow_ma = bt.indicators.SMA(self.data, period=self.p.slow_period)
        self.crossover = bt.indicators.CrossOver(self.fast_ma, self.slow_ma)

    def next(self):
        # Trading logic executed on each bar
        if self.crossover > 0:  # Fast MA crosses above slow MA
            self.buy()
        elif self.crossover < 0:  # Fast MA crosses below slow MA
            self.sell()
```

Sources: [backtrader/strategy.py:107-119](backtrader/strategy.py:107-119), [README.rst:42-60](README.rst:42-60)

## Key Components of a Strategy

### Parameters

Strategy parameters allow for easy customization and optimization of your strategies. They are defined as a class attribute:

```python
params = (
    ('param1', default_value1),
    ('param2', default_value2),
)
```

Parameters can be accessed in the strategy with `self.params.param1` or the shorthand `self.p.param1`.

Sources: [backtrader/strategy.py:107-119](backtrader/strategy.py:107-119)

### Key Methods

| Method | Description |
|--------|-------------|
| `__init__()` | Initialize the strategy, set up indicators and other components |
| `start()` | Called once before the backtesting begins |
| `prenext()` | Called when not enough bars are available for indicators |
| `nextstart()` | Called on the first bar when enough data is available |
| `next()` | Called on each bar after the minimum period |
| `next_open()` | Called before broker evaluation when using cheat-on-open mode |
| `stop()` | Called once after backtesting is complete |
| `notify_order(order)` | Called when order status changes |
| `notify_trade(trade)` | Called when trade status changes |
| `notify_cashvalue(cash, value)` | Called on each next iteration to report cash/value |
| `notify_fund(cash, value, fundvalue, shares)` | Called with fund values when in fund mode |
| `notify_store(msg, *args, **kwargs)` | Called with store notifications |
| `notify_data(data, status, *args, **kwargs)` | Called with data feed notifications |
| `notify_timer(timer, when, *args, **kwargs)` | Called when a timer is triggered |

Sources: [backtrader/strategy.py:273-345](backtrader/strategy.py:273-345), [backtrader/strategy.py:413-493](backtrader/strategy.py:413-493), [backtrader/strategy.py:577-614](backtrader/strategy.py:577-614)

### Order Methods

| Method | Description |
|--------|-------------|
| `buy()` | Create a buy order |
| `sell()` | Create a sell order |
| `close()` | Close an existing position |
| `cancel(order)` | Cancel an existing order |
| `buy_bracket()` | Create a bracket buy order with take profit and stop loss |
| `sell_bracket()` | Create a bracket sell order with take profit and stop loss |

Sources: [backtrader/strategy.py:846-1074](backtrader/strategy.py:846-1074)

## Order Management and Notifications

Strategies interact with the broker through order operations and receive notifications about order status changes:

```mermaid
flowchart TB
    subgraph "Order Creation"
        Buy["Strategy.buy()"]
        Sell["Strategy.sell()"]
        Close["Strategy.close()"]
        Bracket["Strategy.buy_bracket()/sell_bracket()"]
    end
    
    subgraph "Order Status Changes"
        Submit["Order.Submitted"]
        Accept["Order.Accepted"]
        Partial["Order.Partial"]
        Completed["Order.Completed"]
        Canceled["Order.Canceled"]
        Expired["Order.Expired"]
        Margin["Order.Margin"]
        Rejected["Order.Rejected"]
    end
    
    Broker["Broker"]
    
    Strategy["Strategy"]
    
    NotifyOrder["Strategy.notify_order()"]
    
    Buy --> Broker
    Sell --> Broker
    Close --> Broker
    Bracket --> Broker
    
    Broker --> Submit
    Broker --> Accept
    Broker --> Partial
    Broker --> Completed
    Broker --> Canceled
    Broker --> Expired
    Broker --> Margin
    Broker --> Rejected
    
    Submit --> NotifyOrder
    Accept --> NotifyOrder
    Partial --> NotifyOrder
    Completed --> NotifyOrder
    Canceled --> NotifyOrder
    Expired --> NotifyOrder
    Margin --> NotifyOrder
    Rejected --> NotifyOrder
    
    NotifyOrder --> Strategy
```

The `notify_order` method allows you to react to order status changes:

```python
def notify_order(self, order):
    if order.status in [order.Submitted, order.Accepted]:
        # Order submitted/accepted - Nothing to do
        return

    # Check if an order has been completed
    if order.status in [order.Completed]:
        if order.isbuy():
            self.log(f'BUY EXECUTED, {order.executed.price:.2f}')
        elif order.issell():
            self.log(f'SELL EXECUTED, {order.executed.price:.2f}')

    elif order.status in [order.Canceled, order.Margin, order.Rejected]:
        self.log('Order Canceled/Margin/Rejected')
```

Sources: [backtrader/strategy.py:577-614](backtrader/strategy.py:577-614), [backtrader/order.py:222-246](backtrader/order.py:222-246)

## Trade Management and Notifications

In addition to orders, strategies also receive notifications about trades:

```mermaid
flowchart TB
    Order["Order Execution"]
    Trade["Trade"]
    Strategy["Strategy"]
    NotifyTrade["Strategy.notify_trade()"]
    
    Order --> Trade
    Trade --> NotifyTrade
    NotifyTrade --> Strategy
    
    subgraph "Trade Properties"
        Size["trade.size"]
        Price["trade.price"]
        Value["trade.value"]
        Commission["trade.commission"]
        PnL["trade.pnl"]
        PnLComm["trade.pnlcomm"]
        IsOpen["trade.isopen"]
        IsClosed["trade.isclosed"]
    end
```

The `notify_trade` method allows you to react to trade status changes:

```python
def notify_trade(self, trade):
    if not trade.isclosed:
        return

    self.log(f'OPERATION PROFIT, GROSS {trade.pnl:.2f}, NET {trade.pnlcomm:.2f}')
```

Sources: [backtrader/strategy.py:577-614](backtrader/strategy.py:577-614), [backtrader/trade.py:94-312](backtrader/trade.py:94-312)

## Working with Multiple Data Feeds

Strategies can work with multiple data feeds simultaneously. Data feeds are accessible via the `datas` list or individual attributes like `data0`, `data1`, etc.:

```python
def __init__(self):
    # Access first data feed (default)
    self.sma1 = bt.indicators.SMA(self.data, period=10)
    # or equivalently
    self.sma1 = bt.indicators.SMA(self.data0, period=10)
    
    # Access second data feed
    self.sma2 = bt.indicators.SMA(self.data1, period=20)
    
    # You can also get a data feed by name
    data = self.getdatabyname('MSFT')
    self.sma3 = bt.indicators.SMA(data, period=30)
```

Sources: [backtrader/strategy.py:925-938](backtrader/strategy.py:925-938)

## Advanced Features

### Timers

Strategies can use timers to schedule actions at specific times:

```python
def __init__(self):
    # Add a timer to be called every day at market open
    self.add_timer(
        when=bt.timer.SESSION_START,
        offset=datetime.timedelta(minutes=15),
        repeat=datetime.timedelta(minutes=30)
    )

def notify_timer(self, timer, when, *args, **kwargs):
    # This will be called when the timer is triggered
    self.log(f'Timer notification at {when}')
    # Execute some action
```

Sources: [backtrader/strategy.py:615-707](backtrader/strategy.py:615-707)

### Signal-Based Strategies

Backtrader provides a signal system that allows creating strategies without writing code:

```python
class SmaCross(bt.SignalStrategy):
    def __init__(self):
        sma1, sma2 = bt.ind.SMA(period=10), bt.ind.SMA(period=30)
        crossover = bt.ind.CrossOver(sma1, sma2)
        self.signal_add(bt.SIGNAL_LONG, crossover)
```

Sources: [backtrader/signal.py:56-64](backtrader/signal.py:56-64), [README.rst:42-60](README.rst:42-60)

## Common Strategy Patterns

### Simple Moving Average Crossover

```python
class SmaCross(bt.Strategy):
    params = (('fast', 10), ('slow', 30))
    
    def __init__(self):
        self.fast_ma = bt.indicators.SMA(period=self.p.fast)
        self.slow_ma = bt.indicators.SMA(period=self.p.slow)
        self.crossover = bt.indicators.CrossOver(self.fast_ma, self.slow_ma)
    
    def next(self):
        if self.crossover > 0:  # Fast crosses above slow
            self.buy()
        elif self.crossover < 0:  # Fast crosses below slow
            self.sell()
```

### Stop Loss Management

There are multiple approaches to implementing stop loss in strategies:

1. Using Stop Orders:
```python
def notify_order(self, order):
    if order.status == order.Completed and order.isbuy():
        # When buy order is executed, place a stop loss order
        stop_price = order.executed.price * (1.0 - self.p.stop_loss)
        self.sell(exectype=bt.Order.Stop, price=stop_price)
```

2. Using Bracket Orders:
```python
def next(self):
    if self.signal > 0 and not self.position:
        # Create a bracket order with take profit and stop loss
        self.buy_bracket(
            limitprice=self.data.close[0] * (1.0 + self.p.take_profit),
            stopprice=self.data.close[0] * (1.0 - self.p.stop_loss)
        )
```

Sources: [samples/stop-trading/stop-loss-approaches.py:44-155](samples/stop-trading/stop-loss-approaches.py:44-155)

### Position Management

```python
def next(self):
    # Check if we are in the market
    if not self.position:
        # We are not in the market, look for entry signals
        if self.signal > 0:
            self.buy()
    else:
        # We are in the market, look for exit signals
        if self.signal < 0:
            self.close()  # Close the current position
```

## Integration with Cerebro

To use a strategy, add it to a Cerebro instance:

```python
cerebro = bt.Cerebro()
cerebro.addstrategy(MyStrategy, param1=value1, param2=value2)
# Add data feeds, analyzers, etc.
cerebro.run()
```

Sources: [backtrader/cerebro.py:1344-1371](backtrader/cerebro.py:1344-1371), [README.rst:52-60](README.rst:52-60)

## Summary

The Strategy component is the heart of the Backtrader framework, where trading logic is defined and implemented. It provides a flexible and comprehensive interface for interacting with market data, placing orders, managing positions, and analyzing performance. By understanding and leveraging the Strategy lifecycle and its various methods, you can create sophisticated trading systems for backtesting and live trading.

---

# Page: Broker

# Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/broker.py](backtrader/broker.py)
- [backtrader/brokers/bbroker.py](backtrader/brokers/bbroker.py)
- [backtrader/cerebro.py](backtrader/cerebro.py)
- [backtrader/fillers.py](backtrader/fillers.py)
- [backtrader/order.py](backtrader/order.py)
- [backtrader/strategy.py](backtrader/strategy.py)
- [backtrader/trade.py](backtrader/trade.py)
- [samples/volumefilling/volumefilling.py](samples/volumefilling/volumefilling.py)
- [tests/test_order.py](tests/test_order.py)

</details>



The Broker component in backtrader is responsible for executing orders, tracking positions, managing cash, and calculating portfolio value. It acts as the intermediary between strategies and the market, simulating the functions of a real-world brokerage during backtesting or connecting to actual brokers for live trading.

For information about order types and trade management, see [Orders and Trades](#2.4).

## Overview

The broker system handles several critical functions within the backtrader framework:

1. Order execution and management
2. Position tracking
3. Cash and portfolio value accounting
4. Commission calculation
5. Slippage simulation
6. Margin handling

```mermaid
graph TD
    subgraph "Broker System Components"
        B["Broker"]
        CO["Commission"]
        OR["Orders"]
        PO["Positions"]
        CA["Cash Management"]
        PV["Portfolio Value"]
        FI["Fillers"]
    end

    B --- CO
    B --- OR
    B --- PO
    B --- CA
    B --- PV
    B --- FI

    ST["Strategy"] --"Places orders"--> B
    B --"Executes orders"--> ST
    B --"Updates positions"--> PO
    B --"Calculates"--> PV
```

Sources: [backtrader/broker.py:32-167](], [backtrader/brokers/bbroker.py:36-223](]

## Broker Class Hierarchy

The broker system is designed around a base class that defines the interface and concrete implementations that provide specific functionalities.

```mermaid
classDiagram
    class BrokerBase {
        +params
        +init()
        +start()
        +stop()
        +getcommissioninfo(data)
        +setcommission()
        +getcash()
        +getvalue()
        +getposition(data)
        +submit(order)
        +cancel(order)
        +buy()
        +sell()
    }
    
    class BackBroker {
        +params
        +init()
        +get_notification()
        +set_fundmode()
        +set_coc()
        +set_coo()
        +set_slippage_perc()
        +set_slippage_fixed()
        +set_filler()
        +cancel(order)
        +submit(order)
        +_execute()
        +_process_order()
    }
    
    BrokerBase <|-- BackBroker
    BrokerBase <|-- IBBroker
    BrokerBase <|-- OandaBroker
    
    note for BrokerBase "Abstract base class defining broker interface"
    note for BackBroker "Default backtesting broker implementation"
    note for IBBroker "Interactive Brokers implementation"
    note for OandaBroker "Oanda implementation for forex trading"
```

Sources: [backtrader/broker.py:32-167](], [backtrader/brokers/bbroker.py:36-223](]

## BrokerBase

The `BrokerBase` class serves as an abstract base class that defines the interface all broker implementations must follow. It inherits from `MetaParams` to support the parameter system in backtrader.

Key methods defined in the base class:

| Method | Purpose |
|--------|---------|
| `getcommissioninfo(data)` | Returns the commission scheme for a specific data feed |
| `setcommission()` | Configures commission parameters |
| `getcash()` | Returns current available cash |
| `getvalue()` | Returns portfolio value (cash + positions) |
| `getposition(data)` | Returns position for a specific data feed |
| `submit(order)` | Submits an order to the broker |
| `cancel(order)` | Cancels an existing order |
| `buy()` | Creates and submits a buy order |
| `sell()` | Creates and submits a sell order |

Sources: [backtrader/broker.py:49-167](]

## BackBroker - The Default Broker

`BackBroker` is the default broker implementation used for backtesting. It simulates a broker's functionality, including order execution, position tracking, and portfolio management.

### Configuration Parameters

The `BackBroker` exposes numerous parameters that can be configured to simulate different broker behaviors:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `cash` | 10000.0 | Initial cash |
| `checksubmit` | True | Check margin/cash before accepting an order |
| `eosbar` | False | Treat bar with same time as session end as actual end of session |
| `filler` | None | Callable function for partial volume filling |
| `slip_perc` | 0.0 | Percentage-based slippage |
| `slip_fixed` | 0.0 | Fixed-amount slippage |
| `slip_open` | False | Apply slippage to opening price executions |
| `slip_match` | True | Cap slippage at high/low prices |
| `slip_limit` | True | Match limit orders by capping prices |
| `slip_out` | False | Apply slippage even outside high-low range |
| `coc` | False | Cheat-On-Close (match market orders to closing price) |
| `coo` | False | Cheat-On-Open (match market orders to opening price) |
| `int2pnl` | True | Assign interest to profit and loss |
| `shortcash` | True | Increase cash when shorting a stock-like asset |
| `fundstartval` | 100.0 | Starting value for fund-like performance tracking |
| `fundmode` | False | Use fund value for return calculations |

Sources: [backtrader/brokers/bbroker.py:224-241](]

### Order Execution Process

When a strategy places an order through methods like `buy()` or `sell()`, the order follows this process:

```mermaid
sequenceDiagram
    participant Strategy
    participant Broker
    participant Order
    participant Position

    Strategy->>Broker: buy()/sell()
    Broker->>Order: create order
    Broker->>Broker: submit(order)
    Broker->>Order: submit()
    Broker->>Order: accept()

    Note over Broker: During next bar
    Broker->>Broker: _process_order(order)
    
    alt Order can be executed
        Broker->>Position: update position
        Broker->>Order: execute()
        
        alt Order fully executed
            Broker->>Order: completed()
        else Order partially executed
            Broker->>Order: partial()
        end
        
        Broker->>Strategy: notify_order()
    else Order cannot be executed
        alt Order expired
            Broker->>Order: expire()
        else Order rejected
            Broker->>Order: reject()
        end
        
        Broker->>Strategy: notify_order()
    end
```

Sources: [backtrader/brokers/bbroker.py:492-531](], [backtrader/brokers/bbroker.py:546-585](], [backtrader/strategy.py:740-747](]

## Position Management

The broker maintains a dictionary of positions indexed by data feed. Each position is an instance of the `Position` class, which tracks:

- Size (positive for long, negative for short)
- Price (average entry price)
- Unrealized profit/loss
- Market value

Position updates happen when orders are executed. The broker calls `position.update()` to adjust the position size and average price.

```mermaid
classDiagram
    class BackBroker {
        +positions: dict
        +getposition(data)
        +_execute()
    }
    
    class Position {
        +size
        +price
        +update(size, price)
    }
    
    class Trade {
        +size
        +price
        +value
        +commission
        +pnl
        +pnlcomm
        +update(order, size, price, value, commission, pnl, comminfo)
    }
    
    BackBroker --* Position : "maintains"
    Position --> Trade : "updates"
```

Sources: [backtrader/trade.py:94-312](], [backtrader/brokers/bbroker.py:267-268](]

## Cash and Value Management

The broker tracks cash and portfolio value throughout the simulation:

- `cash`: Current available cash
- `value`: Portfolio value (cash + positions)
- `valuemkt`: Market value of positions
- `valuelever`: Leveraged portfolio value
- `valuemktlever`: Leveraged market value of positions
- `leverage`: Current leverage ratio

These values are updated when:
1. Orders are executed (cash changes)
2. Positions are marked to market (value changes)
3. Cash is added or withdrawn

The broker provides methods to access these values:
- `getcash()`: Returns current cash
- `getvalue()`: Returns portfolio value
- `get_value_lever()`: Returns leveraged portfolio value

Sources: [backtrader/brokers/bbroker.py:362-491](]

## Commission Handling

The broker uses the `CommInfoBase` class to calculate commissions. Each data feed can have its own commission scheme, or a default scheme can be applied to all data feeds.

Commission parameters include:
- `commission`: Fixed or percentage-based commission
- `margin`: Margin requirement
- `mult`: Contract multiplier
- `commtype`: Commission type (fixed, percentage)
- `stocklike`: Whether the asset behaves like a stock
- `percabs`: Whether percentage is absolute or relative to price

Example of setting commission:

```python
cerebro.broker.setcommission(commission=0.001)  # 0.1%
```

For specific assets:

```python
cerebro.broker.setcommission(commission=0.001, name="AAPL")
```

The broker also supports custom commission objects:

```python
comminfo = bt.CommInfoBase(commission=0.001)
cerebro.broker.addcommissioninfo(comminfo)
```

Sources: [backtrader/broker.py:85-110](], [backtrader/brokers/bbroker.py:433-442](]

## Volume Filling and Slippage

BackBroker supports realistic order execution through:

1. **Volume Filling**: Simulates partial order execution based on available volume
2. **Slippage**: Simulates price degradation when executing orders

### Volume Filling

Volume filling is implemented through "fillers" - objects that determine how much of an order can be executed at a given price based on volume.

Available fillers:
- `FixedSize`: Executes up to a fixed size or the entire available volume
- `FixedBarPerc`: Executes a percentage of the bar's volume
- `BarPointPerc`: Distributes volume proportionally across price points

```mermaid
flowchart TD
    subgraph "Volume Filling Process"
        O["Order"] --> B["Broker._process_order()"]
        B --> F["Filler.__call__(order, price, ago)"]
        F --> E["Determine executable size"]
        E --> X["Execute partial or full order"]
    end
```

Sources: [backtrader/fillers.py:30-111](], [backtrader/brokers/bbroker.py:348-350](], [samples/volumefilling/volumefilling.py:93-124](]

### Slippage

Slippage simulates the price difference between the intended execution price and the actual execution price. BackBroker supports:

- Percentage-based slippage: `slip_perc`
- Fixed-amount slippage: `slip_fixed`

Configuration options:
- `slip_open`: Apply slippage to opening price executions
- `slip_match`: Cap slippage at high/low prices
- `slip_limit`: Match limit orders by capping prices
- `slip_out`: Apply slippage even outside high-low range

```python
cerebro.broker.set_slippage_perc(0.01)  # 1% slippage
```

Sources: [backtrader/brokers/bbroker.py:326-346](]

## Integration with Cerebro

The broker is managed by the Cerebro instance, which provides methods to access and configure it:

```mermaid
flowchart TD
    C["Cerebro"] --"initializes"--> B["BackBroker"]
    C --"provides"--> BR["broker property"]
    S["Strategy"] --"accesses through"--> BR
    S --"places orders through"--> B
    B --"executes orders and updates"--> S
```

The Cerebro instance initializes a default BackBroker during its creation:

```python
self._broker = BackBroker()
self._broker.cerebro = self
```

Strategies access the broker through `self.broker`, which is set during strategy initialization.

Sources: [backtrader/cerebro.py:320-321](], [backtrader/strategy.py:80-80](]

## Broker Usage Examples

### Basic Setup

```python
cerebro = bt.Cerebro()
cerebro.broker.setcash(100000)
cerebro.broker.setcommission(commission=0.001)  # 0.1%
```

### Setting Slippage

```python
cerebro.broker.set_slippage_perc(0.01)  # 1% slippage
```

### Using Volume Filling

```python
filler = bt.broker.fillers.FixedBarPerc(perc=50)  # Execute 50% of bar volume
cerebro.broker.set_filler(filler)
```

### Cheat Modes

```python
cerebro.broker.set_coc(True)  # Cheat-On-Close
cerebro.broker.set_coo(True)  # Cheat-On-Open
```

Sources: [backtrader/brokers/bbroker.py:314-320](], [backtrader/brokers/bbroker.py:326-346](]

## Live Brokers

In addition to BackBroker for backtesting, backtrader supports live brokers through implementations that follow the same interface:

- **Interactive Brokers**: Connects to Interactive Brokers for real trading
- **Oanda**: Connects to Oanda for forex trading

These implementations maintain the same interface as BackBroker but connect to real brokers through their APIs instead of simulating order execution.

Sources: [backtrader/broker.py:49-167](]

---

# Page: Orders and Trades

# Orders and Trades

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/broker.py](backtrader/broker.py)
- [backtrader/brokers/bbroker.py](backtrader/brokers/bbroker.py)
- [backtrader/cerebro.py](backtrader/cerebro.py)
- [backtrader/fillers.py](backtrader/fillers.py)
- [backtrader/order.py](backtrader/order.py)
- [backtrader/strategy.py](backtrader/strategy.py)
- [backtrader/trade.py](backtrader/trade.py)
- [samples/volumefilling/volumefilling.py](samples/volumefilling/volumefilling.py)
- [tests/test_order.py](tests/test_order.py)

</details>



This document explains how the order processing system and trade management work in the Backtrader framework. It covers the different order types available, their execution modes, and how trades are managed throughout their lifecycle. For information about the broker system that executes these orders, see [Broker](#2.3).

## Order and Trade System Overview

Orders and trades are fundamental components in the Backtrader system. An order represents an instruction to buy or sell a financial instrument, while a trade represents the resulting position from executed orders.

```mermaid
flowchart TD
    subgraph Strategy
        Buy["buy()"]
        Sell["sell()"]
        NotifyOrder["notify_order()"]
        NotifyTrade["notify_trade()"]
    end
    
    subgraph Broker
        Submit["submit()"]
        Cancel["cancel()"]
        Execute["_execute()"]
    end
    
    subgraph "Order System"
        Order["Order"]
        OrderExecution["OrderExecutionBit"]
    end
    
    subgraph "Trade System"
        Trade["Trade"]
        TradeHistory["TradeHistory"]
    end
    
    Buy --> Order
    Sell --> Order
    Order --> Submit
    Submit --> Execute
    Execute --> OrderExecution
    OrderExecution --> Trade
    Trade --> NotifyTrade
    Order --> NotifyOrder
```

Sources: [backtrader/order.py:222-642](backtrader/order.py:222-642), [backtrader/trade.py:94-312](backtrader/trade.py:94-312), [backtrader/strategy.py:585-597](backtrader/strategy.py:585-597)

## Order Lifecycle

An order in Backtrader goes through several states from creation to completion:

```mermaid
stateDiagram-v2
    [*] --> Created: "Order is created"
    Created --> Submitted: "submit()"
    Submitted --> Accepted: "accept()"
    Accepted --> Partial: "partial execution"
    Partial --> Partial: "additional execution"
    Partial --> Completed: "full execution"
    Accepted --> Completed: "full execution"
    Accepted --> Canceled: "cancel()"
    Partial --> Canceled: "cancel()"
    Accepted --> Expired: "time limit reached"
    Partial --> Expired: "time limit reached"
    Accepted --> Margin: "not enough funds"
    Partial --> Margin: "not enough funds"
    Submitted --> Rejected: "broker rejects"
    Completed --> [*]
    Canceled --> [*]
    Expired --> [*]
    Margin --> [*]
    Rejected --> [*]
```

The order status is tracked by an integer value which can be one of the following constants defined in the `Order` class:

| Status | Integer Value | Description |
|--------|---------------|-------------|
| Created | 0 | Order has been created but not submitted |
| Submitted | 1 | Order has been sent to the broker |
| Accepted | 2 | Order has been accepted by the broker |
| Partial | 3 | Order has been partially executed |
| Completed | 4 | Order has been fully executed |
| Canceled | 5 | Order has been canceled by the user |
| Expired | 6 | Order has reached its validity time and expired |
| Margin | 7 | Not enough cash to execute the order |
| Rejected | 8 | Order has been rejected by the broker |

Sources: [backtrader/order.py:250-258](backtrader/order.py:250-258), [backtrader/order.py:450-520](backtrader/order.py:450-520)

## Order Types

Backtrader supports various order types to provide flexibility in trading strategies:

```mermaid
classDiagram
    OrderBase <|-- Order
    Order <|-- BuyOrder
    Order <|-- SellOrder
    BuyOrder <|-- StopBuyOrder
    BuyOrder <|-- StopLimitBuyOrder
    SellOrder <|-- StopSellOrder
    SellOrder <|-- StopLimitSellOrder
    
    class OrderBase {
        +params
        +ref
        +Created, Submitted, Accepted, Partial, Completed, Canceled, Expired, Margin, Rejected
        +Market, Close, Limit, Stop, StopLimit, StopTrail, StopTrailLimit, Historical
        +Buy, Sell
        +submit()
        +cancel()
        +execute()
        +isbuy()
        +issell()
    }
    
    class Order {
        +ordtype
        +created: OrderData
        +executed: OrderData
        +trailadjust()
    }
    
    class BuyOrder {
        +ordtype = Order.Buy
    }
    
    class SellOrder {
        +ordtype = Order.Sell
    }
```

The order types are defined as integer constants in the `Order` class:

| Order Type | Integer Value | Description |
|------------|---------------|-------------|
| Market | 0 | Executed at the next available price (typically the opening price of the next bar) |
| Close | 1 | Executed at the closing price of the current bar |
| Limit | 2 | Executed at the specified price or better |
| Stop | 3 | Triggers a Market order when the price reaches a specified level |
| StopLimit | 4 | Triggers a Limit order when the price reaches a specified level |
| StopTrail | 5 | A Stop order where the trigger price moves with the market |
| StopTrailLimit | 6 | A StopLimit order where the trigger price moves with the market |
| Historical | 7 | Used internally for historical order execution |

Sources: [backtrader/order.py:242-245](backtrader/order.py:242-245), [backtrader/order.py:620-641](backtrader/order.py:620-641)

## Order Execution

When an order is executed, it creates an `OrderExecutionBit` object that holds information about the execution:

```mermaid
classDiagram
    class OrderExecutionBit {
        +dt: datetime
        +size: int
        +price: float
        +closed: int
        +opened: int
        +closedvalue: float
        +openedvalue: float
        +closedcomm: float
        +openedcomm: float
        +value: float
        +comm: float
        +pnl: float
        +psize: int
        +pprice: float
    }
    
    class OrderData {
        +dt: datetime
        +size: int
        +price: float
        +pricelimit: float
        +remsize: int
        +exbits: deque
        +value: float
        +comm: float
        +margin: float
        +pnl: float
        +add()
        +addbit()
    }
```

Each execution bit holds the following key information:
- `dt`: The datetime of the execution
- `size`: The number of units executed
- `price`: The execution price
- `closed`: How much of the position was closed
- `opened`: How much of the position was opened
- `closedvalue`, `openedvalue`: Monetary values of the closed/opened positions
- `closedcomm`, `openedcomm`: Commissions for the closed/opened portions
- `pnl`: Profit and loss generated by this execution
- `psize`, `pprice`: Current position size and price after execution

The execution bits are stored in the `OrderData.exbits` collection. There are two `OrderData` objects in an order:
- `created`: Holds the creation information
- `executed`: Holds the execution information

Sources: [backtrader/order.py:35-86](backtrader/order.py:35-86), [backtrader/order.py:88-219](backtrader/order.py:88-219)

## Order Creation and Submission

Orders are typically created using the `buy()` and `sell()` methods provided by the `Strategy` class:

```python
# Example of order creation methods from Strategy
def buy(self, data=None, size=None, price=None, plimit=None, exectype=None, valid=None, tradeid=0, ...)
def sell(self, data=None, size=None, price=None, plimit=None, exectype=None, valid=None, tradeid=0, ...)
```

The parameters for these methods include:
- `data`: The data feed for the order (defaults to the first data if None)
- `size`: The number of units to buy/sell (if None, uses the sizer)
- `price`: The price for the order (not used for Market orders)
- `plimit`: Price limit for StopLimit orders
- `exectype`: Order execution type (Market, Limit, Stop, etc.)
- `valid`: Order validity (None for Good Till Canceled, or specific expiration)
- `tradeid`: Identifier to group trades (default: 0)
- And more specialized parameters...

After an order is created, it is submitted to the broker which handles its execution based on market conditions.

Sources: [backtrader/strategy.py:774-919](backtrader/strategy.py:774-919)

## Execution Modes

Backtrader provides several execution modes that determine how orders are filled:

1. **Regular Execution**: Orders are executed according to their type and price conditions.
2. **Cheat-On-Close (COC)**: Allows market orders to be executed at the closing price of the bar in which they were issued.
3. **Cheat-On-Open (COO)**: Allows market orders to be executed at the opening price of the bar.
4. **Volume Filling**: Orders are executed based on available volume, which can lead to partial executions.

### Volume Filling

Volume filling allows for more realistic order execution by considering the available volume in the market:

```mermaid
flowchart TD
    Order["Order placed"] --> Broker["Broker processes"]
    Broker --> Filler["Volume Filler"]
    Filler --> VolumeCheck{"Check volume\navailability"}
    VolumeCheck -->|"Enough volume"| FullExecution["Complete execution"]
    VolumeCheck -->|"Limited volume"| PartialExecution["Partial execution"]
    PartialExecution --> RemainingOrder["Order with remaining size"]
    RemainingOrder --> NextBar["Process at next bar"]
```

Backtrader provides several volume filler implementations:
- `FixedSize`: Limits execution to a fixed size per bar
- `FixedBarPerc`: Uses a percentage of the bar's volume
- `BarPointPerc`: Distributes volume across price points within the bar

These can be configured on the broker:

```python
# Example of setting a filler
cerebro.broker.set_filler(bt.broker.filler.FixedBarPerc(perc=50))
```

Sources: [backtrader/brokers/bbroker.py:96-127](backtrader/brokers/bbroker.py:96-127), [backtrader/fillers.py:30-111](backtrader/fillers.py:30-111)

## Trades

A trade in Backtrader represents a position resulting from executed orders:

```mermaid
classDiagram
    class Trade {
        +ref: int
        +tradeid: int
        +size: int
        +price: float
        +value: float
        +commission: float
        +pnl: float
        +pnlcomm: float
        +status: int
        +baropen: int
        +dtopen: float
        +barclose: int
        +dtclose: float
        +justopened: bool
        +isopen: bool
        +isclosed: bool
        +history: list
        +update()
    }
    
    class TradeHistory {
        +status: AutoOrderedDict
        +event: AutoOrderedDict
        +doupdate()
        +datetime()
    }
    
    Trade -- TradeHistory: contains
```

The trade has the following states:
- `Created (0)`: Trade has been created but has no position yet
- `Open (1)`: Trade has an open position
- `Closed (2)`: Trade has been closed

Key attributes tracked by a trade:
- `size`: Current position size (positive for long, negative for short)
- `price`: Average entry price
- `value`: Current monetary value
- `commission`: Accumulated commission
- `pnl`: Gross profit and loss
- `pnlcomm`: Net profit and loss (after commissions)
- `baropen`, `dtopen`: Bar index and datetime when the trade was opened
- `barclose`, `dtclose`: Bar index and datetime when the trade was closed
- `justopened`, `isopen`, `isclosed`: Status flags for the trade

Sources: [backtrader/trade.py:94-312](backtrader/trade.py:94-312)

## Trade Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: "Trade created with size 0"
    Created --> Open: "Order execution sets size != 0"
    Open --> Open: "Order increases position"
    Open --> Open: "Order partially reduces position"
    Open --> Closed: "Position size becomes 0"
    Closed --> [*]
```

The trade lifecycle is managed in the `Strategy` class through the `_addnotification` method, which processes orders and updates the associated trades.

When an order is executed:
1. The order is added to the strategy's pending orders list
2. If the order has executed size, it affects a trade:
   - If no trade exists for the data/tradeid, a new trade is created
   - The existing trade is updated with the execution information
   - If the trade is closed or just opened, it's added to pending trades for notification
3. Notification methods (`notify_order` and `notify_trade`) are called for pending orders and trades

Sources: [backtrader/strategy.py:498-613](backtrader/strategy.py:498-613)

## Trade History

Trades can optionally maintain a history of all updates, enabling detailed analysis of trade progression:

```python
# Enable trade history tracking
self.set_tradehistory(True)  # In strategy class
```

Each entry in the trade history is a `TradeHistory` object that contains:
- `status`: The state of the trade after the update
- `event`: The update event details (order, size, price, commission)

This allows for post-analysis of how trades evolved over time, including partial fills and their impact on the trade metrics.

Sources: [backtrader/trade.py:31-92](backtrader/trade.py:31-92), [backtrader/strategy.py:495-497](backtrader/strategy.py:495-497)

## Strategy Notifications

The Strategy class provides methods to handle order and trade notifications:

```python
def notify_order(self, order):
    """Called when an order status changes"""
    pass
    
def notify_trade(self, trade):
    """Called when a trade is opened, modified, or closed"""
    pass
```

These notification methods are key points for strategy implementations to react to order executions and trade status changes.

Common patterns in these notifications include:
- Tracking order status to know when orders are completed
- Logging trade information when positions are opened or closed
- Calculating metrics like win/loss ratios based on closed trades
- Deciding on follow-up actions based on order execution

Sources: [backtrader/strategy.py:738-748](backtrader/strategy.py:738-748)

## Integration with Cerebro

The Cerebro engine orchestrates the interaction between strategies, brokers, orders, and trades:

```mermaid
flowchart TD
    Cerebro -->|"creates/manages"| Broker
    Cerebro -->|"creates/runs"| Strategy
    Strategy -->|"places orders through"| Broker
    Broker -->|"executes"| Order
    Order -->|"affects"| Trade
    Trade -->|"notifies"| Strategy
    Order -->|"notifies"| Strategy
```

During the simulation:
1. Cerebro advances the data feeds one bar at a time
2. The broker processes pending orders based on new prices
3. Orders get executed if price conditions are met
4. Trades are updated based on order executions
5. The strategy receives notifications about orders and trades
6. The strategy's `next()` method is called to potentially place new orders

This cycle continues for each bar in the backtest, creating a complete simulation of the trading system.

Sources: [backtrader/cerebro.py:295-335](backtrader/cerebro.py:295-335)

## Example Order Flow

Here's a simplified example of how orders and trades flow through the system:

1. A strategy calls `self.buy()` to create a buy order
2. The order is submitted to the broker
3. The broker evaluates the order against current market conditions
4. If conditions are met, the order is executed (fully or partially)
5. The execution updates or creates a trade
6. The strategy receives notifications via `notify_order()` and `notify_trade()`
7. Based on these notifications, the strategy might place new orders

This cycle allows strategies to react to market conditions and manage positions effectively.

Sources: [backtrader/strategy.py:577-597](backtrader/strategy.py:577-597)

---

# Page: Data Handling System

# Data Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/dataseries.py](backtrader/dataseries.py)
- [backtrader/feed.py](backtrader/feed.py)
- [backtrader/feeds/vchartcsv.py](backtrader/feeds/vchartcsv.py)
- [backtrader/feeds/yahoo.py](backtrader/feeds/yahoo.py)
- [backtrader/indicator.py](backtrader/indicator.py)
- [backtrader/linebuffer.py](backtrader/linebuffer.py)
- [backtrader/lineiterator.py](backtrader/lineiterator.py)
- [backtrader/lineroot.py](backtrader/lineroot.py)
- [backtrader/lineseries.py](backtrader/lineseries.py)
- [backtrader/metabase.py](backtrader/metabase.py)
- [tests/test_metaclass.py](tests/test_metaclass.py)

</details>



## Purpose and Overview

The Data Handling System is the core architecture responsible for loading, managing, and providing market data to the various components of Backtrader. It provides the foundation for all time series data operations, from simple price data access to complex filtering and resampling operations. This page explains the key concepts, components, and relationships that make up the data handling architecture.

For information on how to create strategies that use this data, see [Strategy](#2.2). For details on creating custom technical indicators that process this data, see [Creating Custom Indicators](#4.3).

## Key Concepts

The data handling system is built around several core concepts:

1. **Lines** - Time series data structures that represent financial data over time
2. **Data Feeds** - Sources of financial data (files, APIs, etc.)
3. **Line Buffers** - The underlying array-like structures that store the actual values
4. **Time Frames** - Temporal units for data (days, minutes, ticks, etc.)
5. **Data Processing** - Systems for filtering, resampling, and replaying data

## Architecture: Line Hierarchy

Backtrader's data system is built on a hierarchical structure of line-based classes:

```mermaid
classDiagram
    LineRoot <|-- LineSingle
    LineRoot <|-- LineMultiple
    LineSingle <|-- LineBuffer
    LineMultiple <|-- LineSeries
    LineSeries <|-- DataSeries
    DataSeries <|-- OHLC
    OHLC <|-- OHLCDateTime
    OHLCDateTime <|-- AbstractDataBase
    AbstractDataBase <|-- DataBase
    
    class LineRoot {
        +_minperiod: int
        +setminperiod()
        +updateminperiod()
    }
    
    class LineSingle {
        +addminperiod()
        +incminperiod()
    }
    
    class LineBuffer {
        +array
        +idx: int
        +forward()
        +backwards()
        +home()
        +advance()
    }
    
    class LineMultiple {
        +lines: list
        +reset()
    }
    
    class LineSeries {
        +plotinfo
        +__getattr__()
    }
    
    class DataSeries {
        +Close, Low, High, Open, Volume, OpenInterest, DateTime
        +LineOrder
    }
    
    class OHLC {
        +close, low, high, open, volume, openinterest
    }
    
    class OHLCDateTime {
        +datetime
    }
    
    class AbstractDataBase {
        +_load()
        +next()
        +addfilter()
        +resample()
        +replay()
    }
    
    class DataBase {
    }
```

Sources: [backtrader/lineroot.py](), [backtrader/linebuffer.py](), [backtrader/lineseries.py](), [backtrader/dataseries.py](), [backtrader/feed.py]()

## LineBuffer: The Fundamental Structure

The `LineBuffer` is the most important data structure in Backtrader. It represents a single time series with unique indexing characteristics:

- **Index 0** always points to the current value in the time series
- **Positive indices** (e.g., `[1]`, `[2]`) access historical values
- **Negative indices** can access future values if they've been loaded

This indexing system makes it easy for strategies and indicators to access data without tracking array indices.

```mermaid
graph TD
    subgraph "LineBuffer Indexing"
        direction LR
        i2["[2]\n2 bars ago"] --> i1["[1]\n1 bar ago"] --> i0["[0]\nCurrent bar"] --> im1["[-1]\nFuture bar"]
    end
    
    Strategy["Strategy or Indicator"] --"close[0]"--> i0
    Strategy --"close[1]"--> i1
    Strategy --"close[2]"--> i2
```

Sources: [backtrader/linebuffer.py:162-197]()

Key methods of `LineBuffer` include:

- `forward()` - Moves the index pointer forward, adding a new value
- `backwards()` - Moves the index backward, removing the current value
- `home()` - Resets the index pointer to the beginning
- `advance()` - Moves the index forward without adding new values

## Data Series

While `LineBuffer` handles a single time series, financial data typically includes multiple series (open, high, low, close, etc.). To handle this, Backtrader uses:

- `LineMultiple` - Base class for objects with multiple lines
- `LineSeries` - Extends `LineMultiple` with financial data functionality
- `DataSeries` - Specializes `LineSeries` for standard OHLCV financial data

The `DataSeries` class defines standard financial data points:

```python
Close, Low, High, Open, Volume, OpenInterest, DateTime = range(7)
LineOrder = [DateTime, Open, High, Low, Close, Volume, OpenInterest]
```

Sources: [backtrader/dataseries.py:67-69]()

This allows code to access data in a natural way:

```python
current_close = data.close[0]
previous_high = data.high[1]
```

## Data Feed System

Data feeds are responsible for loading data from various sources and making it available to the Backtrader system:

```mermaid
classDiagram
    MetaParams <|-- FeedBase
    FeedBase <|-- CSVFeedBase
    CSVFeedBase <|-- YahooFinanceCSV
    
    AbstractDataBase <|-- DataBase
    DataBase <|-- CSVDataBase
    CSVDataBase <|-- YahooFinanceCSVData
    CSVDataBase <|-- VChartCSVData
    
    FeedBase "1" -- "*" DataBase : creates
    CSVFeedBase "1" -- "*" CSVDataBase : creates
    YahooFinanceCSV -- YahooFinanceCSVData : DataCls
    
    class FeedBase {
        +getdata()
        +_getdata()
        +start()
        +stop()
    }
    
    class CSVFeedBase {
        +basepath
    }
    
    class YahooFinanceCSV {
        +DataCls = YahooFinanceCSVData
    }
    
    class AbstractDataBase {
        +_load()
        +next()
        +start()
        +addfilter()
    }
    
    class CSVDataBase {
        +_loadline()
        +preload()
    }
    
    class YahooFinanceCSVData {
        +adjclose
        +_loadline()
    }
    
    class VChartCSVData {
        +_loadline()
    }
```

Sources: [backtrader/feed.py:599-634](), [backtrader/feeds/yahoo.py](), [backtrader/feeds/vchartcsv.py]()

### AbstractDataBase and DataBase

The `AbstractDataBase` class inherits from `OHLCDateTime` and provides critical methods:

- `_load()` - Loads the next data point from the source (abstract method)
- `next()` - Processes the next data point, potentially loading it
- `addfilter()` - Adds a filter for data preprocessing
- `resample()`/`replay()` - Adds resampling/replaying functionality

The `DataBase` class extends `AbstractDataBase` without adding functionality, serving as a concrete base class.

### FeedBase

The `FeedBase` class acts as a factory for data feed instances:

- `getdata()` - Creates, stores, and returns a data feed instance
- `_getdata()` - Creates a data feed without storing it

### Data Loading Flow

The data loading process follows this sequence:

```mermaid
flowchart TD
    Start[Start] --> Load["_load()"]
    Load --> Check1{"Past\nfromdate?"}
    Check1 -- No --> Backwards["backwards()\nDiscard bar"]
    Check1 -- Yes --> Check2{"Beyond\ntodate?"}
    Backwards --> Load
    Check2 -- Yes --> End["Return False\nNo more data"]
    Check2 -- No --> Filters["Apply filters"]
    Filters --> Check3{"Filter\nremoved bar?"}
    Check3 -- Yes --> Load
    Check3 -- No --> Return["Return True\nBar available"]
```

Sources: [backtrader/feed.py:471-536]()

## Data Processing

Backtrader provides powerful data processing capabilities through its filter system:

### Filters

Filters are processors that can modify or discard data bars:

```python
def addfilter(self, p, *args, **kwargs):
    if inspect.isclass(p):
        pobj = p(self, *args, **kwargs)
        self._filters.append((pobj, [], {}))
        
        if hasattr(pobj, 'last'):
            self._ffilters.append((pobj, [], {}))
    else:
        self._filters.append((p, args, kwargs))
```

Sources: [backtrader/feed.py:330-339]()

### Resampling and Replaying

Resampling converts data to a different timeframe (e.g., minutes to days):

```python
def resample(self, **kwargs):
    self.addfilter(Resampler, **kwargs)

def replay(self, **kwargs):
    self.addfilter(Replayer, **kwargs)
```

Sources: [backtrader/feed.py:592-596]()

These methods add appropriate filters that aggregate data into larger timeframes or provide special handling for tick data.

## TimeFrame and DateTime Handling

The `TimeFrame` class defines standard timeframes:

```python
(Ticks, MicroSeconds, Seconds, Minutes,
 Days, Weeks, Months, Years, NoTimeFrame) = range(1, 10)

Names = ['', 'Ticks', 'MicroSeconds', 'Seconds', 'Minutes',
         'Days', 'Weeks', 'Months', 'Years', 'NoTimeFrame']
```

Sources: [backtrader/dataseries.py:33-40]()

Each data feed has an associated timeframe and compression value. For example, a 5-minute data feed would have:
- `timeframe = TimeFrame.Minutes`
- `compression = 5`

DateTime values are stored as numeric values for efficiency, with conversion methods for human-readable formats:

```python
def datetime(self, ago=0, tz=None, naive=True):
    return num2date(self.array[self.idx + ago],
                    tz=tz or self._tz, naive=naive)
```

Sources: [backtrader/linebuffer.py:386-388]()

## Data Flow Mechanism

The following diagram illustrates how data flows through the system:

```mermaid
flowchart TD
    Sources["External Data Sources\n(CSV, Yahoo Finance, APIs)"] --> Feed["Data Feed\n(CSVDataBase, YahooFinanceData)"]
    Feed --> Load["_load() / _loadline()"]
    Load --> Filter["Filters\n(Resampler, Replayer, Custom)"]
    Filter --> DataBuffer["Data Buffers\n(LineBuffer arrays)"]
    DataBuffer --> Strategy["Strategy\n(next() method)"]
    DataBuffer --> Indicators["Indicators\n(MA, RSI, etc.)"]
    
    subgraph "Data Processing Pipeline"
        Load
        Filter
        DataBuffer
    end
```

Sources: [backtrader/feed.py](), [backtrader/lineiterator.py]()

## Common Usage Patterns

### Adding Data to Cerebro

```python
# Basic data addition
cerebro.adddata(bt.feeds.YahooFinanceData(dataname='AAPL'))

# With timeframe specification
data = bt.feeds.YahooFinanceData(
    dataname='AAPL',
    fromdate=datetime(2019, 1, 1),
    todate=datetime(2019, 12, 31),
    timeframe=bt.TimeFrame.Days
)
cerebro.adddata(data)

# With resampling
data = bt.feeds.YahooFinanceData(dataname='AAPL')
data.resample(timeframe=bt.TimeFrame.Weeks, compression=1)
cerebro.adddata(data)
```

### Accessing Data in Strategies

```python
def next(self):
    # Current values
    current_close = self.data.close[0]
    current_high = self.data.high[0]
    
    # Historical values
    prev_close = self.data.close[1]
    prev_high = self.data.high[1]
    
    # Multiple data feeds
    aapl_close = self.datas[0].close[0]
    msft_close = self.datas[1].close[0]
    
    # Date/time access
    current_date = self.data.datetime.date(0)
    current_time = self.data.datetime.time(0)
```

This data handling system is designed to be both intuitive for simple use cases and flexible for advanced scenarios.

---

# Page: Line Series and Buffers

# Line Series and Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/dataseries.py](backtrader/dataseries.py)
- [backtrader/indicator.py](backtrader/indicator.py)
- [backtrader/linebuffer.py](backtrader/linebuffer.py)
- [backtrader/lineiterator.py](backtrader/lineiterator.py)
- [backtrader/lineroot.py](backtrader/lineroot.py)
- [backtrader/lineseries.py](backtrader/lineseries.py)
- [backtrader/metabase.py](backtrader/metabase.py)
- [tests/test_metaclass.py](tests/test_metaclass.py)

</details>



## Purpose and Scope

This document explains the Line Series and Buffer system - the core data structures that handle time series data in backtrader. These components provide the foundation for managing sequential financial data through an intuitive indexing system and are used throughout the framework by indicators, data feeds, and strategies.

For information about data feeds specifically, see [Data Feeds](#3.2). For information on indicators that build upon this system, see [Technical Indicators](#4).

## Core Concepts

The Line Series and Buffer system implements a novel approach to time series data management that simplifies development of trading strategies and indicators. Rather than manually tracking array indices, backtrader uses a relative indexing system where the "current" value is always at index 0, with positive indices representing past values (1 = previous bar, 2 = two bars ago, etc.).

### The Line Hierarchy

```mermaid
classDiagram
    LineRoot <|-- LineSingle
    LineRoot <|-- LineMultiple
    LineSingle <|-- LineBuffer
    LineMultiple <|-- LineSeries
    LineSeries <|-- LineIterator
    LineSeries <|-- DataSeries
    LineIterator <|-- Indicator
    LineIterator <|-- Observer
    LineIterator <|-- Strategy
    DataSeries <|-- OHLC
    
    class LineRoot {
        +_minperiod
        +updateminperiod()
        +operation methods
    }
    
    class LineSingle {
        +addminperiod()
        +incminperiod()
    }
    
    class LineMultiple {
        +lines
        +reset()
    }
    
    class LineBuffer {
        +array
        +idx
        +get()/set()
        +forward()/backwards()
        +home()/advance()
    }
    
    class LineSeries {
        +plotinfo
        +__getattr__()
    }
    
    class LineIterator {
        +prenext()/next()/nextstart()
        +preonce()/once()/oncestart()
        +_minperiod
    }
```

Sources: [backtrader/lineroot.py:61-360](), [backtrader/linebuffer.py:50-384](), [backtrader/lineseries.py:444-573](), [backtrader/lineiterator.py:148-377]()

### The Relative Indexing Model

Backtrader's relative indexing system is built around the concept of a "moving window" in time. As new data points arrive, the underlying arrays grow, but the logical index is adjusted to always make the current bar accessible at index 0.

```mermaid
graph LR
    subgraph "LineBuffer Internal Array"
        direction LR
        A["0"] --- B["1"] --- C["2"] --- D["3"] --- E["4"] --- F["..."]
    end
    
    subgraph "Logical Indexing"
        direction LR
        Z["Current\nBar[0]"] --- Y["One Bar\nAgo[1]"] --- X["Two Bars\nAgo[2]"] --- W["..."]
    end
    
    Z --> C
    Y --> B
    X --> A
```

Sources: [backtrader/linebuffer.py:52-63](), [backtrader/linebuffer.py:162-164]()

## LineBuffer: The Primary Building Block

The `LineBuffer` class is the fundamental component that stores and manages a single time series of values. It provides methods to access, manipulate, and operate on time series data.

### Data Storage

Each `LineBuffer` contains:

1. An internal data array (either a Python `array.array` or a fixed-size `collections.deque`)
2. A logical index pointer (`idx`)
3. Metadata about the current length and capacity

```mermaid
classDiagram
    class LineBuffer {
        +array
        +idx
        +lencount
        +extension
        +mode
        +__getitem__(ago)
        +__setitem__(ago, value)
        +get(ago, size)
        +reset()
        +home()
        +forward()
        +backwards()
        +advance()
    }
```

Sources: [backtrader/linebuffer.py:50-103](), [backtrader/linebuffer.py:102-127]()

### Memory Management Modes

LineBuffer supports two memory management modes:

1. **UnBounded**: Uses a standard array that grows without limits (default)
2. **QBuffer**: Uses a fixed-size circular buffer to conserve memory

```python
# Memory modes
UnBounded = 0  # Grows as needed
QBuffer = 1    # Fixed-size circular buffer
```

Sources: [backtrader/linebuffer.py:73](), [backtrader/linebuffer.py:121-127]()

### Accessing Data

Data in a `LineBuffer` is accessed via relative indexing:

- `buffer[0]` - Current value
- `buffer[1]` - Previous value (one bar ago)
- `buffer[2]` - Value from two bars ago
- etc.

```python
# Accessing data via __getitem__
def __getitem__(self, ago):
    return self.array[self.idx + ago]
```

Sources: [backtrader/linebuffer.py:162-164](), [backtrader/linebuffer.py:165-184]()

### Key Operations

LineBuffer provides several key operations for manipulating the buffer:

- **forward()**: Add a new bar and move the index forward
- **backwards()**: Remove the last bar and move the index backward
- **home()**: Reset the index to the beginning
- **advance()**: Move the index forward without adding data
- **extend()**: Add "future" positions to the buffer

Sources: [backtrader/linebuffer.py:238-299]()

### Line Bindings

LineBuffers can be bound to other LineBuffers, creating a dependency relationship where setting a value in one buffer will automatically set the same value in all bound buffers.

```python
# Adding a binding
def addbinding(self, binding):
    self.bindings.append(binding)
    binding.updateminperiod(self._minperiod)
```

Sources: [backtrader/linebuffer.py:300-311](), [backtrader/linebuffer.py:222-224]()

## LineSeries: Collections of Multiple Lines

The `LineSeries` class manages collections of `LineBuffer` instances, providing a unified interface to access and operate on multiple related time series.

### Line Definition and Aliases

Lines in a `LineSeries` subclass are defined using a class attribute named `lines`, which specifies the names of the lines. These names become attributes that can be used to access the individual line buffers.

```python
# Example line definition (from OHLC class)
class OHLC(DataSeries):
    lines = ('close', 'low', 'high', 'open', 'volume', 'openinterest',)
```

Sources: [backtrader/dataseries.py:107-108](), [backtrader/lineseries.py:444-456]()

### Metaclass Magic

The metaclass `MetaLineSeries` performs significant work during class creation:

1. Processes `lines` definitions to create `LineBuffer` instances
2. Creates accessor attributes for each line
3. Manages plot information for visualization

```mermaid
flowchart TD
    A["Class Definition\nwith 'lines' attribute"] --> B["MetaLineSeries.__new__"]
    B --> C["Create Lines class"]
    C --> D["Create LineBuffer instances"]
    D --> E["Add line accessors\n(line_0, line_1, etc.)"]
    E --> F["Final LineSeries class"]
```

Sources: [backtrader/lineseries.py:305-404](), [backtrader/lineseries.py:416-441]()

### Line Accessors

LineSeries provides multiple ways to access the contained lines:

- Via the `lines` attribute: `series.lines[0]` or `series.lines.close`
- Via direct attribute access: `series.close`
- Via shortcuts: `series.l[0]` or `series.line` (for the first line)

Sources: [backtrader/lineseries.py:424-439](), [backtrader/lineseries.py:457-471]()

## LineIterator: Processing Time Series Data

The `LineIterator` class builds on `LineSeries` to provide mechanisms for iterating through time series data and applying calculations at each step. It forms the foundation for indicators, strategies, and observers.

### Processing Modes

LineIterator supports two processing modes:

1. **next mode**: Process data one bar at a time (default, more memory-efficient)
2. **once mode**: Process all data at once (faster, but uses more memory)

```mermaid
flowchart TD
    subgraph "next mode"
        A1["prenext()"] --> B1["nextstart()"] --> C1["next()"]
    end
    
    subgraph "once mode"
        A2["preonce()"] --> B2["oncestart()"] --> C2["once()"]
    end
    
    D["LineIterator"] --> A1
    D --> A2
    
    E["Cerebro run()"] --> F{"runonce?"}
    F -->|"Yes"| G["Call once mode methods"]
    F -->|"No"| H["Call next mode methods"]
```

Sources: [backtrader/lineiterator.py:148-353](), [backtrader/lineiterator.py:259-319]()

### Minimum Period Handling

LineIterator manages a minimum period (`_minperiod`) that must be reached before producing valid outputs. This is crucial for indicators that require a certain number of bars to calculate meaningful values (e.g., a 20-period moving average needs at least 20 bars).

The system automatically:

1. Tracks the minimum period for each LineIterator
2. Calls appropriate methods based on the current bar count:
   - `prenext()` during the warm-up period
   - `nextstart()` on the first valid bar
   - `next()` for all subsequent bars

Sources: [backtrader/lineiterator.py:119-126](), [backtrader/lineiterator.py:269-284](), [backtrader/lineiterator.py:332-353]()

## Data Dependencies and Clocks

LineIterators maintain references to their data sources and use the first data source as a "clock" to synchronize calculations.

```mermaid
classDiagram
    LineIterator "1" *-- "many" Data
    LineIterator -- Clock
    
    class LineIterator {
        +datas[]
        +_clock
        +_next()
        +_once()
    }
    
    class Data {
        +lines
    }
    
    class Clock {
        +len()
    }
    
    note for LineIterator "First data source acts as clock"
    Clock <.. Data
```

Sources: [backtrader/lineiterator.py:80-115](), [backtrader/lineiterator.py:259-291]()

## Line Operations and Arithmetic

The Line system supports arithmetic operations, allowing lines to be combined using standard Python operators (+, -, *, /, etc.). These operations create new LineBuffer instances that automatically update as their inputs change.

### Operation Classes

- `LinesOperation`: Handles operations with two operands
- `LineOwnOperation`: Handles operations with a single operand

```mermaid
classDiagram
    LineActions <|-- LinesOperation
    LineActions <|-- LineOwnOperation
    
    class LineActions {
        +_next()
        +_once()
    }
    
    class LinesOperation {
        +operation
        +a
        +b
        +next()
        +once()
    }
    
    class LineOwnOperation {
        +operation
        +a
        +next()
        +once()
    }
```

Sources: [backtrader/linebuffer.py:705-829](), [backtrader/lineroot.py:174-288]()

## Integration in the Ecosystem

The Line Series and Buffer system forms the foundation for several key components in the Backtrader ecosystem:

### Indicators

Indicators are specialized LineIterators that transform input data into technical signals (e.g., moving averages, oscillators).

```python
# Simple indicator example
class SimpleMovingAverage(Indicator):
    lines = ('sma',)  # Define output line
    params = (('period', 20),)  # Define parameters
    
    def next(self):
        self.lines.sma[0] = sum(self.data.close.get(size=self.p.period)) / self.p.period
```

Sources: [backtrader/indicator.py:90-136](), [backtrader/lineiterator.py:393-398]()

### Data Feeds

Data feeds use the DataSeries class (which extends LineSeries) to store OHLCV data.

```python
# DataSeries provides standard financial data lines
class OHLC(DataSeries):
    lines = ('close', 'low', 'high', 'open', 'volume', 'openinterest',)
```

Sources: [backtrader/dataseries.py:60-104](), [backtrader/dataseries.py:107-108]()

### Strategies

Strategies access data and indicators through the Line system's consistent interface.

```python
# Example strategy access pattern
def next(self):
    if self.sma[0] > self.data.close[0]:  # Current SMA > current close
        # Do something...
    elif self.sma[0] < self.data.close[1]:  # Current SMA < previous close
        # Do something else...
```

Sources: [backtrader/lineiterator.py:349-353]()

## Summary

The Line Series and Buffer system provides a powerful and intuitive framework for managing time series data in Backtrader:

1. **Relative indexing** makes working with time series data intuitive
2. **Consistent interface** across all components (data feeds, indicators, strategies)
3. **Automatic dependency management** ensures calculations happen in the correct order
4. **Memory management modes** for balancing performance and resource usage
5. **Rich operations** make creating complex calculations straightforward

This foundational system enables the development of sophisticated trading strategies and indicators while hiding much of the complexity of time series data management.

---

# Page: Data Feeds

# Data Feeds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/feed.py](backtrader/feed.py)
- [backtrader/feeds/__init__.py](backtrader/feeds/__init__.py)
- [backtrader/feeds/chainer.py](backtrader/feeds/chainer.py)
- [backtrader/feeds/influxfeed.py](backtrader/feeds/influxfeed.py)
- [backtrader/feeds/quandl.py](backtrader/feeds/quandl.py)
- [backtrader/feeds/rollover.py](backtrader/feeds/rollover.py)
- [backtrader/feeds/vchartcsv.py](backtrader/feeds/vchartcsv.py)
- [backtrader/feeds/vchartfile.py](backtrader/feeds/vchartfile.py)
- [backtrader/feeds/yahoo.py](backtrader/feeds/yahoo.py)
- [backtrader/stores/__init__.py](backtrader/stores/__init__.py)
- [backtrader/stores/vchartfile.py](backtrader/stores/vchartfile.py)
- [samples/rollover/rollover.py](samples/rollover/rollover.py)

</details>



## Introduction

Data Feeds are a core component of the Backtrader framework, providing market data to strategies for backtesting and live trading. They handle the loading, parsing, and preprocessing of price data from various sources into a standardized format that can be consumed by strategies, indicators, and other components.

For information on how data is stored internally in the framework, see [Line Series and Buffers](#3.1). For details on how to transform data timeframes, see [Resampling and Replaying](#3.3).

Sources: [backtrader/feed.py:121-140](). [backtrader/feed.py:598-635]()

## Core Data Feed Hierarchy

Data Feeds in Backtrader follow a class hierarchy that facilitates extensibility and specialization:

```mermaid
classDiagram
    MetaAbstractDataBase --> AbstractDataBase: metaclass for
    AbstractDataBase <|-- DataBase: inherits from
    DataBase <|-- CSVDataBase: inherits from
    MetaCSVDataBase --> CSVDataBase: metaclass for
    AbstractDataBase <|-- DataClone: inherits from
    
    FeedBase --> DataBase: creates
    FeedBase <|-- CSVFeedBase: inherits from
    
    CSVDataBase <|-- YahooFinanceCSVData: inherits from
    CSVDataBase <|-- QuandlCSV: inherits from
    CSVDataBase <|-- VChartCSVData: inherits from
    
    YahooFinanceCSVData <|-- YahooFinanceData: inherits from
    
    DataBase <|-- RollOver: inherits from
    DataBase <|-- Chainer: inherits from
    DataBase <|-- InfluxDB: inherits from
    
    class AbstractDataBase {
        +params
        +start()
        +stop()
        +_load()
        +preload()
        +haslivedata()
        +islive()
    }
    
    class DataBase {
    }
    
    class CSVDataBase {
        +params(headers, separator)
        +_loadline()
    }
    
    class FeedBase {
        +getdata()
        +_getdata()
    }
```

Sources: [backtrader/feed.py:41-121](), [backtrader/feed.py:599-635](), [backtrader/feed.py:637-647](), [backtrader/feed.py:649-726](), [backtrader/feed.py:728-734]()

## Standard Data Feed Parameters

All data feeds inherit a common set of parameters that control behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dataname` | `None` | Data source identifier (filename, ticker, etc.) |
| `name` | `''` | Identifier for the data series |
| `timeframe` | `TimeFrame.Days` | Bar timeframe (Days, Minutes, etc.) |
| `compression` | `1` | Bar compression factor |
| `fromdate` | `None` | Starting date for data loading |
| `todate` | `None` | Ending date for data loading |
| `sessionstart` | `None` | Session starting time |
| `sessionend` | `None` | Session ending time |
| `filters` | `[]` | Data filters to apply |
| `tz` | `None` | Timezone for output data |
| `tzinput` | `None` | Timezone of input data |
| `qcheck` | `0.0` | Timeout for checking live data |
| `calendar` | `None` | Trading calendar for date calculations |

Sources: [backtrader/feed.py:125-138]()

## Data Loading Process

The data loading process involves several key steps:

```mermaid
flowchart TD
    A["start()"] --> B["_load()"]
    B --> C{"Successful?"}
    C -->|"Yes"| D["Process dates"]
    C -->|"No"| E["Return False"]
    D --> F["Apply filters"]
    F --> G{"Bar passes\nfilters?"}
    G -->|"Yes"| H["Return True"]
    G -->|"No"| B
    
    subgraph "AbstractDataBase"
    A
    end
    
    subgraph "Specific Data Implementation"
    B
    end
    
    subgraph "AbstractDataBase.load()"
    C
    D
    E
    F
    G
    H
    end
```

The key methods involved in data loading are:

1. `start()`: Initializes the data feed, opening files or connections
2. `_load()`: Implemented by subclasses to load a single data point
3. `load()`: Processes the loaded data and applies filters
4. `preload()`: Pre-loads all available data points
5. `_fromstack()`: Handles data buffering and stashing for filters

Sources: [backtrader/feed.py:167-207](), [backtrader/feed.py:401-436](), [backtrader/feed.py:438-462](), [backtrader/feed.py:471-540](), [backtrader/feed.py:538-540]()

## Built-in Data Feeds

Backtrader includes several built-in data feeds for common data sources:

### CSV-Based Data Feeds

CSVDataBase is a base class for loading data from CSV files with method `_loadline()` that must be overridden by subclasses.

```mermaid
classDiagram
    CSVDataBase <|-- YahooFinanceCSVData: inherits from
    CSVDataBase <|-- QuandlCSV: inherits from
    CSVDataBase <|-- VChartCSVData: inherits from
    CSVDataBase <|-- BTCSVData: inherits from
    CSVDataBase <|-- SierraChartCSVData: inherits from
    CSVDataBase <|-- MT4CSVData: inherits from
    
    YahooFinanceCSVData <|-- YahooFinanceData: inherits from
    QuandlCSV <|-- Quandl: inherits from
    
    class CSVDataBase {
        +params(headers, separator)
        +start()
        +stop()
        +_loadline()
    }
    
    class YahooFinanceCSVData {
        +params(reverse, adjclose, adjvolume)
        +_loadline()
    }
    
    class YahooFinanceData {
        +params(proxies, period, urlhist, urldown)
        +start_v7()
    }
    
    class QuandlCSV {
        +params(reverse, adjclose)
        +_loadline()
    }
    
    class Quandl {
        +params(baseurl, apikey, dataset)
        +start()
    }
    
    class VChartCSVData {
        +_loadline()
    }
```

#### Yahoo Finance

Supports both pre-downloaded Yahoo CSV files and direct downloads:

- **YahooFinanceCSVData**: For parsing Yahoo Finance CSV data files
- **YahooFinanceData**: For directly downloading data from Yahoo Finance servers

Features:
- Dividend/split adjusted prices
- Volume adjustment
- Support for multiple timeframes (daily, weekly, monthly)

Sources: [backtrader/feeds/yahoo.py:37-177](), [backtrader/feeds/yahoo.py:196-356]()

#### Quandl

Supports both pre-downloaded Quandl CSV files and direct downloads:

- **QuandlCSV**: For parsing Quandl CSV data files
- **Quandl**: For directly downloading data from Quandl servers

Features:
- API key support
- Date range filtering
- Support for different datasets

Sources: [backtrader/feeds/quandl.py:39-129](), [backtrader/feeds/quandl.py:131-239]()

#### Other CSV Formats

- **VChartCSVData**: For Visual Chart exported CSV files
- **BTCSVData**: Native backtrader CSV format
- **MT4CSVData**: MetaTrader 4 CSV format
- **SierraChartCSVData**: Sierra Chart CSV format

Sources: [backtrader/feeds/vchartcsv.py:31-87](), [backtrader/feeds/__init__.py:25-34]()

### Other Data Feeds

```mermaid
classDiagram
    DataBase <|-- InfluxDB: inherits from
    DataBase <|-- PandasData: inherits from
    DataBase <|-- VChartFile: inherits from
    DataBase <|-- IBData: inherits from
    DataBase <|-- OandaData: inherits from
    
    class InfluxDB {
        +params(host, port, username, password)
        +start()
        +_load()
    }
    
    class PandasData {
        +params(dataname, datetime, open, high, low)
        +start()
        +_load()
    }
    
    class VChartFile {
        +start()
        +_load()
    }
    
    class IBData {
        +params
        +islive()
    }
    
    class OandaData {
        +params
        +islive() 
    }
```

- **InfluxDB**: Time-series database integration
- **PandasData**: Integration with pandas DataFrames
- **VChartFile**: Visual Chart binary file format
- **IBData**: Interactive Brokers data feed (live and historical)
- **OandaData**: Oanda forex data feed (live and historical)

Sources: [backtrader/feeds/influxfeed.py:41-115](), [backtrader/feeds/__init__.py:33-48]()

## Special Data Feed Features

### Filter, Resampling and Replay

Data feeds can be further processed using:

- **Filters**: Custom transformations for data points
- **Resampling**: Converting to a different timeframe
- **Replaying**: Replaying historical data with finer detail

```python
data = YahooFinanceData(...)
data.resample(timeframe=bt.TimeFrame.Days, compression=3)  # 3-day bars
data.replay(timeframe=bt.TimeFrame.Minutes, compression=5)  # 5-min detail
data.addfilter(CustomFilter)  # Apply custom filter
```

Sources: [backtrader/feed.py:592-596](), [backtrader/feed.py:326-340]()

### Rollover and Chaining

For handling futures contracts or combining multiple data sources:

- **RollOver**: Switches between data sources based on conditions
- **Chainer**: Concatenates multiple data sources sequentially

```mermaid
flowchart TD
    A["RollOver (Multiple Data Feeds)"] --> B["checkdate()"]
    B -->|"True"| C["checkcondition()"]
    C -->|"True"| D["Switch to Next Future"]
    B -->|"False"| E["Continue with Current"]
    C -->|"False"| E
    
    F["Chainer (Multiple Data Feeds)"] --> G["Sequential Processing"]
    G --> H["Return Data Points in Order"]
    
    subgraph "RollOver"
    A
    B
    C
    D
    E
    end
    
    subgraph "Chainer"
    F
    G
    H
    end
```

#### RollOver

Used primarily for futures contracts to smoothly transition from one expiration to the next:

- **checkdate**: Function to determine if a date is eligible for rollover
- **checkcondition**: Function to determine if market conditions support rollover

Sources: [backtrader/feeds/rollover.py:48-205](), [samples/rollover/rollover.py:56-85]()

#### Chainer

Combines multiple data sources in sequential order:

- Ensures time continuity between data sources
- Useful for historical data split across multiple files or sources

Sources: [backtrader/feeds/chainer.py:49-105]()

## Creating Custom Data Feeds

To create a custom data feed:

1. Inherit from `CSVDataBase` for CSV-based data
2. Override `_loadline()` to parse your data format

Or for non-CSV data:

1. Inherit from `DataBase`
2. Override `_load()` to get your data
3. Implement `start()` and `stop()` to handle connections/resources

Example structure for a custom data feed:

```python
class MyCustomCSVData(bt.feeds.CSVDataBase):
    params = (
        ('datetime', 0),  # Column index for datetime
        ('open', 1),      # Column index for open
        # ... other column indices
    )
    
    def _loadline(self, linetokens):
        # Parse the CSV line and populate self.lines
        # Return True on success, False otherwise
```

Sources: [backtrader/feed.py:649-726](), [backtrader/feed.py:538-540]()

## Live Data Feeds

Backtrader supports live data feeds through:

1. The `haslivedata()` and `islive()` methods
2. Notification system for status updates (`put_notification`, `get_notifications`)
3. Status codes for connections (CONNECTED, DISCONNECTED, etc.)

Live feeds need special handling:

- They return `islive()=True` to notify Cerebro to deactivate preloading
- They implement connection management and error handling
- They use `qcheck` parameter for timeout control

Sources: [backtrader/feed.py:141-146](), [backtrader/feed.py:258-278](), [backtrader/feed.py:261-267]()

## Time Zone Handling

Data feeds handle timezone conversion using:

- `tz` parameter: Output timezone
- `tzinput` parameter: Input data timezone
- `_gettz()` and `_gettzinput()` methods
- `date2num()` and `num2date()` for conversion

This ensures all data is converted to a consistent datetime format internally.

Sources: [backtrader/feed.py:233-256](), [backtrader/feed.py:168-188](), [backtrader/feed.py:496-504]()

---

# Page: Resampling and Replaying

# Resampling and Replaying

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/brokers/ibbroker.py](backtrader/brokers/ibbroker.py)
- [backtrader/feed.py](backtrader/feed.py)
- [backtrader/feeds/ibdata.py](backtrader/feeds/ibdata.py)
- [backtrader/feeds/vchartcsv.py](backtrader/feeds/vchartcsv.py)
- [backtrader/feeds/yahoo.py](backtrader/feeds/yahoo.py)
- [backtrader/resamplerfilter.py](backtrader/resamplerfilter.py)
- [backtrader/stores/ibstore.py](backtrader/stores/ibstore.py)
- [samples/ib-cash-bid-ask/ib-cash-bid-ask.py](samples/ib-cash-bid-ask/ib-cash-bid-ask.py)
- [samples/ibtest/ibtest.py](samples/ibtest/ibtest.py)

</details>



This document covers Backtrader's mechanisms for changing timeframes by resampling or replaying data. These powerful features allow traders to transform data from one timeframe to another (like converting 1-minute bars to hourly bars) or simulate how bars are built in real-time. For information about data feeds in general, see [Data Feeds](#3.2).

## Overview

Resampling and replaying are two mechanisms that allow changing the timeframe of incoming data to a larger timeframe. While they serve similar purposes, they operate differently:

- **Resampling**: Converts data from a smaller timeframe to a larger one by aggregating values. For example, combining five 1-minute bars into a single 5-minute bar.

- **Replaying**: Simulates real-time bar building. It updates the current bar with each new tick/bar, only delivering complete bars when the timeframe boundary is reached.

```mermaid
flowchart TD
    subgraph "Input Data"
        orig["Original Data\n(e.g., 1-minute bars)"]
    end

    subgraph "Transformation"
        r1["Resampling"] 
        r2["Replaying"]
    end

    subgraph "Output Data"
        tr1["Resampled Data\n(e.g., 5-minute bars)"]
        tr2["Replayed Data\n(e.g., 5-minute bars)"]
    end

    orig --> r1
    orig --> r2
    r1 --> tr1
    r2 --> tr2

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [backtrader/resamplerfilter.py:435-446](backtrader/resamplerfilter.py:435-446), [backtrader/resamplerfilter.py:563-578](backtrader/resamplerfilter.py:563-578)

## Key Components

Resampling and replaying are implemented as filters that can be applied to data feeds:

```mermaid
classDiagram
    _BaseResampler <|-- Resampler
    _BaseResampler <|-- Replayer
    AbstractDataBase --> Resampler : uses
    AbstractDataBase --> Replayer : uses
    Resampler <|-- ResamplerTicks
    Resampler <|-- ResamplerSeconds
    Resampler <|-- ResamplerMinutes
    Resampler <|-- ResamplerDaily
    Resampler <|-- ResamplerWeekly
    Resampler <|-- ResamplerMonthly
    Resampler <|-- ResamplerYearly
    Replayer <|-- ReplayerTicks
    Replayer <|-- ReplayerSeconds
    Replayer <|-- ReplayerMinutes

    class _BaseResampler {
        +params(bar2edge, adjbartime, rightedge, etc.)
        +__init__(data)
        +_checkbarover(data, fromcheck, forcedata)
        +_barover(data)
        +_dataonedge(data)
        +_adjusttime(greater, forcedata)
    }
    
    class Resampler {
        +replaying = False
        +__call__(data, fromcheck, forcedata)
        +last(data)
    }
    
    class Replayer {
        +replaying = True
        +__call__(data, fromcheck, forcedata)
    }
    
    class AbstractDataBase {
        +resample(**kwargs)
        +replay(**kwargs)
    }
```

Sources: [backtrader/resamplerfilter.py:96-201](backtrader/resamplerfilter.py:96-201), [backtrader/feed.py:592-596](backtrader/feed.py:592-596)

## Resampling in Detail

Resampling aggregates data from smaller timeframes to create bars in larger timeframes. For example, combining tick data into minute bars, or minute bars into hourly bars.

### How Resampling Works

1. When new data arrives, it's added to a current "building" bar
2. The system checks if it's time to close and deliver this bar
3. If a timeframe boundary is reached, the bar is delivered
4. A new bar begins accumulating data

### Example Flow

```mermaid
sequenceDiagram
    participant Data as Data Feed
    participant Resampler
    participant Strategy
    
    Data->>Resampler: New tick/bar
    Resampler->>Resampler: Add to current bar
    Resampler->>Resampler: Check if bar is complete
    
    alt Bar is complete
        Resampler->>Strategy: Deliver completed bar
        Resampler->>Resampler: Start new bar
    else Bar is not complete
        Resampler->>Resampler: Continue accumulating data
    end
```

Sources: [backtrader/resamplerfilter.py:435-467](backtrader/resamplerfilter.py:435-467), [backtrader/resamplerfilter.py:494-559](backtrader/resamplerfilter.py:494-559)

### Parameters for Resampling

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bar2edge` | `True` | Aligns bars to time boundaries (e.g., 5-minute bars at xx:00, xx:05, xx:10, etc.) |
| `adjbartime` | `True` | Adjusts the time of delivered bars to the boundary |
| `rightedge` | `True` | Uses the right edge of time boundaries for time setting |
| `timeframe` | `TimeFrame.Days` | Target timeframe for resampling |
| `compression` | `1` | Compression factor for the target timeframe |

Sources: [backtrader/resamplerfilter.py:97-109](backtrader/resamplerfilter.py:97-109), [backtrader/resamplerfilter.py:440-474](backtrader/resamplerfilter.py:440-474)

## Replaying in Detail

Replaying simulates how bars are built in real-time. It updates the current bar with each new data point but only delivers complete bars when the timeframe boundary is reached.

### How Replaying Works

1. When new data arrives, it updates the current bar
2. The current bar is constantly updated without delivering intermediate states
3. Only when a timeframe boundary is reached, the bar is "completed"
4. The strategy only sees complete bars, as it would in real-time trading

### Example Flow

```mermaid
sequenceDiagram
    participant Data as Data Feed
    participant Replayer
    participant Strategy
    
    Data->>Replayer: New tick/bar
    Replayer->>Replayer: Update current bar
    Replayer->>Strategy: Update with current state (not a new bar)
    Replayer->>Replayer: Check if bar is complete
    
    alt Bar is complete
        Replayer->>Replayer: Mark bar as complete
        Replayer->>Replayer: Start new bar
    end
```

Sources: [backtrader/resamplerfilter.py:563-601](backtrader/resamplerfilter.py:563-601), [backtrader/resamplerfilter.py:615-700](backtrader/resamplerfilter.py:615-700)

### Parameters for Replaying

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bar2edge` | `True` | Aligns bars to time boundaries |
| `adjbartime` | `False` | Does NOT adjust the time of delivered bars (unlike Resampling) |
| `rightedge` | `True` | Uses the right edge of time boundaries for time setting |
| `timeframe` | `TimeFrame.Days` | Target timeframe for replaying |
| `compression` | `1` | Compression factor for the target timeframe |

Sources: [backtrader/resamplerfilter.py:97-109](backtrader/resamplerfilter.py:97-109), [backtrader/resamplerfilter.py:607-611](backtrader/resamplerfilter.py:607-611)

## Differences Between Resampling and Replaying

The key differences between resampling and replaying are:

1. **Bar Delivery**:
   - **Resampling**: Delivers a bar once enough data is collected
   - **Replaying**: Only delivers a complete bar when the timeframe boundary is reached

2. **Time Adjustment**:
   - **Resampling**: Defaults to adjusting time (`adjbartime=True`)
   - **Replaying**: Defaults to NOT adjusting time (`adjbartime=False`)

3. **Strategy Behavior**:
   - **Resampling**: Strategy processes each new resampled bar
   - **Replaying**: Strategy processes continuous updates until a bar is complete

4. **Simulation Fidelity**:
   - **Resampling**: Faster, but less realistic
   - **Replaying**: Slower, but more accurately simulates real-time trading

```mermaid
flowchart LR
    subgraph "1-minute Bars"
        b1["9:01"] --> b2["9:02"] --> b3["9:03"] --> b4["9:04"] --> b5["9:05"]
    end
    
    subgraph "Resampling (5-minute)"
        rs["Process at 9:05\nDeliver 9:01-9:05 bar"]
    end
    
    subgraph "Replaying (5-minute)"
        rp1["Update at 9:01\nNo Bar"] --> rp2["Update at 9:02\nNo Bar"] --> rp3["Update at 9:03\nNo Bar"] --> rp4["Update at 9:04\nNo Bar"] --> rp5["Complete at 9:05\nDeliver 9:01-9:05 bar"]
    end
    
    b5 --> rs
    b1 --> rp1
    b2 --> rp2
    b3 --> rp3
    b4 --> rp4
    b5 --> rp5
```

Sources: [backtrader/resamplerfilter.py:440-474](backtrader/resamplerfilter.py:440-474), [backtrader/resamplerfilter.py:607-611](backtrader/resamplerfilter.py:607-611)

## Usage in Backtrader

### Direct Method on Data Feeds

```python
# Apply directly to a data feed
data = bt.feeds.YahooFinanceData(dataname='AAPL', fromdate=datetime(2020, 1, 1))
data.resample(timeframe=bt.TimeFrame.Days, compression=5)  # 5-day resampling
```

Sources: [backtrader/feed.py:592-596](backtrader/feed.py:592-596)

### Using Cerebro Methods

```python
# Create a Cerebro instance
cerebro = bt.Cerebro()

# Add data with resampling
data = bt.feeds.YahooFinanceData(dataname='AAPL', fromdate=datetime(2020, 1, 1))
cerebro.resampledata(data, timeframe=bt.TimeFrame.Days, compression=5)

# Alternative: add data with replaying
cerebro.replaydata(data, timeframe=bt.TimeFrame.Days, compression=5)
```

These methods are commonly used when you want to convert data from one timeframe to another while retaining the original data for reference.

Sources: [samples/ibtest/ibtest.py:290-306](samples/ibtest/ibtest.py:290-306)

## Timeframe Options

Backtrader supports various timeframes that can be used with resampling and replaying:

| TimeFrame | Description |
|-----------|-------------|
| `Ticks` | Individual ticks/trades |
| `MicroSeconds` | Microsecond bars |
| `Seconds` | Second bars |
| `Minutes` | Minute bars |
| `Days` | Daily bars |
| `Weeks` | Weekly bars |
| `Months` | Monthly bars |
| `Years` | Yearly bars |

Each timeframe can be compressed (e.g., 5-minute bars, 3-day bars) using the `compression` parameter.

Sources: [backtrader/resamplerfilter.py:703-728](backtrader/resamplerfilter.py:703-728)

## Common Use Cases

### 1. Building Higher Timeframe Charts from Intraday Data

```python
# Convert 1-minute data to hourly data
cerebro.resampledata(data1min, timeframe=bt.TimeFrame.Minutes, compression=60)
```

### 2. Real-Time Trading Simulation

```python
# Simulate real-time building of 5-minute bars from tick data
cerebro.replaydata(tickdata, timeframe=bt.TimeFrame.Minutes, compression=5)
```

### 3. Multiple Timeframe Analysis

```python
# Original data plus a resampled version
cerebro.adddata(data)  # Original timeframe
cerebro.resampledata(data, timeframe=bt.TimeFrame.Weeks)  # Weekly resampled
```

Sources: [samples/ib-cash-bid-ask/ib-cash-bid-ask.py:92-104](samples/ib-cash-bid-ask/ib-cash-bid-ask.py:92-104)

## Internal Architecture

Under the hood, resampling and replaying are implemented as data filters. A data feed passes through these filters, which aggregate and transform the data before it reaches the strategy.

```mermaid
flowchart TD
    df["Data Feed"] --> Filter["Filter System"]
    Filter --> |If resampling enabled| R["Resampler"]
    Filter --> |If replaying enabled| RP["Replayer"]
    Filter --> |Other filters| OF["Other Filters"]
    R --> S["Strategy"]
    RP --> S
    OF --> S
    
    subgraph "Resampler/Replayer Internals"
        BS["Bar State"] --> CB["Check Bar Completion"]
        CB --> |Complete| DB["Deliver Bar"]
        CB --> |Not Complete| UB["Update Bar"]
        UB --> BS
    end
```

When resampling or replaying is added to a data feed, the following happens:

1. The data source's `_timeframe` and `_compression` attributes are modified to reflect the target
2. A flag (`resampling` or `replaying`) is set on the data source
3. The filter is added to the data's filter list, which processes each new data point

Sources: [backtrader/feed.py:592-596](backtrader/feed.py:592-596), [backtrader/resamplerfilter.py:126-130](backtrader/resamplerfilter.py:126-130)

## Key Implementation Details

### Time Edge Alignment

When `bar2edge=True` (default), bars are aligned to timeframe boundaries:
- 5-minute bars are aligned to xx:00, xx:05, xx:10, etc.
- Daily bars are aligned to the end of the trading session
- Weekly bars are aligned to the end of the week

The exact alignment can be influenced by:
- `rightedge`: Whether to use the start or end of the period as the timestamp
- `adjbartime`: Whether to adjust the bar's time to match the boundary

Sources: [backtrader/resamplerfilter.py:242-283](backtrader/resamplerfilter.py:242-283), [backtrader/resamplerfilter.py:362-432](backtrader/resamplerfilter.py:362-432)

### Handling Late Data

Both resampling and replaying can handle "late" data - data points that arrive after their timeframe has already been processed. The parameter `takelate` (default: `True`) controls whether these data points are included or ignored.

This is particularly important for live trading where data can sometimes arrive out of sequence.

Sources: [backtrader/resamplerfilter.py:106-106](backtrader/resamplerfilter.py:106-106), [backtrader/resamplerfilter.py:500-510](backtrader/resamplerfilter.py:500-510)

## Conclusion

Resampling and replaying provide powerful capabilities for changing timeframes and simulating real-time trading conditions in Backtrader. By understanding the differences between these approaches, you can choose the right one for your specific trading strategy and backtesting needs.

- Use **resampling** when you simply need higher timeframe data and are less concerned with simulating real-time bar building.
- Use **replaying** when you want to more accurately simulate how your strategy would perform with real-time data.

For more information about related data handling features, see [Data Feeds](#3.2) and [Date and Time Handling](#3.4).

---

# Page: Date and Time Handling

# Date and Time Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/feed.py](backtrader/feed.py)
- [backtrader/feeds/vchartcsv.py](backtrader/feeds/vchartcsv.py)
- [backtrader/feeds/yahoo.py](backtrader/feeds/yahoo.py)
- [backtrader/utils/date.py](backtrader/utils/date.py)
- [backtrader/utils/dateintern.py](backtrader/utils/dateintern.py)

</details>



Backtrader's date and time handling system provides essential functionality for precise temporal data management throughout the backtesting framework. This page documents how dates and times are represented internally, how conversions between different formats occur, how timezones are managed, and how date-related parameters affect data processing.

For information about data feeds and data loading, see [Data Feeds](#3.2).
For details on how time frames are used for resampling, see [Resampling and Replaying](#3.3).

## Date Representation System

Backtrader represents dates and times internally as numerical values for efficient storage, comparison, and calculation.

### Internal Numerical Format

Dates are stored as floating-point numbers where:
- The integer part represents the ordinal day (days since January 1, 0001)
- The fractional part represents the time of day

For example:
- `737791.0` represents 2020-01-01 00:00:00
- `737791.5` represents 2020-01-01 12:00:00 (noon)

```mermaid
graph LR
    A["Python datetime"] -->|"date2num()"| B["Numerical format<br>(float value)"]
    B -->|"num2date()"| A
    C["Python date"] -->|"date2num()"| B
    D["Python time"] -->|"time2num()"| E["Fractional day<br>(float value)"]
    E -->|"num2time()"| D
```

Sources: [backtrader/utils/dateintern.py:149-240](), [backtrader/utils/date.py:1-29]()

### Conversion Constants

The numerical conversions use these constants:

```
HOURS_PER_DAY = 24.0
MINUTES_PER_HOUR = 60.0
SECONDS_PER_MINUTE = 60.0
MUSECONDS_PER_SECOND = 1e6
MINUTES_PER_DAY = MINUTES_PER_HOUR * HOURS_PER_DAY
SECONDS_PER_DAY = SECONDS_PER_MINUTE * MINUTES_PER_DAY
MUSECONDS_PER_DAY = MUSECONDS_PER_SECOND * SECONDS_PER_DAY
```

Sources: [backtrader/utils/dateintern.py:140-146]()

### Core Conversion Functions

| Function | Purpose |
|----------|---------|
| `date2num(dt, tz=None)` | Converts a datetime object to a numerical value |
| `num2date(x, tz=None, naive=True)` | Converts a numerical value to a datetime object |
| `time2num(tm)` | Converts a time object to a numerical value (fraction of a day) |
| `num2time(num, tz=None, naive=True)` | Converts a numerical value to a time object |
| `num2dt(num, tz=None, naive=True)` | Converts a numerical value to a date object |

These functions handle the conversion between Python's standard datetime objects and Backtrader's internal numerical representation.

Sources: [backtrader/utils/dateintern.py:149-240](), [backtrader/utils/date.py:25-29]()

## Timezone Management

Backtrader provides built-in timezone support to correctly handle data from different timezones.

### Available Timezone Objects

| Object | Description |
|--------|-------------|
| `UTC` | Timezone object representing UTC |
| `TZLocal` | Timezone object representing the local system timezone |

Sources: [backtrader/utils/dateintern.py:87-137]()

### Timezone Configuration Parameters

Data feeds can be configured with timezone parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `tz` | Output timezone for the data | `None` |
| `tzinput` | Input timezone for the data | `None` |

When set to `None`, datetime objects are generally treated as UTC or naive, depending on context.

Sources: [backtrader/feed.py:126-138]()

### Timezone Parsing System

```mermaid
flowchart TD
    A["tzparse(tz)"] --> B{"Is tz None or<br>not a string?"}
    B -->|"Yes"| C["Return Localizer(tz)"]
    B -->|"No"| D{"Is pytz<br>available?"}
    D -->|"No"| C
    D -->|"Yes"| E{"Is tz a known<br>timezone name?"}
    E -->|"No"| C
    E -->|"Yes"| F["Return pytz.timezone(tz)"]
```

The `tzparse` function provides a flexible way to interpret timezone specifications. If the popular `pytz` package is available, timezone strings will be interpreted using it. Otherwise, Backtrader falls back to a basic timezone handling mechanism.

Sources: [backtrader/utils/dateintern.py:48-70]()

### The Localizer Function

The `Localizer` function ensures that timezone objects have a `localize` method by dynamically adding one if needed. This provides a standardized API for localizing datetime objects regardless of the underlying timezone implementation.

```python
def Localizer(tz):
    import types

    def localize(self, dt):
        return dt.replace(tzinfo=self)

    if tz is not None and not hasattr(tz, 'localize'):
        # patch the tz instance with a bound method
        tz.localize = types.MethodType(localize, tz)

    return tz
```

Sources: [backtrader/utils/dateintern.py:73-83]()

## Date Processing in Data Feeds

When data feeds are initialized and data is loaded, dates and times are processed according to various parameters.

### Date Filter Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `fromdate` | Start date for processing data | `None` (beginning of data) |
| `todate` | End date for processing data | `None` (end of data) |

These parameters control which data points are included in the backtest based on their dates.

Sources: [backtrader/feed.py:126-138](), [backtrader/feed.py:170-188]()

### Session Time Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sessionstart` | Time when the trading session starts | `datetime.time.min` |
| `sessionend` | Time when the trading session ends | `datetime.time(23, 59, 59, 999990)` |

These parameters define the boundaries of a trading session, which is important for intraday data and for determining when a trading day ends.

Sources: [backtrader/feed.py:79-90]()

### Date and Time Initialization Flow

During data feed initialization, date and time parameters are processed to ensure they're in the correct format:

```mermaid
flowchart TD
    A["DataFeed initialization"] --> B["Process date parameters"]
    B --> C{"Convert fromdate<br>if needed"}
    C --> D{"Convert todate<br>if needed"}
    D --> E{"Process sessionstart<br>and sessionend"}
    E --> F["Setup timezones"]
    F --> G["Convert fromdate/todate<br>to numerical format"]
    G --> H["Data feed ready<br>for loading"]
```

Sources: [backtrader/feed.py:167-188]()

## Date Filtering During Data Loading

When data is loaded, date filtering is applied based on the `fromdate` and `todate` parameters:

```mermaid
flowchart TD
    A["Load data point"] --> B["Convert datetime to numerical format"]
    B --> C{"Apply timezone<br>conversion if needed"}
    C --> D{"Is dt < fromdate?"}
    D -->|"Yes"| E["Skip record"]
    E --> A
    D -->|"No"| F{"Is dt > todate?"}
    F -->|"Yes"| G["End data loading"]
    F -->|"No"| H["Process record"]
    H --> I["Pass through data filters"]
    I --> A
```

Sources: [backtrader/feed.py:471-536]()

## Trading Calendars

Backtrader supports trading calendars to define which days are trading days. This is configured through the `calendar` parameter:

```python
self._calendar = cal = self.p.calendar
if cal is None:
    self._calendar = self._env._tradingcal
elif isinstance(cal, string_types):
    self._calendar = PandasMarketCalendar(calendar=cal)
```

Calendars are used to determine the end of session (EOS) for each trading day:

```mermaid
flowchart TD
    A["_getnexteos()"] --> B{"Is calendar<br>available?"}
    B -->|"No"| C["Create EOS from<br>sessionend"]
    B -->|"Yes"| D["Get EOS from<br>calendar.schedule()"]
    C --> E["Convert to<br>numerical format"]
    D --> E
    E --> F["Return EOS"]
```

Sources: [backtrader/feed.py:211-235](), [backtrader/feed.py:194-199]()

## Example: Date Processing in Yahoo Finance Data Feed

The Yahoo Finance data feed demonstrates how date strings are parsed and converted to Backtrader's internal format:

```python
dttxt = linetokens[next(i)]
dt = date(int(dttxt[0:4]), int(dttxt[5:7]), int(dttxt[8:10]))
dtnum = date2num(datetime.combine(dt, self.p.sessionend))
self.lines.datetime[0] = dtnum
```

This extracts year, month, and day from the date string, combines it with the session end time, and converts it to the numerical format.

Sources: [backtrader/feeds/yahoo.py:128-132]()

## Timezone Conversion During Data Loading

When data is loaded, timezone conversions are applied as needed:

```python
# A bar has been loaded, adapt the time
if self._tzinput:
    # Input has been converted at face value but it's not UTC in
    # the input stream
    dtime = num2date(dt)  # get it in a naive datetime
    # localize it
    dtime = self._tzinput.localize(dtime)  # pytz compatible-ized
    self.lines.datetime[0] = dt = date2num(dtime)  # keep UTC val
```

This ensures that input data, which might be in a specific timezone, is correctly converted to the internal representation.

Sources: [backtrader/feed.py:496-503]()

## AbstractDataBase Methods for Date/Time Handling

The `AbstractDataBase` class provides these methods for date and time handling:

| Method | Description |
|--------|-------------|
| `_gettzinput()` | Returns the input timezone |
| `_gettz()` | Returns the output timezone |
| `date2num(dt)` | Converts datetime to numerical value with timezone awareness |
| `num2date(dt=None, tz=None, naive=True)` | Converts numerical value to datetime with timezone awareness |

These methods provide a standardized way to handle timezones and conversions throughout the data pipeline.

Sources: [backtrader/feed.py:238-256]()

## Complete Date/Time Flow in Backtrader

The date and time handling system integrates with the broader Backtrader framework:

```mermaid
graph TD
    A["Data Source<br>CSV, API, etc."] --> B["DataFeed"]
    B -->|"date2num()"| C["Internal numerical<br>representation"]
    C --> D["Data filtering<br>fromdate/todate"]
    D --> E["LineBuffer<br>datetime line"]
    E --> F["Strategy processing"]
    F --> G["Indicators"]
    G --> H["Trading decisions"]
    E --> I["Visualization"]
    I -->|"num2date()"| J["Human-readable dates<br>in charts/reports"]
```

This system ensures consistent date and time handling throughout the backtesting process, from data loading to strategy execution and results visualization.

Sources: [backtrader/feed.py:1-814](), [backtrader/utils/dateintern.py:1-240]()

## Summary

Backtrader's date and time handling system provides:

1. Efficient internal numerical representation of dates and times
2. Conversions between Python datetime objects and internal format
3. Timezone support and conversions
4. Date filtering capabilities
5. Session time boundaries
6. Trading calendar integration

These features work together to ensure accurate temporal alignment of data, indicators, and trading actions during backtesting, which is critical for realistic strategy evaluation.

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/indicators/__init__.py](backtrader/indicators/__init__.py)
- [backtrader/indicators/aroon.py](backtrader/indicators/aroon.py)
- [backtrader/indicators/atr.py](backtrader/indicators/atr.py)
- [backtrader/indicators/basicops.py](backtrader/indicators/basicops.py)
- [backtrader/indicators/bollinger.py](backtrader/indicators/bollinger.py)
- [backtrader/indicators/cci.py](backtrader/indicators/cci.py)
- [backtrader/indicators/crossover.py](backtrader/indicators/crossover.py)
- [backtrader/indicators/deviation.py](backtrader/indicators/deviation.py)
- [backtrader/indicators/directionalmove.py](backtrader/indicators/directionalmove.py)
- [backtrader/indicators/dpo.py](backtrader/indicators/dpo.py)
- [backtrader/indicators/dv2.py](backtrader/indicators/dv2.py)
- [backtrader/indicators/macd.py](backtrader/indicators/macd.py)
- [backtrader/indicators/momentum.py](backtrader/indicators/momentum.py)
- [backtrader/indicators/rsi.py](backtrader/indicators/rsi.py)
- [backtrader/indicators/stochastic.py](backtrader/indicators/stochastic.py)
- [backtrader/indicators/williams.py](backtrader/indicators/williams.py)
- [tests/test_ind_dv2.py](tests/test_ind_dv2.py)
- [tests/test_ind_williamsad.py](tests/test_ind_williamsad.py)

</details>



Technical indicators in Backtrader are the cornerstone of technical analysis, allowing traders to calculate and visualize mathematical formulas based on price and volume data. This page explains the technical indicator system architecture and describes the built-in indicators provided by the framework. For information about using indicators in strategies, see [Strategy](#2.2), and for creating custom indicators, see [Creating Custom Indicators](#4.3).

## Indicator Architecture

Backtrader's indicator system is built on a flexible architecture that leverages the Line Series system described in [Line Series and Buffers](#3.1). All indicators inherit from the base `Indicator` class, and they use line buffers to store and access time series data.

```mermaid
classDiagram
    LineIterator <|-- Indicator
    Indicator <|-- SimpleOperations
    Indicator <|-- MovingAverages
    Indicator <|-- Oscillators
    Indicator <|-- VolatilityIndicators
    Indicator <|-- TrendIndicators
    
    class LineIterator {
        +lines
        +next()
        +prenext()
        +nextstart()
    }
    
    class Indicator {
        +lines
        +params
        +plotinfo
        +plotlines
        +__init__()
        +_plotlabel()
        +_plotinit()
    }
    
    class SimpleOperations {
        +SumN
        +Highest
        +Lowest
        +Average
    }
    
    class MovingAverages {
        +SMA
        +EMA
        +WMA
        +SMMA
    }
    
    class Oscillators {
        +RSI
        +Stochastic
        +MACD
        +Williams%R
    }
    
    class VolatilityIndicators {
        +BollingerBands
        +ATR
        +StandardDeviation
    }
    
    class TrendIndicators {
        +DirectionalMovement
        +Aroon
        +CCI
    }
```

Sources: [backtrader/indicators/__init__.py:1-91](), [backtrader/indicators/basicops.py:1-495]()

### Key Components

Each indicator in Backtrader typically defines:

1. **Lines** - Output values that represent the calculated indicator values
2. **Parameters** - Configurable options that affect the calculation
3. **Plot information** - Settings that control how the indicator is visualized

Indicators automatically handle:
- Period handling (minimum required data)
- Line buffer management
- Integration with the Backtrader plotting system

```mermaid
flowchart TD
    subgraph "Indicator Lifecycle"
        Create["Create Indicator Instance"]
        Init["Initialize (Calculate)"]
        Add["Add to Cerebro"]
        Prenext["prenext() called until\nminimum periods satisfied"]
        Next["next() called for\neach new price bar"]
        Plot["Automatically plotted\nwith data feed"]
        
        Create --> Init
        Init --> Add
        Add --> Prenext
        Prenext --> Next
        Next --> Plot
    end
    
    subgraph "Indicator Components"
        Lines["Lines\n(Output values)"]
        Params["Parameters\n(Configuration)"]
        PlotInfo["Plot Information\n(Visual settings)"]
        Calculation["Calculation Logic\n(__init__, next, once)"]
        
        Lines --- Params
        Params --- PlotInfo
        PlotInfo --- Calculation
    end
```

Sources: [backtrader/indicators/atr.py:96-122](), [backtrader/indicators/bollinger.py:27-64]()

## Basic Operations

The foundation of Backtrader's indicator system is a set of basic operations that perform fundamental calculations on data.

### Period-Based Operations

These operations perform calculations over a specified period of data:

| Operation | Description | Formula |
|-----------|-------------|---------|
| `SumN` | Sum of values over a period | `sum(data, period)` |
| `Highest` | Highest value in a period | `max(data, period)` |
| `Lowest` | Lowest value in a period | `min(data, period)` |
| `Average` | Arithmetic mean over a period | `sum(data, period) / period` |
| `AnyN` | True if any value in period is true | `any(data, period)` |
| `AllN` | True if all values in period are true | `all(data, period)` |

Example usage:
```python
highest_high = Highest(data.high, period=20)
lowest_low = Lowest(data.low, period=20)
```

Sources: [backtrader/indicators/basicops.py:103-128](), [backtrader/indicators/basicops.py:162-173](), [backtrader/indicators/basicops.py:341-364]()

### Smoothing Operations

Backtrader provides several smoothing operations for time series data:

| Operation | Description | Formula |
|-----------|-------------|---------|
| `ExponentialSmoothing` | Exponential smoothing | `prev * (1 - alpha) + data * alpha` |
| `WeightedAverage` | Weighted average using custom weights | `coef * sum(data * weights)` |

Sources: [backtrader/indicators/basicops.py:367-456](), [backtrader/indicators/basicops.py:458-494]()

## Moving Averages

Moving averages are among the most common indicators. Backtrader provides multiple types of moving averages that all share a common interface.

```mermaid
classDiagram
    Indicator <|-- MovingAverage
    MovingAverage <|-- SimpleMovingAverage
    MovingAverage <|-- ExponentialMovingAverage
    MovingAverage <|-- WeightedMovingAverage
    MovingAverage <|-- SmoothedMovingAverage
    MovingAverage <|-- DoubleExponentialMovingAverage
    MovingAverage <|-- TripleExponentialMovingAverage
    MovingAverage <|-- HullMovingAverage
    
    class MovingAverage {
        +period
        +lines.ma
    }
    
    class SimpleMovingAverage {
        +alias: "SMA"
        +formula: "sum(data) / period"
    }
    
    class ExponentialMovingAverage {
        +alias: "EMA"
        +formula: "prev * (1-alpha) + data * alpha"
    }
    
    class WeightedMovingAverage {
        +alias: "WMA"
        +formula: "sum(data * weights) / sum(weights)"
    }
    
    class SmoothedMovingAverage {
        +alias: "SMMA"
        +formula: "Wilder's smoothing"
    }
    
    class DoubleExponentialMovingAverage {
        +alias: "DEMA"
        +formula: "2 * EMA - EMA(EMA)"
    }
    
    class HullMovingAverage {
        +alias: "HMA"
        +formula: "WMA(2*WMA(n/2) - WMA(n), sqrt(n))"
    }
```

Sources: [backtrader/indicators/__init__.py:32-46]()

Common moving averages include:

| Moving Average | Alias | Description |
|----------------|-------|-------------|
| Simple Moving Average | `SMA` | Arithmetic mean over period |
| Exponential Moving Average | `EMA` | Weighted average giving more importance to recent values |
| Smoothed Moving Average | `SMMA` | Wilder's smoothing method |
| Weighted Moving Average | `WMA` | Linear weighted moving average |
| Double Exponential MA | `DEMA` | Reduced lag version of EMA |
| Hull Moving Average | `HMA` | Even less lag with better smoothing |

Usage example:
```python
sma20 = bt.indicators.SMA(data, period=20)
ema50 = bt.indicators.EMA(data, period=50)
```

## Oscillators

Oscillators are indicators that fluctuate within a bounded range, helping to identify overbought or oversold conditions, momentum, and potential reversals.

### Relative Strength Index (RSI)

RSI measures momentum by calculating the ratio of higher closes to lower closes:

```python
# RSI calculation
upday = UpDay(data, period=lookback)
downday = DownDay(data, period=lookback)
maup = MovAv(upday, period=period)
madown = MovAv(downday, period=period)
rs = maup / madown
rsi = 100.0 - 100.0 / (1.0 + rs)
```

Parameters:
- `period`: Calculation period (default: 14)
- `movav`: Moving average type (default: Smoothed)
- `upperband`: Upper band for overbought (default: 70)
- `lowerband`: Lower band for oversold (default: 30)

Sources: [backtrader/indicators/rsi.py:122-232]()

### Stochastic Oscillator

Stochastic compares the current price to its range over a period:

```python
# Stochastic calculation
highesthigh = Highest(data.high, period=period)
lowestlow = Lowest(data.low, period=period)
knum = data.close - lowestlow
kden = highesthigh - lowestlow
k = 100.0 * (knum / kden)
d = MovAv(k, period=period_dfast)
```

Variants available:
- `StochasticFast`: Raw K and D lines
- `Stochastic`: (Slow) Uses smoothed D line as K
- `StochasticFull`: Shows all lines (K, D, and slow D)

Sources: [backtrader/indicators/stochastic.py:27-148]()

### MACD (Moving Average Convergence/Divergence)

MACD measures the distance between two moving averages:

```python
# MACD calculation
me1 = MovAv(data, period=period_me1)
me2 = MovAv(data, period=period_me2)
macd = me1 - me2
signal = MovAv(macd, period=period_signal)
```

Variants:
- `MACD`: Basic MACD with signal line
- `MACDHisto`: Adds histogram showing difference between MACD and signal

Sources: [backtrader/indicators/macd.py:27-84]()

## Volatility Indicators

Volatility indicators measure the rate of price movement, regardless of direction.

### Bollinger Bands

Bollinger Bands place bands around a moving average at a distance of standard deviations:

```python
# Bollinger Bands calculation
midband = MovAv(data, period=period)
stddev = devfactor * StdDev(data, midband, period=period)
topband = midband + stddev
botband = midband - stddev
```

Parameters:
- `period`: Calculation period (default: 20)
- `devfactor`: Standard deviation factor (default: 2.0)
- `movav`: Moving average type (default: Simple)

Sources: [backtrader/indicators/bollinger.py:27-76]()

### Average True Range (ATR)

ATR measures market volatility by calculating the moving average of the true range:

```python
# True Range calculation
truerange = TrueRange(data)
atr = MovAv(truerange, period=period)
```

The True Range represents the greatest of:
1. Current high - current low
2. Current high - previous close
3. Previous close - current low

Sources: [backtrader/indicators/atr.py:96-122]()

## Trend Indicators

Trend indicators help determine the direction and strength of a trend.

### Directional Movement Index (DMI/ADX)

The Directional Movement system helps identify trend strength and direction:

```python
# DMI calculation
upmove = data.high - data.high(-1)
downmove = data.low(-1) - data.low
plus = And(upmove > downmove, upmove > 0.0)
minus = And(downmove > upmove, downmove > 0.0)
plusDM = If(plus, upmove, 0.0)
minusDM = If(minus, downmove, 0.0)
plusDI = 100.0 * MovAv(plusDM, period=period) / atr
minusDI = 100.0 * MovAv(minusDM, period=period) / atr
dx = abs(plusDI - minusDI) / (plusDI + minusDI)
adx = 100.0 * MovAv(dx, period=period)
```

Available indicators in this family:
- `PlusDI`: +DI component only
- `MinusDI`: -DI component only
- `ADX`: Average Directional Index
- `ADXR`: ADX Rating (average of current ADX and past ADX)
- `DM`: Full system with +DI, -DI, ADX, and ADXR

Sources: [backtrader/indicators/directionalmove.py:69-384]()

### Commodity Channel Index (CCI)

CCI measures the variation of price from its statistical mean:

```python
# CCI calculation
tp = (data.high + data.low + data.close) / 3.0
tpmean = MovAv(tp, period=period)
dev = tp - tpmean
meandev = MeanDev(tp, tpmean, period=period)
cci = dev / (factor * meandev)
```

Parameters:
- `period`: Calculation period (default: 20)
- `factor`: Scaling factor (default: 0.015)

Sources: [backtrader/indicators/cci.py:27-70]()

### Aroon Indicators

Aroon indicators measure the time between highs and lows over a given time period:

```python
# Aroon Up/Down calculation
hhidx = FindFirstIndexHighest(data.high, period=period+1)
aroonup = (100.0 / period) * (period - hhidx)
llidx = FindFirstIndexLowest(data.low, period=period+1)
aroondown = (100.0 / period) * (period - llidx)
```

Available indicators:
- `AroonUp`: Measures time since highest high
- `AroonDown`: Measures time since lowest low
- `AroonUpDown`: Shows both up and down components
- `AroonOscillator`: Shows difference between up and down

Sources: [backtrader/indicators/aroon.py:27-198]()

## Crossover Indicators

Crossover indicators help identify when one data series crosses another, which can signal trading opportunities.

```mermaid
flowchart TD
    subgraph "Crossover System"
        CrossUp["CrossUp\n(Data crosses above another)"]
        CrossDown["CrossDown\n(Data crosses below another)"]
        CrossOver["CrossOver\n(Combined: +1 up, -1 down)"]
        
        CrossUp --> CrossOver
        CrossDown --> CrossOver
    end
    
    subgraph "Example Usage"
        FastMA["Fast MA\n(e.g., SMA(10))"]
        SlowMA["Slow MA\n(e.g., SMA(30))"]
        Cross["CrossOver(FastMA, SlowMA)"]
        Strategy["Strategy Decision\n(Buy when Cross > 0)"]
        
        FastMA --> Cross
        SlowMA --> Cross
        Cross --> Strategy
    end
```

Sources: [backtrader/indicators/crossover.py:62-139]()

## Momentum Indicators

Momentum indicators measure the rate of change in price movements.

### Rate of Change (ROC)

Rate of Change measures the percentage change in price over a specified period:

```python
# ROC calculation
roc = (data - data(-period)) / data(-period)
roc100 = 100.0 * roc  # Percentage version
```

Sources: [backtrader/indicators/momentum.py:79-126]()

### Williams %R

Williams %R is a momentum indicator that measures overbought and oversold levels:

```python
# Williams %R calculation
highesthigh = Highest(data.high, period=period)
lowestlow = Lowest(data.low, period=period)
percR = -100.0 * (highesthigh - data.close) / (highesthigh - lowestlow)
```

Sources: [backtrader/indicators/williams.py:28-62]()

## Using Indicators in Your Strategy

Indicators are typically created in the `__init__` method of a strategy:

```python
def __init__(self):
    # Simple Moving Average
    self.sma = bt.indicators.SMA(self.data, period=20)
    
    # Bollinger Bands
    self.boll = bt.indicators.BollingerBands(self.data, period=20)
    
    # Relative Strength Index
    self.rsi = bt.indicators.RSI(self.data)
    
    # MACD
    self.macd = bt.indicators.MACD(self.data)
    
    # Crossover signal
    self.crossover = bt.indicators.CrossOver(self.data, self.sma)
```

You can then access indicator values in the `next` method:

```python
def next(self):
    # Current values
    current_sma = self.sma[0]
    current_rsi = self.rsi[0]
    
    # Previous values (1 bar ago)
    previous_sma = self.sma[-1]
    
    # Indicator lines
    top_band = self.boll.top[0]
    mid_band = self.boll.mid[0]
    bottom_band = self.boll.bot[0]
    
    # Accessing MACD components
    macd_line = self.macd.macd[0]
    signal_line = self.macd.signal[0]
    
    # Using a crossover signal
    if self.crossover > 0:  # Price crossed above SMA
        self.buy()
    elif self.crossover < 0:  # Price crossed below SMA
        self.sell()
```

For more information on implementing strategies with indicators, see [Strategy](#2.2).

## Indicator Chaining

Indicators can be chained together to create more complex calculations:

```python
# Moving average of an RSI
rsi = bt.indicators.RSI(self.data, period=14)
rsi_sma = bt.indicators.SMA(rsi, period=9)

# Bollinger Bands on an SMA instead of price
sma = bt.indicators.SMA(self.data, period=20)
sma_bands = bt.indicators.BollingerBands(sma, period=20)
```

This composable architecture allows for sophisticated technical analysis systems.

## Line Indexing

All indicators in Backtrader use a zero-indexed buffer system:

| Index | Meaning |
|-------|---------|
| `[0]` | Current bar value |
| `[-1]` | Previous bar value |
| `[-2]` | Two bars ago value |
| ... | ... |

You can access multiple lines from multi-line indicators:

```python
bbands = bt.indicators.BollingerBands(self.data, period=20)
top = bbands.top[0]  # Current top band value
mid = bbands.mid[0]  # Current middle band value
bot = bbands.bot[0]  # Current bottom band value
```

For more information on line indexing, see [Line Series and Buffers](#3.1).

Sources: [backtrader/indicators/bollinger.py:27-64](), [backtrader/indicators/macd.py:27-84]()

---

# Page: Basic Operations and Common Indicators

# Basic Operations and Common Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/indicators/__init__.py](backtrader/indicators/__init__.py)
- [backtrader/indicators/aroon.py](backtrader/indicators/aroon.py)
- [backtrader/indicators/basicops.py](backtrader/indicators/basicops.py)
- [backtrader/indicators/cci.py](backtrader/indicators/cci.py)
- [backtrader/indicators/crossover.py](backtrader/indicators/crossover.py)
- [backtrader/indicators/deviation.py](backtrader/indicators/deviation.py)
- [backtrader/indicators/directionalmove.py](backtrader/indicators/directionalmove.py)
- [backtrader/indicators/dv2.py](backtrader/indicators/dv2.py)
- [backtrader/indicators/momentum.py](backtrader/indicators/momentum.py)
- [backtrader/indicators/williams.py](backtrader/indicators/williams.py)
- [tests/test_ind_dv2.py](tests/test_ind_dv2.py)
- [tests/test_ind_williamsad.py](tests/test_ind_williamsad.py)

</details>



This page documents the fundamental operations and common technical indicators provided by Backtrader. These components form the core building blocks for technical analysis and strategy development. For information about creating custom indicators, see [Creating Custom Indicators](#4.3), and for details about more specialized moving averages and oscillators, see [Moving Averages and Oscillators](#4.2).

## Indicator Architecture

Indicators in Backtrader are built on a hierarchical structure that provides a consistent interface for time series manipulation. All indicators derive from the base `Indicator` class and most use `LineBuffer` as their underlying data structure.

```mermaid
classDiagram
    LineIterator <|-- Indicator
    Indicator <|-- PeriodN
    PeriodN <|-- OperationN
    OperationN <|-- BaseApplyN
    BaseApplyN <|-- ApplyN
    OperationN <|-- Highest
    OperationN <|-- Lowest
    OperationN <|-- SumN
    OperationN <|-- ReduceN
    OperationN <|-- AnyN
    OperationN <|-- AllN
    OperationN <|-- FindFirstIndex
    OperationN <|-- FindLastIndex
    FindFirstIndex <|-- FindFirstIndexHighest
    FindFirstIndex <|-- FindFirstIndexLowest
    FindLastIndex <|-- FindLastIndexHighest
    FindLastIndex <|-- FindLastIndexLowest
    PeriodN <|-- Average
    Average <|-- ExponentialSmoothing
    ExponentialSmoothing <|-- ExponentialSmoothingDynamic
    PeriodN <|-- WeightedAverage

    class Indicator {
        +lines
        +__init__()
        +next()
        +once()
    }
    class PeriodN {
        +params(period)
        +__init__()
    }
    class OperationN {
        +func
        +next()
        +once()
    }
```

Sources: [backtrader/indicators/basicops.py:33-494](), [backtrader/indicators/__init__.py:24-25]()

## Basic Operations

Backtrader implements a rich set of basic operations that serve as building blocks for more complex indicators. These operations handle common tasks like finding maximum/minimum values, calculating sums, and performing conditional checks across a period of data.

### Period-Based Operations

All period-based indicators inherit from `PeriodN`, which adds the concept of a calculation period (lookback window).

```mermaid
flowchart TD
    Data["Data Series"] --> |"pass period=N"| OpN["Operation Indicator"]
    OpN --> HighestN["Highest N periods"]
    OpN --> LowestN["Lowest N periods"]
    OpN --> SumN["Sum of N periods"]
    OpN --> AnyN["Any True in N periods"]
    OpN --> AllN["All True in N periods"]
    OpN --> AvgN["Average of N periods"]
    OpN --> FindIdx["Find Index operations"]
```

Sources: [backtrader/indicators/basicops.py:33-45]()

Key operations include:

- **Highest/Lowest**: Find maximum or minimum values over a period.
- **SumN**: Calculate the sum of values over a period.
- **AnyN/AllN**: Check if any or all values in a period satisfy a condition.
- **FindFirstIndex/FindLastIndex**: Find the position of specific values.

```python
# Example usage (not actual code):
highest = Highest(data, period=20)  # Highest price in last 20 bars
lowest = Lowest(data, period=20)    # Lowest price in last 20 bars
sumN = SumN(data, period=20)        # Sum of last 20 bars
```

Sources: [backtrader/indicators/basicops.py:103-128](), [backtrader/indicators/basicops.py:161-200]()

### Index Finding Operations

Backtrader includes specialized operations to find the index of the highest/lowest value within a period:

- `FindFirstIndexHighest`: Returns the index of the first highest value in the period
- `FindFirstIndexLowest`: Returns the index of the first lowest value in the period
- `FindLastIndexHighest`: Returns the index of the last highest value in the period
- `FindLastIndexLowest`: Returns the index of the last lowest value in the period

These are valuable for pattern recognition and relative position analysis.

Sources: [backtrader/indicators/basicops.py:203-300]()

### Averaging Operations

Multiple averaging methods are available:

- `Average`: Simple arithmetic mean over a period
- `ExponentialSmoothing`: Smooths data with exponential weighting
- `WeightedAverage`: Applies custom weights to different values in the period

```python
# Example usage (not actual code):
sma = Average(data, period=20)  # Simple average
expsmooth = ExponentialSmoothing(data, period=20, alpha=0.2)
```

Sources: [backtrader/indicators/basicops.py:341-494]()

### Accumulation Operations

The `Accum` indicator maintains a running sum of data values:

```python
# Example usage (not actual code):
cumsum = Accum(data)  # Cumulative sum of values
```

Sources: [backtrader/indicators/basicops.py:303-338]()

## Crossover Operations

Crossovers are essential for detecting when one data series crosses above or below another. Backtrader implements a comprehensive set of crossover indicators.

```mermaid
flowchart TD
    Data1["Data Series 1"] --> NZD["NonZeroDifference"]
    Data2["Data Series 2"] --> NZD
    NZD --> CU["CrossUp"]
    NZD --> CD["CrossDown"]
    CU --> CO["CrossOver"]
    CD --> CO
    
    subgraph "Crossover Detection"
        NZD
        CU
        CD
        CO
    end
```

Sources: [backtrader/indicators/crossover.py:27-138]()

The crossover indicators include:
- `NonZeroDifference`: Tracks the last non-zero difference between data series
- `CrossUp`: Detects when one series crosses above another
- `CrossDown`: Detects when one series crosses below another
- `CrossOver`: Combined indicator returning positive values for up-crosses and negative for down-crosses

These are frequently used in strategies to generate entry and exit signals.

```python
# Example usage (not actual code):
sma1 = SMA(data, period=10)
sma2 = SMA(data, period=20)
crossover = CrossOver(sma1, sma2)  # Detect crosses between SMAs
```

Sources: [backtrader/indicators/crossover.py:112-138]()

## Statistical Deviation Indicators

Deviation indicators measure the dispersion of data points around an average value. These form the basis for volatility-based indicators.

### Standard Deviation

Calculates the statistical standard deviation of values over a period:

```python
# Example usage (not actual code):
stddev = StandardDeviation(data, period=20)
```

The implementation handles both standard deviation from a predefined mean or from an automatically calculated mean.

Sources: [backtrader/indicators/deviation.py:27-71]()

### Mean Deviation

Calculates the mean absolute deviation from an average:

```python
# Example usage (not actual code):
meandev = MeanDeviation(data, period=20)
```

Mean deviation is often considered more robust to outliers than standard deviation.

Sources: [backtrader/indicators/deviation.py:73-107]()

## Momentum and Rate of Change Indicators

Momentum indicators measure the rate of price changes and can help identify trend strength and potential reversals.

```mermaid
flowchart TD
    Data["Price Data"] --> M["Momentum"]
    Data --> MO["MomentumOscillator"]
    Data --> ROC["RateOfChange"]
    ROC --> ROC100["RateOfChange100"]
    
    subgraph "Momentum-Based Indicators"
        M["Momentum\ndata - data_period"]
        MO["MomentumOscillator\n100 * (data / data_period)"]
        ROC["RateOfChange\n(data - data_period) / data_period"]
        ROC100["RateOfChange100\n100 * ROC"]
    end
```

Sources: [backtrader/indicators/momentum.py:27-126]()

Key momentum indicators include:
- `Momentum`: Absolute difference between current price and price N periods ago
- `MomentumOscillator`: Percentage ratio of current price to price N periods ago
- `RateOfChange`: Percentage change in price over N periods
- `RateOfChange100`: Rate of change scaled to a base of 100

These indicators help identify the speed of price movements and potential trend exhaustion.

Sources: [backtrader/indicators/momentum.py:27-126]()

## Williams Indicators

Williams indicators provide insights into market dynamics by analyzing price action and accumulation/distribution patterns.

### Williams %R

Developed by Larry Williams, this indicator shows the relation of closing prices to the highest-lowest range over a period:

```python
# Example usage (not actual code):
williamsR = WilliamsR(data, period=14)
```

The formula is: `percR = -100.0 * (highest - close) / (highest - lowest)`

Sources: [backtrader/indicators/williams.py:28-62]()

### Williams Accumulation/Distribution

Measures if prices are accumulating (upwards) or distributing (downwards) based on the concept of UpDays and DownDays:

```python
# Example usage (not actual code):
williamsAD = WilliamsAD(data)
```

This indicator can help detect divergences between price and accumulation/distribution patterns.

Sources: [backtrader/indicators/williams.py:64-89]()

## Directional Movement Indicators

Directional Movement indicators are designed to determine if a trend exists and measure its strength. Developed by J. Welles Wilder, they form a comprehensive trend analysis system.

```mermaid
flowchart TD
    Data["Price Data"] --> UpMove
    Data --> DownMove
    
    UpMove --> DI["DirectionalIndicator"]
    DownMove --> DI
    
    DI --> PDI["+DI"]
    DI --> MDI["-DI"]
    
    PDI --> DMI["DMI\n(ADX, +DI, -DI)"]
    MDI --> DMI
    
    DMI --> ADX["ADX"]
    DMI --> ADXR["ADXR\n(ADX Rating)"]
    
    subgraph "Directional Movement System"
        UpMove
        DownMove
        DI
        PDI
        MDI
        DMI
        ADX
        ADXR
    end
```

Sources: [backtrader/indicators/directionalmove.py:27-384]()

Key components include:
- `UpMove`/`DownMove`: Basic components measuring price movements
- `DirectionalIndicator`: Base class calculating +DI and -DI
- `PlusDirectionalIndicator`/`MinusDirectionalIndicator`: Individual directional indicators
- `AverageDirectionalMovementIndex` (ADX): Measures trend strength
- `AverageDirectionalMovementIndexRating` (ADXR): Smoothed version of ADX
- `DirectionalMovementIndex` (DMI): Combined indicator showing ADX, +DI, -DI

These indicators are particularly useful for trend following strategies.

Sources: [backtrader/indicators/directionalmove.py:111-384]()

## Commodity Channel Index (CCI)

The Commodity Channel Index (CCI) measures variations from the typical price (average of high, low, and close) to identify extremes and potential reversals:

```python
# Example usage (not actual code):
cci = CommodityChannelIndex(data, period=20)
```

The formula is: `cci = deviation / (meandeviation * factor)`

CCI oscillates above and below zero, with values above +100 and below -100 considered extreme.

Sources: [backtrader/indicators/cci.py:27-70]()

## Aroon Indicators

Developed by Tushar Chande, Aroon indicators determine if a trend exists and how strong it is by measuring how far in the past the highest/lowest values occurred.

```mermaid
flowchart TD
    Data["Price Data"] --> AroonUp
    Data --> AroonDown
    
    AroonUp --> AroonUpDown
    AroonDown --> AroonUpDown
    
    AroonUp --> AroonOscillator
    AroonDown --> AroonOscillator
    
    AroonUpDown --> AroonUpDownOscillator
    AroonOscillator --> AroonUpDownOscillator
    
    subgraph "Aroon Indicator System"
        AroonUp["AroonUp\n100 * (period - distance to highest) / period"]
        AroonDown["AroonDown\n100 * (period - distance to lowest) / period"]
        AroonUpDown["AroonUpDown\n(Shows both Up and Down)"]
        AroonOscillator["AroonOscillator\nAroonUp - AroonDown"]
        AroonUpDownOscillator["Combined Indicator"]
    end
```

Sources: [backtrader/indicators/aroon.py:27-198]()

The system includes:
- `AroonUp`: Measures time since highest high (closer to 100 = recent high)
- `AroonDown`: Measures time since lowest low (closer to 100 = recent low)
- `AroonUpDown`: Combined indicator showing both up and down
- `AroonOscillator`: Difference between AroonUp and AroonDown

These indicators help identify when new trends are establishing.

Sources: [backtrader/indicators/aroon.py:69-185]()

## DV2 Indicator

The DV2 indicator is an alternative to RSI(2) developed by David Varadi:

```python
# Example usage (not actual code):
dv2 = DV2(data, period=252)
```

It calculates a percentage rank of a smoothed ratio between close price and the average of high and low prices.

Sources: [backtrader/indicators/dv2.py:31-54]()

## Using Basic Operations and Indicators

Indicators can be used in strategies by:
1. Creating indicator instances on data feeds
2. Accessing indicator values through line indexing
3. Combining indicators to create signals

```python
# Usage example (not actual code):
class MyStrategy(bt.Strategy):
    def __init__(self):
        self.sma = bt.indicators.SMA(self.data, period=20)
        self.rsi = bt.indicators.RSI(self.data, period=14)
        
    def next(self):
        if self.rsi[0] < 30 and self.data.close[0] > self.sma[0]:
            self.buy()
```

Most indicators accept a `period` parameter that defines the lookback window, and many accept a `movav` parameter to specify which moving average type to use for calculations.

## Indicator Chaining

Backtrader allows indicators to be built upon other indicators, creating a chain of calculations:

```mermaid
flowchart LR
    Data["Price Data"] --> SMA1["SMA(period=10)"]
    Data --> SMA2["SMA(period=20)"]
    SMA1 --> Crossover
    SMA2 --> Crossover
    Crossover --> Signal["Trading Signal"]
```

This pattern is common in technical analysis where basic indicators form the foundation for more complex signals.

Sources: [backtrader/indicators/crossover.py:112-138](), [backtrader/indicators/momentum.py:97-126]()

The basic operations and common indicators documented here provide the fundamental building blocks for developing trading strategies in Backtrader. For more specialized indicators and moving averages, see [Moving Averages and Oscillators](#4.2).

---

# Page: Moving Averages and Oscillators

# Moving Averages and Oscillators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/indicators/__init__.py](backtrader/indicators/__init__.py)
- [backtrader/indicators/atr.py](backtrader/indicators/atr.py)
- [backtrader/indicators/bollinger.py](backtrader/indicators/bollinger.py)
- [backtrader/indicators/dpo.py](backtrader/indicators/dpo.py)
- [backtrader/indicators/dv2.py](backtrader/indicators/dv2.py)
- [backtrader/indicators/macd.py](backtrader/indicators/macd.py)
- [backtrader/indicators/rsi.py](backtrader/indicators/rsi.py)
- [backtrader/indicators/stochastic.py](backtrader/indicators/stochastic.py)
- [backtrader/indicators/williams.py](backtrader/indicators/williams.py)
- [tests/test_ind_dv2.py](tests/test_ind_dv2.py)
- [tests/test_ind_williamsad.py](tests/test_ind_williamsad.py)

</details>



## Purpose and Scope

This document explains the Moving Averages and Oscillator indicators within the backtrader framework. It covers the available implementations, their parameters, formulas, and usage examples. For creating custom indicators, see [Creating Custom Indicators](#4.3). For basic indicator operations, see [Basic Operations and Common Indicators](#4.1).

## Introduction

Moving averages and oscillators are fundamental components of technical analysis that help traders identify trends, momentum, and potential reversal points. Backtrader provides extensive implementations of these indicators, all derived from the core `Indicator` class.

```mermaid
classDiagram
    Indicator <|-- MovingAverage
    Indicator <|-- Oscillator
    MovingAverage <|-- SMA
    MovingAverage <|-- EMA
    MovingAverage <|-- WMA
    MovingAverage <|-- SMMA
    MovingAverage <|-- DEMA
    MovingAverage <|-- KAMA
    MovingAverage <|-- ZLEMA
    MovingAverage <|-- HMA
    Oscillator <|-- RSI
    Oscillator <|-- Stochastic
    Oscillator <|-- MACD
    Oscillator <|-- DPO
    Oscillator <|-- WilliamsR
    Oscillator <|-- BollingerBands
    
    class Indicator {
        +lines
        +params
        +__init__()
        +next()
    }
    
    class MovingAverage {
        +period
        +movav
    }
    
    class Oscillator {
        +upperband
        +lowerband
    }
```

Sources: [backtrader/indicators/__init__.py:23-91]()

## Moving Averages

Moving Averages are trend-following indicators that smooth price data to identify the direction of the trend while filtering out noise and volatility.

### Available Moving Averages

Backtrader implements the following moving average types:

| Type | Class | Description | Default Period |
|------|-------|-------------|----------------|
| Simple | SMA | Arithmetic mean over the period | 30 |
| Exponential | EMA | Weighted average giving more importance to recent prices | 30 |
| Smoothed | SMMA | Alternative EMA implementation with different smoothing | 30 |
| Weighted | WMA | Linear-weighted moving average | 30 |
| Double Exponential | DEMA | Reduced lag version of EMA | 30 |
| Kaufman's Adaptive | KAMA | Adapts to market volatility | 30 |
| Zero Lag Exponential | ZLEMA | Reduced lag EMA by removing older data | 30 |
| Hull | HMA | Reduced lag and smoothing by using weighted MA | 30 |
| Zero Lag Indicator | ZLIND | Alternative zero lag implementation | 30 |
| Dickson Moving Average | DMA | Adaptive moving average | 30 |

Sources: [backtrader/indicators/__init__.py:32-46]()

### Moving Average Hierarchy

The organization of moving averages in backtrader follows a hierarchical structure, starting from a base class and specializing into different implementations:

```mermaid
flowchart TD
    movav["MovAv
    (Abstract Base Class)"]
    
    movav --> sma["SMA 
    Simple Moving Average"]
    movav --> ema["EMA
    Exponential Moving Average"]
    movav --> smma["SMMA
    Smoothed Moving Average"]
    movav --> wma["WMA
    Weighted Moving Average"]
    movav --> dema["DEMA
    Double Exponential Moving Average"]
    movav --> kama["KAMA
    Kaufman's Adaptive Moving Average"]
    movav --> zlema["ZLEMA
    Zero Lag Exponential Moving Average"]
    movav --> hma["HMA
    Hull Moving Average"]
    movav --> zlind["ZLIND
    Zero Lag Indicator"]
    movav --> dma["DMA
    Dickson Moving Average"]
```

Sources: [backtrader/indicators/__init__.py:32-46]()

### Implementation and Usage

All moving averages in backtrader can be applied to any data line (open, high, low, close, volume). By default, they operate on the close price. The common parameters include:

- `period`: The number of bars used in the calculation
- Data source: The line to which the moving average is applied

Example usage inside a strategy:

```python
# Adding an SMA with default parameters
self.sma = bt.indicators.SMA(self.data.close)

# Adding an EMA with custom period of 20
self.ema20 = bt.indicators.EMA(self.data, period=20)

# Comparing two moving averages
self.crossover = bt.indicators.CrossOver(self.sma, self.ema20)
```

## Oscillators

Oscillators are momentum indicators that fluctuate within a bounded range, helping to identify overbought or oversold conditions, as well as potential trend reversals.

### Common Features of Oscillators

Most oscillators in backtrader share common properties:

- Defined range (usually 0-100 or -100 to +100)
- Upper and lower bands to identify overbought/oversold areas
- Often use moving averages in their calculation
- Provide signals based on divergence, crossovers, or extreme values

### Key Oscillators

#### 1. Relative Strength Index (RSI)

The RSI measures the magnitude of recent price changes to evaluate overbought or oversold conditions.

```mermaid
flowchart TD
    close["Data.close"]
    upday["UpDay
    max(close - prev_close, 0)"]
    downday["DownDay
    max(prev_close - close, 0)"]
    maup["MovAv(upday)"]
    madown["MovAv(downday)"]
    rs["RS = maup / madown"]
    rsi["RSI = 100 - 100/(1+RS)"]
    
    close --> upday
    close --> downday
    upday --> maup
    downday --> madown
    maup --> rs
    madown --> rs
    rs --> rsi
```

**Parameters:**
- `period`: Calculation period (default: 14)
- `movav`: Moving average type (default: Smoothed)
- `upperband`: Overbought level (default: 70)
- `lowerband`: Oversold level (default: 30)

**Variants:**
- `RSI_SMA`: Uses Simple Moving Average
- `RSI_EMA`: Uses Exponential Moving Average
- `RSI_Safe`: Handles division by zero cases

Sources: [backtrader/indicators/rsi.py:122-233]()

#### 2. Stochastic Oscillator

The Stochastic Oscillator compares the closing price to the price range over a period, showing momentum and potential reversal points.

```mermaid
flowchart TD
    price["Data (OHLC)"]
    hh["Highest High"]
    ll["Lowest Low"]
    knum["K Numerator = Close - LL"]
    kden["K Denominator = HH - LL"]
    k["%K = 100 * (knum/kden)"]
    d["%D = MovAv(K)"]
    dslow["%D slow = MovAv(D)"]
    
    price --> hh
    price --> ll
    hh --> kden
    ll --> knum
    ll --> kden
    knum --> k
    kden --> k
    k --> d
    d --> dslow
```

**Types:**
- `StochasticFast`: Original fast stochastic
- `Stochastic` (or `StochasticSlow`): Adds another smoothing to reduce noise
- `StochasticFull`: Shows all three lines (K, D, and D-slow)

**Parameters:**
- `period`: Lookback period (default: 14)
- `period_dfast`: %D smoothing period (default: 3)
- `period_dslow`: Slow %D period (default: 3)
- `movav`: Moving average type for smoothing
- `upperband`: Overbought level (default: 80)
- `lowerband`: Oversold level (default: 20)

Sources: [backtrader/indicators/stochastic.py:27-149]()

#### 3. Moving Average Convergence Divergence (MACD)

MACD measures the relationship between two moving averages of a price, identifying momentum, trend direction, and potential reversals.

```mermaid
flowchart TD
    close["Data.close"]
    me1["EMA(close, period_me1)"]
    me2["EMA(close, period_me2)"]
    macd["MACD = me1 - me2"]
    signal["Signal = EMA(MACD)"]
    histo["Histogram = MACD - Signal"]
    
    close --> me1
    close --> me2
    me1 --> macd
    me2 --> macd
    macd --> signal
    macd --> histo
    signal --> histo
```

**Types:**
- `MACD`: Basic MACD with macd and signal lines
- `MACDHisto`: Adds a histogram showing the difference between MACD and signal

**Parameters:**
- `period_me1`: Fast EMA period (default: 12)
- `period_me2`: Slow EMA period (default: 26)
- `period_signal`: Signal line period (default: 9)
- `movav`: Moving average type (default: EMA)

Sources: [backtrader/indicators/macd.py:27-85]()

#### 4. Bollinger Bands

Bollinger Bands measure volatility using standard deviations around a moving average, adapting to market conditions.

**Parameters:**
- `period`: Calculation period (default: 20)
- `devfactor`: Standard deviation multiplier (default: 2.0)
- `movav`: Moving average type (default: Simple)

**Types:**
- `BollingerBands`: Standard implementation with mid, top, and bottom bands
- `BollingerBandsPct`: Adds a percentage band showing relative position

Sources: [backtrader/indicators/bollinger.py:27-77]()

#### 5. Detrended Price Oscillator (DPO)

The DPO aims to remove the trend component from price to highlight cycles and overbought/oversold conditions.

**Parameters:**
- `period`: Calculation period (default: 20)
- `movav`: Moving average type (default: Simple)

Sources: [backtrader/indicators/dpo.py:28-69]()

#### 6. Williams %R

Williams %R is a momentum indicator that shows the relationship of the close relative to the high-low range over a period.

**Parameters:**
- `period`: Calculation period (default: 14)
- `upperband`: Upper reference level (default: -20)
- `lowerband`: Lower reference level (default: -80)

Sources: [backtrader/indicators/williams.py:28-62]()

#### 7. Average True Range (ATR)

The ATR measures market volatility by decomposing the entire range of an asset price for a period.

```mermaid
flowchart TD
    price["Data (OHLC)"]
    trueHigh["TrueHigh = max(high, prev_close)"]
    trueLow["TrueLow = min(low, prev_close)"]
    tr["TrueRange = TrueHigh - TrueLow"]
    atr["ATR = MovAv(TrueRange)"]
    
    price --> trueHigh
    price --> trueLow
    trueHigh --> tr
    trueLow --> tr
    tr --> atr
```

**Parameters:**
- `period`: Calculation period (default: 14)
- `movav`: Moving average type (default: Smoothed)

Sources: [backtrader/indicators/atr.py:27-123]()

## Implementation Architecture

The backtrader indicator system is built on a flexible architecture that allows for combining indicators and creating compound calculations:

```mermaid
classDiagram
    class LineBuffer {
        +array
        +idx
        +__getitem__()
        +__setitem__()
    }
    
    class LineIterator {
        +next()
        +prenext()
        +nextstart()
    }
    
    class Indicator {
        +lines
        +params
        +__init__()
    }
    
    class MovingAverage {
        +period
        +__init__()
    }
    
    class Oscillator {
        +upperband
        +lowerband
        +__init__()
    }
    
    LineBuffer <-- LineIterator: uses
    LineIterator <|-- Indicator: inherits
    Indicator <|-- MovingAverage: inherits
    Indicator <|-- Oscillator: inherits
```

Sources: [backtrader/indicators/__init__.py:24-25](), [backtrader/indicators/macd.py:27-65](), [backtrader/indicators/rsi.py:122-192]()

## Usage in Strategies

Moving averages and oscillators are typically used in strategies for:

1. **Trend identification**:
   ```python
   # Using moving averages to identify trend direction
   self.sma50 = bt.indicators.SMA(period=50)
   self.sma200 = bt.indicators.SMA(period=200)
   self.trend = self.sma50 > self.sma200  # True for uptrend
   ```

2. **Overbought/Oversold signals**:
   ```python
   # Using RSI for entry/exit signals
   self.rsi = bt.indicators.RSI(period=14)
   self.oversold = self.rsi < 30
   self.overbought = self.rsi > 70
   ```

3. **Crossover signals**:
   ```python
   # MACD crossover
   self.macd = bt.indicators.MACD()
   self.crossover = bt.indicators.CrossOver(self.macd.macd, self.macd.signal)
   ```

## Visualization

Backtrader automatically handles the plotting of indicators. Moving averages are typically plotted on the same subplot as the price, while oscillators are plotted in separate subplots below the main price chart.

Many oscillators come with pre-configured plot settings:
- `plotinfo`: Controls where and how the indicator is plotted
- `plotlines`: Controls the appearance of individual lines
- Horizontal reference lines for bands (e.g., overbought/oversold levels)

## Conclusion

Moving averages and oscillators form the backbone of technical analysis in the backtrader framework. The flexible design allows for combining and customizing these indicators to create sophisticated trading strategies. The unified API makes it easy to add indicators to strategies and visualize their behavior on charts.

---

# Page: Creating Custom Indicators

# Creating Custom Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/dataseries.py](backtrader/dataseries.py)
- [backtrader/indicator.py](backtrader/indicator.py)
- [backtrader/indicators/aroon.py](backtrader/indicators/aroon.py)
- [backtrader/indicators/basicops.py](backtrader/indicators/basicops.py)
- [backtrader/indicators/cci.py](backtrader/indicators/cci.py)
- [backtrader/indicators/crossover.py](backtrader/indicators/crossover.py)
- [backtrader/indicators/deviation.py](backtrader/indicators/deviation.py)
- [backtrader/indicators/directionalmove.py](backtrader/indicators/directionalmove.py)
- [backtrader/indicators/momentum.py](backtrader/indicators/momentum.py)
- [backtrader/linebuffer.py](backtrader/linebuffer.py)
- [backtrader/lineiterator.py](backtrader/lineiterator.py)
- [backtrader/lineroot.py](backtrader/lineroot.py)
- [backtrader/lineseries.py](backtrader/lineseries.py)
- [backtrader/metabase.py](backtrader/metabase.py)
- [tests/test_metaclass.py](tests/test_metaclass.py)

</details>



Backtrader provides a comprehensive framework for creating custom technical indicators for trading analysis. This page explains how to develop your own indicators by extending the Backtrader indicator system. For information about using the built-in indicators, see [Basic Operations and Common Indicators](#4.1) and [Moving Averages and Oscillators](#4.2).

## Indicator Architecture

Before creating custom indicators, it's important to understand the underlying architecture of the indicator system in Backtrader. Indicators are built around the concept of "lines" which are time-series data containers.

### Inheritance Hierarchy

```mermaid
classDiagram
    LineRoot <|-- LineSingle
    LineRoot <|-- LineMultiple
    LineSingle <|-- LineBuffer
    LineMultiple <|-- LineSeries
    LineSeries <|-- LineIterator
    LineIterator <|-- IndicatorBase
    IndicatorBase <|-- Indicator
    Indicator <|-- CustomIndicator
    
    class LineRoot {
        +_minperiod: int
        +updateminperiod()
        +addminperiod()
    }
    
    class LineBuffer {
        +array
        +__getitem__()
        +__setitem__()
        +next()
        +once()
    }
    
    class LineSeries {
        +lines
        +__getattr__()
    }
    
    class LineIterator {
        +datas
        +next()
        +prenext()
        +nextstart()
        +once()
    }
    
    class Indicator {
        +params
        +plotinfo
        +plotlines
    }
    
    class CustomIndicator {
        +lines
        +params
        +next()
        +once()
    }
```

Sources: [backtrader/lineroot.py:60-296](), [backtrader/lineiterator.py:148-377](), [backtrader/indicator.py:32-137]()

### Line System

Lines are the fundamental data structure for storing time-series data in Backtrader. When creating a custom indicator, you define one or more lines that will hold the calculated values.

```mermaid
graph TD
    subgraph "Custom Indicator"
        CI["CustomIndicator"] --> L["lines"]
        L --> L0["line0"]
        L --> L1["line1"]
        L --> LN["line_n"]
    end
    
    subgraph "Line Structure"
        LB["LineBuffer"] --> A["array"]
        LB --> IDX["idx (current position)"]
        A --> V0["value0"]
        A --> V1["value1"]
        A --> V2["value2"]
        A --> VN["..."]
    end
    
    CI -.-> LB
```

Sources: [backtrader/linebuffer.py:50-225](), [backtrader/lineseries.py:84-131]()

## Creating Basic Custom Indicators

Creating a custom indicator involves subclassing the `Indicator` class and defining:
1. The indicator's lines (output time series)
2. Required parameters
3. Calculation logic in the `next()` and/or `once()` methods

### Defining Indicator Structure

A minimal custom indicator requires:

```python
from backtrader import Indicator

class MyCustomIndicator(Indicator):
    lines = ('myline',)  # Define output line(s)
    params = (('period', 20),)  # Define parameters with defaults
    
    def next(self):
        # Calculate the indicator value for the current bar
        self.lines.myline[0] = some_calculation()
```

### The `lines` Definition

The `lines` tuple defines the output lines of your indicator. Each element becomes a named line that will store calculated values. For example:

```python
# Single line indicator
lines = ('signal',)

# Multi-line indicator
lines = ('upper', 'middle', 'lower')
```

Sources: [backtrader/lineseries.py:417-478]()

### The `params` Definition

Parameters customize the behavior of your indicator. Define them as a tuple of tuples, with each inner tuple containing the parameter name and its default value:

```python
params = (
    ('period', 20),
    ('factor', 2.0),
    ('movav', MovAv.Simple)
)
```

Parameters can be accessed in your code via `self.p.parametername`.

Sources: [backtrader/metabase.py:203-297]()

### Implementing Calculations

Backtrader provides multiple methods for implementing indicator calculations:

#### The `next()` Method

The `next()` method is called for each new bar after the minimum period has been reached. It calculates the current value of the indicator:

```python
def next(self):
    # Access current and previous values using index notation
    # [0] is current bar, [-1] is previous bar, [-2] two bars ago, etc.
    self.lines.myline[0] = (self.data[0] + self.data[-1] + self.data[-2]) / 3
```

Sources: [backtrader/lineiterator.py:349-354]()

#### The `once()` Method

The `once()` method provides a vectorized calculation for better performance when calculating the entire time series at once:

```python
def once(self, start, end):
    # Vectorized calculation for the entire series from start to end
    src = self.data.array
    dst = self.lines.myline.array
    period = self.p.period
    
    for i in range(start, end):
        dst[i] = sum(src[i-period+1:i+1]) / period
```

Sources: [backtrader/lineiterator.py:327-330]()

## Advanced Indicator Techniques

### Minimum Period Handling

The minimum period (`_minperiod`) indicates how many data points an indicator needs before it can produce valid values. It's automatically calculated based on:
- The periods of input data
- The lookback periods used in calculations
- The periods of other indicators used

You can explicitly add to the minimum period in your `__init__` method:

```python
def __init__(self):
    # Add the period parameter to the minimum period
    self.addminperiod(self.p.period)
    
    # Rest of initialization
    super(MyIndicator, self).__init__()
```

Sources: [backtrader/lineiterator.py:119-126](), [backtrader/indicators/basicops.py:33-45]()

### Data Access Patterns

Indicators can access data in various ways:

```python
# Current value of the first data feed's close
current_close = self.data.close[0]  
# or
current_close = self.data[0]  # Default is the close line

# Current value of a specific data feed
current_high = self.data.high[0]

# Previous bar's value
previous_close = self.data.close[-1]

# Accessing a range of values
values = self.data.get(size=self.p.period)  # Last 'period' values including current
```

Sources: [backtrader/linebuffer.py:162-184]()

### Using Other Indicators

You can use other indicators within your custom indicator:

```python
def __init__(self):
    # Create an SMA indicator
    self.sma = bt.indicators.SMA(self.data, period=self.p.period)
    
    # Use the SMA in your calculations
    self.lines.myline = self.data - self.sma
    
    super(MyIndicator, self).__init__()
```

Sources: [backtrader/indicator.py:90-137]()

## Examples of Custom Indicators

### Simple Calculation Indicator

Here's an example of a custom indicator that calculates a simple arithmetic operation:

```python
class AverageCloseOpen(bt.Indicator):
    lines = ('average',)
    
    def next(self):
        self.lines.average[0] = (self.data.close[0] + self.data.open[0]) / 2.0
```

### Period-Based Indicator

Here's how to create an indicator similar to a moving average:

```python
class CustomSMA(bt.Indicator):
    lines = ('sma',)
    params = (('period', 20),)
    
    def __init__(self):
        self.addminperiod(self.p.period)
        super(CustomSMA, self).__init__()
    
    def next(self):
        datasum = 0
        for i in range(self.p.period):
            datasum += self.data[-i]
        self.lines.sma[0] = datasum / self.p.period
        
    def once(self, start, end):
        src = self.data.array
        dst = self.lines.sma.array
        period = self.p.period
        
        for i in range(start, end):
            dst[i] = sum(src[i-period+1:i+1]) / period
```

### Multi-Line Indicator

Here's how to create an indicator with multiple output lines:

```python
class CustomBollingerBands(bt.Indicator):
    lines = ('mid', 'top', 'bot')
    params = (('period', 20), ('devfactor', 2.0))
    
    def __init__(self):
        # Calculate the SMA
        self.ma = bt.indicators.SMA(self.data, period=self.p.period)
        # Calculate the standard deviation
        self.stddev = bt.indicators.StdDev(self.data, period=self.p.period)
        
        # Define the Bollinger Bands
        self.lines.mid = self.ma
        self.lines.top = self.ma + self.p.devfactor * self.stddev
        self.lines.bot = self.ma - self.p.devfactor * self.stddev
        
        super(CustomBollingerBands, self).__init__()
```

Sources: [backtrader/indicators/deviation.py:27-107]()

## Best Practices

### 1. Optimize with `once()` Method

Implementing the `once()` method alongside `next()` allows Backtrader to choose the most efficient calculation method based on the running mode.

```python
def next(self):
    # Per-bar calculation for real-time or step-by-step backtesting
    self.lines.myindicator[0] = some_calculation()

def once(self, start, end):
    # Vectorized calculation for all-at-once backtesting
    for i in range(start, end):
        self.lines.myindicator.array[i] = vectorized_calculation(i)
```

Sources: [backtrader/indicator.py:101-137]()

### 2. Properly Initialize with `__init__()`

Always call the parent's `__init__` method after your initialization code:

```python
def __init__(self):
    # Your initialization code here
    self.movav = self.p.movav(self.data, period=self.p.period)
    
    # Call parent's __init__ at the end
    super(MyIndicator, self).__init__()
```

### 3. Use Plotting Information

You can customize how your indicator is plotted:

```python
class MyIndicator(bt.Indicator):
    lines = ('signal',)
    params = (('period', 20),)
    
    # Customize plotting
    plotinfo = dict(
        plot=True,
        subplot=True,
        plotname='My Custom Indicator',
        plotlinelabels=True,
        plotyhlines=[0],
    )
    
    # Customize line appearance
    plotlines = dict(
        signal=dict(
            _name='Signal Line',
            marker='o',
            markersize=2,
            ls='-',
        )
    )
```

Sources: [backtrader/lineiterator.py:154-167]()

## Common Patterns in Indicator Development

### Operation-Based Indicators

Many indicators in Backtrader are implemented using operation patterns where calculations are defined directly in the `__init__` method:

```python
class RSI(bt.Indicator):
    lines = ('rsi',)
    params = (('period', 14),)
    
    def __init__(self):
        # Calculate price changes
        upday = self.data - self.data(-1)
        
        # Use operation logic to create indicator
        self.lines.rsi = 100.0 - (100.0 / (1.0 + bt.indicators.SumN(upday, period=self.p.period)))
        
        super(RSI, self).__init__()
```

### OperationN Base Class

For indicators that perform operations over a period, you can use the `OperationN` base class:

```python
class SumN(bt.indicators.OperationN):
    lines = ('sumn',)
    func = math.fsum  # Use the function to sum values
```

Sources: [backtrader/indicators/basicops.py:47-68](), [backtrader/indicators/basicops.py:161-173]()

## Debugging Custom Indicators

When developing custom indicators, you might need to debug their behavior. Here are some useful approaches:

### 1. Print Values During Calculation

```python
def next(self):
    current_data = self.data[0]
    previous_data = self.data[-1]
    
    # Print relevant values for debugging
    print(f"Bar: {len(self)}, Data: {current_data}, Prev: {previous_data}")
    
    self.lines.myindicator[0] = some_calculation()
```

### 2. Validate Minimum Period

Ensure your indicator produces values only after its minimum period:

```python
def __init__(self):
    # Explicitly set the minimum period
    self.addminperiod(self.p.period)
    print(f"Indicator minimum period: {self._minperiod}")
    
    super(MyIndicator, self).__init__()
```

## Conclusion

Creating custom indicators in Backtrader involves understanding the line system, implementing calculation logic, and properly managing periods. By following the patterns described in this guide, you can develop efficient and effective technical indicators for your trading strategies.

Remember that custom indicators can be used just like built-in indicators within strategies, allowing you to extend Backtrader's functionality to meet your specific analysis needs.

---

# Page: Performance Analysis

# Performance Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/analyzer.py](backtrader/analyzer.py)
- [backtrader/analyzers/annualreturn.py](backtrader/analyzers/annualreturn.py)
- [backtrader/analyzers/sharpe.py](backtrader/analyzers/sharpe.py)
- [backtrader/analyzers/timereturn.py](backtrader/analyzers/timereturn.py)
- [backtrader/observers/benchmark.py](backtrader/observers/benchmark.py)
- [backtrader/observers/broker.py](backtrader/observers/broker.py)
- [backtrader/observers/drawdown.py](backtrader/observers/drawdown.py)
- [backtrader/observers/timereturn.py](backtrader/observers/timereturn.py)
- [backtrader/observers/trades.py](backtrader/observers/trades.py)

</details>



The Performance Analysis system in Backtrader provides tools for evaluating trading strategy performance through metrics calculation and visualization. This page covers the core components responsible for measuring, analyzing, and displaying performance metrics during and after strategy execution.

For information about specific technical indicators used in strategies, see [Technical Indicators](#4). For details on plotting and visualization capabilities, see [Visualization](#6).

## Overview of Performance Analysis Components

Backtrader's performance analysis system consists of two primary component types:

1. **Analyzers**: Calculate performance metrics and statistics, returning numerical results
2. **Observers**: Track values during execution for both analysis and visualization

```mermaid
flowchart TD
    subgraph "Performance Analysis System"
        Analyzers["Analyzers"]
        Observers["Observers"]
    end
    
    subgraph "Strategy Execution"
        Cerebro["Cerebro"]
        Strategy["Strategy"]
        Broker["Broker"]
    end
    
    subgraph "Performance Metrics"
        Returns["Returns Analysis"]
        RiskMetrics["Risk Metrics"]
        TradeStats["Trade Statistics"]
        DrawDown["Drawdown Analysis"]
        Benchmark["Benchmark Comparison"]
    end
    
    Cerebro --> Strategy
    Cerebro --> Broker
    Cerebro --> Analyzers
    Cerebro --> Observers
    
    Analyzers --> Returns
    Analyzers --> RiskMetrics
    Analyzers --> TradeStats
    
    Observers --> DrawDown
    Observers --> Returns
    Observers --> Benchmark
    
    Strategy --> Analyzers
    Strategy --> Observers
    Broker --> Analyzers
    Broker --> Observers
```

Sources: [backtrader/analyzer.py:89-286](), [backtrader/observers/trades.py:32-65]()

## Architecture and Component Hierarchy

The performance analysis components are organized in a hierarchical structure, with base classes providing the foundation for specialized implementations.

```mermaid
classDiagram
    class Analyzer {
        +create_analysis()
        +get_analysis()
        +start()
        +stop()
        +next()
        +prenext()
        +nextstart()
        +notify_order()
        +notify_trade()
        +notify_cashvalue()
        +notify_fund()
    }
    
    class TimeFrameAnalyzerBase {
        +timeframe
        +compression
        +_dt_over()
        +on_dt_over()
    }
    
    class Observer {
        +lines
        +plotinfo
        +plotlines
        +next()
    }
    
    TimeFrameAnalyzerBase --|> Analyzer
    
    SharpeRatio --|> Analyzer
    AnnualReturn --|> Analyzer
    TimeReturn_A --|> TimeFrameAnalyzerBase
    
    Trades --|> Observer
    DrawDown --|> Observer
    Broker_Obs --|> Observer
    Benchmark --|> Observer
    TimeReturn_Obs --|> Observer
```

Sources: [backtrader/analyzer.py:89-286](), [backtrader/analyzer.py:289-446](), [backtrader/analyzers/sharpe.py:33-221](), [backtrader/observers/trades.py:32-65]()

## Analyzers

Analyzers are components that calculate performance metrics during strategy execution and provide results through their `get_analysis()` method. They are non-graphical components primarily focused on numerical analysis.

### Analyzer Base Class

The `Analyzer` base class provides the foundation for all analyzer implementations with lifecycle methods that mirror those of strategies:

- `start()` - Called when the strategy starts
- `next()`, `prenext()`, `nextstart()` - Called on each bar
- `stop()` - Called when the strategy stops
- `notify_order()`, `notify_trade()`, `notify_cashvalue()`, `notify_fund()` - Notification callbacks

Analyzers are added to a Cerebro instance using `addanalyzer()` and results are retrieved after running the backtest with `get_analyzer()`.

```python
# Example usage (not part of codebase)
cerebro = bt.Cerebro()
cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='mysharpe')
cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
results = cerebro.run()
print(results[0].analyzers.mysharpe.get_analysis())
print(results[0].analyzers.drawdown.get_analysis())
```

Sources: [backtrader/analyzer.py:89-286]()

### Key Analyzers

Backtrader includes several built-in analyzers for common performance metrics:

| Analyzer | Description | Key Metrics |
|----------|-------------|-------------|
| SharpeRatio | Calculates the Sharpe ratio (return vs risk) | sharperatio |
| TimeReturn | Calculates returns over specific time periods | {datetime: return} |
| AnnualReturn | Calculates yearly returns | {year: return} |
| DrawDown | Calculates drawdown statistics | drawdown, max drawdown, length |
| TradeAnalyzer | Comprehensive trade statistics | win/loss count, win/loss ratio, PnL |

Sources: [backtrader/analyzers/sharpe.py:33-221](), [backtrader/analyzers/timereturn.py:27-142](), [backtrader/analyzers/annualreturn.py:30-89]()

### Time-based Analysis

Many analyzers operate on specific timeframes. The `TimeFrameAnalyzerBase` class extends the base `Analyzer` to provide timeframe-specific capabilities:

- Supports different timeframes (days, weeks, months, years)
- Handles compression for intraday timeframes
- Detects timeframe boundaries for period-based calculations

```mermaid
flowchart TD
    A["Strategy next()"] --> B["TimeFrameAnalyzerBase._next()"]
    B --> C{"Timeframe boundary?"}
    C -->|Yes| D["on_dt_over()"]
    C -->|No| E["next()"]
    D --> E
    E --> F["Calculate metrics"]
```

Sources: [backtrader/analyzer.py:289-446](), [backtrader/analyzers/timereturn.py:27-142]()

## Observers

Observers are similar to analyzers but are designed to track values during strategy execution and can be visualized on charts. They are line-based objects that store values at each point in time.

### Observer Mechanism

Observers:
- Store values in line objects (similar to indicators)
- Have plotting capabilities with configurable appearance
- Follow the same lifecycle as analyzers and strategies
- Usually focus on a single metric or related set of metrics

Observers are added to Cerebro using `addobserver()`:

```python
# Example usage (not part of codebase)
cerebro = bt.Cerebro()
cerebro.addobserver(bt.observers.DrawDown)
cerebro.addobserver(bt.observers.Trades)
cerebro.run()
cerebro.plot()  # Includes observer plots
```

Sources: [backtrader/observers/trades.py:32-65](), [backtrader/observers/broker.py:27-144]()

### Key Observers

Backtrader includes several built-in observers for common metrics:

| Observer | Description | Lines |
|----------|-------------|-------|
| Broker/Cash/Value | Portfolio value and cash | value, cash |
| Trades | Trade profit/loss | pnlplus, pnlminus |
| DrawDown | Current drawdown levels | drawdown, maxdrawdown |
| TimeReturn | Time-based returns | timereturn |
| Benchmark | Strategy vs benchmark | return, benchmark |

Sources: [backtrader/observers/broker.py:27-144](), [backtrader/observers/trades.py:32-65](), [backtrader/observers/drawdown.py:28-120](), [backtrader/observers/timereturn.py:33-89](), [backtrader/observers/benchmark.py:28-119]()

## Performance Metrics Calculation

### Returns Calculation

Returns are calculated using various methods depending on the analyzer:

1. **TimeReturn** - Calculates returns between timeframe boundaries:
   ```
   return = (current_value / starting_value) - 1.0
   ```

2. **AnnualReturn** - Calculates returns between year boundaries:
   ```
   annual_return = (end_of_year_value / start_of_year_value) - 1.0
   ```

Sources: [backtrader/analyzers/timereturn.py:27-142](), [backtrader/analyzers/annualreturn.py:30-89]()

### Risk-Adjusted Returns

The Sharpe Ratio is the primary risk-adjusted return metric, calculated as:

```
sharpe_ratio = (average_return - risk_free_rate) / standard_deviation_of_returns
```

The `SharpeRatio` analyzer has parameters for:
- Timeframe and compression
- Risk-free rate
- Annualization
- Bessels correction for standard deviation

Sources: [backtrader/analyzers/sharpe.py:33-221]()

### Drawdown Analysis

Drawdown tracks the decline from peak values:

```
drawdown = 100.0 * (peak_value - current_value) / peak_value
```

Both the current drawdown and the maximum drawdown are tracked. The `DrawDown` observer visualizes this in real-time.

Sources: [backtrader/observers/drawdown.py:28-120]()

### Trade Statistics

Trade statistics track performance on a per-trade basis, analyzing:
- Win/loss counts and ratios
- Profit/loss per trade
- Trade durations
- Consecutive wins/losses

The `Trades` observer visualizes individual trade PnL when trades are closed.

Sources: [backtrader/observers/trades.py:32-65]()

## Performance Analysis Lifecycle

The performance analysis components follow the same lifecycle as the strategy:

```mermaid
sequenceDiagram
    participant Cerebro
    participant Strategy
    participant Analyzer
    participant Observer
    
    Cerebro->>Analyzer: create_analysis()
    Cerebro->>Strategy: start()
    Cerebro->>Analyzer: start()
    Cerebro->>Observer: start()
    
    loop For each bar
        Cerebro->>Strategy: next()
        Strategy->>Analyzer: notify_trade()/notify_order()
        Strategy->>Observer: notify_trade()/notify_order()
        Cerebro->>Analyzer: next()
        Cerebro->>Observer: next()
    end
    
    Cerebro->>Strategy: stop()
    Cerebro->>Analyzer: stop()
    Cerebro->>Observer: stop()
    Cerebro->>Analyzer: get_analysis()
```

Sources: [backtrader/analyzer.py:89-286]()

## Integration with Cerebro and Strategy

### Adding Analysis Components

Analyzers and observers are added to the Cerebro instance:

```python
# Example usage (not part of codebase)
cerebro = bt.Cerebro()
cerebro.addstrategy(MyStrategy)

# Add analyzers
cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')

# Add observers
cerebro.addobserver(bt.observers.Trades)
cerebro.addobserver(bt.observers.DrawDown)
```

### Retrieving Results

Results are retrieved after running the backtest:

```python
# Example usage (not part of codebase)
results = cerebro.run()
strategy = results[0]  # First strategy instance

# Get analyzer results
sharpe = strategy.analyzers.sharpe.get_analysis()
drawdown = strategy.analyzers.drawdown.get_analysis()

# Print results
print(f"Sharpe Ratio: {sharpe['sharperatio']:.2f}")
print(f"Max Drawdown: {drawdown['max']['drawdown']:.2f}%")
```

### Visualization

Observer data is automatically included in plots when `cerebro.plot()` is called:

```python
# Example usage (not part of codebase)
cerebro.plot(style='candle')  # Plot will include observer data
```

Sources: [backtrader/analyzer.py:89-286](), [backtrader/observers/trades.py:32-65]()

## Benchmarking

The Benchmark observer allows comparing strategy performance against a reference asset:

```mermaid
flowchart LR
    Strategy["Strategy Performance"] --> Compare["Benchmark Observer"]
    Reference["Reference Asset Price"] --> Compare
    Compare --> Display["Performance Comparison Plot"]
```

The `Benchmark` observer:
- Tracks strategy returns
- Tracks returns of a reference asset (data feed)
- Plots both on the same graph for easy comparison

Sources: [backtrader/observers/benchmark.py:28-119]()

## Practical Usage Example

Below is a typical workflow for performance analysis in Backtrader:

```python
# Example usage (not part of codebase)
import backtrader as bt

# Create Cerebro instance
cerebro = bt.Cerebro()

# Add data
data = bt.feeds.YahooFinanceData(dataname='AAPL', fromdate=datetime(2019, 1, 1), 
                               todate=datetime(2020, 1, 1))
cerebro.adddata(data)

# Add strategy
cerebro.addstrategy(MyStrategy)

# Add analyzers
cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')

# Add observers
cerebro.addobserver(bt.observers.Trades)
cerebro.addobserver(bt.observers.DrawDown)
cerebro.addobserver(bt.observers.Value)

# Run backtest
results = cerebro.run()
strategy = results[0]

# Print results
print(f"Sharpe Ratio: {strategy.analyzers.sharpe.get_analysis()['sharperatio']:.2f}")
print(f"Max Drawdown: {strategy.analyzers.drawdown.get_analysis()['max']['drawdown']:.2f}%")

# Plot results
cerebro.plot()
```

## Common Performance Metrics in Backtrader

Below is a summary of the most commonly used performance metrics available in Backtrader:

| Metric | Description | Component | Method |
|--------|-------------|-----------|--------|
| Total Return | Overall return of the strategy | TimeReturn Analyzer | `get_analysis()` |
| Annual Returns | Year-by-year returns | AnnualReturn Analyzer | `get_analysis()` |
| Sharpe Ratio | Risk-adjusted return | SharpeRatio Analyzer | `get_analysis()['sharperatio']` |
| Max Drawdown | Maximum peak-to-trough decline | DrawDown Analyzer | `get_analysis()['max']['drawdown']` |
| Win Rate | Percentage of winning trades | TradeAnalyzer | `get_analysis()['won']['total'] / get_analysis()['total']['total']` |
| Profit Factor | Gross profit / gross loss | TradeAnalyzer | `get_analysis()['won']['pnl']['total'] / abs(get_analysis()['lost']['pnl']['total'])` |
| Portfolio Value | Current portfolio value | Value Observer | Lines attribute (for plotting) |

Sources: [backtrader/analyzers/sharpe.py:33-221](), [backtrader/analyzers/timereturn.py:27-142](), [backtrader/observers/drawdown.py:28-120]()

## Custom Performance Analysis

Backtrader's modular design makes it straightforward to create custom analyzers and observers by subclassing the base classes:

```python
# Example custom analyzer (not part of codebase)
class MyCustomAnalyzer(bt.Analyzer):
    def create_analysis(self):
        self.rets = OrderedDict()
        self.rets['metric1'] = 0.0
        self.rets['metric2'] = 0.0
        
    def next(self):
        # Update metrics on each bar
        pass
        
    def stop(self):
        # Final calculations
        pass
```

When creating custom analyzers, the most important methods to implement are:
- `create_analysis()` - Initialize data structures
- `next()` - Update calculations on each bar
- `stop()` - Finalize calculations
- `get_analysis()` - Return results (often just returning self.rets)

---

# Page: Analyzers

# Analyzers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/analyzer.py](backtrader/analyzer.py)
- [backtrader/analyzers/annualreturn.py](backtrader/analyzers/annualreturn.py)
- [backtrader/analyzers/sharpe.py](backtrader/analyzers/sharpe.py)
- [backtrader/analyzers/timereturn.py](backtrader/analyzers/timereturn.py)

</details>



## Introduction to Analyzers

Analyzers are key components in the Backtrader framework that calculate and report metrics about a strategy's performance. Unlike [Observers](#5.2), which primarily focus on tracking and visualizing strategy activity during simulation, Analyzers compute more sophisticated metrics and statistics that are typically accessed after a backtest completes.

Analyzers can measure various aspects of performance such as returns over different time periods, risk-adjusted metrics like Sharpe ratio, drawdowns, and trade statistics.

Sources: [backtrader/analyzer.py:89-288]()

## Analyzer Architecture

Analyzers in Backtrader follow a consistent architecture that enables them to interact with strategies and compute metrics.

```mermaid
classDiagram
    class Analyzer {
        +strategy
        +datas
        +rets: OrderedDict
        +start()
        +stop()
        +prenext()
        +nextstart()
        +next()
        +notify_order(order)
        +notify_trade(trade)
        +notify_cashvalue(cash, value)
        +notify_fund(cash, value, fundvalue, shares)
        +create_analysis()
        +get_analysis()
        +print()
        +pprint()
    }
    
    class TimeFrameAnalyzerBase {
        +params(timeframe, compression)
        +timeframe
        +compression
        +dtcmp
        +dtkey
        +_dt_over()
        +on_dt_over()
    }
    
    class SharpeRatio {
        +params(riskfreerate, factor, convertrate, annualize)
        +ratio
    }
    
    class TimeReturn {
        +params(data, firstopen, fund)
        +_value_start
        +_lastvalue
    }
    
    class AnnualReturn {
        +rets: list
        +ret: OrderedDict
    }
    
    Analyzer <|-- TimeFrameAnalyzerBase
    TimeFrameAnalyzerBase <|-- TimeReturn
    Analyzer <|-- SharpeRatio
    Analyzer <|-- AnnualReturn
```

Sources: [backtrader/analyzer.py:89-138](), [backtrader/analyzer.py:299-307](), [backtrader/analyzers/sharpe.py:33-41](), [backtrader/analyzers/timereturn.py:27-32](), [backtrader/analyzers/annualreturn.py:30-38]()

## Lifecycle and Flow

Analyzers operate within the framework's execution cycle, providing a set of methods that get called at specific times during the simulation.

```mermaid
sequenceDiagram
    participant Cerebro
    participant Strategy
    participant Analyzer
    
    Cerebro->>Strategy: add analyzer
    Strategy->>Analyzer: create(params)
    Analyzer->>Analyzer: create_analysis()
    
    Cerebro->>Strategy: start
    Strategy->>Analyzer: _start()
    Analyzer->>Analyzer: start()
    
    loop For each bar
        Cerebro->>Strategy: next
        Strategy->>Analyzer: _next()
        Analyzer->>Analyzer: next()
        
        Cerebro->>Strategy: notify_order
        Strategy->>Analyzer: _notify_order()
        Analyzer->>Analyzer: notify_order()
        
        Cerebro->>Strategy: notify_trade
        Strategy->>Analyzer: _notify_trade()
        Analyzer->>Analyzer: notify_trade()
        
        Cerebro->>Strategy: notify_cashvalue
        Strategy->>Analyzer: _notify_cashvalue()
        Analyzer->>Analyzer: notify_cashvalue()
    end
    
    Cerebro->>Strategy: stop
    Strategy->>Analyzer: _stop()
    Analyzer->>Analyzer: stop()
    
    Cerebro->>Strategy: get results
    Strategy->>Analyzer: get_analysis()
    Analyzer-->>Strategy: analysis results
    Strategy-->>Cerebro: analyzer results
```

Sources: [backtrader/analyzer.py:138-246]()

## Analyzer Base Class

The `Analyzer` base class in Backtrader provides the foundation for all analyzers. It defines a common interface and functionality that all analyzers share.

### Key Properties

- `strategy`: Reference to the strategy the analyzer is attached to
- `datas`: Access to all data feeds in the system
- `data` (alias for `datas[0]`): Shortcut to the first data feed
- `rets`: An `OrderedDict` to store analysis results

### Core Methods

- **Lifecycle Methods**: 
  - `start()`: Called when the backtest begins
  - `stop()`: Called when the backtest ends
  - `prenext()`: Called before the minimum period is reached
  - `next()`: Called for each bar once minimum period is reached
  - `nextstart()`: Called once when the minimum period is first reached

- **Notification Methods**:
  - `notify_trade(trade)`: Called when trades occur
  - `notify_order(order)`: Called when order status changes
  - `notify_cashvalue(cash, value)`: Called with broker cash/value before each cycle
  - `notify_fund(cash, value, fundvalue, shares)`: Called with fund-related values

- **Analysis Methods**:
  - `create_analysis()`: Sets up the data structures for analysis
  - `get_analysis()`: Returns analysis results (typically an OrderedDict)
  - `print()`, `pprint()`: Output methods for analysis results

Sources: [backtrader/analyzer.py:89-139](), [backtrader/analyzer.py:202-286]()

## TimeFrame Analyzers

Many analyzers need to calculate metrics over specific timeframes (yearly, monthly, etc.). The `TimeFrameAnalyzerBase` class provides functionality for these cases.

### Key Features

- Handles timeframe boundaries (day, week, month, year)
- Provides `on_dt_over()` method called when crossing timeframe boundaries
- Supports various timeframes through the `timeframe` and `compression` parameters
- Includes utilities for intraday timeframes (minutes, seconds, microseconds)

Sources: [backtrader/analyzer.py:299-446]()

## Common Analyzer Types

Backtrader includes several built-in analyzers for common performance metrics:

### Return Analyzers

- `TimeReturn`: Calculates returns over specified timeframes
- `AnnualReturn`: Calculates returns by calendar year

### Risk Metrics

- `SharpeRatio`: Calculates the Sharpe ratio (risk-adjusted returns)
- `SharpeRatio_A`: Provides Sharpe ratio in annualized form

Here's a comparison of the key return analyzers:

| Analyzer | Purpose | Key Parameters | Output |
|----------|---------|----------------|--------|
| TimeReturn | Returns over specified timeframe | timeframe, compression, data | Dict of returns by datetime |
| AnnualReturn | Calendar year returns | None | Dict of returns by year |
| SharpeRatio | Risk-adjusted performance | riskfreerate, timeframe, annualize | Sharpe ratio value |

Sources: [backtrader/analyzers/timereturn.py:27-142](), [backtrader/analyzers/annualreturn.py:30-89](), [backtrader/analyzers/sharpe.py:33-221]()

## Using Analyzers

### Adding Analyzers to a Strategy

Analyzers are added to a Cerebro instance and automatically attached to the strategy:

```python
cerebro = bt.Cerebro()
cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='mysharpe')
cerebro.addanalyzer(bt.analyzers.TimeReturn, timeframe=bt.TimeFrame.Months)
results = cerebro.run()
```

### Accessing Analysis Results

Analysis results can be retrieved after the strategy has been run:

```python
# For a single strategy
strat = results[0]
sharpe = strat.analyzers.mysharpe.get_analysis()

# Printing analyzer results
strat.analyzers.mysharpe.print()
```

Sources: [backtrader/analyzer.py:247-268](), [backtrader/analyzer.py:269-286]()

## Creating Custom Analyzers

To create a custom analyzer, extend the `Analyzer` or `TimeFrameAnalyzerBase` class:

```mermaid
flowchart TD
    A["Define Custom Analyzer Class"] --> B["Override create_analysis()"]
    B --> C["Implement start() if needed"]
    C --> D["Implement next() or prenext()/nextstart()"]
    D --> E["Implement notify_xxx() if needed"]
    E --> F["Override stop() if final calculations needed"]
    F --> G["Ensure get_analysis() returns results"]
```

### Best Practices

1. Override `create_analysis()` to set up your data structures
2. Use appropriate notification methods for trade/order-based metrics
3. Implement `next()` for bar-by-bar calculations
4. Use `stop()` for final calculations
5. Ensure `get_analysis()` returns a meaningful result (usually a dict)
6. Use `TimeFrameAnalyzerBase` for period-based metrics (yearly, monthly, etc.)

Sources: [backtrader/analyzer.py:247-268]()

## Hierarchical Organization

Analyzers can have child analyzers, enabling the creation of composite analyzers that aggregate multiple metrics.

```mermaid
flowchart TD
    subgraph "Analyzer Architecture"
        Cerebro["Cerebro"] --> Strategy
        Strategy --> ParentAnalyzer["Parent Analyzer"]
        ParentAnalyzer --> ChildAnalyzer1["Child Analyzer 1"]
        ParentAnalyzer --> ChildAnalyzer2["Child Analyzer 2"]
        Strategy --> IndependentAnalyzer["Independent Analyzer"]
    end
```

The parent analyzer manages the lifecycle of its children, forwarding method calls such as `next()`, `start()`, `stop()`, and the various notification methods.

Sources: [backtrader/analyzer.py:42-46](), [backtrader/analyzer.py:145-200]()

## Conclusion

Analyzers are powerful components in Backtrader that enable comprehensive performance measurement and analysis. They provide a flexible framework for calculating various metrics about a strategy's performance, from simple return calculations to complex risk-adjusted measures.

By understanding how analyzers work and how to create custom ones, users can extend Backtrader's analytical capabilities to suit their specific needs.

---

# Page: Observers

# Observers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/observer.py](backtrader/observer.py)
- [backtrader/observers/__init__.py](backtrader/observers/__init__.py)
- [backtrader/observers/benchmark.py](backtrader/observers/benchmark.py)
- [backtrader/observers/broker.py](backtrader/observers/broker.py)
- [backtrader/observers/buysell.py](backtrader/observers/buysell.py)
- [backtrader/observers/drawdown.py](backtrader/observers/drawdown.py)
- [backtrader/observers/logreturns.py](backtrader/observers/logreturns.py)
- [backtrader/observers/timereturn.py](backtrader/observers/timereturn.py)
- [backtrader/observers/trades.py](backtrader/observers/trades.py)

</details>



Observers in Backtrader are specialized components that monitor and visualize specific aspects of a trading strategy's execution. Unlike [Analyzers](#5.1) which calculate performance metrics at the end of a backtest, Observers track and record values during the entire backtest process, making them particularly useful for visualization purposes.

## Overview of the Observer System

Observers are implemented as line-based objects that capture data points at each step of the backtest. They integrate with Backtrader's plotting system to provide visual feedback on strategy performance, trade execution, equity curves, and other critical metrics.

```mermaid
flowchart TD
    subgraph "Backtrader Core"
        Cerebro["Cerebro"]
        Strategy["Strategy"]
        Broker["Broker"]
    end
    
    subgraph "Observer System"
        Observer["Observer Base Class"]
        BuySell["BuySell Observer"]
        Trades["Trades Observer"]
        DrawDown["DrawDown Observer"]
        BrokerObserver["Broker Observer"]
        TimeReturn["TimeReturn Observer"]
        Benchmark["Benchmark Observer"]
    end
    
    Cerebro -->|"addobserver()"| Observer
    Strategy -->|"notifies"| Observer
    Broker -->|"provides data to"| Observer
    Observer -->|"records to"| LineBuffer["LineBuffer"]
    Observer -->|"visualizes via"| Plot["Plotting System"]
    
    Observer -->|"extends"| BuySell
    Observer -->|"extends"| Trades
    Observer -->|"extends"| DrawDown
    Observer -->|"extends"| BrokerObserver
    Observer -->|"extends"| TimeReturn
    Observer -->|"extends"| Benchmark
```

Sources: [backtrader/observer.py:46-68]()

## Observer Base Class

All observers in Backtrader inherit from the `Observer` base class, which is itself a subclass of `LineIterator`. This inheritance gives observers the ability to maintain time series data using Backtrader's line-based architecture.

Key characteristics of the `Observer` base class include:

- **Line-Based Structure**: Like indicators, observers store time series data in line objects
- **Strategy Clock**: Uses either the strategy's clock or data feeds to synchronize observations
- **Plotting Integration**: Includes default plotting configuration via the `plotinfo` and `plotlines` attributes
- **CSV Export**: Can export observed data to CSV files (controlled via the `csv` attribute)

```mermaid
classDiagram
    LineIterator <|-- ObserverBase
    ObserverBase <|-- Observer
    Observer <|-- BuySell
    Observer <|-- Trades
    Observer <|-- Cash
    Observer <|-- Value
    Observer <|-- Broker
    Observer <|-- DrawDown
    Observer <|-- TimeReturn
    Observer <|-- Benchmark
    
    class Observer {
        +_stclock: bool
        +_OwnerCls: StrategyBase
        +_ltype: LineIterator.ObsType
        +csv: bool
        +plotinfo: dict
        +prenext()
        +next()
        +start()
    }
    
    class BuySell {
        +lines: (buy, sell)
        +barplot: bool
        +bardist: float
    }
    
    class Trades {
        +lines: (pnlplus, pnlminus)
        +pnlcomm: bool
    }
    
    class DrawDown {
        +lines: (drawdown, maxdrawdown)
        +fund: bool
    }
```

Sources: [backtrader/observer.py:46-68](), [backtrader/observers/buysell.py:29-118](), [backtrader/observers/trades.py:32-67](), [backtrader/observers/drawdown.py:28-64]()

## Observer Lifecycle

Observers follow a specific lifecycle within a Backtrader backtest:

1. **Registration**: Observers are added to Cerebro via the `addobserver()` method
2. **Instantiation**: When the backtest starts, Cerebro instantiates the observer
3. **Initialization**: The observer's `__init__()` and `start()` methods run
4. **Observation**: During each step of the backtest, the observer's `next()` method is called
5. **Visualization**: After the backtest, observed values can be displayed through Backtrader's plotting system

This lifecycle ensures that observers can consistently track and record data throughout a backtest.

## Built-in Observers

Backtrader includes several built-in observers for common tracking and visualization needs:

| Observer | Purpose | Key Lines | Source File |
|----------|---------|-----------|------------|
| `BuySell` | Marks buy/sell points on price chart | `buy`, `sell` | buysell.py |
| `Trades` | Tracks PnL of completed trades | `pnlplus`, `pnlminus` | trades.py |
| `Cash` | Tracks broker cash | `cash` | broker.py |
| `Value` | Tracks portfolio value | `value` | broker.py |
| `Broker` | Tracks both cash and value | `cash`, `value` | broker.py |
| `DrawDown` | Tracks drawdown level | `drawdown`, `maxdrawdown` | drawdown.py |
| `TimeReturn` | Tracks returns over specific timeframes | `timereturn` | timereturn.py |
| `Benchmark` | Compares strategy vs benchmark asset | `benchmark` | benchmark.py |
| `LogReturns` | Tracks logarithmic returns | `logret1` | logreturns.py |

Sources: [backtrader/observers/__init__.py:27-34]()

### Buy/Sell Observer

The `BuySell` observer tracks and visualizes the entry and exit points of trades. It displays markers on the price chart at the points where buy and sell orders are executed.

```python
# Example usage of BuySell observer
cerebro = bt.Cerebro()
cerebro.addobserver(bt.observers.BuySell)
```

Configuration parameters:
- `barplot`: When `True`, places markers at fixed distances from price bars
- `bardist`: Sets the distance percentage when `barplot` is enabled

Sources: [backtrader/observers/buysell.py:29-118]()

### Trades Observer

The `Trades` observer visualizes the profit or loss of completed trades. It plots a marker at the close of each trade showing its profitability.

```python
# Example usage of Trades observer
cerebro = bt.Cerebro()
cerebro.addobserver(bt.observers.Trades, pnlcomm=True)
```

Configuration parameters:
- `pnlcomm`: When `True` (default), shows net profit after commissions

Sources: [backtrader/observers/trades.py:32-105]()

### Broker Observers

The broker-related observers monitor the state of the broker throughout the backtest.

- `Cash`: Tracks the remaining cash balance
- `Value`: Tracks the total portfolio value (cash + positions)
- `Broker`: Combines both cash and value tracking

```python
# Example usage of Broker observer
cerebro = bt.Cerebro()
cerebro.addobserver(bt.observers.Broker)
```

Configuration parameters:
- `fund`: Controls whether to track values based on fund mode

Sources: [backtrader/observers/broker.py:27-144]()

### DrawDown Observer

The `DrawDown` observer tracks the current drawdown percentage and the maximum drawdown reached during the backtest.

```python
# Example usage of DrawDown observer
cerebro = bt.Cerebro()
cerebro.addobserver(bt.observers.DrawDown)
```

Configuration parameters:
- `fund`: Controls whether to calculate drawdown based on fund mode

Sources: [backtrader/observers/drawdown.py:28-64]()

### TimeReturn Observer

The `TimeReturn` observer tracks returns over specific timeframes, such as daily, weekly, or monthly returns.

```python
# Example usage of TimeReturn observer
import backtrader as bt
cerebro = bt.Cerebro()
cerebro.addobserver(bt.observers.TimeReturn, timeframe=bt.TimeFrame.Months)
```

Configuration parameters:
- `timeframe`: The timeframe for calculating returns
- `compression`: Compression factor for the timeframe
- `fund`: Controls whether to calculate returns based on fund mode

Sources: [backtrader/observers/timereturn.py:33-89]()

### Benchmark Observer

The `Benchmark` observer compares the strategy's returns against a reference asset, allowing for performance comparison.

```python
# Example usage of Benchmark observer
cerebro = bt.Cerebro()
cerebro.addobserver(bt.observers.Benchmark, data=data1)  # data1 is the benchmark
```

Configuration parameters:
- `data`: Reference asset to track for comparison
- `timeframe`: Timeframe for calculating returns
- `_doprenext`: Controls whether benchmarking starts from data start or strategy start

Sources: [backtrader/observers/benchmark.py:28-119]()

## Observer Implementation Details

Observers take advantage of Backtrader's line architecture to store and access time series data. Every observer:

1. Defines one or more `lines` to store observed values
2. Implements a `next()` method that updates these lines at each step
3. Optionally provides `plotinfo` and `plotlines` dictionaries for visualization configuration

The base Observer class also handles prenext calls by routing them to next:

```python
def prenext(self):
    self.next()
```

This ensures that observers can collect data from the earliest possible point in the backtest.

Sources: [backtrader/observer.py:58-59]()

## Creating Custom Observers

Creating a custom observer involves subclassing the Observer base class and implementing the required methods:

1. Define the lines that will hold the data
2. Implement the `next()` method to update the lines at each step
3. Configure plotting parameters via `plotinfo` and `plotlines`

Example skeleton for a custom observer:

```python
class MyCustomObserver(bt.Observer):
    lines = ('myvalue',)
    
    plotinfo = dict(plot=True, subplot=True)
    plotlines = dict(myvalue=dict(_name='My Custom Value'))
    
    def __init__(self):
        # Initialization code
        pass
        
    def next(self):
        # Update lines at each step
        self.lines.myvalue[0] = some_calculation()
```

## Strategy Observer Flag

Observers with the `_stclock = True` attribute are "strategy-wide" observers that operate based on the strategy's clock rather than data feeds. This ensures they execute once per strategy step, regardless of the number of data feeds.

Most built-in observers are strategy-wide, as indicated by this flag:

```python
_stclock = True  # Present in most observer implementations
```

Sources: [backtrader/observers/buysell.py:45](), [backtrader/observers/trades.py:46](), [backtrader/observers/broker.py:32]()

## Integrating with Analyzers

Some observers use analyzers internally to perform calculations. This is achieved through the `_addanalyzer_slave` method which adds an analyzer specifically for use by the observer.

For example, the `DrawDown` observer uses the `DrawDown` analyzer:

```python
def __init__(self):
    kwargs = self.p._getkwargs()
    self._dd = self._owner._addanalyzer_slave(bt.analyzers.DrawDown, **kwargs)
```

This pattern allows observers to leverage existing analyzer functionality while providing real-time visualization.

Sources: [backtrader/observers/drawdown.py:56-59]()

## Summary

Observers are a crucial component of Backtrader that provide real-time monitoring and visualization of backtest metrics. By leveraging the line-based architecture, they can efficiently track and display various aspects of strategy performance, broker status, and trade execution.

When creating strategies in Backtrader, adding appropriate observers helps in visualizing key metrics and understanding strategy behavior during backtesting. While [Analyzers](#5.1) provide numerical performance metrics after a backtest completes, Observers complement them by offering visual insights throughout the entire backtesting process.

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/plot/finance.py](backtrader/plot/finance.py)
- [backtrader/plot/formatters.py](backtrader/plot/formatters.py)
- [backtrader/plot/multicursor.py](backtrader/plot/multicursor.py)
- [backtrader/plot/plot.py](backtrader/plot/plot.py)
- [backtrader/plot/scheme.py](backtrader/plot/scheme.py)
- [backtrader/plot/utils.py](backtrader/plot/utils.py)
- [backtrader/writer.py](backtrader/writer.py)
- [tests/test_analyzer-sqn.py](tests/test_analyzer-sqn.py)
- [tests/test_analyzer-timereturn.py](tests/test_analyzer-timereturn.py)
- [tests/test_data_replay.py](tests/test_data_replay.py)
- [tests/test_data_resample.py](tests/test_data_resample.py)
- [tests/test_strategy_optimized.py](tests/test_strategy_optimized.py)
- [tests/test_strategy_unoptimized.py](tests/test_strategy_unoptimized.py)
- [tests/test_writer.py](tests/test_writer.py)
- [tests/testcommon.py](tests/testcommon.py)

</details>



The Visualization system in Backtrader provides tools for creating visual representations of backtest results and strategy behavior. It leverages matplotlib to generate charts for data, indicators, observers, and analyzers. This page covers the visualization architecture, components, plot types, and customization options. For information about data output in text or CSV format, see [Writers and Output](#6.2).

## Architecture

The visualization system integrates with Backtrader's core engine to transform backtest data into visual representations. It's primarily accessed through Cerebro's `plot()` method after a strategy has been run.

```mermaid
flowchart TD
    subgraph "Core Engine"
        Cerebro["Cerebro"]
        Strategy["Strategy"]
        DataFeed["DataFeed"]
    end
    
    subgraph "Visualization System"
        Plot["Plot"]
        PlotScheme["PlotScheme"]
        Finance["Finance Plotters"]
        Formatters["Date/Value Formatters"]
        MultiCursor["MultiCursor"]
    end
    
    Cerebro -- "run()" --> Strategy
    DataFeed --> Strategy
    Cerebro -- "plot()" --> Plot
    Plot --> PlotScheme
    Plot --> Finance
    Plot --> Formatters
    Plot --> MultiCursor
```

Sources: [backtrader/plot/plot.py:119-176](). [backtrader/plot/plot.py:48-95]()

## Key Components

### Plot Class

The `Plot` class is the central component, managing the creation of charts and handling the placement of data, indicators, and observers on the appropriate subplots.

```mermaid
classDiagram
    class Plot {
        +plot(strategy, figid, numfigs, iplot, start, end)
        +plotdata(data, indicators)
        +plotind(iref, ind, subinds, upinds, downinds)
        +plotvolume(data, opens, highs, lows, closes, volumes, label)
        +show()
        +savefig(fig, filename, width, height, dpi, tight)
    }
    
    class PInfo {
        +newfig(figid, numfig, mpyplot)
        +nextcolor(ax)
        +color(ax)
        +zordernext(ax)
        +zordercur(ax)
    }
    
    Plot -- PInfo: uses
```

Sources: [backtrader/plot/plot.py:97-149](). [backtrader/plot/plot.py:50-94]()

### PlotScheme Class

The `PlotScheme` class defines the visual aesthetics of charts, providing dozens of customizable parameters for styling plot elements.

```mermaid
classDiagram
    class PlotScheme {
        +style: String
        +ytight: Boolean
        +yadjust: Float
        +grid: Boolean
        +loc: String
        +barup: String
        +bardown: String
        +volume: Boolean
        +voloverlay: Boolean
        +volscaling: Float
        +volup: String
        +voldown: String
        +legendind: Boolean
        +legendindloc: String
        +legenddataloc: String
        +linevalues: Boolean
        +valuetags: Boolean
        +color(idx): String
    }
```

Sources: [backtrader/plot/scheme.py:77-189]()

### Finance Module

Contains specialized plotting functions for financial data displays:

```mermaid
classDiagram
    class Finance {
        +plot_candlestick(ax, x, opens, highs, lows, closes)
        +plot_ohlc(ax, x, opens, highs, lows, closes)
        +plot_volume(ax, x, opens, closes, volumes)
        +plot_lineonclose(ax, x, closes)
    }
    
    class CandlestickPlotHandler
    class OHLCPlotHandler
    class VolumePlotHandler
    class LineOnClosePlotHandler
    
    Finance -- CandlestickPlotHandler
    Finance -- OHLCPlotHandler
    Finance -- VolumePlotHandler
    Finance -- LineOnClosePlotHandler
```

Sources: [backtrader/plot/finance.py:34-594]()

### Formatters and Utilities

The system includes specialized formatters for date and volume data display, along with utilities for customizing the visual elements.

```mermaid
classDiagram
    class Formatters {
        +MyVolFormatter
        +MyDateFormatter
        +getlocator(xdates, numticks, tz)
    }
    
    class MultiCursor {
        +connect()
        +disconnect()
        +clear(event)
        +onmove(event)
    }
```

Sources: [backtrader/plot/formatters.py:30-124](). [backtrader/plot/multicursor.py:95-239]()

## Plot Types

Backtrader supports several plot types for different data visualization needs:

```mermaid
flowchart TD
    subgraph "Price Data Plots"
        Candle["Candlestick"]
        OHLC["OHLC Bars"]
        Line["Line on Close"]
    end
    
    subgraph "Volume Plots"
        VolSep["Separate Volume Plot"]
        VolOver["Volume Overlay"]
    end
    
    subgraph "Indicator/Observer Plots"
        IndOver["Indicator Overlay"]
        IndSep["Separate Indicator Plot"]
        ObsPlot["Observer Plot"]
    end
    
    Plot["Plot System"] --> Candle
    Plot --> OHLC
    Plot --> Line
    Plot --> VolSep
    Plot --> VolOver
    Plot --> IndOver
    Plot --> IndSep
    Plot --> ObsPlot
```

Sources: [backtrader/plot/plot.py:642-762](). [backtrader/plot/finance.py:211-594]()

### OHLC Data Plotting

The system supports three main styles for price data:

1. **Line**: Simple line connecting closing prices
2. **Bar**: Traditional OHLC bars
3. **Candlestick**: Japanese candlestick charts

```python
# Set the plot style
cerebro.plot(style='candle')  # Options: 'line', 'bar', 'candle'
```

Sources: [backtrader/plot/plot.py:697-730]()

### Volume Plotting

Volume can be displayed either as an overlay on the price chart or as a separate subplot:

```python
# Enable volume display
cerebro.plot(volume=True, voloverlay=False)  # Separate volume subplot
cerebro.plot(volume=True, voloverlay=True)   # Volume overlay on price chart
```

Sources: [backtrader/plot/plot.py:578-640](). [backtrader/plot/plot.py:747-758]()

### Indicator and Observer Plotting

Indicators and observers can be plotted on their own subplots or overlaid on data charts. This behavior is controlled through the `plotinfo` parameters of each indicator or observer.

Sources: [backtrader/plot/plot.py:382-576](), [backtrader/plot/plot.py:827-884]()

## Customization Options

The appearance of plots can be extensively customized through the `PlotScheme` parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `style` | Plot style for OHLC data | 'line' |
| `barup`/`bardown` | Colors for up/down bars | '0.75'/'red' |
| `barupfill`/`bardownfill` | Fill for up/down candles | True/True |
| `volup`/`voldown` | Colors for up/down volume | '#aaaaaa'/'#cc6073' |
| `grid` | Display grid on charts | True |
| `ytight` | Tight y-axis scaling | False |
| `volume` | Show volume | True |
| `voloverlay` | Volume as overlay | True |
| `legendind` | Show indicator legends | True |
| `linevalues` | Show line values | True |
| `valuetags` | Show value tags | True |

```python
# Example of customizing plot appearance
cerebro.plot(
    style='candle',
    barup='green',
    bardown='red',
    volume=True,
    voloverlay=False,
    grid=False,
    valuetags=True
)
```

Sources: [backtrader/plot/scheme.py:77-189]()

## Usage Examples

### Basic Plot

```python
import backtrader as bt

# Create Cerebro instance
cerebro = bt.Cerebro()

# Add data feed and strategy
cerebro.adddata(data)
cerebro.addstrategy(MyStrategy)

# Run strategy
cerebro.run()

# Generate default plot
cerebro.plot()
```

### Customized Plot with Date Range

```python
import datetime

# Run strategy
results = cerebro.run()

# Plot with customized appearance and date range
start_date = datetime.datetime(2020, 1, 1)
end_date = datetime.datetime(2020, 12, 31)

cerebro.plot(
    style='candle',
    barup='green',
    bardown='red',
    volume=True,
    start=start_date,
    end=end_date
)
```

### Saving Plots to File

```python
# Plot and save the figure
figs = cerebro.plot(style='candle')
fig = figs[0][0]  # Get the first figure
fig.savefig('backtest_results.png', dpi=300, bbox_inches='tight')
```

Sources: [backtrader/plot/plot.py:823-826]()

## Multi-Timeframe Visualization

When working with multiple timeframes, each data feed creates its own subplot with appropriate time formatting:

```python
# Add data feeds with different timeframes
data1 = bt.feeds.YahooFinanceData(dataname='AAPL', timeframe=bt.TimeFrame.Days)
data2 = bt.feeds.YahooFinanceData(dataname='AAPL', timeframe=bt.TimeFrame.Weeks)

cerebro.adddata(data1)
cerebro.adddata(data2)

# Run and plot - each timeframe will be shown in its own subplot
cerebro.run()
cerebro.plot()
```

Sources: [backtrader/plot/plot.py:642-693](), [backtrader/plot/formatters.py:30-68]()

## Implementation Details

### Data Plotting Process

The plotting process begins with `Cerebro.plot()`, which instantiates a `Plot` object. This object:

1. Sorts data, indicators, and observers into appropriate groups (`dplotstop`, `dplotsup`, `dplotsdown`, `dplotsover`)
2. Calculates the required number of rows for all subplots
3. Creates figure and subplot grid
4. Plots each element in the correct order
5. Adds interactive MultiCursor for cross-subplot tracking

Sources: [backtrader/plot/plot.py:119-272](). [backtrader/plot/plot.py:827-884]()

### Plot Interactions

The `MultiCursor` class enhances interactivity by displaying coordinated cursor lines across multiple subplots, making it easier to analyze relationships between different data elements.

Sources: [backtrader/plot/multicursor.py:95-239]()

---

# Page: Plotting

# Plotting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/plot/finance.py](backtrader/plot/finance.py)
- [backtrader/plot/formatters.py](backtrader/plot/formatters.py)
- [backtrader/plot/multicursor.py](backtrader/plot/multicursor.py)
- [backtrader/plot/plot.py](backtrader/plot/plot.py)
- [backtrader/plot/scheme.py](backtrader/plot/scheme.py)
- [backtrader/plot/utils.py](backtrader/plot/utils.py)

</details>



The plotting system in Backtrader provides visualization capabilities for backtesting results, enabling traders to analyze their strategies visually. It leverages matplotlib to render charts of financial data, indicators, observers, and other components in a configurable and extensible manner.

For information about text-based output and logging, see [Writers and Output](#6.2).

## Overview of the Plotting System

Backtrader's plotting system is designed to create comprehensive visualizations of trading strategies, market data, and indicators. The system automatically handles the arrangement of multiple subplots, data styling, and synchronization of axes.

The core of the plotting functionality is implemented in the `Plot` class, which manages the creation and arrangement of charts based on the data and indicators from a strategy. The system is highly customizable through the `PlotScheme` class, which controls the visual aspects like colors, styles, and plot features.

```mermaid
flowchart TD
    subgraph "Plotting System"
        Plot["Plot Class"]
        PlotScheme["PlotScheme"]
        Formatters["Custom Formatters"]
        PlotHandlers["Plot Handlers"]
        CandlestickHandler["CandlestickPlotHandler"]
        OHLCHandler["OHLCPlotHandler"]
        VolumeHandler["VolumePlotHandler"]
        LineHandler["LineOnClosePlotHandler"]
    end

    Strategy-->Plot
    Indicators-->Plot
    Observers-->Plot
    DataFeeds-->Plot
    
    Plot-->|"uses"|PlotScheme
    Plot-->|"creates plots with"|PlotHandlers
    PlotHandlers-->CandlestickHandler
    PlotHandlers-->OHLCHandler
    PlotHandlers-->VolumeHandler
    PlotHandlers-->LineHandler
    Plot-->|"formats axes with"|Formatters
```

Sources: [backtrader/plot/plot.py:96-886](), [backtrader/plot/scheme.py:77-189](), [backtrader/plot/finance.py:34-594]()

## Basic Usage

The plotting functionality is typically accessed through Cerebro's `plot()` method, which internally uses the `Plot` class to generate visualizations.

```python
cerebro = bt.Cerebro()
# Add data, strategies, indicators, etc.
cerebro.run()
cerebro.plot()  # Generate and display plots
```

By default, this will create plots for all data feeds, indicators, and observers that have been added to Cerebro, organizing them into a logical hierarchy of charts.

## Plotting Architecture

The plotting system follows a hierarchical organization of charts based on the components of a trading strategy:

```mermaid
flowchart TD
    subgraph "Plot Organization"
        direction TB
        Figure["Figure"]
        DataCharts["Data Charts"]
        IndicatorCharts["Indicator Charts"]
        ObserverCharts["Observer Charts"]
        
        DataCharts-->|"Major Row"|OHLC["OHLC/Candle Data"]
        DataCharts-->|"Major Row"|Volume["Volume (Optional)"]
        DataCharts-->|"Optional Indicators"|DataIndicators["Indicators on Data"]
        
        IndicatorCharts-->|"Minor Row"|Indicator1["Indicator 1"]
        IndicatorCharts-->|"Minor Row"|Indicator2["Indicator 2"]
        
        ObserverCharts-->|"Minor Row"|Observer1["Observer 1"]
        ObserverCharts-->|"Minor Row"|Observer2["Observer 2"]
    end
    
    Figure-->DataCharts
    Figure-->IndicatorCharts
    Figure-->ObserverCharts
```

Sources: [backtrader/plot/plot.py:317-359](), [backtrader/plot/plot.py:361-381]()

The plotting system scales the allocated space for each component based on its type:
- Data (OHLC/candlestick) charts get major rows (default: 5 units)  
- Indicators and observers get minor rows (default: 1 unit)
- This ratio can be customized via the PlotScheme

## PlotScheme - Customizing Appearance

The `PlotScheme` class is the central configuration point for customizing plot appearance. It provides numerous parameters to control colors, styles, plot dimensions, and more.

Key customization options include:

| Category | Parameters | Description |
|----------|------------|-------------|
| Plot Style | `style` | Default 'line', alternatives: 'bar', 'candle' |
| Colors | `barup`, `bardown` | Colors for bullish/bearish bars |
| | `volup`, `voldown` | Colors for volume on up/down days |
| | `lcolors` | Color scheme for indicators |
| Layout | `rowsmajor`, `rowsminor` | Row allocation ratios |
| | `plotdist` | Distance between subplots |
| Features | `volume` | Whether to plot volume |
| | `voloverlay` | Whether volume is overlaid on price |
| | `grid` | Whether to show grid |
| | `legendind` | Whether to show indicator legends |

Example of customizing the plot scheme:

```python
cerebro = bt.Cerebro()
# Add data, strategies, etc.
cerebro.run()

# Customize plot
cerebro.plot(style='candle', barup='white', bardown='black', 
             volume=True, grid=False)
```

Sources: [backtrader/plot/scheme.py:77-189]()

## Plot Types

Backtrader supports several types of financial plots:

### 1. OHLC Bars
Traditional open-high-low-close bars showing price movement.

### 2. Candlestick Charts
Japanese candlestick representation for price data.

### 3. Line on Close
A simple line connecting closing prices.

### 4. Volume
Bar chart showing trading volume, which can be displayed as a separate chart or overlaid on price.

The plot handlers for these different chart types are implemented in `finance.py`:

```mermaid
classDiagram
    class PlotHandler {
        <<interface>>
        +barcollection()
        +legend_artist()
    }
    
    class CandlestickPlotHandler {
        +barcollection()
        +legend_artist()
    }
    
    class OHLCPlotHandler {
        +barcollection()
        +legend_artist()
    }
    
    class VolumePlotHandler {
        +barcollection()
        +legend_artist()
    }
    
    class LineOnClosePlotHandler {
        +barcollection()
        +legend_artist()
    }
    
    PlotHandler <|-- CandlestickPlotHandler
    PlotHandler <|-- OHLCPlotHandler
    PlotHandler <|-- VolumePlotHandler
    PlotHandler <|-- LineOnClosePlotHandler
    
    plot_candlestick --> CandlestickPlotHandler
    plot_ohlc --> OHLCPlotHandler
    plot_volume --> VolumePlotHandler
    plot_lineonclose --> LineOnClosePlotHandler
```

Sources: [backtrader/plot/finance.py:34-238](), [backtrader/plot/finance.py:242-359](), [backtrader/plot/finance.py:362-510](), [backtrader/plot/finance.py:513-594]()

## Plot Generation Process

When `plot()` is called, the following process takes place:

1. **Initialization**:
   - Create a `PInfo` object to store plot information
   - Sort data, indicators, and observers

2. **Layout Calculation**:
   - Calculate the number of rows needed
   - Assign rows to data feeds, indicators, and observers based on the scheme

3. **Figure Creation**:
   - Create matplotlib figures and axes
   - Set up the axis sharing and alignment

4. **Plot Components**:
   - Plot observers first (usually at the top)
   - Plot data feeds with their associated indicators
   - Apply appropriate styling based on `PlotScheme`

5. **Finalization**:
   - Add cursors for mouse tracking
   - Add legends
   - Adjust axes limits
   - Apply formatting to dates on the x-axis

```mermaid
sequenceDiagram
    participant User
    participant Cerebro
    participant Plot
    participant PlotScheme
    participant MPL as Matplotlib
    
    User->>Cerebro: plot()
    Cerebro->>Plot: new Plot(scheme=...)
    Plot->>PlotScheme: new PlotScheme()
    Plot->>Plot: sortdataindicators(strategy)
    Plot->>Plot: calcrows(strategy)
    Plot->>MPL: create figure
    
    loop For each data
        Plot->>Plot: plotdata(data, indicators)
        Plot->>MPL: plot OHLC/Candle
        
        alt If volume enabled
            Plot->>Plot: plotvolume(data, ...)
        end
        
        loop For each indicator on data
            Plot->>Plot: plotind(data, indicator, ...)
        end
    end
    
    loop For top indicators/observers
        Plot->>Plot: plotind(None, observer, ...)
    end
    
    Plot->>MPL: finalize (legends, formatting)
    Plot-->>Cerebro: return figures
    Cerebro-->>User: show plots
```

Sources: [backtrader/plot/plot.py:119-164](), [backtrader/plot/plot.py:642-814](), [backtrader/plot/plot.py:382-526](), [backtrader/plot/plot.py:823-826]()

## Components of the Plot System

### PInfo Class

`PInfo` is an internal class that manages plot information during the plotting process:

- Tracks figures, axes, colors, and handles
- Manages z-order of plot elements
- Keeps track of legends and handles

Sources: [backtrader/plot/plot.py:50-94]()

### Custom Formatters

The plotting system includes custom formatters to handle:

- Date/time formatting on the x-axis
- Volume scaling (K, M, G suffixes)

These formatters make charts more readable and appropriate for financial data visualization.

Sources: [backtrader/plot/formatters.py:30-68](), [backtrader/plot/formatters.py:53-124]()

### MultiCursor

A specialized cursor implementation that synchronizes cursors across multiple subplots, making it easier to analyze data points at the same x position across different indicators and data feeds.

Sources: [backtrader/plot/multicursor.py:95-239]()

## Advanced Features

### 1. Plot Overlays

You can overlay indicators on data charts rather than giving them their own subplot:

```python
# This indicator will be overlaid on the data chart
sma = bt.indicators.SimpleMovingAverage(data, period=20)
sma.plotinfo.plotmaster = data  # Set plot master to data
```

### 2. Customizing Individual Plot Elements

Individual indicators and data feeds can customize their plot appearance:

```python
class MyStrategy(bt.Strategy):
    def __init__(self):
        self.sma1 = bt.indicators.SMA(period=20)
        self.sma2 = bt.indicators.SMA(period=50)
        
        # Customize specific indicator plot
        self.sma1.plotinfo.plotname = 'Fast SMA'
        self.sma1.plotinfo.plot = True
        self.sma1.plotinfo.subplot = True  # Separate subplot
        
        # Customize line appearance
        self.sma1.plotlines.sma.width = 2.0
        self.sma1.plotlines.sma._name = 'SMA(20)'
```

### 3. Value Tags

The system can automatically add value tags showing the latest value of each indicator or data point, making it easier to identify final values.

## Saving Plots

Plots can be saved to files rather than displayed on screen:

```python
cerebro = bt.Cerebro()
# Add data, strategies, etc.
cerebro.run()
figs = cerebro.plot()

# Save the first figure
cerebro.savefig(figs[0], 'my_plot.png', width=16, height=9)
```

Sources: [backtrader/plot/plot.py:823-826]()

## Conclusion

Backtrader's plotting system provides a comprehensive visualization solution for trading strategies. By leveraging matplotlib and adding finance-specific enhancements, it delivers a user-friendly way to analyze strategy performance, price action, indicators, and more in a visually appealing format.

The system is highly customizable while providing sensible defaults, making it accessible to beginners while flexible enough for advanced users who need to fine-tune their visualizations.

---

# Page: Writers and Output

# Writers and Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/writer.py](backtrader/writer.py)
- [tests/test_analyzer-sqn.py](tests/test_analyzer-sqn.py)
- [tests/test_analyzer-timereturn.py](tests/test_analyzer-timereturn.py)
- [tests/test_data_replay.py](tests/test_data_replay.py)
- [tests/test_data_resample.py](tests/test_data_resample.py)
- [tests/test_strategy_optimized.py](tests/test_strategy_optimized.py)
- [tests/test_strategy_unoptimized.py](tests/test_strategy_unoptimized.py)
- [tests/test_writer.py](tests/test_writer.py)
- [tests/testcommon.py](tests/testcommon.py)

</details>



The Backtrader Writer system provides mechanisms to generate formatted output from backtesting results, including CSV files, text reports, and dictionary-formatted data. This system works alongside the [Plotting](#6.1) system but focuses on textual and structured output rather than visualization.

Sources: [backtrader/writer.py:1-235]()

## Core Writer Architecture

The Writer system consists of a base class and specialized implementations that handle different output destinations. These classes follow Backtrader's parameter-based configuration pattern, allowing flexible customization of the output format.

```mermaid
classDiagram
    class WriterBase {
        +MetaParams metaclass
    }
    class WriterFile {
        +params
        +start()
        +stop()
        +next()
        +addheaders()
        +addvalues()
        +writeiterable()
        +writeline()
        +writedict()
    }
    class WriterStringIO {
        +params: out=io.StringIO
        +_start_output()
        +stop()
    }
    
    WriterBase <|-- WriterFile
    WriterFile <|-- WriterStringIO
```

Writers can be integrated into the Cerebro workflow, allowing automatic recording of data during backtest execution:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Cerebro as "Cerebro"
    participant Writer as "Writer"
    participant Strategy as "Strategy"
    participant DataFeed as "DataFeed"
    participant Analyzer as "Analyzer"
    
    User->>Cerebro: create
    User->>Cerebro: adddata(DataFeed)
    User->>Cerebro: addstrategy(Strategy)
    User->>Cerebro: addanalyzer(Analyzer)
    User->>Cerebro: addwriter(Writer)
    User->>Cerebro: run()
    
    Cerebro->>Writer: start()
    
    loop For each bar
        Cerebro->>DataFeed: next()
        DataFeed-->>Cerebro: new bar data
        Cerebro->>Strategy: next()
        Strategy-->>Cerebro: strategy actions
        Cerebro->>Writer: next()
        Cerebro->>Writer: addvalues(bar data)
    end
    
    Cerebro->>Analyzer: get_analysis()
    Analyzer-->>Cerebro: results
    Cerebro->>Writer: writedict(results)
    Cerebro->>Writer: stop()
    Writer-->>User: output file/stream
```

Sources: [backtrader/writer.py:39-41](), [backtrader/writer.py:43-219](), [backtrader/writer.py:221-235](), [tests/testcommon.py:95-101]()

## Writer Classes

### WriterBase

`WriterBase` serves as the minimal foundation for all writer classes, inheriting from Backtrader's parameter metaclass system, which enables the parameters functionality used by child classes.

Sources: [backtrader/writer.py:39-41]()

### WriterFile

`WriterFile` is the primary writer implementation, supporting:
- Writing to various output destinations (files, streams, stdout)
- CSV data output with customizable formatting
- Dictionary formatting with proper indentation
- Line separators for report readability

Key methods:
- `start()` - Initializes the output stream and writes headers in CSV mode
- `next()` - Writes data values in CSV mode for the current bar
- `stop()` - Closes the output stream if configured to do so
- `writedict()` - Formats and writes dictionary data with proper indentation

Sources: [backtrader/writer.py:43-219]()

### WriterStringIO

`WriterStringIO` is a specialized writer that outputs to an in-memory string buffer (`io.StringIO`), useful for capturing output for further processing or for testing.

Sources: [backtrader/writer.py:221-235](), [tests/test_writer.py:44-55]()

## Configuration Parameters

The Writers system offers extensive configuration options through parameters. The main parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `out` | `None` (stdout) | Output destination (file path or stream object) |
| `close_out` | `False` | Whether to close the output stream when done |
| `csv` | `False` | Whether to write CSV-formatted data |
| `csvsep` | `,` | CSV field separator character |
| `csv_filternan` | `True` | Whether to filter out NaN values in CSV output |
| `csv_counter` | `True` | Whether to include a row counter in CSV output |
| `indent` | `2` | Number of spaces for each indentation level |
| `separators` | `['=', '-', '+', '*', ...]` | Characters for section separators |
| `seplen` | `79` | Length of separator lines |
| `rounding` | `None` | Decimal places for rounding floats (None = no rounding) |

Example of setting parameters when adding a writer:

```python
cerebro.addwriter(
    bt.WriterFile, 
    out='backtest_results.csv', 
    csv=True,
    rounding=4
)
```

Sources: [backtrader/writer.py:93-106](), [tests/testcommon.py:95-101]()

## Data Flow and Integration

The Writer system integrates into the Backtrader workflow through the `Cerebro` engine. During backtest execution, data flows from various components to the writer:

```mermaid
flowchart TD
    subgraph "Cerebro Engine"
        CRBR["Cerebro"]
    end
    
    subgraph "Data Sources"
        DF["DataFeed"]
        STRAT["Strategy"]
        IND["Indicators"] 
        OBS["Observers"]
        ANLZ["Analyzers"]
    end
    
    subgraph "Writer System"
        WR["Writer"]
        CSV["CSV Output"]
        DICT["Dictionary Output"]
        REPORT["Text Report"]
    end
    
    DF -->|"Data Values"| CRBR
    STRAT -->|"Actions"| CRBR
    IND -->|"Indicator Values"| CRBR
    OBS -->|"Observation Values"| CRBR
    
    CRBR -->|"addheaders()"| WR
    CRBR -->|"addvalues()"| WR
    ANLZ -->|"get_analysis()"| CRBR
    CRBR -->|"writedict()"| WR
    
    WR -->|"CSV=True"| CSV
    WR -->|"writedict()"| DICT
    WR -->|"writelineseparator()"| REPORT
```

Data selection is controlled by each object's `csv` attribute:
- Data feeds and observers have `csv=True` by default
- Indicators have `csv=False` by default
- This can be overridden for each object

Sources: [backtrader/writer.py:43-69](), [tests/test_writer.py:1-74]()

## CSV Output Mode

When the `csv` parameter is set to `True`, the writer outputs data in CSV format:

1. Headers are written during `start()`
2. Values are collected during `next()` calls
3. Each row is prefixed with a counter if `csv_counter=True`
4. NaN values are filtered out if `csv_filternan=True`

The CSV output includes values from data feeds, indicators, and observers based on their `csv` attribute.

Sources: [backtrader/writer.py:128-150](), [tests/test_writer.py:44-69]()

## Dictionary Output

The `writedict()` method provides sophisticated dictionary formatting capabilities:

- Keys and values are formatted with proper indentation
- Values are formatted according to their type:
  - Subclasses of `LineSeries` show their class name
  - Strings, integers, and floats are printed directly
  - Nested dictionaries are formatted recursively
  - Lists and iterables are joined with commas
- Floating point values can be rounded using the `rounding` parameter

This is particularly useful for displaying analyzer results, strategy parameters, and other structured data.

Sources: [backtrader/writer.py:177-218](), [tests/test_analyzer-sqn.py:165-174]()

## Usage Examples

### Basic Usage with Cerebro

To add a writer to your backtest:

```python
cerebro = bt.Cerebro()
cerebro.adddata(data)
cerebro.addstrategy(MyStrategy)
cerebro.addwriter(bt.WriterFile, out='results.txt')
cerebro.run()
```

### CSV Output

For CSV output of data values:

```python
cerebro.addwriter(bt.WriterFile, csv=True, out='data.csv')
```

### Analyzer Results

To capture analyzer results:

```python
cerebro.addanalyzer(bt.analyzers.SharpeRatio)
cerebro.addwriter(bt.WriterFile)
results = cerebro.run()
# Analyzer results will be formatted and written by the writer
```

### In-Memory Output

Using `WriterStringIO` for in-memory output:

```python
cerebro.addwriter(bt.WriterStringIO, csv=True)
results = cerebro.run()
writer = cerebro.runwriters[0]
output_string = writer.out.getvalue()
```

Sources: [tests/testcommon.py:95-101](), [tests/test_writer.py:42-74](), [tests/test_analyzer-sqn.py:165-174]()

## Integration with Analysis

Writers are particularly useful for outputting analysis results from analyzers. In a typical workflow:

1. Analyzers calculate performance metrics
2. `get_analysis()` returns the results as dictionaries
3. Writers format these dictionaries with `writedict()`
4. Results are presented in a readable format or saved to a file

This integration enables systematic recording of backtest results, which is essential for strategy development and comparison.

Sources: [tests/test_analyzer-sqn.py:168-170](), [tests/test_analyzer-timereturn.py:160-166]()

---

# Page: Live Trading

# Live Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/brokers/__init__.py](backtrader/brokers/__init__.py)
- [backtrader/brokers/ibbroker.py](backtrader/brokers/ibbroker.py)
- [backtrader/brokers/oandabroker.py](backtrader/brokers/oandabroker.py)
- [backtrader/brokers/vcbroker.py](backtrader/brokers/vcbroker.py)
- [backtrader/feeds/ibdata.py](backtrader/feeds/ibdata.py)
- [backtrader/feeds/oanda.py](backtrader/feeds/oanda.py)
- [backtrader/feeds/vcdata.py](backtrader/feeds/vcdata.py)
- [backtrader/resamplerfilter.py](backtrader/resamplerfilter.py)
- [backtrader/stores/ibstore.py](backtrader/stores/ibstore.py)
- [backtrader/stores/oandastore.py](backtrader/stores/oandastore.py)
- [backtrader/stores/vcstore.py](backtrader/stores/vcstore.py)
- [samples/ib-cash-bid-ask/ib-cash-bid-ask.py](samples/ib-cash-bid-ask/ib-cash-bid-ask.py)
- [samples/ibtest/ibtest.py](samples/ibtest/ibtest.py)
- [samples/oandatest/oandatest.py](samples/oandatest/oandatest.py)
- [samples/vctest/vctest.py](samples/vctest/vctest.py)

</details>



This page documents the live trading capabilities of backtrader, which enables users to connect to real brokerages and execute trading strategies in real-time. Backtrader supports primarily Interactive Brokers and Oanda as live brokers, with Visual Chart support also available but less commonly used. For historical backtesting, see the core documentation pages.

## Store Pattern and Architecture

Backtrader implements a "store" pattern for live trading which serves as a central connection point between the trading platform and backtrader's components. The store manages the connection to the broker, provides data feeds, and handles order execution.

**Live Trading Architecture**

```mermaid
flowchart TD
    subgraph Backtrader Framework
        Cerebro["Cerebro"]
        Strategy["Strategy"]
        Analyzers["Analyzers"]
        Observers["Observers"]
    end

    subgraph "Store Pattern"
        Store["Store (IBStore/OandaStore)"]
        DataFeed["DataFeed (IBData/OandaData)"]
        Broker["Broker (IBBroker/OandaBroker)"]
    end

    subgraph "External Platform"
        TWS["Trading Platform\n(TWS/Gateway/Oanda API)"]
        Market["Live Market"]
    end
    
    Store <-->|"Connection Management"| TWS
    TWS <-->|"Market Data\nOrder Execution"| Market
    
    Store --> DataFeed
    Store --> Broker
    
    DataFeed --> Cerebro
    Broker --> Cerebro
    
    Cerebro --> Strategy
    Strategy --> Analyzers
    Strategy --> Observers
    
    Strategy -->|"Place Orders"| Broker
    Broker -->|"Order Status\nPosition Updates"| Strategy
    DataFeed -->|"Price Updates"| Strategy
```

Sources: [backtrader/stores/ibstore.py:105-195](backtrader/stores/ibstore.py), [backtrader/stores/oandastore.py:177-201](backtrader/stores/oandastore.py)

**Key Components of Live Trading**

```mermaid
classDiagram
    class Cerebro {
        +run()
        +addstrategy()
        +adddata()
        +setbroker()
    }
    
    class Store {
        +start()
        +stop()
        +getdata()
        +getbroker()
        -connection
    }
    
    class DataFeed {
        +start()
        +stop()
        +islive()
        +haslivedata()
        -queue
    }
    
    class Broker {
        +buy()
        +sell()
        +getposition()
        +getcash()
        +getvalue()
        -order_mapping
    }
    
    class Strategy {
        +next()
        +notify_order()
        +notify_trade()
        +notify_data()
        +notify_store()
    }
    
    Store --> DataFeed : creates
    Store --> Broker : creates
    DataFeed --> Cerebro : provides data
    Broker --> Cerebro : executes orders
    Cerebro --> Strategy : runs
    Strategy --> Broker : places orders
```

Sources: [backtrader/stores/ibstore.py:190-269](backtrader/stores/ibstore.py), [backtrader/feeds/ibdata.py:45-74](backtrader/feeds/ibdata.py), [backtrader/brokers/ibbroker.py:240-254](backtrader/brokers/ibbroker.py)

## Live Trading vs. Backtesting

When running live trading, several key differences exist compared to backtesting:

| Feature | Backtesting | Live Trading |
|---------|-------------|--------------|
| Data Source | Historical data files or APIs | Real-time market data |
| Order Execution | Simulated with broker rules | Real orders sent to broker |
| Timeframe | Can process all data at once (runonce) | Processes one bar at a time as it arrives |
| Strategy Initialization | Complete before processing data | May have partial historical data |
| Error Handling | Minimal, usually data-related | Connection issues, order rejections, etc. |
| Performance | Limited only by computation power | Subject to network latency and API rate limits |

Sources: [backtrader/feeds/ibdata.py:255-258](backtrader/feeds/ibdata.py), [backtrader/feeds/oanda.py:165-168](backtrader/feeds/oanda.py)

## Interactive Brokers Integration

### Setup and Connection

To use Interactive Brokers (IB) with backtrader, you need to have:
- IB TWS (Trader Workstation) or IB Gateway running
- Client ID set up for API connections
- Proper permissions for market data and trading

```mermaid
sequenceDiagram
    participant Strategy
    participant Cerebro
    participant IBStore
    participant IBBroker
    participant IBData
    participant TWS
    
    Strategy->>Cerebro: Create strategy
    Cerebro->>IBStore: Initialize store
    IBStore->>TWS: Connect(host, port, clientId)
    TWS-->>IBStore: Connection status
    
    Cerebro->>IBStore: getdata(dataname)
    IBStore->>IBData: Create data feed
    IBData->>TWS: Request market data
    
    Cerebro->>IBStore: getbroker()
    IBStore->>IBBroker: Create broker
    
    Cerebro->>Strategy: Run strategy
    TWS-->>IBData: Price updates
    IBData-->>Strategy: next() with new data
    
    Strategy->>IBBroker: buy()/sell()
    IBBroker->>TWS: Submit order
    TWS-->>IBBroker: Order status updates
    IBBroker-->>Strategy: notify_order()
```

Sources: [samples/ibtest/ibtest.py:211-233](samples/ibtest/ibtest.py), [backtrader/stores/ibstore.py:300-348](backtrader/stores/ibstore.py)

### Interactive Brokers Configuration

The IBStore class is the central component for IB integration. Key parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| host | 127.0.0.1 | Hostname where TWS/Gateway is running |
| port | 7496 | Port for connection (7497 for demo) |
| clientId | None (random) | Client ID for TWS connection |
| reconnect | 3 | Number of reconnection attempts |
| timeout | 3.0 | Timeout between reconnection attempts |
| timeoffset | True | Use server time for timestamps |
| notifyall | False | Notify all messages or only errors |

Sources: [backtrader/stores/ibstore.py:176-186](backtrader/stores/ibstore.py)

### IBData Feed

The IBData class handles market data from Interactive Brokers. It supports various contract specifications and data types:

```python
# Create a cerebro instance
cerebro = bt.Cerebro()

# Create an IBStore
store = bt.stores.IBStore(host='127.0.0.1', port=7497)

# Create data feeds
data = store.getdata(dataname='AAPL-STK-SMART-USD', timeframe=bt.TimeFrame.Minutes,
                    compression=1, rtbar=False, historical=False)

# Add the data to cerebro
cerebro.adddata(data)

# Optional: if resampling is needed
cerebro.resampledata(data, timeframe=bt.TimeFrame.Minutes, compression=5)
```

Contract specifications follow formats like:
- Stocks: `TICKER` or `TICKER-STK-EXCHANGE-CURRENCY` (e.g., `AAPL-STK-SMART-USD`)
- Futures: `TICKER-YYYYMM-EXCHANGE-CURRENCY` (e.g., `ES-202103-GLOBEX-USD`)
- Forex: `CUR1.CUR2-CASH-IDEALPRO` (e.g., `EUR.USD-CASH-IDEALPRO`)

Sources: [backtrader/feeds/ibdata.py:47-74](backtrader/feeds/ibdata.py), [samples/ibtest/ibtest.py:273-283](samples/ibtest/ibtest.py)

### IBBroker for Order Management

The IBBroker class handles order creation, submission, and tracking. To use it:

```python
# Get the broker from the store
broker = store.getbroker()
cerebro.setbroker(broker)

# Orders can be placed in the strategy
def next(self):
    if not self.position:  # if no position, buy
        self.buy(size=100, exectype=bt.Order.Market)  # market order
    elif self.position:    # if position exists, sell
        self.sell(size=100, exectype=bt.Order.Limit, price=self.data.close[0]*1.05)  # limit order
```

IBBroker supports all standard backtrader order types:
- Market (`bt.Order.Market`)
- Limit (`bt.Order.Limit`)
- Stop (`bt.Order.Stop`)
- StopLimit (`bt.Order.StopLimit`)
- Close (`bt.Order.Close`)
- StopTrail (`bt.Order.StopTrail`)

Sources: [backtrader/brokers/ibbroker.py:240-304](backtrader/brokers/ibbroker.py), [backtrader/brokers/ibbroker.py:366-391](backtrader/brokers/ibbroker.py)

## Oanda Integration

### Setup and Connection

To use Oanda with backtrader, you need:
- Oanda account (practice or live)
- API token
- Account ID

```mermaid
sequenceDiagram
    participant Strategy
    participant Cerebro
    participant OandaStore
    participant OandaBroker
    participant OandaData
    participant OandaAPI
    
    Strategy->>Cerebro: Create strategy
    Cerebro->>OandaStore: Initialize store
    OandaStore->>OandaAPI: Connect(token, account)
    OandaAPI-->>OandaStore: Account information
    
    Cerebro->>OandaStore: getdata(dataname)
    OandaStore->>OandaData: Create data feed
    OandaData->>OandaAPI: streaming_prices request
    
    Cerebro->>OandaStore: getbroker()
    OandaStore->>OandaBroker: Create broker
    OandaBroker->>OandaAPI: Account positions request
    
    Cerebro->>Strategy: Run strategy
    OandaAPI-->>OandaData: Price updates
    OandaData-->>Strategy: next() with new data
    
    Strategy->>OandaBroker: buy()/sell()
    OandaBroker->>OandaAPI: Create order
    OandaAPI-->>OandaBroker: Order status updates
    OandaBroker-->>Strategy: notify_order()
```

Sources: [backtrader/stores/oandastore.py:177-201](backtrader/stores/oandastore.py), [samples/oandatest/oandatest.py:196-212](samples/oandatest/oandatest.py)

### Oanda Configuration

The OandaStore class manages the connection to Oanda:

| Parameter | Default | Description |
|-----------|---------|-------------|
| token | '' | Oanda API access token |
| account | '' | Oanda account ID |
| practice | False | Use practice environment instead of live |
| account_tmout | 10.0 | Account balance refresh timeout (seconds) |

Sources: [backtrader/stores/oandastore.py:195-200](backtrader/stores/oandastore.py)

### OandaData Feed

OandaData handles market data streaming from Oanda:

```python
# Create a cerebro instance
cerebro = bt.Cerebro()

# Create an OandaStore
store = bt.stores.OandaStore(token='YOUR_API_TOKEN', account='YOUR_ACCOUNT_ID', practice=True)

# Create data feeds (instrument names like "EUR_USD", "SPX500_USD", etc.)
data = store.getdata(dataname='EUR_USD', timeframe=bt.TimeFrame.Minutes,
                   compression=1, bidask=True, useask=False, historical=False)

# Add the data to cerebro
cerebro.adddata(data)
```

OandaData supports these specific timeframes:

| TimeFrame | Compression | Oanda Equivalent |
|-----------|-------------|------------------|
| Seconds | 5, 10, 15, 30 | S5, S10, S15, S30 |
| Minutes | 1, 2, 3, 4, 5, 10, 15, 30 | M1, M2, M3, M4, M5, M10, M15, M30 |
| Minutes | 60, 120, 180, 240, 360, 480 | H1, H2, H3, H4, H6, H8 |
| Days | 1 | D |
| Weeks | 1 | W |
| Months | 1 | M |

Sources: [backtrader/feeds/oanda.py:44-139](backtrader/feeds/oanda.py), [backtrader/stores/oandastore.py:273-295](backtrader/stores/oandastore.py)

### OandaBroker for Order Management

OandaBroker handles order creation and submission to Oanda:

```python
# Get the broker from the store
broker = store.getbroker()
cerebro.setbroker(broker)

# OandaBroker supports bracket orders
def next(self):
    if not self.position:
        price = self.data.close[0]
        # Create a bracket order with stop loss and take profit
        self.buy_bracket(
            size=10,
            exectype=bt.Order.Market,
            price=price,
            stopprice=price - 0.01,
            limitprice=price + 0.01
        )
```

Sources: [backtrader/brokers/oandabroker.py:60-77](backtrader/brokers/oandabroker.py), [samples/oandatest/oandatest.py:149-156](samples/oandatest/oandatest.py)

## Live Data Handling

### Resampling and Replaying

When working with live data, backtrader provides tools to resample or replay data to different timeframes:

```mermaid
flowchart TD
    subgraph "Live Data Processing"
        RT["Real-time Tick/Bar"]
        LB["Live Bar Management"]
        Buffer["Internal Buffer"]
        Resampler["Resampler/Replayer"]
        Strategy["Strategy Processing"]
    
        RT -->|"Raw data"| LB
        LB -->|"Store in buffer"| Buffer
        Buffer -->|"Process according to timeframe"| Resampler
        Resampler -->|"Complete OHLCV bars"| Strategy
    end
```

Sources: [backtrader/resamplerfilter.py:96-183](backtrader/resamplerfilter.py), [backtrader/resamplerfilter.py:435-476](backtrader/resamplerfilter.py)

Key differences in live resampling compared to historical resampling:
- Bars are built incrementally as ticks/data arrive
- Special handling for out-of-sequence data
- Time alignment with market hours
- Need to handle missing data points

Sources: [backtrader/resamplerfilter.py:33-46](backtrader/resamplerfilter.py)

### Time Synchronization

Live trading involves careful time management:

| Issue | Solution in Backtrader |
|-------|------------------------|
| Server/Local time difference | `timeoffset` parameter corrects differences |
| Bar timestamp alignment | `bar2edge` and `rightedge` parameters |
| Late data handling | `takelate` parameter controls acceptance of late data |
| Session end detection | Special handling for market close times |

Sources: [backtrader/stores/ibstore.py:559-571](backtrader/stores/ibstore.py), [backtrader/resamplerfilter.py:440-472](backtrader/resamplerfilter.py)

## Strategy Notifications in Live Trading

Live trading adds additional notification methods to strategies:

```python
class MyStrategy(bt.Strategy):
    def notify_data(self, data, status, *args, **kwargs):
        """Called when data connection status changes"""
        print('Data status:', data._getstatusname(status))
        if status == data.LIVE:
            print('Live trading started')
            
    def notify_store(self, msg, *args, **kwargs):
        """Called for store notifications"""
        print('Store notification:', msg)
        
    def notify_order(self, order):
        """Called on order status changes"""
        if order.status in [order.Completed, order.Cancelled, order.Rejected]:
            print('Order Status:', order.getstatusname())
            
    def notify_trade(self, trade):
        """Called on trade status changes"""
        if trade.isclosed:
            print('Trade closed, PnL:', trade.pnl)
```

Sources: [samples/ibtest/ibtest.py:66-72](samples/ibtest/ibtest.py), [samples/ibtest/ibtest.py:75-77](samples/ibtest/ibtest.py), [samples/oandatest/oandatest.py:65-69](samples/oandatest/oandatest.py)

## Volume Filling and Slippage in Live Trading

In live trading, backtrader's simulated slippage is replaced by real market execution:

### Market Impact Considerations

When transitioning from backtesting to live trading:
- Volume-based order fills don't need simulation, they happen naturally
- Slippage isn't simulated; it's experienced in actual order execution
- Positions are tracked based on actual confirmed fills, not estimates

Sources: [backtrader/brokers/ibbroker.py:257-280](backtrader/brokers/ibbroker.py), [backtrader/brokers/oandabroker.py:258-279](backtrader/brokers/oandabroker.py)

### Real-world Order Types and Executions

Live trading with backtrader supports advanced order specifications:

| Feature | Description |
|---------|-------------|
| Order Types | Market, Limit, Stop, StopLimit, StopTrail, etc. |
| Time in Force | Day, GTC, GTD, IOC |
| OCO Orders | One-Cancels-Other order groups |
| Bracket Orders | Entry + Stop Loss + Take Profit |
| Order Validity | Time-based expiration |

Sources: [backtrader/brokers/ibbroker.py:109-119](backtrader/brokers/ibbroker.py), [samples/ibtest/ibtest.py:143-159](samples/ibtest/ibtest.py)

## Transition from Backtesting to Live Trading

### Best Practices

1. **Historical Warm-up**: Most live data feeds support an initial historical data download:
   ```python
   data = store.getdata(dataname='AAPL', historical=True, fromdate=datetime.datetime.now() - datetime.timedelta(days=5))
   ```

2. **Reconnection Handling**: Set appropriate reconnection parameters
   ```python
   store = bt.stores.IBStore(reconnect=3, timeout=5.0)
   ```

3. **Synchronization**: Use the timeoffset feature to align local and server time
   ```python
   store = bt.stores.IBStore(timeoffset=True, timerefresh=60.0)
   ```

4. **Error Handling**: Implement comprehensive notification handlers

Sources: [backtrader/feeds/ibdata.py:642-646](backtrader/feeds/ibdata.py), [backtrader/feeds/oanda.py:218-236](backtrader/feeds/oanda.py)

## Conclusion

Live trading with backtrader provides a seamless transition from backtesting to real-market execution. The store pattern unifies the interface between different brokers while exposing their specific capabilities. By handling the complex interactions with trading platforms, backtrader lets traders focus on strategy development rather than broker API integration details.

For more specific information about:
- Interactive Brokers integration, see [Interactive Brokers Integration](#7.1)
- Oanda integration, see [Oanda Integration](#7.2)
- Volume filling and slippage, see [Volume Filling and Slippage](#7.3)

---

# Page: Interactive Brokers Integration

# Interactive Brokers Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/brokers/ibbroker.py](backtrader/brokers/ibbroker.py)
- [backtrader/feeds/ibdata.py](backtrader/feeds/ibdata.py)
- [backtrader/resamplerfilter.py](backtrader/resamplerfilter.py)
- [backtrader/stores/ibstore.py](backtrader/stores/ibstore.py)
- [samples/ib-cash-bid-ask/ib-cash-bid-ask.py](samples/ib-cash-bid-ask/ib-cash-bid-ask.py)
- [samples/ibtest/ibtest.py](samples/ibtest/ibtest.py)

</details>



## Purpose and Scope

This document explains how Backtrader integrates with Interactive Brokers (IB) to enable live trading and real-time data streaming. It covers the core components of the integration, data feed configuration, order execution, and account management. For general information on live trading concepts, see [Live Trading](#7).

The IB integration allows Backtrader users to:
- Stream real-time market data from IB
- Execute trades through IB accounts
- Track positions and account information
- Access historical data from IB servers

Sources: [backtrader/stores/ibstore.py:105-193](), [backtrader/feeds/ibdata.py:45-49]()

## Architecture Overview

The IB integration consists of three primary components:

1. **IBStore** - Central connection manager that communicates with IB TWS/Gateway
2. **IBData** - Data feed implementation for streaming market data from IB
3. **IBBroker** - Broker implementation for executing trades through IB

### Component Architecture

```mermaid
classDiagram
    Cerebro --> IBStore: "uses"
    IBStore --> IBData: "creates/manages"
    IBStore --> IBBroker: "creates/manages"
    IBStore --> "IB Connection": "connects to TWS/Gateway"
    IBData --> DataFeed: "implements"
    IBBroker --> BrokerBase: "implements"
    Strategy --> IBData: "consumes data from"
    Strategy --> IBBroker: "places orders through"
    
    class IBStore {
        +start()
        +stop()
        +connected()
        +reconnect()
        +reqHistoricalData()
        +reqRealTimeBars()
        +reqMktData()
        +getContractDetails()
    }
    
    class IBData {
        +start()
        +stop()
        +islive()
        +reqdata()
        +canceldata()
    }
    
    class IBBroker {
        +buy()
        +sell()
        +getcash()
        +getvalue()
        +getposition()
        +cancel()
    }
```

Sources: [backtrader/stores/ibstore.py:105-299](), [backtrader/feeds/ibdata.py:45-93](), [backtrader/brokers/ibbroker.py:240-294]()

### Data and Order Flow

```mermaid
flowchart TD
    subgraph "Backtrader Framework"
        Cerebro["Cerebro"]
        Strategy["Strategy"]
        IBDF["IBData Feed"]
        IBB["IBBroker"]
    end
    
    subgraph "IBStore"
        ConnMgr["Connection Manager"]
        DataReq["Data Requests"]
        OrdMgmt["Order Management"]
        AcctInfo["Account Information"]
    end
    
    subgraph "Interactive Brokers"
        TWS["TWS/Gateway"]
        IBServers["IB Servers"]
    end
    
    Cerebro --> Strategy
    Strategy --> IBDF: "consumes data"
    Strategy --> IBB: "places orders"
    
    IBDF --> DataReq: "requests data"
    IBB --> OrdMgmt: "submits orders"
    IBB --> AcctInfo: "gets account updates"
    
    DataReq --> ConnMgr
    OrdMgmt --> ConnMgr
    AcctInfo --> ConnMgr
    
    ConnMgr <--> TWS: "bidirectional communication"
    TWS <--> IBServers: "bidirectional communication"
```

Sources: [backtrader/stores/ibstore.py:105-125](), [backtrader/feeds/ibdata.py:45-65](), [backtrader/brokers/ibbroker.py:240-266]()

## IBStore

The `IBStore` is the central component of the IB integration, handling the communication with IB TWS/Gateway. It's implemented as a singleton to ensure only one connection is maintained.

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| host | '127.0.0.1' | TWS/Gateway host address |
| port | 7496 | TWS/Gateway port (7497 for demo) |
| clientId | None | Client ID (random if None) |
| notifyall | False | Notify all messages to strategy |
| _debug | False | Print all messages received from TWS |
| reconnect | 3 | Reconnection attempts (-1 for unlimited) |
| timeout | 3.0 | Timeout between reconnection attempts |
| timeoffset | True | Use server time offset for timestamps |
| timerefresh | 60.0 | How often to refresh time offset |
| indcash | True | Treat IND codes as CASH elements for price retrieval |

Sources: [backtrader/stores/ibstore.py:176-187]()

### Connection Management

The IBStore handles:
- Connection establishment with IB TWS/Gateway
- Reconnection attempts if the connection is lost
- Message dispatching to the appropriate handlers
- Maintaining a mapping of ticker IDs to data queues
- Time synchronization with the IB server

```mermaid
stateDiagram-v2
    [*] --> Disconnected: "Initialize"
    Disconnected --> Connecting: "start()"
    Connecting --> Connected: "Connection successful"
    Connecting --> Disconnected: "Connection failed"
    Connected --> Disconnected: "Connection lost/stop()"
    Connected --> Reconnecting: "Connection issues"
    Reconnecting --> Connected: "Reconnect successful"
    Reconnecting --> Disconnected: "Max retries exceeded"
    Disconnected --> [*]: "stop()"
```

Sources: [backtrader/stores/ibstore.py:333-398]()

### Historical Data Support

IBStore provides methods to request historical data with flexible date ranges and timeframes:

```python
reqHistoricalDataEx(contract, enddate, begindate, timeframe, compression, 
                   what=None, useRTH=False, tz='', sessionend=None)
```

The store automatically maps backtrader timeframes to IB durations and bar sizes, and can split requests across multiple calls if the date range exceeds IB's limits.

Sources: [backtrader/stores/ibstore.py:664-758]()

## Data Feeds (IBData)

The `IBData` class implements a backtrader data feed that streams market data from Interactive Brokers.

### Contract Specification

IBData supports various contract specification formats:

| Format | Example | Description |
|--------|---------|-------------|
| TICKER | AAPL | Stock with SMART exchange |
| TICKER-STK | AAPL-STK | Stock with SMART exchange |
| TICKER-STK-EXCHANGE | AAPL-STK-NASDAQ | Stock with specific exchange |
| TICKER-STK-EXCHANGE-CURRENCY | AAPL-STK-NASDAQ-USD | Stock with currency |
| TICKER-CFD | AAPL-CFD | CFD with SMART exchange |
| TICKER-IND-EXCHANGE | SPX-IND-CBOE | Index |
| TICKER-YYYYMM-EXCHANGE | ES-202106-GLOBEX | Future |
| CUR1.CUR2-CASH-IDEALPRO | EUR.USD-CASH-IDEALPRO | Forex |

The feed automatically parses the contract specification from the `dataname` parameter.

Sources: [backtrader/feeds/ibdata.py:47-77](), [backtrader/feeds/ibdata.py:271-340]()

### Data Feed Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| sectype | 'STK' | Default security type |
| exchange | 'SMART' | Default exchange |
| currency | '' | Default currency |
| historical | False | Only fetch historical data |
| what | None | Data type (e.g., 'TRADES', 'BID', 'ASK') |
| rtbar | False | Use 5-second real-time bars |
| qcheck | 0.5 | Timeout for queue checking |
| backfill_start | True | Backfill data at start |
| backfill | True | Backfill after reconnection |
| backfill_from | None | Additional source for backfilling |
| latethrough | False | Allow late samples through |
| tradename | None | Different asset for order targeting |

Sources: [backtrader/feeds/ibdata.py:195-209]()

### Data Feed States

The IBData feed manages several internal states to handle the transition between historical and live data:

```mermaid
stateDiagram-v2
    [*] --> START: "start()"
    START --> FROM: "If backfill_from exists"
    START --> HIST: "If historical or backfill needed"
    START --> LIVE: "Default for live trading"
    
    FROM --> START: "backfill_from depleted"
    HIST --> LIVE: "Historical data complete"
    HIST --> OVER: "Historical only or error"
    LIVE --> HIST: "Connection broken, backfilling"
    LIVE --> OVER: "Feed stopped"
    OVER --> [*]
```

Sources: [backtrader/feeds/ibdata.py:216-217](), [backtrader/feeds/ibdata.py:438-611]()

## Trading (IBBroker)

The `IBBroker` class provides the interface for executing trades through Interactive Brokers.

### Order Mapping

IBBroker maps backtrader order types to IB order types:

| Backtrader Order Type | Interactive Brokers Order Type |
|-----------------------|--------------------------------|
| Market | MKT |
| Limit | LMT |
| Close | MOC |
| Stop | STP |
| StopLimit | STPLMT |
| StopTrail | TRAIL |
| StopTrailLimit | TRAIL LIMIT |

Sources: [backtrader/brokers/ibbroker.py:110-119]()

### Order Handling Process

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant B as "IBBroker"
    participant St as "IBStore"
    participant IB as "Interactive Brokers"
    
    S->>B: "buy()/sell()"
    B->>B: "create IBOrder"
    B->>B: "submit(order)"
    B->>St: "placeOrder()"
    St->>IB: "Send order to TWS"
    IB-->>St: "Order status updates"
    St-->>B: "push_orderstatus()"
    B-->>S: "notify(order)"
    
    IB-->>St: "Execution details"
    St-->>B: "push_execution()"
    
    IB-->>St: "Commission report"
    St-->>B: "push_commissionreport()"
    B->>B: "Update position"
    B->>B: "Complete order"
    B-->>S: "notify(order/trade)"
```

Sources: [backtrader/brokers/ibbroker.py:327-398](), [backtrader/brokers/ibbroker.py:404-529]()

### Order Types and Features

IBBroker supports advanced order types including:
- Market, Limit, Stop, StopLimit orders
- Trailing stop orders
- One-Cancels-All (OCA) groups
- Bracket orders (entry with stop loss and profit target)
- Good-Till-Cancelled (GTC) and Good-Till-Date (GTD) time-in-force

Sources: [backtrader/brokers/ibbroker.py:353-391](), [backtrader/brokers/ibbroker.py:121-206]()

## Common Usage Patterns

### Basic Connection Setup

```python
# Create a store
store = bt.stores.IBStore(
    host='127.0.0.1',
    port=7496,      # 7497 for demo account
    clientId=123    # Unique client ID
)

# Create a data feed
data = store.getdata(
    dataname='AAPL-STK-SMART-USD',
    timeframe=bt.TimeFrame.Minutes,
    compression=1
)

# Create a broker
broker = store.getbroker()

# Add to cerebro
cerebro = bt.Cerebro()
cerebro.adddata(data)
cerebro.setbroker(broker)
cerebro.run()
```

Sources: [samples/ibtest/ibtest.py:215-233]()

### Historical and Live Data

For historical data:
```python
data = store.getdata(
    dataname='AAPL',
    timeframe=bt.TimeFrame.Days,
    fromdate=datetime(2020, 1, 1),
    historical=True
)
```

For live data with backfilling:
```python
data = store.getdata(
    dataname='AAPL',
    timeframe=bt.TimeFrame.Minutes,
    compression=5,
    backfill_start=True  # Fetch historical data before streaming live
)
```

Sources: [samples/ibtest/ibtest.py:257-268](), [backtrader/feeds/ibdata.py:342-371]()

### Trading Examples

Basic order placement:
```python
# Market order
order = self.buy(size=100)

# Limit order
order = self.buy(size=100, exectype=bt.Order.Limit, price=150.0)

# Stop order
order = self.sell(size=100, exectype=bt.Order.Stop, price=140.0)
```

Bracket orders (entry with stop loss and profit target):
```python
# Entry order
order = self.buy(size=100, exectype=bt.Order.Limit, price=150.0, transmit=False)

# Stop loss
self.sell(size=100, exectype=bt.Order.Stop, price=145.0, 
          parent=order, transmit=False)

# Take profit
self.sell(size=100, exectype=bt.Order.Limit, price=160.0, 
          parent=order, transmit=True)
```

Sources: [samples/ibtest/ibtest.py:136-159](), [backtrader/brokers/ibbroker.py:369-391]()

## Advanced Features

### Cash Forex Market Data

For Forex pairs, you can access both BID and ASK prices:

```python
# BID data (default)
data_bid = store.getdata(
    dataname='EUR.USD-CASH-IDEALPRO',
    timeframe=bt.TimeFrame.Ticks
)

# ASK data
data_ask = store.getdata(
    dataname='EUR.USD-CASH-IDEALPRO',
    timeframe=bt.TimeFrame.Ticks,
    what='ASK'  # Request ASK prices instead of BID
)
```

Sources: [samples/ib-cash-bid-ask/ib-cash-bid-ask.py:89-104](), [backtrader/feeds/ibdata.py:742-775]()

### Resampling and Replaying

Backtrader's resampling and replaying features work with IB data:

```python
# Get tick data from IB
data = store.getdata(
    dataname='AAPL',
    timeframe=bt.TimeFrame.Ticks
)

# Resample to 5-minute bars
cerebro.resampledata(
    data,
    timeframe=bt.TimeFrame.Minutes,
    compression=5
)

# Or replay tick by tick
cerebro.replaydata(
    data,
    timeframe=bt.TimeFrame.Minutes,
    compression=5
)
```

Sources: [samples/ibtest/ibtest.py:292-307](), [backtrader/resamplerfilter.py:435-561]()

### Error Handling

The IB integration includes robust error handling for common scenarios:

| Error Code | Description | Handling |
|------------|-------------|----------|
| 200, 203, 162 | Security not found/details | Cancel data request |
| 354, 420 | No subscription available | Notify data feed |
| 502, 504 | Connection issues | Attempt reconnection |
| 1100, 1101, 1102 | Connection lost/restored | Notify data feeds |

The IBStore automatically attempts to reconnect based on the `reconnect` parameter, and data feeds handle backfilling after reconnection when configured.

Sources: [backtrader/stores/ibstore.py:440-535]()

### Time Synchronization

IBStore can synchronize time with the IB server to ensure accurate timestamps, especially important for Forex and after-hours trading:

```python
store = bt.stores.IBStore(
    timeoffset=True,     # Use server time offset (default)
    timerefresh=60.0     # Refresh offset every 60 seconds
)
```

The store will periodically request the current time from IB and calculate the offset between server time and local time. This offset is applied to all data timestamps.

Sources: [backtrader/stores/ibstore.py:556-571]()

## Conclusion

The Interactive Brokers integration provides a complete solution for live trading and data streaming with the Backtrader framework. It handles the complexities of connecting to IB, managing different contract types, streaming market data, and executing orders with various order types and conditions.

By following the patterns in this document, you can implement strategies that seamlessly work with both historical and live data, enabling a smooth transition from backtesting to live trading.

---

# Page: Oanda Integration

# Oanda Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/brokers/__init__.py](backtrader/brokers/__init__.py)
- [backtrader/brokers/oandabroker.py](backtrader/brokers/oandabroker.py)
- [backtrader/brokers/vcbroker.py](backtrader/brokers/vcbroker.py)
- [backtrader/feeds/oanda.py](backtrader/feeds/oanda.py)
- [backtrader/feeds/vcdata.py](backtrader/feeds/vcdata.py)
- [backtrader/stores/oandastore.py](backtrader/stores/oandastore.py)
- [backtrader/stores/vcstore.py](backtrader/stores/vcstore.py)
- [samples/oandatest/oandatest.py](samples/oandatest/oandatest.py)
- [samples/vctest/vctest.py](samples/vctest/vctest.py)

</details>



This page documents the integration of Backtrader with Oanda, a forex and CFD brokerage platform. The integration enables traders to collect market data from Oanda and execute live trades using the Backtrader framework. For information about Interactive Brokers integration, see [Interactive Brokers Integration](#7.1).

## Overview

Backtrader's Oanda integration consists of three main components that work together to provide a complete trading solution:

```mermaid
flowchart TD
    subgraph "Oanda Integration Components"
        OS["OandaStore
        (Connection Manager)"]
        OD["OandaData
        (Market Data Feed)"]
        OB["OandaBroker
        (Order Execution)"]
    end
    
    OS <--> OD
    OS <--> OB
    
    subgraph "Oanda API"
        REST["REST API"]
        Stream["Streaming API"]
    end
    
    OS <--> REST
    OS <--> Stream
    
    subgraph "Backtrader Core"
        Cerebro["Cerebro"]
        Strategy["Strategy"]
    end
    
    Cerebro --> Strategy
    Cerebro --> OD
    Cerebro --> OB
```

Sources: [backtrader/stores/oandastore.py](), [backtrader/feeds/oanda.py](), [backtrader/brokers/oandabroker.py]()

The three primary components are:

1. **OandaStore**: The central connection point that manages communication with Oanda's API
2. **OandaData**: Data feed that retrieves market data from Oanda
3. **OandaBroker**: Broker implementation that executes trades through Oanda

## OandaStore

The OandaStore is the foundation of the Oanda integration. It manages the connection to Oanda's API and coordinates data flow between OandaData and OandaBroker components.

```mermaid
classDiagram
    class OandaStore {
        +token
        +account
        +practice
        +account_tmout
        +start()
        +stop()
        +streaming_events()
        +streaming_prices()
        +candles()
        +order_create()
        +order_cancel()
    }
    
    class API {
        +request()
    }
    
    class Streamer {
        +run()
        +on_success()
        +on_error()
    }
    
    OandaStore --> API: uses
    OandaStore --> Streamer: uses
```

Sources: [backtrader/stores/oandastore.py:177-660]()

### Key Features

- **Singleton Pattern**: Implemented as a singleton to ensure a single connection point to Oanda
- **Extended Error Handling**: Adds custom error classes for better exception management
- **Connection Management**: Handles connection, disconnection, and reconnection
- **Stream Management**: Manages price and event streams
- **Threading**: Uses multiple threads to handle different aspects of the Oanda interaction

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `token` | `''` | Oanda API access token |
| `account` | `''` | Oanda account ID |
| `practice` | `False` | When `True`, connects to Oanda's practice environment |
| `account_tmout` | `10.0` | Timeout in seconds for account balance refresh |

Sources: [backtrader/stores/oandastore.py:195-200]()

### Error Handling

The store extends the basic `oandapy.OandaError` class with several specialized error types:

| Error Class | Purpose |
|-------------|---------|
| `OandaRequestError` | HTTP request errors |
| `OandaStreamError` | Streaming connection failures |
| `OandaTimeFrameError` | Unsupported timeframe requests |
| `OandaNetworkError` | Network connectivity issues |

Sources: [backtrader/stores/oandastore.py:41-62]()

## OandaData

OandaData provides a data feed implementation to access market data from Oanda. It supports both historical backfilling and live streaming data.

```mermaid
classDiagram
    class OandaData {
        +qcheck
        +historical
        +backfill_start
        +backfill
        +backfill_from
        +bidask
        +useask
        +includeFirst
        +reconnect
        +reconnections
        +reconntimeout
        +start()
        +stop()
        +_load()
        +_load_tick()
        +_load_history()
    }
    
    class DataBase {
        +lines
        +setenvironment()
    }
    
    class MetaOandaData {
        +__init__()
    }
    
    DataBase <|-- OandaData
    MetaOandaData --> OandaData: metaclass
    OandaData --> OandaStore: uses
```

Sources: [backtrader/feeds/oanda.py:44-449]()

### Supported Timeframes

OandaData supports the following timeframe and compression combinations:

| Timeframe | Compression | Oanda Granularity |
|-----------|-------------|-------------------|
| Seconds | 5 | S5 |
| Seconds | 10 | S10 |
| Seconds | 15 | S15 |
| Seconds | 30 | S30 |
| Minutes | 1 | M1 |
| Minutes | 2 | M3 |
| Minutes | 3 | M3 |
| Minutes | 4 | M4 |
| Minutes | 5 | M5 |
| Minutes | 10 | M10 |
| Minutes | 15 | M15 |
| Minutes | 30 | M30 |
| Minutes | 60 | H1 |
| Minutes | 120 | H2 |
| Minutes | 180 | H3 |
| Minutes | 240 | H4 |
| Minutes | 360 | H6 |
| Minutes | 480 | H8 |
| Days | 1 | D |
| Weeks | 1 | W |
| Months | 1 | M |

Sources: [backtrader/feeds/oanda.py:273-295](), [backtrader/stores/oandastore.py:273-295]()

### Data Feed Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `qcheck` | `0.5` | Timeout in seconds for periodic checks |
| `historical` | `False` | When `True`, fetch only historical data |
| `backfill_start` | `True` | Perform backfilling at the start |
| `backfill` | `True` | Perform backfilling after reconnection |
| `backfill_from` | `None` | Additional data source for initial backfilling |
| `bidask` | `True` | When `True`, fetch bid/ask prices instead of midpoint |
| `useask` | `False` | When `True`, use ask prices instead of bid prices |
| `includeFirst` | `True` | Include first bar in historical data |
| `reconnect` | `True` | Attempt reconnection if connection is lost |
| `reconnections` | `-1` | Number of reconnection attempts (-1 = unlimited) |
| `reconntimeout` | `5.0` | Time between reconnection attempts in seconds |

Sources: [backtrader/feeds/oanda.py:140-152]()

### State Machine

The OandaData class implements a finite state machine to manage different data states:

```mermaid
stateDiagram-v2
    [*] --> ST_FROM: backfill_from provided
    [*] --> ST_START: normal start
    ST_FROM --> ST_START: backfill_from exhausted
    ST_START --> ST_LIVE: streaming
    ST_START --> ST_HISTORBACK: historical
    ST_LIVE --> ST_HISTORBACK: reconnection/backfill
    ST_HISTORBACK --> ST_LIVE: historical data complete
    ST_HISTORBACK --> ST_OVER: historical only
    ST_LIVE --> ST_OVER: disconnected
    ST_OVER --> [*]
```

Sources: [backtrader/feeds/oanda.py:157](), [backtrader/feeds/oanda.py:260-396]()

## OandaBroker

OandaBroker implements Backtrader's broker interface to execute trades through Oanda's API.

```mermaid
classDiagram
    class OandaBroker {
        +use_positions
        +commission
        +start()
        +stop()
        +getcash()
        +getvalue()
        +getposition()
        +buy()
        +sell()
        +cancel()
        +_fill()
        +_submit()
        +_accept()
        +_reject()
        +_cancel()
        +_expire()
    }
    
    class BrokerBase {
        +next()
        +notify()
    }
    
    class MetaOandaBroker {
        +__init__()
    }
    
    class OandaCommInfo {
        +getvaluesize()
        +getoperationcost()
    }
    
    BrokerBase <|-- OandaBroker
    MetaOandaBroker --> OandaBroker: metaclass
    OandaBroker --> OandaCommInfo: uses
    OandaBroker --> OandaStore: uses
```

Sources: [backtrader/brokers/oandabroker.py:60-357]()

### Broker Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_positions` | `True` | When `True`, use existing Oanda positions on startup |
| `commission` | `OandaCommInfo` | Commission scheme for trades |

Sources: [backtrader/brokers/oandabroker.py:74-77]()

### Order Execution Flow

```mermaid
sequenceDiagram
    participant Strategy
    participant OandaBroker
    participant OandaStore
    participant OandaAPI as "Oanda API"
    
    Strategy->>OandaBroker: buy/sell
    OandaBroker->>OandaStore: order_create
    OandaStore->>OandaAPI: create_order
    OandaAPI-->>OandaStore: order response
    OandaStore-->>OandaBroker: order id
    
    Note over OandaStore: Process transaction events
    
    OandaAPI->>OandaStore: transaction event
    OandaStore->>OandaBroker: notification
    OandaBroker->>Strategy: notify_order
```

Sources: [backtrader/brokers/oandabroker.py:465-497](), [backtrader/stores/oandastore.py:502-547](), [backtrader/stores/oandastore.py:571-626]()

### Order Types

OandaBroker supports the following order types mapped to Oanda execution types:

| Backtrader Order Type | Oanda Order Type |
|-----------------------|------------------|
| `Order.Market` | `market` |
| `Order.Limit` | `limit` |
| `Order.Stop` | `stop` |
| `Order.StopLimit` | `stop` |

Sources: [backtrader/stores/oandastore.py:415-420]()

## Configuration and Usage

### Basic Setup

To use the Oanda integration, you need to:

1. Create an Oanda account and obtain an API token
2. Configure the OandaStore with your account details
3. Create data feeds and broker instances

Here's a basic setup example:

```python
import backtrader as bt

# Create a Cerebro instance
cerebro = bt.Cerebro()

# Create an Oanda store
store = bt.stores.OandaStore(
    token='YOUR_OANDA_API_TOKEN',
    account='YOUR_OANDA_ACCOUNT_ID',
    practice=True  # Use practice account
)

# Create data feed
data = store.getdata(
    dataname='EUR_USD',  # Instrument code
    timeframe=bt.TimeFrame.Minutes,
    compression=5,       # 5-minute bars
    bidask=False,        # Use midpoint data
    historical=False     # Get live data
)

# Add the data feed to Cerebro
cerebro.adddata(data)

# Set up the broker
broker = store.getbroker()
cerebro.setbroker(broker)

# Add your strategy
cerebro.addstrategy(MyStrategy)

# Run the strategy
cerebro.run()
```

Sources: [samples/oandatest/oandatest.py:191-319]()

### Sample Command Line Tool

The Backtrader repository includes a sample command line tool (`oandatest.py`) that demonstrates the Oanda integration capabilities:

```
python oandatest.py --token YOUR_TOKEN --account YOUR_ACCOUNT 
    --data0 EUR_USD --timeframe Minutes --compression 5
```

Key command line arguments:

| Argument | Description |
|----------|-------------|
| `--token` | Oanda API token |
| `--account` | Oanda account ID |
| `--data0` | Instrument to trade (e.g., EUR_USD) |
| `--timeframe` | Timeframe (Ticks, Seconds, Minutes, etc.) |
| `--compression` | Compression factor for the timeframe |
| `--live` | Connect to live server instead of practice |
| `--historical` | Download only historical data |
| `--fromdate` | Start date for historical data |
| `--trade` | Enable sample trading operations |

Sources: [samples/oandatest/oandatest.py:321-494]()

## Advanced Features

### Bracket Orders

OandaBroker supports bracket orders, which allow you to create a main entry order with automatically attached stop loss and take profit orders:

```mermaid
flowchart TD
    MainOrder["Main Order (Entry)"] --> |"If filled"| SL["Stop Loss Order"]
    MainOrder --> |"If filled"| TP["Take Profit Order"]
    SL --> |"If filled"| Cancel["Cancel TP"]
    TP --> |"If filled"| Cancel2["Cancel SL"]
```

Sources: [backtrader/brokers/oandabroker.py:196-229](), [samples/oandatest/oandatest.py:148-156]()

### Reconnection Handling

The Oanda integration includes robust reconnection handling to maintain connectivity during temporary network issues:

1. Detects disconnections through streaming API events
2. Implements configurable reconnection attempts
3. Backfills data missed during disconnection periods

Sources: [backtrader/feeds/oanda.py:270-302]()

### Bid/Ask Data Support

OandaData supports both bidask and midpoint price data:

| Mode | Description |
|------|-------------|
| Midpoint | Average of bid and ask prices |
| Bid | Bid prices only |
| Ask | Ask prices only |

This feature is controlled by the `bidask` and `useask` parameters.

Sources: [backtrader/feeds/oanda.py:432-447]()

## Limitations and Considerations

1. **API Rate Limits**: Be aware of Oanda's API rate limits when using high-frequency data or multiple instruments
2. **Timeframe Restrictions**: Not all timeframe/compression combinations are supported
3. **Order Types**: Some advanced order types may not be supported
4. **Event Processing**: The system is event-driven and relies on timely event processing

Sources: [backtrader/stores/oandastore.py:40-62](), [backtrader/feeds/oanda.py:112-137]()

---

# Page: Volume Filling and Slippage

# Volume Filling and Slippage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/brokers/bbroker.py](backtrader/brokers/bbroker.py)
- [backtrader/fillers.py](backtrader/fillers.py)
- [samples/volumefilling/volumefilling.py](samples/volumefilling/volumefilling.py)

</details>



This document explains Backtrader's mechanisms for modeling volume-based order execution and price slippage. These features are critical for creating realistic trading simulations by accounting for real-world market friction and liquidity constraints.

For basic order types and execution, see [Orders and Trades](#2.4).

## Introduction to Market Execution Realism

In real markets, orders don't always execute at the exact price or size requested. Two primary phenomena affect execution:

1. **Volume Constraints**: Large orders may not be filled in a single transaction if there isn't enough volume available at the desired price level
2. **Price Slippage**: Executed prices often differ from requested prices due to market movement, especially for large orders

Backtrader provides configurable mechanisms to simulate both these effects in backtesting.

Sources: [backtrader/brokers/bbroker.py:98-127](), [backtrader/brokers/bbroker.py:229-235]()

## Volume Filling

Volume filling simulates partial order execution based on available market volume. Instead of assuming unlimited liquidity, Backtrader can limit order execution to realistic volume levels.

### Volume Filling Architecture

```mermaid
flowchart TD
    A["Order Creation"]
    B["Broker._execute()"]
    C["Filler Callable"]
    D["Volume-Limited\nExecution Size"]
    E["Order Execute"]
    
    A --> B
    B -->|"order, price, ago"| C
    C -->|"execution size"| D
    D --> E
    
    subgraph "Volume Filling System"
        C
        D
    end
```

The broker's `_execute()` method uses the configured filler to determine how much of the order can be executed based on the current bar's volume.

Sources: [backtrader/brokers/bbroker.py:693-700]()

### Configuring Volume Filling

To enable volume filling, you set a filler callable on the broker. This can be done using:

```mermaid
classDiagram
    class BackBroker {
        +set_filler(filler)
        +_execute()
    }
    
    class VolumeFillers {
        <<Interface>>
        +__call__(order, price, ago)
    }
    
    class FixedSize {
        +params: size
        +__call__(order, price, ago)
    }
    
    class FixedBarPerc {
        +params: perc
        +__call__(order, price, ago)
    }
    
    class BarPointPerc {
        +params: minmov, perc
        +__call__(order, price, ago)
    }
    
    VolumeFillers <|.. FixedSize
    VolumeFillers <|.. FixedBarPerc
    VolumeFillers <|.. BarPointPerc
    BackBroker --> VolumeFillers: uses
```

The filler callable is invoked during order execution with:
- `order`: The order being executed
- `price`: The execution price
- `ago`: The index for data access (usually 0)

The callable must return the number of units to execute.

Sources: [backtrader/brokers/bbroker.py:348-350](), [backtrader/fillers.py:30-112]()

### Built-in Volume Fillers

Backtrader provides three built-in volume fillers:

| Filler Class | Description | Parameters |
|--------------|-------------|------------|
| `FixedSize` | Limits execution to a fixed maximum size | `size`: Maximum units to execute |
| `FixedBarPerc` | Uses a percentage of the bar's volume | `perc`: Percentage (0-100) of bar volume |
| `BarPointPerc` | Distributes volume across price levels | `minmov`: Minimum price movement<br>`perc`: Percentage of allocated volume |

#### Fixed Size Filler

The simplest filler that limits execution to a specified maximum size:

```mermaid
graph TD
    A["Order\n(size: 1000)"] --> B["FixedSize Filler\n(max size: 100)"]
    B --> C["Volume: 500"]
    C --> D{"min(500, 1000, 100)"}
    D --> E["Execute 100 units"]
```

When using `FixedSize`, the executed size will be the minimum of:
- The order's remaining size
- The bar's available volume
- The configured maximum size

Sources: [backtrader/fillers.py:30-49]()

#### Fixed Bar Percentage Filler

Executes a percentage of the bar's volume:

```mermaid
graph TD
    A["Order\n(size: 1000)"] --> B["FixedBarPerc Filler\n(perc: 20%)"]
    B --> C["Bar Volume: 500"]
    C --> D["Available: 500 × 20% = 100"]
    D --> E{"min(100, 1000)"}
    E --> F["Execute 100 units"]
```

Sources: [backtrader/fillers.py:52-70]()

#### Bar Point Percentage Filler

The most sophisticated filler that distributes volume across price points:

```mermaid
graph TD
    A["Order\n(price: 102.50)"] --> B["BarPointPerc Filler\n(minmov: 0.25, perc: 50%)"]
    B --> C["Bar High: 103.00\nBar Low: 102.00\nVolume: 1000"]
    C --> D["Price Points: (103.00-102.00)/0.25 = 4"]
    D --> E["Allocation: 1000/4 = 250 per price point"]
    E --> F["Available at 102.50: 250 × 50% = 125"]
    F --> G["Execute up to 125 units"]
```

This filler assumes volume is distributed uniformly across the price range of the bar, then allocates a percentage of the volume at the specific execution price.

Sources: [backtrader/fillers.py:73-111]()

### Example Usage

To configure volume filling in your strategy:

```python
cerebro = bt.Cerebro()
# Create a filler object
filler = bt.broker.fillers.FixedBarPerc(perc=25.0)
# Set the filler on the broker
cerebro.broker.set_filler(filler)
```

Sources: [samples/volumefilling/volumefilling.py:118-124]()

## Slippage Modeling

Slippage simulates the price difference between the expected and actual execution prices due to market impact, especially for larger orders.

### Slippage Architecture

```mermaid
flowchart TD
    A["Order Execution"] --> B{"Order Type?"}
    B -->|"Buy"| C["_slip_up()"]
    B -->|"Sell"| D["_slip_down()"]
    
    C --> E{"slip_perc or\nslip_fixed\nconfigured?"}
    D --> E
    
    E -->|"Yes"| F["Calculate Slipped Price"]
    E -->|"No"| G["Use Original Price"]
    
    F --> H{"Is Price\nWithin Range?"}
    G --> J["Final Execution Price"]
    
    H -->|"Yes"| I["Use Slipped Price"]
    H -->|"No"| K{"slip_match\nor slip_limit?"}
    
    K -->|"Yes"| L["Cap Price at Range Limit"]
    K -->|"No"| M["No Match (Retry Later)"]
    
    I --> J
    L --> J
```

Slippage is calculated separately for buy orders (`_slip_up`) and sell orders (`_slip_down`).

Sources: [backtrader/brokers/bbroker.py:994-1038]()

### Configuring Slippage

Slippage can be configured in several ways:

```mermaid
classDiagram
    class BackBroker {
        +params: slip_perc, slip_fixed, slip_open, slip_match, slip_limit, slip_out
        +set_slippage_perc(perc, slip_open, slip_limit, slip_match, slip_out)
        +set_slippage_fixed(fixed, slip_open, slip_limit, slip_match, slip_out)
    }
```

The broker provides these two main methods to configure slippage:
- `set_slippage_perc()`: Sets percentage-based slippage
- `set_slippage_fixed()`: Sets fixed-point slippage

Sources: [backtrader/brokers/bbroker.py:326-346]()

### Slippage Parameters

The slippage system has several parameters that control its behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `slip_perc` | 0.0 | Percentage-based slippage (0.01 = 1%) |
| `slip_fixed` | 0.0 | Fixed-point slippage in price units |
| `slip_open` | False | Whether to apply slippage to opening prices |
| `slip_match` | True | Whether to cap slippage at high/low if exceeded |
| `slip_limit` | True | Whether to match limit orders by capping |
| `slip_out` | False | Whether to allow prices outside high-low range |

If both `slip_perc` and `slip_fixed` are set, `slip_perc` takes precedence.

Sources: [backtrader/brokers/bbroker.py:229-235](), [backtrader/brokers/bbroker.py:994-1038]()

### Slippage Calculation

For buy orders, price is adjusted upwards:
- With `slip_perc`: `price * (1 + slip_perc)`
- With `slip_fixed`: `price + slip_fixed`

For sell orders, price is adjusted downwards:
- With `slip_perc`: `price * (1 - slip_perc)`
- With `slip_fixed`: `price - slip_fixed`

```mermaid
graph TD
    A["Original Price: 100"] --> B{"Order Type"}
    
    B -->|"Buy"| C["slip_perc: 0.01"]
    B -->|"Buy"| D["slip_fixed: 0.5"]
    B -->|"Sell"| E["slip_perc: 0.01"]
    B -->|"Sell"| F["slip_fixed: 0.5"]
    
    C --> G["Slipped: 100 × 1.01 = 101"]
    D --> H["Slipped: 100 + 0.5 = 100.5"]
    E --> I["Slipped: 100 × 0.99 = 99"]
    F --> J["Slipped: 100 - 0.5 = 99.5"]
```

If the slipped price exceeds the bar's high/low range, the behavior depends on the `slip_match` and `slip_out` parameters.

Sources: [backtrader/brokers/bbroker.py:994-1038]()

### Example Usage

To configure slippage in your strategy:

```python
cerebro = bt.Cerebro()
# Set percentage-based slippage of 0.1%
cerebro.broker.set_slippage_perc(0.001, slip_open=True, slip_limit=True)

# Or use fixed slippage
# cerebro.broker.set_slippage_fixed(0.02, slip_open=True)
```

## Combined Volume Filling and Slippage

For the most realistic backtesting, you can combine both volume filling and slippage:

```mermaid
flowchart TD
    A["Order"] --> B["Calculate Slippage"]
    B --> C["Apply Volume Filling"]
    C --> D["Execute Order"]
    
    subgraph "Execution Details"
        B
        C
    end
```

### Example of Combined Usage

```python
cerebro = bt.Cerebro()

# Configure volume filling
filler = bt.broker.fillers.FixedBarPerc(perc=25.0)
cerebro.broker.set_filler(filler)

# Configure slippage
cerebro.broker.set_slippage_perc(0.001, slip_open=True)
```

## Practical Considerations

When using volume filling and slippage, consider:

1. **Order Type Interaction**: Different order types (Market, Limit, etc.) interact differently with slippage settings
2. **Parameter Sensitivity**: Backtesting results can be highly sensitive to slippage and volume filling parameters
3. **Validation**: Compare simulated execution with real market data to validate your parameters
4. **Strategy Impact**: Some strategies (especially high-frequency) are much more sensitive to these parameters than others

Properly configuring these parameters helps create more realistic backtests and reduces the risk of overfitting.

Sources: [backtrader/brokers/bbroker.py:693-844]()

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [backtrader/btrun/__init__.py](backtrader/btrun/__init__.py)
- [backtrader/btrun/btrun.py](backtrader/btrun/btrun.py)
- [backtrader/feeds/mt4csv.py](backtrader/feeds/mt4csv.py)
- [backtrader/plot/__init__.py](backtrader/plot/__init__.py)
- [setup.py](setup.py)
- [tools/bt-run.py](tools/bt-run.py)
- [tools/rewrite-data.py](tools/rewrite-data.py)
- [tools/yahoodownload.py](tools/yahoodownload.py)

</details>



Backtrader provides several command-line utilities that facilitate backtesting operations without requiring custom Python scripts. These tools enable users to run strategies, download market data, and convert between data formats using simple command-line parameters.

## Overview

Backtrader offers the following command-line tools:

1. **btrun** - The primary command-line interface for running backtrader strategies
2. **Yahoo Downloader** - A utility for downloading historical price data from Yahoo Finance
3. **Data Rewriter** - A tool for converting between different data formats

The command-line tools act as interfaces to the core Backtrader functionality, allowing users to access the framework's capabilities through terminal commands rather than writing Python code.

```mermaid
flowchart TD
    subgraph "Command Line Tools"
        btrun["btrun / bt-run.py"]
        yahoo["yahoodownload.py"]
        rewrite["rewrite-data.py"]
    end
    
    subgraph "Core Engine"
        Cerebro["Cerebro Engine"]
        DataFeeds["Data Feeds"]
        Strategy["Strategy"]
        Analysis["Analyzers & Observers"]
    end
    
    btrun -->|"configures and runs"| Cerebro
    yahoo -->|"downloads to"| DataFiles["Data Files (.csv)"]
    DataFiles -->|"loaded by"| DataFeeds
    rewrite -->|"converts"| DataFiles
    
    Cerebro -->|"orchestrates"| DataFeeds
    Cerebro -->|"executes"| Strategy
    Cerebro -->|"applies"| Analysis
```

Sources: [setup.py:136-137](), [backtrader/btrun/btrun.py:72-169](), [tools/yahoodownload.py:1-244](), [tools/rewrite-data.py:1-183]()

## Main Command Line Tool: btrun

The `btrun` utility is Backtrader's main command-line interface. It enables users to run backtests by specifying strategies, data sources, and parameters directly from a terminal without writing Python code.

### Installation

When you install Backtrader, the `btrun` command is automatically available as a console script:

```bash
pip install backtrader
```

The tool can be invoked either as `btrun` or through the script `bt-run.py`.

Sources: [setup.py:136-139]()

### Architecture and Workflow

The `btrun` utility follows a specific workflow to configure and execute backtests:

```mermaid
sequenceDiagram
    participant User
    participant btrun
    participant Cerebro
    participant DataFeeds
    participant Strategy
    participant Analysis
    
    User->>btrun: Invoke with parameters
    btrun->>btrun: Parse arguments
    btrun->>Cerebro: Create instance
    btrun->>DataFeeds: Configure data sources
    btrun->>Cerebro: Add data feeds
    btrun->>Strategy: Load specified strategies
    btrun->>Cerebro: Add strategies
    btrun->>Analysis: Configure analyzers/observers
    btrun->>Cerebro: Add analyzers/observers
    btrun->>Cerebro: Run backtest
    btrun->>User: Display results/plot
```

Sources: [backtrader/btrun/btrun.py:72-169]()

### Command Line Arguments

The `btrun` utility provides numerous arguments to customize the backtesting process. Here are the key options:

#### Data Options

| Option | Description |
|--------|-------------|
| `--data`, `-d` | Data files to be added (required, can specify multiple) |
| `--format` | Data format (default: btcsv) |
| `--fromdate`, `-f` | Starting date in YYYY-MM-DD[THH:MM:SS] format |
| `--todate`, `-t` | Ending date in YYYY-MM-DD[THH:MM:SS] format |
| `--timeframe`, `-tf` | Data timeframe (e.g., days, minutes) |
| `--compression`, `-cp` | Data compression factor |

#### Strategy and Analysis Options

| Option | Description |
|--------|-------------|
| `--strategy`, `-st` | Strategy specification (module:name:kwargs) |
| `--signal`, `-sig` | Signal specification (module:signaltype:name:kwargs) |
| `--observer`, `-ob` | Observer specification (module:name:kwargs) |
| `--analyzer`, `-an` | Analyzer specification (module:name:kwargs) |
| `--indicator`, `-ind` | Indicator specification (module:name:kwargs) |

#### Output and Visualization

| Option | Description |
|--------|-------------|
| `--plot`, `-p` | Enable plotting with optional kwargs |
| `--pranalyzer` | Automatically print analyzers |
| `--ppranalyzer` | Pretty print analyzers |
| `--writer`, `-wr` | Add a system writer for output |

#### Broker Settings

| Option | Description |
|--------|-------------|
| `--cash`, `-cash` | Initial cash amount |
| `--commission`, `-comm` | Commission value |
| `--margin`, `-marg` | Margin value |
| `--mult`, `-mul` | Multiplier value |
| `--interest` | Credit interest rate |
| `--slip_perc` | Slippage percentage |
| `--slip_fixed` | Fixed slippage amount |

Sources: [backtrader/btrun/btrun.py:414-739]()

### Example Usage

Here's a basic example of using `btrun` to run a simple moving average crossover strategy:

```bash
btrun --data mydata.csv --strategy :SMA_CrossOver:fast=10,slow=30 --cash 10000 --plot
```

This command will:
1. Load data from `mydata.csv`
2. Use the built-in SMA_CrossOver strategy with fast period=10 and slow period=30
3. Set initial cash to $10,000
4. Plot the results after execution

Sources: [backtrader/btrun/btrun.py:72-169]()

## Yahoo Finance Downloader

The Yahoo Finance Downloader (`yahoodownload.py`) is a standalone tool for downloading historical market data from Yahoo Finance.

### Architecture

```mermaid
flowchart TD
    CLI[CLI Arguments] -->|"Parse"| YahooDownload["YahooDownload Class"]
    YahooDownload -->|"Make web requests"| Yahoo["Yahoo Finance API"]
    Yahoo -->|"Retrieve data"| YahooDownload
    YahooDownload -->|"Process & format"| CSV["CSV Output File"]
```

Sources: [tools/yahoodownload.py:47-161]()

### Command Line Arguments

| Option | Description |
|--------|-------------|
| `--ticker` | Ticker symbol to be downloaded (required) |
| `--fromdate` | Starting date in YYYY-MM-DD format (required) |
| `--todate` | Ending date in YYYY-MM-DD format (required) |
| `--timeframe` | Data timeframe: d (day), w (week), m (month) |
| `--outfile` | Output file name (required) |
| `--reverse` | Reverse the order of downloaded data |

Sources: [tools/yahoodownload.py:163-185]()

### Example Usage

```bash
python yahoodownload.py --ticker AAPL --fromdate 2020-01-01 --todate 2023-01-01 --timeframe d --outfile AAPL.csv
```

This command downloads daily Apple stock data from January 1, 2020, to January 1, 2023, and saves it to AAPL.csv.

Sources: [tools/yahoodownload.py:188-243]()

## Data Rewriter

The Data Rewriter (`rewrite-data.py`) converts data from various formats to the Backtrader CSV format.

### Architecture

```mermaid
flowchart TD
    CLI[CLI Arguments] -->|"Parse"| Cerebro["Cerebro Instance"]
    SourceData["Source Data File"] -->|"Load with appropriate format"| DataFeed["Data Feed"]
    DataFeed -->|"Add to"| Cerebro
    Cerebro -->|"Run with RewriteStrategy"| RewriteStrategy["RewriteStrategy"]
    RewriteStrategy -->|"Process & convert"| OutputFile["Target CSV File"]
```

Sources: [tools/rewrite-data.py:50-95](), [tools/rewrite-data.py:96-139]()

### Command Line Arguments

| Option | Description |
|--------|-------------|
| `--format`, `-fmt` | Source data format |
| `--infile`, `-i` | Input file to be read (required) |
| `--outfile`, `-o` | Output file to write to |
| `--fromdate`, `-f` | Filter data starting from this date |
| `--todate`, `-t` | Filter data ending at this date |
| `--separator`, `-s` | Delimiter for output CSV (default: comma) |
| `--plot`, `-p` | Plot the read data with optional kwargs |

Sources: [tools/rewrite-data.py:141-178]()

### Example Usage

```bash
python rewrite-data.py --format yahoocsv --infile AAPL_yahoo.csv --outfile AAPL_bt.csv
```

This command converts Yahoo Finance CSV format data to Backtrader CSV format.

Sources: [tools/rewrite-data.py:96-139]()

## Integration with Backtrader Components

The command-line tools integrate with various Backtrader components, allowing access to most of the framework's functionality through the command line:

```mermaid
flowchart LR
    subgraph "Command Line Tools"
        btrun["btrun"]
        yahoo["yahoodownload.py"]
        rewrite["rewrite-data.py"]
    end
    
    subgraph "Data Feeds"
        CSV["BacktraderCSVData"]
        Yahoo["YahooFinanceData"]
        VC["VChartData"]
        MT4["MT4CSVData"]
        Sierra["SierraChartCSVData"]
    end
    
    subgraph "Core Components"
        Cerebro["Cerebro"]
        Strategy["Strategy Classes"]
        Indicators["Indicators"]
        Analyzers["Analyzers"]
        Observers["Observers"]
        Writer["Writers"]
    end
    
    btrun -->|"configures"| Cerebro
    btrun -->|"loads"| Strategy
    btrun -->|"selects"| Data Feeds
    btrun -->|"adds"| Indicators
    btrun -->|"adds"| Analyzers
    btrun -->|"adds"| Observers
    btrun -->|"adds"| Writer
    
    yahoo -->|"creates"| CSV
    rewrite -->|"converts to"| CSV
```

Sources: [backtrader/btrun/btrun.py:34-59](), [tools/rewrite-data.py:35-47]()

## Common Usage Patterns

### Running Pre-defined Strategies

```bash
btrun -d data.csv --strategy :SMA_CrossOver:fast=10,slow=30 --cash 10000
```

### Running Custom Strategies

```bash
btrun -d data.csv --strategy mystrategy.py:MyStrategy:param1=10 --cash 10000
```

### Data Preprocessing Workflow

```bash
# 1. Download data
python yahoodownload.py --ticker AAPL --fromdate 2020-01-01 --todate 2023-01-01 --outfile AAPL_raw.csv

# 2. Convert to Backtrader format if needed
python rewrite-data.py --format yahoocsv --infile AAPL_raw.csv --outfile AAPL_bt.csv

# 3. Run backtest
btrun -d AAPL_bt.csv --strategy :SMA_CrossOver:fast=10,slow=30 --cash 10000 --plot
```

Sources: [backtrader/btrun/btrun.py:72-169](), [tools/yahoodownload.py:188-243](), [tools/rewrite-data.py:96-139]()

## Advanced Options

### Data Resampling and Replay

`btrun` supports data resampling and replay through dedicated command-line options:

```bash
# Resample data to weekly timeframe
btrun -d data.csv --resample weeks:1 --strategy mystrategy.py

# Replay data in 5-minute intervals
btrun -d data.csv --replay minutes:5 --strategy mystrategy.py
```

Sources: [backtrader/btrun/btrun.py:87-109]()

### Multiple Data Feeds

```bash
btrun -d data1.csv -d data2.csv --strategy :MultiAssetStrategy --plot
```

Sources: [backtrader/btrun/btrun.py:204-242]()

### Custom Module Loading

The `btrun` tool can dynamically load Python modules to use custom strategies, indicators, or analyzers:

```bash
btrun -d data.csv --strategy /path/to/mystrategy.py:MyStrategy:param1=10
```

Sources: [backtrader/btrun/btrun.py:279-318](), [backtrader/btrun/btrun.py:322-371]()

## Conclusion

The Backtrader command-line tools provide a flexible interface to the Backtrader framework without requiring Python script development. These tools are particularly useful for quick tests, data preparation, and running predefined strategies with different parameters.

For more advanced backtesting needs requiring complex strategy logic, optimization, or custom indicators, direct Python programming with the Backtrader API offers greater flexibility. See [Core Architecture](#2) for deeper information on the Backtrader programming interface.

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backtrader/utils/__init__.py](backtrader/utils/__init__.py)
- [backtrader/utils/flushfile.py](backtrader/utils/flushfile.py)
- [backtrader/writer.py](backtrader/writer.py)
- [tests/test_analyzer-sqn.py](tests/test_analyzer-sqn.py)
- [tests/test_analyzer-timereturn.py](tests/test_analyzer-timereturn.py)
- [tests/test_data_replay.py](tests/test_data_replay.py)
- [tests/test_data_resample.py](tests/test_data_resample.py)
- [tests/test_strategy_optimized.py](tests/test_strategy_optimized.py)
- [tests/test_strategy_unoptimized.py](tests/test_strategy_unoptimized.py)
- [tests/test_writer.py](tests/test_writer.py)
- [tests/testcommon.py](tests/testcommon.py)

</details>



This document provides information about the testing architecture and development practices for extending or testing the Backtrader framework. It covers the testing utilities, common patterns for writing tests, and development best practices when contributing to or building upon Backtrader.

## Testing Framework Architecture

Backtrader includes a comprehensive testing framework designed to validate the functionality of various components including strategies, indicators, analyzers, and data handling. The testing architecture is centered around the `testcommon.py` utility which provides standardized methods for setting up and running tests.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        TC["testcommon.py"]
        TS["TestStrategy"]
        RT["runtest() function"]
    end
    
    subgraph "Test Types"
        ST["Strategy Tests"]
        IT["Indicator Tests"]
        AT["Analyzer Tests"]
        DT["Data Tests"]
    end
    
    subgraph "Test Utilities"
        WR["Writer"]
        FLF["FlushFile"]
        VER["Verification"]
    end

    TC --> TS
    TC --> RT
    RT --> ST
    RT --> IT
    RT --> AT
    RT --> DT
    RT --> WR
    WR --> FLF
    RT --> VER
```

Sources: [tests/testcommon.py:1-238](), [tests/test_analyzer-sqn.py:1-186](), [tests/test_writer.py:1-74](), [backtrader/utils/flushfile.py:1-58]()

### Testing Flow

The typical flow for a Backtrader test involves setting up test data, creating a strategy, running backtests with various configurations, and verifying the results.

```mermaid
sequenceDiagram
    participant Test as "Test Script"
    participant TC as "testcommon"
    participant Cerebro as "Cerebro"
    participant Strategy as "TestStrategy"
    participant Analyzer as "Analyzer"
    participant Validator as "Validator"
    
    Test->>TC: getdata() - Load test data
    Test->>TC: runtest() - Setup test environment
    TC->>Cerebro: Create Cerebro instance
    TC->>Cerebro: adddata(data)
    TC->>Cerebro: addstrategy(TestStrategy)
    TC->>Cerebro: addanalyzer(Analyzer)
    TC->>Cerebro: run()
    Cerebro->>Strategy: next() - Process each bar
    Strategy->>Analyzer: collect results
    Cerebro-->>TC: Return results
    TC-->>Test: Return cerebro instances
    Test->>Validator: Verify results with assertions
```

Sources: [tests/testcommon.py:61-117](), [tests/test_analyzer-sqn.py:151-181]()

## Common Testing Utilities

### testcommon.py

The `testcommon.py` file is the foundation of Backtrader's testing framework. It provides essential utilities for setting up and executing tests with consistent parameters and validation methods.

#### Key Components:

1. **Data Loading**
   - `getdata()` function loads test data from predefined files
   - Default test data located in `../datas/` relative to tests directory
   - Configurable date ranges with `FROMDATE` and `TODATE` constants

2. **Test Execution**
   - `runtest()` function is the central method for executing tests
   - Allows testing multiple combinations of parameters:
     - `runonce` - Test with both single-pass and bar-by-bar execution
     - `preload` - Test with and without data preloading
     - `exbar` - Test with different exact bars settings

3. **TestStrategy**
   - Base class for testing strategies
   - Includes built-in validation capabilities
   - Tracks execution sequences
   - Provides standard logging

#### runtest Function Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `datas` | List of data feeds to test | Required |
| `strategy` | Strategy class to test | Required |
| `runonce` | Test with runonce mode | `[True, False]` |
| `preload` | Test with data preloading | `[True, False]` |
| `exbar` | Test with exact bars settings | `[-2, -1, False]` |
| `plot` | Enable plotting of results | `False` |
| `optimize` | Run optimization tests | `False` |
| `maxcpus` | Max CPUs for optimization | `1` |
| `writer` | Writer for output | `None` |
| `analyzer` | Analyzer to add | `None` |

Sources: [tests/testcommon.py:49-117]()

## Writing Tests

Backtrader tests typically follow a consistent pattern:

1. **Import necessary modules**
2. **Define test parameters and expected values**
3. **Create a test function**
4. **Set up data feeds**
5. **Run the test using `testcommon.runtest()`**
6. **Verify results through assertions**

### Testing Strategies

Strategy tests verify the logical execution of trading rules and ensure orders, position management, and trade tracking work correctly.

```python
# Example structure for a strategy test
def test_run(main=False):
    # Load test data
    datas = [testcommon.getdata(i) for i in range(chkdatas)]
    
    # Run the test
    cerebros = testcommon.runtest(datas,
                               TestStrategy,
                               printdata=main,
                               plot=main)
    
    # Verify results
    for cerebro in cerebros:
        strat = cerebro.runstrats[0][0]
        # Assertions to validate strategy behavior
        assert strat.buycreate == EXPECTED_BUY_CREATE
        assert strat.sellexec == EXPECTED_SELL_EXEC
```

Sources: [tests/test_strategy_unoptimized.py:186-194](), [tests/test_analyzer-sqn.py:154-181]()

### Testing Analyzers

Analyzer tests validate the calculation of performance metrics and other analytical computations.

```python
# Example structure for an analyzer test
def test_run(main=False):
    datas = [testcommon.getdata(i) for i in range(chkdatas)]
    cerebros = testcommon.runtest(datas,
                              TestStrategy,
                              analyzer=(bt.analyzers.SQN, {}))
    
    for cerebro in cerebros:
        strat = cerebro.runstrats[0][0]
        analyzer = strat.analyzers[0]
        analysis = analyzer.get_analysis()
        # Assertions to validate analyzer results
        assert str(analysis.sqn)[0:14] == '0.912550316439'
```

Sources: [tests/test_analyzer-sqn.py:154-181](), [tests/test_analyzer-timereturn.py:147-173]()

### Testing Data Manipulation

Tests for data manipulation features such as resampling and replaying ensure that data transformations work correctly.

```python
# Example structure for data manipulation test
def test_run(main=False):
    data = testcommon.getdata(0)
    data.resample(timeframe=bt.TimeFrame.Weeks, compression=1)
    
    datas = [data]
    testcommon.runtest(datas,
                    testcommon.TestStrategy,
                    chkind=[btind.SMA],
                    chkvals=[['3836.453333', '3703.962333', '3741.802000']])
```

Sources: [tests/test_data_resample.py:39-53](), [tests/test_data_replay.py:40-55]()

## Output and Debugging Utilities

### Writer

Backtrader includes a writer system that provides flexible output options for both testing and development.

```mermaid
classDiagram
    class WriterBase {
        +MetaParams
    }
    class WriterFile {
        +params
        +__init__()
        +start()
        +stop()
        +writeline(line)
        +writelines(lines)
        +writelineseparator(level)
        +writedict(dct, level, recurse)
    }
    class WriterStringIO {
        +params
        +__init__()
        +_start_output()
        +stop()
    }
    
    WriterBase <|-- WriterFile
    WriterFile <|-- WriterStringIO
```

#### WriterFile Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `out` | Output stream | `None` (stdout) |
| `csv` | Generate CSV output | `False` |
| `csvsep` | CSV separator | `,` |
| `csv_filternan` | Filter NaN values in CSV | `True` |
| `rounding` | Decimal places for rounding | `None` |
| `indent` | Indentation spaces | `2` |

Sources: [backtrader/writer.py:39-235](), [tests/test_writer.py:42-69]()

### FlushFile Utility

The `flushfile` utility ensures that output is immediately flushed, which is particularly useful for debugging long-running tests.

```python
# Example usage for debugging
import sys
from backtrader.utils.flushfile import flushfile

# Force stdout to flush after each write
sys.stdout = flushfile(sys.stdout)
```

Sources: [backtrader/utils/flushfile.py:27-42]()

## Strategy Optimization Testing

Backtrader supports parameter optimization tests to find optimal strategy parameters. The test framework can run a strategy with multiple parameter combinations and compare results.

```mermaid
flowchart TD
    subgraph "Optimization Testing"
        direction LR
        START["Start Test"]
        PARAM["Create Parameter Range"]
        CEREBRO["Configure Cerebro\nwith optstrategy"]
        RUN["Run Optimization"]
        RESULTS["Collect Results"]
        VERIFY["Verify Optimization"]
    end

    START --> PARAM
    PARAM --> CEREBRO
    CEREBRO --> RUN
    RUN --> RESULTS
    RESULTS --> VERIFY
```

### Optimization Test Example

```python
# Structure for optimization testing
def test_run(main=False):
    # Create parameter ranges
    periods = range(5, 45)
    
    # Run optimization test
    testcommon.runtest(datas,
                     TestStrategy,
                     optimize=True,
                     period=periods)
```

Sources: [tests/test_strategy_optimized.py:121-161]()

## Development Best Practices

When developing extensions for Backtrader or contributing to the framework, several best practices should be followed:

### Testing Across Parameter Combinations

Always test your code with various parameter combinations to ensure robust operation:

1. **runonce vs. bar-by-bar**: Test in both single-pass (`runonce=True`) and bar-by-bar (`runonce=False`) modes
2. **preload vs. streaming**: Test with preloaded data and streaming data
3. **exact bars vs. lenient**: Test with different exactbars settings

```python
# Example of comprehensive testing
for runonce in [True, False]:
    for preload in [True, False]:
        for exbar in [-2, -1, False]:
            # Run test with this combination
            testcommon.runtest(datas, 
                             TestStrategy,
                             runonce=runonce,
                             preload=preload,
                             exbar=exbar)
```

Sources: [tests/test_strategy_optimized.py:125-128](), [tests/testcommon.py:73-80]()

### Time Performance Measurement

Measure time performance when developing computationally intensive components:

```python
import time
try:
    time_clock = time.process_time  # Python 3
except:
    time_clock = time.clock        # Python 2

# Start timing
tstart = time_clock()

# Execute code
# ...

# Calculate time used
tused = time_clock() - tstart
print(f"Time used: {tused}")
```

Sources: [tests/test_analyzer-sqn.py:24-28](), [tests/test_analyzer-sqn.py:100-109]()

### Cross-Platform Testing Support

Backtrader includes utilities to handle cross-platform differences, especially for file handling and console output. When writing tests, use these utilities to ensure compatibility:

```python
from backtrader.utils.flushfile import flushfile

# On Windows, this will wrap stdout/stderr with flushfile automatically
# On other platforms, no change is made
```

Sources: [backtrader/utils/flushfile.py:39-41]()

## Conclusion

Backtrader's testing framework provides a comprehensive system for verifying the correctness and performance of strategies, indicators, analyzers, and data handling components. By following the patterns and practices outlined in this document, developers can ensure their extensions and contributions maintain the robustness and reliability of the Backtrader ecosystem.

For information about specific aspects of Backtrader's architecture, refer to the following pages:
- For strategy development, see [Strategy](#2.2)
- For data handling, see [Data Handling System](#3)
- For performance analysis, see [Performance Analysis](#5)