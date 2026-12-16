<!-- source: DeepWiki mcp.deepwiki.com · repo mementum/backtrader · page 1 Overview · fetched 2026-11-19 -->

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

