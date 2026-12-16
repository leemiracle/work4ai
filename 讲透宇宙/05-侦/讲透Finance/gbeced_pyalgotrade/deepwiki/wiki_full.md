# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [doc/index.rst](doc/index.rst)
- [doc/intro.rst](doc/intro.rst)
- [doc/tutorial.rst](doc/tutorial.rst)
- [pyalgotrade/plotter.py](pyalgotrade/plotter.py)
- [samples/tutorial-5.png](samples/tutorial-5.png)
- [samples/tutorial-5.py](samples/tutorial-5.py)

</details>



PyAlgoTrade is an event-driven algorithmic trading Python library that provides a comprehensive framework for developing, testing, and executing trading strategies. This document introduces the core concepts, architecture, and components of PyAlgoTrade, giving you a foundation for understanding the system's capabilities and structure.

## Purpose and Scope

PyAlgoTrade is designed to support the full lifecycle of algorithmic trading strategy development with minimal effort, including:

- **Backtesting** with historical data from various sources
- **Paper trading** using live data feeds
- **Live trading** on supported platforms
- **Strategy optimization** across multiple computers or processes
- **Performance analysis** through various metrics and visualization tools

For detailed information on specific components, see [Architecture and Design](#1.1).

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "PyAlgoTrade Core Framework"
        A["Strategy"] -->|creates| B["Orders"]
        A -->|consumes| C["BarFeed"]
        A -->|uses| D["Broker"]
        A -->|attaches| E["StrategyAnalyzers"]
        A -->|visualizes| F["StrategyPlotter"]
        
        D -->|processes| B
        C -->|events| A
        
        G["Technical Indicators"] -->|provides| A
        H["DataSeries"] <-->|data| G
        C -->|provides| H
    end
    
    subgraph "Execution Modes"
        I["Backtesting"] -->|uses| A
        J["Paper Trading"] -->|uses| A
        K["Live Trading"] -->|uses| A
    end
    
    subgraph "Data Sources"
        L["CSV Files"] -->|feeds| C
        M["Quandl"] -->|feeds| C
        N["Bitstamp"] -->|feeds| C
        O["Custom Sources"] -->|feeds| C
    end
    
    subgraph "Optimization"
        P["Parameter Optimizer"] -->|tests variations of| A
        P -->|distributes to| Q["Worker Processes"]
    end
```

Sources: [doc/tutorial.rst:15-45](), [doc/intro.rst:4-9]()

## Core Components

PyAlgoTrade is built around six main components that work together in an event-driven architecture:

### 1. Strategies

Strategies are classes that implement trading logic - determining when to buy, sell, and manage positions. They receive market data through events and can place orders through the broker interface.

```mermaid
classDiagram
    class Strategy {
        +onBars(bars)
        +getActivePositions()
        +marketOrder()
        +limitOrder()
        +stopOrder()
        +stopLimitOrder()
        +enterLong()/enterShort()
    }
    
    class Position {
        +isOpen()
        +exitMarket()
        +exitLimit()
        +exitStop()
        +exitStopLimit()
    }
    
    Strategy "1" --> "many" Position : manages
```

Sources: [doc/tutorial.rst:24-25]()

### 2. Feeds

Feeds are data providers that deliver market data to strategies. PyAlgoTrade supports various data sources including:

- CSV files (historical data)
- Quandl (historical data)
- Bitstamp (live data for cryptocurrency)
- Custom feeds

```mermaid
classDiagram
    class BarFeed {
        +getCurrentBars()
        +getLastBar(instrument)
        +dispatch()
    }
    
    class Bar {
        +getOpen()/getHigh()/getLow()/getClose()
        +getVolume()
        +getDateTime()
        +getPrice()
    }
    
    BarFeed --> Bar : provides
```

Sources: [doc/tutorial.rst:27-31](), [CHANGELOG:11-13](), [CHANGELOG:46-47]()

### 3. Brokers

Brokers execute orders placed by strategies. They manage positions, handle order execution, and track portfolio value. PyAlgoTrade includes:

- Backtesting broker (simulates order execution)
- Paper trading broker (simulates execution with live data)
- Live trading broker (executes real trades)

```mermaid
classDiagram
    class Broker {
        +getCash()
        +getShares(instrument)
        +submitOrder()
        +cancelOrder()
    }
    
    class Order {
        +isBuy()/isSell()
        +getAction()
        +getType()
        +getState()
    }
    
    Broker --> Order : processes
```

Sources: [doc/tutorial.rst:33-34](), [CHANGELOG:171-177]()

### 4. DataSeries

DataSeries abstractions manage time series data, providing a consistent interface for accessing and manipulating market data and calculated values.

```mermaid
classDiagram
    class DataSeries {
        +getValue(datetime)
        +getValues()
        +getDateTimes()
    }
    
    class SequenceDataSeries {
        +appendValue(value)
        +appendValueWithDatetime(datetime, value)
    }
    
    class BarDataSeries {
        +getOpenDataSeries()
        +getHighDataSeries()
        +getLowDataSeries()
        +getCloseDataSeries()
        +getVolumeDataSeries()
    }
    
    DataSeries <|-- SequenceDataSeries
    DataSeries <|-- BarDataSeries
```

Sources: [doc/tutorial.rst:36-37](), [CHANGELOG:106-109]()

### 5. Technical Indicators

Technical indicators are filters that make calculations on DataSeries. They are themselves implemented as DataSeries, allowing them to be chained and combined.

Examples include:
- SMA (Simple Moving Average)
- RSI (Relative Strength Index)
- MACD (Moving Average Convergence Divergence)
- Bollinger Bands
- And many others

Sources: [doc/tutorial.rst:39-41](), [CHANGELOG:33-34](), [CHANGELOG:62-64](), [CHANGELOG:132]()

### 6. Optimization & Analysis

PyAlgoTrade provides tools for strategy optimization and performance analysis:

#### Optimizer
Distributes backtesting across multiple processes or computers to find optimal strategy parameters.

```mermaid
flowchart TD
    A["Optimizer Server"] -->|distributes tasks| B["Worker 1"]
    A -->|distributes tasks| C["Worker 2"]
    A -->|distributes tasks| D["Worker n"]
    
    B -->|returns results| E["Results Collector"]
    C -->|returns results| E
    D -->|returns results| E
    
    E -->|identifies| F["Optimal Parameters"]
```

Sources: [doc/tutorial.rst:43-45](), [CHANGELOG:5](), [CHANGELOG:8]()

#### Strategy Analyzers
Evaluate strategy performance through various metrics:
- Returns analyzer
- Sharpe ratio
- Drawdown
- Trades analyzer

Sources: [CHANGELOG:16-20](), [CHANGELOG:144-148]()

### 7. Visualization

PyAlgoTrade includes a plotting system to visualize strategy execution and performance.

```mermaid
classDiagram
    class StrategyPlotter {
        +plot()
        +savePlot()
        +getInstrumentSubplot()
        +getOrCreateSubplot()
        +buildFigureAndSubplots()
    }
    
    class Subplot {
        +addDataSeries()
        +addCallback()
        +addLine()
    }
    
    class InstrumentSubplot {
        +setUseAdjClose()
    }
    
    StrategyPlotter --> Subplot : contains
    Subplot <|-- InstrumentSubplot
```

Sources: [pyalgotrade/plotter.py:314-325](), [pyalgotrade/plotter.py:427-437](), [pyalgotrade/plotter.py:462-477](), [CHANGELOG:6]()

## Execution Flow

The following diagram illustrates the typical event flow during strategy execution:

```mermaid
sequenceDiagram
    participant Feed as BarFeed
    participant Strategy
    participant Broker
    participant Analyzers as StrategyAnalyzers
    participant Plot as StrategyPlotter
    
    Feed->>Strategy: onBars(bars)
    activate Strategy
    
    Strategy->>Analyzers: beforeOnBars(strategy, bars)
    
    alt Strategy Logic
        Strategy->>Strategy: Calculate indicators
        Strategy->>Broker: submitOrder(order)
        Broker-->>Strategy: Order accepted
    end
    
    Strategy->>Feed: dispatch()
    deactivate Strategy
    
    loop Until End of Data
        Feed->>Strategy: onBars(bars)
    end
    
    Strategy->>Analyzers: Get performance metrics
    Strategy->>Plot: plot()
```

Sources: [samples/tutorial-5.py:10-29]()

## Development Workflow

The typical workflow for developing and testing strategies with PyAlgoTrade follows these steps:

1. **Implement Strategy**: Define trading logic by creating a class that inherits from Strategy
2. **Load Historical Data**: Prepare data feeds from supported sources 
3. **Backtest Strategy**: Run the strategy against historical data
4. **Analyze Performance**: Attach analyzers to evaluate strategy performance
5. **Optimize Parameters**: Use the optimizer to find optimal parameters
6. **Visualize Results**: Use StrategyPlotter to visualize the strategy's performance
7. **Paper Trade**: Test with live data but simulated execution
8. **Live Trade**: Deploy for real trading (if supported for the instrument)

Sources: [doc/tutorial.rst:108-119](), [doc/tutorial.rst:137-164](), [doc/tutorial.rst:240-263]()

## Version History

PyAlgoTrade is continuously evolving. The latest version (as of the CHANGELOG) is 0.20, released on August 20, 2018, with support for Python 3.7 and various enhancements and bug fixes.

Sources: [CHANGELOG:1-12]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [pyalgotrade/observer.py](pyalgotrade/observer.py)
- [pyalgotrade/plotter.py](pyalgotrade/plotter.py)
- [pyalgotrade/stratanalyzer/__init__.py](pyalgotrade/stratanalyzer/__init__.py)
- [pyalgotrade/technical/rsi.py](pyalgotrade/technical/rsi.py)
- [pyalgotrade/utils/__init__.py](pyalgotrade/utils/__init__.py)
- [pyalgotrade/utils/stats.py](pyalgotrade/utils/stats.py)
- [testcases/observer_test.py](testcases/observer_test.py)
- [testcases/technical_atr_test.py](testcases/technical_atr_test.py)
- [testcases/technical_rsi_test.py](testcases/technical_rsi_test.py)

</details>



This page documents the architectural design of PyAlgoTrade, detailing its core components and how they interact to form a comprehensive algorithmic trading framework. For information about specific implementations and usage of individual components, please refer to their respective wiki pages.

## Overview

PyAlgoTrade is designed as an event-driven framework for developing, testing, and deploying algorithmic trading strategies. This architecture enables seamless switching between backtesting, paper trading, and live trading environments with minimal code changes.

## Core Architectural Principles

PyAlgoTrade follows these key architectural principles:

1. **Event-Driven Design**: The framework operates on events (e.g., new price bars, order executions) propagating through the system
2. **Component Modularity**: Clear separation between data acquisition, strategy logic, order execution, and analysis
3. **Unified Interface**: Consistent APIs across different trading modes (backtesting, paper trading, live trading)
4. **Extensibility**: Easy to extend with new data sources, indicators, or order types

```mermaid
flowchart LR
    A["Data Sources"] -->|"Events"| B["BarFeed"]
    B -->|"Bar Events"| C["Strategy"]
    C -->|"Order Events"| D["Broker"]
    D -->|"Execution Events"| C
    
    C <-->|"Analysis"| E["StrategyAnalyzers"]
    C <-->|"Visualization"| F["StrategyPlotter"]
    C <-->|"Technical Signals"| G["Technical Indicators"]
```

Sources: [pyalgotrade/observer.py:28-70](), [pyalgotrade/plotter.py:314-327]()

## Event System Architecture

At the heart of PyAlgoTrade is its event system, which enables loose coupling between components while maintaining a responsive architecture.

```mermaid
classDiagram
    class Event {
        -handlers: list
        -deferred: list
        -emitting: int
        +subscribe(handler)
        +unsubscribe(handler)
        +emit(*args, **kwargs)
    }
    
    class Subject {
        <<abstract>>
        +start()
        +stop()
        +join()
        +eof()
        +dispatch()
        +peekDateTime()
        +getDispatchPriority()
    }
    
    class Dispatcher {
        -subjects: list
        +addSubject(subject)
        +run()
        +dispatch()
        +stop()
    }
    
    class BarFeed {
        +getCurrentBars()
        +getNewBarsEvent(): Event
    }
    
    class Strategy {
        -feed: BarFeed
        -broker: Broker
        +onBars(bars)
    }
    
    Subject <|-- BarFeed
    Event --o Subject: "emits"
    Dispatcher --* Subject: "manages"
    BarFeed --o Strategy: "feeds"
```

Sources: [pyalgotrade/observer.py:28-70](), [pyalgotrade/observer.py:72-121](), [testcases/observer_test.py:32-98]()

### Event Class

The `Event` class is the foundation of the event system, allowing components to subscribe to and emit events. This implementation elegantly handles subscription changes during event emission through a deferred action queue.

Key features:
- Thread-safe event emission
- Support for adding/removing subscribers while events are being emitted
- Maintains order of subscriber notifications

Sources: [pyalgotrade/observer.py:28-70]()

### Subject Abstract Class

The `Subject` abstract class represents event sources in the system, such as data feeds. It defines a common interface that all event emitters must implement.

Key methods:
- `start()`: Initializes the subject
- `stop()`: Stops the subject's operation
- `dispatch()`: Processes and emits pending events
- `peekDateTime()`: Used for time synchronization between subjects

Sources: [pyalgotrade/observer.py:72-121]()

## Component Architecture

PyAlgoTrade's components are organized in a layered architecture with clear responsibilities:

```mermaid
graph TD
    subgraph "Data Layer"
        DS["Data Sources"] --> BF["BarFeed"]
        DS --> DS1["CSV Feed"]
        DS --> DS2["SQLite Feed"]
        DS --> DS3["Quandl Feed"]
        DS --> DS4["Bitstamp Feed"]
    end
    
    subgraph "Core Layer"
        BF --> S["Strategy"]
        S --> B["Broker"]
        B --> O["Orders"]
        S --> P["Positions"]
    end
    
    subgraph "Technical Layer"
        TI["Technical Indicators"] --> S
        TI --> T1["RSI"]
        TI --> T2["MACD"]
        TI --> T3["ATR"]
        TI --> T4["Bollinger Bands"]
    end
    
    subgraph "Analysis Layer"
        S --> SA["Strategy Analyzers"]
        SA --> A1["Returns Analyzer"]
        SA --> A2["Sharpe Ratio"]
        SA --> A3["Drawdown"]
        SA --> A4["Trades Analyzer"]
    end
    
    subgraph "Visualization Layer"
        S --> SP["Strategy Plotter"]
    end
```

Sources: [pyalgotrade/plotter.py:314-477](), [pyalgotrade/technical/rsi.py:112-126](), [pyalgotrade/stratanalyzer/__init__.py:22-37]()

### Data Series Architecture

PyAlgoTrade implements a flexible data series architecture to handle time series data efficiently:

```mermaid
classDiagram
    class DataSeries {
        <<interface>>
        +getLength()
        +getValueAbsolute(idx)
        +getValue(idx)
        +getDateTimes()
    }
    
    class SequenceDataSeries {
        -values: list
        -dateTimes: list
        +append(value)
        +appendWithDateTime(dateTime, value)
    }
    
    class BarDataSeries {
        +getOpenDataSeries()
        +getHighDataSeries()
        +getLowDataSeries()
        +getCloseDataSeries()
        +getVolumeDataSeries()
    }
    
    class EventBasedFilter {
        -eventWindow: EventWindow
        +onNewValue(dateTime, value)
    }
    
    DataSeries <|-- SequenceDataSeries
    DataSeries <|-- BarDataSeries
    DataSeries <|-- EventBasedFilter
```

Sources: [pyalgotrade/technical/rsi.py:72-110](), [pyalgotrade/technical/rsi.py:112-126](), [testcases/technical_rsi_test.py:57-62]()

## Event Flow and Execution Model

PyAlgoTrade's execution model follows a specific flow to ensure proper event handling and strategy execution:

```mermaid
sequenceDiagram
    participant DF as DataFeed
    participant ST as Strategy
    participant BR as Broker
    participant SA as StrategyAnalyzers
    
    DF->>DF: Load data
    DF->>ST: onBars(bars)
    activate ST
    ST->>SA: beforeOnBars(strategy, bars)
    ST->>ST: Process bar data
    ST->>ST: Calculate indicators
    
    alt Trading Logic
        ST->>BR: submitOrder(order)
        BR-->>ST: Order accepted
        BR->>BR: Process order
        BR->>ST: onOrderUpdated(orderEvent)
        
        alt Order Filled
            BR->>ST: onOrderUpdated(orderEvent)
        end
    end
    
    ST->>DF: dispatch()
    deactivate ST
    
    loop Until EOF
        DF->>ST: onBars(bars)
    end
```

Sources: [pyalgotrade/observer.py:28-70](), [testcases/observer_test.py:32-98]()

## Technical Indicators Architecture

Technical indicators in PyAlgoTrade follow a common architecture that allows for consistent usage and integration:

```mermaid
classDiagram
    class EventWindow {
        -windowSize: int
        -values: list
        -dateTimes: list
        +onNewValue(dateTime, value)
        +getValues()
        +getWindowSize()
    }
    
    class EventBasedFilter {
        -dataSeries: DataSeries
        -eventWindow: EventWindow
        +getLastValueBeforeDateTime(dateTime)
        +getValue()
    }
    
    class RSIEventWindow {
        -period: int
        -prevGain: float
        -prevLoss: float
        +getValue()
    }
    
    class RSI {
        +__init__(dataSeries, period, maxLen)
    }
    
    EventWindow <|-- RSIEventWindow
    EventBasedFilter <|-- RSI
    RSI *-- RSIEventWindow
```

Sources: [pyalgotrade/technical/rsi.py:72-110](), [pyalgotrade/technical/rsi.py:112-126](), [testcases/technical_rsi_test.py:57-82]()

## Strategy Analysis Architecture

Strategy analyzers in PyAlgoTrade follow a plugin architecture that allows for extensible performance measurement:

```mermaid
classDiagram
    class StrategyAnalyzer {
        +beforeAttach(strategy)
        +attached(strategy)
        +beforeOnBars(strategy, bars)
    }
    
    class Returns {
        -returns: DataSeries
        -cumReturns: DataSeries
        +getReturns()
        +getCumulativeReturns()
    }
    
    class SharpeRatio {
        -returns: Returns
        -riskFreeRate: float
        +getSharpeRatio()
    }
    
    class DrawDown {
        -values: DataSeries
        -drawDown: DataSeries
        +getMaxDrawDown()
        +getLongestDrawDownDuration()
    }
    
    StrategyAnalyzer <|-- Returns
    StrategyAnalyzer <|-- SharpeRatio
    StrategyAnalyzer <|-- DrawDown
    SharpeRatio o-- Returns
```

Sources: [pyalgotrade/stratanalyzer/__init__.py:22-37](), [pyalgotrade/utils/stats.py:24-35]()

## Visualization Architecture

PyAlgoTrade provides a comprehensive plotting system for visualizing strategy performance:

```mermaid
classDiagram
    class StrategyPlotter {
        -dateTimes: set
        -barSubplots: dict
        -namedSubplots: dict
        -portfolioSubplot: Subplot
        +getInstrumentSubplot(instrument)
        +getOrCreateSubplot(name)
        +plot(fromDateTime, toDateTime)
        +savePlot(filename, dpi, format)
    }
    
    class Subplot {
        -series: dict
        -callbacks: dict
        +isEmpty()
        +addDataSeries(label, dataSeries)
        +addCallback(label, callback)
        +onBars(bars)
    }
    
    class InstrumentSubplot {
        -instrument: string
        -plotBuySell: bool
        +onBars(bars)
        +onOrderEvent(broker, orderEvent)
    }
    
    class Series {
        -values: dict
        +addValue(dateTime, value)
        +getValue(dateTime)
        +plot(mplSubplot, dateTimes, color)
    }
    
    StrategyPlotter *-- Subplot
    StrategyPlotter *-- InstrumentSubplot
    Subplot *-- Series
    Subplot <|-- InstrumentSubplot
```

Sources: [pyalgotrade/plotter.py:64-283](), [pyalgotrade/plotter.py:314-477]()

## Design Patterns Used

PyAlgoTrade employs several key design patterns that contribute to its flexibility and maintainability:

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Observer** | Event/Subject system | Decouples components while allowing event-based communication |
| **Strategy** | Trading strategies | Encapsulates different trading algorithms behind a common interface |
| **Template Method** | EventWindow classes | Defines algorithm skeleton with specific steps defined in subclasses |
| **Composite** | DataSeries hierarchy | Treats individual values and collections uniformly |
| **Decorator** | Technical indicators | Adds functionality to data series without modifying them |
| **Factory Method** | Order creation methods | Creates orders of different types while hiding implementation details |

Sources: [pyalgotrade/observer.py:28-70](), [pyalgotrade/observer.py:72-121](), [pyalgotrade/technical/rsi.py:72-110]()

## Extension Points

PyAlgoTrade provides several extension points for customization:

1. **Data Feeds**: Create custom data sources by extending the BarFeed classes
2. **Technical Indicators**: Implement new indicators by subclassing EventBasedFilter
3. **Strategy Analyzers**: Add custom performance metrics by extending StrategyAnalyzer
4. **Brokers**: Implement new brokers for different trading platforms
5. **Fill Strategies**: Customize how orders are filled in backtesting

Sources: [CHANGELOG:1-209](), [pyalgotrade/stratanalyzer/__init__.py:22-37]()

## Evolution and Major Changes

PyAlgoTrade has evolved significantly over time, with major architectural changes including:

1. Event-based model for DataSeries and technical indicators (v0.13)
2. Removal of auto-exit on session close (v0.15)
3. Addition of slippage models (v0.17)
4. Support for live trading through various exchanges

Sources: [CHANGELOG:1-209]()

## Conclusion

PyAlgoTrade's architecture is designed to provide a flexible, extensible framework for algorithmic trading. Its event-driven design, component modularity, and clear separation of concerns allow developers to focus on strategy development while the framework handles the complexities of market data processing, order execution, and performance analysis.

The system's design enables a smooth transition from backtesting to live trading, ensuring that strategies can be developed, tested, and deployed with minimal changes to the code.

---

# Page: Backtesting System

# Backtesting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/strategy.rst](doc/strategy.rst)
- [pyalgotrade/broker/__init__.py](pyalgotrade/broker/__init__.py)
- [pyalgotrade/broker/backtesting.py](pyalgotrade/broker/backtesting.py)
- [pyalgotrade/stratanalyzer/__init__.py](pyalgotrade/stratanalyzer/__init__.py)
- [pyalgotrade/strategy/__init__.py](pyalgotrade/strategy/__init__.py)
- [pyalgotrade/strategy/position.py](pyalgotrade/strategy/position.py)
- [pyalgotrade/utils/__init__.py](pyalgotrade/utils/__init__.py)
- [pyalgotrade/utils/stats.py](pyalgotrade/utils/stats.py)
- [testcases/broker_backtesting_test.py](testcases/broker_backtesting_test.py)
- [testcases/broker_test.py](testcases/broker_test.py)
- [testcases/drawdown_analyzer_test.py](testcases/drawdown_analyzer_test.py)
- [testcases/position_test.py](testcases/position_test.py)
- [testcases/sharpe_analyzer_test.py](testcases/sharpe_analyzer_test.py)
- [testcases/strategy_test.py](testcases/strategy_test.py)

</details>



The backtesting system is the core component of PyAlgoTrade that allows traders to test their strategies against historical market data. By simulating how a strategy would have performed in the past, traders can evaluate its effectiveness before risking real capital in live markets.

This document explains the architecture and components of the backtesting system, how orders are processed, and how performance is analyzed. For information about live trading, see [Live Trading](#6). For technical indicators used in strategies, see [Technical Indicators](#4).

## Backtesting System Architecture

The backtesting system in PyAlgoTrade follows an event-driven architecture where historical market data events (bars) drive the simulation. The system simulates order execution based on these events and tracks portfolio performance over time.

```mermaid
flowchart TB
    subgraph "Backtesting System"
        BF["BarFeed"]
        BK["Backtesting Broker"]
        ST["BacktestingStrategy"]
        AN["StrategyAnalyzers"]

        BF -- "1. Events" --> BK
        BF -- "2. Events" --> ST
        ST -- "3. Submit Orders" --> BK
        BK -- "4. Order Events" --> ST
        ST -- "5. Performance Data" --> AN
    end

    subgraph "External Components"
        DF["Data Sources"]
        DF --> BF
    end
```

Sources: [pyalgotrade/broker/backtesting.py:170-534](), [pyalgotrade/strategy/__init__.py:568-607]()

### Core Components and their Relationships

```mermaid
classDiagram
    class Broker {
        +getCash()
        +getShares()
        +submitOrder()
        +createMarketOrder()
        +createLimitOrder()
        +createStopOrder()
        +createStopLimitOrder()
        +cancelOrder()
    }

    class BacktestingBroker {
        -cash
        -shares
        -activeOrders
        -commission
        -barFeed
        +onBars()
        +processOrder()
        +commitOrderExecution()
    }

    class BacktestingStrategy {
        -broker
        -barFeed
        -analyzers
        +onBars()
        +run()
        +marketOrder()
        +limitOrder()
        +stopOrder()
        +stopLimitOrder()
        +enterLong()
        +enterShort()
    }

    class Order {
        -type
        -state
        -instrument
        -quantity
        -filled
        +isBuy()
        +isSell()
        +isActive()
        +getState()
    }

    class Position {
        -strategy
        -entryOrder
        -exitOrder
        -shares
        -state
        +isOpen()
        +exitMarket()
        +exitLimit()
        +exitStop()
        +getReturn()
        +getPnL()
    }

    class StrategyAnalyzer {
        +beforeAttach()
        +attached()
        +beforeOnBars()
    }

    Broker <|-- BacktestingBroker
    BacktestingStrategy --> BacktestingBroker: uses
    BacktestingStrategy --> StrategyAnalyzer: attaches
    BacktestingBroker --> Order: processes
    BacktestingStrategy --> Position: manages
    Position --> Order: contains
```

Sources: [pyalgotrade/broker/backtesting.py:170-534](), [pyalgotrade/broker/__init__.py:494-652](), [pyalgotrade/strategy/__init__.py:568-607](), [pyalgotrade/strategy/position.py:136-452](), [pyalgotrade/stratanalyzer/__init__.py:22-37]()

## Key Components

### Backtesting Broker

The backtesting broker is responsible for simulating order execution against historical data. It maintains the portfolio state (cash and shares) and processes orders as new bars arrive.

Key responsibilities:
- Managing cash and positions
- Processing orders
- Simulating fills based on bar data
- Calculating commissions
- Generating order events

```python
# Example of broker initialization
barFeed = yahoofeed.Feed()
barFeed.addBarsFromCSV("orcl", "orcl-2000-yahoofinance.csv")
cash = 10000
broker = backtesting.Broker(cash, barFeed)
```

Sources: [pyalgotrade/broker/backtesting.py:170-267]()

### Orders and Order Types

PyAlgoTrade supports several order types that are simulated by the backtesting broker:

1. **Market Orders**: Executed at the current price
2. **Limit Orders**: Executed only at specified price or better
3. **Stop Orders**: Convert to market orders when a price threshold is crossed
4. **Stop-Limit Orders**: Convert to limit orders when a price threshold is crossed

```mermaid
stateDiagram-v2
    [*] --> INITIAL
    INITIAL --> SUBMITTED: submitOrder()
    SUBMITTED --> ACCEPTED: onBars()
    ACCEPTED --> PARTIALLY_FILLED: onBars(), partial fill
    ACCEPTED --> FILLED: onBars(), complete fill
    PARTIALLY_FILLED --> PARTIALLY_FILLED: onBars(), partial fill
    PARTIALLY_FILLED --> FILLED: onBars(), complete fill
    INITIAL --> CANCELED: cancelOrder()
    SUBMITTED --> CANCELED: cancelOrder()
    ACCEPTED --> CANCELED: cancelOrder()
    PARTIALLY_FILLED --> CANCELED: cancelOrder()
    FILLED --> [*]
    CANCELED --> [*]
```

Sources: [pyalgotrade/broker/__init__.py:64-141](), [pyalgotrade/broker/backtesting.py:100-165]()

### Order Execution Process

The backtesting broker uses the following process to simulate order execution:

1. The broker receives new bars from the bar feed
2. For each active order:
   - Check if the order should expire
   - Process the order against the current bar
   - If fill conditions are met, generate execution info
   - Update portfolio (cash and positions)
   - Notify order events to the strategy

```mermaid
sequenceDiagram
    participant BF as BarFeed
    participant BK as BacktestingBroker
    participant ST as Strategy
    
    BF->>BK: onBars(dateTime, bars)
    activate BK
    BK->>BK: processActiveOrders()
    loop For each active order
        BK->>BK: processOrder(order, bar)
        opt Order fill conditions met
            BK->>BK: commitOrderExecution(order, fillInfo)
            BK->>ST: notifyOrderEvent(OrderEvent.FILLED)
        end
    end
    deactivate BK
    
    BF->>ST: onBars(bars)
    activate ST
    ST->>ST: Trading logic
    opt Create new order
        ST->>BK: submitOrder(order)
        BK->>BK: registerOrder(order)
        BK->>ST: notifyOrderEvent(OrderEvent.SUBMITTED)
    end
    deactivate ST
```

Sources: [pyalgotrade/broker/backtesting.py:437-479](), [pyalgotrade/strategy/__init__.py:500-517]()

### Commission Models

PyAlgoTrade provides several commission models to simulate trading costs:

1. **NoCommission**: No trading costs
2. **FixedPerTrade**: Fixed cost per trade regardless of size
3. **TradePercentage**: Cost as a percentage of trade value

```python
# Example of setting a commission model
broker.setCommission(backtesting.TradePercentage(0.001))  # 0.1% per trade
```

Sources: [pyalgotrade/broker/backtesting.py:31-94]()

## Strategy Implementation

Strategies in PyAlgoTrade inherit from `BacktestingStrategy` and implement the `onBars` method to define trading logic:

```python
# Example strategy implementation
class MyStrategy(strategy.BacktestingStrategy):
    def __init__(self, barFeed, cash=100000):
        super(MyStrategy, self).__init__(barFeed, cash)
        self.__position = None
        self.__instrument = "orcl"
        
    def onBars(self, bars):
        bar = bars[self.__instrument]
        if self.__position is None:
            # Enter long if we're not in the market
            self.__position = self.enterLong(self.__instrument, 10)
        elif bar.getClose() > self.__position.getEntryOrder().getExecutionInfo().getPrice() * 1.10:
            # Exit if we've gained 10%
            self.__position.exitMarket()
```

Sources: [pyalgotrade/strategy/__init__.py:568-607](), [testcases/strategy_test.py:37-136]()

### Position Management

PyAlgoTrade provides position classes that help manage entry and exit orders:

1. **LongPosition**: For buying and selling securities
2. **ShortPosition**: For short-selling securities

```mermaid
stateDiagram-v2
    state Position {
        [*] --> WaitingEntryState: Entry order submitted
        
        WaitingEntryState --> OpenState: Entry order filled
        WaitingEntryState --> ClosedState: Entry order canceled
        
        OpenState --> ClosedState: Exit order filled
        
        OpenState --> OpenState: Exit order canceled, can submit new exit
    }
```

Sources: [pyalgotrade/strategy/position.py:136-484]()

## Performance Analysis

PyAlgoTrade provides analyzers to evaluate strategy performance:

```mermaid
flowchart LR
    subgraph "Strategy Analyzers"
        R["Returns Analyzer"]
        S["Sharpe Ratio Analyzer"]
        D["Drawdown Analyzer"]
        T["Trades Analyzer"]
    end
    
    ST["Strategy"] --> R
    ST --> S
    ST --> D
    ST --> T
    
    R --> P["Performance Metrics"]
    S --> P
    D --> P
    T --> P
```

Common performance metrics:
- **Returns**: Calculates cumulative and period returns
- **Sharpe Ratio**: Measures risk-adjusted performance
- **Drawdown**: Tracks maximum drawdown and duration
- **Trades Analysis**: Analyzes winning/losing trades, profit factors, etc.

```python
# Example of attaching analyzers
strategy = MyStrategy(barFeed, 100000)
returnsAnalyzer = returns.Returns()
strategy.attachAnalyzer(returnsAnalyzer)
sharpeAnalyzer = sharpe.SharpeRatio()
strategy.attachAnalyzer(sharpeAnalyzer)
```

Sources: [pyalgotrade/stratanalyzer/__init__.py:22-37](), [testcases/sharpe_analyzer_test.py:35-143](), [testcases/drawdown_analyzer_test.py:180-263]()

## Running a Backtest

To run a backtest, you need to:
1. Load historical data into a bar feed
2. Create a strategy
3. Attach analyzers
4. Run the simulation
5. Analyze the results

```python
# Example of running a backtest
def run_backtest():
    # 1. Load the data
    barFeed = yahoofeed.Feed()
    barFeed.addBarsFromCSV("orcl", "orcl-2000-yahoofinance.csv")
    
    # 2. Create the strategy
    strategy = MyStrategy(barFeed, 100000)
    
    # 3. Attach analyzers
    returnsAnalyzer = returns.Returns()
    strategy.attachAnalyzer(returnsAnalyzer)
    
    # 4. Run the simulation
    strategy.run()
    
    # 5. Analyze the results
    print("Final portfolio value: $%.2f" % strategy.getResult())
    print("Cumulative returns: %.2f %%" % (returnsAnalyzer.getCumulativeReturns()[-1] * 100))
```

Sources: [pyalgotrade/strategy/__init__.py:512-519](), [testcases/strategy_test.py:79-91]()

## Backtesting System Limitations

While the backtesting system provides a realistic simulation, users should be aware of its limitations:

1. **Look-Ahead Bias**: Ensure your strategy doesn't use future information
2. **Survivorship Bias**: Be aware that delisted securities may not be in your datasets
3. **Liquidity Assumptions**: The system assumes you can always trade at the simulated price
4. **Slippage**: Real-world executions often occur at worse prices than expected
5. **Transaction Costs**: Commission models may not capture all real-world costs

The backtesting system attempts to mitigate some of these through volume limits, commission models, and slippage simulation, but perfect realism is impossible.

Sources: [pyalgotrade/broker/backtesting.py:221-292](), [pyalgotrade/broker/backtesting.py:339-394]()

## Conclusion

The backtesting system in PyAlgoTrade provides a powerful framework for developing and testing trading strategies. It simulates order execution, manages positions, calculates commissions, and analyzes performance, all in a realistic event-driven environment.

By understanding the components and behavior of the backtesting system, you can develop more effective trading strategies and better interpret their historical performance.

---

# Page: Strategies and Positions

# Strategies and Positions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/strategy.rst](doc/strategy.rst)
- [pyalgotrade/broker/__init__.py](pyalgotrade/broker/__init__.py)
- [pyalgotrade/broker/backtesting.py](pyalgotrade/broker/backtesting.py)
- [pyalgotrade/stratanalyzer/__init__.py](pyalgotrade/stratanalyzer/__init__.py)
- [pyalgotrade/strategy/__init__.py](pyalgotrade/strategy/__init__.py)
- [pyalgotrade/strategy/position.py](pyalgotrade/strategy/position.py)
- [pyalgotrade/utils/__init__.py](pyalgotrade/utils/__init__.py)
- [pyalgotrade/utils/stats.py](pyalgotrade/utils/stats.py)
- [samples/bbands.py](samples/bbands.py)
- [samples/csvfeed_1.py](samples/csvfeed_1.py)
- [samples/eventstudy.py](samples/eventstudy.py)
- [samples/statarb_erniechan.output](samples/statarb_erniechan.output)
- [samples/statarb_erniechan.png](samples/statarb_erniechan.png)
- [samples/statarb_erniechan.py](samples/statarb_erniechan.py)
- [samples/technical-1.py](samples/technical-1.py)
- [samples/vwap_momentum.py](samples/vwap_momentum.py)
- [testcases/broker_backtesting_test.py](testcases/broker_backtesting_test.py)
- [testcases/broker_test.py](testcases/broker_test.py)
- [testcases/drawdown_analyzer_test.py](testcases/drawdown_analyzer_test.py)
- [testcases/position_test.py](testcases/position_test.py)
- [testcases/sharpe_analyzer_test.py](testcases/sharpe_analyzer_test.py)
- [testcases/strategy_test.py](testcases/strategy_test.py)

</details>



## Purpose and Scope

This document explains the core components for implementing trading strategies and managing positions in PyAlgoTrade. It covers the strategy framework, position management system, and the relationship between strategies, positions, and orders. For information about the broker subsystem and low-level order management, see [Brokers and Order Management](#2.2).

## Strategy Framework

Strategies in PyAlgoTrade define trading logic, determining when to enter and exit positions based on market data. The framework is built around event-driven processing of market data through bar feeds.

**Strategy Class Hierarchy**

```mermaid
classDiagram
    class BaseStrategy {
        +onBars(bars)
        +onOrderUpdated(order)
        +getActivePositions()
        +marketOrder()
        +limitOrder()
        +stopOrder()
        +stopLimitOrder()
        +enterLong()/enterShort()
        +onEnterOk()/onEnterCanceled()
        +onExitOk()/onExitCanceled()
    }
    
    class BacktestingStrategy {
        +__init__(barFeed, cash)
        +setUseAdjustedValues()
        +setDebugMode()
    }
    
    BaseStrategy <|-- BacktestingStrategy
```

Sources:
- [pyalgotrade/strategy/__init__.py:36-567]()
- [pyalgotrade/strategy/__init__.py:567-607]()

### BaseStrategy

The `BaseStrategy` class is the abstract base class for all strategies, providing core functionality for:

- Processing market data through event handlers
- Creating and submitting orders
- Managing positions
- Handling events like order updates and position changes
- Attaching analyzers for performance evaluation

The most critical method in this class is `onBars(bars)`, which must be implemented by derived classes to define the trading logic.

### BacktestingStrategy

The `BacktestingStrategy` class extends `BaseStrategy` specifically for backtesting purposes, with additional features for:

- Managing initial cash
- Supporting adjusted values for market data
- Configuring debug output
- Integrating with the backtesting broker

## Strategy Lifecycle

The lifecycle of a strategy follows this sequence:

```mermaid
sequenceDiagram
    participant Feed as BarFeed
    participant Strategy
    participant Broker
    participant Position
    
    Strategy->>Strategy: Initialize
    Strategy->>Strategy: onStart()
    
    loop Until end of data
        Feed->>Strategy: onBars(bars)
        activate Strategy
        
        opt Create Order/Position
            Strategy->>Broker: Submit order
            Strategy->>Position: Create position
        end
        
        Strategy->>Feed: Dispatch next bars
        deactivate Strategy
    end
    
    Strategy->>Strategy: onFinish(bars)
```

Sources:
- [pyalgotrade/strategy/__init__.py:460-470]()
- [pyalgotrade/strategy/__init__.py:500-511]()
- [pyalgotrade/strategy/__init__.py:512-519]()

Key lifecycle methods include:

| Method | Description |
|--------|-------------|
| `__init__(barFeed, broker)` | Initialize the strategy with data feed and broker |
| `onStart()` | Called when strategy execution begins |
| `onBars(bars)` | Called when new bars arrive (main trading logic) |
| `onOrderUpdated(order)` | Called when an order status changes |
| `onFinish(bars)` | Called when strategy execution completes |
| `run()` | Starts the strategy execution |

## Order Creation from Strategy

Strategies provide various methods to create different types of orders:

```mermaid
flowchart LR
    subgraph "Strategy Order Methods"
        A["marketOrder(instrument, quantity)"]
        B["limitOrder(instrument, limitPrice, quantity)"]
        C["stopOrder(instrument, stopPrice, quantity)"]
        D["stopLimitOrder(instrument, stopPrice, limitPrice, quantity)"]
    end
    
    subgraph "Parameter Options"
        E["goodTillCanceled (optional)"]
        F["allOrNone (optional)"]
    end
    
    A & B & C & D -.-> G["Broker.submitOrder()"]
    E -.-> A & B & C & D
    F -.-> A & B & C & D
```

Sources:
- [pyalgotrade/strategy/__init__.py:151-176]()
- [pyalgotrade/strategy/__init__.py:178-203]()
- [pyalgotrade/strategy/__init__.py:205-230]()
- [pyalgotrade/strategy/__init__.py:232-258]()

For all these methods:
- Positive quantity values create buy orders
- Negative quantity values create sell orders
- Orders are automatically submitted to the broker
- Optional parameters control order behavior

## Position Management

Positions are higher-level abstractions that manage a pair of entry and exit orders, simplifying trade management and performance tracking.

### Position Classes

```mermaid
classDiagram
    class Position {
        +isOpen()
        +exitMarket()
        +exitLimit(limitPrice)
        +exitStop(stopPrice)
        +exitStopLimit(stopPrice, limitPrice)
        +getReturn()
        +getPnL()
        +getShares()
        +getAge()
    }
    
    class LongPosition {
        +__init__(strategy, instrument, stopPrice, limitPrice, quantity)
    }
    
    class ShortPosition {
        +__init__(strategy, instrument, stopPrice, limitPrice, quantity)
    }
    
    Position <|-- LongPosition
    Position <|-- ShortPosition
```

Sources:
- [pyalgotrade/strategy/position.py:136-419]()
- [pyalgotrade/strategy/position.py:422-452]()
- [pyalgotrade/strategy/position.py:455-484]()

The `Position` base class provides essential methods for managing trades:

| Method | Description |
|--------|-------------|
| `exitMarket()` | Close position with a market order |
| `exitLimit(limitPrice)` | Close position with a limit order |
| `exitStop(stopPrice)` | Close position with a stop order |
| `exitStopLimit(stopPrice, limitPrice)` | Close position with a stop-limit order |
| `getReturn()` | Get cumulative percentage return of this position |
| `getPnL()` | Get profit/loss in cash terms for this position |
| `isOpen()` | Check if position is currently open |

### Position States

Positions transition through different states during their lifecycle:

```mermaid
stateDiagram-v2
    [*] --> "WaitingEntryState" : Position Created
    "WaitingEntryState" --> "OpenState" : Entry Order Filled
    "WaitingEntryState" --> "ClosedState" : Entry Canceled
    "OpenState" --> "ClosedState" : Exit Filled
    "OpenState" --> "OpenState" : Exit Canceled
    "ClosedState" --> [*]
```

Sources:
- [pyalgotrade/strategy/position.py:28-133]()

Position states manage the internal behavior and transitions:

1. `WaitingEntryState`: Entry order submitted but not yet filled
2. `OpenState`: Entry order filled, position is active
3. `ClosedState`: Position is closed (either exit filled or entry canceled)

### Creating Positions from Strategy

The strategy class provides specialized methods for entering positions:

| Method | Description |
|--------|-------------|
| `enterLong(instrument, quantity)` | Enter a long position with a market order |
| `enterShort(instrument, quantity)` | Enter a short position with a market order |
| `enterLongLimit(instrument, limitPrice, quantity)` | Enter a long position with a limit order |
| `enterShortLimit(instrument, limitPrice, quantity)` | Enter a short position with a limit order |
| `enterLongStop(instrument, stopPrice, quantity)` | Enter a long position with a stop order |
| `enterShortStop(instrument, stopPrice, quantity)` | Enter a short position with a stop order |
| `enterLongStopLimit(instrument, stopPrice, limitPrice, quantity)` | Enter a long position with a stop-limit order |
| `enterShortStopLimit(instrument, stopPrice, limitPrice, quantity)` | Enter a short position with a stop-limit order |

Sources:
- [pyalgotrade/strategy/__init__.py:261-325]()
- [pyalgotrade/strategy/__init__.py:327-364]()
- [pyalgotrade/strategy/__init__.py:365-403]()

### Position Event Handlers

The strategy class provides callback methods for position events:

| Method | Description |
|--------|-------------|
| `onEnterOk(position)` | Called when position entry is successful |
| `onEnterCanceled(position)` | Called when position entry is canceled |
| `onExitOk(position)` | Called when position exit is successful |
| `onExitCanceled(position)` | Called when position exit is canceled |

Sources:
- [pyalgotrade/strategy/__init__.py:405-438]()

## Integration with Strategy Analyzers

Strategy analyzers can be attached to strategies to evaluate performance metrics:

```mermaid
flowchart TD
    subgraph "Strategy"
        A["BaseStrategy"]
    end
    
    subgraph "Analyzers"
        B["SharpeRatio"]
        C["DrawDown"]
        D["Returns"]
        E["Trades"]
    end
    
    A -->|"attachAnalyzer()"| B & C & D & E
    B & C & D & E -->|"beforeOnBars()"| A
```

Sources:
- [pyalgotrade/strategy/__init__.py:117-130]()
- [pyalgotrade/stratanalyzer/__init__.py:22-37]()

## Strategy Implementation Example

Here's an example of a statistical arbitrage strategy that demonstrates the use of positions:

```python
class StatArb(strategy.BacktestingStrategy):
    def __init__(self, feed, instrument1, instrument2, windowSize):
        super(StatArb, self).__init__(feed)
        # Strategy initialization

    def buySpread(self, bars, hedgeRatio):
        amount1, amount2 = self.__getOrderSize(bars, hedgeRatio)
        self.marketOrder(self.__i1, amount1)
        self.marketOrder(self.__i2, amount2 * -1)

    def sellSpread(self, bars, hedgeRatio):
        amount1, amount2 = self.__getOrderSize(bars, hedgeRatio)
        self.marketOrder(self.__i1, amount1 * -1)
        self.marketOrder(self.__i2, amount2)

    def onBars(self, bars):
        self.__statArbHelper.update()
        
        if bars.getBar(self.__i1) and bars.getBar(self.__i2):
            hedgeRatio = self.__statArbHelper.getHedgeRatio()
            zScore = self.__statArbHelper.getZScore()
            if zScore is not None:
                currentPos = abs(self.getBroker().getShares(self.__i1)) + abs(self.getBroker().getShares(self.__i2))
                if abs(zScore) <= 1 and currentPos != 0:
                    self.reducePosition(self.__i1)
                    self.reducePosition(self.__i2)
                elif zScore <= -2 and currentPos == 0:  # Buy spread
                    self.buySpread(bars, hedgeRatio)
                elif zScore >= 2 and currentPos == 0:  # Sell spread
                    self.sellSpread(bars, hedgeRatio)
```

Sources:
- [samples/statarb_erniechan.py:74-135]()

## Best Practices

1. **Implement the `onBars` method**: This is where your trading logic should be placed.

2. **Use positions for trade management**: Positions simplify entry/exit management and provide built-in performance tracking.

3. **Handle edge cases**: Check for None values when working with indicators and properly manage error conditions.

4. **Prefer strategy methods over direct broker access**: Use strategy methods like `marketOrder()` instead of directly accessing the broker.

5. **Attach analyzers for performance evaluation**: Leverage built-in analyzers to measure strategy performance.

6. **Mind transaction costs**: Include commissions in backtests using the appropriate commission models.

7. **Avoid look-ahead bias**: Only use information that would have been available at the time of decision.

8. **Implement position callbacks**: Override `onEnterOk`, `onExitOk`, etc. to properly track position performance.

Sources:
- [testcases/strategy_test.py:37-76]()
- [samples/bbands.py:11-43]()
- [samples/vwap_momentum.py:10-32]()

---

# Page: Brokers and Order Management

# Brokers and Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/strategy.rst](doc/strategy.rst)
- [pyalgotrade/bitstamp/httpclient.py](pyalgotrade/bitstamp/httpclient.py)
- [pyalgotrade/bitstamp/livebroker.py](pyalgotrade/bitstamp/livebroker.py)
- [pyalgotrade/bitstamp/livefeed.py](pyalgotrade/bitstamp/livefeed.py)
- [pyalgotrade/bitstamp/wsclient.py](pyalgotrade/bitstamp/wsclient.py)
- [pyalgotrade/broker/__init__.py](pyalgotrade/broker/__init__.py)
- [pyalgotrade/broker/backtesting.py](pyalgotrade/broker/backtesting.py)
- [pyalgotrade/strategy/__init__.py](pyalgotrade/strategy/__init__.py)
- [pyalgotrade/strategy/position.py](pyalgotrade/strategy/position.py)
- [testcases/bar_test.py](testcases/bar_test.py)
- [testcases/barfeed_test.py](testcases/barfeed_test.py)
- [testcases/bitstamp_test.py](testcases/bitstamp_test.py)
- [testcases/broker_backtesting_test.py](testcases/broker_backtesting_test.py)
- [testcases/broker_test.py](testcases/broker_test.py)
- [testcases/ninjatraderfeed_test.py](testcases/ninjatraderfeed_test.py)
- [testcases/yahoofeed_test.py](testcases/yahoofeed_test.py)

</details>



This page describes the broker subsystem and order management capabilities in PyAlgoTrade. It covers how orders are created, processed, and executed, as well as different broker implementations and commission models. For information about strategies and positions that use these brokers, see [Strategies and Positions](#2.1).

## Broker Architecture

The broker subsystem is a core component of PyAlgoTrade that handles order execution, portfolio tracking, and cash management. All brokers in PyAlgoTrade implement a common interface defined by the abstract `Broker` class.

```mermaid
classDiagram
    class Broker {
        <<abstract>>
        +getCash(includeShort)
        +getShares(instrument)
        +getPositions()
        +getActiveOrders(instrument)
        +submitOrder(order)
        +createMarketOrder(action, instrument, quantity, onClose)
        +createLimitOrder(action, instrument, limitPrice, quantity)
        +createStopOrder(action, instrument, stopPrice, quantity)
        +createStopLimitOrder(action, instrument, stopPrice, limitPrice, quantity)
        +cancelOrder(order)
    }
    
    class BacktestingBroker {
        -__cash: float
        -__shares: dict
        -__activeOrders: dict
        -__commission: Commission
        -__fillStrategy: FillStrategy
        +getCash(includeShort)
        +getCommission()
        +setCommission(commission)
        +setFillStrategy(strategy)
        +getFillStrategy()
        +onBars(dateTime, bars)
    }
    
    class BitstampLiveBroker {
        +getPositions()
        +getActiveOrders()
        +submitOrder(order)
        +createLimitOrder()
        +cancelOrder(order)
    }
    
    Broker <|-- BacktestingBroker
    Broker <|-- BitstampLiveBroker
```

Sources: [pyalgotrade/broker/__init__.py:492-653](), [pyalgotrade/broker/backtesting.py:171-534](), [pyalgotrade/bitstamp/livebroker.py:96-332]()

## Order Types

PyAlgoTrade supports four main order types to simulate different market conditions and trading strategies:

| Order Type | Description | When Used |
|------------|-------------|-----------|
| Market | Executed at the current market price | When immediate execution is required regardless of price |
| Limit | Executed at a specified price or better | When you want control over the execution price |
| Stop | Triggered when price reaches a certain level | For stop-loss orders or breakout strategies |
| Stop-Limit | Combines stop and limit functionality | For greater price control after a stop is triggered |

```mermaid
classDiagram
    class Order {
        <<abstract>>
        +Action.BUY
        +Action.BUY_TO_COVER
        +Action.SELL
        +Action.SELL_SHORT
        +State.INITIAL
        +State.SUBMITTED
        +State.ACCEPTED
        +State.CANCELED
        +State.PARTIALLY_FILLED
        +State.FILLED
        -__id: string
        -__instrument: string
        -__quantity: float
        -__filled: float
        -__remainingQuantity: float
        +getState()
        +isActive()
        +isFilled()
        +isBuy()
        +isSell()
    }
    
    class MarketOrder {
        -__onClose: boolean
        +getFillOnClose()
    }
    
    class LimitOrder {
        -__limitPrice: float
        +getLimitPrice()
    }
    
    class StopOrder {
        -__stopPrice: float
        +getStopPrice()
    }
    
    class StopLimitOrder {
        -__stopPrice: float
        -__limitPrice: float
        +getStopPrice()
        +getLimitPrice()
    }
    
    Order <|-- MarketOrder
    Order <|-- LimitOrder
    Order <|-- StopOrder
    Order <|-- StopLimitOrder
```

Sources: [pyalgotrade/broker/__init__.py:64-432](), [pyalgotrade/broker/backtesting.py:100-165]()

## Order States and Transitions

Orders in PyAlgoTrade follow a well-defined state machine from creation to execution:

```mermaid
stateDiagram-v2
    [*] --> INITIAL: Created
    INITIAL --> SUBMITTED: submitOrder
    SUBMITTED --> ACCEPTED: Broker accepts
    SUBMITTED --> CANCELED: cancelOrder
    ACCEPTED --> PARTIALLY_FILLED: Partial execution
    ACCEPTED --> FILLED: Full execution
    ACCEPTED --> CANCELED: cancelOrder
    PARTIALLY_FILLED --> PARTIALLY_FILLED: Another partial fill
    PARTIALLY_FILLED --> FILLED: Remainder filled
    PARTIALLY_FILLED --> CANCELED: cancelOrder
    FILLED --> [*]: Complete
    CANCELED --> [*]: Complete
```

The valid state transitions are defined in the `VALID_TRANSITIONS` dictionary in the `Order` class, ensuring that orders follow a proper sequence of states. When an order changes state, the broker notifies the strategy through event notifications.

Sources: [pyalgotrade/broker/__init__.py:132-139](), [pyalgotrade/broker/__init__.py:334-339]()

## Order Execution Process

The order execution process in PyAlgoTrade is event-driven. Here's how it works, particularly in the backtesting environment:

```mermaid
sequenceDiagram
    participant Strategy
    participant Broker
    participant Order
    participant BarFeed
    
    Strategy->>Broker: createXXXOrder()
    Broker-->>Strategy: order
    Strategy->>Broker: submitOrder(order)
    Note over Broker: Set order state to SUBMITTED
    Broker->>Strategy: notifyOrderEvent(SUBMITTED)
    
    BarFeed->>Broker: onBars(bars)
    Note over Broker: Process all active orders
    Broker->>Order: process(broker, bar)
    
    alt Order can be filled
        Order-->>Broker: FillInfo
        Broker->>Order: addExecutionInfo()
        Note over Order: Update state to FILLED or PARTIALLY_FILLED
        Broker->>Strategy: notifyOrderEvent(FILLED/PARTIALLY_FILLED)
    else Order cannot be filled
        Order-->>Broker: None
    end
```

The key steps in this process are:

1. The strategy creates an order using methods like `marketOrder()` or `limitOrder()`
2. The order is submitted to the broker
3. When new bars arrive, the broker processes all active orders
4. Orders determine if they should be filled based on the bar data
5. The broker commits order executions and notifies the strategy

Sources: [pyalgotrade/broker/backtesting.py:396-447](), [pyalgotrade/broker/backtesting.py:469-479]()

## Commission Models

PyAlgoTrade provides several commission models to realistically simulate trading costs:

```mermaid
classDiagram
    class Commission {
        <<abstract>>
        +calculate(order, price, quantity)
    }
    
    class NoCommission {
        +calculate(order, price, quantity): 0
    }
    
    class FixedPerTrade {
        -__amount: float
        +calculate(order, price, quantity): amount
    }
    
    class TradePercentage {
        -__percentage: float
        +calculate(order, price, quantity): price * quantity * percentage
    }
    
    Commission <|-- NoCommission
    Commission <|-- FixedPerTrade
    Commission <|-- TradePercentage
```

Usage example:

When creating a backtesting broker, you can specify the commission model:

```python
# No commission
broker = backtesting.Broker(initialCash, barFeed)

# Fixed commission per trade
broker = backtesting.Broker(initialCash, barFeed, backtesting.FixedPerTrade(5.0))

# Percentage commission
broker = backtesting.Broker(initialCash, barFeed, backtesting.TradePercentage(0.0025))
```

Sources: [pyalgotrade/broker/backtesting.py:31-94]()

## Fill Strategies

Fill strategies determine how orders are executed in the backtesting environment:

```mermaid
classDiagram
    class FillStrategy {
        +fillMarketOrder(broker, order, bar)
        +fillLimitOrder(broker, order, bar)
        +fillStopOrder(broker, order, bar)
        +fillStopLimitOrder(broker, order, bar)
        +onBars(broker, bars)
    }
    
    class DefaultStrategy {
        -__volumeLimit: dict
        +onBars(broker, bars)
        +fillMarketOrder(broker, order, bar)
        +fillLimitOrder(broker, order, bar)
        +fillStopOrder(broker, order, bar)
        +fillStopLimitOrder(broker, order, bar)
    }
    
    FillStrategy <|-- DefaultStrategy
```

The `DefaultStrategy` implements realistic order execution constraints:

1. For market orders, it uses the open, high, low, or close price based on various conditions
2. For limit orders, it checks if the price meets the limit condition
3. For stop orders, it checks if the stop price is triggered
4. For stop-limit orders, it first checks if the stop is triggered, then applies limit order logic
5. It enforces volume constraints to prevent unrealistic fills

Sources: [pyalgotrade/broker/fillstrategy.py]()

## Backtesting Broker Implementation

The `BacktestingBroker` class is the main implementation used for strategy backtesting. It simulates order execution against historical data:

```mermaid
classDiagram
    class BacktestingBroker {
        -__cash: float
        -__shares: dict
        -__activeOrders: dict
        -__commission: Commission
        -__fillStrategy: FillStrategy
        -__barFeed: BarFeed
        +getCash(includeShort)
        +setCash(cash)
        +getCommission()
        +setCommission(commission)
        +setFillStrategy(strategy)
        +getFillStrategy()
        +getShares(instrument)
        +getEquity()
        +submitOrder(order)
        +cancelOrder(order)
        +onBars(dateTime, bars)
        +commitOrderExecution(order, dateTime, fillInfo)
    }
```

Key features of the backtesting broker:

1. **Portfolio tracking**: Keeps track of cash and positions
2. **Order management**: Maintains a collection of active orders
3. **Order processing**: Processes orders when new bars arrive
4. **Commission application**: Applies commission costs to trades
5. **Cash constraints**: Ensures there's enough cash to execute buy orders

Sources: [pyalgotrade/broker/backtesting.py:171-534]()

## Integration with Strategies

Strategies interact with brokers through a well-defined interface:

```mermaid
sequenceDiagram
    participant Strategy
    participant Broker
    participant Order
    
    Note over Strategy: Trading logic determines order
    
    alt Market Order
        Strategy->>Broker: marketOrder(instrument, quantity)
    else Limit Order
        Strategy->>Broker: limitOrder(instrument, limitPrice, quantity)
    else Stop Order
        Strategy->>Broker: stopOrder(instrument, stopPrice, quantity)
    else Stop Limit Order
        Strategy->>Broker: stopLimitOrder(instrument, stopPrice, limitPrice, quantity)
    end
    
    Broker-->>Strategy: order
    Strategy->>Broker: submitOrder(order)
    
    Note over Broker: Process order against market data
    
    Broker->>Strategy: notifyOrderEvent(order, eventType, eventInfo)
    
    Note over Strategy: Handle order events in onOrderUpdated(order)
```

Strategies can access the broker through the `getBroker()` method to:

1. Create and submit orders
2. Check available cash
3. Query current positions
4. Cancel active orders

The broker notifies the strategy about order events through the `onOrderUpdated(order)` method.

Sources: [pyalgotrade/strategy/__init__.py:151-259](), [pyalgotrade/strategy/__init__.py:471-477]()

## Order Event Notifications

When an order's state changes, the broker generates order events and notifies listeners:

```mermaid
classDiagram
    class OrderEvent {
        +Type.SUBMITTED
        +Type.ACCEPTED
        +Type.CANCELED
        +Type.PARTIALLY_FILLED
        +Type.FILLED
        -__order: Order
        -__eventType: Type
        -__eventInfo: object
        +getOrder()
        +getEventType()
        +getEventInfo()
    }
    
    class OrderExecutionInfo {
        -__price: float
        -__quantity: float
        -__commission: float
        -__dateTime: datetime
        +getPrice()
        +getQuantity()
        +getCommission()
        +getDateTime()
    }
    
    OrderEvent --> Order
    OrderEvent --> OrderExecutionInfo: for FILLED/PARTIALLY_FILLED events
```

The event information depends on the event type:
- For SUBMITTED and ACCEPTED events, it's None
- For CANCELED events, it's a string with the reason
- For FILLED and PARTIALLY_FILLED events, it's an OrderExecutionInfo object

Sources: [pyalgotrade/broker/__init__.py:462-487](), [pyalgotrade/broker/__init__.py:434-459]()

## Practical Order Management Example

Here's an example of how orders are typically used in a strategy:

```python
# Create and submit a market order to buy 100 shares
order = self.marketOrder("AAPL", 100)
# Order is now in SUBMITTED state

# In onBars or onOrderUpdated
if order.isAccepted():
    # Order is now being processed by the broker
    pass
elif order.isFilled():
    # Order has been fully executed
    fillInfo = order.getExecutionInfo()
    fillPrice = fillInfo.getPrice()
    commission = fillInfo.getCommission()
    # Process the filled order
elif order.isPartiallyFilled():
    # Only part of the order has been filled
    filledQty = order.getFilled()
    remainingQty = order.getRemaining()
    # Handle partial fill
elif order.isCanceled():
    # Order was canceled before full execution
    pass
```

Sources: [pyalgotrade/broker/__init__.py:217-257](), [pyalgotrade/strategy/__init__.py:151-176]()

## Summary

PyAlgoTrade's broker subsystem provides a comprehensive solution for order management in both backtesting and live trading environments. The main components are:

1. **The Broker Interface**: A common interface for all broker implementations
2. **Order Types**: Market, Limit, Stop, and Stop-Limit orders 
3. **Order States**: A well-defined state machine for order lifecycle
4. **Commission Models**: Realistic simulation of trading costs
5. **Fill Strategies**: Configurable approaches to order execution
6. **Event Notifications**: Real-time updates on order status changes

This design enables strategies to be developed and tested in a backtesting environment, then deployed with minimal changes to live trading brokers such as the Bitstamp implementation.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyalgotrade/bar.py](pyalgotrade/bar.py)
- [pyalgotrade/barfeed/__init__.py](pyalgotrade/barfeed/__init__.py)
- [pyalgotrade/barfeed/csvfeed.py](pyalgotrade/barfeed/csvfeed.py)
- [pyalgotrade/barfeed/membf.py](pyalgotrade/barfeed/membf.py)
- [pyalgotrade/barfeed/ninjatraderfeed.py](pyalgotrade/barfeed/ninjatraderfeed.py)
- [pyalgotrade/barfeed/resampled.py](pyalgotrade/barfeed/resampled.py)
- [pyalgotrade/barfeed/sqlitefeed.py](pyalgotrade/barfeed/sqlitefeed.py)
- [pyalgotrade/barfeed/yahoofeed.py](pyalgotrade/barfeed/yahoofeed.py)
- [pyalgotrade/dataseries/__init__.py](pyalgotrade/dataseries/__init__.py)
- [pyalgotrade/dataseries/resampled.py](pyalgotrade/dataseries/resampled.py)
- [pyalgotrade/feed/__init__.py](pyalgotrade/feed/__init__.py)
- [pyalgotrade/feed/csvfeed.py](pyalgotrade/feed/csvfeed.py)
- [pyalgotrade/feed/memfeed.py](pyalgotrade/feed/memfeed.py)
- [pyalgotrade/resamplebase.py](pyalgotrade/resamplebase.py)
- [pyalgotrade/tools/resample.py](pyalgotrade/tools/resample.py)
- [pyalgotrade/utils/dt.py](pyalgotrade/utils/dt.py)
- [testcases/dataseries_test.py](testcases/dataseries_test.py)
- [testcases/dbfeed_test.py](testcases/dbfeed_test.py)
- [testcases/memfeed_test.py](testcases/memfeed_test.py)
- [testcases/resample_test.py](testcases/resample_test.py)
- [testcases/talib_test.py](testcases/talib_test.py)
- [testcases/technical_bollinger_test.py](testcases/technical_bollinger_test.py)
- [testcases/technical_ma_test.py](testcases/technical_ma_test.py)
- [testcases/technical_stoch_test.py](testcases/technical_stoch_test.py)
- [testcases/technical_vwap_test.py](testcases/technical_vwap_test.py)

</details>



The data management system in PyAlgoTrade provides classes and mechanisms for ingesting, processing, storing, and accessing market data. This page explains the core data structures, data feeds, and operations that form the foundation of PyAlgoTrade's data pipeline.

For information about specific data sources and bar feeds, see [Bar Feeds and Data Sources](#3.1). For details on how data is stored and manipulated in series, see [Data Series and Resampling](#3.2).

## Core Data Concepts

PyAlgoTrade's data management system is built around several key abstractions:

1. **Bars** - Represent trading activity for a security in a specific time period
2. **Bar Feeds** - Provide bars from various data sources
3. **Data Series** - Store sequences of data points with associated timestamps
4. **Data Transformations** - Operations that convert data between formats or frequencies

```mermaid
flowchart TD
    subgraph "Data Management Overview"
        A["External Data Sources"] --> B["Bar Feeds"]
        B --> C["Bars"]
        C --> D["Data Series"]
        D --> E["Strategy"]
        D --> F["Technical Indicators"]
        D --> G["Data Transformations"]
        G --> D
    end
```

Sources: [pyalgotrade/bar.py:1-304](), [pyalgotrade/barfeed/__init__.py:1-202](), [pyalgotrade/dataseries/__init__.py:1-148]()

## Bar Representation

The fundamental unit of market data in PyAlgoTrade is the `Bar`, which represents trading activity for a security over a specific time period. Bars contain Open, High, Low, Close, Volume, and Adjusted Close data.

### Bar Structure

```mermaid
classDiagram
    class Bar {
        <<abstract>>
        +getDateTime()
        +getOpen(adjusted)
        +getHigh(adjusted)
        +getLow(adjusted)
        +getClose(adjusted)
        +getVolume()
        +getAdjClose()
        +getPrice()
        +getTypicalPrice()
        +getFrequency()
    }
    
    class BasicBar {
        -__dateTime
        -__open
        -__high
        -__low
        -__close
        -__volume
        -__adjClose
        -__frequency
        -__useAdjustedValue
        -__extra
        +setUseAdjustedValue(useAdjusted)
    }
    
    class Bars {
        -__barDict
        -__dateTime
        +getBar(instrument)
        +getInstruments()
        +getDateTime()
    }
    
    Bar <|-- BasicBar
    Bars o-- "many" BasicBar
```

Sources: [pyalgotrade/bar.py:49-114](), [pyalgotrade/bar.py:119-243](), [pyalgotrade/bar.py:245-304]()

### Frequency Constants

PyAlgoTrade defines standard constants for bar frequencies:

| Constant | Value | Description |
|----------|-------|-------------|
| Frequency.TRADE | -1 | Bar represents a single trade |
| Frequency.SECOND | 1 | 1-second bars |
| Frequency.MINUTE | 60 | 1-minute bars |
| Frequency.HOUR | 3600 | 1-hour bars |
| Frequency.DAY | 86400 | 1-day bars |
| Frequency.WEEK | 604800 | 1-week bars |
| Frequency.MONTH | 2678400 | 1-month bars (31 days) |

Sources: [pyalgotrade/bar.py:26-47]()

## Bar Feeds

Bar feeds provide access to market data from different sources. They implement a common interface that allows strategies to process bars regardless of the data source.

### Bar Feed Hierarchy

```mermaid
classDiagram
    class BaseFeed {
        <<abstract>>
        +start()
        +stop()
        +join()
        +getNextValues()
        +eof()
        +peekDateTime()
        +reset()
    }
    
    class BaseBarFeed {
        +getFrequency()
        +registerInstrument(instrument)
        +getRegisteredInstruments()
        +getDefaultInstrument()
        +getDataSeries(instrument)
        +getCurrentBars()
        +getLastBar(instrument)
        +barsHaveAdjClose()
    }
    
    class MemFeed {
        +addBarsFromSequence(instrument, bars)
    }
    
    class BarFeed {
        +addBarsFromCSV(instrument, path, rowParser)
        +setBarFilter(barFilter)
    }
    
    class GenericBarFeed {
        +setDateTimeFormat(format)
        +setColumnName(col, name)
        +setBarClass(barClass)
    }
    
    class Feed {
        +addBarsFromCSV(instrument, path, timezone)
    }
    
    BaseFeed <|-- BaseBarFeed
    BaseBarFeed <|-- MemFeed
    MemFeed <|-- BarFeed
    BarFeed <|-- GenericBarFeed
    BarFeed <|-- Feed
```

Sources: [pyalgotrade/feed/__init__.py:37-121](), [pyalgotrade/barfeed/__init__.py:33-153](), [pyalgotrade/barfeed/membf.py:35-119](), [pyalgotrade/barfeed/csvfeed.py:92-299](), [pyalgotrade/barfeed/yahoofeed.py:89-152]()

### Bar Feed Types

PyAlgoTrade includes several specialized bar feed implementations:

| Feed Type | Description | Source File |
|-----------|-------------|-------------|
| csvfeed.GenericBarFeed | For loading bars from generic CSV files | barfeed/csvfeed.py |
| yahoofeed.Feed | For Yahoo Finance CSV data | barfeed/yahoofeed.py |
| sqlitefeed.Feed | For SQLite database data | barfeed/sqlitefeed.py |
| ninjatraderfeed.Feed | For NinjaTrader exports | barfeed/ninjatraderfeed.py |
| OptimizerBarFeed | Used by the optimizer module | barfeed/__init__.py |

Sources: [pyalgotrade/barfeed/csvfeed.py:205-299](), [pyalgotrade/barfeed/yahoofeed.py:89-152](), [pyalgotrade/barfeed/sqlitefeed.py:142-156](), [pyalgotrade/barfeed/ninjatraderfeed.py:103-149](), [pyalgotrade/barfeed/__init__.py:157-201]()

## Data Series

Data series are collections of values associated with datetimes. They provide the foundation for accessing and manipulating time series data in PyAlgoTrade.

### Data Series Hierarchy

```mermaid
classDiagram
    class DataSeries {
        <<abstract>>
        +__len__()
        +__getitem__(key)
        +getValueAbsolute(pos)
        +getDateTimes()
    }
    
    class SequenceDataSeries {
        -__values
        -__dateTimes
        +append(value)
        +appendWithDateTime(dateTime, value)
        +setMaxLen(maxLen)
        +getMaxLen()
    }
    
    class BarDataSeries {
        +getOpenDataSeries()
        +getHighDataSeries()
        +getLowDataSeries()
        +getCloseDataSeries()
        +getVolumeDataSeries()
        +getAdjCloseDataSeries()
        +getPriceDataSeries()
    }
    
    DataSeries <|-- SequenceDataSeries
    SequenceDataSeries <|-- BarDataSeries
```

Sources: [pyalgotrade/dataseries/__init__.py:42-147](), [pyalgotrade/dataseries/bards.py]()

### Data Series Operations

Key operations available on data series include:

1. **Indexing** - Access values by position using array-like syntax
2. **Slicing** - Extract ranges of values
3. **Length** - Get the number of values in the series
4. **DateTime access** - Get timestamps associated with values
5. **Event subscription** - Subscribe to new value events

Sources: [pyalgotrade/dataseries/__init__.py:55-77](), [testcases/dataseries_test.py:33-65]()

## Data Flow

The following diagram illustrates how data flows through PyAlgoTrade's data management system:

```mermaid
sequenceDiagram
    participant Source as "Data Source"
    participant Feed as "Bar Feed"
    participant DS as "Data Series"
    participant Strategy as "Strategy"
    participant Indicator as "Technical Indicator"
    
    Source->>Feed: Data Input
    
    loop For each bar
        Feed->>Feed: Process Bar
        Feed->>DS: appendWithDateTime(dateTime, value)
        DS->>DS: Emit newValueEvent
        DS-->>Strategy: Notify New Value
        DS-->>Indicator: Notify New Value
        Feed->>Strategy: dispatch()
        Strategy->>Strategy: onBars(bars)
    end
```

Sources: [pyalgotrade/barfeed/__init__.py:152-152](), [pyalgotrade/feed/__init__.py:105-109](), [pyalgotrade/dataseries/__init__.py:144-144]()

## Data Transformation

PyAlgoTrade provides mechanisms for transforming data, with resampling being the most common transformation.

### Resampling

Resampling allows conversion between different frequencies (e.g., minute bars to hourly bars).

```mermaid
flowchart TD
    A["Original Data Series"] --> B["Resampler"]
    B --> C["Build Range"]
    B --> D["Create Grouper"]
    C --> E["Group Values"]
    D --> E
    E --> F["Generate New Values"]
    F --> G["Resampled Data Series"]
    
    subgraph "Key Classes"
        H["ResampledBarDataSeries"]
        I["ResampledDataSeries"]
        J["Grouper"]
        K["TimeRange"]
    end
```

Sources: [pyalgotrade/dataseries/resampled.py:27-159](), [pyalgotrade/resamplebase.py:1-160](), [pyalgotrade/tools/resample.py:1-108]()

### Resampling Process

1. **Range Building** - Determine the time range a value belongs to
2. **Grouping** - Collect values that belong to the same range
3. **Aggregation** - Apply aggregation functions to grouped values
4. **Output** - Generate new, resampled values

The library supports resampling for various frequencies:
- Intraday (seconds, minutes, hours)
- Daily
- Weekly
- Monthly

Sources: [pyalgotrade/resamplebase.py:28-109](), [pyalgotrade/dataseries/resampled.py:70-96]()

## Working with Data Management

### Loading Data

```python
# Example: Loading bar data from CSV file
from pyalgotrade.barfeed import csvfeed
from pyalgotrade import bar

# Create a bar feed
feed = csvfeed.GenericBarFeed(bar.Frequency.DAY)

# Add data for an instrument
feed.addBarsFromCSV("orcl", "orcl-2010.csv")
```

### Accessing Data

```python
# Getting a data series for an instrument
ds = feed.getDataSeries("orcl")

# Accessing values
firstBar = ds[0]  # First bar
lastBar = ds[-1]  # Last bar
recentBars = ds[-5:]  # Last 5 bars

# Extracting OHLCV values
open = ds.getOpenDataSeries()
high = ds.getHighDataSeries()
low = ds.getLowDataSeries()
close = ds.getCloseDataSeries()
volume = ds.getVolumeDataSeries()
```

### Resampling Data

```python
# Example: Resampling minute data to hourly data
from pyalgotrade.dataseries import resampled
from pyalgotrade import bar

# Create a resampled data series
hourlyDS = resampled.ResampledBarDataSeries(minuteDS, bar.Frequency.HOUR)

# Force a resample check with the current datetime
hourlyDS.checkNow(currentDateTime)
```

Sources: [pyalgotrade/dataseries/resampled.py:111-145](), [pyalgotrade/tools/resample.py:82-108]()

## Data Series Bounds and Performance

PyAlgoTrade's data series can be bounded to limit memory usage:

```python
# Creating a bounded data series
from pyalgotrade.dataseries import SequenceDataSeries
ds = SequenceDataSeries(maxLen=1000)  # Only keep last 1000 values
```

When a bounded data series reaches its maximum length, adding new values causes older values to be discarded.

The default maximum length is defined in `dataseries.DEFAULT_MAX_LEN` (1024 by default).

Sources: [pyalgotrade/dataseries/__init__.py:29-37](), [pyalgotrade/dataseries/__init__.py:91-95](), [testcases/dataseries_test.py:98-105]()

## Date and Time Handling

PyAlgoTrade provides utilities for working with datetimes:

1. **Timezone localization** - Convert naive datetimes to timezone-aware ones
2. **UTC conversion** - Convert datetimes to UTC for standardization
3. **Timestamp conversion** - Convert between datetime objects and Unix timestamps

```python
from pyalgotrade.utils import dt
import pytz

# Localize a datetime to a timezone
nyDateTime = dt.localize(datetime, pytz.timezone("US/Eastern"))

# Convert to UTC
utcDateTime = dt.as_utc(nyDateTime)
```

Sources: [pyalgotrade/utils/dt.py:25-67]()

## Integration with Technical Indicators

Data series integrate seamlessly with technical indicators, which take data series as inputs and produce new data series as outputs.

```mermaid
flowchart LR
    A["Bar Feed"] --> B["Data Series"]
    B --> C["Technical Indicator"]
    C --> D["New Data Series"]
    D --> E["Strategy Decision"]
```

Sources: [testcases/technical_ma_test.py:39-152](), [testcases/technical_stoch_test.py:40-95]()

---

# Page: Bar Feeds and Data Sources

# Bar Feeds and Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/tools.rst](doc/tools.rst)
- [pyalgotrade/bar.py](pyalgotrade/bar.py)
- [pyalgotrade/barfeed/__init__.py](pyalgotrade/barfeed/__init__.py)
- [pyalgotrade/barfeed/csvfeed.py](pyalgotrade/barfeed/csvfeed.py)
- [pyalgotrade/barfeed/googlefeed.py](pyalgotrade/barfeed/googlefeed.py)
- [pyalgotrade/barfeed/membf.py](pyalgotrade/barfeed/membf.py)
- [pyalgotrade/barfeed/ninjatraderfeed.py](pyalgotrade/barfeed/ninjatraderfeed.py)
- [pyalgotrade/barfeed/quandlfeed.py](pyalgotrade/barfeed/quandlfeed.py)
- [pyalgotrade/barfeed/resampled.py](pyalgotrade/barfeed/resampled.py)
- [pyalgotrade/barfeed/sqlitefeed.py](pyalgotrade/barfeed/sqlitefeed.py)
- [pyalgotrade/barfeed/yahoofeed.py](pyalgotrade/barfeed/yahoofeed.py)
- [pyalgotrade/dataseries/bards.py](pyalgotrade/dataseries/bards.py)
- [pyalgotrade/eventprofiler.py](pyalgotrade/eventprofiler.py)
- [pyalgotrade/feed/__init__.py](pyalgotrade/feed/__init__.py)
- [pyalgotrade/feed/memfeed.py](pyalgotrade/feed/memfeed.py)
- [pyalgotrade/tools/quandl.py](pyalgotrade/tools/quandl.py)
- [pyalgotrade/utils/csvutils.py](pyalgotrade/utils/csvutils.py)
- [pyalgotrade/utils/dt.py](pyalgotrade/utils/dt.py)
- [testcases/data/orcl-2010-googlefinance-malformed.csv](testcases/data/orcl-2010-googlefinance-malformed.csv)
- [testcases/data/orcl-2010-googlefinance.csv](testcases/data/orcl-2010-googlefinance.csv)
- [testcases/google_test.py](testcases/google_test.py)
- [testcases/quandl_test.py](testcases/quandl_test.py)

</details>



This page documents the bar feed subsystem in PyAlgoTrade, which is responsible for providing market data to trading strategies. Bar feeds serve as the conduit between data sources (such as CSV files, online providers, or databases) and the trading strategies that consume this data. For information about how DataSeries work with this data, see [Data Series and Resampling](#3.2).

## Bar Feed Architecture

PyAlgoTrade uses an event-driven model for feeding market data into strategies. Bar feeds are responsible for reading data from various sources, converting it into a standardized format (bars), and dispatching events as new data becomes available.

### Class Hierarchy

```mermaid
classDiagram
    class "BaseFeed" {
        +getNextValuesAndUpdateDS()
        +dispatch()
        +reset()
        +getKeys()
    }
    
    class "BaseBarFeed" {
        +getFrequency()
        +getCurrentBars()
        +getLastBar(instrument)
        +getDataSeries(instrument)
        +registerInstrument(instrument)
        #abstract getCurrentDateTime()
        #abstract barsHaveAdjClose()
        #abstract getNextBars()
    }
    
    class "MemBarFeed" {
        +addBarsFromSequence(instrument, bars)
        +loadAll()
    }
    
    class "CSVBarFeed" {
        +addBarsFromCSV(instrument, path, rowParser)
        +setBarFilter(barFilter)
    }
    
    class "YahooFeed" {
        +addBarsFromCSV(instrument, path, timezone)
        +barsHaveAdjClose()
    }
    
    class "GoogleFeed" {
        +addBarsFromCSV(instrument, path, timezone)
        +barsHaveAdjClose()
    }
    
    class "QuandlFeed" {
        +addBarsFromCSV(instrument, path, timezone)
        +barsHaveAdjClose()
    }
    
    class "SQLiteFeed" {
        +loadBars(instrument, timezone, fromDateTime, toDateTime)
        +getDatabase()
    }
    
    BaseFeed <|-- BaseBarFeed
    BaseBarFeed <|-- MemBarFeed
    BaseBarFeed <|-- CSVBarFeed
    CSVBarFeed <|-- YahooFeed
    CSVBarFeed <|-- GoogleFeed  
    CSVBarFeed <|-- QuandlFeed
    BaseBarFeed <|-- SQLiteFeed
```

Sources: [pyalgotrade/barfeed/__init__.py:33-153](), [pyalgotrade/barfeed/membf.py:35-116](), [pyalgotrade/barfeed/csvfeed.py:92-119](), [pyalgotrade/barfeed/yahoofeed.py:89-152](), [pyalgotrade/barfeed/googlefeed.py:98-150](), [pyalgotrade/barfeed/quandlfeed.py:25-52](), [pyalgotrade/barfeed/sqlitefeed.py:142-157]()

### Data Flow

The following diagram illustrates how data flows from data sources through bar feeds to strategies:

```mermaid
flowchart LR
    subgraph "Data Sources"
        CSV["CSV Files"]
        Yahoo["Yahoo Finance"]
        Google["Google Finance"]
        Quandl["Quandl API"]
        SQLite["SQLite Database"]
        Custom["Custom Data"]
    end
    
    subgraph "BarFeed System"
        CSVFeed["CSVFeed"]
        YahooFeed["YahooFeed"]
        GoogleFeed["GoogleFeed"]
        QuandlFeed["QuandlFeed"]
        SQLiteFeed["SQLiteFeed"]
        MemFeed["MemFeed"]
        
        CSV --> CSVFeed
        Yahoo --> YahooFeed
        Google --> GoogleFeed
        Quandl --> QuandlFeed
        SQLite --> SQLiteFeed
        Custom --> MemFeed
    end
    
    subgraph "Core System"
        BarDataSeries["BarDataSeries"]
        Strategy["Strategy"]
        
        CSVFeed --> BarDataSeries
        YahooFeed --> BarDataSeries
        GoogleFeed --> BarDataSeries
        QuandlFeed --> BarDataSeries
        SQLiteFeed --> BarDataSeries
        MemFeed --> BarDataSeries
        
        BarDataSeries --> Strategy
    end
    
    subgraph "Utilities"
        RowParser["RowParser"]
        BarFilter["BarFilter"]
        
        RowParser --> CSVFeed
        BarFilter --> CSVFeed
    end
```

Sources: [pyalgotrade/barfeed/__init__.py:33-153](), [pyalgotrade/barfeed/csvfeed.py:33-46](), [pyalgotrade/dataseries/bards.py:26-112]()

## Bar Data Structure

Bars in PyAlgoTrade represent OHLCV (Open, High, Low, Close, Volume) market data for a specific instrument at a specific point in time.

### Bar Components

```mermaid
classDiagram
    class "Bar" {
        <<abstract>>
        +getDateTime()
        +getOpen()
        +getHigh()
        +getLow()
        +getClose()
        +getVolume()
        +getAdjClose()
        +getFrequency()
        +getPrice()
        +getTypicalPrice()
        +getExtraColumns()
    }
    
    class "BasicBar" {
        +setUseAdjustedValue(useAdjusted)
        +getUseAdjValue()
        +BasicBar(dateTime, open_, high, low, close, volume, adjClose, frequency, extra={})
    }
    
    class "Bars" {
        +getInstruments()
        +getDateTime()
        +getBar(instrument)
        +__getitem__(instrument)
    }
    
    Bar <|-- BasicBar
```

Sources: [pyalgotrade/bar.py:50-114](), [pyalgotrade/bar.py:119-242](), [pyalgotrade/bar.py:245-304]()

### Frequency

Bars can represent different time periods, defined by the `Frequency` enum:

| Frequency Constant | Value | Description |
|--------------------|-------|-------------|
| `Frequency.TRADE`  | -1    | Represents a single trade |
| `Frequency.SECOND` | 1     | 1 second bars |
| `Frequency.MINUTE` | 60    | 1 minute bars |
| `Frequency.HOUR`   | 3600  | 1 hour bars |
| `Frequency.DAY`    | 86400 | 1 day bars |
| `Frequency.WEEK`   | 604800| 1 week bars |
| `Frequency.MONTH`  | 2678400| 1 month bars (approx.) |

Sources: [pyalgotrade/bar.py:26-46]()

## Built-in Data Sources

PyAlgoTrade includes several built-in data source implementations to load market data from various providers.

### CSV Bar Feeds

The most versatile data source is the CSV-based feed, which can load data from files with configurable formats:

```mermaid
flowchart TD
    subgraph "CSV Files"
        GenericCSV["Generic CSV File"]
        YahooCSV["Yahoo Finance CSV"]
        GoogleCSV["Google Finance CSV"]
        QuandlCSV["Quandl CSV"]
        CustomCSV["Custom Format CSV"]
    end
    
    subgraph "Row Parsers"
        GenericParser["GenericRowParser"]
        YahooParser["YahooRowParser"]
        GoogleParser["GoogleRowParser"]
        QuandlParser["QuandlRowParser"]
        CustomParser["Custom RowParser"]
    end
    
    subgraph "Feed Classes"
        GenericBarFeed["GenericBarFeed"]
        YahooFeed["YahooFeed"]
        GoogleFeed["GoogleFeed"]
        QuandlFeed["QuandlFeed"]
    end
    
    GenericCSV --> GenericParser --> GenericBarFeed
    YahooCSV --> YahooParser --> YahooFeed
    GoogleCSV --> GoogleParser --> GoogleFeed
    QuandlCSV --> QuandlParser --> QuandlFeed
    CustomCSV --> CustomParser
```

Sources: [pyalgotrade/barfeed/csvfeed.py:33-46](), [pyalgotrade/barfeed/csvfeed.py:142-202](), [pyalgotrade/barfeed/yahoofeed.py:49-86](), [pyalgotrade/barfeed/googlefeed.py:58-96]()

The `GenericBarFeed` is the most flexible and can be configured to work with most CSV formats by mapping column names:

```python
feed = GenericBarFeed(frequency=bar.Frequency.DAY)
feed.setColumnName("datetime", "Date")
feed.setColumnName("open", "Open Price")
feed.setColumnName("high", "High Price")
feed.setColumnName("low", "Low Price")
feed.setColumnName("close", "Close Price")
feed.setColumnName("volume", "Volume")
feed.setColumnName("adj_close", "Adjusted Close")
feed.addBarsFromCSV("instrument_symbol", "path/to/file.csv")
```

Sources: [pyalgotrade/barfeed/csvfeed.py:205-299]()

### Yahoo Finance

The `YahooFeed` class is specialized for loading data from Yahoo Finance CSV files:

```python
feed = YahooFeed()
feed.addBarsFromCSV("aapl", "aapl-yahoo.csv")
```

The Yahoo Finance format requires the following columns:
- Date (YYYY-MM-DD)
- Open
- High
- Low
- Close
- Volume
- Adj Close

Sources: [pyalgotrade/barfeed/yahoofeed.py:89-152]()

### Google Finance

The `GoogleFeed` class is specialized for loading data from Google Finance CSV files:

```python
feed = GoogleFeed()
feed.addBarsFromCSV("orcl", "orcl-google.csv")
```

The Google Finance format requires the following columns:
- Date (D-MMM-YY, e.g., 3-Dec-05)
- Open
- High
- Low
- Close
- Volume

Sources: [pyalgotrade/barfeed/googlefeed.py:98-150]()

### Quandl

The `QuandlFeed` class works with data from Quandl. PyAlgoTrade also provides tools to download data directly from Quandl:

```python
from pyalgotrade.tools import quandl

# Download data
quandl.download_daily_bars("WIKI", "AAPL", 2020, "aapl-2020.csv", authToken="YOUR_API_KEY")

# Create feed
feed = QuandlFeed()
feed.addBarsFromCSV("aapl", "aapl-2020.csv")
```

Alternatively, you can use the convenience function to build the feed directly:

```python
from pyalgotrade.tools import quandl

feed = quandl.build_feed("WIKI", ["AAPL", "MSFT"], 2020, 2020, "data_directory", authToken="YOUR_API_KEY")
```

Sources: [pyalgotrade/barfeed/quandlfeed.py:25-52](), [pyalgotrade/tools/quandl.py:36-204]()

### SQLite

The `SQLiteFeed` allows loading bar data from an SQLite database:

```python
feed = SQLiteFeed("database.sqlite", bar.Frequency.DAY)
feed.loadBars("aapl", timezone=pytz.UTC, fromDateTime=datetime.datetime(2020, 1, 1))
```

This is particularly useful for applications that need to store and retrieve historical data efficiently.

Sources: [pyalgotrade/barfeed/sqlitefeed.py:142-157](), [pyalgotrade/barfeed/sqlitefeed.py:36-139]()

## Using Bar Feeds in Strategies

Bar feeds are integrated with strategies through the event-driven architecture of PyAlgoTrade.

### Basic Usage

```mermaid
sequenceDiagram
    participant Feed as BarFeed
    participant Strategy
    participant DataSeries
    
    Feed->>Feed: Load data
    Feed->>Strategy: Start
    
    loop Until EOF
        Feed->>Feed: getNextBars()
        Feed->>DataSeries: Update data series
        Feed->>Strategy: onBars(bars)
        Strategy->>DataSeries: Get data for analysis
        Strategy->>Strategy: Make trading decisions
    end
```

Sources: [pyalgotrade/barfeed/__init__.py:33-153](), [pyalgotrade/feed/__init__.py:37-120]()

### Loading Data

To use a bar feed in a strategy, you first load the data and then pass the feed to the strategy:

```python
# Create a feed
feed = YahooFeed()
feed.addBarsFromCSV("aapl", "aapl-yahoo.csv")

# Create and run a strategy
strategy = MyStrategy(feed)
strategy.run()
```

### Accessing Bars and Data Series

Within a strategy, bars can be accessed in several ways:

```python
# In the onBars method of a Strategy
def onBars(self, bars):
    # Get the latest bar for a specific instrument
    bar = bars["aapl"]
    
    # Get the close price
    closePrice = bar.getClose()
    
    # Get access to the data series for an instrument
    aapl_ds = self.getFeed().getDataSeries("aapl")
    
    # Get specific price series
    closes = aapl_ds.getCloseDataSeries()
    opens = aapl_ds.getOpenDataSeries()
    
    # Use adjusted values if needed
    self.getFeed().setUseAdjustedValues(True)
```

Sources: [pyalgotrade/barfeed/__init__.py:114-149](), [pyalgotrade/dataseries/bards.py:26-112]()

## Advanced Features

### Bar Filters

Bar filters allow you to selectively include or exclude bars based on custom criteria:

```python
# Create a date range filter
dateFilter = DateRangeFilter(
    fromDate=datetime.datetime(2020, 1, 1),
    toDate=datetime.datetime(2020, 12, 31)
)

# Apply the filter to the feed
feed = YahooFeed()
feed.setBarFilter(dateFilter)
feed.addBarsFromCSV("aapl", "aapl-yahoo.csv")
```

PyAlgoTrade includes built-in filters such as:
- `DateRangeFilter` - Filter bars by date range
- `USEquitiesRTH` - Filter for US Regular Trading Hours (9:30-16:00 ET, Monday-Friday)

You can create custom filters by subclassing `BarFilter` and implementing the `includeBar` method.

Sources: [pyalgotrade/barfeed/csvfeed.py:44-89]()

### Custom Row Parsers

For CSV files with unique formats, you can create custom parsers:

```python
class MyCustomRowParser(csvfeed.RowParser):
    def __init__(self, frequency):
        self.__frequency = frequency
        
    def getFieldNames(self):
        return ["DateTime", "Open", "High", "Low", "Close", "Volume"]
        
    def getDelimiter(self):
        return ","
        
    def parseBar(self, csvRowDict):
        dateTime = parse_my_date_format(csvRowDict["DateTime"])
        open_ = float(csvRowDict["Open"])
        high = float(csvRowDict["High"])
        low = float(csvRowDict["Low"])
        close = float(csvRowDict["Close"])
        volume = float(csvRowDict["Volume"])
        
        return bar.BasicBar(dateTime, open_, high, low, close, volume, None, self.__frequency)
```

Sources: [pyalgotrade/barfeed/csvfeed.py:33-46](), [pyalgotrade/barfeed/yahoofeed.py:49-86](), [pyalgotrade/barfeed/googlefeed.py:58-96]()

### Resampling Bar Feeds

PyAlgoTrade provides a `ResampledBarFeed` to convert bars from one frequency to another (e.g., from minute to daily):

```python
# Create a minute bar feed
minuteFeed = YahooFeed(frequency=bar.Frequency.MINUTE)
minuteFeed.addBarsFromCSV("aapl", "aapl-minute.csv")

# Resample to daily bars
dailyFeed = ResampledBarFeed(minuteFeed, bar.Frequency.DAY)
```

This is useful for multi-timeframe analysis or reducing the amount of data processed.

Sources: [pyalgotrade/barfeed/resampled.py:52-119]()

### In-memory Bar Feeds

For testing or algorithmic data generation, the `MemBarFeed` class allows you to create bar feeds programmatically:

```python
# Create an in-memory feed
feed = membf.BarFeed(bar.Frequency.DAY)

# Create some bars
bars = [
    bar.BasicBar(datetime.datetime(2020, 1, 1), 100, 105, 99, 103, 10000, None, bar.Frequency.DAY),
    bar.BasicBar(datetime.datetime(2020, 1, 2), 103, 107, 102, 105, 15000, None, bar.Frequency.DAY)
]

# Add the bars
feed.addBarsFromSequence("aapl", bars)
```

Sources: [pyalgotrade/barfeed/membf.py:35-116]()

## Working with Adjusted Values

Financial data often includes adjusted prices that account for stock splits, dividends, and other corporate actions. PyAlgoTrade provides methods to work with both raw and adjusted values:

```python
# Set the feed to use adjusted values
feed.setUseAdjustedValues(True)

# In a strategy, access a bar
def onBars(self, bars):
    bar = bars["aapl"]
    
    # Get adjusted close
    adjClose = bar.getAdjClose()
    
    # Get close price (adjusted if feed is set to use adjusted values)
    price = bar.getPrice()
    
    # Explicitly get raw or adjusted values
    rawOpen = bar.getOpen(adjusted=False)
    adjOpen = bar.getOpen(adjusted=True)
```

Sources: [pyalgotrade/bar.py:183-240](), [pyalgotrade/barfeed/__init__.py:59-66]()

The decision to use adjusted values should be made based on the strategy being implemented and the accuracy needed for historical analysis.

---

# Page: Data Series and Resampling

# Data Series and Resampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyalgotrade/dataseries/__init__.py](pyalgotrade/dataseries/__init__.py)
- [pyalgotrade/dataseries/resampled.py](pyalgotrade/dataseries/resampled.py)
- [pyalgotrade/feed/csvfeed.py](pyalgotrade/feed/csvfeed.py)
- [pyalgotrade/resamplebase.py](pyalgotrade/resamplebase.py)
- [pyalgotrade/tools/resample.py](pyalgotrade/tools/resample.py)
- [testcases/dataseries_test.py](testcases/dataseries_test.py)
- [testcases/dbfeed_test.py](testcases/dbfeed_test.py)
- [testcases/memfeed_test.py](testcases/memfeed_test.py)
- [testcases/resample_test.py](testcases/resample_test.py)
- [testcases/talib_test.py](testcases/talib_test.py)
- [testcases/technical_bollinger_test.py](testcases/technical_bollinger_test.py)
- [testcases/technical_ma_test.py](testcases/technical_ma_test.py)
- [testcases/technical_stoch_test.py](testcases/technical_stoch_test.py)
- [testcases/technical_vwap_test.py](testcases/technical_vwap_test.py)

</details>



## Purpose and Scope

This document explains PyAlgoTrade's DataSeries subsystem and time series resampling capabilities. It covers the core data container classes for sequential financial data and how to transform time series data from one frequency to another (e.g., converting minute data to hourly data). For information about data sources and feeds, see [Bar Feeds and Data Sources](#3.1).

## DataSeries Overview

The DataSeries subsystem provides the foundation for managing sequential financial data in PyAlgoTrade. It serves as an abstraction for any time series data that trading strategies might use, such as price information, technical indicators, or custom values.

```mermaid
classDiagram
    class DataSeries {
        +__len__()
        +__getitem__(key)
        +getValueAbsolute(pos)
        +getDateTimes()
    }
    
    class SequenceDataSeries {
        -__values
        -__dateTimes
        +append(value)
        +appendWithDateTime(dateTime, value)
        +setMaxLen(maxLen)
        +getNewValueEvent()
    }
    
    class BarDataSeries {
        +getOpenDataSeries()
        +getHighDataSeries()
        +getLowDataSeries()
        +getCloseDataSeries()
        +getVolumeDataSeries()
        +getAdjCloseDataSeries()
        +getPriceDataSeries()
    }
    
    DataSeries <|-- SequenceDataSeries
    SequenceDataSeries <|-- BarDataSeries
    
    class ResampledDataSeries {
        -__aggfun
        +buildGrouper()
        +pushLast()
        +checkNow(dateTime)
    }
    
    class ResampledBarDataSeries {
        +buildGrouper()
        +pushLast()
        +checkNow(dateTime)
    }
    
    SequenceDataSeries <|-- ResampledDataSeries
    BarDataSeries <|-- ResampledBarDataSeries
```

Sources: [pyalgotrade/dataseries/__init__.py:42-77](), [pyalgotrade/dataseries/__init__.py:80-147](), [pyalgotrade/dataseries/resampled.py:151-158](), [pyalgotrade/dataseries/resampled.py:111-148]()

## Core DataSeries Classes

### Base DataSeries

The `DataSeries` class is an abstract base class that defines the interface for all data series in PyAlgoTrade. It provides essential methods for accessing time series data:

- Length operations (`__len__`)
- Indexing and slicing (`__getitem__`)
- Access to datetime information (`getDateTimes`)

DataSeries objects support both positive and negative indices, with negative indices counting from the end of the series. They also support Python-style slicing operations.

```python
# Example usage:
dataSeriesValue = dataSeries[0]       # First element
lastValue = dataSeries[-1]            # Last element
sliceValues = dataSeries[2:5]         # Elements at indices 2, 3, 4
recentValues = dataSeries[-3:]        # Last three elements
```

Sources: [pyalgotrade/dataseries/__init__.py:42-77](), [testcases/dataseries_test.py:55-64]()

### SequenceDataSeries

The `SequenceDataSeries` is a concrete implementation of `DataSeries` that stores values in memory as a sequence. Key features include:

- Bounded or unbounded length (controlled by `maxLen` parameter)
- Event emission on new values
- Support for appending values with or without datetime information

When a bounded `SequenceDataSeries` reaches its maximum length, adding new values causes the oldest values to be discarded.

Sources: [pyalgotrade/dataseries/__init__.py:80-147](), [testcases/dataseries_test.py:97-104]()

### BarDataSeries

The `BarDataSeries` extends `SequenceDataSeries` to specifically handle OHLCV (Open, High, Low, Close, Volume) bar data. It provides specialized access methods for each component of the bar data:

- `getOpenDataSeries()`
- `getHighDataSeries()`
- `getLowDataSeries()`
- `getCloseDataSeries()`
- `getVolumeDataSeries()`
- `getAdjCloseDataSeries()`
- `getPriceDataSeries()` (alias for `getCloseDataSeries()`)

Sources: [testcases/dataseries_test.py:146-215]()

## Working with DataSeries

### Creating Data Series

```python
# Creating a basic sequence data series
ds = dataseries.SequenceDataSeries()

# Creating a bounded sequence data series (limited to 100 elements)
boundedDs = dataseries.SequenceDataSeries(maxLen=100)

# Creating a bar data series
barDs = bards.BarDataSeries()
```

### Adding Data to Series

```python
# Adding values to a sequence data series
ds.append(10)
ds.append(20)

# Adding values with datetime information
now = datetime.datetime.now()
ds.appendWithDateTime(now, 30)
ds.appendWithDateTime(now + datetime.timedelta(seconds=1), 40)

# Adding a bar to a bar data series
barDs.append(bar.BasicBar(
    datetime.datetime.now(),  # DateTime
    10.5,                    # Open
    11.3,                    # High
    10.2,                    # Low
    11.0,                    # Close
    1000,                    # Volume
    11.0,                    # Adj Close
    bar.Frequency.DAY        # Frequency
))
```

### Events and Notifications

Data series emit events when new values are added, which can be used to trigger calculations or other actions:

```python
def onNewValue(dataSeries, dateTime, value):
    print(f"New value: {value} at {dateTime}")

# Subscribe to the event
ds.getNewValueEvent().subscribe(onNewValue)
```

Sources: [pyalgotrade/dataseries/__init__.py:112-117](), [pyalgotrade/dataseries/__init__.py:125-144]()

## Time Series Resampling

Resampling is the process of converting time series data from one frequency to another. PyAlgoTrade provides robust support for resampling through dedicated classes and utilities.

```mermaid
flowchart TD
    A["Original Data Series
    (e.g., minute data)"] --> B["Resampler
    (DSResampler)"]
    
    B --> C["Time Range
    Determination"]
    C --> D["Grouping
    Values"]
    D --> E["Aggregation
    Function"]
    E --> F["Resampled Data Series
    (e.g., hourly data)"]
    
    G["Time Ranges"] --> |"used by"| C
    G --> G1["IntraDayRange"]
    G --> G2["DayRange"]
    G --> G3["MonthRange"]
    
    H["Groupers"] --> |"used by"| D
    H --> H1["BarGrouper"]
    H --> H2["AggFunGrouper"]
```

Sources: [pyalgotrade/dataseries/resampled.py:27-38](), [pyalgotrade/dataseries/resampled.py:40-67](), [pyalgotrade/resamplebase.py:142-159]()

### Resampling Classes

PyAlgoTrade provides two main classes for resampling:

1. **ResampledDataSeries**: For resampling generic numerical data series with a custom aggregation function
2. **ResampledBarDataSeries**: For resampling OHLCV bar data

```python
# Resampling a data series (e.g., summing values)
resampledDS = resampled_ds.ResampledDataSeries(
    originalDS,            # Original data series
    bar.Frequency.HOUR,    # Target frequency
    sum                    # Aggregation function
)

# Resampling a bar data series
resampledBarDS = resampled_ds.ResampledBarDataSeries(
    barDS,                 # Original bar data series
    bar.Frequency.HOUR     # Target frequency
)
```

Sources: [pyalgotrade/dataseries/resampled.py:151-158](), [pyalgotrade/dataseries/resampled.py:111-148](), [testcases/resample_test.py:166-169]()

### Supported Frequencies

PyAlgoTrade supports the following resampling frequencies:

| Frequency Constant | Value (seconds) | Description |
|-------------------|----------------|-------------|
| Frequency.SECOND | 1 | One second |
| Frequency.MINUTE | 60 | One minute |
| Frequency.HOUR | 3600 | One hour |
| Frequency.DAY | 86400 | One day |
| Frequency.WEEK | 604800 | One week |
| Frequency.MONTH | 2592000 | Approximately one month |

Custom intraday frequencies (like 5-minute or 15-minute bars) can be specified directly as integer values representing seconds.

Sources: [pyalgotrade/resamplebase.py:111-139](), [testcases/resample_test.py:57-72]()

### Resampling Process

The resampling process involves these steps:

1. **Time Range Determination**: Identifying which time bucket a value belongs to
2. **Grouping**: Collecting values that belong to the same time range
3. **Aggregation**: Combining the grouped values into a single value

For bar data, the resampling process:
- Uses the first bar's open price as the resampled open
- Takes the highest high as the resampled high
- Takes the lowest low as the resampled low
- Uses the last bar's close as the resampled close
- Sums the volume across all bars

Sources: [pyalgotrade/dataseries/resampled.py:70-109](), [pyalgotrade/resamplebase.py:26-139]()

### Real-time vs. Historical Resampling

PyAlgoTrade supports both historical and real-time resampling:

- **Historical resampling**: Processing all data at once after it's loaded
- **Real-time resampling**: Updating resampled values as new data arrives

For real-time resampling, the `checkNow()` method can be used to force a check for completed bars:

```python
# Force a check for completed bars
resampledBarDS.checkNow(datetime.datetime.now())
```

The `pushLast()` method can be used to manually push the last grouping as a bar, which is useful at the end of processing:

```python
# Push the last grouping as a bar
resampledBarDS.pushLast()
```

Sources: [pyalgotrade/dataseries/resampled.py:98-108](), [testcases/resample_test.py:198-213]()

## Resampling to CSV

PyAlgoTrade provides a utility for resampling a bar feed directly to a CSV file:

```python
from pyalgotrade.tools import resample

# Resample a bar feed to hourly data and save to CSV
resample.resample_to_csv(
    barFeed,                # The original bar feed
    bar.Frequency.HOUR,     # Target frequency
    "resampled_data.csv"    # Output file
)
```

The resulting CSV file follows this format:
```
Date Time,Open,High,Low,Close,Volume,Adj Close
2013-01-01 00:00:00,13.51,13.56,13.51,13.56,273.88,13.51
```

Sources: [pyalgotrade/tools/resample.py:82-108](), [testcases/resample_test.py:217-276]()

## Time Range Handling

PyAlgoTrade manages time ranges for resampling through three specialized classes:

1. **IntraDayRange**: For frequencies less than a day (seconds, minutes, hours)
2. **DayRange**: For daily data
3. **MonthRange**: For monthly data

Each range class implements methods to:
- Determine if a datetime belongs to the range (`belongs()`)
- Get the beginning of the range (`getBeginning()`)
- Get the end of the range (`getEnding()`)

Sources: [pyalgotrade/resamplebase.py:27-109](), [testcases/resample_test.py:40-161]()

## Alignment of Multiple Data Series

PyAlgoTrade provides functionality to align multiple data series based on their datetime values using the `datetime_aligned` function. This is useful when you need to ensure that operations between multiple data series only use values that share the same datetime.

```python
from pyalgotrade.dataseries import aligned

# Create two aligned data series
ds1 = dataseries.SequenceDataSeries()
ds2 = dataseries.SequenceDataSeries()
alignedDS1, alignedDS2 = aligned.datetime_aligned(ds1, ds2)
```

The aligned data series will only contain values where both original series have entries with matching datetimes.

Sources: [testcases/dataseries_test.py:218-378]()

## Usage Examples

### Creating and Resampling a Bar Data Series

```python
from pyalgotrade import bar
from pyalgotrade.dataseries import bards
from pyalgotrade.dataseries import resampled

# Create a bar data series with minute data
minuteBarDS = bards.BarDataSeries()

# Add minute bars
# ... (code to add bars)

# Resample to 5-minute bars
fiveMinuteBarDS = resampled.ResampledBarDataSeries(
    minuteBarDS,     # Original data series
    5 * 60           # 5 minutes in seconds
)

# Resample to hourly bars
hourlyBarDS = resampled.ResampledBarDataSeries(
    minuteBarDS,
    bar.Frequency.HOUR
)

# Resample to daily bars
dailyBarDS = resampled.ResampledBarDataSeries(
    minuteBarDS,
    bar.Frequency.DAY
)
```

### Custom Aggregation with ResampledDataSeries

```python
from pyalgotrade.dataseries import resampled
import numpy as np

# Create a resampled data series that calculates the average
def average(values):
    return sum(values) / float(len(values))

# Resample close prices to 5-minute average
avgCloseDS = resampled.ResampledDataSeries(
    barDS.getCloseDataSeries(),  # Original close prices
    5 * 60,                      # 5 minutes in seconds
    average                      # Custom aggregation function
)

# Resample close prices to hourly standard deviation
def stdev(values):
    return np.std(values)

stdevCloseDS = resampled.ResampledDataSeries(
    barDS.getCloseDataSeries(),
    bar.Frequency.HOUR,
    stdev
)
```

Sources: [testcases/resample_test.py:166-197]()

## Default Settings and Behaviors

- The default maximum length for data series is 1024 elements (`DEFAULT_MAX_LEN`)
- Bounded data series discard the oldest values when new values are added beyond the maximum length
- When appending values with datetime information, the datetime must be greater than the last one in the series
- Resampled data series emit events when new resampled values are created

Sources: [pyalgotrade/dataseries/__init__.py:29](), [testcases/dataseries_test.py:410-426]()

---

# Page: Technical Indicators

# Technical Indicators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyalgotrade/dataseries/__init__.py](pyalgotrade/dataseries/__init__.py)
- [pyalgotrade/feed/csvfeed.py](pyalgotrade/feed/csvfeed.py)
- [pyalgotrade/observer.py](pyalgotrade/observer.py)
- [pyalgotrade/technical/__init__.py](pyalgotrade/technical/__init__.py)
- [pyalgotrade/technical/highlow.py](pyalgotrade/technical/highlow.py)
- [pyalgotrade/technical/ma.py](pyalgotrade/technical/ma.py)
- [pyalgotrade/technical/rsi.py](pyalgotrade/technical/rsi.py)
- [pyalgotrade/technical/stats.py](pyalgotrade/technical/stats.py)
- [pyalgotrade/technical/stoch.py](pyalgotrade/technical/stoch.py)
- [pyalgotrade/technical/vwap.py](pyalgotrade/technical/vwap.py)
- [testcases/dataseries_test.py](testcases/dataseries_test.py)
- [testcases/dbfeed_test.py](testcases/dbfeed_test.py)
- [testcases/memfeed_test.py](testcases/memfeed_test.py)
- [testcases/observer_test.py](testcases/observer_test.py)
- [testcases/talib_test.py](testcases/talib_test.py)
- [testcases/technical_atr_test.py](testcases/technical_atr_test.py)
- [testcases/technical_bollinger_test.py](testcases/technical_bollinger_test.py)
- [testcases/technical_ma_test.py](testcases/technical_ma_test.py)
- [testcases/technical_rsi_test.py](testcases/technical_rsi_test.py)
- [testcases/technical_stats_test.py](testcases/technical_stats_test.py)
- [testcases/technical_stoch_test.py](testcases/technical_stoch_test.py)
- [testcases/technical_test.py](testcases/technical_test.py)
- [testcases/technical_vwap_test.py](testcases/technical_vwap_test.py)

</details>



## Overview

The Technical Indicators module in PyAlgoTrade provides a comprehensive set of financial indicators for algorithmic trading strategies. This document covers the architecture, available indicators, and usage patterns for incorporating technical analysis into your trading strategies.

This page focuses specifically on the indicators themselves and their implementation. For information about data management that feeds these indicators, see [Data Management](#3).

Sources: [pyalgotrade/technical/__init__.py:17-98]()

## Core Architecture

Technical indicators in PyAlgoTrade are built on an event-driven architecture that efficiently processes time series data. Indicators recalculate only when new values arrive, making the system performant even with large datasets.

### Event-Based Indicator Model

```mermaid
classDiagram
    class EventWindow {
        +getValues()
        +getWindowSize()
        +windowFull()
        +onNewValue(dateTime, value)
        +getValue()
    }
    
    class EventBasedFilter {
        +getDataSeries()
        +getEventWindow()
    }
    
    class DataSeries {
        +getValueAbsolute(pos)
        +getDateTimes()
        +getNewValueEvent()
    }
    
    class SequenceDataSeries {
        +append(value)
        +appendWithDateTime(dateTime, value)
    }
    
    class TechnicalIndicator {
        +getValue()
        +getDateTimes()
    }
    
    DataSeries <|-- SequenceDataSeries
    EventBasedFilter --|> TechnicalIndicator
    EventBasedFilter o-- DataSeries : filters
    EventBasedFilter o-- EventWindow : uses
    EventWindow --> EventWindow : calculates
```

The diagram illustrates how technical indicators connect to data sources. When new values are added to a `DataSeries`, events propagate to the indicators through the `EventBasedFilter` class, which uses an `EventWindow` to perform calculations over a sliding window of values.

Sources: [pyalgotrade/technical/__init__.py:25-98](), [pyalgotrade/dataseries/__init__.py:40-147]()

### Indicator Calculation Flow

```mermaid
sequenceDiagram
    participant DataSeries
    participant EventBasedFilter
    participant EventWindow
    
    DataSeries->>DataSeries: appendWithDateTime(dateTime, value)
    activate DataSeries
    DataSeries->>EventBasedFilter: onNewValue(dateTime, value)
    activate EventBasedFilter
    EventBasedFilter->>EventWindow: onNewValue(dateTime, value)
    activate EventWindow
    EventWindow->>EventWindow: Recalculate
    EventWindow-->>EventBasedFilter: getValue()
    deactivate EventWindow
    EventBasedFilter->>EventBasedFilter: appendWithDateTime(dateTime, newValue)
    deactivate EventBasedFilter
    deactivate DataSeries
```

This sequence shows how a new value propagates through the system, triggering recalculation of the indicator and appending the result to the indicator's own data series.

Sources: [pyalgotrade/technical/__init__.py:66-92](), [pyalgotrade/dataseries/__init__.py:125-144]()

## Available Indicators

PyAlgoTrade includes a wide range of technical indicators, organized into several categories:

### Moving Averages

Moving averages smooth price data to identify trends. PyAlgoTrade provides several types:

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Simple Moving Average | `SMA` | Arithmetic average of prices over a period | `dataSeries`, `period`, `maxLen` |
| Exponential Moving Average | `EMA` | Weighted average giving more importance to recent prices | `dataSeries`, `period`, `maxLen` |
| Weighted Moving Average | `WMA` | Average with custom weights for each price | `dataSeries`, `weights`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import ma
# Create a 20-period Simple Moving Average
sma = ma.SMA(priceDataSeries, 20)
```

Sources: [pyalgotrade/technical/ma.py:25-149](), [testcases/technical_ma_test.py:38-201]()

### Momentum Indicators

Momentum indicators measure the rate of price changes to identify overbought or oversold conditions.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Relative Strength Index | `RSI` | Measures speed and change of price movements (0-100) | `dataSeries`, `period`, `maxLen` |
| Stochastic Oscillator | `StochasticOscillator` | Compares closing price to price range over a period | `barDataSeries`, `period`, `dSMAPeriod`, `useAdjustedValues`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import rsi
# Create a 14-period RSI
rsiIndicator = rsi.RSI(priceDataSeries, 14)
```

Sources: [pyalgotrade/technical/rsi.py:25-126](), [pyalgotrade/technical/stoch.py:20-85](), [testcases/technical_rsi_test.py:27-82](), [testcases/technical_stoch_test.py:32-127]()

### Volatility Indicators

Volatility indicators measure the rate and magnitude of price changes.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Bollinger Bands | `BollingerBands` | Price channels based on standard deviations | `dataSeries`, `period`, `numStdDev`, `maxLen` |
| Average True Range | `ATR` | Measures market volatility | `barDataSeries`, `period`, `useAdjusted`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import bollinger
# Create Bollinger Bands with 2 standard deviations
bBands = bollinger.BollingerBands(priceDataSeries, 20, 2)
```

Sources: [testcases/technical_bollinger_test.py:29-77](), [testcases/technical_atr_test.py:33-72]()

### Volume Indicators

Volume indicators incorporate trading volume to confirm price movements.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Volume Weighted Average Price | `VWAP` | Average price weighted by volume | `barDataSeries`, `period`, `useTypicalPrice`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import vwap
# Create a 5-day VWAP
vwapIndicator = vwap.VWAP(barDataSeries, 5)
```

Sources: [pyalgotrade/technical/vwap.py:20-66](), [testcases/technical_vwap_test.py:29-100]()

### Statistical Indicators

Statistical indicators apply statistical concepts to price data.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| Standard Deviation | `StdDev` | Measures price dispersion | `dataSeries`, `period`, `ddof`, `maxLen` |
| Z-Score | `ZScore` | Measures how many standard deviations a price is from the mean | `dataSeries`, `period`, `ddof`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import stats
# Create a 20-period Standard Deviation
stdDev = stats.StdDev(priceDataSeries, 20)
```

Sources: [pyalgotrade/technical/stats.py:20-89](), [testcases/technical_stats_test.py:29-72]()

### Price Range Indicators

Indicators that track price extremes within a period.

| Indicator | Class | Description | Parameters |
|-----------|-------|-------------|------------|
| High | `High` | Tracks highest price over a period | `dataSeries`, `period`, `maxLen` |
| Low | `Low` | Tracks lowest price over a period | `dataSeries`, `period`, `maxLen` |

Example usage:
```python
from pyalgotrade.technical import highlow
# Track the highest price over 10 periods
highestPrice = highlow.High(priceDataSeries, 10)
```

Sources: [pyalgotrade/technical/highlow.py:20-71]()

## Technical Indicator Hierarchy

```mermaid
graph TD
    subgraph "Base Classes"
        A["EventWindow"] --> B1["SMAEventWindow"]
        A --> B2["EMAEventWindow"]
        A --> B3["WMAEventWindow"]
        A --> B4["RSIEventWindow"]
        A --> B5["SOEventWindow"]
        A --> B6["VWAPEventWindow"]
        A --> B7["StdDevEventWindow"]
        A --> B8["ZScoreEventWindow"]
        A --> B9["HighLowEventWindow"]
    end
    
    subgraph "Filter Classes"
        C["EventBasedFilter"] --> D1["SMA"]
        C --> D2["EMA"]
        C --> D3["WMA"]
        C --> D4["RSI"]
        C --> D5["StochasticOscillator"]
        C --> D6["VWAP"]
        C --> D7["StdDev"]
        C --> D8["ZScore"]
        C --> D9["High/Low"]
        C --> D10["BollingerBands"]
        C --> D11["ATR"]
    end
    
    B1 --> D1
    B2 --> D2
    B3 --> D3
    B4 --> D4
    B5 --> D5
    B6 --> D6
    B7 --> D7
    B8 --> D8
    B9 --> D9
```

The diagram shows the inheritance hierarchy of technical indicators in PyAlgoTrade. All indicators inherit from the `EventBasedFilter` class, which processes events from a `DataSeries`. Each indicator has a corresponding `EventWindow` implementation that defines how values are calculated over a window of data.

Sources: [pyalgotrade/technical/__init__.py:25-98](), [pyalgotrade/technical/ma.py:42-149](), [pyalgotrade/technical/rsi.py:72-126](), [pyalgotrade/technical/stoch.py:37-85](), [pyalgotrade/technical/vwap.py:25-66](), [pyalgotrade/technical/stats.py:24-89](), [pyalgotrade/technical/highlow.py:24-71]()

## Using Technical Indicators

Technical indicators are typically used in a strategy implementation to generate trading signals. Here's how they're commonly integrated:

### Basic Usage Pattern

1. **Create DataSeries**: Obtain a price DataSeries from a BarFeed or create a custom one
2. **Initialize Indicators**: Create the desired technical indicators using the DataSeries
3. **Process Updates**: As new data arrives, indicators automatically update
4. **Generate Signals**: Use indicator values to make trading decisions

```mermaid
flowchart LR
    A["Data Source\n(BarFeed)"] -->|feed| B["BarDataSeries"]
    B -->|input| C["Technical Indicators"]
    C -->|signals| D["Trading Strategy"]
    D -->|orders| E["Broker"]
```

Sources: [pyalgotrade/technical/__init__.py:66-92]()

### Indicator Combination Example

```mermaid
graph TD
    A["PriceDataSeries"] -->|input| B["SMA(20)"]
    A -->|input| C["SMA(50)"]
    B -->|fast MA| D["Crossover Signal"]
    C -->|slow MA| D
    D -->|trade signal| E["Strategy"]
```

This diagram illustrates how multiple indicators can be combined to generate trading signals, in this case using two Simple Moving Averages of different periods to create a crossover signal.

Sources: [pyalgotrade/technical/ma.py:66-80]()

## Performance Considerations

Technical indicators in PyAlgoTrade are designed for efficiency, but there are some considerations for optimal performance:

1. **Memory Usage**: Each indicator maintains its own DataSeries, which can consume memory with large datasets. Use the `maxLen` parameter to limit this.

2. **Calculation Efficiency**: 
   - SMA implements an optimized calculation that avoids recalculating the entire sum for each new value
   - EMA and other indicators use similar optimizations where possible

3. **Bounded Length**: All indicators support a `maxLen` parameter that limits the number of values stored, which is useful for long-running strategies or with limited memory

Sources: [pyalgotrade/technical/ma.py:42-64](), [pyalgotrade/dataseries/__init__.py:103-106](), [testcases/technical_ma_test.py:75-81]()

## Extending with Custom Indicators

PyAlgoTrade makes it straightforward to create custom technical indicators by extending the base classes.

### Creating a Custom Indicator

To create a custom indicator:

1. Create a new `EventWindow` subclass that implements the calculation logic
2. Create an `EventBasedFilter` subclass that uses your custom EventWindow

Example structure for a custom indicator:

```python
# 1. Define the event window with calculation logic
class MyCustomEventWindow(technical.EventWindow):
    def __init__(self, period):
        super(MyCustomEventWindow, self).__init__(period)
        
    def getValue(self):
        # Implement custom calculation here
        return calculated_value

# 2. Define the indicator class
class MyCustomIndicator(technical.EventBasedFilter):
    def __init__(self, dataSeries, period, maxLen=None):
        super(MyCustomIndicator, self).__init__(dataSeries, 
                                               MyCustomEventWindow(period), 
                                               maxLen)
```

Sources: [pyalgotrade/technical/__init__.py:25-98](), [pyalgotrade/technical/ma.py:42-80]()

## TA-Lib Integration

PyAlgoTrade can be integrated with TA-Lib for additional technical indicators not included in the core library.

```python
from pyalgotrade.talibext import indicator

# Create a MACD using TA-Lib
macdLine, signalLine, histogram = indicator.MACD(priceDataSeries, maxLen, 
                                                12, 26, 9)
```

The integration wraps TA-Lib functions to work with PyAlgoTrade's event-driven architecture.

Sources: [testcases/talib_test.py:374-388]()

## Common Patterns and Best Practices

1. **Chain indicators**: Feed one indicator's output as input to another
   ```python
   # EMA of an SMA creates a smoothed moving average
   sma = ma.SMA(priceDataSeries, 10)
   smoothedMA = ma.EMA(sma, 5)
   ```

2. **Combine indicators for robust signals**:
   ```python
   # Using both trend and momentum indicators
   sma = ma.SMA(priceDataSeries, 50)  # Trend
   rsiIndicator = rsi.RSI(priceDataSeries, 14)  # Momentum
   # Generate signal when both align
   ```

3. **Use indicators with complementary information**:
   ```python
   # Bollinger Bands for volatility + RSI for momentum
   bBands = bollinger.BollingerBands(priceDataSeries, 20, 2)
   rsiIndicator = rsi.RSI(priceDataSeries, 14)
   ```

Sources: [pyalgotrade/technical/stoch.py:75-84]()

## Conclusion

Technical indicators are a fundamental component of PyAlgoTrade, providing a flexible and efficient system for technical analysis in algorithmic trading strategies. The event-driven architecture ensures indicators update efficiently as new data arrives, while the object-oriented design makes it easy to combine indicators or create custom ones.

By understanding the technical indicator subsystem, you can leverage PyAlgoTrade's capabilities to implement sophisticated trading strategies based on technical analysis.

---

# Page: Analysis and Optimization

# Analysis and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/marketsession.rst](doc/marketsession.rst)
- [doc/optimizer.rst](doc/optimizer.rst)
- [doc/stratanalyzer.rst](doc/stratanalyzer.rst)
- [pyalgotrade/optimizer/__init__.py](pyalgotrade/optimizer/__init__.py)
- [pyalgotrade/optimizer/base.py](pyalgotrade/optimizer/base.py)
- [pyalgotrade/optimizer/local.py](pyalgotrade/optimizer/local.py)
- [pyalgotrade/optimizer/serialization.py](pyalgotrade/optimizer/serialization.py)
- [pyalgotrade/optimizer/server.py](pyalgotrade/optimizer/server.py)
- [pyalgotrade/optimizer/worker.py](pyalgotrade/optimizer/worker.py)
- [pyalgotrade/optimizer/xmlrpcserver.py](pyalgotrade/optimizer/xmlrpcserver.py)
- [pyalgotrade/stratanalyzer/drawdown.py](pyalgotrade/stratanalyzer/drawdown.py)
- [pyalgotrade/stratanalyzer/returns.py](pyalgotrade/stratanalyzer/returns.py)
- [pyalgotrade/stratanalyzer/sharpe.py](pyalgotrade/stratanalyzer/sharpe.py)
- [pyalgotrade/stratanalyzer/trades.py](pyalgotrade/stratanalyzer/trades.py)
- [testcases/multi_instrument_strategy_test.py](testcases/multi_instrument_strategy_test.py)
- [testcases/returns_analyzer_test.py](testcases/returns_analyzer_test.py)
- [testcases/smacrossover_strategy_test.py](testcases/smacrossover_strategy_test.py)
- [testcases/trades_analyzer_test.py](testcases/trades_analyzer_test.py)
- [testcases/twitter_test.py](testcases/twitter_test.py)

</details>



This page documents PyAlgoTrade's capabilities for analyzing trading strategy performance and optimizing strategy parameters. The analysis features allow for detailed evaluation of strategy performance metrics, while the optimization framework enables systematic parameter tuning to find optimal configurations.

For information about implementing trading strategies, see [Strategies and Positions](#2.1). For technical indicators used in strategies, see [Technical Indicators](#4).

## 1. Strategy Analysis Framework

PyAlgoTrade provides a comprehensive set of strategy analyzers that can be attached to strategy instances to collect and compute various performance metrics during backtesting.

### 1.1 Strategy Analyzer Architecture

The strategy analyzer system follows a modular design pattern, allowing multiple analyzers to be attached to a single strategy.

```mermaid
classDiagram
    class Strategy {
        +attachAnalyzer(analyzer)
        +run()
    }
    
    class StrategyAnalyzer {
        +beforeAttach(strategy)
        +attached(strategy)
        +beforeOnBars(strategy, bars)
    }
    
    class Returns {
        -netReturns: DataSeries
        -cumReturns: DataSeries
        +getReturns()
        +getCumulativeReturns()
    }
    
    class SharpeRatio {
        -returns: list
        +getSharpeRatio(riskFreeRate, annualized)
    }
    
    class DrawDown {
        -maxDD: float
        -longestDDDuration: timedelta
        +getMaxDrawDown()
        +getLongestDrawDownDuration()
    }
    
    class Trades {
        -profits: list
        -losses: list
        +getCount()
        +getProfitableCount()
        +getUnprofitableCount()
    }
    
    Strategy "1" --> "many" StrategyAnalyzer: attaches
    StrategyAnalyzer <|-- Returns
    StrategyAnalyzer <|-- SharpeRatio
    StrategyAnalyzer <|-- DrawDown
    StrategyAnalyzer <|-- Trades
```

Sources: [pyalgotrade/stratanalyzer/returns.py:166-235](), [pyalgotrade/stratanalyzer/sharpe.py:83-142](), [pyalgotrade/stratanalyzer/drawdown.py:57-88](), [pyalgotrade/stratanalyzer/trades.py:28-205]()

### 1.2 Available Strategy Analyzers

PyAlgoTrade includes several built-in strategy analyzers, each focused on different aspects of performance measurement:

#### 1.2.1 Returns Analyzer

The Returns analyzer calculates time-weighted returns for the whole portfolio.

```mermaid
flowchart TD
    subgraph "Returns Analyzer"
        A["TimeWeightedReturns"] --> B["Portfolio Value Updates"]
        B --> C["Calculate Period Returns"]
        C --> D["Calculate Cumulative Returns"]
        D --> E["Store in DataSeries"]
    end
    
    F["Strategy"] -- "attaches" --> G["Returns Analyzer"]
    H["Broker Equity"] -- "feeds" --> G
```

Sources: [pyalgotrade/stratanalyzer/returns.py:28-64](), [pyalgotrade/stratanalyzer/returns.py:204-235]()

Key features:
- Calculates time-weighted returns to accurately measure portfolio performance
- Provides both per-period returns and cumulative returns as data series
- Handles deposits and withdrawals correctly

Usage example:
```python
from pyalgotrade.stratanalyzer import returns

# Create and attach the analyzer
returnsAnalyzer = returns.Returns()
strategy.attachAnalyzer(returnsAnalyzer)

# After running the strategy
print("Final returns: %.2f%%" % (returnsAnalyzer.getCumulativeReturns()[-1] * 100))
```

#### 1.2.2 Sharpe Ratio Analyzer

The Sharpe Ratio analyzer calculates the risk-adjusted return of the strategy.

Key features:
- Calculates Sharpe ratio to measure risk-adjusted performance
- Supports daily returns or per-bar returns
- Adjusts for risk-free rate

```python
from pyalgotrade.stratanalyzer import sharpe

# Create and attach the analyzer (True for daily returns)
sharpeRatioAnalyzer = sharpe.SharpeRatio(True)
strategy.attachAnalyzer(sharpeRatioAnalyzer)

# After running the strategy (0.05 = 5% risk-free rate)
print("Sharpe Ratio: %.2f" % (sharpeRatioAnalyzer.getSharpeRatio(0.05)))
```

Sources: [pyalgotrade/stratanalyzer/sharpe.py:40-54](), [pyalgotrade/stratanalyzer/sharpe.py:83-142]()

#### 1.2.3 Drawdown Analyzer

The Drawdown analyzer tracks the maximum drawdown and longest drawdown duration.

Key features:
- Calculates maximum drawdown percentage
- Tracks longest drawdown duration
- Helps assess downside risk of a strategy

```python
from pyalgotrade.stratanalyzer import drawdown

# Create and attach the analyzer
drawdownAnalyzer = drawdown.DrawDown()
strategy.attachAnalyzer(drawdownAnalyzer)

# After running the strategy
print("Max. drawdown: %.2f%%" % (drawdownAnalyzer.getMaxDrawDown() * 100))
print("Longest drawdown duration: %s" % (drawdownAnalyzer.getLongestDrawDownDuration()))
```

Sources: [pyalgotrade/stratanalyzer/drawdown.py:26-88]()

#### 1.2.4 Trades Analyzer

The Trades analyzer records and analyzes individual completed trades.

Key features:
- Tracks performance of individual trades (not overall portfolio)
- Provides statistics on profitable vs. unprofitable trades
- Calculates average returns, profit/loss, and commissions

```python
from pyalgotrade.stratanalyzer import trades

# Create and attach the analyzer
tradesAnalyzer = trades.Trades()
strategy.attachAnalyzer(tradesAnalyzer)

# After running the strategy
print("Profitable trades: %d" % (tradesAnalyzer.getProfitableCount()))
print("Unprofitable trades: %d" % (tradesAnalyzer.getUnprofitableCount()))
```

Sources: [pyalgotrade/stratanalyzer/trades.py:28-205]()

### 1.3 Analysis Data Flow

```mermaid
sequenceDiagram
    participant Strategy
    participant Broker
    participant ReturnsAnalyzer
    participant SharpeAnalyzer
    participant DrawdownAnalyzer
    participant TradesAnalyzer
    
    Strategy->>+Broker: Initialize with cash
    Strategy->>+ReturnsAnalyzer: attachAnalyzer()
    Strategy->>+SharpeAnalyzer: attachAnalyzer()
    Strategy->>+DrawdownAnalyzer: attachAnalyzer()
    Strategy->>+TradesAnalyzer: attachAnalyzer()
    
    loop For each bar
        Strategy->>Strategy: onBars()
        Strategy->>ReturnsAnalyzer: beforeOnBars()
        ReturnsAnalyzer->>Broker: getEquity()
        ReturnsAnalyzer->>ReturnsAnalyzer: Update returns
        
        Strategy->>DrawdownAnalyzer: beforeOnBars()
        DrawdownAnalyzer->>Broker: getEquity()
        DrawdownAnalyzer->>DrawdownAnalyzer: Update drawdown
        
        Strategy->>Broker: submitOrder()
        Broker->>TradesAnalyzer: Order event notification
        TradesAnalyzer->>TradesAnalyzer: Track position
    end
    
    Strategy->>ReturnsAnalyzer: getReturns()
    ReturnsAnalyzer-->>Strategy: Returns data
    Strategy->>SharpeAnalyzer: getSharpeRatio()
    SharpeAnalyzer-->>Strategy: Sharpe ratio
    Strategy->>DrawdownAnalyzer: getMaxDrawDown()
    DrawdownAnalyzer-->>Strategy: Max drawdown
    Strategy->>TradesAnalyzer: Various stats
    TradesAnalyzer-->>Strategy: Trade statistics
```

Sources: [pyalgotrade/stratanalyzer/returns.py:197-202](), [pyalgotrade/stratanalyzer/drawdown.py:70-74](), [pyalgotrade/stratanalyzer/trades.py:120-146](), [pyalgotrade/stratanalyzer/sharpe.py:102-123]()

## 2. Strategy Optimization Framework

PyAlgoTrade includes a robust framework for optimizing strategy parameters through parallel execution and evaluation.

### 2.1 Optimization Architecture

```mermaid
flowchart TD
    subgraph "Optimization Framework"
        A["Parameter Source"] -->|"parameters"| B["Server"]
        B -->|"distribute jobs"| C["Workers"]
        C -->|"execute strategies"| D["Result Collector"]
        D -->|"best parameters"| E["Final Result"]
    end
    
    F["Strategy Class"] --> C
    G["Bar Feed"] --> B
    H["Parameter Sets"] --> A
```

Sources: [pyalgotrade/optimizer/local.py:84-139](), [pyalgotrade/optimizer/server.py:43-72](), [pyalgotrade/optimizer/worker.py:45-123]()

### 2.2 Optimization Components

The optimization framework is built around these key components:

#### 2.2.1 Parameter Source

The `ParameterSource` class manages the parameter combinations to be tested:

- Provides parameter batches to be tested
- Thread-safe iteration over parameter combinations
- Tracks progress through parameter space

Sources: [pyalgotrade/optimizer/base.py:32-69]()

#### 2.2.2 Result Synchronization

The `ResultSinc` class collects and evaluates results:

- Thread-safe collection of optimization results
- Tracks the best parameter set found
- Provides hooks for custom result processing

Sources: [pyalgotrade/optimizer/base.py:72-106]()

#### 2.2.3 Server Component

The server component distributes optimization tasks:

- Manages the parameter space exploration
- Distributes jobs to workers in batches
- Collects and evaluates results

Sources: [pyalgotrade/optimizer/xmlrpcserver.py:67-177](), [pyalgotrade/optimizer/server.py:43-72]()

#### 2.2.4 Worker Component

Workers execute strategy instances with different parameters:

- Process assigned parameter sets
- Run strategy instances with assigned parameters
- Return results to the server

Sources: [pyalgotrade/optimizer/worker.py:45-123]()

### 2.3 Optimization Methods

PyAlgoTrade supports different optimization deployment modes:

#### 2.3.1 Local Optimization

Runs optimization on the local machine using multiple processes:

```mermaid
flowchart TD
    A["Strategy Class"] --> B["Local Optimizer"]
    C["Bar Feed"] --> B
    D["Parameter Sets"] --> B
    
    subgraph "Local Machine"
        B -->|"spawn"| E["Worker Process 1"]
        B -->|"spawn"| F["Worker Process 2"]
        B -->|"spawn"| G["Worker Process n"]
        
        E --> H["Results"]
        F --> H
        G --> H
    end
    
    H --> I["Best Parameters"]
```

Example usage:
```python
from pyalgotrade.optimizer import local
import itertools

# Define parameter space
parameterSpace = itertools.product(
    range(5, 16),  # Fast SMA period from 5 to 15
    range(20, 51)  # Slow SMA period from 20 to 50
)

# Run optimization (uses all available CPU cores by default)
bestResult = local.run(MyStrategy, barFeed, parameterSpace)
print("Best parameters: %s with result %s" % (
    bestResult.getParameters(), bestResult.getResult()))
```

Sources: [pyalgotrade/optimizer/local.py:141-157]()

#### 2.3.2 Distributed Optimization

Runs optimization across multiple machines:

```mermaid
flowchart TD
    A["Strategy Class"] --> B["Server"]
    C["Bar Feed"] --> B
    D["Parameter Sets"] --> B
    
    subgraph "Server Machine"
        B
    end
    
    subgraph "Worker Machine 1"
        B -->|"XML-RPC"| E["Worker Process 1.1"]
        B -->|"XML-RPC"| F["Worker Process 1.2"]
    end
    
    subgraph "Worker Machine 2"
        B -->|"XML-RPC"| G["Worker Process 2.1"]
        B -->|"XML-RPC"| H["Worker Process 2.2"]
    end
    
    E -->|"results"| B
    F -->|"results"| B
    G -->|"results"| B
    H -->|"results"| B
    
    B --> I["Best Parameters"]
```

Server setup:
```python
from pyalgotrade.optimizer import server
import itertools

# Define parameter space
parameterSpace = itertools.product(
    range(5, 16),  # Fast SMA period from 5 to 15
    range(20, 51)  # Slow SMA period from 20 to 50
)

# Start the server
bestResult = server.serve(barFeed, parameterSpace, "0.0.0.0", 5000)
```

Worker setup:
```python
from pyalgotrade.optimizer import worker

# Connect to the server and start processing
worker.run(MyStrategy, "server_ip", 5000, workerCount=8)
```

Sources: [pyalgotrade/optimizer/worker.py:137-166](), [pyalgotrade/optimizer/server.py:43-72]()

### 2.4 Optimization Data Flow

```mermaid
sequenceDiagram
    participant ParameterSource
    participant Server
    participant Worker
    participant Strategy
    participant ResultSinc
    
    Server->>ParameterSource: getNext(batchSize)
    ParameterSource-->>Server: Parameter batch
    
    Worker->>Server: getNextJob()
    Server-->>Worker: Job with parameters
    
    loop For each parameter set
        Worker->>Strategy: Create and run strategy
        Strategy-->>Worker: Strategy result
    end
    
    Worker->>Server: pushJobResults(jobId, result, parameters)
    Server->>ResultSinc: push(result, parameters)
    ResultSinc->>ResultSinc: Update best result
    
    loop Until all parameters processed
        Worker->>Server: getNextJob()
        Server-->>Worker: Next job or None
    end
    
    Server->>ResultSinc: getBest()
    ResultSinc-->>Server: bestResult, bestParameters
```

Sources: [pyalgotrade/optimizer/xmlrpcserver.py:95-118](), [pyalgotrade/optimizer/worker.py:80-103](), [pyalgotrade/optimizer/base.py:81-96]()

## 3. Integrated Analysis and Optimization Workflow

The full analysis and optimization workflow typically follows these steps:

```mermaid
flowchart LR
    A["Define Strategy"] --> B["Initial Backtesting"]
    B --> C["Attach Analyzers"]
    C --> D["Evaluate Performance"]
    D --> E["Identify Parameters to Optimize"]
    E --> F["Define Parameter Space"]
    F --> G["Run Optimization"]
    G --> H["Validate Best Parameters"]
    H --> I["Final Performance Analysis"]
```

### 3.1 Performance Metrics Comparison

When evaluating different parameter sets, common metrics to consider include:

| Metric | Description | Analyzer |
|--------|-------------|----------|
| Cumulative Return | Overall return of the strategy | Returns |
| Sharpe Ratio | Risk-adjusted return | SharpeRatio |
| Max Drawdown | Maximum peak-to-trough decline | DrawDown |
| Win Rate | Percentage of profitable trades | Trades |
| Profit Factor | Gross profit / Gross loss | Trades |
| Average Trade | Average P&L per trade | Trades |

Sources: [pyalgotrade/stratanalyzer/returns.py:233-235](), [pyalgotrade/stratanalyzer/sharpe.py:126-142](), [pyalgotrade/stratanalyzer/drawdown.py:76-88](), [pyalgotrade/stratanalyzer/trades.py:152-205]()

### 3.2 Combining Analysis and Optimization

The typical workflow for combining analysis and optimization involves:

1. Develop initial strategy with reasonable parameters
2. Attach analyzers to evaluate performance
3. Identify parameters that might benefit from optimization
4. Define parameter ranges to explore
5. Configure the optimization to use the appropriate performance metric
6. Run the optimization process
7. Validate the best parameters with full analysis
8. Make final adjustments based on comprehensive metrics

Example of a complete workflow:

```python
# 1. Initial strategy evaluation with analyzers
def runWithAnalyzers(strategy_class, parameters, barFeed):
    strategy = strategy_class(barFeed, *parameters)
    
    # Attach analyzers
    returnsAnalyzer = returns.Returns()
    sharpeAnalyzer = sharpe.SharpeRatio()
    drawdownAnalyzer = drawdown.DrawDown()
    tradesAnalyzer = trades.Trades()
    
    strategy.attachAnalyzer(returnsAnalyzer)
    strategy.attachAnalyzer(sharpeAnalyzer)
    strategy.attachAnalyzer(drawdownAnalyzer)
    strategy.attachAnalyzer(tradesAnalyzer)
    
    strategy.run()
    
    # Print performance metrics
    print("Returns: %.2f%%" % (returnsAnalyzer.getCumulativeReturns()[-1] * 100))
    print("Sharpe: %.2f" % (sharpeAnalyzer.getSharpeRatio(0.05)))
    print("Max DD: %.2f%%" % (drawdownAnalyzer.getMaxDrawDown() * 100))
    print("Trades: %d" % (tradesAnalyzer.getCount()))
    
    return strategy

# 2. Strategy with optimization support
class MyStrategy(strategy.BacktestingStrategy):
    def __init__(self, barFeed, fastSMA, slowSMA):
        super(MyStrategy, self).__init__(barFeed)
        # Strategy implementation...
    
    def getResult(self):
        # Define what to optimize for (e.g., Sharpe ratio)
        return self.getSharpeRatio()

# 3. Run optimization
parameterSpace = itertools.product(
    range(5, 16),  # Fast SMA period from 5 to 15
    range(20, 51)  # Slow SMA period from 20 to 50
)

bestResult = local.run(MyStrategy, barFeed, parameterSpace)

# 4. Validate best parameters with full analysis
bestParameters = bestResult.getParameters()
print("Best parameters:", bestParameters)

# Run detailed analysis with best parameters
runWithAnalyzers(MyStrategy, bestParameters, barFeed)
```

Sources: [pyalgotrade/optimizer/local.py:141-157](), [testcases/smacrossover_strategy_test.py:29-162]()

## 4. Best Practices and Considerations

### 4.1 Performance Considerations

- **Batch Size**: The `batchSize` parameter in the optimizer controls how many parameter sets are assigned to each worker at once. For quick-running strategies, larger batch sizes may be more efficient.

- **Worker Count**: For local optimization, the number of worker processes defaults to the number of CPU cores. You can adjust this with the `workerCount` parameter.

- **Memory Usage**: Be aware that running multiple strategy instances in parallel can consume significant memory, especially with large datasets.

Sources: [pyalgotrade/optimizer/local.py:141-157](), [pyalgotrade/optimizer/xmlrpcserver.py:68-69]()

### 4.2 Common Pitfalls

- **Overfitting**: Optimizing too many parameters or using too narrow parameter ranges can lead to overfitting to historical data.

- **Look-ahead Bias**: Ensure your strategy doesn't use future information during optimization.

- **Train/Test Split**: Consider validating optimized parameters on out-of-sample data.

- **Optimization Metric**: The metric you optimize for (via the strategy's `getResult()` method) should align with your investment goals.

### 4.3 Advanced Configurations

For distributed optimization, you can customize the server and worker behavior:

- **Custom Result Processing**: Extend the `ResultSinc` class to implement custom result processing.

- **Fault Tolerance**: The worker component includes retry mechanisms for network errors.

- **Progress Monitoring**: Implement custom logging in the server and worker components to monitor optimization progress.

Sources: [pyalgotrade/optimizer/base.py:72-106](), [pyalgotrade/optimizer/worker.py:40-42]()

## Summary

PyAlgoTrade's analysis and optimization framework provides powerful tools for evaluating and improving trading strategies. The analyzers provide detailed performance metrics, while the optimization system enables systematic parameter tuning through parallel execution.

By combining these capabilities, traders can develop more robust strategies, understand their performance characteristics, and systematically improve their parameters based on historical testing.

---

# Page: Strategy Analyzers

# Strategy Analyzers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/stratanalyzer.rst](doc/stratanalyzer.rst)
- [pyalgotrade/stratanalyzer/drawdown.py](pyalgotrade/stratanalyzer/drawdown.py)
- [pyalgotrade/stratanalyzer/returns.py](pyalgotrade/stratanalyzer/returns.py)
- [pyalgotrade/stratanalyzer/sharpe.py](pyalgotrade/stratanalyzer/sharpe.py)
- [pyalgotrade/stratanalyzer/trades.py](pyalgotrade/stratanalyzer/trades.py)
- [samples/compinv-1.py](samples/compinv-1.py)
- [samples/sample-strategy-analyzer.output](samples/sample-strategy-analyzer.output)
- [samples/sample-strategy-analyzer.py](samples/sample-strategy-analyzer.py)
- [samples/sma_crossover_sample.py](samples/sma_crossover_sample.py)
- [testcases/multi_instrument_strategy_test.py](testcases/multi_instrument_strategy_test.py)
- [testcases/returns_analyzer_test.py](testcases/returns_analyzer_test.py)
- [testcases/smacrossover_strategy_test.py](testcases/smacrossover_strategy_test.py)
- [testcases/trades_analyzer_test.py](testcases/trades_analyzer_test.py)

</details>



Strategy Analyzers in PyAlgoTrade provide a way to evaluate the performance of trading strategies from different perspectives. They capture metrics during strategy execution and make them available for analysis afterward. This document explains the available strategy analyzers, how they work, and how to use them to assess trading strategy performance.

For information about strategy optimization, see [Strategy Optimization](#5.2).

## Overview of Strategy Analyzers

Strategy Analyzers work by attaching to a strategy before execution and monitoring various metrics as the strategy runs. Each analyzer focuses on a specific aspect of performance such as returns, risk-adjusted performance, drawdowns, or detailed trade statistics.

```mermaid
classDiagram
    class StrategyAnalyzer {
        +attached(strategy)
        +beforeOnBars(strat, bars)
    }
    
    class Returns {
        +getReturns()
        +getCumulativeReturns()
    }
    
    class SharpeRatio {
        +getSharpeRatio(riskFreeRate, annualized)
    }
    
    class DrawDown {
        +getMaxDrawDown()
        +getLongestDrawDownDuration()
    }
    
    class Trades {
        +getCount()
        +getProfitableCount()
        +getUnprofitableCount()
        +getAll()
        +getProfits()
        +getLosses()
    }
    
    StrategyAnalyzer <|-- Returns
    StrategyAnalyzer <|-- SharpeRatio
    StrategyAnalyzer <|-- DrawDown
    StrategyAnalyzer <|-- Trades
    
    class Strategy {
        +attachAnalyzer(analyzer)
        +run()
    }
    
    Strategy o-- StrategyAnalyzer : attaches
```

Sources: [pyalgotrade/stratanalyzer/returns.py:166-203](). [pyalgotrade/stratanalyzer/sharpe.py:83-142](). [pyalgotrade/stratanalyzer/drawdown.py:57-88](). [pyalgotrade/stratanalyzer/trades.py:28-205]().

## Attaching Analyzers to Strategies

Before running a strategy, you need to create analyzer instances and attach them to your strategy:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Strat as Strategy
    participant Analyzer as StrategyAnalyzer
    
    Dev->>Strat: Create strategy
    Dev->>Analyzer: Create analyzer
    Dev->>Strat: attachAnalyzer(analyzer)
    Note over Strat, Analyzer: Analyzer is registered with strategy
    Dev->>Strat: run()
    activate Strat
    Strat->>Analyzer: attached(strategy)
    
    loop For each bar
        Strat->>Analyzer: beforeOnBars(strat, bars)
        Strat->>Strat: onBars(bars)
    end
    
    deactivate Strat
    Dev->>Analyzer: Get results (getReturns(), etc.)
```

Sources: [samples/sample-strategy-analyzer.py:15-26](). [pyalgotrade/stratanalyzer/returns.py:220-222]().

## Available Strategy Analyzers

PyAlgoTrade includes four built-in analyzers, each focusing on a different aspect of strategy performance.

### Returns Analyzer

The Returns analyzer calculates time-weighted returns for your strategy on a bar-by-bar basis.

**Key Methods:**
- `getReturns()` - Returns a DataSeries with returns for each bar
- `getCumulativeReturns()` - Returns a DataSeries with cumulative returns for each bar

**Implementation:**
The Returns analyzer uses two helper classes internally:
- `TimeWeightedReturns` - Calculates time-weighted returns for the entire portfolio 
- `PositionTracker` - Tracks returns and profit/loss for individual positions

```mermaid
flowchart TD
    A["Returns Analyzer"] --> B["ReturnsAnalyzerBase"]
    B --> C["TimeWeightedReturns"]
    B --> D["Updates DataSeries"]
    D --> E["Net Returns"]
    D --> F["Cumulative Returns"]
    
    subgraph "Internal Position Tracking"
        G["PositionTracker"] --> H["Buy/Sell Tracking"]
        G --> I["PnL Calculation"]
        G --> J["Return Calculation"]
    end
    
    A -.-> G
```

Sources: [pyalgotrade/stratanalyzer/returns.py:30-63](). [pyalgotrade/stratanalyzer/returns.py:67-163](). [pyalgotrade/stratanalyzer/returns.py:204-235]().

### Sharpe Ratio Analyzer

The Sharpe Ratio analyzer calculates the Sharpe ratio, which measures risk-adjusted returns.

**Key Method:**
- `getSharpeRatio(riskFreeRate, annualized=True)` - Returns the Sharpe ratio using the specified risk-free rate

**Implementation:**
The Sharpe Ratio analyzer uses the returns from a shared `ReturnsAnalyzerBase` instance and provides two calculation methods:
- One for daily returns (default)
- One for bar-by-bar returns

```mermaid
flowchart TD
    A["SharpeRatio Analyzer"] --> B["Subscribe to Returns"]
    A --> C["Calculate Sharpe Ratio"]
    
    C --> D["Daily Returns Path"]
    C --> E["Bar-by-bar Path"]
    
    D --> F["sharpe_ratio()"]
    E --> G["sharpe_ratio_2()"]
    
    F --> H["Return Sharpe Ratio"]
    G --> H
```

Sources: [pyalgotrade/stratanalyzer/sharpe.py:83-142](). [pyalgotrade/stratanalyzer/sharpe.py:40-54](). [pyalgotrade/stratanalyzer/sharpe.py:62-80]().

### DrawDown Analyzer

The DrawDown analyzer tracks the maximum drawdown and longest drawdown duration for your strategy.

**Key Methods:**
- `getMaxDrawDown()` - Returns the maximum (deepest) drawdown as a percentage
- `getLongestDrawDownDuration()` - Returns the duration of the longest drawdown

**Implementation:**
The DrawDown analyzer uses a `DrawDownHelper` class to track equity high watermarks and calculate drawdowns.

```mermaid
flowchart TD
    A["DrawDown Analyzer"] --> B["Monitor Equity"]
    A --> C["Track High Watermark"]
    B --> D["Calculate Current DrawDown"]
    C --> D
    D --> E["Update Max DrawDown"]
    D --> F["Update Longest Duration"]
```

Sources: [pyalgotrade/stratanalyzer/drawdown.py:57-88](). [pyalgotrade/stratanalyzer/drawdown.py:26-55]().

### Trades Analyzer

The Trades analyzer provides detailed statistics about individual trades executed by your strategy.

**Key Methods:**
- `getCount()` - Returns the total number of trades
- `getProfitableCount()` - Returns the number of profitable trades
- `getUnprofitableCount()` - Returns the number of unprofitable trades
- `getEvenCount()` - Returns the number of break-even trades
- `getAll()` - Returns profits/losses for all trades as a numpy array
- `getProfits()` - Returns profits for profitable trades as a numpy array
- `getLosses()` - Returns losses for unprofitable trades as a numpy array
- `getAllReturns()` - Returns returns for all trades as a numpy array
- `getPositiveReturns()` - Returns positive returns as a numpy array
- `getNegativeReturns()` - Returns negative returns as a numpy array
- Several methods for commission analysis

**Implementation:**
The Trades analyzer monitors order events from the broker and uses the `PositionTracker` class from the returns module to track individual positions and their performance.

```mermaid
flowchart TD
    A["Trades Analyzer"] --> B["Subscribe to Order Events"]
    B --> C["Track Position Changes"]
    C --> D["Calculate Trade PnL"]
    C --> E["Calculate Trade Returns"]
    
    D --> F["Categorize Trades"]
    F --> G["Profitable"]
    F --> H["Unprofitable"]
    F --> I["Break-even"]
    
    G --> J["Update Statistics"]
    H --> J
    I --> J
```

Sources: [pyalgotrade/stratanalyzer/trades.py:28-205](). [pyalgotrade/stratanalyzer/returns.py:67-163]().

## Using Analyzers in Practice

This example demonstrates how to attach and use all four analyzers with a strategy:

```python
from pyalgotrade.stratanalyzer import returns
from pyalgotrade.stratanalyzer import sharpe
from pyalgotrade.stratanalyzer import drawdown
from pyalgotrade.stratanalyzer import trades

# Create and initialize the strategy
myStrategy = sma_crossover.SMACrossOver(feed, "orcl", 20)

# Create and attach the analyzers
retAnalyzer = returns.Returns()
myStrategy.attachAnalyzer(retAnalyzer)
sharpeRatioAnalyzer = sharpe.SharpeRatio()
myStrategy.attachAnalyzer(sharpeRatioAnalyzer)
drawDownAnalyzer = drawdown.DrawDown()
myStrategy.attachAnalyzer(drawDownAnalyzer)
tradesAnalyzer = trades.Trades()
myStrategy.attachAnalyzer(tradesAnalyzer)

# Run the strategy
myStrategy.run()

# Access the results
print("Final portfolio value: $%.2f" % myStrategy.getResult())
print("Cumulative returns: %.2f %%" % (retAnalyzer.getCumulativeReturns()[-1] * 100))
print("Sharpe ratio: %.2f" % (sharpeRatioAnalyzer.getSharpeRatio(0.05)))
print("Max. drawdown: %.2f %%" % (drawDownAnalyzer.getMaxDrawDown() * 100))
print("Longest drawdown duration: %s" % (drawDownAnalyzer.getLongestDrawDownDuration()))

# Analyze trades
print("Total trades: %d" % (tradesAnalyzer.getCount()))
if tradesAnalyzer.getCount() > 0:
    profits = tradesAnalyzer.getAll()
    print("Avg. profit: $%2.f" % (profits.mean()))
    print("Profits std. dev.: $%2.f" % (profits.std()))
    print("Max. profit: $%2.f" % (profits.max()))
    print("Min. profit: $%2.f" % (profits.min()))
```

Sources: [samples/sample-strategy-analyzer.py:15-49]().

## Sample Output

When you run a strategy with analyzers attached, you can generate comprehensive performance reports. Here's a sample output:

```
Final portfolio value: $1295462.60
Cumulative returns: 29.55 %
Sharpe ratio: 0.70
Max. drawdown: 24.58 %
Longest drawdown duration: 277 days, 0:00:00

Total trades: 13
Avg. profit: $14391
Profits std. dev.: $127520
Max. profit: $420782
Min. profit: $-89317
Avg. return: 2 %
Returns std. dev.: 13 %
Max. return: 46 %
Min. return: -7 %

Profitable trades: 3
Avg. profit: $196972
Profits std. dev.: $158985
Max. profit: $420782
Min. profit: $66466
Avg. return: 21 %
Returns std. dev.: 18 %
Max. return: 46 %
Min. return: 6 %

Unprofitable trades: 10
Avg. loss: $-40383
Losses std. dev.: $23579
Max. loss: $-89317
Min. loss: $-4702
Avg. return: -3 %
Returns std. dev.: 2 %
Max. return: -0 %
Min. return: -7 %
```

Sources: [samples/sample-strategy-analyzer.output:1-36]().

## Architecture Integration

The following diagram illustrates how Strategy Analyzers integrate with the broader PyAlgoTrade architecture:

```mermaid
flowchart TD
    subgraph "Strategy Execution"
        A["Strategy"] --> B["Broker"]
        A --> C["BarFeed"]
        B <--> D["Order Management"]
        A <--> E["Position Management"]
    end
    
    subgraph "Performance Analysis"
        F["Strategy Analyzers"]
        F --> G["Returns Analyzer"]
        F --> H["Sharpe Ratio Analyzer"]
        F --> I["DrawDown Analyzer"]
        F --> J["Trades Analyzer"]
    end
    
    A <--> F
    B --> J
    
    subgraph "Results Consumption"
        K["Performance Metrics"]
        L["Trade Statistics"]
        M["Risk Metrics"]
    end
    
    G --> K
    G --> M
    H --> M
    I --> K
    I --> M
    J --> L
```

Sources: [pyalgotrade/stratanalyzer/returns.py:166-203](). [pyalgotrade/stratanalyzer/sharpe.py:83-142](). [pyalgotrade/stratanalyzer/drawdown.py:57-88](). [pyalgotrade/stratanalyzer/trades.py:28-205]().

## Implementation Details

### Data Flow Architecture

This diagram shows how data flows through the analyzer system during strategy execution:

```mermaid
sequenceDiagram
    participant Strategy
    participant Broker
    participant Returns
    participant SharpeRatio
    participant DrawDown
    participant Trades
    
    Strategy->>Returns: beforeOnBars(strategy, bars)
    Returns->>Returns: Update portfolio value
    Returns->>SharpeRatio: Notify new returns
    Strategy->>DrawDown: beforeOnBars(strategy, bars)
    DrawDown->>DrawDown: Calculate current drawdown
    
    Broker->>Broker: Process orders
    Broker->>Trades: Order event notification
    Trades->>Trades: Update trade statistics
    
    Strategy->>Strategy: onBars(bars)
```

Sources: [pyalgotrade/stratanalyzer/returns.py:197-201](). [pyalgotrade/stratanalyzer/sharpe.py:107-108](). [pyalgotrade/stratanalyzer/trades.py:120-146]().

### Analyzer Base Class

All strategy analyzers inherit from the `StrategyAnalyzer` base class, which provides the interface for interacting with strategies. The `Returns` analyzer also provides a shared base functionality through `ReturnsAnalyzerBase` that other analyzers like `SharpeRatio` can leverage.

| Analyzer | Primary Metric | Key Methods |
|----------|---------------|-------------|
| Returns | Time-weighted returns | `getReturns()`, `getCumulativeReturns()` |
| SharpeRatio | Risk-adjusted performance | `getSharpeRatio(riskFreeRate, annualized)` |
| DrawDown | Maximum drawdown | `getMaxDrawDown()`, `getLongestDrawDownDuration()` |
| Trades | Trade statistics | `getCount()`, `getProfitableCount()`, `getAll()` |

Sources: [pyalgotrade/stratanalyzer/returns.py:166-235](). [doc/stratanalyzer.rst:1-34]().

## Best Practices

1. **Attach Multiple Analyzers**: Use multiple analyzers together to get a comprehensive view of strategy performance.

2. **Compare Risk and Return**: Always consider both returns (from Returns analyzer) and risk metrics (from Sharpe Ratio and DrawDown analyzers) when evaluating strategies.

3. **Analyze Trade Patterns**: Use the Trades analyzer to understand trade characteristics beyond overall performance.

4. **Use Daily Returns for Sharpe Ratio**: When calculating Sharpe ratios, use daily returns (`useDailyReturns=True`) for more accurate results unless you have a specific reason not to.

5. **Consider Transaction Costs**: The Trades analyzer provides methods to analyze commissions, which is important for realistic performance assessment.

Sources: [samples/sample-strategy-analyzer.py:15-49](). [pyalgotrade/stratanalyzer/sharpe.py:91-142]().

---

# Page: Strategy Optimization

# Strategy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/marketsession.rst](doc/marketsession.rst)
- [doc/optimizer.rst](doc/optimizer.rst)
- [pyalgotrade/optimizer/__init__.py](pyalgotrade/optimizer/__init__.py)
- [pyalgotrade/optimizer/base.py](pyalgotrade/optimizer/base.py)
- [pyalgotrade/optimizer/local.py](pyalgotrade/optimizer/local.py)
- [pyalgotrade/optimizer/serialization.py](pyalgotrade/optimizer/serialization.py)
- [pyalgotrade/optimizer/server.py](pyalgotrade/optimizer/server.py)
- [pyalgotrade/optimizer/worker.py](pyalgotrade/optimizer/worker.py)
- [pyalgotrade/optimizer/xmlrpcserver.py](pyalgotrade/optimizer/xmlrpcserver.py)
- [testcases/twitter_test.py](testcases/twitter_test.py)

</details>



## Purpose and Scope

This document describes PyAlgoTrade's strategy optimization framework, which allows traders to find optimal parameters for their trading strategies through automated backtest execution. The framework supports both local (multi-process) and distributed (networked) optimization to efficiently search large parameter spaces. For information about performance analysis of individual strategies, see [Strategy Analyzers](#5.1).

## Optimization Overview

Strategy optimization in PyAlgoTrade is the process of systematically searching through a predefined parameter space to find the combination of parameters that yields the best backtesting results. For example, a moving average crossover strategy might be optimized by testing various short and long period combinations to find which performs best.

```mermaid
flowchart TB
    subgraph "Optimization Process"
        direction TB
        Start["Define Parameter Space"] --> Execute["Execute Backtests with Different Parameters"]
        Execute --> Evaluate["Evaluate Results"]
        Evaluate --> Select["Select Best Parameters"]
    end
```

Sources: [pyalgotrade/optimizer/local.py:141-157](), [pyalgotrade/optimizer/base.py:72-106]()

## Architecture

The optimization framework in PyAlgoTrade is built around a client-server architecture that distributes backtest execution across multiple processes or machines:

```mermaid
classDiagram
    class ParameterSource {
        +getNext(count)
        +eof()
    }
    
    class ResultSinc {
        +push(result, parameters)
        +getBest()
        +onNewResult(result, parameters)
        +onNewBestResult(result, parameters)
    }
    
    class Server {
        +serve()
        +stop()
        +getInstrumentsAndBars()
        +getBarsFrequency()
        +getNextJob()
        +pushJobResults()
    }
    
    class Worker {
        +run()
        +runStrategy(feed, parameters)
        +getInstrumentsAndBars()
        +getBarsFrequency()
        +getNextJob()
        +pushJobResults()
    }
    
    Server --> ParameterSource : uses
    Server --> ResultSinc : uses
    Worker --> Server : connects to
```

Sources: [pyalgotrade/optimizer/base.py:32-70](), [pyalgotrade/optimizer/base.py:72-106](), [pyalgotrade/optimizer/worker.py:45-123](), [pyalgotrade/optimizer/xmlrpcserver.py:67-177]()

### Optimization Workflow

The optimization process follows these steps:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant PS as "ParameterSource"
    participant Server
    participant Worker1 as "Worker 1"
    participant Worker2 as "Worker 2"
    participant RS as "ResultSinc"
    
    Client->>PS: Create with parameter combinations
    Client->>RS: Create for result collection
    Client->>Server: Create with PS, RS, and BarFeed
    Client->>Server: serve()
    
    loop Until all parameters tested
        Worker1->>Server: getInstrumentsAndBars()
        Server-->>Worker1: instruments and bars
        Worker1->>Server: getBarsFrequency()
        Server-->>Worker1: frequency
        
        Worker2->>Server: getInstrumentsAndBars()
        Server-->>Worker2: instruments and bars
        Worker2->>Server: getBarsFrequency()
        Server-->>Worker2: frequency
        
        Worker1->>Server: getNextJob()
        Server->>PS: getNext(batchSize)
        PS-->>Server: parameters batch
        Server-->>Worker1: parameters batch as job
        
        Worker2->>Server: getNextJob()
        Server->>PS: getNext(batchSize)
        PS-->>Server: parameters batch
        Server-->>Worker2: parameters batch as job
        
        Worker1->>Worker1: Run strategy with parameters
        Worker2->>Worker2: Run strategy with parameters
        
        Worker1->>Server: pushJobResults(result, parameters)
        Server->>RS: push(result, parameters)
        RS->>RS: Update best if needed
        
        Worker2->>Server: pushJobResults(result, parameters)
        Server->>RS: push(result, parameters)
        RS->>RS: Update best if needed
    end
    
    Client->>RS: getBest()
    RS-->>Client: bestResult, bestParameters
```

Sources: [pyalgotrade/optimizer/local.py:84-138](), [pyalgotrade/optimizer/worker.py:108-122](), [pyalgotrade/optimizer/xmlrpcserver.py:100-147]()

## Local Optimization

Local optimization executes backtest jobs across multiple processes on a single machine. It's the simplest way to use the optimization framework.

### Local Optimizer Function

The main entry point for local optimization is the `run` function in the `pyalgotrade.optimizer.local` module:

```python
run(strategyClass, barFeed, strategyParameters, workerCount=None, logLevel=logging.ERROR, batchSize=200)
```

Parameters:
- `strategyClass`: The strategy class to optimize
- `barFeed`: The bar feed to use for backtesting
- `strategyParameters`: An iterable of parameter tuples to test
- `workerCount`: Number of worker processes (defaults to CPU count)
- `logLevel`: The log level to use
- `batchSize`: Number of parameter combinations per batch

Returns:
- A `Results` object with the best parameters and their result

Sources: [pyalgotrade/optimizer/local.py:141-157]()

### How Local Optimization Works

```mermaid
flowchart TD
    subgraph "Local Optimization"
        Start["Start Optimization"] --> FindPort["Find Available Port"]
        FindPort --> StartServer["Start XML-RPC Server"]
        StartServer --> StartWorkers["Start Worker Processes"]
        StartWorkers --> ProcessJobs["Process Jobs in Parallel"]
        ProcessJobs --> CollectResults["Collect Results"]
        CollectResults --> FindBest["Find Best Result"]
        FindBest --> End["Return Best Parameters and Result"]
    end
```

Sources: [pyalgotrade/optimizer/local.py:84-138]()

## Distributed Optimization

For larger parameter spaces or more intensive strategies, PyAlgoTrade supports distributed optimization across multiple machines.

### Server Setup

To set up a server:

```python
from pyalgotrade.optimizer import server

# Define parameters to test
parametersList = [
    (1, 2, 3),
    (4, 5, 6),
    # ...more parameter combinations
]

# Start the server
results = server.serve(barFeed, parametersList, "0.0.0.0", 5000)
```

Sources: [pyalgotrade/optimizer/server.py:43-72]()

### Worker Setup

To set up workers that connect to the server:

```python
from pyalgotrade.optimizer import worker

# Run workers that connect to the server
worker.run(MyStrategy, "server_address", 5000, workerCount=4)
```

Sources: [pyalgotrade/optimizer/worker.py:137-166]()

### Distributed Architecture

```mermaid
flowchart TB
    subgraph "Distributed Optimization"
        Server["XML-RPC Server"]
        
        subgraph "Machine 1"
            Worker1_1["Worker Process 1"]
            Worker1_2["Worker Process 2"]
        end
        
        subgraph "Machine 2"
            Worker2_1["Worker Process 1"]
            Worker2_2["Worker Process 2"]
        end
        
        subgraph "Machine N"
            WorkerN_1["Worker Process 1"]
            WorkerN_2["Worker Process 2"]
        end
        
        Server <--> Worker1_1
        Server <--> Worker1_2
        Server <--> Worker2_1
        Server <--> Worker2_2
        Server <--> WorkerN_1
        Server <--> WorkerN_2
    end
```

Sources: [pyalgotrade/optimizer/xmlrpcserver.py:67-177](), [pyalgotrade/optimizer/worker.py:45-123]()

## Parameter Space Definition

The strategy parameters are defined as an iterable of parameter tuples. Each tuple contains the parameters to pass to the strategy constructor after the bar feed.

```python
# Define a parameter space for a moving average crossover strategy
# Format: (shortPeriod, longPeriod)
parameterSpace = [
    (5, 20),
    (5, 25),
    (5, 30),
    (10, 20),
    (10, 25),
    (10, 30),
    # More combinations...
]
```

Here's how to generate a comprehensive parameter space:

```python
# Generate all combinations of short and long periods
parameterSpace = []
for shortPeriod in range(5, 21, 5):   # 5, 10, 15, 20
    for longPeriod in range(20, 101, 10):  # 20, 30, 40, ..., 100
        if shortPeriod < longPeriod:
            parameterSpace.append((shortPeriod, longPeriod))
```

Sources: [pyalgotrade/optimizer/base.py:32-70]()

## Result Evaluation

By default, PyAlgoTrade uses the value returned by the strategy's `getResult()` method to determine the best parameter combination. The higher the result, the better.

### Custom Result Sinc

You can create a custom `ResultSinc` to process results differently:

```python
from pyalgotrade.optimizer import base

class MyResultSinc(base.ResultSinc):
    def __init__(self):
        super(MyResultSinc, self).__init__()
        self.allResults = []
    
    def onNewResult(self, result, parameters):
        # Store all results
        self.allResults.append((result, parameters))
        
    def onNewBestResult(self, result, parameters):
        # Log when we find a new best result
        print("New best result: %s with parameters %s" % (result, parameters.args))
```

Sources: [pyalgotrade/optimizer/base.py:72-106]()

## Example: Optimizing a Moving Average Crossover Strategy

Here's a complete example of optimizing a simple moving average crossover strategy:

```python
from pyalgotrade import strategy
from pyalgotrade.technical import ma
from pyalgotrade.optimizer import local
from pyalgotrade.barfeed import yahoofeed

class MACrossover(strategy.BacktestingStrategy):
    def __init__(self, feed, instrument, shortPeriod, longPeriod):
        super(MACrossover, self).__init__(feed)
        self.__instrument = instrument
        self.__position = None
        # Use adjusted close values for SMA calculation
        self.__prices = feed[instrument].getAdjCloseDataSeries()
        self.__shortSMA = ma.SMA(self.__prices, shortPeriod)
        self.__longSMA = ma.SMA(self.__prices, longPeriod)
        
    def onBars(self, bars):
        # If not enough bars available, do nothing
        if not self.__longSMA[-1]:
            return
            
        bar = bars[self.__instrument]
        
        # If we have no position
        if self.__position is None:
            # If the short SMA is above the long SMA
            if self.__shortSMA[-1] > self.__longSMA[-1]:
                # Enter a buy market order for 10 shares. The order is good till canceled.
                self.__position = self.enterLong(self.__instrument, 10, True)
        # If we have a position
        elif self.__shortSMA[-1] < self.__longSMA[-1]:
            # Exit the position
            self.__position.exitMarket()
            self.__position = None
    
    def getResult(self):
        return self.getBroker().getEquity()

# Load the yahoo feed
feed = yahoofeed.Feed()
feed.addBarsFromCSV("orcl", "orcl-2000.csv")

# Define the parameter space: (shortPeriod, longPeriod)
parameterSpace = [
    (5, 20), (5, 25), (5, 30),
    (10, 20), (10, 25), (10, 30),
    (15, 20), (15, 25), (15, 30)
]

# Run the local optimizer
results = local.run(MACrossover, feed, parameterSpace, workerCount=4, instrument="orcl")

print("Best parameters: shortPeriod=%d, longPeriod=%d" % (
    results.getParameters()[0], 
    results.getParameters()[1]
))
print("Best result: %.2f" % results.getResult())
```

Sources: [pyalgotrade/optimizer/local.py:141-157]()

## Performance Considerations

When optimizing strategies, keep these performance tips in mind:

1. **Batch Size**: The `batchSize` parameter controls how many parameter combinations each worker processes before requesting more work. A larger batch size reduces network overhead but may lead to uneven workload distribution.

2. **Worker Count**: For local optimization, setting `workerCount` to `None` will use all available CPU cores. For distributed optimization, allocate workers based on available resources.

3. **Retry Mechanism**: The distributed optimizer includes built-in retry mechanisms for network errors, making it resilient to temporary network failures.

4. **Memory Usage**: Be mindful of memory usage, especially when using large datasets. Each worker process loads a copy of the bar feed into memory.

Sources: [pyalgotrade/optimizer/worker.py:40-42](), [pyalgotrade/optimizer/local.py:84-95]()

## Advanced Features

### Customizing Worker Behavior

You can subclass the `Worker` class to customize how strategies are executed:

```python
from pyalgotrade.optimizer import worker

class MyWorker(worker.Worker):
    def runStrategy(self, barFeed, *args, **kwargs):
        # Initialize strategy with custom settings
        strat = MyStrategy(barFeed, *args, **kwargs)
        
        # Add analyzers or other components
        strat.attachAnalyzer(...)
        
        # Run the strategy
        strat.run()
        
        # Return a custom result
        return strat.getSharpeRatio()
```

Sources: [pyalgotrade/optimizer/worker.py:45-106]()

### Error Handling

The optimization framework includes robust error handling to manage failures:

1. If a strategy execution fails, the worker logs the error and continues with the next parameter combination.

2. If a worker process crashes, the server redistributes that worker's pending jobs to other workers.

3. Network errors during distributed optimization are handled with exponential backoff retries.

Sources: [pyalgotrade/optimizer/worker.py:90-94](), [pyalgotrade/optimizer/worker.py:40-42]()

## Optimizer Components

The key components of PyAlgoTrade's optimization framework are:

| Component | Description | File |
|-----------|-------------|------|
| `ParameterSource` | Provides parameter combinations to test | `pyalgotrade/optimizer/base.py` |
| `ResultSinc` | Collects and evaluates results | `pyalgotrade/optimizer/base.py` |
| `Server` | Distributes work and collects results | `pyalgotrade/optimizer/xmlrpcserver.py` |
| `Worker` | Executes strategies with given parameters | `pyalgotrade/optimizer/worker.py` |
| `local.run` | Entry point for local optimization | `pyalgotrade/optimizer/local.py` |
| `server.serve` | Entry point for server-side optimization | `pyalgotrade/optimizer/server.py` |
| `worker.run` | Entry point for worker-side optimization | `pyalgotrade/optimizer/worker.py` |

Sources: [pyalgotrade/optimizer/base.py:32-106](), [pyalgotrade/optimizer/xmlrpcserver.py:67-177](), [pyalgotrade/optimizer/worker.py:45-123](), [pyalgotrade/optimizer/local.py:141-157](), [pyalgotrade/optimizer/server.py:43-72]()

## Summary

PyAlgoTrade's strategy optimization framework provides powerful tools for finding the best parameters for trading strategies. The framework supports both local multi-process optimization and distributed optimization across multiple machines, making it suitable for both small-scale and large-scale parameter searches.

By systematically testing different parameter combinations and selecting the best performing set, traders can improve their strategies before deploying them in live trading environments. The framework's flexible architecture also allows for customization of result evaluation and worker behavior to suit specific optimization needs.

---

# Page: Live Trading

# Live Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyalgotrade/bitstamp/httpclient.py](pyalgotrade/bitstamp/httpclient.py)
- [pyalgotrade/bitstamp/livebroker.py](pyalgotrade/bitstamp/livebroker.py)
- [pyalgotrade/bitstamp/livefeed.py](pyalgotrade/bitstamp/livefeed.py)
- [pyalgotrade/bitstamp/wsclient.py](pyalgotrade/bitstamp/wsclient.py)
- [pyalgotrade/logger.py](pyalgotrade/logger.py)
- [testcases/bar_test.py](testcases/bar_test.py)
- [testcases/barfeed_test.py](testcases/barfeed_test.py)
- [testcases/bitstamp_test.py](testcases/bitstamp_test.py)
- [testcases/ninjatraderfeed_test.py](testcases/ninjatraderfeed_test.py)
- [testcases/yahoofeed_test.py](testcases/yahoofeed_test.py)

</details>



Live trading is PyAlgoTrade's capability to execute trading strategies in real-time markets with actual order execution. This document covers the architecture, components, and practical aspects of setting up live trading with PyAlgoTrade. For backtesting your strategies before deploying them live, see [Backtesting System](#2).

## Introduction

PyAlgoTrade provides a framework for transitioning from backtesting to live trading with minimal code changes. The live trading system primarily supports cryptocurrency trading through Bitstamp, though the architecture is designed to be extensible.

The library implements an event-driven approach for live trading with the following key components:
- Real-time data feeds that process market data
- Live brokers that execute orders on exchanges
- WebSocket clients for streaming data
- HTTP clients for API interactions

## Live Trading Architecture

```mermaid
graph TD
    subgraph "Live Trading Components"
        A["Strategy"] <-->|"Bars"| B["LiveTradeFeed"]
        A <-->|"Orders"| C["LiveBroker"]
        B -->|"Connects to"| D["WebSocketClient"]
        C -->|"Connects to"| E["HTTPClient"]
        D -->|"Streams"| F["Exchange WebSockets"]
        E -->|"API Calls"| G["Exchange REST API"]
    end
    
    subgraph "Event Flow"
        H["Market Data Events"] --> B
        C --> I["Order Events"]
        I --> A
    end
```

Sources: [pyalgotrade/bitstamp/livefeed.py:97-267](), [pyalgotrade/bitstamp/livebroker.py:96-331](), [pyalgotrade/bitstamp/wsclient.py:96-164]()

## Live Data Feeds

### LiveTradeFeed

PyAlgoTrade's live trading system provides real-time market data through the `LiveTradeFeed` class. This feed connects to exchange WebSocket APIs to receive trade and order book updates.

```mermaid
classDiagram
    class LiveTradeFeed {
        +start()
        +stop()
        +dispatch()
        +getCurrentDateTime()
        +getOrderBookUpdateEvent()
    }
    
    class WebSocketClientThread {
        +start()
        +stop()
        +getQueue()
    }
    
    class WebSocketClient {
        +connect()
        +subscribeChannel()
        +onTrade()
        +onOrderBookUpdate()
    }
    
    LiveTradeFeed --> WebSocketClientThread : creates
    WebSocketClientThread --> WebSocketClient : runs
```

Sources: [pyalgotrade/bitstamp/livefeed.py:97-267](), [pyalgotrade/bitstamp/wsclient.py:96-164](), [pyalgotrade/bitstamp/wsclient.py:167-199]()

Key features of `LiveTradeFeed`:

1. **Real-time trade processing**: Converts exchange trades into bar objects
2. **Order book updates**: Provides bid/ask prices through events
3. **Automatic reconnection**: Maintains WebSocket connections
4. **Event dispatching**: Pushes data to strategy through observer pattern

Example usage:

```python
# Create and start a live feed
feed = LiveTradeFeed()
feed.start()

# Subscribe to order book updates for bid/ask prices
feed.getOrderBookUpdateEvent().subscribe(onOrderBookUpdate)
```

Sources: [testcases/bitstamp_test.py:637-674]()

## Live Brokers

### LiveBroker

The `LiveBroker` class handles order submission, cancellation, and execution tracking in live markets.

```mermaid
classDiagram
    class LiveBroker {
        +submitOrder(order)
        +cancelOrder(order)
        +refreshAccountBalance()
        +getCash()
        +getShares(instrument)
        +createLimitOrder(action, instrument, price, quantity)
    }
    
    class HTTPClient {
        +getAccountBalance()
        +getOpenOrders()
        +buyLimit(price, quantity)
        +sellLimit(price, quantity)
        +cancelOrder(orderId)
        +getUserTransactions()
    }
    
    class TradeMonitor {
        +start()
        +stop()
        +getQueue()
    }
    
    LiveBroker --> HTTPClient : uses
    LiveBroker --> TradeMonitor : monitors trades
```

Sources: [pyalgotrade/bitstamp/livebroker.py:96-331](), [pyalgotrade/bitstamp/livebroker.py:45-94](), [pyalgotrade/bitstamp/httpclient.py:124-237]()

Key features of `LiveBroker`:

1. **Authentication**: Connects to exchange APIs using credentials
2. **Order management**: Submits, tracks, and cancels orders
3. **Position tracking**: Monitors account balances and positions
4. **Transaction monitoring**: Tracks fills through a dedicated monitor thread
5. **Event notifications**: Emits events when orders are filled or cancelled

Example usage:

```python
# Create a live broker with API credentials
broker = LiveBroker(clientId, apiKey, apiSecret)

# Submit a limit order
order = broker.createLimitOrder(Order.Action.BUY, "BTC", 10000, 0.1)
broker.submitOrder(order)
```

Sources: [testcases/bitstamp_test.py:520-635]()

## Paper Trading

For testing strategies with live data but without actual order execution, PyAlgoTrade provides a `PaperTradingBroker` implementation:

```mermaid
flowchart TD
    A["Strategy"] -->|"Same Interface"| B{"Broker Type"}
    B -->|"Testing"| C["PaperTradingBroker"]
    B -->|"Production"| D["LiveBroker"]
    E["LiveTradeFeed"] --> A
    E --> C
    E --> D
```

Sources: [testcases/bitstamp_test.py:270-397]()

Paper trading:
- Uses the same interface as live trading
- Processes real-time market data
- Simulates order execution without actual trades
- Helps validate strategies without financial risk

## Setting Up Live Trading

### Required Components

To set up live trading with PyAlgoTrade, you need to configure:

1. **API credentials**: Client ID, API key, and secret for exchange access
2. **LiveTradeFeed**: For real-time market data
3. **LiveBroker**: For order execution
4. **Strategy**: Your trading logic implementation

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant Strategy
    participant Feed as LiveTradeFeed
    participant Broker as LiveBroker
    participant Exchange

    User->>Strategy: Create strategy
    User->>Feed: Create LiveTradeFeed
    User->>Broker: Create LiveBroker(clientId, key, secret)
    User->>Strategy: Run
    
    activate Strategy
    Strategy->>Feed: start()
    activate Feed
    Feed->>Exchange: Connect WebSocket
    Exchange-->>Feed: Market data
    
    Strategy->>Broker: start()
    activate Broker
    Broker->>Exchange: Get account info
    Exchange-->>Broker: Balance info
    
    loop Trading Loop
        Feed-->>Strategy: onBars(bars)
        Note over Strategy: Execute strategy logic
        Strategy->>Broker: submitOrder(order)
        Broker->>Exchange: Submit order
        Exchange-->>Broker: Order status
        Broker-->>Strategy: Order event
    end
    
    User->>Strategy: stop()
    Strategy->>Feed: stop()
    Strategy->>Broker: stop()
    deactivate Feed
    deactivate Broker
    deactivate Strategy
```

Sources: [pyalgotrade/bitstamp/livebroker.py:208-250](), [pyalgotrade/bitstamp/livefeed.py:221-256]()

### Example Strategy Setup

```python
# Create and configure the feed
feed = LiveTradeFeed()

# Create and configure the broker with your API credentials
broker = LiveBroker("your_client_id", "your_api_key", "your_api_secret")

# Create your strategy
class MyLiveStrategy(Strategy):
    def __init__(self, feed, broker):
        super(MyLiveStrategy, self).__init__(feed, broker)
        # Subscribe to order book updates to get bid/ask prices
        feed.getOrderBookUpdateEvent().subscribe(self.__onOrderBookUpdate)
        
    def __onOrderBookUpdate(self, orderBookUpdate):
        # Process order book updates (get current bid/ask)
        self.bid = orderBookUpdate.getBidPrices()[0]
        self.ask = orderBookUpdate.getAskPrices()[0]
        
    def onBars(self, bars):
        # Your trading logic here
        if self.shouldBuy():
            self.marketOrder("BTC", 0.01)
        elif self.shouldSell():
            self.marketOrder("BTC", -0.01)

# Create and run the strategy
strategy = MyLiveStrategy(feed, broker)
strategy.run()
```

Sources: [testcases/bitstamp_test.py:201-216]()

## Limitations and Important Notes

### Supported Features

| Feature | Support | Notes |
|---------|---------|-------|
| Exchanges | Bitstamp | Primary exchange supported |
| Instruments | BTC | Bitcoin trading is the main focus |
| Order Types | Limit Orders | Market orders are not supported |
| Data Types | Trades, Order Book | Both available via WebSocket |

### Error Handling

Robust error handling is crucial for live trading. The PyAlgoTrade live trading components include:

1. **Automatic reconnection**: WebSocket clients attempt to reconnect if disconnected
2. **Transaction monitoring**: Separate thread monitors for executed trades
3. **Logging**: Extensive logging through PyAlgoTrade's logger system

Sources: [pyalgotrade/bitstamp/livefeed.py:130-168](), [pyalgotrade/bitstamp/livebroker.py:58-93](), [pyalgotrade/logger.py:17-78]()

## Live Trading vs. Other Modes

```mermaid
flowchart LR
    subgraph "Development Process"
        A["Strategy Development"] --> B["Backtesting"]
        B --> C["Paper Trading"]
        C --> D["Live Trading"]
    end
    
    subgraph "Data Sources"
        E["Historical Data"] --> B
        F["Real-time Data"] --> C
        F --> D
    end
    
    subgraph "Execution"
        G["Simulated"] --> B
        G --> C
        H["Actual Orders"] --> D
    end
```

Sources: [pyalgotrade/bitstamp/broker.py], [pyalgotrade/bitstamp/livebroker.py:96-331]()

## Best Practices

1. **Always test with paper trading first**: Use `PaperTradingBroker` before risking real capital
2. **Implement proper error handling**: Account for network issues and API errors
3. **Monitor positions and orders**: Regularly check that orders are executed as expected
4. **Secure API credentials**: Never commit API keys to source control
5. **Start with small trade sizes**: Test with minimal capital until confident in your system

Sources: [testcases/bitstamp_test.py:270-397]()

## Conclusion

PyAlgoTrade's live trading capabilities allow you to move from backtesting to real-world trading with the same strategy code base. The event-driven architecture provides a consistent interface across backtesting, paper trading, and live trading modes, enabling a smooth development process.

While the current implementation focuses on cryptocurrency trading through Bitstamp, the modular design allows for potential extension to other exchanges and asset classes.

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [doc/tutorial.rst](doc/tutorial.rst)
- [pyalgotrade/plotter.py](pyalgotrade/plotter.py)
- [samples/tutorial-5.png](samples/tutorial-5.png)
- [samples/tutorial-5.py](samples/tutorial-5.py)

</details>



## Purpose and Scope

This page documents PyAlgoTrade's visualization system, which provides tools for plotting strategy executions, technical indicators, and performance metrics. The visualization system is primarily used for analyzing strategy results after backtesting, helping traders visualize price movements, indicators, signals, and performance metrics in an integrated manner.

PyAlgoTrade's visualization capabilities are built on top of matplotlib, providing an easy-to-use interface for creating complex, multi-panel financial charts without requiring extensive matplotlib knowledge.

Sources: [pyalgotrade/plotter.py:17-25]()

## System Architecture

The visualization system follows a hierarchical design that models financial charting needs:

```mermaid
classDiagram
    class "StrategyPlotter" {
        +__init__(strat, plotAllInstruments, plotBuySell, plotPortfolio)
        +getInstrumentSubplot(instrument)
        +getOrCreateSubplot(name)
        +getPortfolioSubplot()
        +plot()
        +savePlot()
        +buildFigureAndSubplots()
    }
    
    class "Subplot" {
        +addDataSeries(label, dataSeries)
        +addCallback(label, callback)
        +addLine(label, level)
        +getSeries(name)
        +plot(mplSubplot, dateTimes)
    }
    
    class "InstrumentSubplot" {
        +setUseAdjClose(useAdjClose)
        +onBars(bars)
        +onOrderEvent(broker, orderEvent)
    }
    
    class "Series" {
        +addValue(dateTime, value)
        +getValue(dateTime)
        +getValues()
        +plot(mplSubplot, dateTimes, color)
    }
    
    "StrategyPlotter" --> "InstrumentSubplot" : manages
    "StrategyPlotter" --> "Subplot" : manages
    "Subplot" --> "Series" : contains
    "InstrumentSubplot" --|> "Subplot" : extends
    
    class "BuyMarker" {
        +getMarker()
    }
    class "SellMarker" {
        +getMarker()
    }
    class "LineMarker" {
        +setMarker(marker)
    }
    class "HistogramMarker" {
        +getColorForValue(value, default)
    }
    class "InstrumentMarker" {
        +setUseAdjClose(useAdjClose)
    }
    
    "Series" <|-- "BuyMarker" : extends
    "Series" <|-- "SellMarker" : extends
    "Series" <|-- "LineMarker" : extends
    "Series" <|-- "HistogramMarker" : extends
    "Series" <|-- "InstrumentMarker" : extends
```

Sources: [pyalgotrade/plotter.py:64-269](), [pyalgotrade/plotter.py:285-312](), [pyalgotrade/plotter.py:314-477]()

## Main Components

### StrategyPlotter

The `StrategyPlotter` class is the main entry point for visualizing strategy executions. It manages multiple subplots, including instrument-specific subplots, custom subplots, and a portfolio subplot.

Key functionalities:
- Creating instrument subplots that display price data and buy/sell markers
- Creating custom subplots for technical indicators or other data series
- Creating a portfolio subplot for equity curves
- Building matplotlib figures and plotting the strategy execution
- Saving plots to files

Example usage:
```python
# Create a strategy plotter
plt = plotter.StrategyPlotter(myStrategy)

# Add indicators to instrument subplot
plt.getInstrumentSubplot("orcl").addDataSeries("SMA", myStrategy.getSMA())

# Add a returns series to a custom subplot
plt.getOrCreateSubplot("returns").addDataSeries("Simple returns", returnsAnalyzer.getReturns())

# Run the strategy
myStrategy.run()

# Plot the strategy execution
plt.plot()

# Or save the plot to a file
plt.savePlot("strategy_execution.png")
```

Sources: [pyalgotrade/plotter.py:314-477](), [samples/tutorial-5.py:1-29]()

### Subplot

The `Subplot` class manages a collection of series to be displayed in a single subplot. It provides methods to add data series, callbacks, and horizontal lines.

```mermaid
flowchart TD
    A["Strategy Execution"] --> B["StrategyPlotter"]
    B --> C["Instrument Subplots"]
    B --> D["Named Subplots"]
    B --> E["Portfolio Subplot"]
    
    C --> F["Price Series"]
    C --> G["Buy/Sell Markers"]
    C --> H["Technical Indicators"]
    
    D --> I["Custom Data Series"]
    D --> J["Analysis Metrics"]
    
    E --> K["Portfolio Equity Series"]
    
    F --> L["Plot"]
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [pyalgotrade/plotter.py:207-283]()

### InstrumentSubplot

`InstrumentSubplot` is a specialized subplot for displaying instrument data. It handles:
- Plotting price data
- Displaying buy and sell markers
- Adding technical indicators to the instrument chart

Sources: [pyalgotrade/plotter.py:285-312]()

### Series

The `Series` class serves as the base class for all data series that can be plotted. It manages the association between datetime values and data points. PyAlgoTrade includes several specialized series types:

- `LineMarker`: For plotting continuous lines (default for most data)
- `BuyMarker` and `SellMarker`: For displaying buy and sell points
- `CustomMarker`: For plotting custom markers
- `InstrumentMarker`: For displaying instrument prices
- `HistogramMarker`: For plotting histogram data (like MACD histograms)

Sources: [pyalgotrade/plotter.py:64-204]()

## Core Usage Patterns

### Creating a Basic Plot

The standard workflow for creating a basic strategy plot follows these steps:

```mermaid
sequenceDiagram
    participant Strat as Strategy
    participant Plot as StrategyPlotter
    participant Feed as BarFeed
    participant Sub as Subplot
    participant Fig as Matplotlib

    Note over Strat,Fig: Setup Phase
    Strat->>Plot: Create StrategyPlotter
    Plot-->>Strat: plotter instance
    
    Strat->>Plot: getInstrumentSubplot("symbol")
    Plot-->>Strat: instrumentSubplot
    
    Strat->>Sub: addDataSeries("indicator", dataSeries)
    
    Strat->>Plot: getOrCreateSubplot("custom")
    Plot-->>Strat: customSubplot
    
    Strat->>Sub: addDataSeries("metric", analyzerSeries)
    
    Note over Strat,Fig: Execution Phase
    Strat->>Feed: run()
    Feed-->>Strat: onBars() events
    Feed-->>Plot: onBarsProcessed() events
    
    Note over Strat,Fig: Visualization Phase
    Strat->>Plot: plot()
    Plot->>Fig: buildFigure()
    Plot->>Fig: autofmt_xdate()
    Plot->>Fig: show()
```

Sources: [samples/tutorial-5.py:1-29](), [pyalgotrade/plotter.py:425-460]()

### Customizing Subplots

You can create and customize different types of subplots:

1. **Instrument Subplots**: Display price data and buy/sell markers
   ```python
   # Get an instrument subplot
   instrumentSubplot = plt.getInstrumentSubplot("orcl")
   
   # Add a technical indicator
   instrumentSubplot.addDataSeries("SMA", myStrategy.getSMA())
   ```

2. **Custom Subplots**: Display technical indicators or analysis metrics
   ```python
   # Create a custom subplot
   customSubplot = plt.getOrCreateSubplot("indicators")
   
   # Add a technical indicator
   customSubplot.addDataSeries("RSI", myStrategy.getRSI())
   ```

3. **Portfolio Subplot**: Display equity curve (automatically created if plotPortfolio=True)
   ```python
   # Get the portfolio subplot
   portfolioSubplot = plt.getPortfolioSubplot()
   
   # Add a benchmark series
   portfolioSubplot.addDataSeries("Benchmark", benchmarkSeries)
   ```

Sources: [pyalgotrade/plotter.py:372-403](), [samples/tutorial-5.py:19-22]()

## Advanced Features

### Time Range Filtering

You can filter the time range displayed in the plot:

```python
# Plot only data between specified dates
plt.plot(fromDateTime=datetime(2000, 1, 1), toDateTime=datetime(2000, 12, 31))
```

Sources: [pyalgotrade/plotter.py:448-456]()

### Saving Plots

Instead of displaying plots interactively, you can save them to files:

```python
# Save the plot to a PNG file
plt.savePlot("strategy_results.png")

# Save with custom DPI and format
plt.savePlot("strategy_results.pdf", dpi=300, format="pdf")
```

This feature was added in version 0.20 of PyAlgoTrade.

Sources: [pyalgotrade/plotter.py:462-477](), [CHANGELOG:6]()

### Custom Plotting Functions

You can add custom functions to be plotted:

```python
# Add a custom function that returns a constant value
subplot.addCallback("Support Level", lambda bars: 50.0)
```

Sources: [pyalgotrade/plotter.py:240-247]()

## Relationship with Other Systems

The visualization system integrates with several other components of PyAlgoTrade:

```mermaid
flowchart LR
    A["Backtesting Strategy"] --> B["Bar Feeds"]
    A --> C["Technical Indicators"]
    A --> D["Strategy Analyzers"]
    A --> E["Broker/Orders"]
    
    B --> F["Visualization\nSystem"]
    C --> F
    D --> F
    E --> F
    
    subgraph "StrategyPlotter Components"
        F --> G["Instrument\nSubplots"]
        F --> H["Custom\nSubplots"]
        F --> I["Portfolio\nSubplot"]
    end
    
    G --> J["Charts\n& Plots"]
    H --> J
    I --> J
```

Sources: [pyalgotrade/plotter.py:314-366]()

## Implementation Details

### Event Subscription

The `StrategyPlotter` subscribes to two events from the strategy and broker:
1. `getBarsProcessedEvent()`: To be notified when bars are processed
2. `getOrderUpdatedEvent()`: To be notified when orders are updated

This allows the plotter to collect data points as the strategy executes.

Sources: [pyalgotrade/plotter.py:338-340]()

### Plot Generation

When the `plot()` or `savePlot()` methods are called, the following steps happen:
1. The datetimes are filtered based on optional start and end dates
2. A matplotlib figure is created with multiple subplots (one for each Subplot object)
3. Each Subplot plots its series to the corresponding matplotlib subplot
4. The figure is either displayed or saved to a file

Sources: [pyalgotrade/plotter.py:405-477]()

## Examples

### Basic Strategy Plotting

The following example shows how to plot a simple SMA crossover strategy:

```python
# Create a strategy plotter
plt = plotter.StrategyPlotter(myStrategy)

# Add the SMA to the instrument subplot
plt.getInstrumentSubplot("orcl").addDataSeries("SMA", myStrategy.getSMA())

# Add returns to a custom subplot
plt.getOrCreateSubplot("returns").addDataSeries("Simple returns", returnsAnalyzer.getReturns())

# Run the strategy
myStrategy.run()

# Plot the strategy
plt.plot()
```

This will produce a chart with the instrument price, SMA, and buy/sell signals in the top subplot, and returns in a second subplot.

Sources: [samples/tutorial-5.py:12-29]()

## Changelog

Key updates to the visualization system across PyAlgoTrade versions:

| Version | Change |
|---------|--------|
| 0.20    | Added `savePlot` to save plots to files |
| 0.18    | Added `buildFigureAndSubplots` to return the figure and subplots |
| 0.13    | Added support for autofmt_xdate on the figure before plotting |
| 0.13    | Added support for only building the figure for customization |
| 0.11    | Added datetime information to make it easier to plot using matplotlib |
| 0.3     | Initial support for plotting strategies (StrategyPlotter) |

Sources: [CHANGELOG:1-215]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/stratanalyzer.rst](doc/stratanalyzer.rst)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [pyalgotrade/__init__.py](pyalgotrade/__init__.py)
- [pyalgotrade/stratanalyzer/drawdown.py](pyalgotrade/stratanalyzer/drawdown.py)
- [pyalgotrade/stratanalyzer/sharpe.py](pyalgotrade/stratanalyzer/sharpe.py)
- [release-checklist.txt](release-checklist.txt)
- [setup.py](setup.py)
- [testcases/common.py](testcases/common.py)
- [testcases/doc_test.py](testcases/doc_test.py)
- [testcases/logger_test.py](testcases/logger_test.py)
- [travis/Dockerfile](travis/Dockerfile)

</details>



This page provides a comprehensive overview of the development and testing processes used in PyAlgoTrade. It covers the development environment setup, testing framework, continuous integration pipeline, and release management workflow. For information about implementing trading strategies, see [Strategies and Positions](#2.1), and for optimization techniques, see [Strategy Optimization](#5.2).

## Development Environment

PyAlgoTrade supports both Python 2.7 and Python 3.7 environments. The project uses a variety of dependencies that need to be installed for development.

### Dependencies

PyAlgoTrade requires several key libraries to function properly:

| Dependency | Purpose |
|------------|---------|
| NumPy/SciPy | Numerical computations and statistics |
| matplotlib | Plotting and visualization |
| pytz | Timezone handling |
| dateutil | Date manipulation utilities |
| requests | HTTP requests handling |
| ws4py | WebSocket client for live data |
| tornado | Asynchronous networking |
| tweepy | Twitter API integration |
| TA-Lib (optional) | Technical analysis functions |

These dependencies are defined in the setup script [setup.py:58-73]().

### Docker Development Environment

PyAlgoTrade provides Docker images to simplify development environment setup. This ensures consistency across development environments and eliminates "works on my machine" issues.

```mermaid
flowchart TD
    subgraph "Docker Development Environment"
        A["Docker Images"] --> B["Python 2.7 Image"]
        A --> C["Python 3.7 Image"]
        
        B --> D["Development Environment"]
        C --> D
        
        D --> E["Dependencies"]
        D --> F["PyAlgoTrade Source"]
        
        E --> G["Core Dependencies"]
        E --> H["Testing Dependencies"]
        
        G --> I["NumPy/SciPy"]
        G --> J["matplotlib"]
        G --> K["Other Libraries"]
        
        H --> L["tox"]
        H --> M["coverage"]
    end
```

The Docker images are built using [docker/Dockerfile]() and the build process is automated with [docker/build.sh](). The Docker images for development and testing are versioned and tagged according to the PyAlgoTrade version and Python version.

Sources: [docker/Dockerfile](), [docker/build.sh](), [setup.py](), [README.md]()

## Testing Framework

PyAlgoTrade employs a comprehensive testing framework to ensure code quality and functionality. The tests are organized by component and include unit tests, integration tests, and documentation tests.

### Test Organization

```mermaid
flowchart TD
    subgraph "Testing Framework"
        A["Tests"] --> B["Unit Tests"]
        A --> C["Integration Tests"]
        A --> D["Documentation Tests"]
        
        B --> E["Component Tests"]
        B --> F["Utility Tests"]
        
        C --> G["Strategy Tests"]
        C --> H["Feed Tests"]
        
        D --> I["Tutorial Tests"]
        D --> J["Sample Strategy Tests"]
        
        K["Common Test Utilities"] --> B
        K --> C
        K --> D
    end
```

The test cases are primarily located in the `testcases` directory. PyAlgoTrade uses Python's unittest framework for writing and running tests.

### Testing Utilities

PyAlgoTrade includes several utilities to simplify writing tests:

| Utility | Purpose |
|---------|---------|
| `common.run_cmd` | Executes shell commands and captures output |
| `common.run_python_code` | Runs Python code snippets |
| `common.run_sample_module` | Runs sample modules |
| `common.CopyFiles` | Context manager for file operations during tests |
| `common.TmpDir` | Context manager for temporary directories |

These utilities are defined in [testcases/common.py]() and are used throughout the test suite.

### Documentation Testing

PyAlgoTrade ensures that all code examples in documentation work as expected through comprehensive testing of tutorials and sample strategies:

```mermaid
flowchart LR
    A["Documentation Tests"] --> B["Tutorial Tests"]
    A --> C["Sample Strategy Tests"]
    
    B --> D["Tutorial 1"]
    B --> E["Tutorial 2"]
    B --> F["Tutorial 3"]
    B --> G["Tutorial 4"]
    
    C --> H["SMA Crossover"]
    C --> I["RSI2 Strategy"]
    C --> J["Bollinger Bands"]
    C --> K["Event Study"]
    C --> L["Market Timing"]
```

The documentation tests verify that the output of examples matches expected results, ensuring that all examples remain valid as the codebase evolves. These tests are defined in [testcases/doc_test.py]().

Sources: [testcases/common.py](), [testcases/doc_test.py](), [testcases/logger_test.py]()

## Continuous Integration

PyAlgoTrade uses Travis CI for continuous integration to automatically test changes and ensure code quality.

### CI/CD Pipeline

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub
    participant TravisCI
    participant Docker
    participant Coveralls
    
    Developer->>GitHub: Push code
    GitHub->>TravisCI: Trigger build
    TravisCI->>Docker: Pull test image
    TravisCI->>Docker: Build test container
    TravisCI->>Docker: Run tests
    Docker-->>TravisCI: Test results
    TravisCI->>Coveralls: Report coverage
    Coveralls-->>GitHub: Update coverage badge
    TravisCI-->>GitHub: Update build status
```

The CI pipeline is defined in [.travis.yml]() and uses Docker to create isolated test environments. This ensures consistent testing across different environments.

### Docker in CI

The CI process uses Docker to create isolated testing environments:

```mermaid
flowchart TD
    subgraph "CI Docker Setup"
        A["Travis CI"] --> B["Pull Docker Image"]
        B --> C["Build Test Container"]
        C --> D["Copy Source Code"]
        D --> E["Run Tests"]
        E --> F["Extract Coverage Data"]
        F --> G["Report to Coveralls"]
    end
```

The Docker image for CI is defined in [travis/Dockerfile]() and the test execution process is managed by the Travis configuration in [.travis.yml]().

Sources: [.travis.yml](), [travis/Dockerfile]()

## Release Management

PyAlgoTrade follows a structured release process to ensure quality and consistency.

### Release Process

```mermaid
flowchart TD
    A["Pre-Release Checks"] --> B["Run flake8"]
    A --> C["Run Tests"]
    A --> D["Check Coverage"]
    
    B --> E["Version Updates"]
    C --> E
    D --> E
    
    E --> F["Update __init__.py"]
    E --> G["Update setup.py"]
    E --> H["Update Dockerfiles"]
    E --> I["Update doc/conf.py"]
    
    F --> J["Build/Test Documentation"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Verification Tests"]
    K --> L["Package and Upload"]
    L --> M["Tag Release"]
    M --> N["Announce Release"]
```

The release process is documented in [release-checklist.txt]() and includes steps for ensuring code quality, updating version numbers, and verifying functionality before release.

### Version Management

Version numbers are maintained in several files that must be updated during the release process:

| File | Purpose |
|------|---------|
| `pyalgotrade/__init__.py` | Main package version |
| `setup.py` | Package metadata version |
| `doc/conf.py` | Documentation version |
| `docker/Dockerfile` | Docker image version |
| `docker/build.sh` | Docker build script version |
| `travis/Dockerfile` | CI Docker image version |

These files must be synchronized to ensure consistent versioning across the codebase.

Sources: [release-checklist.txt](), [pyalgotrade/__init__.py](), [setup.py](), [doc/conf.py]()

## Code Quality Tools

PyAlgoTrade uses several tools to maintain code quality throughout the development process.

### Static Analysis

The project uses flake8 for static code analysis to identify potential issues and enforce coding standards. This is part of the release checklist as shown in [release-checklist.txt:3]().

### Code Coverage

Code coverage is tracked using coverage.py and reported through Coveralls. The release checklist requires a minimum coverage threshold of 89% as noted in [release-checklist.txt:5]().

The coverage configuration is defined in a coverage.cfg file, which is referenced in the Travis CI configuration.

```mermaid
flowchart LR
    subgraph "Code Quality Tools"
        A["flake8"] --> B["Static Analysis"]
        C["coverage.py"] --> D["Code Coverage"]
        E["Coveralls"] --> F["Coverage Reporting"]
        
        B --> G["Pre-Release Checks"]
        D --> G
        F --> H["CI Feedback"]
    end
```

Sources: [release-checklist.txt](), [.travis.yml]()

## Sample Test Case Implementation

A typical test case in PyAlgoTrade extends the common TestCase class and uses utilities from the common module. Here's how test cases are structured:

```mermaid
classDiagram
    class TestCase {
        +setUp()
        +tearDown()
        +test_method1()
        +test_method2()
    }
    
    class CommonTestCase {
        +run_cmd()
        +run_python_code()
        +run_sample_module()
        +head_file()
        +tail_file()
    }
    
    class TutorialsTestCase {
        +testTutorial1()
        +testTutorial2()
        +testTutorial3()
        +testTutorial4()
    }
    
    class StratAnalyzerTestCase {
        +testSampleStrategyAnalyzer()
    }
    
    CommonTestCase <-- TestCase
    TestCase <-- TutorialsTestCase
    TestCase <-- StratAnalyzerTestCase
```

Test cases typically follow patterns such as:
1. Setup test environment (copying files, etc.)
2. Run test code
3. Assert expected results
4. Cleanup test environment

The majority of tests verify that code examples produce expected outputs to ensure they remain valid as the codebase evolves.

Sources: [testcases/doc_test.py](), [testcases/common.py]()

## Development Workflow

The typical development workflow for PyAlgoTrade follows this pattern:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Setup Environment"]
    B --> C["Implement Feature/Fix"]
    C --> D["Write Tests"]
    D --> E["Run Local Tests"]
    E -->|Tests Pass| F["Submit PR"]
    E -->|Tests Fail| C
    F --> G["CI Tests"]
    G -->|Tests Pass| H["Code Review"]
    G -->|Tests Fail| C
    H -->|Approved| I["Merge"]
    H -->|Changes Requested| C
```

When developing for PyAlgoTrade, developers should always:
1. Ensure tests cover new functionality
2. Verify that documentation remains accurate
3. Run the test suite locally before submitting a pull request
4. Ensure code quality by running flake8

Sources: [README.md](), [release-checklist.txt]()

## Docker Testing Environment

PyAlgoTrade uses Docker extensively for testing to ensure consistency across environments.

### Docker Testing Structure

```mermaid
flowchart TD
    subgraph "Docker Testing"
        A["pyalgotrade_testcases Container"] --> B["Source Code Mount"]
        A --> C["Test Dependencies"]
        
        B --> D["PyAlgoTrade Source"]
        B --> E["Testcases"]
        B --> F["Samples"]
        
        C --> G["Tox"]
        C --> H["Python Environment"]
        
        G --> I["Run Tests"]
        H --> I
        D --> I
        E --> I
        F --> I
        
        I --> J["Test Results"]
        I --> K["Coverage Data"]
    end
```

The Docker testing environment is configured in [travis/Dockerfile]() and executed through Travis CI as defined in [.travis.yml](). The Docker container runs tests in an isolated environment to ensure reproducibility.

Sources: [.travis.yml](), [travis/Dockerfile]()

## Generating Documentation

PyAlgoTrade documentation is built using Sphinx, a popular documentation generator for Python projects.

### Documentation Generation Process

```mermaid
flowchart LR
    A["Source Code"] --> B["Docstrings"]
    C["RST Files"] --> D["Sphinx"]
    B --> D
    D --> E["HTML Documentation"]
    D --> F["PDF Documentation"]
    
    subgraph "Documentation Sources"
        G["Code Comments"]
        H["Tutorial RST"]
        I["API Reference RST"]
        J["Sample Code"]
    end
    
    G --> B
    H --> C
    I --> C
    J --> C
```

The Sphinx configuration is defined in [doc/conf.py](). Documentation is generated from a combination of docstrings in the source code and RST (reStructuredText) files in the doc directory.

Sources: [doc/conf.py](), [doc/stratanalyzer.rst]()

## Summary

PyAlgoTrade maintains code quality through a combination of:

1. Comprehensive test suite with high code coverage
2. Continuous integration with Travis CI
3. Docker-based testing for environment consistency
4. Documentation testing to ensure examples remain valid
5. Static code analysis with flake8
6. Structured release process with quality checks

This development and testing infrastructure ensures that PyAlgoTrade remains reliable and consistent across different environments and use cases.

Sources: [.travis.yml](), [setup.py](), [release-checklist.txt](), [testcases/common.py](), [testcases/doc_test.py]()

---

# Page: Sample Strategies

# Sample Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/tutorial.rst](doc/tutorial.rst)
- [samples/bbands.py](samples/bbands.py)
- [samples/compinv-1.py](samples/compinv-1.py)
- [samples/csvfeed_1.py](samples/csvfeed_1.py)
- [samples/eventstudy.py](samples/eventstudy.py)
- [samples/sample-strategy-analyzer.output](samples/sample-strategy-analyzer.output)
- [samples/sample-strategy-analyzer.py](samples/sample-strategy-analyzer.py)
- [samples/sma_crossover_sample.py](samples/sma_crossover_sample.py)
- [samples/statarb_erniechan.output](samples/statarb_erniechan.output)
- [samples/statarb_erniechan.png](samples/statarb_erniechan.png)
- [samples/statarb_erniechan.py](samples/statarb_erniechan.py)
- [samples/technical-1.py](samples/technical-1.py)
- [samples/tutorial-5.png](samples/tutorial-5.png)
- [samples/tutorial-5.py](samples/tutorial-5.py)
- [samples/vwap_momentum.py](samples/vwap_momentum.py)

</details>



This page provides an overview of the sample trading strategies included with PyAlgoTrade. These strategies demonstrate how to implement common trading techniques using the framework and serve as practical examples that you can modify for your own purposes. For information about developing and executing your own strategies, see [Strategies and Positions](#2.1).

## Purpose and Types of Sample Strategies

PyAlgoTrade includes a collection of sample strategies ranging from basic examples used in the tutorial to more advanced implementations of common trading algorithms. These examples demonstrate:

1. Core framework concepts
2. Implementation of technical indicators
3. Common trading patterns and techniques
4. Strategy analysis and visualization

```mermaid
flowchart TD
    subgraph "Sample Strategies Categories"
        T["Tutorial Strategies"] --> B["Basic Strategies"]
        B --> I["Intermediate Strategies"]
        I --> A["Advanced Strategies"]
        
        B1["Price & Indicator Monitoring"] -.-> B
        B2["Simple Moving Average (SMA)"] -.-> B
        
        I1["Bollinger Bands"] -.-> I
        I2["VWAP Momentum"] -.-> I
        I3["RSI2"] -.-> I
        
        A1["Statistical Arbitrage"] -.-> A
        A2["Event Study"] -.-> A
        A3["Portfolio Allocation"] -.-> A
    end
```

Sources: `doc/tutorial.rst`, `samples/statarb_erniechan.py`, `samples/bbands.py`, `samples/vwap_momentum.py`, `samples/eventstudy.py`, `samples/compinv-1.py`

## Strategy Implementation Pattern

All PyAlgoTrade strategies follow a consistent implementation pattern:

```mermaid
classDiagram
    class Strategy {
        <<BacktestingStrategy>>
        +__init__(feed, ...)
        +onBars(bars)
        +run()
        +attachAnalyzer(analyzer)
        +getResult()
    }
    
    class BarFeed {
        +getCurrentBars()
        +getLastBar(instrument)
    }
    
    class Broker {
        +getCash()
        +getShares(instrument)
        +submitOrder()
    }
    
    class TechnicalIndicator {
        +getValue()
        +getValues()
    }
    
    class StrategyAnalyzer {
        +attached(strategy)
        +beforeOnBars()
        +afterOnBars()
    }
    
    Strategy "1" --> "1" BarFeed : processes
    Strategy "1" --> "1" Broker : executes orders
    Strategy "1" --> "*" TechnicalIndicator : calculates signals
    Strategy "1" --> "*" StrategyAnalyzer : evaluates performance
```

Sources: `doc/tutorial.rst:24-26`, `doc/tutorial.rst:67-73`

## Tutorial Strategies

The tutorial includes several simple strategies that demonstrate basic concepts:

### 1. Closing Price Monitor

A simple strategy that prints the closing prices of a stock:

[doc/tutorial.rst:68-70]()

This strategy illustrates:
- Basic strategy structure
- Accessing bar data
- Processing price information

### 2. SMA Monitoring

A strategy that calculates and prints SMA values:

[doc/tutorial.rst:81-86]()

This strategy demonstrates:
- Adding technical indicators to a strategy
- Accessing indicator values
- Handling initialization periods (when indicators return None)

### 3. SMA Trading

A strategy that generates trading signals based on price and SMA crossovers:

[doc/tutorial.rst:116-117]()

Trading logic:
- Enter a long position when price crosses above SMA
- Exit the position when price crosses below SMA

Sources: `doc/tutorial.rst:66-124`

## Technical Analysis Strategies

### SMA Crossover Strategy

The SMA Crossover is a classic technical analysis strategy that buys when the price crosses above a Simple Moving Average and sells when it crosses below.

```mermaid
sequenceDiagram
    participant Feed as "BarFeed"
    participant Strategy as "SMACrossOver"
    participant SMA as "SMA Indicator"
    participant Broker
    
    Feed->>Strategy: onBars(bars)
    activate Strategy
    Strategy->>SMA: update(close)
    SMA-->>Strategy: current SMA value
    
    alt price > SMA and no position
        Strategy->>Broker: enterLong(instrument, shares)
        Broker-->>Strategy: position
    else price < SMA and position exists
        Strategy->>Broker: exitPosition()
    end
    deactivate Strategy
    
    Note over Strategy: Continues processing each bar
```

The strategy uses a simple condition:
- If the closing price is above the SMA, go long
- If the closing price is below the SMA and we have a position, exit

This strategy can be analyzed with standard performance metrics:

[samples/sma_crossover_sample.py:17-25]()

Sources: `samples/sma_crossover_sample.py`, `doc/tutorial.rst:110-134`

### Bollinger Bands Strategy

The Bollinger Bands strategy uses volatility-based bands to generate trading signals:

[samples/bbands.py:11-43]()

Trading logic:
- Buy when price falls below the lower band
- Sell when price rises above the upper band

Performance analysis shows the strategy's Sharpe ratio:

[samples/bbands.py:63-64]()

Sources: `samples/bbands.py`

### VWAP Momentum Strategy

The VWAP (Volume-Weighted Average Price) Momentum strategy trades based on price deviations from VWAP:

[samples/vwap_momentum.py:10-32]()

Trading logic:
- Buy when price is above VWAP by a threshold percentage
- Sell when price is below VWAP by a threshold percentage

Sources: `samples/vwap_momentum.py`

### RSI2 Strategy

The RSI2 strategy uses a 2-period Relative Strength Index for mean reversion:

[doc/tutorial.rst:151-156]()

This strategy demonstrates parameter optimization with multiple variables:
- Entry SMA (150-250)
- Exit SMA (5-15)
- RSI period (2-10)
- Oversold threshold (5-25)
- Overbought threshold (75-95)

Sources: `doc/tutorial.rst:149-157`, `doc/tutorial.rst:172-173`

## Advanced Strategies

### Statistical Arbitrage (Pairs Trading)

The statistical arbitrage strategy implements a pairs trading approach based on Ernie Chan's methodology:

```mermaid
flowchart TD
    subgraph "Statistical Arbitrage Process"
        A["Calculate Hedge Ratio"] --> B["Calculate Spread"]
        B --> C["Calculate Mean & Std"]
        C --> D["Calculate Z-Score"]
        
        D --> E{"Evaluate Z-Score"}
        
        E -->|"Z-Score ≤ -2"| F["Buy Spread (Long GLD, Short GDX)"]
        E -->|"Z-Score ≥ 2"| G["Sell Spread (Short GLD, Long GDX)"]
        E -->|"|Z-Score| ≤ 1"| H["Close Position"]
        
        F --> E
        G --> E
        H --> E
    end
```

Key components:
1. The `StatArbHelper` class ([samples/statarb_erniechan.py:21-71]()) handles the mathematical calculations:
   - Calculates hedge ratio using linear regression
   - Computes the spread between two instruments
   - Determines the z-score for mean reversion signals

2. The `StatArb` strategy class ([samples/statarb_erniechan.py:74-135]()) implements trading logic:
   - Buys the spread when z-score <= -2
   - Sells the spread when z-score >= 2
   - Closes positions when |z-score| <= 1

Sources: `samples/statarb_erniechan.py`

### Event Study

The event study strategy identifies gapped down prices that are still above their moving averages:

[samples/eventstudy.py:13-51]()

This strategy demonstrates:
- Event-driven analysis
- Statistical significance of price movements around specific events
- Using PyAlgoTrade's event profiler

Sources: `samples/eventstudy.py`

### Portfolio Allocation Strategy

This strategy demonstrates a simple portfolio allocation approach:

[samples/compinv-1.py:10-26]()

Key features:
- Fixed asset allocation based on predefined weights
- One-time portfolio construction using market orders
- Performance evaluation using returns and Sharpe ratio

Sources: `samples/compinv-1.py`

## Strategy Analysis and Visualization

PyAlgoTrade provides robust tools for analyzing and visualizing strategy performance:

### Strategy Analyzers

The sample-strategy-analyzer demonstrates how to attach multiple analyzers to evaluate performance:

[samples/sample-strategy-analyzer.py:19-26]()

Common analyzers include:
- Returns: Calculates cumulative and period returns
- Sharpe Ratio: Measures risk-adjusted returns
- Drawdown: Tracks maximum drawdowns and their duration
- Trades: Provides statistics on individual trades

Sample output from analyzers:

```
Final portfolio value: $1295462.60
Cumulative returns: 29.55 %
Sharpe ratio: 0.70
Max. drawdown: 24.58 %
Longest drawdown duration: 277 days, 0:00:00

Total trades: 13
Avg. profit: $14391
Profits std. dev.: $127520
Max. profit: $420782
Min. profit: $-89317
```

Sources: `samples/sample-strategy-analyzer.py`, `samples/sample-strategy-analyzer.output`

### Strategy Visualization

PyAlgoTrade allows for strategy visualization with the `StrategyPlotter`:

```mermaid
flowchart TD
    subgraph "Strategy Visualization Process"
        A["Create Strategy Instance"] --> B["Attach StrategyPlotter"]
        B --> C["Add Data Series to Subplots"]
        C --> D["Run Strategy"]
        D --> E["Plot Results"]
        
        F1["Instrument Subplots\n(Price + Indicators)"] -.-> C
        F2["Returns Subplot\n(Performance Metrics)"] -.-> C
        F3["Custom Subplots\n(Strategy-specific Data)"] -.-> C
    end
```

The tutorial demonstrates how to visualize strategy results:

[samples/tutorial-5.py:18-22]()

Visualization capabilities include:
- Price charts with technical indicators
- Performance metrics over time
- Custom data visualization for strategy-specific information

Sources: `samples/tutorial-5.py`, `samples/statarb_erniechan.py:154-157`

## Running and Testing Sample Strategies

Sample strategies can be run using a common pattern:

1. Create a bar feed
2. Initialize the strategy with appropriate parameters
3. Attach analyzers
4. Run the strategy
5. Analyze and visualize results

Example workflow:

[samples/bbands.py:46-67]()

Sources: `doc/tutorial.rst:237-259`, `samples/bbands.py:46-67`, `samples/vwap_momentum.py:35-59`

## Optimization Techniques

The tutorial demonstrates how to optimize strategy parameters using:

1. Local optimization:
[doc/tutorial.rst:215-225]()

2. Distributed optimization:
[doc/tutorial.rst:176-188]()

The optimization process identifies optimal parameters by evaluating the strategy across a parameter grid:

```mermaid
flowchart TD
    subgraph "Strategy Optimization Process"
        A["Define Parameter Ranges"] --> B["Generate Parameter Combinations"]
        B --> C["Create Worker Processes"]
        C --> D["Evaluate Strategy with Parameters"]
        D --> E["Collect Results"]
        E --> F["Identify Best Parameters"]
        
        G["Local Optimization\n(pyalgotrade.optimizer.local)"] -.-> C
        H["Distributed Optimization\n(pyalgotrade.optimizer.server)"] -.-> C
    end
```

Sources: `doc/tutorial.rst:137-234`

## Best Practices from Sample Strategies

The sample strategies demonstrate several best practices:

1. **Clear separation of concerns**:
   - Mathematical calculations separate from trading logic (StatArbHelper in statistical arbitrage)
   - Technical indicator initialization in constructor
   - Trading logic in onBars method

2. **Risk management**:
   - Position sizing based on available cash
   - Exit criteria for losing positions
   - Mean reversion for avoiding excessive exposure

3. **Performance evaluation**:
   - Multiple analyzers for comprehensive assessment
   - Sharpe ratio for risk-adjusted returns
   - Trade statistics for process improvement

4. **Visualization for analysis**:
   - Plotting price with indicators for signal validation
   - Performance metrics visualization
   - Custom data series plotting for strategy-specific insights

Sources: `samples/statarb_erniechan.py`, `samples/bbands.py`, `samples/sample-strategy-analyzer.py`

## Summary

The sample strategies provided by PyAlgoTrade demonstrate a progression from basic to advanced trading techniques:

1. **Tutorial strategies** teach framework fundamentals
2. **Technical analysis strategies** show practical indicator applications 
3. **Advanced strategies** demonstrate sophisticated trading approaches
4. **Analysis and visualization tools** enable strategy evaluation

By studying these sample strategies, you can understand how to implement common trading patterns and develop your own customized strategies using PyAlgoTrade.