<!-- source: DeepWiki mcp.deepwiki.com · repo gbeced/pyalgotrade · page 1 Overview · fetched 2026-11-12 -->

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

