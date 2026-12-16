<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wondertrader · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [images/bt_details.png](images/bt_details.png)
- [images/bt_signals.png](images/bt_signals.png)
- [images/bt_summary.png](images/bt_summary.png)
- [images/logo_qcode_noad.jpg](images/logo_qcode_noad.jpg)
- [images/schedule.jpg](images/schedule.jpg)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Includes/WTSVersion.h](src/Includes/WTSVersion.h)
- [src/QuoteFactory/CMakeLists.txt](src/QuoteFactory/CMakeLists.txt)
- [src/QuoteFactory/copyfiles.bat](src/QuoteFactory/copyfiles.bat)
- [src/README.md](src/README.md)
- [src/TestUnits/CMakeLists.txt](src/TestUnits/CMakeLists.txt)
- [src/WtBtPorter/CMakeLists.txt](src/WtBtPorter/CMakeLists.txt)
- [src/WtBtRunner/CMakeLists.txt](src/WtBtRunner/CMakeLists.txt)
- [src/WtDataStorage/CMakeLists.txt](src/WtDataStorage/CMakeLists.txt)
- [src/WtDataStorageAD/CMakeLists.txt](src/WtDataStorageAD/CMakeLists.txt)
- [src/WtDtPorter/CMakeLists.txt](src/WtDtPorter/CMakeLists.txt)
- [src/WtDtPorter/copyfiles.bat](src/WtDtPorter/copyfiles.bat)
- [src/WtExecMon/CMakeLists.txt](src/WtExecMon/CMakeLists.txt)
- [src/WtPorter/CMakeLists.txt](src/WtPorter/CMakeLists.txt)
- [src/WtPorter/copyfiles.bat](src/WtPorter/copyfiles.bat)
- [src/WtRunner/CMakeLists.txt](src/WtRunner/CMakeLists.txt)
- [updatelog.md](updatelog.md)

</details>



WonderTrader is a high-performance quantitative trading framework designed for professional institutions. This document provides a comprehensive overview of WonderTrader's architecture, core components, and key features.

The framework supports various trading strategies across multiple frequencies, from low-frequency to ultra-high-frequency trading, with a focus on efficiency, reliability, and performance. WonderTrader is built on a C++ core with Python bindings through [wtpy](https://github.com/wondertrader/wtpy).

For specific details about installation and configuration, see [Getting Started](#1.2).

## System Architecture

WonderTrader follows a modular architecture designed for high performance, flexibility, and reliability. The system is composed of multiple specialized components that work together to provide a complete trading solution.

```mermaid
graph TD
    subgraph "Core Components"
        WtCore["WtCore - Trading Core"]
        WtBtCore["WtBtCore - Backtesting Core"]
        WtUftCore["WtUftCore - Ultra-Fast Trading Core"]
        WtDtCore["WtDtCore - Data Core"]
    end
    
    subgraph "Data Management"
        WtDataStorage["WtDataStorage - Data Storage"]
        WtDataReader["WtDataReader - Data Access"]
        HisDataReplayer["HisDataReplayer - Historical Data Replay"]
        WtDtServo["WtDtServo - Data Services"]
    end
    
    subgraph "Trading Interface"
        TraderAdapter["TraderAdapter - Trading Platform Connectors"]
        ParserAdapter["ParserAdapter - Market Data Parsers"]
        WtExecMon["WtExecMon - Execution Monitor"]
        WtExeFact["WtExeFact - Execution Factory"]
    end
    
    subgraph "Strategy Execution"
        WtCtaEngine["WtCtaEngine - CTA Strategies"]
        WtHftEngine["WtHftEngine - HFT Strategies"]
        WtSelEngine["WtSelEngine - SEL Strategies"]
        WtUftEngine["WtUftEngine - UFT Strategies"]
    end
    
    subgraph "Interface Layers"
        WtPorter["WtPorter - Runtime API"]
        WtBtPorter["WtBtPorter - Backtesting API"]
        WtDtPorter["WtDtPorter - Data API"]
        wtpy["wtpy - Python Framework"]
    end

    WtCore --> WtCtaEngine
    WtCore --> WtHftEngine
    WtCore --> WtSelEngine
    WtUftCore --> WtUftEngine
    
    WtDataStorage --> WtDataReader
    WtDataReader --> HisDataReplayer
    WtDataReader --> WtDtServo
    
    WtCore -.-> TraderAdapter
    WtCore -.-> ParserAdapter
    WtCore -.-> WtExecMon
    WtExecMon -.-> WtExeFact
    
    WtCore --> WtPorter
    WtBtCore --> WtBtPorter
    WtDtCore --> WtDtPorter
    
    WtPorter --> wtpy
    WtBtPorter --> wtpy
    WtDtPorter --> wtpy
```

Sources: [README.md:9-18](), [src/CMakeLists.txt:56-116](), [src/README.md:17-42]()

### Core Components

The core of WonderTrader is composed of several specialized components:

1. **WtCore** - The main trading engine that handles real-time trading operations
2. **WtBtCore** - The backtesting engine for strategy simulation and testing
3. **WtUftCore** - The ultra-fast trading engine optimized for ultra-low latency trading
4. **WtDtCore** - The data core for market data management
5. **WTSUtils** and **WTSTools** - Base utility libraries providing common functionality

Each core component is designed to fulfill a specific role in the trading ecosystem while maintaining high performance and reliability.

Sources: [src/CMakeLists.txt:56-60](), [src/README.md:24-27](), [README.md:18-28]()

### Trading Engine Architecture

WonderTrader features four distinct trading engines, each optimized for specific trading styles and frequencies:

```mermaid
classDiagram
    class WtEngine {
        +init()
        +run()
        +on_tick()
        +on_bar()
        +on_init()
        +on_session_begin()
        +on_session_end()
    }
    
    class WtCtaEngine {
        +addContext()
        +getContext()
        +on_schedule()
        +handle_pos_change()
    }
    
    class WtHftEngine {
        +addContext()
        +getContext()
        +handle_push_order_detail()
        +handle_push_order_queue()
        +handle_push_transaction()
    }
    
    class WtSelEngine {
        +addContext()
        +getContext()
        +on_minute_end()
        +handle_pos_change()
    }
    
    class WtUftEngine {
        +addContext()
        +getContext()
        +notify_params_update()
    }
    
    WtEngine <|-- WtCtaEngine
    WtEngine <|-- WtHftEngine
    WtEngine <|-- WtSelEngine
    WtEngine <|.. WtUftEngine
```

Sources: [README.md:22-28](), [src/README.md:58-63](), [updatelog.md:15-16]()

1. **CTA Engine** (WtCtaEngine): Designed for synchronous strategies where each event is processed sequentially. Suitable for single-instrument timing and lower-frequency trading with typical latency in microseconds.

2. **SEL Engine** (WtSelEngine): Designed for asynchronous strategies with multiple instruments and complex calculations. Suitable for multi-factor selection strategies and cross-sectional strategies.

3. **HFT Engine** (WtHftEngine): Designed for high-frequency trading with system latency between 1-2 microseconds. Event-driven model optimized for speed.

4. **UFT Engine** (WtUftEngine): Designed for ultra-high-frequency trading with system latency under 200 nanoseconds. Highly optimized for extremely low latency.

Sources: [README.md:22-28](), [updatelog.md:15-16](), [updatelog.md:92-98](), [updatelog.md:101-119]()

## Data Management System

WonderTrader's data management system is designed to efficiently handle real-time and historical market data, supporting both storage and retrieval.

```mermaid
graph TD
    subgraph "Data Sources"
        ParserAdapters["Market Data Parsers"]
        HistoricalData["Historical Data Files"]
    end
    
    subgraph "Data Processing"
        WtDataStorage["WtDataStorage"] 
        WtDataStorageAD["WtDataStorageAD (7x24 Markets)"]
        QuoteFactory["QuoteFactory - Data Processor"]
    end
    
    subgraph "Data Access"
        WtDtServo["WtDtServo - Data Services"]
        WtDataReader["WtDataReader"]
    end
    
    ParserAdapters -->|"Real-time Data"| QuoteFactory
    QuoteFactory -->|"Store"| WtDataStorage
    QuoteFactory -->|"Store 7x24 Markets"| WtDataStorageAD
    
    HistoricalData -->|"Load"| WtDataReader
    WtDataStorage -.->|"Read"| WtDataReader
    WtDataStorageAD -.->|"Read"| WtDataReader
    
    WtDataReader -->|"Provide Data"| WtDtServo
```

Sources: [src/CMakeLists.txt:74-78](), [src/README.md:28-36](), [updatelog.md:101-104]()

### Data Storage Components

1. **WtDataStorage** - Standard data storage engine for storing and retrieving market data
2. **WtDataStorageAD** - Advanced data storage engine optimized for 24/7 trading markets introduced in v0.9.0
3. **QuoteFactory** - Application for processing and storing market data from various sources

The data storage system uses memory-mapped files (mmap) for high-performance real-time data handling and provides efficient caching of historical data in memory.

Sources: [updatelog.md:102-104](), [src/README.md:30-34](), [README.md:49-50]()

### Data Access Services

1. **WtDataReader** - Core component for reading historical data
2. **WtDtServo** - Service for data access, providing APIs for retrieving market data by time range or count
3. **HisDataReplayer** - Component for replaying historical data in backtesting

The data services provide interfaces for retrieving various types of market data (bars, ticks, order details) with support for efficient caching to minimize disk I/O.

Sources: [updatelog.md:145-147](), [src/README.md:36](), [README.md:48-50]()

## Execution System

The execution system in WonderTrader is responsible for translating strategy signals into orders sent to the market. It features a signal-execution separation mechanism that allows for flexible order routing and execution.

```mermaid
sequenceDiagram
    participant Strategy as "Trading Strategy"
    participant Context as "Strategy Context"
    participant Engine as "Trading Engine"
    participant Executer as "Order Executor"
    participant Risk as "Risk Control"
    participant Trader as "TraderAdapter"
    participant Market as "Trading Platform"
    
    Strategy->>Context: Generate Trading Signal
    Context->>Engine: Notify Position Change
    Engine->>Executer: Set Target Position
    Executer->>Risk: Check Risk Limits
    Risk->>Executer: Apply Risk Scale
    Executer->>Trader: Place Orders
    Trader->>Market: Send Orders to Market
    
    Market-->>Trader: Order Status Updates
    Trader-->>Executer: Order Feedback
    Executer-->>Engine: Position Updates
    Engine-->>Context: Update Strategy Position
    Context-->>Strategy: Position Feedback
```

Sources: [README.md:31-33](), [src/README.md:51-55](), [updatelog.md:93-94](), [updatelog.md:147-151]()

### Execution Components

1. **WtExecMon** - Execution monitor module that can function independently to provide execution services
2. **WtExeFact** - Factory module providing various execution algorithms and units
3. **TraderAdapter** - Base adapters for interacting with different trading platforms
4. **ExecutionUnits** - Specialized units implementing different execution algorithms:
   - Simple execution unit
   - TWAP (Time Weighted Average Price) 
   - Minimum impact unit
   - Difference execution unit

The execution system supports multiple trading accounts simultaneously, providing a "M+1+N" architecture where multiple strategies share the same execution channel.

Sources: [src/README.md:51-55](), [updatelog.md:151-152](), [README.md:79-86]()

## Risk Management

WonderTrader incorporates comprehensive risk management at multiple levels:

1. **Portfolio-level Risk Control** - Controls risk based on virtual capital for a portfolio
2. **Channel Flow Control** - Controls order flow rates to address compliance risks
3. **Account Fund Risk Control** - Traditional account balance-based risk controls
4. **Emergency Manual Intervention** - Interface for emergency human intervention
5. **Clutch Mechanism** - Can disconnect signal execution from strategy logic for observation

The risk management system can automatically handle abnormal situations like self-matching (when buy and sell orders from the same account match against each other) with a self-trade circuit breaker mechanism.

Sources: [README.md:53-58](), [updatelog.md:115-117]()

## Backtesting Framework

The backtesting system allows for historical simulation of trading strategies with realistic order matching and comprehensive performance analysis.

```mermaid
graph TD
    subgraph "Backtesting Configuration"
        Config["Configuration Files"]
        HistData["Historical Data"]
        Strategies["Strategy Parameters"]
    end
    
    subgraph "Backtesting Core (WtBtCore)"
        HisDataReplayer["HisDataReplayer"]
        StrategyMockers["Strategy Mockers"]
    end
    
    subgraph "Strategy Mockers"
        CtaMocker["CTA Strategy Mocker"]
        HftMocker["HFT Strategy Mocker"]
        SelMocker["SEL Strategy Mocker"]
        UftMocker["UFT Strategy Mocker"]
    end
    
    subgraph "Output Analysis"
        Results["Trading Results"]
        Metrics["Performance Metrics"]
        Visualization["Performance Visualization"]
    end
    
    Config --> HisDataReplayer
    HistData --> HisDataReplayer
    Strategies --> StrategyMockers
    
    HisDataReplayer --> CtaMocker
    HisDataReplayer --> HftMocker
    HisDataReplayer --> SelMocker
    HisDataReplayer --> UftMocker
    
    CtaMocker --> Results
    HftMocker --> Results
    SelMocker --> Results
    UftMocker --> Results
    
    Results --> Metrics
    Metrics --> Visualization
```

Sources: [src/README.md:18-23](), [README.md:42-45](), [updatelog.md:138-140]()

### Key Backtesting Features

1. **Multi-language Support** - Supports both C++ and Python strategies in the same backtesting engine
2. **High-performance** - Written in C++ for maximum speed
3. **Comprehensive Strategy Support** - All types of strategies (CTA, SEL, HFT, UFT) can be backtested
4. **Realistic Simulation** - Support for slippage, transaction costs, and custom order matching
5. **Performance Analysis** - Detailed metrics including trades, drawdowns, and Sharpe ratio
6. **Visualization** - Visual analysis of performance metrics and trades through WtBtSnooper

The backtesting framework supports continuous backtesting in a single process, allowing for efficient testing of multiple strategies without restarting.

Sources: [README.md:42-45](), [updatelog.md:138-140](), [updatelog.md:146-153]()

## Supported Trading Platforms

WonderTrader supports a wide range of trading platforms through its adapter system:

### Futures
- CTP (China Financial Futures Exchange)
- CTPMini
- Femas
- Xele (multicast market data only)
- YiDa

### Options
- CTPOpt
- Jinzheng maOpt
- QWIN

### Stocks
- XTP (Zhongtai Securities)
- XTPXAlgo (Zhongtai Securities Algorithmic Trading)
- HXQD (Huaxin Securities)
- ATP (Huarui)
- OES (Kuanrui)

Sources: [README.md:103-119]()

## Version Information

WonderTrader is currently at version 0.9.9, as defined in [src/Includes/WTSVersion.h:3-8]().

## Summary

WonderTrader is a comprehensive quantitative trading framework designed for professional institutions. Its modular architecture, performance-focused design, and extensive feature set make it suitable for a wide range of trading strategies and market conditions.

Key strengths include:
1. Multiple specialized trading engines for different trading frequencies
2. Efficient data management with support for real-time and historical data
3. Flexible execution system with signal-execution separation
4. Comprehensive risk management capabilities
5. High-performance backtesting framework
6. Support for multiple trading platforms
7. Python integration through wtpy

For more details on using WonderTrader, refer to the [Getting Started](#1.2) guide and other sections of this documentation.

Sources: [README.md:9-18](), [README.md:150-153]()

---

