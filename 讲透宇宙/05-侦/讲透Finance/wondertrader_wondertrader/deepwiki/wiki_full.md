# Page: Overview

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

# Page: System Architecture

# System Architecture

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
- [src/WtCore/WtCtaEngine.cpp](src/WtCore/WtCtaEngine.cpp)
- [src/WtCore/WtCtaEngine.h](src/WtCore/WtCtaEngine.h)
- [src/WtCore/WtEngine.cpp](src/WtCore/WtEngine.cpp)
- [src/WtCore/WtEngine.h](src/WtCore/WtEngine.h)
- [src/WtCore/WtHftEngine.cpp](src/WtCore/WtHftEngine.cpp)
- [src/WtCore/WtHftEngine.h](src/WtCore/WtHftEngine.h)
- [src/WtCore/WtSelEngine.cpp](src/WtCore/WtSelEngine.cpp)
- [src/WtCore/WtSelEngine.h](src/WtCore/WtSelEngine.h)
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



This document provides a comprehensive overview of the WonderTrader architecture, detailing the core components, their interactions, and the data flow throughout the system. WonderTrader is a high-performance quantitative trading framework designed for professional institutions, supporting various trading strategies from low-frequency to ultra-high-frequency trading.

For implementation details of specific trading strategies, see [Strategy Development](#3), and for data management implementation details, see [Data Management](#4).

## 1. High-Level System Overview

WonderTrader is built with a modular, extensible architecture, featuring multiple specialized trading engines to support different trading styles, a comprehensive data management system, and pluggable execution components.

```mermaid
flowchart TB
    subgraph "Core Components"
        WtCore["WtCore - Trading Core"]
        WtBtCore["WtBtCore - Backtesting Core"]
        WtUftCore["WtUftCore - Ultra-Fast Trading Core"]
        WtDtCore["WtDtCore - Data Core"]
    end
    
    subgraph "Trading Engines"
        WtCtaEngine["WtCtaEngine - CTA Strategies"]
        WtHftEngine["WtHftEngine - HFT Strategies"]
        WtSelEngine["WtSelEngine - SEL Strategies"]
        WtUftEngine["WtUftEngine - UFT Strategies"]
    end
    
    subgraph "Data Management"
        WtDataStorage["WtDataStorage - Data Storage"]
        HisDataReplayer["HisDataReplayer - Historical Data Replay"]
        WtDtServo["WtDtServo - Data Services"]
    end
    
    subgraph "Trading Interface"
        TraderAdapter["TraderAdapter - Trading Platform Connectors"]
        ParserAdapter["ParserAdapter - Market Data Parsers"]
        WtExecMon["WtExecMon - Execution Monitor"]
        WtExeFact["WtExeFact - Execution Factory"]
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
    
    WtCtaEngine --> WtExecMon
    WtHftEngine --> TraderAdapter
    WtSelEngine --> WtExecMon
    
    WtDataStorage --> HisDataReplayer
    HisDataReplayer --> WtDtServo
    
    ParserAdapter --> WtCore
    WtExecMon --> WtExeFact
    WtExeFact --> TraderAdapter
    
    WtCore --> WtPorter
    WtBtCore --> WtBtPorter
    WtDtCore --> WtDtPorter
    
    WtPorter --> wtpy
    WtBtPorter --> wtpy
    WtDtPorter --> wtpy
```

Sources: [README.md:17-49](), [src/CMakeLists.txt:57-116](), [src/README.md:16-88]()

## 2. Engine Architecture

WonderTrader includes multiple specialized trading engines that inherit from the base `WtEngine` class. Each engine is designed for specific trading requirements and strategies.

```mermaid
classDiagram
    class WtEngine {
        +init(WTSVariant*, IBaseDataMgr*, WtDtMgr*, IHotMgr*, EventNotifier*)
        +run()
        +on_tick(const char*, WTSTickData*)
        +on_bar(const char*, const char*, uint32_t, WTSBarStruct*)
        +on_init()
        +on_session_begin()
        +on_session_end()
        #_cur_date: uint32_t
        #_cur_time: uint32_t
        #_cur_tdate: uint32_t
        #_data_mgr: WtDtMgr*
    }
    
    class WtCtaEngine {
        -_ctx_map: ContextMap
        -_tm_ticker: WtCtaRtTicker*
        -_exec_mgr: WtExecuterMgr
        -_cfg: WTSVariant*
        +handle_pos_change(const char*, const char*, double)
        +on_schedule(uint32_t, uint32_t)
        +addContext(CtaContextPtr)
        +getContext(uint32_t)
    }
    
    class WtHftEngine {
        -_ctx_map: ContextMap
        -_tm_ticker: WtHftRtTicker*
        -_cfg: WTSVariant*
        +handle_push_order_detail(WTSOrdDtlData*)
        +handle_push_order_queue(WTSOrdQueData*)
        +handle_push_transaction(WTSTransData*)
        +addContext(HftContextPtr)
        +getContext(uint32_t)
    }
    
    class WtSelEngine {
        -_tasks: map~uint32_t,TaskInfoPtr~
        -_ctx_map: ContextMap
        -_exec_mgr: WtExecuterMgr
        -_terminated: bool
        -_tm_ticker: WtSelRtTicker*
        -_cfg: WTSVariant*
        +addContext(SelContextPtr, uint32_t, uint32_t, TaskPeriodType, bool, const char*, const char*)
        +getContext(uint32_t)
        +on_minute_end(uint32_t, uint32_t)
        +handle_pos_change(const char*, const char*, double)
    }
    
    WtEngine <|-- WtCtaEngine
    WtEngine <|-- WtHftEngine
    WtEngine <|-- WtSelEngine
```

The engine architecture provides specialized functionality for different trading strategies:

1. **WtCtaEngine (CTA Engine)**: Synchronous strategy engine for traditional trading strategies that work with fewer instruments and have faster calculation logic. Typical applications include single-instrument timing or medium-frequency arbitrage.

2. **WtHftEngine (HFT Engine)**: High-frequency trading engine for low-latency strategies. System latency is approximately 1-2 microseconds. Provides access to L2 market data (order queue, order details, transactions).

3. **WtSelEngine (SEL Engine)**: Asynchronous strategy engine for strategies involving numerous instruments with time-consuming calculation logic. Typical applications include multi-factor stock selection or cross-sectional strategies.

4. **WtUftEngine (UFT Engine)**: Ultra-fast trading engine for ultra-low latency strategies with system latency under 200 nanoseconds.

Sources: [src/WtCore/WtEngine.h:81-334](), [src/WtCore/WtCtaEngine.h:17-97](), [src/WtCore/WtHftEngine.h:23-78](), [src/WtCore/WtSelEngine.h:43-106](), [README.md:22-28]()

## 3. Strategy Context Architecture

Strategy contexts serve as the interface between strategies and the trading engine, providing data access and execution capabilities while abstracting away the underlying implementation details.

```mermaid
flowchart TD
    subgraph "Strategy Contexts"
        CtaContext["CtaContext - CTA Strategy Context"]
        HftContext["HftContext - HFT Strategy Context"]
        SelContext["SelContext - SEL Strategy Context"]
        UftContext["UftContext - UFT Strategy Context"]
    end
    
    subgraph "Trading Engines"
        WtCtaEngine["WtCtaEngine"]
        WtHftEngine["WtHftEngine"]
        WtSelEngine["WtSelEngine"]
        WtUftEngine["WtUftEngine"]
    end
    
    subgraph "User Strategies"
        CtaStrategy["CTA Strategy Implementations"]
        HftStrategy["HFT Strategy Implementations"]
        SelStrategy["SEL Strategy Implementations"]
        UftStrategy["UFT Strategy Implementations"]
    end
    
    CtaStrategy --> CtaContext
    HftStrategy --> HftContext
    SelStrategy --> SelContext
    UftStrategy --> UftContext
    
    CtaContext --> WtCtaEngine
    HftContext --> WtHftEngine
    SelContext --> WtSelEngine
    UftContext --> WtUftEngine
    
    subgraph "Data Access"
        HistoricalData["Historical Data Access"]
        RealTimeData["Real-time Data Access"]
    end
    
    CtaContext --> HistoricalData
    CtaContext --> RealTimeData
    HftContext --> RealTimeData
    SelContext --> HistoricalData
    SelContext --> RealTimeData
    UftContext --> RealTimeData
```

Each strategy context implements:

- Data access methods (get bars, ticks, L2 data)
- Position management methods (set target positions)
- Event handling (on_tick, on_bar, on_init, etc.)
- Context-specific functionality tailored to the strategy type

The context caches data for strategies, making data access efficient. Strategies only need to set target positions, and the backend automatically executes the trades.

Sources: [README.md:30-33](), [src/WtCore/WtCtaEngine.cpp:125-181](), [src/WtCore/WtHftEngine.cpp:62-67](), [src/WtCore/WtSelEngine.cpp:373-408]()

## 4. Data Management System

The data management system in WonderTrader is designed to efficiently store, retrieve, and process market data in both real-time and historical contexts.

```mermaid
flowchart TB
    subgraph "Data Sources"
        MarketDataFeeds["Market Data Feeds"]
        HistoricalFiles["Historical Data Files"]
        DatabaseSources["Database Sources"]
    end
    
    subgraph "Data Parsers"
        ParserCTP["ParserCTP - Futures"]
        ParserXTP["ParserXTP - Stocks"]
        ParserOther["Other Market Parsers"]
        ParserUDP["ParserUDP - UDP Broadcast"]
    end
    
    subgraph "Data Processing Core"
        WtDtCore["WtDtCore - Data Core"]
        QuoteFactory["QuoteFactory - Quote Processor"]
    end
    
    subgraph "Data Storage"
        WtDataStorage["WtDataStorage - Standard Storage"]
        WtDataStorageAD["WtDataStorageAD - Alternative Storage (LMDB)"]
    end
    
    subgraph "Data Access"
        HisDataReplayer["HisDataReplayer - Historical Data Replay"]
        WtDtServo["WtDtServo - Data Services"]
        WtDtHelper["WtDtHelper - Data Conversion Tools"]
    end
    
    MarketDataFeeds --> ParserCTP
    MarketDataFeeds --> ParserXTP
    MarketDataFeeds --> ParserOther
    
    ParserCTP --> WtDtCore
    ParserXTP --> WtDtCore
    ParserOther --> WtDtCore
    
    WtDtCore --> QuoteFactory
    QuoteFactory --> ParserUDP
    
    WtDtCore --> WtDataStorage
    WtDtCore --> WtDataStorageAD
    
    HistoricalFiles --> HisDataReplayer
    DatabaseSources --> HisDataReplayer
    WtDataStorage --> HisDataReplayer
    WtDataStorageAD --> HisDataReplayer
    
    HisDataReplayer --> WtDtServo
    WtDataStorage --> WtDtServo
    WtDataStorageAD --> WtDtServo
    
    HistoricalFiles --> WtDtHelper
    WtDtHelper --> WtDataStorage
    WtDtHelper --> WtDataStorageAD
```

Key features of the data management system:

1. **Flexible Data Sources**: Supports various data sources, including real-time market feeds, historical files, and databases.

2. **Efficient Storage**: Uses memory-mapped files for real-time data, ensuring high-speed read/write operations without data loss.

3. **Data Caching**: Historical data is fully cached in memory during trading, utilizing direct memory reference to data slices to avoid copying and improve access efficiency.

4. **Local Data Serving**: Built-in storage engine creates a local data server that broadcasts real-time market data via UDP ports, enabling a 1+N service structure to provide identical data service to multiple portfolios.

5. **Alternative Storage**: WtDataStorageAD provides specialized storage for 24/7 trading instruments using LMDB.

6. **Data Conversion Tools**: WtDtHelper supports conversion between CSV files, binary formats, and databases.

Sources: [README.md:48-51](), [src/README.md:28-37](), [src/CMakeLists.txt:64-79](), [updatelog.md:2-14]()

## 5. Execution System

The execution system handles the transformation of strategy signals into actual market orders, with support for various execution algorithms, risk management, and multi-account trading.

```mermaid
flowchart TD
    subgraph "Signal Generation"
        CtaStrategies["CTA Strategies"]
        HftStrategies["HFT Strategies"]
        SelStrategies["Selection Strategies"]
        UftStrategies["Ultra-Fast Strategies"]
    end
    
    subgraph "Signal Processing"
        WtCtaEngine["WtCtaEngine"]
        WtHftEngine["WtHftEngine"]
        WtSelEngine["WtSelEngine"]
        WtUftEngine["WtUftEngine"]
    end
    
    subgraph "Execution Management"
        WtExecMon["WtExecMon - Execution Monitor"]
        WtExecuterMgr["WtExecuterMgr - Execution Manager"]
    end
    
    subgraph "Execution Units"
        WtExeFact["WtExeFact - Execution Factory"]
        SimpExeUnit["WtSimpExeUnit - Simple Execution"]
        TWAPExeUnit["WtTWapExeUnit - TWAP Execution"]
        MinImpactExeUnit["WtMinImpactExeUnit - Min Impact"]
        DiffExeUnit["WtDiffMinImpactExeUnit - Diff Execution"]
    end
    
    subgraph "Risk Management"
        WtRiskMonFact["WtRiskMonFact - Risk Monitor"]
        PositionRisk["Position Risk Control"]
        CapitalRisk["Capital Risk Control"]
        FlowRisk["Flow Risk Control"]
    end
    
    subgraph "Trading Adapters"
        TraderCTP["TraderCTP - Futures"]
        TraderXTP["TraderXTP - Stocks"]
        TraderOther["Other Trader Adapters"]
    end
    
    CtaStrategies --> WtCtaEngine
    HftStrategies --> WtHftEngine
    SelStrategies --> WtSelEngine
    UftStrategies --> WtUftEngine
    
    WtCtaEngine --> WtExecMon
    WtSelEngine --> WtExecMon
    WtHftEngine --> TraderCTP
    WtHftEngine --> TraderXTP
    WtUftEngine --> TraderCTP
    WtUftEngine --> TraderXTP
    
    WtExecMon --> WtExecuterMgr
    WtExecuterMgr --> WtExeFact
    
    WtExeFact --> SimpExeUnit
    WtExeFact --> TWAPExeUnit
    WtExeFact --> MinImpactExeUnit
    WtExeFact --> DiffExeUnit
    
    SimpExeUnit --> WtRiskMonFact
    TWAPExeUnit --> WtRiskMonFact
    MinImpactExeUnit --> WtRiskMonFact
    DiffExeUnit --> WtRiskMonFact
    
    WtRiskMonFact --> PositionRisk
    WtRiskMonFact --> CapitalRisk
    WtRiskMonFact --> FlowRisk
    
    PositionRisk --> TraderCTP
    CapitalRisk --> TraderCTP
    FlowRisk --> TraderCTP
    
    PositionRisk --> TraderXTP
    CapitalRisk --> TraderXTP
    FlowRisk --> TraderXTP
    
    PositionRisk --> TraderOther
    CapitalRisk --> TraderOther
    FlowRisk --> TraderOther
```

Key components of the execution system:

1. **WtExecMon**: Independent execution module that separates strategy logic from execution, providing pure execution services.

2. **Execution Units**: Various execution algorithms like simple execution, TWAP, minimum impact, and difference execution.

3. **Risk Management**:
   - Portfolio fund risk control to manage virtual funds allocation
   - Channel flow risk control for compliance (monitoring order cancellations, order frequency)
   - Account fund risk control for managing drawdowns
   - Emergency manual intervention capability
   - Clutch mechanism to disconnect signal execution without affecting strategy logic

4. **Multi-Account Trading**: Supports the "M+1+N" execution architecture where multiple accounts can use the same strategy portfolio with different risk parameters.

5. **Signal Routing**: Routes signals from specific strategies to designated executors, enhancing flexibility in execution management.

Sources: [README.md:36-38](), [README.md:52-58](), [README.md:73-86](), [updatelog.md:61-70](), [src/WtCore/WtCtaEngine.cpp:209-206]()

## 6. Execution Pipeline

The following sequence diagram shows how trading signals flow from strategies to the market:

```mermaid
sequenceDiagram
    participant Strategy as "Trading Strategy"
    participant Context as "Strategy Context"
    participant Engine as "Trading Engine"
    participant Executer as "Execution Unit"
    participant Risk as "Risk Manager"
    participant Trader as "Trader Adapter"
    participant Market as "Trading Platform"
    
    Strategy->>Context: Generate signal (set target position)
    Context->>Engine: Notify position change
    
    alt CTA/SEL Strategy
        Engine->>Executer: Set target position
        Executer->>Risk: Validate against risk limits
        Risk->>Executer: Apply risk scale if needed
        Executer->>Trader: Generate and place orders
    else HFT/UFT Strategy
        Engine->>Trader: Direct order placement
    end
    
    Trader->>Market: Send orders to market
    
    Market-->>Trader: Order status updates
    Trader-->>Engine: Order feedback
    
    alt CTA/SEL Strategy
        Trader-->>Executer: Execution feedback
        Executer-->>Engine: Position updates
    end
    
    Engine-->>Context: Update strategy position
    Context-->>Strategy: Position feedback
```

Key aspects of the execution pipeline:

1. **Signal Generation**: Strategies generate signals by setting target positions.

2. **Signal Processing**: 
   - For CTA/SEL strategies, signals go through execution units for order management.
   - For HFT/UFT strategies, orders are sent directly to trading adapters for minimal latency.

3. **Risk Management**: Risk controls validate orders before execution, applying position scaling if risk limits are reached.

4. **Feedback Loop**: Order execution status flows back to strategies, completing the execution cycle.

5. **Position Management**: The system maintains separate theoretical positions for each strategy while aggregating actual positions for execution, avoiding self-trading and reducing margin and commission costs.

Sources: [src/WtCore/WtEngine.cpp:951-1071](), [src/WtCore/WtCtaEngine.cpp:410-463](), [src/WtCore/WtSelEngine.cpp:410-463]()

## 7. Backtesting System

WonderTrader offers a comprehensive backtesting framework that shares core components with the live trading system, ensuring consistency between backtesting and production.

```mermaid
flowchart TB
    subgraph "Backtesting Configuration"
        Config["Configuration Files"]
        HistData["Historical Data"]
        StrategiesParams["Strategy Parameters"]
    end
    
    subgraph "Backtesting Core"
        WtBtCore["WtBtCore - Backtesting Core"]
        HisDataReplayer["HisDataReplayer - Data Replay"]
    end
    
    subgraph "Strategy Mockers"
        CtaMocker["CTA Strategy Mocker"]
        HftMocker["HFT Strategy Mocker"]
        SelMocker["SEL Strategy Mocker"]
        UftMocker["UFT Strategy Mocker"]
    end
    
    subgraph "Execution Simulation"
        ExecMocker["Execution Mocker"]
        MatchEngine["Match Engine"]
    end
    
    subgraph "C Interface"
        WtBtPorter["WtBtPorter - C API"]
    end
    
    subgraph "Output Analysis"
        BacktestResults["Trading Results"]
        PerformanceMetrics["Performance Metrics"]
        WtBtSnooper["WtBtSnooper - Results Viewer"]
    end
    
    Config --> WtBtCore
    HistData --> HisDataReplayer
    StrategiesParams --> CtaMocker
    StrategiesParams --> HftMocker
    StrategiesParams --> SelMocker
    StrategiesParams --> UftMocker
    
    WtBtCore --> HisDataReplayer
    WtBtCore --> CtaMocker
    WtBtCore --> HftMocker
    WtBtCore --> SelMocker
    WtBtCore --> UftMocker
    
    CtaMocker --> ExecMocker
    HftMocker --> ExecMocker
    SelMocker --> ExecMocker
    
    ExecMocker --> MatchEngine
    
    WtBtCore --> WtBtPorter
    
    WtBtCore --> BacktestResults
    BacktestResults --> PerformanceMetrics
    PerformanceMetrics --> WtBtSnooper
```

Key features of the backtesting system:

1. **Unified Framework**: All strategy types (CTA, HFT, SEL, UFT) can be backtested in the same framework, regardless of implementation language.

2. **High Performance**: Backtesting engine is implemented in C++, providing high-speed performance for both C++ and Python strategies.

3. **Comprehensive Strategy Support**: All strategy types including execution units can be backtested.

4. **Realistic Simulation**: 
   - Supports realistic slippage modeling
   - Simulates market impact
   - Handles conditional orders
   - Replicates order execution sequencing

5. **Performance Analysis**: Provides detailed performance metrics, trade analysis, and visualization tools.

6. **Strategy Mockers**: Special classes that mimic the behavior of strategy contexts in the backtesting environment.

Sources: [README.md:41-45](), [updatelog.md:198-233](), [updatelog.md:228-232]()

## 8. Module Organization and Build System

WonderTrader is organized as a modular system with many components that can be built separately. The core components are built as shared libraries, while applications like WtRunner and QuoteFactory are built as executables.

```mermaid
flowchart TB
    subgraph "Base Libraries"
        WTSUtils["WTSUtils - Utility Library"]
        WTSTools["WTSTools - Common Tools"]
        Share["Share - Common Code"]
    end
    
    subgraph "Core Components"
        WtCore["WtCore - Trading Core"]
        WtBtCore["WtBtCore - Backtesting Core"]
        WtUftCore["WtUftCore - Ultra-Fast Trading Core"]
        WtDtCore["WtDtCore - Data Core"]
    end
    
    subgraph "API Interfaces"
        WtPorter["WtPorter - Trading API"]
        WtBtPorter["WtBtPorter - Backtesting API"]
        WtDtPorter["WtDtPorter - Data API"]
        WtExecMon["WtExecMon - Execution API"]
    end
    
    subgraph "Executable Applications"
        WtRunner["WtRunner - Trading Application"]
        WtBtRunner["WtBtRunner - Backtesting Application"]
        QuoteFactory["QuoteFactory - Data Processing"]
        LoaderRunner["LoaderRunner - Contract Loader"]
    end
    
    subgraph "Parsers"
        ParserCTP["ParserCTP - CTP Market Data"]
        ParserXTP["ParserXTP - XTP Market Data"]
        ParserUDP["ParserUDP - UDP Broadcast"]
        ParserOthers["Other Parsers"]
    end
    
    subgraph "Traders"
        TraderCTP["TraderCTP - CTP Trading"]
        TraderXTP["TraderXTP - XTP Trading"]
        TraderOthers["Other Traders"]
        TraderMocker["TraderMocker - Simulation"]
    end
    
    WTSUtils --> WTSTools
    Share --> WTSTools
    
    WTSTools --> WtCore
    WTSTools --> WtBtCore
    WTSTools --> WtUftCore
    WTSTools --> WtDtCore
    
    WtCore --> WtPorter
    WtBtCore --> WtBtPorter
    WtDtCore --> WtDtPorter
    WtCore --> WtExecMon
    
    WtPorter --> WtRunner
    WtBtPorter --> WtBtRunner
    WtDtCore --> QuoteFactory
    
    ParserCTP --> WtDtCore
    ParserXTP --> WtDtCore
    ParserUDP --> WtCore
    ParserOthers --> WtDtCore
    
    TraderCTP --> WtCore
    TraderXTP --> WtCore
    TraderOthers --> WtCore
    TraderMocker --> WtCore
```

The build system uses CMake to generate platform-specific build files, supporting both Windows (Visual Studio) and Linux (GCC) environments. The main components are:

1. **Base Libraries**: Fundamental utilities and common code.

2. **Core Components**: The main engines for trading, backtesting, and data management.

3. **API Interfaces**: C interfaces for language interoperability.

4. **Applications**: Standalone executables for trading, backtesting, and data processing.

5. **Parsers and Traders**: Pluggable modules for different market data sources and trading platforms.

Key build features:

- Cross-platform support (Windows and Linux)
- Modular compilation with dependencies management
- Support for C++17 standard
- Shared library output for core components
- Executable output for applications

Sources: [src/CMakeLists.txt:1-125](), [src/README.md:4-88](), [src/WtPorter/CMakeLists.txt:1-92](), [src/WtBtPorter/CMakeLists.txt:1-53]()

## 9. System Version and Evolution

WonderTrader follows a semantic versioning approach. The current version is 0.9.9 as defined in the WTSVersion.h file.

```mermaid
timeline
    title WonderTrader Version Evolution
    section Major Features
        0.5.0 : Stock data and support
        0.6.0 : HFT engine backtesting
        0.7.0 : Data servo module
        0.8.0 : External data loading
        0.9.0 : UFT engine (Ultra-Fast Trading)
        0.9.5+ : More broker integrations
        0.9.9 : ShmCaster, Improved UFT support
```

Major feature evolution:

1. **Version 0.5-0.6**: Basic functionality, CTA and HFT engines, stock data support.
2. **Version 0.7-0.8**: Data services, external data loading capabilities.
3. **Version 0.9.0**: Introduction of the UFT engine for ultra-low latency trading (system delay < 200ns).
4. **Version 0.9.5+**: Integration with more brokers and trading platforms.
5. **Version 0.9.9**: Added ShmCaster for real-time data sharing, UFT strategy independent accounting.

The system has continuously evolved to improve performance, add new features, and support more trading platforms and brokers.

Sources: [src/Includes/WTSVersion.h:1-9](), [updatelog.md:1-40](), [README.md:15]()

## 10. Performance Optimizations

WonderTrader is highly optimized for performance, especially in low-latency trading scenarios:

1. **HFT Engine**: System latency of 1-2 microseconds.
2. **UFT Engine**: System latency under 200 nanoseconds.
3. **Hash Container Upgrade**: Upgraded from robin_map to ankerl::unordered_dense, improving read/write speed by 1/3.
4. **Memory Management**: Direct memory reference for data slices to avoid copying.
5. **Thread Pool**: Support for thread pools in engines to parallelize callbacks.
6. **SpinLock Implementation**: For low-latency thread synchronization.
7. **Efficient Data Structures**: Optimized data structures for tick and bar data.
8. **ShmCaster**: Shared memory for real-time data exchange between components.

The system is continually optimized through code profiling and benchmarking to ensure the lowest possible latency for trading operations.

Sources: [README.md:15-16](), [README.md:27](), [updatelog.md:17-27](), [updatelog.md:92-98]()

---

# Page: Getting Started

# Getting Started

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
- [src/Includes/IDataWriter.h](src/Includes/IDataWriter.h)
- [src/Includes/IParserApi.h](src/Includes/IParserApi.h)
- [src/Includes/WTSVersion.h](src/Includes/WTSVersion.h)
- [src/QuoteFactory/CMakeLists.txt](src/QuoteFactory/CMakeLists.txt)
- [src/QuoteFactory/copyfiles.bat](src/QuoteFactory/copyfiles.bat)
- [src/QuoteFactory/main.cpp](src/QuoteFactory/main.cpp)
- [src/README.md](src/README.md)
- [src/TestUnits/CMakeLists.txt](src/TestUnits/CMakeLists.txt)
- [src/WTSUtils/SignalHook.hpp](src/WTSUtils/SignalHook.hpp)
- [src/WTSUtils/StackTracer/StackTracer.h](src/WTSUtils/StackTracer/StackTracer.h)
- [src/WtBtPorter/CMakeLists.txt](src/WtBtPorter/CMakeLists.txt)
- [src/WtBtRunner/CMakeLists.txt](src/WtBtRunner/CMakeLists.txt)
- [src/WtBtRunner/WtBtRunner.cpp](src/WtBtRunner/WtBtRunner.cpp)
- [src/WtDataStorage/CMakeLists.txt](src/WtDataStorage/CMakeLists.txt)
- [src/WtDataStorageAD/CMakeLists.txt](src/WtDataStorageAD/CMakeLists.txt)
- [src/WtDtPorter/CMakeLists.txt](src/WtDtPorter/CMakeLists.txt)
- [src/WtDtPorter/PorterDefs.h](src/WtDtPorter/PorterDefs.h)
- [src/WtDtPorter/WtDtPorter.cpp](src/WtDtPorter/WtDtPorter.cpp)
- [src/WtDtPorter/WtDtPorter.h](src/WtDtPorter/WtDtPorter.h)
- [src/WtDtPorter/WtDtRunner.cpp](src/WtDtPorter/WtDtRunner.cpp)
- [src/WtDtPorter/WtDtRunner.h](src/WtDtPorter/WtDtRunner.h)
- [src/WtDtPorter/copyfiles.bat](src/WtDtPorter/copyfiles.bat)
- [src/WtExecMon/CMakeLists.txt](src/WtExecMon/CMakeLists.txt)
- [src/WtExecMon/WtExecRunner.cpp](src/WtExecMon/WtExecRunner.cpp)
- [src/WtPorter/CMakeLists.txt](src/WtPorter/CMakeLists.txt)
- [src/WtPorter/copyfiles.bat](src/WtPorter/copyfiles.bat)
- [src/WtRunner/CMakeLists.txt](src/WtRunner/CMakeLists.txt)
- [src/WtRunner/WtRunner.cpp](src/WtRunner/WtRunner.cpp)
- [updatelog.md](updatelog.md)

</details>



This page explains how to build, configure, and run WonderTrader components. It provides a step-by-step guide for setting up the development environment and getting the system operational for both trading and backtesting scenarios.

## Prerequisites

Before starting with WonderTrader, ensure you have the following prerequisites:

### Development Environments
- **Windows**: Visual Studio 2017 + Windows 10
- **Linux**: GCC v8.4.0 + CMake 3.17.5

### Dependencies
- **Boost 1.72**
- **RapidJSON 1.0.2**
- **spdlog 1.9.2**
- **nanomsg 1.1.5**

Sources: [src/README.md:10-14]()

## Building from Source

WonderTrader uses CMake for building, supporting both Windows and Linux environments.

### Building on Windows

1. Clone the repository
2. Navigate to the `src` directory
3. Create a build directory: `mkdir build`
4. Navigate to the build directory: `cd build`
5. Generate Visual Studio solution: `cmake -G "Visual Studio 15 2017 Win64" ..`
6. Open the generated solution file in Visual Studio and build it

### Building on Linux

1. Clone the repository
2. Navigate to the `src` directory
3. Create a build directory: `mkdir build`
4. Navigate to the build directory: `cd build`
5. Generate makefiles: `cmake ..`
6. Build the project: `make`

The build system will create the necessary libraries and executables for the WonderTrader components.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to src Directory"]
    B --> C["Create Build Directory"]
    C --> D["Configure with CMake"]
    
    subgraph "Build Process"
    D --> E1["Windows: VS Solution"]
    D --> E2["Linux: Makefiles"]
    E1 --> F1["Build in Visual Studio"]
    E2 --> F2["Run 'make'"]
    end
    
    F1 --> G["Executables & Libraries"]
    F2 --> G
    G --> H["WonderTrader Components Ready"]
```

Sources: [src/CMakeLists.txt:1-53](), [src/WtPorter/CMakeLists.txt:1-93](), [src/QuoteFactory/CMakeLists.txt:1-69]()

## WonderTrader Components Overview

WonderTrader consists of several components that work together to provide a complete quantitative trading solution.

```mermaid
flowchart TD
    subgraph "Core Components"
        WtCore["WtCore - Main Trading Engine"]
        WtBtCore["WtBtCore - Backtesting Engine"]
        WtUftCore["WtUftCore - Ultra-Fast Trading"]
        WtDtCore["WtDtCore - Data Management"]
    end

    subgraph "Runtime Applications"
        QuoteFactory["QuoteFactory - Data Collection"]
        WtRunner["WtRunner - Live Trading"]
        WtBtRunner["WtBtRunner - Backtesting"]
        WtExecMon["WtExecMon - Execution Monitor"]
    end

    subgraph "API Layers"
        WtPorter["WtPorter - Trading API"]
        WtBtPorter["WtBtPorter - Backtesting API"]
        WtDtPorter["WtDtPorter - Data API"]
    end

    subgraph "Strategy Types"
        CTA["CTA - Standard Strategies"]
        HFT["HFT - High-Frequency Trading"]
        SEL["SEL - Selection Strategies"]
        UFT["UFT - Ultra-Fast Trading"]
    end

    WtCore --> WtRunner
    WtBtCore --> WtBtRunner
    WtDtCore --> QuoteFactory
    WtCore --> WtPorter
    WtBtCore --> WtBtPorter
    WtDtCore --> WtDtPorter
    WtCore --> WtExecMon
    
    WtPorter --> CTA
    WtPorter --> HFT
    WtPorter --> SEL
    WtUftCore --> UFT
```

Sources: [src/README.md:17-88](), [src/CMakeLists.txt:56-124]()

## Configuration Files

WonderTrader uses YAML or JSON configuration files to control various aspects of the system. These files typically follow a modular structure where each component has its own configuration section or file.

### Base Configuration Structure

The base configuration structure includes the following key sections:

```mermaid
flowchart TD
    Config["Configuration File"] --> BaseFiles["basefiles - Basic Data Paths"]
    Config --> Env["env - Environment Settings"]
    Config --> Data["data - Data Settings"]
    Config --> Strategies["strategies - Trading Strategies"]
    Config --> ParserRef["parsers - Market Data Sources"]
    Config --> TraderRef["traders - Trading Adapters"]
    Config --> ExecRef["executers - Strategy Execution"]
    
    BaseFiles --> Sessions["session - Trading Sessions"]
    BaseFiles --> Commodities["commodity - Commodity Definitions"]
    BaseFiles --> Contracts["contract - Contract Definitions"]
    BaseFiles --> Holidays["holiday - Market Holidays"]
    BaseFiles --> HotRules["hot - Hot Contract Rules"]
    
    ParserRef --> ParsersFile["Separate Parsers File"]
    TraderRef --> TradersFile["Separate Traders File"]
    ExecRef --> ExecFile["Separate Executors File"]
    
    Strategies --> CTAStrat["cta - CTA Strategies"]
    Strategies --> HFTStrat["hft - HFT Strategies"]
    Strategies --> SELStrat["sel - SEL Strategies"]
```

Sources: [src/WtRunner/WtRunner.cpp:71-282](), [src/QuoteFactory/main.cpp:84-249](), [src/WtBtRunner/WtBtRunner.cpp:70-134]()

## Running WonderTrader Components

### Running QuoteFactory (Data Collection)

QuoteFactory is responsible for collecting and processing market data. 

```bash
# Navigate to the QuoteFactory directory
cd build/bin/QuoteFactory

# Run with default configuration files
./QuoteFactory

# Run with custom configuration
./QuoteFactory -c path/to/dtcfg.yaml -l path/to/logcfgdt.yaml
```

Sources: [src/QuoteFactory/main.cpp:260-327]()

### Running WtRunner (Live Trading)

WtRunner is used for live trading, executing trading strategies in real-time.

```bash
# Navigate to the WtRunner directory
cd build/bin/WtRunner

# Run with default configuration
./WtRunner

# Run with custom configuration
./WtRunner -c path/to/config.yaml -l path/to/logcfg.yaml
```

The WtRunner process initializes the selected trading engine (CTA, HFT, or SEL), loads the necessary configuration, and starts the execution of strategies.

Sources: [src/WtRunner/WtRunner.cpp:581-596]()

### Running WtBtRunner (Backtesting)

WtBtRunner is used for backtesting trading strategies using historical data.

```bash
# Navigate to the WtBtRunner directory
cd build/bin/WtBtRunner

# Run backtesting with default configuration
./WtBtRunner

# Run with custom configuration
./WtBtRunner -c path/to/configbt.yaml -l path/to/logcfgbt.yaml
```

Sources: [src/WtBtRunner/WtBtRunner.cpp:30-135]()

## Component Initialization Sequence

When you run any WonderTrader component, it follows a specific initialization sequence:

```mermaid
sequenceDiagram
    participant User as "User"
    participant App as "Application"
    participant Config as "ConfigLoader"
    participant DataMgr as "DataManager"
    participant Parsers as "ParserAdapters"
    participant Traders as "TraderAdapters"
    participant Engine as "Trading Engine"
    
    User->>App: Start application
    App->>Config: Load configuration
    Config-->>App: Return configuration
    
    App->>App: Initialize logger
    
    App->>DataMgr: Load base data (sessions, contracts, etc.)
    App->>DataMgr: Initialize data manager
    
    App->>Parsers: Create and initialize parser adapters
    App->>Traders: Create and initialize trader adapters
    
    App->>Engine: Initialize trading engine
    App->>Engine: Register strategies
    
    App->>Parsers: Run parsers
    App->>Traders: Run traders
    App->>Engine: Run engine
    
    App-->>User: System running
```

Sources: [src/WtRunner/WtRunner.cpp:59-603](), [src/QuoteFactory/main.cpp:96-259](), [src/WtBtRunner/WtBtRunner.cpp:70-129]()

## Essential Configuration Files

The following table describes the essential configuration files needed to run WonderTrader:

| Configuration File | Description | Used By |
|-------------------|-------------|---------|
| dtcfg.yaml | Data service configuration | QuoteFactory, WtDtPorter |
| logcfgdt.yaml | Logging configuration for data services | QuoteFactory, WtDtPorter |
| config.yaml | Main configuration for trading | WtRunner |
| logcfg.yaml | Logging configuration for trading | WtRunner |
| configbt.yaml | Backtesting configuration | WtBtRunner |
| logcfgbt.yaml | Logging configuration for backtesting | WtBtRunner |
| parsers.yaml | Market data parser configurations | All components |
| traders.yaml | Trading adapter configurations | WtRunner |
| executers.yaml | Execution configurations | WtRunner |

Sources: [src/QuoteFactory/main.cpp:264-311](), [src/WtRunner/WtRunner.cpp:71-166](), [src/WtBtRunner/WtBtRunner.cpp:70-134]()

## Example Workflow for Getting Started

Here's a typical workflow to get started with WonderTrader:

1. **Build the components** using the instructions above
2. **Configure the data collection** by setting up QuoteFactory
3. **Run QuoteFactory** to collect and process market data
4. **Develop trading strategies** in C++ or using wtpy (Python wrapper)
5. **Backtest strategies** using WtBtRunner
6. **Configure live trading** by setting up WtRunner
7. **Run live trading** with WtRunner

```mermaid
graph LR
    A["Build WonderTrader"] --> B["Configure QuoteFactory"]
    B --> C["Collect Market Data"]
    C --> D["Develop Strategies"]
    D --> E["Backtest with WtBtRunner"]
    E --> F["Optimize Strategies"]
    F --> G["Configure WtRunner"]
    G --> H["Live Trading"]
```

Sources: [README.md:72-94]()

## Version Information

WonderTrader is actively developed, with the current version being 0.9.9. You can check the version information in [src/Includes/WTSVersion.h:1-8]().

```
WT_VERSION[] = "v0.9.9"
WT_PRODUCT[] = "WT_v0.9.9"
```

For details on changes in each version, see the update log: [updatelog.md:1-305]()

Sources: [src/Includes/WTSVersion.h:1-8](), [updatelog.md:1-15]()

---

# Page: Trading Engines

# Trading Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IUftStraCtx.h](src/Includes/IUftStraCtx.h)
- [src/Share/CpuHelper.hpp](src/Share/CpuHelper.hpp)
- [src/WtCore/WtCtaEngine.cpp](src/WtCore/WtCtaEngine.cpp)
- [src/WtCore/WtCtaEngine.h](src/WtCore/WtCtaEngine.h)
- [src/WtCore/WtEngine.cpp](src/WtCore/WtEngine.cpp)
- [src/WtCore/WtEngine.h](src/WtCore/WtEngine.h)
- [src/WtCore/WtHftEngine.cpp](src/WtCore/WtHftEngine.cpp)
- [src/WtCore/WtHftEngine.h](src/WtCore/WtHftEngine.h)
- [src/WtCore/WtSelEngine.cpp](src/WtCore/WtSelEngine.cpp)
- [src/WtCore/WtSelEngine.h](src/WtCore/WtSelEngine.h)
- [src/WtLatencyUFT/UftLatencyTool.cpp](src/WtLatencyUFT/UftLatencyTool.cpp)
- [src/WtLatencyUFT/UftLatencyTool.h](src/WtLatencyUFT/UftLatencyTool.h)
- [src/WtUftCore/ITrdNotifySink.h](src/WtUftCore/ITrdNotifySink.h)
- [src/WtUftCore/UftDataDefs.h](src/WtUftCore/UftDataDefs.h)
- [src/WtUftCore/UftStraContext.cpp](src/WtUftCore/UftStraContext.cpp)
- [src/WtUftCore/UftStraContext.h](src/WtUftCore/UftStraContext.h)
- [src/WtUftCore/WtUftCore.vcxproj](src/WtUftCore/WtUftCore.vcxproj)
- [src/WtUftCore/WtUftCore.vcxproj.filters](src/WtUftCore/WtUftCore.vcxproj.filters)
- [src/WtUftCore/WtUftEngine.cpp](src/WtUftCore/WtUftEngine.cpp)
- [src/WtUftCore/WtUftEngine.h](src/WtUftCore/WtUftEngine.h)

</details>



The Trading Engines form the core execution layer of the WonderTrader framework. They provide the runtime environment for different types of trading strategies, manage market data flow, handle order execution, and implement risk management. Each engine type is optimized for a specific trading style, from standard trading strategies to ultra-low-latency execution.

For information about strategy development, see [Strategy Development](#3).

## Overview

WonderTrader implements four specialized trading engines, each derived from a common base engine class and optimized for different trading approaches:

```mermaid
classDiagram
    class WtEngine {
        +init()
        +run()
        +on_tick()
        +on_bar()
        +on_session_begin()
        +on_session_end()
        +handle_push_quote()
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
    WtEngine ..> WtUftEngine
```

Sources: [src/WtCore/WtEngine.h:83-334](), [src/WtCore/WtCtaEngine.h:22-95](), [src/WtCore/WtHftEngine.h:23-85](), [src/WtCore/WtSelEngine.h:43-104](), [src/WtUftCore/WtUftEngine.h:58-158]()

## Engine Types

### Base Engine (WtEngine)

The `WtEngine` serves as the foundation for all trading engines, providing common functionality for:

- Managing market data subscriptions
- Tracking positions and calculating profits
- Processing tick and bar data
- Handling trading sessions
- Implementing risk management
- Persisting trading data

It maintains a portfolio of positions (`_pos_map`), calculates dynamic profits, and provides the infrastructure for derived engines.

Sources: [src/WtCore/WtEngine.cpp:39-1218](), [src/WtCore/WtEngine.h:83-334]()

### CTA Engine (WtCtaEngine)

The CTA (Commodity Trading Advisor) engine is designed for standard trading strategies with a focus on medium to lower frequency trading. Key features include:

- Scheduling-based strategy execution via `on_schedule`
- Position change handling
- Full portfolio management
- Support for multi-threaded strategy execution
- Risk management integration

```mermaid
flowchart TD
    subgraph "WtCtaEngine Flow"
        A["Market Data\n(Ticks/Bars)"] --> B["on_tick/on_bar"]
        B --> C["Context Strategy\nProcessing"]
        C --> D["Position Change\nSignals"]
        D --> E["handle_pos_change()"]
        E --> F["Execution\nManagement"]
        
        G["Schedule\nEvents"] --> H["on_schedule()"]
        H --> C
    end
```

Sources: [src/WtCore/WtCtaEngine.cpp:34-705](), [src/WtCore/WtCtaEngine.h:22-95]()

### HFT Engine (WtHftEngine)

The High-Frequency Trading engine is designed for processing high-volume, low-latency market data including Level 2 order book information. Features include:

- Direct order placement via trader adapters
- Level 2 data processing (order queues, details, transactions)
- Optimized for high-frequency trading operations
- Lower-level market access

```mermaid
flowchart TD
    subgraph "WtHftEngine Flow"
        A["Market Data\n(Ticks/L2 Data)"] --> B["on_tick/on_order_detail\non_order_queue/on_transaction"]
        B --> C["HFT Strategy\nProcessing"]
        C --> D["Direct Order\nPlacement"]
        D --> E["Trading\nAdapter"]
    end
```

Sources: [src/WtCore/WtHftEngine.cpp:32-368](), [src/WtCore/WtHftEngine.h:23-85]()

### SEL Engine (WtSelEngine)

The SEL (Selection) engine is designed for multi-instrument selection strategies. Key features include:

- Time-based task scheduling
- Support for period-based strategy execution (daily, weekly, monthly)
- Trading session templates
- Multi-instrument portfolio management

```mermaid
flowchart TD
    subgraph "WtSelEngine Flow"
        A["Market Data"] --> B["Data\nProcessing"]
        C["Timer\nEvents"] --> D["on_minute_end()"]
        D --> E["Task\nEvaluation"]
        E --> F["Strategy\nExecution"]
        F --> G["Position\nChanges"]
        G --> H["Execution\nManagement"]
    end
```

Sources: [src/WtCore/WtSelEngine.cpp:33-484](), [src/WtCore/WtSelEngine.h:43-104]()

### UFT Engine (WtUftEngine)

The UFT (Ultra-Fast Trading) engine is designed for ultra-low-latency trading strategies with minimal overhead. Key features include:

- Separated from the main `WtCore` to minimize dependencies
- Direct trade execution with minimal layers
- Specialized data structures optimized for speed
- Simplified processing pipeline

```mermaid
flowchart TD
    subgraph "WtUftEngine Flow"
        A["Market Data"] --> B["Ultra-Fast\nProcessing"]
        B --> C["UFT Strategy\nExecution"]
        C --> D["Direct Order\nPlacement"]
        D --> E["Trading\nAdapter"]
    end
```

Sources: [src/WtUftCore/WtUftEngine.cpp:30-330](), [src/WtUftCore/WtUftEngine.h:58-158](), [src/WtUftCore/UftStraContext.cpp:38-838]()

## Engine Lifecycle

All trading engines follow a common lifecycle but with variations specific to their trading style:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> Running: init() & run()
    
    state Running {
        [*] --> SessionBegin
        SessionBegin --> MarketDataProcessing: on_session_begin()
        MarketDataProcessing --> Scheduling: on_tick()/on_bar()
        Scheduling --> StrategyExecution: on_schedule()/on_minute_end()
        StrategyExecution --> OrderExecution
        OrderExecution --> MarketDataProcessing
        MarketDataProcessing --> SessionEnd: Day End
        SessionEnd --> SessionBegin: Next Day
        SessionEnd --> [*]: Shutdown
    }
    
    Running --> [*]: terminate()
```

The general lifecycle includes:
1. **Initialization**: Loading configuration, connecting data sources and traders
2. **Session Begin**: Start of trading day procedures
3. **Data Processing**: Processing market data updates
4. **Strategy Execution**: Running strategies based on engine type
5. **Order Execution**: Sending orders to market
6. **Session End**: End of day settlement and cleanup

Sources: [src/WtCore/WtEngine.cpp:310-356](), [src/WtCore/WtCtaEngine.cpp:211-238](), [src/WtCore/WtHftEngine.cpp:298-328](), [src/WtCore/WtSelEngine.cpp:44-56](), [src/WtUftCore/WtUftEngine.cpp:307-326]()

## Market Data Flow

The engines process market data through a common pathway with specialized handling based on engine type:

```mermaid
flowchart TD
    A["Parser Adapter"] --> B["handle_push_quote()"]
    B --> C["Data Manager\nStorage"]
    B --> D["on_tick()"]
    
    subgraph "Engine Processing"
        D --> E1["Strategy Context\n(via _tick_sub_map)"]
        D --> E2["Price Updates"]
        D --> E3["Signal Triggering"]
        D --> E4["Position Updates"]
    end
    
    E1 --> F["Strategy Callbacks"]
    E2 & E3 & E4 --> G["Position & Fund\nUpdates"]
```

Each engine type has specialized data processing:
- **CTA Engine**: Tick and bar data with optional data adjustments
- **HFT Engine**: Tick, order detail, order queue, and transaction data
- **SEL Engine**: Primarily operates on scheduled intervals with market data for reference
- **UFT Engine**: Streamlined tick processing for ultra-low latency

Sources: [src/WtCore/WtEngine.cpp:117-175](), [src/WtCore/WtCtaEngine.cpp:415-656](), [src/WtCore/WtHftEngine.cpp:109-215](), [src/WtCore/WtSelEngine.cpp:90-206](), [src/WtUftCore/WtUftEngine.cpp:214-305]()

## Strategy Context Management

Each engine type manages specialized strategy contexts:

| Engine Type | Context Type | Key Features |
|-------------|--------------|--------------|
| CTA Engine | `CtaContextPtr` | Standard trading API, position tracking, scheduling |
| HFT Engine | `HftContextPtr` | Low-latency market data access, direct order control |
| SEL Engine | `SelContextPtr` | Multi-instrument selection, time-based scheduling |
| UFT Engine | `UftContextPtr` | Ultra-fast execution, specialized memory management |

The context provides the API that strategies use to interact with the engine. Each engine maintains a map of contexts (`_ctx_map`) and routes market data and events to the appropriate contexts.

Sources: [src/WtCore/WtCtaEngine.cpp:125-138](), [src/WtCore/WtHftEngine.cpp:340-353](), [src/WtCore/WtSelEngine.cpp:373-408](), [src/WtUftCore/UftStraContext.cpp:38-92]()

## Engine Implementation Differences

### Data Structures

- **CTA Engine**: Comprehensive position management with detailed profit tracking
- **HFT Engine**: Order-focused structures for rapid order placement and tracking
- **SEL Engine**: Task scheduling structures (`TaskInfo`) for time-based execution
- **UFT Engine**: Memory-mapped position and trade structures for ultra-low latency

### Performance Optimizations

- **CTA Engine**: Optional thread pool for parallel strategy execution
- **HFT Engine**: Streamlined data flow for low latency
- **SEL Engine**: Efficient task scheduling system
- **UFT Engine**: Custom memory management and minimized code paths

Sources: [src/WtCore/WtCtaEngine.cpp:247-268](), [src/WtUftCore/UftStraContext.h:229-309](), [src/WtLatencyUFT/UftLatencyTool.cpp:166-214]()

## Integration with Other Systems

The trading engines integrate with several other WonderTrader components:

```mermaid
flowchart TD
    subgraph "Trading Engines"
        TE1["WtCtaEngine"]
        TE2["WtHftEngine"]
        TE3["WtSelEngine"]
        TE4["WtUftEngine"]
    end
    
    subgraph "Data Management"
        DM1["WtDtMgr"]
        DM2["BaseDtMgr"]
        DM3["WtUftDtMgr"]
    end
    
    subgraph "Execution"
        EM1["TraderAdapter"]
        EM2["WtExecMgr"]
    end
    
    subgraph "Risk Management"
        RM["WtRiskMonitor"]
    end
    
    TE1 & TE2 & TE3 --> DM1
    TE4 --> DM3
    TE1 & TE2 & TE3 & TE4 --> DM2
    
    TE1 & TE3 --> EM2
    TE2 & TE4 --> EM1
    
    TE1 & TE2 & TE3 --> RM
```

Key integration points:
- **Data Managers**: For market data access and storage
- **Execution Systems**: For order routing and management
- **Risk Management**: For position and order risk control
- **Base Data**: For contract and session information

Sources: [src/WtCore/WtEngine.cpp:281-311](), [src/WtCore/WtCtaEngine.cpp:108-123](), [src/WtUftCore/WtUftEngine.cpp:182-190]()

## Summary

The trading engines in WonderTrader provide specialized environments for different trading strategies and requirements:

1. **WtCtaEngine**: For standard trading strategies with a focus on schedule-based execution
2. **WtHftEngine**: For high-frequency strategies requiring low latency and Level 2 data
3. **WtSelEngine**: For selection-based strategies operating across multiple instruments
4. **WtUftEngine**: For ultra-low-latency strategies with minimal overhead

Each engine follows a common architecture with specialized optimizations for its intended use case, providing a flexible framework for a wide range of trading strategies.

---

# Page: CTA Engine

# CTA Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)
- [src/WtCore/WtCtaEngine.cpp](src/WtCore/WtCtaEngine.cpp)
- [src/WtCore/WtCtaEngine.h](src/WtCore/WtCtaEngine.h)
- [src/WtCore/WtEngine.cpp](src/WtCore/WtEngine.cpp)
- [src/WtCore/WtEngine.h](src/WtCore/WtEngine.h)
- [src/WtCore/WtHftEngine.cpp](src/WtCore/WtHftEngine.cpp)
- [src/WtCore/WtHftEngine.h](src/WtCore/WtHftEngine.h)
- [src/WtCore/WtSelEngine.cpp](src/WtCore/WtSelEngine.cpp)
- [src/WtCore/WtSelEngine.h](src/WtCore/WtSelEngine.h)

</details>



The CTA (Commodity Trading Advisor) Engine is a core component of the WonderTrader framework that manages standard trading strategies. It provides an environment for executing CTA strategies in both live trading and backtesting scenarios. This engine handles market data processing, strategy scheduling, position management, order execution, and risk control for CTA strategies.

For high-frequency trading strategies, see [HFT Engine](#2.2), and for multi-instrument portfolio selection strategies, see [SEL Engine](#2.3).

## Table of Contents
1. [Architecture](#architecture)
2. [Components](#components)
3. [Data Flow](#data-flow)  
4. [Strategy Context](#strategy-context)
5. [Strategy Execution Cycle](#strategy-execution-cycle)
6. [Position Management](#position-management)
7. [Condition Orders](#condition-orders)
8. [Backtesting Implementation](#backtesting-implementation)

## Architecture

The CTA Engine builds upon the base WtEngine class and adds specialized functionality for CTA strategy execution. It manages multiple strategy contexts, each containing a trading strategy instance. The engine routes market data to strategies, processes their signals, and facilitates interaction with execution units.

```mermaid
classDiagram
    class WtEngine {
        +set_date_time()
        +get_tick_slice()
        +get_kline_slice()
        +on_tick()
        +on_bar()
        #_cur_date: uint32_t
        #_cur_time: uint32_t
        #_cur_tdate: uint32_t
    }
    
    class IExecuterStub {
        <<interface>>
        +handle_pos_change()
    }
    
    class WtCtaEngine {
        -_ctx_map: map
        -_tm_ticker: WtCtaRtTicker
        -_pool: threadpool
        +init()
        +run()
        +on_schedule()
        +handle_tick()
        +handle_pos_change()
        +addContext()
        +getContext()
    }
    
    class ICtaStraCtx {
        <<interface>>
        +on_init()
        +on_tick()
        +on_bar()
        +on_schedule()
        +stra_enter_long()
        +stra_exit_long()
        +stra_get_position()
    }
    
    class CtaStraBaseCtx {
        -_engine: WtCtaEngine
        -_strategy: CtaStrategy
        -_pos_map: map
        -_sig_map: map
        -_condtions: map
        +on_init()
        +on_tick()
        +on_schedule()
        +stra_enter_long()
        +stra_exit_long()
    }
    
    class CtaMocker {
        -_replayer: HisDataReplayer
        -_strategy: CtaStrategy
        -_pos_map: map
        -_sig_map: map
        -_condtions: map
        +on_init()
        +on_tick()
        +on_schedule()
        +stra_enter_long()
        +stra_exit_long()
    }
    
    WtEngine <|-- WtCtaEngine
    IExecuterStub <|.. WtCtaEngine
    ICtaStraCtx <|.. CtaStraBaseCtx
    ICtaStraCtx <|.. CtaMocker
    WtCtaEngine --> CtaStraBaseCtx : manages
```

Sources:
- [src/WtCore/WtCtaEngine.h:22-34]()
- [src/WtCore/CtaStraBaseCtx.h:58-77]()
- [src/WtBtCore/CtaMocker.h:66-92]()
- [src/Includes/ICtaStraCtx.h:16-35]()

## Components

The CTA Engine is composed of several key components:

| Component | Role | Implementation |
|---|---|---|
| **WtCtaEngine** | Main engine that manages strategy contexts and data flow | [src/WtCore/WtCtaEngine.cpp]() |
| **CtaStraBaseCtx** | Live trading context for strategy execution | [src/WtCore/CtaStraBaseCtx.cpp]() |
| **CtaMocker** | Backtesting context that simulates order execution | [src/WtBtCore/CtaMocker.cpp]() |
| **ICtaStraCtx** | Interface defining strategy context methods | [src/Includes/ICtaStraCtx.h]() |
| **WtCtaRtTicker** | Real-time ticker that manages market time | [src/WtCore/WtCtaTicker.cpp]() |

### Strategy Loading Process

The CTA Engine instantiates strategy contexts through a factory pattern:

```mermaid
sequenceDiagram
    participant Engine as WtCtaEngine
    participant Context as CtaStraBaseCtx
    participant Factory as CtaStrategyFactory
    participant Strategy as CtaStrategy
    
    Engine->>Factory: createStrategyFact()
    Factory-->>Engine: Return factory instance
    Engine->>Factory: createStrategy(name, id)
    Factory-->>Engine: Return strategy instance
    Engine->>Context: Create context with strategy
    Context->>Strategy: init(params)
    Engine->>Engine: addContext(ctx)
    Note over Engine: Strategy ready for execution
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:413-449]()
- [src/WtCore/CtaStraBaseCtx.cpp:55-67]()

## Data Flow

The CTA Engine processes market data and distributes it to strategies through a well-defined flow:

```mermaid
flowchart TD
    subgraph "Market Data Sources"
        TD["Tick Data"]
        BD["Bar Data"]
    end
    
    subgraph "Engine Processing"
        HT["handle_tick()"]
        HB["handle_bar_close()"]
        HS["handle_schedule()"]
    end
    
    subgraph "Strategy Callbacks"
        OT["on_tick()"]
        OB["on_bar()"]
        OS["on_schedule()"]
    end
    
    subgraph "Signal Generation"
        EL["stra_enter_long()"]
        ES["stra_enter_short()"]
        XL["stra_exit_long()"]
        XS["stra_exit_short()"]
        SP["stra_set_position()"]
    end
    
    subgraph "Position Management"
        HP["handle_pos_change()"]
        DO["do_set_position()"]
    end
    
    TD --> HT
    BD --> HB
    
    HT --> OT
    HB --> OB
    HS --> OS
    
    OT --> EL
    OT --> ES
    OT --> XL
    OT --> XS
    OT --> SP
    
    OB --> EL
    OB --> ES
    OB --> XL
    OB --> XS
    OB --> SP
    
    OS --> EL
    OS --> ES
    OS --> XL
    OS --> XS
    OS --> SP
    
    EL --> DO
    ES --> DO
    XL --> DO
    XS --> DO
    SP --> DO
    
    DO --> HP
```

When market data arrives, it is processed through the engine's handlers, which then invoke the appropriate callbacks on strategy contexts. Strategies can then generate trading signals through the provided methods, which ultimately lead to position changes.

Sources:
- [src/WtCore/WtCtaEngine.cpp:475-522]()
- [src/WtCore/WtCtaEngine.cpp:623-656]()
- [src/WtCore/CtaStraBaseCtx.cpp:797-1018]()

## Strategy Context

The strategy context provides the execution environment for a CTA strategy, offering methods for position management, data access, and lifecycle events.

### Key Strategy Interface Methods

| Method | Purpose |
|---|---|
| **on_init()** | Called when the strategy is initialized |
| **on_tick(stdCode, tick)** | Called when a new tick is received for a subscribed instrument |
| **on_bar(stdCode, period, times, bar)** | Called when a bar is closed for a subscribed instrument |
| **on_schedule(curDate, curTime)** | Called on a scheduled basis for regular strategy calculation |
| **on_session_begin(curTDate)** | Called at the beginning of a trading session |
| **on_session_end(curTDate)** | Called at the end of a trading session |

### Order Methods

| Method | Purpose |
|---|---|
| **stra_enter_long(stdCode, qty, userTag)** | Enter a long position |
| **stra_enter_short(stdCode, qty, userTag)** | Enter a short position |
| **stra_exit_long(stdCode, qty, userTag)** | Exit a long position |
| **stra_exit_short(stdCode, qty, userTag)** | Exit a short position |
| **stra_set_position(stdCode, qty, userTag)** | Set position to a target quantity |

### Data Access Methods

| Method | Purpose |
|---|---|
| **stra_get_bars(stdCode, period, count)** | Get historical bar data |
| **stra_get_ticks(stdCode, count)** | Get historical tick data |
| **stra_get_position(stdCode)** | Get current position |
| **stra_get_price(stdCode)** | Get current price |
| **stra_get_fund_data(flag)** | Get account fund information |

Sources:
- [src/Includes/ICtaStraCtx.h:16-45]()
- [src/WtCore/CtaStraBaseCtx.cpp:649-1018]()
- [src/WtBtCore/CtaMocker.cpp:943-1267]()

## Strategy Execution Cycle

The execution of CTA strategies follows a well-defined cycle:

```mermaid
stateDiagram-v2
    [*] --> Initialized: on_init()
    Initialized --> SessionBegin: on_session_begin()
    SessionBegin --> DataProcessing: Market data starts
    
    state DataProcessing {
        Idle --> TickProcessing: New tick
        TickProcessing --> SignalGeneration: on_tick()
        
        Idle --> BarProcessing: Bar closed
        BarProcessing --> SignalGeneration: on_bar()
        
        Idle --> Scheduling: Schedule time
        Scheduling --> SignalGeneration: on_schedule()
        
        SignalGeneration --> PositionUpdate: Trading signal
        PositionUpdate --> Idle: Position changed
    }
    
    DataProcessing --> SessionEnd: End of session
    SessionEnd --> [*]: on_session_end()
```

The most critical part of the cycle is the `on_schedule()` method, which is where the main strategy logic typically executes. The CTA Engine calls this method at regular intervals based on configured main periods.

Sources:
- [src/WtCore/WtCtaEngine.cpp:140-163]()
- [src/WtCore/WtCtaEngine.cpp:211-239]()
- [src/WtCore/WtCtaEngine.cpp:241-406]()

### Strategy Scheduling

The scheduling mechanism in the CTA Engine follows these steps:

1. For each strategy context, check if its main bar period has closed
2. If a main bar has closed, call the strategy's `on_schedule()` method
3. Collect position targets from all strategies
4. Apply risk controls to position targets
5. Submit position targets to execution units

When a thread pool is configured, the engine processes strategies in parallel, improving performance for systems with multiple strategies:

```mermaid
sequenceDiagram
    participant Engine as WtCtaEngine
    participant Pool as ThreadPool
    participant Ctx1 as Strategy Context 1
    participant Ctx2 as Strategy Context 2
    participant Exec as Execution Manager
    
    Engine->>Pool: Schedule Ctx1.on_schedule()
    Engine->>Pool: Schedule Ctx2.on_schedule()
    
    Pool->>Ctx1: Execute on_schedule()
    Pool->>Ctx2: Execute on_schedule()
    
    Ctx1-->>Ctx1: Generate signals
    Ctx2-->>Ctx2: Generate signals
    
    Engine->>Pool: Wait for completion
    
    Engine->>Ctx1: enum_position()
    Ctx1-->>Engine: Position targets
    
    Engine->>Ctx2: enum_position()
    Ctx2-->>Engine: Position targets
    
    Engine->>Engine: Apply risk controls
    Engine->>Exec: commit_cached_targets()
```

Sources:
- [src/WtCore/WtCtaEngine.cpp:241-406]()

## Position Management

The CTA Engine maintains detailed position information for each strategy:

```mermaid
classDiagram
    class PosInfo {
        +_volume: double
        +_closeprofit: double
        +_dynprofit: double
        +_frozen: double
        +_last_entertime: uint64_t
        +_last_exittime: uint64_t
        +_details: vector~DetailInfo~
    }
    
    class DetailInfo {
        +_long: bool
        +_price: double
        +_volume: double
        +_opentime: uint64_t
        +_opentdate: uint32_t
        +_profit: double
        +_max_profit: double
        +_max_loss: double
        +_opentag: char[32]
    }
    
    class SigInfo {
        +_volume: double
        +_sigprice: double
        +_desprice: double
        +_gentime: uint64_t
        +_usertag: string
    }
    
    PosInfo *-- DetailInfo: contains
```

The position management process involves:

1. Receiving position change requests from strategies via `stra_set_position()` or other order methods
2. Updating the strategy's position map
3. Calculating the actual order quantity by comparing with current positions
4. Submitting orders to the execution system
5. Updating position details when orders are executed

Sources:
- [src/WtCore/CtaStraBaseCtx.h:242-313]()
- [src/WtBtCore/CtaMocker.h:242-336]()
- [src/WtCore/CtaStraBaseCtx.cpp:1228-1447]()

## Condition Orders

The CTA Engine supports conditional orders, allowing strategies to set conditions that trigger trades when specific market conditions are met:

```mermaid
classDiagram
    class CondEntrust {
        +_field: WTSCompareField
        +_alg: WTSCompareType
        +_target: double
        +_qty: double
        +_action: char
        +_code: char[32]
        +_usertag: char[32]
    }
    
    class WTSCompareField {
        <<enumeration>>
        WCF_NEWPRICE
        WCF_ASKPRICE
        WCF_BIDPRICE
    }
    
    class WTSCompareType {
        <<enumeration>>
        WCT_Equal
        WCT_Larger
        WCT_Smaller
        WCT_LargerOrEqual
        WCT_SmallerOrEqual
    }
    
    class ConditionActions {
        <<enumeration>>
        COND_ACTION_OL(0)
        COND_ACTION_CL(1)
        COND_ACTION_OS(2)
        COND_ACTION_CS(3)
        COND_ACTION_SP(4)
    }
    
    CondEntrust --> WTSCompareField: uses
    CondEntrust --> WTSCompareType: uses
    CondEntrust --> ConditionActions: uses
```

Condition orders are evaluated on each tick. When a condition is met, the engine:

1. Executes the specified action (open long, close long, etc.)
2. Logs the condition triggering
3. Removes the condition from the active condition list

Sources:
- [src/WtCore/CtaStraBaseCtx.h:33-55]()
- [src/WtCore/CtaStraBaseCtx.cpp:827-927]()
- [src/WtBtCore/CtaMocker.cpp:719-892]()

## Backtesting Implementation

The CTA Engine's backtesting implementation (`CtaMocker`) mirrors the live trading context but with simulated execution:

```mermaid
flowchart TD
    HisDataReplayer["Historical Data Replayer"] -->|Feeds data| CtaMocker

    subgraph "Backtesting Context"
        CtaMocker["CtaMocker"]
        Strategy["CTA Strategy"]
        PosMap["Position Map"]
        SignalMap["Signal Map"]
        ConditionMap["Condition Map"]
        
        CtaMocker -->|"Calls callbacks"| Strategy
        Strategy -->|"Generates signals"| CtaMocker
        CtaMocker -->|"Updates"| PosMap
        CtaMocker -->|"Processes"| SignalMap
        CtaMocker -->|"Evaluates"| ConditionMap
    end
    
    CtaMocker -->|"Outputs"| Results["Backtesting Results"]
    
    Results --> Trades["Trades Log"]
    Results --> Positions["Positions Log"]
    Results --> PnL["Profit/Loss Log"]
    Results --> Signals["Signals Log"]
    Results --> Charts["Chart Data"]
```

The backtesting process includes these key features:

1. **Simulated execution** - Processes orders immediately with configurable slippage
2. **Performance tracking** - Records detailed performance metrics
3. **Data logging** - Saves trades, positions, and signals for analysis
4. **Chart data** - Generates chart data for visualization
5. **Incremental backtest** - Supports loading previous backtest results for continuation

Sources:
- [src/WtBtCore/CtaMocker.cpp:57-81]()
- [src/WtBtCore/CtaMocker.cpp:338-392]()
- [src/WtBtCore/CtaMocker.cpp:624-691]()

### Slippage Simulation

The CtaMocker supports both fixed and ratio-based slippage:

```cpp
double thePrice = price;  // Original price
if(_slippage != 0)
{
    if(_ratio_slippage)
    {
        // Ratio slippage (in basis points)
        double rate = _slippage * 0.0001;
        thePrice = price * (1 + rate * (isBuy ? 1 : -1));
    }
    else
    {
        // Fixed slippage (in points)
        thePrice += _slippage * (isBuy ? 1 : -1);
    }
}
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:1287-1301]()

## Conclusion

The CTA Engine is a sophisticated component of the WonderTrader framework that manages standard trading strategies. It provides a flexible and efficient environment for strategy execution, with comprehensive features for position management, condition orders, and detailed performance tracking. The engine's design allows for both live trading and backtesting with the same strategy code, facilitating the development and deployment of trading strategies.

---

# Page: HFT Engine

# HFT Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)
- [src/WtCore/WtCtaEngine.cpp](src/WtCore/WtCtaEngine.cpp)
- [src/WtCore/WtCtaEngine.h](src/WtCore/WtCtaEngine.h)
- [src/WtCore/WtEngine.cpp](src/WtCore/WtEngine.cpp)
- [src/WtCore/WtEngine.h](src/WtCore/WtEngine.h)
- [src/WtCore/WtHftEngine.cpp](src/WtCore/WtHftEngine.cpp)
- [src/WtCore/WtHftEngine.h](src/WtCore/WtHftEngine.h)
- [src/WtCore/WtSelEngine.cpp](src/WtCore/WtSelEngine.cpp)
- [src/WtCore/WtSelEngine.h](src/WtCore/WtSelEngine.h)

</details>



The High-Frequency Trading (HFT) Engine is a specialized component of the WonderTrader framework designed for executing low-latency trading strategies. Unlike the CTA Engine which focuses on traditional trend-following and mean-reversion strategies, the HFT Engine is built to handle tick-by-tick data, order details, order queues, and transaction data with minimal latency. For information about other trading engines, see [Trading Engines](#2), [CTA Engine](#2.1), [SEL Engine](#2.3), and [UFT Engine](#2.4).

## Architecture Overview

The HFT Engine follows a modular design that separates strategy logic from market data processing and order execution. This separation allows for high performance and flexibility in implementing different HFT strategies.

```mermaid
classDiagram
    class WtEngine {
        +init()
        +run()
        +on_tick()
        +handle_push_quote()
    }
    
    class WtHftEngine {
        +init()
        +run()
        +addContext()
        +handle_push_quote()
        +handle_push_order_detail()
        +handle_push_order_queue()
        +handle_push_transaction()
    }
    
    class IHftStraCtx {
        <<interface>>
        +on_init()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +stra_buy()
        +stra_sell()
        +stra_cancel()
    }
    
    class HftStraBaseCtx {
        +on_init()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +stra_buy()
        +stra_sell()
        +stra_cancel()
    }
    
    class HftMocker {
        +init_hft_factory()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +stra_buy()
        +stra_sell()
        +stra_cancel()
    }
    
    class HftStrategy {
        <<interface>>
        +on_init()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
    }
    
    class TraderAdapter {
        +buy()
        +sell()
        +cancel()
    }
    
    WtEngine <|-- WtHftEngine
    IHftStraCtx <|.. HftStraBaseCtx
    IHftStraCtx <|.. HftMocker
    WtHftEngine *-- HftStraBaseCtx : "manages"
    HftStraBaseCtx *-- HftStrategy : "executes"
    HftStraBaseCtx --> TraderAdapter : "uses"
    HftMocker *-- HftStrategy : "executes in backtest"
```

Sources: [src/WtCore/WtHftEngine.cpp:32-339](), [src/WtCore/HftStraBaseCtx.cpp:30-1301](), [src/WtBtCore/HftMocker.cpp:118-1202]()

## Key Components

### WtHftEngine

The central component that manages HFT strategies and handles market data processing. It inherits from WtEngine and adds specialized functionality for HFT trading.

Key responsibilities:
- Managing strategy contexts
- Processing tick data, order details, order queues, and transaction data
- Routing market data to the appropriate strategies
- Managing order execution and position tracking

### HftStraBaseCtx (Strategy Context)

The base implementation of the IHftStraCtx interface that provides a runtime environment for HFT strategies. It serves as the bridge between the strategy logic and the trading engine.

Key responsibilities:
- Executing strategy-generated signals (buy, sell, cancel)
- Managing strategy positions and calculating profits
- Providing market data to the strategy
- Logging trading activities and performance metrics

### HFT Strategies

User-defined components that implement trading logic. Strategies interact with the market through the context (HftStraBaseCtx) and don't directly communicate with data sources or trading platforms.

### HftMocker

Used for backtesting HFT strategies. It implements the same IHftStraCtx interface as HftStraBaseCtx but simulates market conditions and order execution instead of interacting with real markets.

## Data Flow

The HFT Engine processes various types of market data and routes them to strategy contexts, which generate trading signals that are then executed through trader adapters.

```mermaid
flowchart TD
    subgraph "Market Data Sources"
        TickData["Tick Data"]
        OrderDetail["Order Detail Data"]
        OrderQueue["Order Queue Data"]
        TransactionData["Transaction Data"]
    end
    
    subgraph "WtHftEngine"
        HandleTick["handle_push_quote()"]
        HandleOrderDetail["handle_push_order_detail()"]
        HandleOrderQueue["handle_push_order_queue()"]
        HandleTransaction["handle_push_transaction()"]
    end
    
    subgraph "Strategy Context"
        OnTick["on_tick()"]
        OnOrderDetail["on_order_detail()"]
        OnOrderQueue["on_order_queue()"]
        OnTransaction["on_transaction()"]
        StraBuy["stra_buy()"]
        StraSell["stra_sell()"]
        StraCancel["stra_cancel()"]
    end
    
    subgraph "Trader Adapter"
        Buy["buy()"]
        Sell["sell()"]
        Cancel["cancel()"]
    end
    
    TickData --> HandleTick
    OrderDetail --> HandleOrderDetail
    OrderQueue --> HandleOrderQueue
    TransactionData --> HandleTransaction
    
    HandleTick --> OnTick
    HandleOrderDetail --> OnOrderDetail
    HandleOrderQueue --> OnOrderQueue
    HandleTransaction --> OnTransaction
    
    OnTick --> StraBuy
    OnTick --> StraSell
    OnTick --> StraCancel
    OnOrderDetail --> StraBuy
    OnOrderDetail --> StraSell
    OnOrderDetail --> StraCancel
    OnOrderQueue --> StraBuy
    OnOrderQueue --> StraSell
    OnOrderQueue --> StraCancel
    OnTransaction --> StraBuy
    OnTransaction --> StraSell
    OnTransaction --> StraCancel
    
    StraBuy --> Buy
    StraSell --> Sell
    StraCancel --> Cancel
```

Sources: [src/WtCore/WtHftEngine.cpp:211-339](), [src/WtCore/HftStraBaseCtx.cpp:137-166]()

## Market Data Processing

The HFT Engine processes four types of market data:

| Data Type | Description | Handler Method |
|-----------|-------------|---------------|
| Tick Data | Current price, volume, bid/ask information | `on_tick()` |
| Order Queue Data | Pending orders at each price level | `on_order_queue()` |
| Order Detail Data | Detailed information about individual orders | `on_order_detail()` |
| Transaction Data | Executed trades with price and volume | `on_transaction()` |

Unlike the CTA Engine which primarily uses bar data, the HFT Engine focuses on processing high-resolution market data for time-sensitive trading decisions.

Sources: [src/WtCore/WtHftEngine.cpp:211-339](), [src/WtCore/HftStraBaseCtx.cpp:137-168]()

## Strategy Context Implementation

The HFT strategy context (HftStraBaseCtx) provides several key methods that strategies can use to interact with the market.

### Trading Methods

| Method | Description |
|--------|-------------|
| `stra_buy` | Place a buy order with specified price and quantity |
| `stra_sell` | Place a sell order with specified price and quantity |
| `stra_cancel` | Cancel an existing order by order ID or by code and side |

These methods internally route to the TraderAdapter which communicates with the actual trading platform.

### Market Data Callbacks

| Callback | Description |
|----------|-------------|
| `on_tick` | Called when new tick data is received |
| `on_order_queue` | Called when order queue data is updated |
| `on_order_detail` | Called when order detail data is updated |
| `on_transaction` | Called when transaction data is received |

HFT strategies implement these callbacks to react to changes in market data.

### Position and Order Management

The context maintains the positions and orders for each strategy, calculating profits and risk metrics in real-time.

Sources: [src/WtCore/HftStraBaseCtx.cpp:206-296](), [src/WtCore/HftStraBaseCtx.cpp:137-182]()

## Strategy Lifecycle

```mermaid
sequenceDiagram
    participant Engine as WtHftEngine
    participant Context as HftStraBaseCtx
    participant Strategy as HftStrategy
    participant Trader as TraderAdapter
    
    Engine->>Context: create
    Context->>Strategy: create
    Engine->>Context: on_init()
    Context->>Strategy: on_init()
    
    loop For each market data event
        Engine->>Context: on_tick()/on_order_detail()/etc.
        Context->>Strategy: on_tick()/on_order_detail()/etc.
        Strategy->>Context: stra_buy()/stra_sell()/stra_cancel()
        Context->>Trader: buy()/sell()/cancel()
        Trader-->>Context: order feedback
        Context-->>Strategy: position updates
    end
    
    Engine->>Context: on_session_end()
    Context->>Strategy: on_session_end()
```

Sources: [src/WtCore/WtHftEngine.cpp:60-77](), [src/WtCore/WtHftEngine.cpp:240-298]()

## Backtesting HFT Strategies

WonderTrader provides the HftMocker class for backtesting HFT strategies. It implements the same IHftStraCtx interface as HftStraBaseCtx but simulates market conditions and order execution.

Key features:
- Simulates execution with configurable slippage and error rates
- Processes historical tick, order detail, order queue, and transaction data
- Calculates profits and generates performance metrics
- Produces detailed logs for analysis

```mermaid
flowchart TD
    subgraph "Historical Data"
        HistTicks["Historical Ticks"]
        HistOrderDetails["Historical Order Details"]
        HistOrderQueues["Historical Order Queues"]
        HistTransactions["Historical Transactions"]
    end
    
    subgraph "HftMocker"
        HandleTick["handle_tick()"]
        HandleOrderDetail["handle_order_detail()"]
        HandleOrderQueue["handle_order_queue()"]
        HandleTransaction["handle_transaction()"]
        ProcOrder["procOrder()"]
    end
    
    subgraph "Strategy"
        OnTick["on_tick()"]
        OnOrderDetail["on_order_detail()"]
        OnOrderQueue["on_order_queue()"]
        OnTransaction["on_transaction()"]
        StraBuy["stra_buy()"]
        StraSell["stra_sell()"]
        StraCancel["stra_cancel()"]
    end
    
    subgraph "Results"
        TradeLog["Trade Logs"]
        PositionLog["Position Logs"]
        ProfitLog["Profit Analysis"]
    end
    
    HistTicks --> HandleTick
    HistOrderDetails --> HandleOrderDetail
    HistOrderQueues --> HandleOrderQueue
    HistTransactions --> HandleTransaction
    
    HandleTick --> OnTick
    HandleOrderDetail --> OnOrderDetail
    HandleOrderQueue --> OnOrderQueue
    HandleTransaction --> OnTransaction
    
    OnTick --> StraBuy
    OnTick --> StraSell
    OnTick --> StraCancel
    
    StraBuy --> ProcOrder
    StraSell --> ProcOrder
    StraCancel --> ProcOrder
    
    ProcOrder --> TradeLog
    ProcOrder --> PositionLog
    ProcOrder --> ProfitLog
```

Sources: [src/WtBtCore/HftMocker.cpp:118-429](), [src/WtBtCore/HftMocker.cpp:544-1202]()

## Configuration

The HFT Engine is configured through JSON configuration files. Below are the key configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `use_newpx` | Whether to use the latest price for order matching in backtest |
| `error_rate` | Simulated error rate for orders in backtest |
| `match_this_tick` | Whether to match orders in the same tick in backtest |
| `strategy.name` | Name of the strategy class |
| `strategy.id` | Unique identifier for the strategy instance |
| `strategy.params` | Strategy-specific parameters |

Source: [src/WtBtCore/HftMocker.cpp:213-249]()

## Creating Custom HFT Strategies

Custom HFT strategies must implement the HftStrategy interface and provide implementations for the required callbacks.

```cpp
class MyHftStrategy : public HftStrategy
{
public:
    virtual void on_init(IHftStraCtx* ctx) override;
    virtual void on_tick(IHftStraCtx* ctx, const char* stdCode, WTSTickData* newTick) override;
    virtual void on_order_queue(IHftStraCtx* ctx, const char* stdCode, WTSOrdQueData* newOrdQue) override;
    virtual void on_order_detail(IHftStraCtx* ctx, const char* stdCode, WTSOrdDtlData* newOrdDtl) override;
    virtual void on_transaction(IHftStraCtx* ctx, const char* stdCode, WTSTransData* newTrans) override;
    virtual void on_bar(IHftStraCtx* ctx, const char* stdCode, const char* period, uint32_t times, WTSBarStruct* newBar) override;
};
```

Key considerations for HFT strategy development:
- Focus on low-latency processing and decision making
- Leverage order book data (order queues, order details) for market microstructure insights
- Carefully manage order execution to minimize market impact
- Optimize for specific trading pairs or instruments

## Integration with WonderTrader Framework

The HFT Engine integrates with the larger WonderTrader framework through several interfaces:

```mermaid
flowchart TB
    subgraph "Core Engines"
        WtEngine["WtEngine"]
        WtHftEngine["WtHftEngine"]
        WtCtaEngine["WtCtaEngine"]
        WtSelEngine["WtSelEngine"]
        WtUftEngine["WtUftEngine"]
    end
    
    subgraph "Data Management"
        WtDtMgr["WtDtMgr"]
        IBaseDataMgr["IBaseDataMgr"]
        IHotMgr["IHotMgr"]
    end
    
    subgraph "Trading Interface"
        TraderAdapter["TraderAdapter"]
        ParserAdapter["ParserAdapter"]
    end
    
    subgraph "HFT Strategy Layer"
        HftStraBaseCtx["HftStraBaseCtx"]
        HftStrategy["HftStrategy"]
    end
    
    WtEngine --> WtHftEngine
    
    WtHftEngine --> HftStraBaseCtx
    HftStraBaseCtx --> HftStrategy
    
    WtHftEngine -->|"uses"| WtDtMgr
    WtHftEngine -->|"uses"| IBaseDataMgr
    WtHftEngine -->|"uses"| IHotMgr
    
    HftStraBaseCtx -->|"executes trades through"| TraderAdapter
    WtHftEngine -->|"receives data from"| ParserAdapter
```

Sources: [src/WtCore/WtHftEngine.cpp:52-58](), [src/WtCore/HftStraBaseCtx.cpp:55-58]()

## Comparison with Other Trading Engines

| Feature | HFT Engine | CTA Engine | SEL Engine | UFT Engine |
|---------|------------|------------|------------|------------|
| Data Types | Ticks, Order Details, Order Queues, Transactions | Bars, Ticks | Bars, Ticks | Ultra-low latency data |
| Typical Timeframe | Milliseconds to seconds | Minutes to days | Minutes to weeks | Microseconds to milliseconds |
| Strategy Focus | Market microstructure, order book imbalance | Trend following, mean reversion | Portfolio selection, asset allocation | Ultra-low latency arbitrage |
| Primary Use Case | Market making, short-term alpha capture | Directional trading, swing trading | Multi-asset allocation | Arbitrage, ultra-low latency trading |

The HFT Engine's key advantage is its ability to process various types of high-resolution market data with minimal latency, making it suitable for strategies that exploit short-term market inefficiencies.

Sources: [src/WtCore/HftStraBaseCtx.cpp:137-182](), [src/WtCore/WtHftEngine.cpp:211-339]()

## Performance Considerations

When implementing HFT strategies, consider the following performance aspects:

1. **Latency Optimization**: Minimize processing time in callbacks to reduce trading latency
2. **Data Filtering**: Process only relevant data to avoid unnecessary computations
3. **Memory Management**: Avoid excessive memory allocations in critical paths
4. **Order Execution**: Use limit orders strategically to avoid market impact
5. **Risk Management**: Implement strict position and exposure limits

The HFT Engine is designed to balance performance with flexibility, providing a robust framework for developing and deploying high-frequency trading strategies.

---

# Page: SEL Engine

# SEL Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)
- [src/WtCore/WtCtaEngine.cpp](src/WtCore/WtCtaEngine.cpp)
- [src/WtCore/WtCtaEngine.h](src/WtCore/WtCtaEngine.h)
- [src/WtCore/WtEngine.cpp](src/WtCore/WtEngine.cpp)
- [src/WtCore/WtEngine.h](src/WtCore/WtEngine.h)
- [src/WtCore/WtHftEngine.cpp](src/WtCore/WtHftEngine.cpp)
- [src/WtCore/WtHftEngine.h](src/WtCore/WtHftEngine.h)
- [src/WtCore/WtSelEngine.cpp](src/WtCore/WtSelEngine.cpp)
- [src/WtCore/WtSelEngine.h](src/WtCore/WtSelEngine.h)

</details>



The Selection (SEL) Engine is a specialized component within the WonderTrader framework designed for handling multi-instrument strategies executed on a scheduled basis. While the CTA Engine focuses on continuous strategies and the HFT Engine handles high-frequency trading, the SEL Engine is optimized for portfolio management and selection-based strategies that operate on multiple instruments according to predefined schedules (daily, weekly, monthly, etc.).

## Architecture Overview

The SEL Engine is one of the four primary trading engines in WonderTrader, alongside CTA (Commodity Trading Advisor), HFT (High-Frequency Trading), and UFT (Ultra-Fast Trading) engines. It provides the infrastructure for executing selection-based trading strategies that typically manage a portfolio of instruments.

```mermaid
classDiagram
    class WtEngine {
        +set_date_time()
        +set_trading_date()
        +get_commodity_info()
        +get_contract_info()
        +on_tick()
        +on_bar()
        +handle_push_quote()
    }
    
    class WtSelEngine {
        -_tm_ticker: WtSelRtTicker*
        -_ctx_map: ContextMap
        -_tasks: TaskMap
        +run()
        +init()
        +addContext()
        +getContext()
        +on_schedule()
        +on_tick()
        +on_bar()
        +on_minute_end()
        +handle_pos_change()
    }
    
    class ISelStraCtx {
        <<interface>>
        +id(): uint32_t
        +on_init()
        +on_session_begin()
        +on_session_end()
        +on_tick()
        +on_bar()
        +on_schedule()
        +stra_enter_long()
        +stra_enter_short()
        +stra_exit_long()
        +stra_exit_short()
    }
    
    class SelStraBaseCtx {
        -_engine: WtSelEngine*
        -_context_id: uint32_t
        -_pos_map: PositionMap
        -_fund_info: FundInfo
        +id(): uint32_t
        +on_init()
        +on_tick()
        +on_bar()
        +on_schedule()
        +do_set_position()
        +update_dyn_profit()
    }
    
    class WtSelRtTicker {
        -_engine: WtSelEngine*
        +init()
        +on_tick()
        +on_schedule()
    }
    
    WtEngine <|-- WtSelEngine
    ISelStraCtx <|-- SelStraBaseCtx
    WtSelEngine o-- WtSelRtTicker
    WtSelEngine o-- SelStraBaseCtx
```

Sources:
- [src/WtCore/WtSelEngine.cpp:33-56]()
- [src/WtCore/WtSelEngine.h:33-61]()
- [src/WtCore/SelStraBaseCtx.cpp:36-48]()
- [src/WtCore/SelStraBaseCtx.h:36-59]()

## Key Components

### WtSelEngine

The core component of the Selection Engine that manages strategy contexts, schedules strategy execution, and processes market data.

#### Main responsibilities:
1. Managing strategy contexts (selectors)
2. Schedule-based execution of strategies
3. Processing tick and bar data
4. Managing position changes across multiple instruments
5. Handling trade execution

### SelStraBaseCtx

The base context class for SEL strategies, providing the interface between strategies and the engine.

#### Main responsibilities:
1. Position management
2. Order execution
3. Performance tracking
4. Strategy lifecycle management (initialization, session, etc.)
5. Data access (ticks, bars, etc.)

### WtSelRtTicker

Handles real-time tick data and triggers scheduled execution.

Sources:
- [src/WtCore/WtSelEngine.cpp:209-327]()
- [src/WtCore/SelStraBaseCtx.cpp:36-48]()

## Execution Flow

```mermaid
sequenceDiagram
    participant WtSelEngine
    participant WtSelRtTicker
    participant SelStraBaseCtx
    participant ExecutionManager
    
    WtSelRtTicker->>WtSelEngine: on_minute_end(curDate, curTime)
    WtSelEngine->>WtSelEngine: Check scheduled tasks
    WtSelEngine->>SelStraBaseCtx: on_schedule(curDate, curTime, nextTime)
    SelStraBaseCtx->>SelStraBaseCtx: Strategy calculations
    SelStraBaseCtx->>WtSelEngine: handle_pos_change(code, diff)
    WtSelEngine->>ExecutionManager: Process position changes
    
    WtSelRtTicker->>WtSelEngine: on_tick(code, tick)
    WtSelEngine->>SelStraBaseCtx: on_tick(code, tick)
    
    WtSelRtTicker->>WtSelEngine: on_bar(code, period, bar)
    WtSelEngine->>SelStraBaseCtx: on_bar(code, period, bar)
```

Sources:
- [src/WtCore/WtSelEngine.cpp:209-327]()
- [src/WtCore/WtSelEngine.cpp:70-88]()
- [src/WtCore/WtSelEngine.cpp:90-207]()

## Scheduling Mechanism

One of the key features of the SEL Engine is its scheduling mechanism. Unlike the CTA or HFT engines that run continuously, the SEL Engine executes strategies according to a predefined schedule.

```mermaid
graph TD
    subgraph "Schedule Types"
        TPT_Daily["Daily"]
        TPT_Minute["Minute"]
        TPT_Weekly["Weekly"]
        TPT_Monthly["Monthly"]
        TPT_Yearly["Yearly"]
    end
    
    subgraph "Execution Flow"
        CheckTime["Check Next Minute"]
        CheckTask["Check Scheduled Tasks"]
        ProcessTask["Process Task"]
        TriggerStrategy["Trigger Strategy"]
    end
    
    CheckTime --> CheckTask
    CheckTask --> |"Match Found"| ProcessTask
    CheckTask --> |"No Match"| CheckTime
    ProcessTask --> |"Holiday Check"| TriggerStrategy
    TriggerStrategy --> CheckTime
```

The engine supports various scheduling periods:
- **Daily**: Execute at a specific time each trading day
- **Minute**: Execute every N minutes
- **Weekly**: Execute on a specific day of the week
- **Monthly**: Execute on a specific day of the month
- **Yearly**: Execute on a specific day of the year

Sources:
- [src/WtCore/WtSelEngine.cpp:209-327]()

## Position Management

The SEL Engine includes robust position management capabilities, essential for multi-instrument strategies:

1. **Position tracking**: Maintains a map of positions across all instruments
2. **Dynamic profit calculation**: Updates profit/loss in real-time as market prices change
3. **Execution handling**: Translates position targets into actual orders
4. **Cross-instrument risk management**: Applies risk controls across the entire portfolio

```mermaid
graph TD
    subgraph "Position Management"
        PosMap["Position Map"]
        DynProfit["Dynamic Profit Calculation"]
        PosChange["Position Change Handler"]
        ExecMgr["Execution Manager"]
    end
    
    Strategy["SEL Strategy"] --> |"set_position()"| PosChange
    PosChange --> |"Update"| PosMap
    PosMap --> |"Position Data"| DynProfit
    MarketData["Market Data"] --> |"Price Updates"| DynProfit
    PosChange --> |"Execute Orders"| ExecMgr
    ExecMgr --> |"Order Status"| Strategy
```

Sources:
- [src/WtCore/SelStraBaseCtx.cpp:754-795]()
- [src/WtCore/WtSelEngine.cpp:421-472]()

## Backtesting Support

The SEL Engine is fully supported in the backtesting framework through the SelMocker class, which simulates the behavior of the engine in a historical data environment.

```mermaid
graph TD
    subgraph "Live Trading"
        WtSelEngine["WtSelEngine"]
        SelStraBaseCtx["SelStraBaseCtx"]
        LiveData["Live Market Data"]
    end
    
    subgraph "Backtesting"
        HisDataReplayer["HisDataReplayer"]
        SelMocker["SelMocker"]
        HistoricalData["Historical Data"]
    end
    
    LiveData --> WtSelEngine
    WtSelEngine --> SelStraBaseCtx
    
    HistoricalData --> HisDataReplayer
    HisDataReplayer --> SelMocker
    
    SelStraBaseCtx -.-> |"Same Interface"| SelMocker
```

The SelMocker implements the same interface as SelStraBaseCtx, allowing strategies to be tested in a simulated environment before deployment.

Sources:
- [src/WtBtCore/SelMocker.cpp:36-56]()
- [src/WtBtCore/SelMocker.h:27-43]()

## Integration with Other Components

The SEL Engine integrates with several other components in the WonderTrader framework:

1. **Data Management**: Accesses market data through the data manager
2. **Execution**: Routes orders through the execution manager
3. **Risk Management**: Enforces risk controls defined in the risk manager
4. **Event Notification**: Raises events for logging and monitoring

```mermaid
graph TD
    subgraph "WonderTrader Framework"
        WtSelEngine["WtSelEngine"]
        DataMgr["Data Manager"]
        ExecMgr["Execution Manager"]
        RiskMgr["Risk Manager"]
        EventNotifier["Event Notifier"]
    end
    
    DataMgr --> |"Market Data"| WtSelEngine
    WtSelEngine --> |"Orders"| ExecMgr
    RiskMgr --> |"Risk Controls"| WtSelEngine
    WtSelEngine --> |"Events"| EventNotifier
```

Sources:
- [src/WtCore/WtSelEngine.cpp:52-61]()
- [src/WtCore/WtSelEngine.cpp:322-383]()

## Strategy Implementation Example

To implement a Selection strategy, you need to:

1. Create a class that implements the ISelStragey interface
2. Override the required methods (on_init, on_schedule, etc.)
3. Register your strategy with the SEL Engine

The key method to implement is `on_schedule`, which is called according to the defined schedule. Within this method, you would:
- Analyze market data
- Determine target positions for each instrument
- Set positions using `stra_set_position` or related methods

When a strategy sets a position, the SEL Engine:
1. Calculates the difference from the current position
2. Handles position change notifications
3. Routes orders through the execution manager
4. Tracks performance across all instruments

Sources:
- [src/WtCore/SelStraBaseCtx.cpp:209-327]()
- [src/WtCore/WtSelEngine.cpp:421-472]()

## Comparison with Other Engines

The WonderTrader framework includes multiple engine types, each designed for different trading approaches:

| Engine | Purpose | Execution Model | Typical Use Cases |
|--------|---------|-----------------|-------------------|
| SEL Engine | Multi-instrument selection | Schedule-based | Portfolio management, asset allocation |
| CTA Engine | Commodity Trading Advisor | Event-driven | Trend following, mean reversion |
| HFT Engine | High-Frequency Trading | Tick-based | Market making, statistical arbitrage |
| UFT Engine | Ultra-Fast Trading | Ultra-low latency | Ultra-high-frequency strategies |

The SEL Engine is specifically optimized for strategies that:
- Manage a portfolio of instruments
- Make allocation decisions on a scheduled basis
- Need cross-instrument portfolio analysis
- Focus on selection rather than continuous trading

Sources:
- [src/WtCore/WtSelEngine.cpp:1-12]()
- [src/WtCore/WtCtaEngine.cpp:1-12]()
- [src/WtCore/WtHftEngine.cpp:1-12]()

## Conclusion

The SEL Engine provides a comprehensive framework for implementing selection-based, multi-instrument strategies within WonderTrader. Its schedule-based execution model, robust position management, and integration with other system components make it well-suited for portfolio management and asset allocation strategies.

To use the SEL Engine effectively, understand:
1. The scheduling mechanism and different schedule types
2. Position management across multiple instruments
3. Integration with the execution and risk management systems
4. Differences between live trading and backtesting implementations

For complementary information about CTA strategies, see [CTA Engine](#2.1), and for high-frequency trading strategies, see [HFT Engine](#2.2).

---

# Page: UFT Engine

# UFT Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IUftStraCtx.h](src/Includes/IUftStraCtx.h)
- [src/Share/CpuHelper.hpp](src/Share/CpuHelper.hpp)
- [src/WtLatencyUFT/UftLatencyTool.cpp](src/WtLatencyUFT/UftLatencyTool.cpp)
- [src/WtLatencyUFT/UftLatencyTool.h](src/WtLatencyUFT/UftLatencyTool.h)
- [src/WtShareHelper/ShareBlocks.cpp](src/WtShareHelper/ShareBlocks.cpp)
- [src/WtShareHelper/ShareBlocks.h](src/WtShareHelper/ShareBlocks.h)
- [src/WtShareHelper/WtShareHelper.cpp](src/WtShareHelper/WtShareHelper.cpp)
- [src/WtShareHelper/WtShareHelper.h](src/WtShareHelper/WtShareHelper.h)
- [src/WtUftCore/ITrdNotifySink.h](src/WtUftCore/ITrdNotifySink.h)
- [src/WtUftCore/ShareManager.cpp](src/WtUftCore/ShareManager.cpp)
- [src/WtUftCore/ShareManager.h](src/WtUftCore/ShareManager.h)
- [src/WtUftCore/UftDataDefs.h](src/WtUftCore/UftDataDefs.h)
- [src/WtUftCore/UftStraContext.cpp](src/WtUftCore/UftStraContext.cpp)
- [src/WtUftCore/UftStraContext.h](src/WtUftCore/UftStraContext.h)
- [src/WtUftCore/WtUftCore.vcxproj](src/WtUftCore/WtUftCore.vcxproj)
- [src/WtUftCore/WtUftCore.vcxproj.filters](src/WtUftCore/WtUftCore.vcxproj.filters)
- [src/WtUftCore/WtUftEngine.cpp](src/WtUftCore/WtUftEngine.cpp)
- [src/WtUftCore/WtUftEngine.h](src/WtUftCore/WtUftEngine.h)

</details>



The Ultra-Fast Trading (UFT) Engine is a specialized component of the WonderTrader framework designed for ultra-low-latency trading strategies. This document explains the architecture, components, and functionality of the UFT Engine, which enables high-performance trading with minimal latency for time-sensitive trading strategies.

For information about other WonderTrader engine types like CTA, HFT, or SEL engines, see the respective documentation pages ([CTA Engine](#2.1), [HFT Engine](#2.2), [SEL Engine](#2.3)).

## Overview

The UFT Engine is optimized for ultra-low-latency trading where microsecond-level response times are critical. It provides a framework for implementing strategies that respond immediately to market events such as tick data, order queue updates, order detail changes, and transaction data. The engine uses shared memory for inter-process communication and parameter synchronization, allowing for efficient data sharing between components.

```mermaid
graph TD
    subgraph "UFT Engine System"
        Engine["WtUftEngine"]
        Context["UftStraContext"]
        Strategy["UftStrategy"]
        ShareMgr["ShareManager"]
        Parser["ParserAdapter"]
        Trader["TraderAdapter"]
    end
    
    subgraph "External Systems"
        Market["Market Data Source"]
        Exchange["Trading Exchange"]
    end
    
    Market -->|"Market Data"| Parser
    Parser -->|"Ticks, OrdQue, OrdDtl, Trans"| Engine
    Engine -->|"Strategy Events"| Context
    Context -->|"on_tick, on_order_queue, etc."| Strategy
    Strategy -->|"Trading Signals"| Context
    Context -->|"Orders"| Trader
    Trader -->|"Executions"| Exchange
    ShareMgr <-->|"Parameter Sync"| Context
```

Sources: [src/WtUftCore/WtUftEngine.h](), [src/WtUftCore/UftStraContext.h](), [src/Includes/IUftStraCtx.h]()

## Core Components

### WtUftEngine

The WtUftEngine is the central component responsible for managing trading strategies, processing market data, and coordinating the execution of trades. It maintains a collection of strategy contexts and routes market data to the appropriate strategies.

Key responsibilities include:
- Managing strategy contexts
- Processing tick data, order queues, order details, and transactions
- Handling session events (begin/end)
- Providing access to historical data
- Managing subscriptions to different data types

```mermaid
classDiagram
    class WtUftEngine {
        -_ctx_map: ContextMap
        -_tick_sub_map: StraSubMap
        -_ordque_sub_map: StraSubMap
        -_orddtl_sub_map: StraSubMap
        -_trans_sub_map: StraSubMap
        +init()
        +run()
        +addContext()
        +on_tick()
        +handle_push_quote()
        +handle_push_order_detail()
        +handle_push_order_queue()
        +handle_push_transaction()
    }
    
    class UftStraContext {
        -_strategy: UftStrategy*
        -_trader: TraderAdapter*
        -_positions: Map~string, PosInfo~
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +stra_enter_long()
        +stra_enter_short()
        +stra_exit_long()
        +stra_exit_short()
    }
    
    class IUftStraCtx {
        +on_init()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +on_bar()
        +stra_buy()
        +stra_sell()
    }
    
    WtUftEngine o-- UftStraContext: "manages"
    IUftStraCtx <|-- UftStraContext: "implements"
```

Sources: [src/WtUftCore/WtUftEngine.h:58-159](), [src/WtUftCore/WtUftEngine.cpp:30-403]()

### UftStraContext

The UftStraContext is the bridge between the engine and strategy implementations. It provides the strategy with market data and execution capabilities while managing position tracking, order management, and parameter synchronization.

Key features:
- Position tracking and management
- Order execution and tracking
- Market data subscription
- Parameter synchronization via shared memory
- Strategy lifecycle management

```mermaid
graph TD
    subgraph "UftStraContext"
        direction LR
        DataHandling["Data Handling\n(on_tick, on_order_queue, etc.)"]
        OrderExecution["Order Execution\n(stra_buy, stra_sell, etc.)"]
        PositionMgmt["Position Management"]
        ParamSync["Parameter Synchronization"]
    end
    
    Engine["WtUftEngine"] -->|"Market Data"| DataHandling
    Strategy["UftStrategy"] -->|"Trading Signals"| OrderExecution
    OrderExecution -->|"Order Requests"| Trader["TraderAdapter"]
    Trader -->|"Executions/Fills"| PositionMgmt
    ParamSync <-->|"Parameter Updates"| ShareMgr["ShareManager"]
```

Sources: [src/WtUftCore/UftStraContext.h:26-328](), [src/WtUftCore/UftStraContext.cpp:38-986]()

### Shared Memory System

The UFT Engine uses a sophisticated shared memory system to enable efficient inter-process communication and parameter synchronization. This is particularly important for ultra-low-latency strategies where performance is critical.

#### ShareManager and ShareBlocks

The shared memory system is implemented through two main components:
- **ShareManager**: Handles high-level operations for parameter sharing and monitoring
- **ShareBlocks**: Provides low-level shared memory allocation and management

```mermaid
classDiagram
    class ShareManager {
        -_inited: bool
        -_exchg: string
        -_sync: string
        -_secnames: Map~string, uint64_t~
        +initialize()
        +init_domain()
        +start_watching()
        +commit_param_watcher()
        +set_value()
        +get_value()
        +allocate_value()
    }
    
    class ShareBlocks {
        -_shm_blocks: ShmBlockMap
        -_cmd_blocks: CmdBlockMap
        +init_master()
        +init_slave()
        +update_slave()
        +allocate_string()
        +allocate_int32()
        +allocate_double()
        +get_string()
        +get_int32()
        +get_double()
    }
    
    ShareManager --> ShareBlocks: "uses"
```

Sources: [src/WtShareHelper/ShareBlocks.h:102-192](), [src/WtShareHelper/ShareBlocks.cpp:8-740](), [src/WtUftCore/ShareManager.h:36-136](), [src/WtUftCore/ShareManager.cpp:10-260]()

The shared memory system provides:
- Parameter watching and notification
- Synchronized access to shared parameters
- Data sharing between processes
- Command-based inter-process communication

## Parameter Synchronization and Monitoring

UFT strategies can watch, read, and synchronize parameters using shared memory, enabling real-time parameter adjustments without restarting the strategy.

### Parameter Operations

| Operation | Description | Example Methods |
|-----------|-------------|-----------------|
| Watch | Monitor parameter for changes | `watch_param(name, initVal)` |
| Read | Read current parameter value | `read_param(name, defVal)` |
| Sync | Get synchronized parameter reference | `sync_param(name, initVal)` |
| Commit | Commit parameter changes | `commit_param_watcher()` |

Sources: [src/WtUftCore/UftStraContext.cpp:694-787](), [src/Includes/IUftStraCtx.h:64-85]()

## Data Flow and Event Handling

The UFT Engine processes various types of market data and routes them to the appropriate strategy contexts. The diagram below illustrates the data flow within the UFT Engine system:

```mermaid
sequenceDiagram
    participant Market as Market Data Source
    participant Parser as ParserAdapter
    participant Engine as WtUftEngine
    participant Context as UftStraContext
    participant Strategy as UftStrategy
    participant Trader as TraderAdapter
    participant Exchange as Trading Exchange
    
    Market->>Parser: Market Data
    Parser->>Engine: handle_push_quote/order_detail/etc.
    Engine->>Context: on_tick/on_order_queue/etc.
    Context->>Strategy: on_tick/on_order_queue/etc.
    Strategy->>Context: stra_enter_long/stra_exit_short/etc.
    Context->>Trader: buy/sell/openLong/etc.
    Trader->>Exchange: Place Order
    Exchange-->>Trader: Order Confirmation
    Trader-->>Context: on_order/on_trade
    Context-->>Strategy: on_order/on_trade
```

Sources: [src/WtUftCore/WtUftEngine.cpp:214-287](), [src/WtUftCore/UftStraContext.cpp:64-110]()

## Position and Order Management

UFT contexts maintain detailed position information locally, tracking:
- Net position volume
- Opening cost
- Unrealized profit/loss
- Closed profit/loss
- Position details (direction, volume, open price, etc.)

Order management involves:
- Order placement (buy, sell, enter long/short, exit long/short)
- Order tracking
- Order cancellation
- Order status updates

Sources: [src/WtUftCore/UftStraContext.cpp:118-624](), [src/WtUftCore/UftDataDefs.h:16-108]()

## Performance Considerations

The UFT Engine is designed for ultra-low-latency trading with several performance optimizations:

1. **Shared Memory**: Efficient inter-process communication without serialization/deserialization costs
2. **Memory Mapping**: Direct memory access for data files
3. **CPU Core Binding**: Ability to bind processes to specific CPU cores for reduced context switching
4. **Minimal Copying**: Data structures designed to minimize copying and memory allocation

In latency testing, the UFT Engine has demonstrated nanosecond-level processing times for tick-to-trade operations.

Sources: [src/WtLatencyUFT/UftLatencyTool.cpp:66-143](), [src/Share/CpuHelper.hpp:7-41]()

## Implementing UFT Strategies

To implement a UFT strategy, you need to:

1. Create a class that inherits from `UftStrategy`
2. Implement required methods (getName, getFactName, on_init, etc.)
3. Implement event handlers (on_tick, on_order_queue, etc.)
4. Use context methods for order execution

Example strategy framework:

```
class MyUftStrategy : public UftStrategy
{
public:
    MyUftStrategy(const char* id) : UftStrategy(id) {}
    
    virtual const char* getName() override { return "MyUftStrategy"; }
    virtual const char* getFactName() override { return "MyUftStrategyFact"; }
    
    virtual void on_init(IUftStraCtx* ctx) override
    {
        // Subscribe to market data
        ctx->stra_sub_ticks("EXCHANGE.CODE");
    }
    
    virtual void on_tick(IUftStraCtx* ctx, const char* code, WTSTickData* newTick) override
    {
        // Process tick data and make trading decisions
        // Execute trades using ctx methods
    }
};
```

Sources: [src/WtLatencyUFT/UftLatencyTool.cpp:184-211](), [src/Includes/UftStrategyDefs.h]()

## Conclusion

The UFT Engine provides a high-performance framework for implementing ultra-low-latency trading strategies. By leveraging shared memory, efficient data structures, and minimal-overhead event handling, it enables strategies to respond to market events with nanosecond-level latency. The engine is particularly suited for high-frequency trading strategies that require immediate response to market data events.

---

# Page: Strategy Development

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/Includes/IUftStraCtx.h](src/Includes/IUftStraCtx.h)
- [src/Share/CpuHelper.hpp](src/Share/CpuHelper.hpp)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)
- [src/WtLatencyUFT/UftLatencyTool.cpp](src/WtLatencyUFT/UftLatencyTool.cpp)
- [src/WtLatencyUFT/UftLatencyTool.h](src/WtLatencyUFT/UftLatencyTool.h)
- [src/WtUftCore/ITrdNotifySink.h](src/WtUftCore/ITrdNotifySink.h)
- [src/WtUftCore/UftDataDefs.h](src/WtUftCore/UftDataDefs.h)
- [src/WtUftCore/UftStraContext.cpp](src/WtUftCore/UftStraContext.cpp)
- [src/WtUftCore/UftStraContext.h](src/WtUftCore/UftStraContext.h)
- [src/WtUftCore/WtUftCore.vcxproj](src/WtUftCore/WtUftCore.vcxproj)
- [src/WtUftCore/WtUftCore.vcxproj.filters](src/WtUftCore/WtUftCore.vcxproj.filters)
- [src/WtUftCore/WtUftEngine.cpp](src/WtUftCore/WtUftEngine.cpp)
- [src/WtUftCore/WtUftEngine.h](src/WtUftCore/WtUftEngine.h)

</details>



This page provides an overview of strategy development within the WonderTrader framework. It covers the types of strategies supported, the strategy context interfaces, and the development lifecycle. For information about specific trading engines, see [Trading Engines](#2), and for backtesting strategies, see [Backtesting](#6).

## Strategy Types Overview

WonderTrader supports four distinct types of trading strategies, each designed for different trading styles and timeframes:

```mermaid
graph TD
    subgraph "Strategy Types"
        CTA["CTA Strategies<br>(Commodity Trading Advisor)"]
        HFT["HFT Strategies<br>(High-Frequency Trading)"]
        SEL["SEL Strategies<br>(Selection)"]
        UFT["UFT Strategies<br>(Ultra-Fast Trading)"]
    end
    
    subgraph "Key Characteristics"
        CTA_C["- Standard timeframe<br>- Bar-based signals<br>- Position management"]
        HFT_C["- Low latency<br>- Order book based<br>- Execution optimization"]
        SEL_C["- Multi-instrument<br>- Portfolio allocation<br>- Selection models"]
        UFT_C["- Ultra-low latency<br>- Tick-by-tick execution<br>- Minimal overhead"]
    end
    
    CTA --> CTA_C
    HFT --> HFT_C
    SEL --> SEL_C
    UFT --> UFT_C
    
    subgraph "Implementation Classes"
        ICtaStraCtx["ICtaStraCtx<br>CTA Context Interface"]
        IHftStraCtx["IHftStraCtx<br>HFT Context Interface"]
        ISelStraCtx["ISelStraCtx<br>SEL Context Interface"]
        IUftStraCtx["IUftStraCtx<br>UFT Context Interface"]
    end
    
    CTA --> ICtaStraCtx
    HFT --> IHftStraCtx
    SEL --> ISelStraCtx
    UFT --> IUftStraCtx
```

Sources:
- [src/Includes/ICtaStraCtx.h]()
- [src/Includes/IHftStraCtx.h]()
- [src/Includes/ISelStraCtx.h]()
- [src/Includes/IUftStraCtx.h]()

## Strategy Context Framework

Each strategy type in WonderTrader has its own context interface that provides the necessary methods for strategy implementation. The context serves as the bridge between the strategy logic and the trading engine.

```mermaid
classDiagram
    class ICtaStraCtx {
        +on_init()
        +on_session_begin()
        +on_session_end()
        +on_tick()
        +on_bar()
        +on_calculate()
        +stra_enter_long()
        +stra_exit_long()
        +stra_enter_short()
        +stra_exit_short()
        +stra_set_position()
        +stra_get_position()
        +stra_get_price()
        +stra_get_bars()
        +stra_get_ticks()
    }
    
    class IHftStraCtx {
        +on_init()
        +on_session_begin()
        +on_session_end()
        +on_tick()
        +on_bar()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +on_channel_ready()
        +on_order()
        +on_trade()
        +on_entrust()
        +stra_buy()
        +stra_sell()
        +stra_cancel()
    }
    
    class ISelStraCtx {
        +on_init()
        +on_session_begin()
        +on_session_end()
        +on_tick()
        +on_bar()
        +on_calculate()
        +stra_enter_long()
        +stra_exit_long()
        +stra_enter_short()
        +stra_exit_short()
        +stra_set_position()
        +stra_get_position()
    }
    
    class IUftStraCtx {
        +on_init()
        +on_session_begin()
        +on_session_end()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +on_channel_ready()
        +on_channel_lost()
        +on_order()
        +on_trade()
        +on_entrust()
        +stra_buy()
        +stra_sell()
        +stra_cancel()
    }
    
    ICtaStraCtx <|-- CtaStraBaseCtx
    IHftStraCtx <|-- HftStraBaseCtx
    ISelStraCtx <|-- SelStraBaseCtx
    IUftStraCtx <|-- UftStraContext
    
    CtaStraBaseCtx <|-- CtaMocker
    HftStraBaseCtx <|-- HftMocker
    SelStraBaseCtx <|-- SelMocker
    UftStraContext <|-- UftMocker
```

Sources:
- [src/WtCore/CtaStraBaseCtx.h]()
- [src/WtCore/HftStraBaseCtx.h]()
- [src/WtCore/SelStraBaseCtx.h]()
- [src/WtUftCore/UftStraContext.h]()
- [src/WtBtCore/CtaMocker.h]()
- [src/WtBtCore/HftMocker.h]()
- [src/WtBtCore/SelMocker.h]()
- [src/WtBtCore/UftMocker.h]()

## Strategy Lifecycle

The lifecycle of a strategy in WonderTrader follows a consistent pattern across all strategy types:

```mermaid
sequenceDiagram
    participant Strategy as Trading Strategy
    participant Context as Strategy Context
    participant Engine as Trading Engine
    
    Note over Strategy,Engine: Initialization Phase
    Engine->>Context: Create context
    Context->>Strategy: Create strategy
    Engine->>Context: handle_init()
    Context->>Strategy: on_init()
    
    Note over Strategy,Engine: Trading Session Start
    Engine->>Context: handle_session_begin(tdate)
    Context->>Strategy: on_session_begin(tdate)
    
    Note over Strategy,Engine: Market Data Processing
    loop For each market update
        Engine->>Context: handle_tick()/handle_bar()
        Context->>Strategy: on_tick()/on_bar()
        Strategy->>Context: Strategy signals (entry/exit)
        Context->>Engine: Order execution
        Engine-->>Context: Order feedback
        Context-->>Strategy: Order/position updates
    end
    
    Note over Strategy,Engine: Trading Session End
    Engine->>Context: handle_session_end(tdate)
    Context->>Strategy: on_session_end(tdate)
    
    Note over Strategy,Engine: Backtesting End (only in backtest mode)
    Engine->>Context: handle_replay_done()
    Context->>Strategy: on_bactest_end()
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:624-647]()
- [src/WtCore/CtaStraBaseCtx.cpp:648-671]()
- [src/WtCore/HftStraBaseCtx.cpp:131-180]()

## CTA Strategy Development

CTA (Commodity Trading Advisor) strategies are the standard trading strategies in WonderTrader, suitable for most traditional trading approaches including trend following, mean reversion, etc.

### CTA Strategy Context

The CTA strategy context (`ICtaStraCtx`) provides the following key functionalities:

1. **Market Data Access**:
   - `stra_get_bars()` - Get historical bar data
   - `stra_get_ticks()` - Get tick data
   - `stra_get_price()` - Get current price of an instrument

2. **Position Management**:
   - `stra_enter_long()` - Enter long position
   - `stra_exit_long()` - Exit long position
   - `stra_enter_short()` - Enter short position
   - `stra_exit_short()` - Exit short position
   - `stra_set_position()` - Set target position directly
   - `stra_get_position()` - Get current position

3. **Event Handlers**:
   - `on_init()` - Called upon strategy initialization
   - `on_session_begin()` - Called at trading session start
   - `on_session_end()` - Called at trading session end
   - `on_tick()` - Called on new tick data
   - `on_bar()` - Called on new bar data
   - `on_calculate()` - Called when calculation is triggered

Sources:
- [src/WtCore/CtaStraBaseCtx.cpp:649-664]()
- [src/WtCore/CtaStraBaseCtx.cpp:797-937]()
- [src/Includes/ICtaStraCtx.h:132-158]()

### CTA Strategy Implementation

CTA strategies are implemented by handling the appropriate callbacks and using the context methods to analyze market data and generate trading signals.

```
// Example CTA strategy structure (pseudo-code)
class MyCtaStrategy : public CtaStrategy
{
public:
    virtual void on_init(ICtaStraCtx* ctx) override
    {
        // Initialize strategy variables
        // Subscribe to required instruments
    }
    
    virtual void on_bar(ICtaStraCtx* ctx, const char* stdCode, const char* period, WTSBarStruct* newBar) override
    {
        // Implement trading logic based on bar data
        // Generate entry/exit signals
    }
    
    virtual void on_tick(ICtaStraCtx* ctx, const char* stdCode, WTSTickData* newTick) override
    {
        // Process tick data (optional)
    }
    
    virtual void on_session_begin(ICtaStraCtx* ctx, uint32_t uTDate) override
    {
        // Session initialization
    }
    
    virtual void on_session_end(ICtaStraCtx* ctx, uint32_t uTDate) override
    {
        // End of session cleanup/reporting
    }
};
```

### CTA Conditional Orders

CTA strategies support conditional orders, which are executed when specific price conditions are met:

```mermaid
graph TD
    subgraph "Condition Types"
        WCT_Equal["Equal (=)"]
        WCT_Larger["Larger (>)"]
        WCT_Smaller["Smaller (<)"]
        WCT_LargerOrEqual["Larger or Equal (>=)"]
        WCT_SmallerOrEqual["Smaller or Equal (<=)"]
    end
    
    subgraph "Action Types"
        OL["Open Long (OL)"]
        CL["Close Long (CL)"]
        OS["Open Short (OS)"]
        CS["Close Short (CS)"]
        SP["Set Position (SP)"]
    end
    
    Condition["Condition Creation<br>stra_conditional_entrust()"] --> WCT_Equal
    Condition --> WCT_Larger
    Condition --> WCT_Smaller
    Condition --> WCT_LargerOrEqual
    Condition --> WCT_SmallerOrEqual
    
    Condition --> OL
    Condition --> CL
    Condition --> OS
    Condition --> CS
    Condition --> SP
    
    Process["Condition Processing<br>proc_tick()"] --> Match["Condition Matching<br>Compare price with target"]
    Match --> Execute["Execute Action<br>Update positions"]
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:719-892]()
- [src/WtCore/CtaStraBaseCtx.cpp:827-927]()

## HFT Strategy Development

HFT (High-Frequency Trading) strategies focus on low-latency trading with direct market access and are designed for trading based on order book dynamics.

### HFT Strategy Context

The HFT strategy context (`IHftStraCtx`) provides the following key functionalities:

1. **Market Data Access**:
   - `stra_get_ticks()` - Get tick data
   - `stra_get_order_queue()` - Get order queue data
   - `stra_get_order_detail()` - Get order detail data
   - `stra_get_transaction()` - Get transaction data

2. **Order Management**:
   - `stra_buy()` - Place buy order
   - `stra_sell()` - Place sell order
   - `stra_cancel()` - Cancel order
   - `stra_cancel_all()` - Cancel all orders

3. **Event Handlers**:
   - `on_init()` - Called upon strategy initialization
   - `on_session_begin()` - Called at trading session start
   - `on_session_end()` - Called at trading session end
   - `on_tick()` - Called on new tick data
   - `on_order_queue()` - Called on order queue update
   - `on_order_detail()` - Called on order detail update
   - `on_transaction()` - Called on transaction update
   - `on_order()` - Called on order status update
   - `on_trade()` - Called on trade execution
   - `on_entrust()` - Called on order placement confirmation

Sources:
- [src/WtCore/HftStraBaseCtx.cpp:50-182]()
- [src/WtCore/HftStraBaseCtx.cpp:183-318]()

### HFT Strategy Implementation

HFT strategies require more detailed market data processing and faster reaction to market events:

```
// Example HFT strategy structure (pseudo-code)
class MyHftStrategy : public HftStrategy
{
public:
    virtual void on_init(IHftStraCtx* ctx) override
    {
        // Initialize strategy variables
        // Subscribe to required instruments and data types
    }
    
    virtual void on_tick(IHftStraCtx* ctx, const char* stdCode, WTSTickData* newTick) override
    {
        // Process tick data
        // Generate signals based on price/volume dynamics
    }
    
    virtual void on_order_queue(IHftStraCtx* ctx, const char* stdCode, WTSOrdQueData* newOrdQue) override
    {
        // Process order queue information
        // Analyze market depth
    }
    
    virtual void on_order(IHftStraCtx* ctx, uint32_t localid, const char* stdCode, bool isBuy, double totalQty, double leftQty, double price, bool isCanceled) override
    {
        // Handle order status updates
    }
    
    virtual void on_trade(IHftStraCtx* ctx, uint32_t localid, const char* stdCode, bool isBuy, double vol, double price) override
    {
        // Handle trade executions
    }
};
```

## SEL Strategy Development

SEL (Selection) strategies are designed for portfolio management and selection across multiple instruments.

### SEL Strategy Context

The SEL strategy context (`ISelStraCtx`) provides the following key functionalities:

1. **Market Data Access**:
   - `stra_get_bars()` - Get historical bar data
   - `stra_get_ticks()` - Get tick data

2. **Position Management**:
   - `stra_enter_long()` - Enter long position
   - `stra_exit_long()` - Exit long position
   - `stra_enter_short()` - Enter short position
   - `stra_exit_short()` - Exit short position
   - `stra_set_position()` - Set target position directly
   - `stra_get_position()` - Get current position

3. **Event Handlers**:
   - `on_init()` - Called upon strategy initialization
   - `on_session_begin()` - Called at trading session start
   - `on_session_end()` - Called at trading session end
   - `on_schedule()` - Called on scheduled intervals
   - `on_tick()` - Called on new tick data
   - `on_bar()` - Called on new bar data

Sources:
- [src/WtCore/SelStraBaseCtx.cpp:55-228]()
- [src/WtBtCore/SelMocker.cpp:37-215]()

### SEL Strategy Implementation

SEL strategies focus on portfolio selection and asset allocation:

```
// Example SEL strategy structure (pseudo-code)
class MySelStrategy : public SelStrategy
{
public:
    virtual void on_init(ISelStraCtx* ctx) override
    {
        // Initialize strategy variables
        // Define universe of instruments
    }
    
    virtual void on_schedule(ISelStraCtx* ctx, uint32_t uDate, uint32_t uTime) override
    {
        // Perform selection logic
        // Allocate portfolio weights
        // Execute position changes
    }
    
    virtual void on_bar(ISelStraCtx* ctx, const char* stdCode, const char* period, WTSBarStruct* newBar) override
    {
        // Process bar data for selection metrics
    }
};
```

## UFT Strategy Development

UFT (Ultra-Fast Trading) strategies are designed for ultra-low-latency trading with minimal overhead.

### UFT Strategy Context

The UFT strategy context (`IUftStraCtx`) provides the following key functionalities:

1. **Market Data Access**:
   - Similar to HFT strategies but optimized for lower latency

2. **Order Management**:
   - Direct order execution functions optimized for speed
   - Minimal validation to reduce latency

3. **Event Handlers**:
   - Similar to HFT strategies but with specialized optimizations

Sources:
- [src/WtUftCore/UftStraContext.cpp:38-92]()
- [src/WtUftCore/UftStraContext.h:26-92]()

### UFT Strategy Implementation

UFT strategies require specialized low-latency implementations:

```
// Example UFT strategy structure (pseudo-code)
class MyUftStrategy : public UftStrategy
{
public:
    virtual void on_init(IUftStraCtx* ctx) override
    {
        // Minimal initialization
        // Register critical data subscriptions only
    }
    
    virtual void on_tick(IUftStraCtx* ctx, const char* stdCode, WTSTickData* newTick) override
    {
        // Ultra-fast tick processing
        // Immediate signal generation and execution
    }
    
    virtual void on_order(IUftStraCtx* ctx, uint32_t localid, const char* stdCode, bool isLong, uint32_t offset, double totalQty, double leftQty, double price, bool isCanceled) override
    {
        // Minimal order processing logic
    }
};
```

## Advanced Strategy Features

WonderTrader provides several advanced features for strategy development:

### 1. Strategy Parameters

Strategies can use parameters that can be configured externally:

```mermaid
graph TD
    Strategy["Strategy Implementation"] --> Params["Parameter Definition<br>watch_param(), sync_param()"]
    Params --> Config["Configuration<br>JSON/YAML Files"]
    
    Config --> Runtime["Runtime<br>Parameter Updates"]
    Runtime --> Notifier["Parameter Update Notification<br>on_params_updated()"]
    Notifier --> Strategy
```

Sources:
- [src/WtUftCore/UftStraContext.h:78-97]()

### 2. Strategy Persistence

Strategies can save and restore their state:

```mermaid
graph TD
    Strategy["Strategy Implementation"] --> UserData["User Data<br>save_userdata(), load_userdata()"]
    UserData --> StateFiles["State Files<br>JSON Format"]
    
    Strategy --> PositionData["Position Data<br>save_data(), load_data()"]
    PositionData --> PosFiles["Position Files<br>JSON Format"]
    
    StateFiles --> Restore["State Restoration<br>on_init()"]
    PosFiles --> Restore
    Restore --> Strategy
```

Sources:
- [src/WtCore/CtaStraBaseCtx.cpp:221-277]()
- [src/WtCore/CtaStraBaseCtx.cpp:279-495]()

### 3. Strategy Logging and Visualization

WonderTrader supports logging and visualization of strategy data:

```mermaid
graph TD
    Strategy["Strategy Implementation"] --> Logging["Logging Functions<br>log_info(), log_debug(), log_error()"]
    Strategy --> TradeLog["Trade Logging<br>log_trade(), log_close()"]
    Strategy --> SignalLog["Signal Logging<br>log_signal()"]
    
    Strategy --> Charts["Chart Creation<br>set_chart_kline()"]
    Strategy --> Indicators["Indicator Registration<br>register_index(), register_index_line()"]
    Strategy --> IndValues["Indicator Value Updates<br>set_index_value()"]
    
    Logging --> LogFiles["Log Files"]
    TradeLog --> CSVFiles["CSV Output Files"]
    SignalLog --> CSVFiles
    
    Charts --> ChartFiles["Chart Definition Files<br>JSON Format"]
    Indicators --> ChartFiles
    IndValues --> IndCSV["Indicator CSV Files"]
```

Sources:
- [src/WtCore/CtaStraBaseCtx.cpp:187-205]()
- [src/WtBtCore/CtaMocker.cpp:394-397]()

## Integration with Trading Engines

Strategies are integrated with the appropriate trading engines based on their type:

```mermaid
graph TD
    subgraph "Strategy Implementations"
        CtaStrategy["CTA Strategy"]
        HftStrategy["HFT Strategy"]
        SelStrategy["SEL Strategy"]
        UftStrategy["UFT Strategy"]
    end
    
    subgraph "Strategy Contexts"
        CtaCtx["CTA Strategy Context"]
        HftCtx["HFT Strategy Context"]
        SelCtx["SEL Strategy Context"]
        UftCtx["UFT Strategy Context"]
    end
    
    subgraph "Trading Engines"
        CtaEngine["WtCtaEngine"]
        HftEngine["WtHftEngine"]
        SelEngine["WtSelEngine"]
        UftEngine["WtUftEngine"]
    end
    
    CtaStrategy --> CtaCtx
    HftStrategy --> HftCtx
    SelStrategy --> SelCtx
    UftStrategy --> UftCtx
    
    CtaCtx --> CtaEngine
    HftCtx --> HftEngine
    SelCtx --> SelEngine
    UftCtx --> UftEngine
    
    subgraph "Backtesting"
        CtaMocker["CTA Mocker"]
        HftMocker["HFT Mocker"]
        SelMocker["SEL Mocker"]
        UftMocker["UFT Mocker"]
    end
    
    CtaStrategy --> CtaMocker
    HftStrategy --> HftMocker
    SelStrategy --> SelMocker
    UftStrategy --> UftMocker
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:413-449]()
- [src/WtBtCore/HftMocker.cpp:213-250]()
- [src/WtUftCore/WtUftEngine.cpp:30-40]()

## Strategy Development Best Practices

Here are some best practices for developing strategies in WonderTrader:

1. **Initialization**: Keep initialization logic in `on_init()` minimal, focusing on essential setup and configuration.

2. **Event Handling**: Implement appropriate event handlers based on strategy requirements and data sensitivity.

3. **Position Management**: Use the appropriate position management methods for your strategy type:
   - CTA & SEL: Use `stra_set_position()` for target position-based approach
   - HFT & UFT: Use `stra_buy()` and `stra_sell()` for direct order control

4. **Error Handling**: Implement robust error handling and validation to prevent unexpected behavior during trading.

5. **Parameter Optimization**: Use the parameter management system for easy strategy optimization and tuning.

6. **State Persistence**: Implement proper state saving and loading for strategy continuity across sessions.

7. **Backtesting**: Ensure strategies are designed to work in both live trading and backtesting environments.

8. **Logging**: Use the logging system effectively to track strategy behavior and diagnose issues.

---

# Page: Strategy Context

# Strategy Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/Includes/IUftStraCtx.h](src/Includes/IUftStraCtx.h)
- [src/Share/CpuHelper.hpp](src/Share/CpuHelper.hpp)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)
- [src/WtLatencyUFT/UftLatencyTool.cpp](src/WtLatencyUFT/UftLatencyTool.cpp)
- [src/WtLatencyUFT/UftLatencyTool.h](src/WtLatencyUFT/UftLatencyTool.h)
- [src/WtUftCore/ITrdNotifySink.h](src/WtUftCore/ITrdNotifySink.h)
- [src/WtUftCore/UftDataDefs.h](src/WtUftCore/UftDataDefs.h)
- [src/WtUftCore/UftStraContext.cpp](src/WtUftCore/UftStraContext.cpp)
- [src/WtUftCore/UftStraContext.h](src/WtUftCore/UftStraContext.h)
- [src/WtUftCore/WtUftCore.vcxproj](src/WtUftCore/WtUftCore.vcxproj)
- [src/WtUftCore/WtUftCore.vcxproj.filters](src/WtUftCore/WtUftCore.vcxproj.filters)
- [src/WtUftCore/WtUftEngine.cpp](src/WtUftCore/WtUftEngine.cpp)
- [src/WtUftCore/WtUftEngine.h](src/WtUftCore/WtUftEngine.h)

</details>



The Strategy Context is a core component in the WonderTrader framework that serves as the interface between trading strategies and the trading engine. It provides strategy implementations with access to market data, order execution, position management, and other essential trading functionalities. This page explains the various types of strategy contexts, their roles, and how they interact with other components of the system.

## Purpose and Scope

Strategy Context classes provide the runtime environment in which strategies execute. They:
- Expose market data through callbacks
- Manage trading operations (orders, positions)
- Track performance metrics
- Handle persistence of strategy state
- Provide utility functions for strategies

For information about actual strategy implementation, see [Strategy Development](#3).

## Strategy Context Types

WonderTrader supports four distinct types of trading strategies, each with its own context implementation:

| Strategy Type | Interface | Base Implementation | Backtesting Implementation | Description |
|--------------|-----------|---------------------|----------------------------|-------------|
| CTA | `ICtaStraCtx` | `CtaStraBaseCtx` | `CtaMocker` | For traditional Commodity Trading Advisor strategies, typically operating on minute/hour/day bars |
| HFT | `IHftStraCtx` | `HftStraBaseCtx` | `HftMocker` | For High-Frequency Trading strategies that react to individual ticks, order book changes, and transactions |
| SEL | `ISelStraCtx` | `SelStraBaseCtx` | `SelMocker` | For Selection-based strategies that manage multi-instrument portfolios |
| UFT | `IUftStraCtx` | `UftStraContext` | `UftMocker` | For Ultra-Fast Trading strategies with minimal latency requirements |

Sources:
- [src/Includes/ICtaStraCtx.h]()
- [src/Includes/IUftStraCtx.h]()
- [src/WtCore/CtaStraBaseCtx.h]()
- [src/WtCore/HftStraBaseCtx.h]()
- [src/WtCore/SelStraBaseCtx.h]()
- [src/WtUftCore/UftStraContext.h]()
- [src/WtBtCore/CtaMocker.h]()
- [src/WtBtCore/HftMocker.h]()
- [src/WtBtCore/SelMocker.h]()
- [src/WtBtCore/UftMocker.h]()

## Context Hierarchy

```mermaid
classDiagram
    class ICtaStraCtx {
        +name(): const char*
        +id(): uint32_t
        +on_init()
        +on_session_begin(uint32_t curTDate)
        +on_session_end(uint32_t curTDate)
        +on_tick(const char* stdCode, WTSTickData* newTick, bool bEmitStrategy)
        +on_bar(const char* stdCode, const char* period, uint32_t times, WTSBarStruct* newBar)
        +on_schedule(uint32_t curDate, uint32_t curTime): bool
        +stra_enter_long(const char* stdCode, double qty, const char* userTag, double limitprice, double stopprice)
        +stra_exit_long(const char* stdCode, double qty, const char* userTag, double limitprice, double stopprice)
        +stra_get_position(const char* stdCode, bool bOnlyValid, const char* userTag): double
        +stra_set_position(const char* stdCode, double qty, const char* userTag, double limitprice, double stopprice)
        +stra_get_price(const char* stdCode): double
        +stra_get_bars(const char* stdCode, const char* period, uint32_t count, bool isMain): WTSKlineSlice*
    }
    
    class IHftStraCtx {
        +name(): const char*
        +id(): uint32_t
        +on_init()
        +on_tick(const char* stdCode, WTSTickData* newTick)
        +on_order_queue(const char* stdCode, WTSOrdQueData* newOrdQue)
        +on_order_detail(const char* stdCode, WTSOrdDtlData* newOrdDtl)
        +on_transaction(const char* stdCode, WTSTransData* newTrans)
        +on_bar(const char* stdCode, const char* period, uint32_t times, WTSBarStruct* newBar)
        +on_channel_ready()
        +on_channel_lost()
        +on_entrust(uint32_t localid, bool bSuccess, const char* message, const char* userTag)
        +stra_buy(const char* stdCode, double price, double qty, const char* userTag, int flag, bool bForceClose): OrderIDs
        +stra_sell(const char* stdCode, double price, double qty, const char* userTag, int flag, bool bForceClose): OrderIDs
    }
    
    class ISelStraCtx {
        +name(): const char*
        +id(): uint32_t
        +on_init()
        +on_session_begin(uint32_t curTDate)
        +on_session_end(uint32_t curTDate)
        +on_tick(const char* stdCode, WTSTickData* newTick, bool bEmitStrategy)
        +on_bar(const char* stdCode, const char* period, uint32_t times, WTSBarStruct* newBar)
        +on_schedule(uint32_t curDate, uint32_t curTime): bool
        +stra_get_position(const char* stdCode, bool bOnlyValid, const char* userTag): double
        +stra_set_position(const char* stdCode, double qty, const char* userTag, double limitprice, double stopprice)
    }
    
    class IUftStraCtx {
        +name(): const char*
        +id(): uint32_t
        +on_init()
        +on_tick(const char* stdCode, WTSTickData* newTick)
        +on_order_queue(const char* stdCode, WTSOrdQueData* newOrdQue)
        +on_order_detail(const char* stdCode, WTSOrdDtlData* newOrdDtl)
        +on_transaction(const char* stdCode, WTSTransData* newTrans)
        +on_bar(const char* stdCode, const char* period, uint32_t times, WTSBarStruct* newBar)
        +on_channel_ready(uint32_t tradingday)
        +on_channel_lost()
        +on_entrust(uint32_t localid, const char* stdCode, bool bSuccess, const char* message)
        +stra_buy(const char* stdCode, double price, double qty, int flag): OrderIDs
        +stra_sell(const char* stdCode, double price, double qty, int flag): OrderIDs
    }
    
    class CtaStraBaseCtx {
        -_context_id: uint32_t
        -_engine: WtCtaEngine*
        -_strategy: CtaStrategy*
        -_positions: Map<String, PosInfo>
        -_signals: Map<String, SigInfo>
        -_conditions: Map<String, CondList>
        -init_outputs()
        -save_data()
        -load_data()
        -update_dyn_profit()
        -do_set_position()
        -append_signal()
    }
    
    class HftStraBaseCtx {
        -_context_id: uint32_t
        -_engine: WtHftEngine*
        -_strategy: HftStrategy*
        -_trader: TraderAdapter*
        -_positions: Map<String, PosInfo>
        -_orders: Map<uint32_t, OrderInfo>
        -_init_outputs()
        -save_userdata()
        -load_userdata()
    }
    
    class SelStraBaseCtx {
        -_context_id: uint32_t
        -_engine: WtSelEngine*
        -_strategy: SelStrategy*
        -_positions: Map<String, PosInfo>
        -_signals: Map<String, SigInfo>
        -init_outputs()
        -save_data()
        -load_data()
        -update_dyn_profit()
        -do_set_position()
        -append_signal()
    }
    
    class UftStraContext {
        -_context_id: uint32_t
        -_engine: WtUftEngine*
        -_strategy: UftStrategy*
        -_trader: TraderAdapter*
        -_positions: Map<String, PosInfo>
        -_pos_blk: SharedBlock
        -_trd_blk: SharedBlock
        -_rnd_blk: SharedBlock
    }
    
    ICtaStraCtx <|.. CtaStraBaseCtx
    IHftStraCtx <|.. HftStraBaseCtx
    ISelStraCtx <|.. SelStraBaseCtx
    IUftStraCtx <|.. UftStraContext
```

Sources:
- [src/Includes/ICtaStraCtx.h]()
- [src/Includes/IHftStraCtx.h]()
- [src/Includes/ISelStraCtx.h]()
- [src/Includes/IUftStraCtx.h]()
- [src/WtCore/CtaStraBaseCtx.cpp]()
- [src/WtCore/HftStraBaseCtx.cpp]()
- [src/WtCore/SelStraBaseCtx.cpp]()
- [src/WtUftCore/UftStraContext.cpp]()

## Strategy Context Lifecycle

```mermaid
sequenceDiagram
    participant Engine as Trading Engine
    participant Context as Strategy Context
    participant Strategy as User Strategy
    
    Engine->>Context: handle_init()
    Context->>Context: init_outputs()
    Context->>Context: load_data()
    Context->>Context: load_userdata()
    Context->>Strategy: on_init()
    
    Loop Trading Day
        Engine->>Context: handle_session_begin(date)
        Context->>Strategy: on_session_begin(date)
        
        Loop Trading Hours
            alt CTA/SEL Strategy
                Engine->>Context: handle_schedule(date, time)
                Context->>Context: save_data()
                Context->>Strategy: on_calculate(date, time)
            else HFT/UFT Strategy
                Engine->>Context: handle_tick(code, tick)
                Context->>Strategy: on_tick(code, tick)
                Engine->>Context: handle_order_queue(code, data)
                Context->>Strategy: on_order_queue(code, data)
                Engine->>Context: handle_transaction(code, data)
                Context->>Strategy: on_transaction(code, data)
            end
        end
        
        Engine->>Context: handle_session_end(date)
        Context->>Context: save_data()
        Context->>Strategy: on_session_end(date)
    end
    
    alt Backtesting
        Engine->>Context: handle_replay_done()
        Context->>Context: dump_outputs()
        Context->>Context: dump_stradata()
        Context->>Strategy: on_bactest_end()
    end
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:624-691]()
- [src/WtCore/CtaStraBaseCtx.cpp:648-1044]()
- [src/WtBtCore/HftMocker.cpp:278-302]()
- [src/WtCore/HftStraBaseCtx.cpp:131-181]()

## Market Data Flow

```mermaid
flowchart TD
    subgraph "Data Sources"
        TickData["Tick Data"]
        OrdQueData["Order Queue Data"]
        OrdDtlData["Order Detail Data"]
        TransData["Transaction Data"]
        BarData["Bar Data"]
    end
    
    subgraph "Engine Layer"
        CtaEngine["CTA Engine"]
        HftEngine["HFT Engine"]
        SelEngine["SEL Engine"]
        UftEngine["UFT Engine"]
    end
    
    subgraph "Context Layer"
        CtaContext["CTA Context\non_tick()\non_bar()"]
        HftContext["HFT Context\non_tick()\non_order_queue()\non_order_detail()\non_transaction()"]
        SelContext["SEL Context\non_tick()\non_bar()"]
        UftContext["UFT Context\non_tick()\non_order_queue()\non_order_detail()\non_transaction()"]
    end
    
    subgraph "Strategy Layer"
        CtaStrategy["CTA Strategy"]
        HftStrategy["HFT Strategy"]
        SelStrategy["SEL Strategy"]
        UftStrategy["UFT Strategy"]
    end
    
    TickData --> CtaEngine
    TickData --> HftEngine
    TickData --> SelEngine
    TickData --> UftEngine
    
    OrdQueData --> HftEngine
    OrdQueData --> UftEngine
    
    OrdDtlData --> HftEngine
    OrdDtlData --> UftEngine
    
    TransData --> HftEngine
    TransData --> UftEngine
    
    BarData --> CtaEngine
    BarData --> SelEngine
    
    CtaEngine --> CtaContext
    HftEngine --> HftContext
    SelEngine --> SelContext
    UftEngine --> UftContext
    
    CtaContext --> CtaStrategy
    HftContext --> HftStrategy
    SelContext --> SelStrategy
    UftContext --> UftStrategy
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:894-938]()
- [src/WtCore/CtaStraBaseCtx.cpp:797-937]()
- [src/WtBtCore/HftMocker.cpp:253-470]()
- [src/WtCore/HftStraBaseCtx.cpp:138-181]()
- [src/WtUftCore/UftStraContext.cpp:60-110]()

## Order and Position Management

The Strategy Context maintains internal state about positions and handles order execution through its interface with the trading engine or backtesting system.

```mermaid
classDiagram
    class PosInfo {
        +_volume: double
        +_frozen: double
        +_closeprofit: double
        +_dynprofit: double
        +_last_entertime: uint64_t
        +_last_exittime: uint64_t
        +_details: vector~DetailInfo~
    }
    
    class DetailInfo {
        +_long: bool
        +_price: double
        +_volume: double
        +_opentime: uint64_t
        +_opentdate: uint32_t
        +_profit: double
        +_max_profit: double
        +_max_loss: double
        +_max_price: double
        +_min_price: double
        +_opentag: char[32]
    }
    
    class SigInfo {
        +_volume: double
        +_sigprice: double
        +_desprice: double
        +_usertag: string
        +_gentime: uint64_t
        +_sigtype: uint32_t
    }
    
    class CondEntrust {
        +_field: WTSCompareField
        +_alg: WTSCompareType
        +_target: double
        +_qty: double
        +_action: char
        +_code: char[32]
        +_usertag: char[32]
    }
    
    class OrderInfo {
        +_localid: uint32_t
        +_code: char[32]
        +_isBuy: bool
        +_price: double
        +_total: double
        +_left: double
        +_usertag: char[32]
    }
    
    PosInfo --> DetailInfo: contains
    StrategyContext --> PosInfo: manages
    StrategyContext --> SigInfo: generates
    StrategyContext --> CondEntrust: creates
    StrategyContext --> OrderInfo: tracks
```

### Position Update Flow

```mermaid
sequenceDiagram
    participant Strategy as User Strategy
    participant Context as Strategy Context
    participant Engine as Trading Engine
    participant Adapter as Trader Adapter
    
    alt Direct Position Setting (CTA/SEL)
        Strategy->>Context: stra_set_position(code, qty, tag)
        Context->>Context: do_set_position(code, qty, tag)
        Context->>Context: create signal
        Context->>Engine: handle_pos_change(signal)
        Engine->>Adapter: set_position(code, qty)
    else Order-based Trade (HFT/UFT)
        Strategy->>Context: stra_buy/stra_sell(code, price, qty, tag)
        Context->>Adapter: buy/sell(code, price, qty)
        Adapter-->>Context: localid(s)
        Adapter->>Context: on_order(localid, code, isBuy, qty, left, price)
        Adapter->>Context: on_trade(localid, code, isBuy, vol, price)
        Context->>Context: update position
    end
```

Sources:
- [src/WtCore/CtaStraBaseCtx.h:270-314]()
- [src/WtCore/CtaStraBaseCtx.cpp:1532-1578]()
- [src/WtCore/HftStraBaseCtx.cpp:206-317]()
- [src/WtUftCore/UftStraContext.cpp:118-377]()

## Data Access and Position Tracking

Each Strategy Context implementation provides methods for accessing market data and tracking positions:

### Market Data Access Methods

| Method | Description |
|--------|-------------|
| `stra_get_bars` | Retrieves historical bar data for a given instrument and period |
| `stra_get_ticks` | Retrieves historical tick data |
| `stra_get_last_tick` | Gets the most recent tick data for an instrument |
| `stra_get_order_queue` | Gets order queue data (HFT/UFT only) |
| `stra_get_order_detail` | Gets order detail data (HFT/UFT only) |
| `stra_get_transaction` | Gets transaction data (HFT/UFT only) |

### Position Management Methods

| Method | Description |
|--------|-------------|
| `stra_get_position` | Gets current position for an instrument |
| `stra_set_position` | Sets target position (CTA/SEL only) |
| `stra_enter_long` | Opens a long position |
| `stra_exit_long` | Closes a long position |
| `stra_enter_short` | Opens a short position |
| `stra_exit_short` | Closes a short position |
| `stra_get_position_profit` | Gets unrealized profit for current position |
| `stra_get_position_avgpx` | Gets average price of current position |

Sources:
- [src/WtCore/CtaStraBaseCtx.cpp:1487-1530]()
- [src/WtCore/HftStraBaseCtx.cpp:319-501]()
- [src/WtUftCore/UftStraContext.cpp:420-494]()

## State Management and Persistence

Strategy Contexts maintain and persist various types of state data:

```mermaid
flowchart TD
    subgraph "Internal State"
        Positions["Position Data\n- _pos_map"]
        Orders["Order Information\n- _orders"]
        Signals["Signal Information\n- _sig_map"]
        Conditions["Conditional Orders\n- _conditions"]
        UserData["User-defined Data\n- _user_datas"]
        PnL["P&L Information\n- _fund_info"]
    end
    
    subgraph "Persistence Methods"
        SaveData["save_data()\nSaves positions, signals, conditions"]
        LoadData["load_data()\nLoads previously saved state"]
        SaveUserData["save_userdata()\nSaves custom user data"]
        LoadUserData["load_userdata()\nLoads custom user data"]
        LogTrade["log_trade()\nLogs executed trades"]
        LogSignal["log_signal()\nLogs generated signals"]
    end
    
    subgraph "Storage Files"
        StrategyJson["{name}.json\nMain strategy state"]
        UserDataJson["ud_{name}.json\nUser-defined data"]
        TradesCSV["trades.csv\nTrade execution log"]
        SignalsCSV["signals.csv\nSignal generation log"]
        ClosesCSV["closes.csv\nPosition closing details"]
        FundsCSV["funds.csv\nDaily P&L tracking"]
    end
    
    Positions --> SaveData
    Orders --> SaveData
    Signals --> SaveData
    Conditions --> SaveData
    UserData --> SaveUserData
    PnL --> SaveData
    
    SaveData --> StrategyJson
    SaveUserData --> UserDataJson
    LogTrade --> TradesCSV
    LogSignal --> SignalsCSV
    LogTrade --> ClosesCSV
    SaveData --> FundsCSV
    
    StrategyJson --> LoadData
    UserDataJson --> LoadUserData
    
    LoadData --> Positions
    LoadData --> Signals
    LoadData --> Conditions
    LoadData --> PnL
    LoadUserData --> UserData
```

Sources:
- [src/WtCore/CtaStraBaseCtx.cpp:221-496]()
- [src/WtBtCore/CtaMocker.cpp:86-392]()
- [src/WtCore/HftStraBaseCtx.cpp:60-129]()

## Callback Methods

Strategy contexts provide a variety of callback methods that are triggered by the trading engine in response to market events:

### Common Callbacks

These methods are common to all strategy context types:

| Method | Description |
|--------|-------------|
| `on_init` | Called when the strategy is initialized |
| `on_session_begin` | Called at the beginning of a trading session |
| `on_session_end` | Called at the end of a trading session |
| `on_tick` | Called when a new tick is received |
| `on_bar` | Called when a new bar is completed |

### Specialized Callbacks

These methods are specific to certain strategy types:

| Method | Strategy Types | Description |
|--------|---------------|-------------|
| `on_schedule` | CTA, SEL | Called at scheduled intervals |
| `on_calculate` | CTA | Called to perform calculations |
| `on_order_queue` | HFT, UFT | Called on order queue updates |
| `on_order_detail` | HFT, UFT | Called on order detail updates |
| `on_transaction` | HFT, UFT | Called on transaction updates |
| `on_channel_ready` | HFT, UFT | Called when trading channel is ready |
| `on_channel_lost` | HFT, UFT | Called when trading channel is lost |
| `on_order` | HFT, UFT | Called on order status updates |
| `on_trade` | HFT, UFT | Called when a trade is executed |
| `on_entrust` | HFT, UFT | Called when an order is placed |
| `on_position` | UFT | Called on position updates |

Sources:
- [src/Includes/ICtaStraCtx.h:111-134]()
- [src/Includes/IHftStraCtx.h:53-91]()
- [src/Includes/ISelStraCtx.h:42-57]()
- [src/Includes/IUftStraCtx.h:42-62]()

## Strategy Context Creation and Initialization

Strategy contexts are created by their respective engines and initialized with configuration parameters:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Engine as Trading Engine
    participant Context as Strategy Context
    participant Factory as Strategy Factory
    participant Strategy as User Strategy
    
    Engine->>Config: load_config()
    Engine->>Context: create context(name, slippage)
    Context->>Context: assign context_id
    
    Engine->>Factory: createStrategyFact()
    Factory->>Strategy: createStrategy(name, id)
    Engine->>Context: set_strategy(strategy)
    
    Engine->>Context: handle_init()
    Context->>Context: init_outputs()
    Context->>Context: load_data()
    Context->>Context: load_userdata()
    Context->>Strategy: on_init()
```

Sources:
- [src/WtBtCore/CtaMocker.cpp:58-79]()
- [src/WtBtCore/CtaMocker.cpp:413-449]()
- [src/WtCore/CtaStraBaseCtx.cpp:55-67]()
- [src/WtCore/CtaStraBaseCtx.cpp:70-136]()

## Conclusion

The Strategy Context is a crucial component in the WonderTrader architecture, serving as the interface between user-implemented strategies and the core trading engine. It provides standardized access to market data, order execution, position management, and various utility functions, allowing strategy developers to focus on their trading logic rather than the technical details of market connectivity and execution.

Each type of strategy context (CTA, HFT, SEL, UFT) is tailored to a specific trading style, offering specialized methods and optimizations for that approach. While sharing many common interfaces, these contexts are designed to support different trading frequencies, data requirements, and execution models.

The context system ensures consistent behavior between backtesting and live trading through similar implementations for both environments, with `*BaseCtx` classes for live trading and `*Mocker` classes for backtesting that implement the same interfaces.

---

# Page: Signal Generation

# Signal Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/Includes/IUftStraCtx.h](src/Includes/IUftStraCtx.h)
- [src/Share/CpuHelper.hpp](src/Share/CpuHelper.hpp)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)
- [src/WtLatencyUFT/UftLatencyTool.cpp](src/WtLatencyUFT/UftLatencyTool.cpp)
- [src/WtLatencyUFT/UftLatencyTool.h](src/WtLatencyUFT/UftLatencyTool.h)
- [src/WtUftCore/ITrdNotifySink.h](src/WtUftCore/ITrdNotifySink.h)
- [src/WtUftCore/UftDataDefs.h](src/WtUftCore/UftDataDefs.h)
- [src/WtUftCore/UftStraContext.cpp](src/WtUftCore/UftStraContext.cpp)
- [src/WtUftCore/UftStraContext.h](src/WtUftCore/UftStraContext.h)
- [src/WtUftCore/WtUftCore.vcxproj](src/WtUftCore/WtUftCore.vcxproj)
- [src/WtUftCore/WtUftCore.vcxproj.filters](src/WtUftCore/WtUftCore.vcxproj.filters)
- [src/WtUftCore/WtUftEngine.cpp](src/WtUftCore/WtUftEngine.cpp)
- [src/WtUftCore/WtUftEngine.h](src/WtUftCore/WtUftEngine.h)

</details>



This page explains how trading signals are generated and processed within the WonderTrader framework. A signal represents a trading decision made by a strategy, which will eventually be transformed into actual market orders. For information about actual order execution, see [Execution System](#5).

## Signal Generation Overview

In WonderTrader, a trading signal is an intermediate representation between a strategy's decision-making logic and the actual order execution. Signals typically contain information about the target position the strategy wants to achieve for a specific instrument.

Trading signals are generated differently depending on the strategy type (CTA, HFT, SEL, or UFT), but the general pattern is similar: the strategy analyzes market data and, based on certain conditions, decides to change positions by generating signals.

```mermaid
flowchart TD
    A["Market Data\n(Ticks, Bars)"] --> B["Strategy Analysis"]
    B --> C{"Trading Decision"}
    C -->|"CTA/SEL"| D["Signal Generation"]
    C -->|"HFT/UFT"| E["Direct Order Execution"]
    D --> F["Signal Processing"]
    F --> G["Order Generation"]
    G --> H["Execution"]
    E --> H
```

**Signal Generation Flow**

Sources: [src/WtCore/CtaStraBaseCtx.cpp:796-937](), [src/WtBtCore/CtaMocker.cpp:894-938]()

## Signal Structure and Types

### Signal Information Structure

The basic signal information structure (`SigInfo`) is defined similarly across different strategy types, containing:

```mermaid
classDiagram
    class SigInfo {
        +double _volume
        +string _usertag
        +double _sigprice
        +double _desprice
        +uint32_t _sigtype
        +uint64_t _gentime
        +bool _triggered
    }
```

- `_volume`: Target position volume
- `_usertag`: User-defined tag for tracking
- `_sigprice`: Signal generation price
- `_desprice`: Desired execution price (may be different from signal price)
- `_sigtype`: Signal type (0: standard, 1: bar signal, 2: condition signal)
- `_gentime`: Signal generation timestamp
- `_triggered`: Flag indicating if the signal has been triggered/processed

Sources: [src/WtBtCore/CtaMocker.h:326-337](), [src/WtCore/CtaStraBaseCtx.h:145-157]()

### Signal Types

WonderTrader supports several signal types, primarily:

1. **Standard Signals**: Direct position adjustments (sigtype = 0)
2. **Bar Signals**: Signals generated at the close of a bar (sigtype = 1)
3. **Condition Signals**: Signals triggered when specific market conditions are met (sigtype = 2)

```mermaid
flowchart TD
    subgraph "Signal Types"
        A["Standard Signal\n(Direct Position Change)"]
        B["Bar Signal\n(Generated at Bar Close)"]
        C["Condition Signal\n(Triggered by Market Condition)"]
    end
    
    C --> D["Condition Types"]
    D --> E["Price Comparison\n(=, >, <, >=, <=)"]
    
    C --> F["Action Types"]
    F --> G["OL: Open Long"]
    F --> H["CL: Close Long"]
    F --> I["OS: Open Short"]
    F --> J["CS: Close Short"]
    F --> K["SP: Set Position"]
```

**Signal Types and Condition Actions**

Sources: [src/WtCore/CtaStraBaseCtx.h:27-32](), [src/WtCore/CtaStraBaseCtx.cpp:34-45]()

## Condition-Based Signals

Conditional signals are a powerful feature in WonderTrader, allowing strategies to set up trigger conditions that automatically generate signals when market conditions match specific criteria.

### Condition Entrust Structure

```mermaid
classDiagram
    class CondEntrust {
        +WTSCompareField _field
        +WTSCompareType _alg
        +double _target
        +double _qty
        +char _action
        +char _code[MAX_INSTRUMENT_LENGTH]
        +char _usertag[32]
    }
```

- `_field`: Field to compare (e.g., price)
- `_alg`: Comparison algorithm (=, >, <, >=, <=)
- `_target`: Target value to compare against
- `_qty`: Quantity to trade when condition is met
- `_action`: Action to take (OL, CL, OS, CS, SP)
- `_code`: Instrument code
- `_usertag`: User-defined tag

Sources: [src/WtCore/CtaStraBaseCtx.h:33-61](), [src/WtBtCore/CtaMocker.h:41-60]()

### Condition Processing Flow

Conditions are checked during tick processing, and when a condition is met, a corresponding signal is generated:

```mermaid
sequenceDiagram
    participant Market as "Market Data"
    participant Tick as "Tick Handler"
    participant Cond as "Condition Checker"
    participant Signal as "Signal Generator"
    participant Order as "Order Processor"
    
    Market->>Tick: New tick data
    Tick->>Cond: Check conditions
    
    alt Condition Met
        Cond->>Signal: Generate condition signal
        Signal->>Order: Process signal to order
    else Condition Not Met
        Cond-->>Tick: Continue
    end
```

**Condition Processing Sequence**

Sources: [src/WtCore/CtaStraBaseCtx.cpp:825-927](), [src/WtBtCore/CtaMocker.cpp:719-892]()

## Signal Generation in Different Strategy Types

### CTA Strategy Signal Generation

In CTA (Commodity Trading Advisor) strategies, signals typically represent target positions. The strategy will call methods like `stra_enter_long`, `stra_exit_long`, etc., which ultimately lead to the `append_signal` method:

```mermaid
flowchart TD
    A["Strategy Logic"] --> B["stra_enter_long()"]
    A --> C["stra_exit_long()"]
    A --> D["stra_enter_short()"]
    A --> E["stra_exit_short()"]
    A --> F["stra_set_position()"]
    
    B & C & D & E & F --> G["append_signal()"]
    
    G --> H["Signal Map (_sig_map)"]
    G --> I["log_signal()"]
    
    H --> J["Processed during\ntick updates"]
    J --> K["do_set_position()"]
    K --> L["Order Generation"]
```

**CTA Signal Generation Flow**

Sources: [src/WtCore/CtaStraBaseCtx.cpp:1266-1355](), [src/WtBtCore/CtaMocker.cpp:1434-1494]()

### HFT/UFT Strategy Order Generation

Unlike CTA strategies, HFT (High-Frequency Trading) and UFT (Ultra-Fast Trading) strategies typically bypass the signal generation stage and directly generate orders:

```mermaid
flowchart TD
    A["HFT/UFT Strategy Logic"] --> B["stra_buy()/stra_sell()"]
    A --> C["stra_enter_long()/stra_enter_short()"]
    A --> D["stra_exit_long()/stra_exit_short()"]
    
    B & C & D --> E["TraderAdapter"]
    E --> F["ITraderApi"]
    F --> G["Market"]
```

**HFT/UFT Order Generation Flow**

Sources: [src/WtCore/HftStraBaseCtx.cpp:206-317](), [src/WtUftCore/UftStraContext.cpp:597-658]()

### SEL Strategy Signal Generation

SEL (Selection) strategies generate signals similar to CTA strategies but are focused on multi-instrument portfolio management:

```mermaid
flowchart TD
    A["SEL Strategy Logic"] --> B["stra_enter_long()"]
    A --> C["stra_exit_long()"]
    A --> D["stra_enter_short()"]
    A --> E["stra_exit_short()"]
    A --> F["stra_set_position()"]
    
    B & C & D & E & F --> G["do_set_position()"]
    
    G --> H["log_signal()"]
    G --> I["_trader->set_position()"]
```

**SEL Signal Generation Flow**

Sources: [src/WtCore/SelStraBaseCtx.cpp:667-699](), [src/WtBtCore/SelMocker.cpp:698-726]()

## Signal Processing and Position Management

### Signal-to-Position Conversion

Once a signal is generated, it needs to be processed to adjust the actual position. This typically happens in the `on_tick` method, which is called for each tick update:

```mermaid
sequenceDiagram
    participant Tick as "Market Tick"
    participant Handler as "Tick Handler"
    participant SigMap as "Signal Map"
    participant Position as "Position Manager"
    
    Tick->>Handler: New tick data
    Handler->>SigMap: Check for signals
    
    alt Signal Exists
        SigMap->>Position: do_set_position()
        Position->>Position: Update position
        SigMap-->>SigMap: Remove processed signal
    end
    
    Handler->>Handler: Update dynamic profit
    Handler->>Handler: Check condition signals
```

**Signal Processing Sequence**

Sources: [src/WtCore/CtaStraBaseCtx.cpp:796-937](), [src/WtBtCore/CtaMocker.cpp:894-938]()

### Position Management

Positions are tracked in a position map (`_pos_map`), which maps instrument codes to position information:

```mermaid
classDiagram
    class PosInfo {
        +double _volume
        +double _closeprofit
        +double _dynprofit
        +uint64_t _last_entertime
        +uint64_t _last_exittime
        +double _frozen
        +uint32_t _frozen_date
        +vector<DetailInfo> _details
    }
    
    class DetailInfo {
        +bool _long
        +double _price
        +double _volume
        +uint64_t _opentime
        +uint32_t _opentdate
        +double _max_profit
        +double _max_loss
        +double _max_price
        +double _min_price
        +double _profit
        +char _opentag[32]
        +uint32_t _open_barno
    }
    
    PosInfo --> DetailInfo
```

**Position Data Structure**

Sources: [src/WtCore/CtaStraBaseCtx.h:159-198](), [src/WtBtCore/CtaMocker.h:271-314]()

## Signal Logging and Persistence

WonderTrader logs signals for backtesting analysis and persistence:

### Signal Logging

Signals are logged to CSV files with the following format:
```
code,target,sigprice,gentime,usertag
```

Sources: [src/WtCore/CtaStraBaseCtx.cpp:187-195](), [src/WtBtCore/CtaMocker.cpp:394-397]()

### Signal Persistence

Signals are also persisted in JSON format for backtesting and recovery purposes:

```mermaid
flowchart TD
    A["Signal Map"] --> B["dump_stradata()"]
    B --> C["JSON Document"]
    C --> D["signals.json"]
    
    E["On Startup"] --> F["load_data()"]
    F --> D
    F --> G["Restore Signals"]
    G --> A
```

**Signal Persistence Flow**

Sources: [src/WtCore/CtaStraBaseCtx.cpp:456-484](), [src/WtBtCore/CtaMocker.cpp:119-169]()

## Conclusion

Signal generation is a core component of WonderTrader's strategy framework, particularly for CTA and SEL strategies. It provides an intermediate layer between strategy decisions and order execution, allowing for more flexible and sophisticated trading logic.

For CTA and SEL strategies, signals represent target positions, while HFT and UFT strategies typically bypass the signal generation stage for low-latency trading. Condition-based signals provide a powerful mechanism for event-driven trading, allowing strategies to automatically respond to specific market conditions.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IDataManager.h](src/Includes/IDataManager.h)
- [src/Includes/IDataReader.h](src/Includes/IDataReader.h)
- [src/Includes/IRdmDtReader.h](src/Includes/IRdmDtReader.h)
- [src/Includes/RiskMonDefs.h](src/Includes/RiskMonDefs.h)
- [src/Includes/WTSDataDef.hpp](src/Includes/WTSDataDef.hpp)
- [src/Includes/WTSRiskDef.hpp](src/Includes/WTSRiskDef.hpp)
- [src/Includes/WTSStruct.h](src/Includes/WTSStruct.h)
- [src/WtDataStorage/DataDefine.h](src/WtDataStorage/DataDefine.h)
- [src/WtDataStorage/WtDataReader.cpp](src/WtDataStorage/WtDataReader.cpp)
- [src/WtDataStorage/WtDataReader.h](src/WtDataStorage/WtDataReader.h)
- [src/WtDataStorage/WtDataWriter.cpp](src/WtDataStorage/WtDataWriter.cpp)
- [src/WtDataStorage/WtDataWriter.h](src/WtDataStorage/WtDataWriter.h)
- [src/WtDataStorage/WtRdmDtReader.cpp](src/WtDataStorage/WtRdmDtReader.cpp)
- [src/WtDataStorage/WtRdmDtReader.h](src/WtDataStorage/WtRdmDtReader.h)
- [src/WtDtServo/CMakeLists.txt](src/WtDtServo/CMakeLists.txt)
- [src/WtDtServo/ParserAdapter.cpp](src/WtDtServo/ParserAdapter.cpp)
- [src/WtDtServo/PorterDefs.h](src/WtDtServo/PorterDefs.h)
- [src/WtDtServo/WtDataManager.cpp](src/WtDtServo/WtDataManager.cpp)
- [src/WtDtServo/WtDataManager.h](src/WtDtServo/WtDataManager.h)
- [src/WtDtServo/WtDtRunner.cpp](src/WtDtServo/WtDtRunner.cpp)
- [src/WtDtServo/WtDtRunner.h](src/WtDtServo/WtDtRunner.h)
- [src/WtDtServo/WtDtServo.cpp](src/WtDtServo/WtDtServo.cpp)
- [src/WtDtServo/WtDtServo.h](src/WtDtServo/WtDtServo.h)
- [src/WtDtServo/WtDtServo.vcxproj](src/WtDtServo/WtDtServo.vcxproj)
- [src/WtDtServo/WtDtServo.vcxproj.filters](src/WtDtServo/WtDtServo.vcxproj.filters)

</details>



The WonderTrader Data Management system is responsible for storing, retrieving, and managing both real-time and historical market data used throughout the trading framework. It provides mechanisms for data storage, retrieval, resampling, and subscription to various types of market data including ticks, bars (klines), order queues, order details, and transactions.

## Overview

The data management subsystem serves as the foundation for both backtesting and live trading in WonderTrader. It provides efficient, scalable storage and retrieval mechanisms for various types of financial market data with the following key features:

- Unified APIs for accessing both real-time and historical data
- Support for multiple data types (ticks, bars, order details, etc.)
- Optimized storage formats with compression capabilities
- Memory-mapped files for high-performance data access
- Support for complex data query patterns (by date, by range, by count)
- Extensible architecture for adding new data sources
- Support for hot contract rolling and adjusted data for continuous backtesting

```mermaid
graph TD
    subgraph "Data Storage Components"
        WDS["WtDataStorage<br>Storage Engine"]
        WDR["WtDataReader<br>Data Access"]
        WRDR["WtRdmDtReader<br>Random Access Reader"]
        WDW["WtDataWriter<br>Data Writing"]
    end

    subgraph "Data Service Layer"
        WDM["WtDataManager<br>Data Management"]
        WDR["WtDtRunner<br>Service Runner"]
        WDS["WtDtServo<br>Service API"]
    end

    subgraph "Data Sources"
        Parser["Parser Adapters"]
        ExtLoader["External Data Loaders"]
    end

    subgraph "Consumers"
        BT["Backtesting Engine"]
        RT["Real-time Strategies"]
        Tools["Analysis Tools"]
    end

    Parser --> WDW
    ExtLoader --> WDR
    ExtLoader --> WRDR
    
    WDW --> WDS
    WDS --> WDR
    WDS --> WRDR
    
    WDR --> WDM
    WRDR --> WDM
    
    WDM --> WDS
    
    WDM --> BT
    WDM --> RT
    WDM --> Tools
```

Sources: [src/WtDataStorage/WtDataReader.cpp:1-421](), [src/WtDataStorage/WtDataWriter.cpp:1-150](), [src/WtDtServo/WtDtRunner.cpp:1-100](), [src/WtDtServo/WtDataManager.cpp:1-100]()

## Data Models

WonderTrader supports multiple types of market data, each serving different purposes within the trading system:

| Data Type | Description | Main Structure | Primary Use Cases |
|-----------|-------------|----------------|-------------------|
| Ticks | Real-time price updates | `WTSTickStruct` | Real-time trading, bar generation |
| Bars (Klines) | Time-aggregated price data | `WTSBarStruct` | Strategy signals, technical analysis |
| Order Queues | Order book data | `WTSOrdQueStruct` | Analyzing market depth |
| Order Details | Detailed order information | `WTSOrdDtlStruct` | Analyzing order flow |
| Transactions | Trade executions | `WTSTransStruct` | Analyzing trade flow |

All these data types support both real-time and historical storage and retrieval. Bars can be generated at various time intervals (1-minute, 5-minute, daily) and can also be resampled to custom timeframes.

Sources: [src/Includes/WTSDataDef.hpp:197-433](). [src/Includes/WTSStruct.h:24-83]()

## Storage Architecture

### Storage Directory Structure

WonderTrader organizes market data in a hierarchical directory structure based on data type, exchange, and time:

```mermaid
graph TD
    subgraph "Storage Root"
        Root["Base Directory"]
        
        subgraph "Real-time Data"
            RT["rt/"]
            RT_Ticks["ticks/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Min1["min1/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Min5["min5/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Queue["queue/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Orders["orders/&lt;exchange&gt;/&lt;code&gt;.dmb"]
            RT_Trans["trans/&lt;exchange&gt;/&lt;code&gt;.dmb"]
        end
        
        subgraph "Historical Data"
            HIS["his/"]
            HIS_Ticks["ticks/&lt;exchange&gt;/&lt;date&gt;/&lt;code&gt;.dsb"]
            HIS_Min1["min1/&lt;exchange&gt;/&lt;code&gt;.dsb"]
            HIS_Min5["min5/&lt;exchange&gt;/&lt;code&gt;.dsb"]
            HIS_Day["day/&lt;exchange&gt;/&lt;code&gt;.dsb"]
            HIS_Queue["queue/&lt;exchange&gt;/&lt;date&gt;/&lt;code&gt;.dsb"]
            HIS_Orders["orders/&lt;exchange&gt;/&lt;date&gt;/&lt;code&gt;.dsb"]
            HIS_Trans["trans/&lt;exchange&gt;/&lt;date&gt;/&lt;code&gt;.dsb"]
        end

        RT_Cache["cache.dmb (Tick Cache)"]
        Marker["marker.ini (Session Markers)"]
    end

    Root --> RT
    Root --> HIS
    Root --> RT_Cache
    Root --> Marker

    RT --> RT_Ticks
    RT --> RT_Min1
    RT --> RT_Min5
    RT --> RT_Queue
    RT --> RT_Orders
    RT --> RT_Trans

    HIS --> HIS_Ticks
    HIS --> HIS_Min1
    HIS --> HIS_Min5
    HIS --> HIS_Day
    HIS --> HIS_Queue
    HIS --> HIS_Orders
    HIS --> HIS_Trans
```

Sources: [src/WtDataStorage/WtDataWriter.cpp:160-170](). [src/WtDataStorage/WtDataReader.cpp:160-170]()

### File Formats

WonderTrader employs specialized file formats for efficient data storage:

- `.dmb` (Data Memory Block): Used for real-time data, memory-mapped for fast access
- `.dsb` (Data Storage Block): Used for historical data, supports compression
- `cache.dmb`: Special file for caching real-time tick data

Each file format contains a header with metadata followed by the actual data structures:

```mermaid
classDiagram
    class BlockHeader {
        +char _blk_flag[8]
        +uint32_t _version
        +uint32_t _type
        +uint32_t _size
        +uint32_t _capacity
    }
    
    class RTDayBlockHeader {
        +char _blk_flag[8]
        +uint32_t _version
        +uint32_t _type
        +uint32_t _size
        +uint32_t _capacity
        +uint32_t _date
    }
    
    class RTTickBlock {
        +RTDayBlockHeader(Header)
        +WTSTickStruct[] _ticks
    }
    
    class RTKlineBlock {
        +BlockHeader(Header)
        +WTSBarStruct[] _bars
    }
    
    class HisTickBlockV2 {
        +char _blk_flag[8]
        +uint32_t _version
        +uint32_t _type
        +uint32_t _size
        +byte[] _data(compressed)
    }
    
    BlockHeader <|-- RTDayBlockHeader
    RTDayBlockHeader <|-- RTTickBlock
    BlockHeader <|-- RTKlineBlock
    BlockHeader <|-- HisTickBlockV2
```

Sources: [src/WtDataStorage/DataDefine.h:1-50]()

## Data Reading

The data management subsystem provides multiple interfaces for reading data:

### Data Readers

- **WtDataReader**: Primary reader for sequential access to both real-time and historical data
- **WtRdmDtReader**: Specialized reader for random access to data
- **WtDataManager**: High-level manager that coordinates between readers and provides caching

### Reading Patterns

The system supports several reading patterns to accommodate different usage scenarios:

```mermaid
graph TD
    subgraph "Data Access Patterns"
        byDate["By Date<br>(Single Day)"]
        byRange["By Time Range<br>(Start/End Time)"]
        byCount["By Count<br>(N Most Recent Items)"]
    end
    
    subgraph "Data Slices"
        WTSTickSlice["WTSTickSlice<br>(Tick Data)"]
        WTSKlineSlice["WTSKlineSlice<br>(Bar Data)"]
        WTSOrdQueSlice["WTSOrdQueSlice<br>(Order Queue)"]
        WTSOrdDtlSlice["WTSOrdDtlSlice<br>(Order Details)"]
        WTSTransSlice["WTSTransSlice<br>(Transactions)"]
    end
    
    byDate --> WTSTickSlice
    byDate --> WTSKlineSlice
    byRange --> WTSTickSlice
    byRange --> WTSKlineSlice
    byRange --> WTSOrdQueSlice
    byRange --> WTSOrdDtlSlice
    byRange --> WTSTransSlice
    byCount --> WTSTickSlice
    byCount --> WTSKlineSlice
```

Sources: [src/WtDataStorage/WtDataReader.cpp:289-417](). [src/WtDtServo/WtDataManager.cpp:111-190]()

### Data Slices

When data is read, it's returned as a "slice" object that provides convenient access methods:

- `WTSTickSlice`: Collection of tick data
- `WTSKlineSlice`: Collection of bar data
- `WTSOrdQueSlice`: Collection of order queue data
- `WTSOrdDtlSlice`: Collection of order detail data
- `WTSTransSlice`: Collection of transaction data

These slice objects provide methods for accessing data by index and extracting specific fields.

Sources: [src/Includes/WTSDataDef.hpp:196-433]()

## Data Writing

The data writing subsystem is responsible for efficiently storing market data and organizing it properly.

### WtDataWriter

The `WtDataWriter` class is the primary component for writing data to storage. It handles:

1. Writing real-time ticks, bars, order queues, order details, and transactions
2. Automatically creating required directory structure
3. Managing file sizes and resizing when needed
4. Transferring real-time data to historical storage

```mermaid
sequenceDiagram
    participant Parser as "Parser Adapter"
    participant Writer as "WtDataWriter"
    participant RTStorage as "Real-time Storage"
    participant Cache as "Tick Cache"
    participant HisStorage as "Historical Storage"
    
    Parser->>Writer: writeTick(tickData)
    Writer->>Writer: procTick(tickData)
    Writer->>Cache: updateCache(tickData)
    Writer->>RTStorage: pipeToTicks(tickData)
    Writer->>RTStorage: pipeToKlines(tickData)
    
    Note over Writer,HisStorage: At session end
    Writer->>Writer: transHisData(sessionId)
    Writer->>HisStorage: dump_bars_to_file(contractInfo)
```

Sources: [src/WtDataStorage/WtDataWriter.cpp:362-670](). [src/WtDataStorage/WtDataWriter.h:52-65]()

### Async Processing

The data writer supports asynchronous processing to minimize the impact on real-time data feed processing:

1. When async is enabled, data is queued for processing
2. A background thread processes the queued data
3. This prevents blocking the main thread during write operations

Sources: [src/WtDataStorage/WtDataWriter.cpp:574-618]()

## Data Service

The Data Service provides a convenient interface for accessing data from other components, particularly for backtesting and strategy development.

### WtDtServo

The Data Service exposes several APIs:

1. **Initialization and Configuration**
   - `initialize`: Initialize the data service with configuration

2. **Data Reading**
   - `get_bars_by_range`: Get bars within a time range
   - `get_ticks_by_range`: Get ticks within a time range
   - `get_bars_by_count`: Get a specific number of recent bars
   - `get_ticks_by_count`: Get a specific number of recent ticks
   - `get_bars_by_date`: Get bars for a specific date
   - `get_ticks_by_date`: Get ticks for a specific date

3. **Data Subscription**
   - `subscribe_tick`: Subscribe to real-time tick data
   - `subscribe_bar`: Subscribe to real-time bar data

4. **Utility**
   - `clear_cache`: Clear the data cache

Sources: [src/WtDtServo/WtDtServo.cpp:54-240](). [src/WtDtServo/WtDtServo.h:19-41]()

### WtDtRunner

The `WtDtRunner` class is responsible for:
1. Initializing the data service
2. Loading base data (contracts, sessions, hot rules)
3. Managing parser adapters for real-time data
4. Processing incoming ticks and generating bars
5. Handling data subscriptions

```mermaid
graph TD
    subgraph "WtDtRunner"
        Init["initialize()"]
        ProcTick["proc_tick()"]
        TriggerTick["trigger_tick()"]
        SubTick["sub_tick()"]
        SubBar["sub_bar()"]
        GetBars["get_bars_by_range()"]
        GetTicks["get_ticks_by_range()"]
    end
    
    subgraph "Components"
        BaseDataMgr["BaseDataMgr<br>(Contracts, Sessions)"]
        HotMgr["HotMgr<br>(Hot Contract Rules)"]
        DataMgr["DataManager<br>(Data Operations)"]
        Parsers["ParserAdapterMgr<br>(Data Parsers)"]
    end
    
    Init --> BaseDataMgr
    Init --> HotMgr
    Init --> DataMgr
    Init --> Parsers
    
    ProcTick --> TriggerTick
    TriggerTick --> DataMgr
    SubTick --> DataMgr
    SubBar --> DataMgr
    GetBars --> DataMgr
    GetTicks --> DataMgr
```

Sources: [src/WtDtServo/WtDtRunner.cpp:25-100](). [src/WtDtServo/WtDtRunner.h:26-87]()

## Configuration

The Data Management system is configured through a JSON configuration file provided when initializing the service. Below is an example configuration structure:

```json
{
  "path": "<base_dir>",       // Base directory for data storage
  "his_path": "<his_dir>",    // Directory for historical data (optional)
  "cache": "cache.dmb",       // Tick cache file name
  "async": true,              // Enable async processing
  "groupsize": 1000,          // Log group size
  "disabletick": false,       // Disable tick storage
  "disablemin1": false,       // Disable 1-minute bar storage
  "disablemin5": false,       // Disable 5-minute bar storage
  "disableday": false,        // Disable daily bar storage
  "disabletrans": false,      // Disable transaction storage
  "disableordque": false,     // Disable order queue storage
  "disableorddtl": false,     // Disable order detail storage
  "minbar_price_mode": 0,     // Price mode for minute bars
  "adjfactor": "adjfactor.json" // Stock adjustment factor file
}
```

Sources: [src/WtDataStorage/WtDataWriter.cpp:113-169](). [src/WtDataStorage/WtDataReader.cpp:151-186]()

## Advanced Features

### Stock Adjustment Factors

For stocks, the system supports price adjustments for dividends and splits. This is configured through an adjustment factor file that specifies adjustment factors for different dates.

```mermaid
graph TD
    subgraph "Stock Adjustment"
        AdjFactorFile["Adjustment Factor File<br>(adjfactor.json)"]
        AdjFactorMap["Adjustment Factor Map<br>(_adj_factors)"]
        DataReader["WtDataReader"]
        
        subgraph "Adjustment Types"
            QFQ["Forward Adjustment<br>(SUFFIX_QFQ)"]
            HFQ["Backward Adjustment<br>(SUFFIX_HFQ)"]
        end
    end
    
    AdjFactorFile --> DataReader
    DataReader --> AdjFactorMap
    AdjFactorMap --> QFQ
    AdjFactorMap --> HFQ
```

Sources: [src/WtDataStorage/WtDataReader.cpp:189-289]()

### Hot Contract Management

For futures, the system supports hot contract rolling to provide continuous contract data:

1. Hot contract rules are defined in a configuration file
2. The system matches the appropriate underlying contract for a given date
3. When reading historical data, it stitches together data from different contracts

Sources: [src/WtDataStorage/WtDataReader.cpp:850-1170]()

### Bar Generation and Resampling

The system can generate bars from tick data and resample existing bars to different time frames:

1. **Real-time Bar Generation**: As ticks arrive, they update real-time bars
2. **Historical Bar Generation**: Bars can be generated from historical tick data
3. **Bar Resampling**: Base period bars (e.g., 1-minute) can be resampled to custom periods (e.g., 3-minute)

Sources: [src/WtDtServo/WtDataManager.cpp:158-280]()

## Integration with Other Components

The Data Management system integrates with several other components of WonderTrader:

1. **Parser Adapters**: Provide real-time market data from various sources
2. **External Data Loaders**: Load data from external sources
3. **Base Data Manager**: Provides contract and session information
4. **Hot Manager**: Manages hot contract rolling rules
5. **Strategy Engines**: Consume data for trading decisions
6. **Backtesting Engine**: Uses historical data for strategy testing

This integration enables a seamless flow of data throughout the trading system, supporting both real-time trading and backtesting with the same data access interfaces.

Sources: [src/WtDtServo/WtDtRunner.cpp:71-101](). [src/WtDtServo/WtDataManager.cpp:90-101]()

---

# Page: Data Storage

# Data Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IBaseDataMgr.h](src/Includes/IBaseDataMgr.h)
- [src/Includes/IDataManager.h](src/Includes/IDataManager.h)
- [src/Includes/IDataReader.h](src/Includes/IDataReader.h)
- [src/Includes/IRdmDtReader.h](src/Includes/IRdmDtReader.h)
- [src/Includes/RiskMonDefs.h](src/Includes/RiskMonDefs.h)
- [src/Includes/WTSCollection.hpp](src/Includes/WTSCollection.hpp)
- [src/Includes/WTSContractInfo.hpp](src/Includes/WTSContractInfo.hpp)
- [src/Includes/WTSDataDef.hpp](src/Includes/WTSDataDef.hpp)
- [src/Includes/WTSError.hpp](src/Includes/WTSError.hpp)
- [src/Includes/WTSRiskDef.hpp](src/Includes/WTSRiskDef.hpp)
- [src/Includes/WTSStruct.h](src/Includes/WTSStruct.h)
- [src/Includes/WTSTypes.h](src/Includes/WTSTypes.h)
- [src/Includes/WTSVariant.hpp](src/Includes/WTSVariant.hpp)
- [src/WTSTools/WTSBaseDataMgr.cpp](src/WTSTools/WTSBaseDataMgr.cpp)
- [src/WTSTools/WTSBaseDataMgr.h](src/WTSTools/WTSBaseDataMgr.h)
- [src/WtDataStorage/DataDefine.h](src/WtDataStorage/DataDefine.h)
- [src/WtDataStorage/WtDataReader.cpp](src/WtDataStorage/WtDataReader.cpp)
- [src/WtDataStorage/WtDataReader.h](src/WtDataStorage/WtDataReader.h)
- [src/WtDataStorage/WtDataWriter.cpp](src/WtDataStorage/WtDataWriter.cpp)
- [src/WtDataStorage/WtDataWriter.h](src/WtDataStorage/WtDataWriter.h)
- [src/WtDataStorage/WtRdmDtReader.cpp](src/WtDataStorage/WtRdmDtReader.cpp)
- [src/WtDataStorage/WtRdmDtReader.h](src/WtDataStorage/WtRdmDtReader.h)
- [src/WtDtServo/ParserAdapter.cpp](src/WtDtServo/ParserAdapter.cpp)

</details>



## Purpose and Overview

The Data Storage module in WonderTrader is responsible for efficiently storing, retrieving, and managing market data. It handles various types of financial market data including ticks, bars (klines), order queues, order details, and transactions. The system is designed to handle both real-time and historical data with support for efficient data compression, memory-mapped files, and optimized data structures that support high-performance trading operations.

The Data Storage module forms the foundation for backtesting, strategy development, and live trading by providing consistent, fast access to market data across different time scales.

## Storage Architecture

The WonderTrader data storage system uses a hierarchical directory structure to organize data based on data type, exchange, and time, with specialized binary file formats for efficient storage and retrieval.

```mermaid
graph TD
    subgraph "Data Storage Components"
        WtDataWriter["WtDataWriter"]
        WtDataReader["WtDataReader"]
        WtRdmDtReader["WtRdmDtReader (Random Reader)"]
    end
    
    subgraph "Storage Structure"
        RtData["Real-time Data (.dmb)"]
        HisData["Historical Data (.dsb)"]
        TickCache["Tick Cache (.dmb)"]
    end
    
    subgraph "Data Types"
        Ticks["Tick Data"]
        Bars["Bar Data (1min, 5min, day)"]
        OrdQueue["Order Queue Data"]
        OrdDetails["Order Details"]
        Trans["Transaction Data"]
    end
    
    WtDataWriter -->|"Writes"| RtData
    WtDataWriter -->|"Converts"| HisData
    WtDataWriter -->|"Updates"| TickCache
    
    WtDataReader -->|"Reads"| RtData
    WtDataReader -->|"Reads"| HisData
    WtDataReader -->|"Reads"| TickCache
    
    WtRdmDtReader -->|"Random access"| RtData
    WtRdmDtReader -->|"Random access"| HisData
    
    RtData --- Ticks
    RtData --- Bars
    RtData --- OrdQueue
    RtData --- OrdDetails
    RtData --- Trans
    
    HisData --- Ticks
    HisData --- Bars
    HisData --- OrdQueue
    HisData --- OrdDetails
    HisData --- Trans
```

Sources: [src/WtDataStorage/WtDataWriter.h:22-33](src/WtDataStorage/WtDataWriter.h:22-33), [src/WtDataStorage/WtDataReader.h:16-21](src/WtDataStorage/WtDataReader.h:16-21), [src/WtDataStorage/WtRdmDtReader.h:15-26](src/WtDataStorage/WtRdmDtReader.h:15-26)

## Directory Structure

Data is organized in a standardized directory structure:

```mermaid
graph TD
    subgraph "Base Directory"
        RtDir["rt/ (Real-time Data)"]
        HisDir["his/ (Historical Data)"]
        CacheFile["cache.dmb (Tick Cache)"]
    end
    
    subgraph "Real-time Directories"
        RtDir --> RtTicks["ticks/ (Tick Data)"]
        RtDir --> RtMin1["min1/ (1-min Bars)"]
        RtDir --> RtMin5["min5/ (5-min Bars)"]
        RtDir --> RtDay["day/ (Daily Bars)"]
        RtDir --> RtOrdQue["queue/ (Order Queue)"]
        RtDir --> RtOrdDtl["orders/ (Order Details)"]
        RtDir --> RtTrans["trans/ (Transactions)"]
    end
    
    subgraph "Historical Directories"
        HisDir --> HisTicks["ticks/ (Tick Data)"]
        HisDir --> HisMin1["min1/ (1-min Bars)"]
        HisDir --> HisMin5["min5/ (5-min Bars)"]
        HisDir --> HisDay["day/ (Daily Bars)"]
        HisDir --> HisOrdQue["queue/ (Order Queue)"]
        HisDir --> HisOrdDtl["orders/ (Order Details)"]
        HisDir --> HisTrans["trans/ (Transactions)"]
    end
    
    RtTicks --> RtTickExchg["EXCHANGE/ (e.g., SHFE/)"]
    HisTicks --> HisTickExchg["EXCHANGE/DATE/ (e.g., SHFE/20220101/)"]
    
    RtTickExchg --> RtTickFile["CODE.dmb (e.g., au2206.dmb)"]
    HisTickExchg --> HisTickFile["CODE.dsb (e.g., au2206.dsb)"]
```

Sources: [src/WtDataStorage/WtDataWriter.cpp:120-123](src/WtDataStorage/WtDataWriter.cpp:120-123), [src/WtDataStorage/WtDataReader.cpp:164-170](src/WtDataStorage/WtDataReader.cpp:164-170)

## File Formats and Data Blocks

WonderTrader uses specialized binary formats for data storage:

1. `.dmb` files: Memory-mapped real-time data files
2. `.dsb` files: Historical data storage files (can be compressed)

All data files follow a block-based structure with a header and data array:

```mermaid
graph TD
    subgraph "Data Block Structure"
        Header["Block Header"]
        DataArray["Data Items Array"]
    end
    
    subgraph "Block Header Details"
        Flag["Block Flag (8 bytes: &^%$#@!)"]
        Version["Version"]
        BlockType["Block Type (Tick/Kline/etc)"]
        Size["Current Size"]
        Capacity["Block Capacity"]
        Date["Trading Date"]
    end
    
    Header --> Flag
    Header --> Version
    Header --> BlockType
    Header --> Size
    Header --> Capacity
    Header --> Date
    
    BlockType --> BT_RT_Ticks["BT_RT_Ticks"]
    BlockType --> BT_RT_Bars["BT_RT_Bars (1min/5min/day)"]
    BlockType --> BT_RT_OrdQueue["BT_RT_OrdQueue"]
    BlockType --> BT_RT_OrdDetail["BT_RT_OrdDetail"]
    BlockType --> BT_RT_Trnsctn["BT_RT_Trnsctn (Transactions)"]
    BlockType --> BT_RT_Cache["BT_RT_Cache (Tick Cache)"]
```

Sources: [src/WtDataStorage/DataDefine.h:8-13](src/WtDataStorage/DataDefine.h:8-13), [src/WtDataStorage/WtDataWriter.cpp:976-1022](src/WtDataStorage/WtDataWriter.cpp:976-1022)

## Data Structures

WonderTrader defines specific structures for each type of market data:

| Data Type | Structure | Description |
|-----------|-----------|-------------|
| Tick | `WTSTickStruct` | Price updates with bid/ask data |
| Bar | `WTSBarStruct` | Time-based bars (open, high, low, close, volume) |
| Order Queue | `WTSOrdQueStruct` | Order queue information |
| Order Detail | `WTSOrdDtlStruct` | Detailed order information |
| Transaction | `WTSTransStruct` | Trade execution data |

Sources: [src/Includes/WTSStruct.h:24-79](src/Includes/WTSStruct.h:24-79), [src/Includes/WTSDataDef.hpp:197-256](src/Includes/WTSDataDef.hpp:197-256)

## Data Writing Process

The `WtDataWriter` class is responsible for processing and storing market data:

```mermaid
sequenceDiagram
    participant Source as "Data Source"
    participant Writer as "WtDataWriter"
    participant RTCache as "Real-time Files"
    participant HisData as "Historical Files"
    
    Source->>Writer: Write tick/order/transaction data
    
    alt Asynchronous Mode
        Writer->>Writer: Queue task for processing
        Note over Writer: Task processed in background thread
    else Synchronous Mode
        Writer->>Writer: Process immediately
    end
    
    Writer->>Writer: Process data (updateCache)
    Writer->>RTCache: Write to real-time data file (pipeToTicks/pipeToKlines)
    
    alt End of Trading Session
        Writer->>Writer: transHisData() called
        Writer->>HisData: Convert real-time to historical format
    end
```

Key features of `WtDataWriter`:
- Supports both synchronous and asynchronous processing modes
- Automatically manages memory-mapped file expansion when needed
- Handles data compression for historical storage
- Generates derivative data (e.g., creates bars from tick data)
- Supports selective disabling of certain data types

Sources: [src/WtDataStorage/WtDataWriter.cpp:362-420](src/WtDataStorage/WtDataWriter.cpp:362-420), [src/WtDataStorage/WtDataWriter.cpp:574-617](src/WtDataStorage/WtDataWriter.cpp:574-617)

## Data Reading Process

WonderTrader provides two main readers for retrieving stored data:

1. `WtDataReader` - Sequential access to data
2. `WtRdmDtReader` - Random access to data by date range

Both readers handle data decompression automatically and support all data types:

```mermaid
sequenceDiagram
    participant Client as "Trading Strategy/Backtester"
    participant Reader as "WtDataReader/WtRdmDtReader"
    participant RTCache as "Real-time Files"
    participant HisData as "Historical Files"
    
    Client->>Reader: Request data (e.g., readTickSlice)
    Reader->>Reader: Parse standard code and date/time
    
    alt Today's Data
        Reader->>RTCache: Read from real-time cache
        RTCache-->>Reader: Return data
    else Historical Data
        Reader->>HisData: Read from historical file
        HisData-->>Reader: Return compressed data
        Reader->>Reader: Decompress if needed (proc_block_data)
    end
    
    alt Stock Data with Adjustments
        Reader->>Reader: Apply price adjustments
    end
    
    Reader->>Client: Return data slice
```

Sources: [src/WtDataStorage/WtDataReader.cpp:292-417](src/WtDataStorage/WtDataReader.cpp:292-417), [src/WtDataStorage/WtRdmDtReader.cpp:239-361](src/WtDataStorage/WtRdmDtReader.cpp:239-361)

## Data Compression

WonderTrader implements data compression to optimize storage space for historical data:

1. The `proc_block_data` function handles compression/decompression
2. Data is marked with a version flag indicating compression status
3. Old version formats are automatically converted to new formats

```mermaid
graph TD
    subgraph "Compression Process"
        Raw["Raw Data Block"]
        Compress["Compression (WTSCmpHelper)"]
        BlockV2["Compressed Block (V2)"]
    end
    
    subgraph "Decompression Process"
        CompressedBlock["Compressed Block (.dsb)"]
        CheckHeader["Check Header (is_compressed)"]
        Decompress["Decompress (uncompress_data)"]
        RawBlock["Raw Data Block"]
    end
    
    Raw -->|"compress_data"| Compress
    Compress --> BlockV2
    
    CompressedBlock --> CheckHeader
    CheckHeader -->|"is compressed"| Decompress
    Decompress --> RawBlock
    CheckHeader -->|"not compressed"| RawBlock
```

Sources: [src/WtDataStorage/WtDataReader.cpp:47-136](src/WtDataStorage/WtDataReader.cpp:47-136)

## Stock Price Adjustments

For stock data, WonderTrader provides price adjustment functionality to handle splits, dividends, and other corporate actions:

```mermaid
graph TD
    subgraph "Adjustment Sources"
        AdjFile["Adjustment Factors File (.json)"]
        ExtLoader["External Adjustment Loader"]
    end
    
    subgraph "Adjustment Types"
        QFQ["Forward Adjustment (前复权)"]
        HFQ["Backward Adjustment (后复权)"]
    end
    
    subgraph "Adjustment Process"
        LoadFactors["Load Adjustment Factors"]
        ApplyAdj["Apply Factor to Price Data"]
        AdjustedBars["Price-Adjusted Bar Data"]
    end
    
    AdjFile -->|"loadStkAdjFactorsFromFile"| LoadFactors
    ExtLoader -->|"loadStkAdjFactorsFromLoader"| LoadFactors
    
    LoadFactors --> ApplyAdj
    ApplyAdj --> QFQ
    ApplyAdj --> HFQ
    
    ApplyAdj --> AdjustedBars
```

The adjustment process:
1. Loads factors from a JSON file or an external loader
2. Organizes factors by stock code and date
3. Applies appropriate factors to price data based on the adjustment type (forward or backward)
4. Adjusts prices, volumes, and other values according to configured flags

Sources: [src/WtDataStorage/WtDataReader.cpp:181-290](src/WtDataStorage/WtDataReader.cpp:181-290), [src/WtDataStorage/WtDataReader.cpp:1172-1237](src/WtDataStorage/WtDataReader.cpp:1172-1237)

## Integration with Base Data Management

The data storage system integrates with WonderTrader's base data management system to support:

1. Contract and commodity information
2. Session time calculations
3. Trading calendar and holidays
4. Hot (active) contract management

```mermaid
graph TD
    subgraph "Base Data Components"
        BaseMgr["IBaseDataMgr"]
        HotMgr["IHotMgr"]
        Sessions["WTSSessionInfo"]
    end
    
    subgraph "Data Storage Components"
        WtDataReader["WtDataReader"]
        WtDataWriter["WtDataWriter"]
    end
    
    subgraph "Contract Handling"
        StdCode["Standard Code (e.g., SHFE.au.2206)"]
        ContractInfo["WTSContractInfo"]
        CommodityInfo["WTSCommodityInfo"]
    end
    
    WtDataReader -->|"get_basedata_mgr"| BaseMgr
    WtDataReader -->|"get_hot_mgr"| HotMgr
    
    WtDataWriter -->|"getBDMgr"| BaseMgr
    
    BaseMgr -->|"getContract"| ContractInfo
    BaseMgr -->|"getCommodity"| CommodityInfo
    BaseMgr -->|"calcTradingDate"| StdCode
    
    ContractInfo -->|"getCommInfo"| CommodityInfo
    CommodityInfo -->|"getSessionInfo"| Sessions
```

Sources: [src/WtDataStorage/WtDataReader.cpp:153-156](src/WtDataStorage/WtDataReader.cpp:153-156), [src/WTSTools/WTSBaseDataMgr.cpp:658-701](src/WTSTools/WTSBaseDataMgr.cpp:658-701)

## Cache Management

WonderTrader implements caching mechanisms to optimize data access performance:

1. Tick cache (`cache.dmb`) for the most recent tick data
2. Memory-mapped files for real-time data
3. Lazy loading and automatic cleanup of unused data blocks
4. Bar/kline integration caching for continuous contracts

Sources: [src/WtDataStorage/WtDataWriter.cpp:263-306](src/WtDataStorage/WtDataWriter.cpp:263-306), [src/WtDataStorage/WtRdmDtReader.cpp:86-165](src/WtDataStorage/WtRdmDtReader.cpp:86-165)

## Configuration Options

The data storage system is highly configurable through these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `path` | Base directory for data storage | Required |
| `his_path` | Historical data directory (optional) | `path/his/` |
| `cache` | Cache file name | `cache.dmb` |
| `async` | Enable asynchronous processing | `false` |
| `savelog` | Save tick logs as CSV | `false` |
| `groupsize` | Log group size | `1000` |
| `skip_notrade_tick` | Skip ticks with no volume | `false` |
| `skip_notrade_bar` | Skip bars with no volume | `false` |
| `disabletick` | Disable tick storage | `false` |
| `disablemin1` | Disable 1-minute bar storage | `false` |
| `disablemin5` | Disable 5-minute bar storage | `false` |
| `disableday` | Disable daily bar storage | `false` |
| `disabletrans` | Disable transaction storage | `false` |
| `disableordque` | Disable order queue storage | `false` |
| `disableorddtl` | Disable order detail storage | `false` |
| `minbar_price_mode` | Price selection mode for bars | `0` |
| `adjfactor` | Stock adjustment factors file | Optional |

Sources: [src/WtDataStorage/WtDataWriter.cpp:113-186](src/WtDataStorage/WtDataWriter.cpp:113-186)

## Data Slices for Client Access

The data storage module provides data in specialized slice objects for client consumption:

| Slice Type | Purpose |
|------------|---------|
| `WTSTickSlice` | Collection of tick data structures |
| `WTSKlineSlice` | Collection of bar/kline data structures |
| `WTSOrdQueSlice` | Collection of order queue data |
| `WTSOrdDtlSlice` | Collection of order detail data |
| `WTSTransSlice` | Collection of transaction data |

These slice objects handle complex scenarios like:
- Multi-block data spanning different time periods
- Data extraction for specific time ranges
- Support for accessing by index position (positive or negative indices)
- Extracting specific fields across multiple data points

Sources: [src/Includes/WTSDataDef.hpp:197-256](src/Includes/WTSDataDef.hpp:197-256), [src/Includes/WTSDataDef.hpp:434-546](src/Includes/WTSDataDef.hpp:434-546)

## Summary

The Data Storage module in WonderTrader provides a comprehensive system for efficiently storing and retrieving market data. It accommodates both real-time and historical data with specialized formats, compression, and memory-mapping techniques. The system integrates with other components of WonderTrader to provide a cohesive platform for algorithmic trading, offering high performance and reliability for trading strategies and backtesting.

---

# Page: Historical Data Replay

# Historical Data Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IDataManager.h](src/Includes/IDataManager.h)
- [src/Includes/IDataReader.h](src/Includes/IDataReader.h)
- [src/Includes/IRdmDtReader.h](src/Includes/IRdmDtReader.h)
- [src/Includes/RiskMonDefs.h](src/Includes/RiskMonDefs.h)
- [src/Includes/WTSDataDef.hpp](src/Includes/WTSDataDef.hpp)
- [src/Includes/WTSRiskDef.hpp](src/Includes/WTSRiskDef.hpp)
- [src/Includes/WTSStruct.h](src/Includes/WTSStruct.h)
- [src/WtBtCore/HisDataReplayer.cpp](src/WtBtCore/HisDataReplayer.cpp)
- [src/WtBtCore/HisDataReplayer.h](src/WtBtCore/HisDataReplayer.h)
- [src/WtBtPorter/PorterDefs.h](src/WtBtPorter/PorterDefs.h)
- [src/WtBtPorter/WtBtPorter.cpp](src/WtBtPorter/WtBtPorter.cpp)
- [src/WtBtPorter/WtBtPorter.h](src/WtBtPorter/WtBtPorter.h)
- [src/WtBtPorter/WtBtRunner.cpp](src/WtBtPorter/WtBtRunner.cpp)
- [src/WtBtPorter/WtBtRunner.h](src/WtBtPorter/WtBtRunner.h)
- [src/WtDataStorage/DataDefine.h](src/WtDataStorage/DataDefine.h)
- [src/WtDataStorage/WtDataReader.cpp](src/WtDataStorage/WtDataReader.cpp)
- [src/WtDataStorage/WtDataReader.h](src/WtDataStorage/WtDataReader.h)
- [src/WtDataStorage/WtDataWriter.cpp](src/WtDataStorage/WtDataWriter.cpp)
- [src/WtDataStorage/WtDataWriter.h](src/WtDataStorage/WtDataWriter.h)
- [src/WtDataStorage/WtRdmDtReader.cpp](src/WtDataStorage/WtRdmDtReader.cpp)
- [src/WtDataStorage/WtRdmDtReader.h](src/WtDataStorage/WtRdmDtReader.h)
- [src/WtDtServo/ParserAdapter.cpp](src/WtDtServo/ParserAdapter.cpp)
- [src/WtPorter/PorterDefs.h](src/WtPorter/PorterDefs.h)
- [src/WtPorter/WtPorter.cpp](src/WtPorter/WtPorter.cpp)
- [src/WtPorter/WtPorter.h](src/WtPorter/WtPorter.h)
- [src/WtPorter/WtRtRunner.cpp](src/WtPorter/WtRtRunner.cpp)
- [src/WtPorter/WtRtRunner.h](src/WtPorter/WtRtRunner.h)

</details>



## Purpose and Scope

The Historical Data Replay module is a core component of WonderTrader's backtesting system. It provides a framework for replaying historical market data in a controlled environment to test trading strategies. The module supports various data types (ticks, bars, order details, etc.), different replay modes, and configurable options for accurate simulation of market conditions.

For information on using backtesting in applications, see [Backtesting Framework](#6.1).

## Overview

The Historical Data Replay system provides the mechanism to:

1. Load historical market data from various sources
2. Replay the data chronologically to simulate real market conditions
3. Support different replay granularities (tick-by-tick or bar-by-bar)
4. Handle stock adjustments for dividends and splits
5. Manage data caching for performance optimization

### High-Level Architecture

```mermaid
graph TD
    subgraph "Data Sources"
        CSV["CSV Files"]
        BIN["Binary Files (.dsb)"]
        ExtLoader["External Data Loaders"]
    end

    subgraph "HisDataReplayer"
        DataCache["Data Cache Management"]
        ReplayModes["Replay Modes"]
        AdjFactors["Adjustment Factors"]
        BarsCaches["Bars Caches"]
        TickCaches["Tick Caches"]
    end

    subgraph "Consumers"
        CtaMocker["CTA Strategy Mocker"]
        HftMocker["HFT Strategy Mocker"]
        SelMocker["Selection Strategy Mocker"]
    end

    CSV --> HisDataReplayer
    BIN --> HisDataReplayer
    ExtLoader --> HisDataReplayer
    
    HisDataReplayer -->|"Ticks, Bars"| CtaMocker
    HisDataReplayer -->|"Ticks, Bars"| HftMocker
    HisDataReplayer -->|"Ticks, Bars"| SelMocker
```

Sources: [src/WtBtCore/HisDataReplayer.h:153-572](), [src/WtBtCore/HisDataReplayer.cpp:143-166]()

## Core Components

### HisDataReplayer Class

The `HisDataReplayer` class is the central component that manages the historical data replay process:

```mermaid
classDiagram
    class HisDataReplayer {
        -IDataSink* _listener
        -IBtDataLoader* _bt_loader
        -TickCache _ticks_cache
        -BarsCache _bars_cache
        -AdjFactorMap _adj_factors
        -bool _tick_enabled
        -uint64_t _begin_time
        -uint64_t _end_time
        +init(WTSVariant* cfg, EventNotifier* notifier, IBtDataLoader* dataLoader)
        +prepare()
        +run(bool bNeedDump)
        +set_time_range(uint64_t stime, uint64_t etime)
        +enable_tick(bool bEnabled)
        +register_task(uint32_t taskid, uint32_t date, uint32_t time, const char* period)
        +clear_cache()
    }

    class IDataSink {
        +handle_tick(const char* stdCode, WTSTickData* curTick, uint32_t pxType)
        +handle_bar_close(const char* stdCode, const char* period, uint32_t times, WTSBarStruct* newBar)
        +handle_schedule(uint32_t uDate, uint32_t uTime)
        +handle_init()
        +handle_session_begin(uint32_t curTDate)
        +handle_session_end(uint32_t curTDate)
        +handle_replay_done()
    }

    class IBtDataLoader {
        +loadFinalHisBars(void* obj, const char* stdCode, WTSKlinePeriod period, FuncReadBars cb)
        +loadRawHisBars(void* obj, const char* stdCode, WTSKlinePeriod period, FuncReadBars cb) 
        +loadAllAdjFactors(void* obj, FuncReadFactors cb)
        +loadAdjFactors(void* obj, const char* stdCode, FuncReadFactors cb)
        +loadRawHisTicks(void* obj, const char* stdCode, uint32_t uDate, FuncReadTicks cb)
    }

    HisDataReplayer --> IDataSink : notifies
    HisDataReplayer --> IBtDataLoader : loads data from
```

Sources: [src/WtBtCore/HisDataReplayer.h:153-190](), [src/WtBtCore/HisDataReplayer.cpp:143-166]()

### Data Flow During Replay

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant Runner as "WtBtRunner"
    participant Replayer as "HisDataReplayer"
    participant DataLoader as "IBtDataLoader"
    participant Cache as "Data Caches"
    participant Strategy as "Strategy Mocker"
    
    Config->>Runner: init_backtest()
    Runner->>Replayer: init()
    Runner->>Replayer: set_time_range()
    Runner->>Replayer: enable_tick()
    Runner->>Replayer: register_sink()
    Runner->>Replayer: prepare()
    
    Replayer->>DataLoader: loadFinalHisBars/loadRawHisBars
    DataLoader-->>Replayer: Feed bars data
    Replayer->>Cache: Store in cache
    
    Replayer->>DataLoader: loadAllAdjFactors
    DataLoader-->>Replayer: Feed adjustment factors
    
    Runner->>Replayer: run()
    
    alt Bar-by-bar Replay
        Replayer->>Strategy: handle_session_begin()
        loop For each bar
            Replayer->>Strategy: handle_tick() [simulated if needed]
            Replayer->>Strategy: handle_bar_close()
        end
        Replayer->>Strategy: handle_session_end()
    else Tick-by-tick Replay
        Replayer->>Strategy: handle_session_begin()
        loop For each day
            loop For each tick
                Replayer->>Strategy: handle_tick()
            end
        end
        Replayer->>Strategy: handle_session_end()
    else Task-based Replay
        Replayer->>Strategy: handle_session_begin()
        loop For each task interval
            Replayer->>Strategy: handle_tick() [simulated]
            Replayer->>Strategy: handle_schedule()
        end
        Replayer->>Strategy: handle_session_end()
    end
    
    Replayer->>Strategy: handle_replay_done()
```

Sources: [src/WtBtCore/HisDataReplayer.cpp:646-766](), [src/WtBtCore/HisDataReplayer.cpp:770-936](), [src/WtBtCore/HisDataReplayer.cpp:938-1218]()

## Data Cache Management

The Historical Data Replay system uses various caching mechanisms to optimize performance when working with historical data:

### Cache Structure

```mermaid
graph TD
    subgraph "Cache Types"
        BC["BarCache (_bars_cache)"]
        TC["TickCache (_ticks_cache)"]
        ODC["OrderDetailCache (_orddtl_cache)"]
        OQC["OrderQueueCache (_ordque_cache)"]
        TRC["TransactionCache (_trans_cache)"]
        UBC["UnsubscribedBarCache (_unbars_cache)"]
    end
    
    subgraph "Cache Entry Structure"
        BE[("Bar Entry")]
        TE[("Tick Entry")]
        
        BE -->|contains| BL["_bars: vector<WTSBarStruct>"]
        BE -->|contains| BC["_cursor: uint32_t"]
        BE -->|contains| BP["_period: WTSKlinePeriod"]
        
        TE -->|contains| TI["_items: vector<WTSTickStruct>"]
        TE -->|contains| TC["_cursor: std::size_t"]
        TE -->|contains| TD["_date: uint32_t"]
    end
    
    subgraph "Cache Operations"
        CO["clear_cache()"]
        CM["check_cache_days()"]
        CO --> BC
        CO --> TC
        CO --> ODC
        CO --> OQC
        CO --> TRC
        CO --> UBC
        
        CM -->|"Removes unused cache entries"| BC
    end
```

Sources: [src/WtBtCore/HisDataReplayer.h:156-180](), [src/WtBtCore/HisDataReplayer.cpp:433-455]()

The cache system implements a cursor-based mechanism for tracking replay progress through data series. This allows for efficient sequential access during replay.

## Replay Modes

The HisDataReplayer supports three main replay modes:

### 1. Bar-by-Bar Replay

```mermaid
flowchart TD
    start["Start run_by_bars()"]
    setup["Setup main bars cursor and range"]
    nextBar["Move to next bar time"]
    tick["Simulate ticks if needed"]
    bar["Process bar close event"]
    end["Replay complete"]
    
    start --> setup
    setup --> nextBar
    nextBar --> tick
    tick --> bar
    bar -->|"More bars?"| nextBar
    bar -->|"No more bars"| end
```

In bar-by-bar mode, the system:
- Uses a designated "main" bars series to drive the replay timeline
- Can optionally simulate tick data from bars for more granular strategy testing
- Properly handles trading session boundaries

Sources: [src/WtBtCore/HisDataReplayer.cpp:770-936]()

### 2. Tick-by-Tick Replay

```mermaid
flowchart TD
    start["Start run_by_ticks()"]
    nextDay["Move to next trading day"]
    replayDay["Replay all ticks for the day"]
    session["Handle session events"]
    end["Replay complete"]
    
    start --> nextDay
    nextDay --> replayDay
    replayDay --> session
    session -->|"More days?"| nextDay
    session -->|"No more days"| end
```

In tick-by-tick mode, the system:
- Processes all tick data chronologically for each trading day
- Provides maximum replay granularity for high-frequency testing
- Requires significant tick data and is more computationally intensive

Sources: [src/WtBtCore/HisDataReplayer.cpp:739-766]()

### 3. Task-Based Replay

```mermaid
flowchart TD
    start["Start run_by_tasks()"]
    taskSetup["Setup recurring task"]
    nextTime["Move to next task time"]
    simTicks["Simulate ticks at task time"]
    execTask["Execute scheduled task"]
    end["Replay complete"]
    
    start --> taskSetup
    taskSetup --> nextTime
    nextTime --> simTicks
    simTicks --> execTask
    execTask -->|"More times?"| nextTime
    execTask -->|"No more times"| end
```

In task-based mode, the system:
- Executes strategies based on a scheduled time frequency (daily, weekly, monthly, etc.)
- Simulates market data at each task execution point
- Is useful for periodic rebalancing strategies or scheduled execution models

Sources: [src/WtBtCore/HisDataReplayer.cpp:938-1218]()

## Data Loading

The Historical Data Replayer supports loading data from various sources:

### Data Loading Mechanisms

```mermaid
graph TD
    subgraph "Data Sources"
        BIN["Binary (.dsb) Files"]
        CSV["CSV Files"]
        EXT["External Loaders"]
    end
    
    subgraph "Data Types"
        BARS["Bars (OHLCV)"]
        TICKS["Ticks"]
        ORDDTL["Order Details"]
        ORDQUE["Order Queues"]
        TRANS["Transactions"]
    end
    
    subgraph "Loading Methods"
        CBIN["cacheRawBarsFromBin()"]
        CCSV["cacheRawBarsFromCSV()"]
        CEXT["cacheFinalBarsFromLoader()"]
        CTBN["cacheRawTicksFromBin()"]
        CCSV2["cacheRawTicksFromCSV()"]
        CEXTL["cacheRawTicksFromLoader()"]
    end
    
    BIN --> CBIN
    CSV --> CCSV
    EXT --> CEXT
    
    BIN --> CTBN
    CSV --> CCSV2
    EXT --> CEXTL
    
    CBIN --> BARS
    CCSV --> BARS
    CEXT --> BARS
    
    CTBN --> TICKS
    CCSV2 --> TICKS
    CEXTL --> TICKS
```

Sources: [src/WtBtCore/HisDataReplayer.cpp:262-314](), [src/WtBtCore/HisDataReplayer.cpp:273-304]()

### The IBtDataLoader Interface

The `IBtDataLoader` interface allows for implementing custom data loading mechanisms:

```
interface IBtDataLoader {
    loadFinalHisBars(obj, stdCode, period, callback)
    loadRawHisBars(obj, stdCode, period, callback)
    loadAllAdjFactors(obj, callback)
    loadAdjFactors(obj, stdCode, callback)
    loadRawHisTicks(obj, stdCode, date, callback)
    isAutoTrans()
}
```

This interface is implemented by external data providers that need to feed data into the backtesting system.

Sources: [src/WtBtCore/HisDataReplayer.h:105-151]()

## Configuration Options

The HisDataReplayer is configured through a `WTSVariant` configuration object with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `mode` | Data storage mode ("storage"/"bin"/"wtp") |
| `path` | Base directory for data files |
| `cache_clear_days` | Number of days after which unused cache is cleared |
| `stime` | Start time for replay (YYYYMMDDHHMMSS format) |
| `etime` | End time for replay (YYYYMMDDHHMMSS format) |
| `tick` | Whether to enable tick replay (boolean) |
| `adjfactor` | Path to stock adjustment factors file |
| `basefiles.session` | Path to trading session configuration file |
| `basefiles.commodity` | Path to commodity configuration file |
| `basefiles.contract` | Path to contract configuration file |
| `basefiles.holiday` | Path to holidays configuration file |
| `basefiles.hot` | Path to hot contract rules file |
| `basefiles.second` | Path to second contract rules file |
| `align_by_section` | Whether to align resampled bars by section (boolean) |
| `adjust_flag` | Stock adjustment flags (bitmask) |

Sources: [src/WtBtCore/HisDataReplayer.cpp:169-298]()

## Stock Adjustment Factors

For stock data, the replayer supports price adjustments to account for dividends and splits:

```mermaid
graph TD
    subgraph "Adjustment Flow"
        AF["Adjustment Factors"]
        LD["Load Factors"]
        APPL["Apply to Historical Data"]
    end
    
    subgraph "Factor Sources"
        EL["External Loader"]
        FF["Factors File"]
    end
    
    subgraph "Adjustments Types"
        FW["Forward Adjustment"]
        BW["Backward Adjustment"]
    end
    
    EL -->|"loadStkAdjFactorsFromLoader()"| LD
    FF -->|"loadStkAdjFactorsFromFile()"| LD
    
    LD --> AF
    AF --> APPL
    APPL --> FW
    APPL --> BW
```

Sources: [src/WtBtCore/HisDataReplayer.cpp:300-403]()

## Integration with Backtesting Framework

The Historical Data Replayer is a key component of WonderTrader's backtesting framework. Here's how it integrates with other components:

```mermaid
graph TD
    subgraph "WtBtPorter API"
        IBTI["init_backtest()"]
        CBTI["config_backtest()"]
        RUNI["run_backtest()"]
    end
    
    subgraph "WtBtRunner"
        INIT["init()"]
        CFG["config()"]
        RUN["run()"]
        REG["register_sink()"]
    end
    
    subgraph "Strategy Mockers"
        CTM["CtaMocker"]
        HFTM["HftMocker"]
        SELM["SelMocker"]
    end
    
    subgraph "HisDataReplayer"
        PREP["prepare()"]
        RUNR["run()"]
        HANDLE["handle events"]
    end
    
    IBTI --> INIT
    CBTI --> CFG
    RUNI --> RUN
    
    RUN --> REG
    REG --> CTM
    REG --> HFTM
    REG --> SELM
    
    RUN --> PREP
    PREP --> RUNR
    
    RUNR --> HANDLE
    HANDLE --> CTM
    HANDLE --> HFTM
    HANDLE --> SELM
```

Sources: [src/WtBtPorter/WtBtPorter.cpp:114-126](), [src/WtBtPorter/WtBtRunner.cpp:267-316]()

## Usage Example

The typical usage flow of the Historical Data Replayer is:

1. Initialize the backtesting environment
2. Configure the data replayer
3. Create strategy mockers
4. Register mockers with the replayer
5. Set the time range and options
6. Run the backtest

Here's a simplified example of the API usage sequence:

```
// 1. Initialize
init_backtest("logcfg.prop", true, "outputs");

// 2. Configure
config_backtest("configbt.json", true);

// 3. Set time range (optional - can be in config)
set_time_range(20200101090000, 20201231150000);

// 4. Enable tick replay (optional)
enable_tick(true);

// 5. Create strategy mocker
uint32_t ctaId = init_cta_mocker("my_strategy", 1);

// 6. Run backtest
run_backtest(true, false);
```

Sources: [src/WtBtPorter/WtBtPorter.cpp:79-126]()

## Advanced Features

### Tick Simulation

When tick data is not available or tick replay is disabled, the replayer can simulate ticks from bar data:

```mermaid
flowchart TD
    start["simTicks()"]
    check["Check if tick simulation needed"]
    o["Generate OPEN price tick"]
    h["Generate HIGH price tick"]
    l["Generate LOW price tick"]
    c["Generate CLOSE price tick"]
    end["End tick simulation"]
    
    start --> check
    check -->|"Simulation needed"| o
    o --> h
    h --> l
    l --> c
    c --> end
    check -->|"No simulation needed"| end
```

The tick simulation process preserves price movement dynamics while allowing strategies designed for tick data to be tested on bar data.

Sources: [src/WtBtCore/HisDataReplayer.cpp:1222-1365]()

### Progress Reporting

The replayer provides progress monitoring and reporting through:

1. State notifications via the EventNotifier
2. Progress dumps to file for monitoring long backtests
3. Periodic logging of replay status

Sources: [src/WtBtCore/HisDataReplayer.cpp:516-589]()

## Limitations and Considerations

1. **Memory Usage**: The caching mechanism can consume significant memory with large datasets
2. **Simulation Accuracy**: Simulated ticks from bars lose the microstructure information present in real tick data
3. **Performance**: Tick-by-tick replay is significantly slower than bar-by-bar replay
4. **Data Requirements**: Different replay modes have different data requirements

## Conclusion

The Historical Data Replay system in WonderTrader provides a flexible framework for backtesting trading strategies with various levels of data granularity. By supporting multiple data sources, replay modes, and configuration options, it enables realistic simulation of market conditions for strategy validation.

---

# Page: Data Access Services

# Data Access Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IDataManager.h](src/Includes/IDataManager.h)
- [src/Includes/IDataReader.h](src/Includes/IDataReader.h)
- [src/Includes/IRdmDtReader.h](src/Includes/IRdmDtReader.h)
- [src/Includes/RiskMonDefs.h](src/Includes/RiskMonDefs.h)
- [src/Includes/WTSDataDef.hpp](src/Includes/WTSDataDef.hpp)
- [src/Includes/WTSRiskDef.hpp](src/Includes/WTSRiskDef.hpp)
- [src/Includes/WTSStruct.h](src/Includes/WTSStruct.h)
- [src/WtDataStorage/DataDefine.h](src/WtDataStorage/DataDefine.h)
- [src/WtDataStorage/WtDataReader.cpp](src/WtDataStorage/WtDataReader.cpp)
- [src/WtDataStorage/WtDataReader.h](src/WtDataStorage/WtDataReader.h)
- [src/WtDataStorage/WtDataWriter.cpp](src/WtDataStorage/WtDataWriter.cpp)
- [src/WtDataStorage/WtDataWriter.h](src/WtDataStorage/WtDataWriter.h)
- [src/WtDataStorage/WtRdmDtReader.cpp](src/WtDataStorage/WtRdmDtReader.cpp)
- [src/WtDataStorage/WtRdmDtReader.h](src/WtDataStorage/WtRdmDtReader.h)
- [src/WtDtServo/CMakeLists.txt](src/WtDtServo/CMakeLists.txt)
- [src/WtDtServo/ParserAdapter.cpp](src/WtDtServo/ParserAdapter.cpp)
- [src/WtDtServo/PorterDefs.h](src/WtDtServo/PorterDefs.h)
- [src/WtDtServo/WtDataManager.cpp](src/WtDtServo/WtDataManager.cpp)
- [src/WtDtServo/WtDataManager.h](src/WtDtServo/WtDataManager.h)
- [src/WtDtServo/WtDtRunner.cpp](src/WtDtServo/WtDtRunner.cpp)
- [src/WtDtServo/WtDtRunner.h](src/WtDtServo/WtDtRunner.h)
- [src/WtDtServo/WtDtServo.cpp](src/WtDtServo/WtDtServo.cpp)
- [src/WtDtServo/WtDtServo.h](src/WtDtServo/WtDtServo.h)
- [src/WtDtServo/WtDtServo.vcxproj](src/WtDtServo/WtDtServo.vcxproj)
- [src/WtDtServo/WtDtServo.vcxproj.filters](src/WtDtServo/WtDtServo.vcxproj.filters)

</details>



The Data Access Services in WonderTrader provide efficient mechanisms for accessing various types of market data, including ticks, bars (klines), order queues, order details, and transactions. These services support both real-time and historical data retrieval through different query methods (by date, time range, or count) and provide data subscription capabilities for real-time applications.

For information about data storage, see [Data Storage](#4.1), and for contract specifications and base market data, see [Contract and Base Data](#4.4).

## Architecture Overview

The Data Access Services operate through a layered architecture that efficiently handles various market data types:

```mermaid
graph TD
    subgraph "Client Layer"
        Client["Client Application"]
    end
    
    subgraph "API Layer"
        WtDtServo["WtDtServo API"]
    end
    
    subgraph "Service Layer"
        WtDtRunner["WtDtRunner"]
        WtDataManager["WtDataManager"]
    end
    
    subgraph "Data Access Layer"
        WtDataReader["WtDataReader"]
        WtRdmDtReader["WtRdmDtReader"]
    end
    
    subgraph "Storage Layer"
        RealTimeData["Real-Time Data"]
        HistoricalData["Historical Data"]
    end
    
    Client --> WtDtServo
    WtDtServo --> WtDtRunner
    WtDtRunner --> WtDataManager
    WtDataManager --> WtDataReader
    WtDataManager --> WtRdmDtReader
    WtDataReader --> HistoricalData
    WtRdmDtReader --> RealTimeData
    WtRdmDtReader --> HistoricalData
```

Sources: [src/WtDtServo/WtDtServo.h](), [src/WtDtServo/WtDtRunner.h](), [src/WtDtServo/WtDataManager.h](), [src/WtDataStorage/WtRdmDtReader.h](), [src/WtDataStorage/WtDataReader.h]()

## Data Types and Structures

The system handles several types of market data structures:

```mermaid
graph LR
    subgraph "Market Data"
        TickData["Tick Data"]
        BarData["Bar/Kline Data"]
        OrdQueData["Order Queue Data"]
        OrdDtlData["Order Detail Data"]
        TransData["Transaction Data"]
    end
    
    subgraph "Data Structures"
        TickData --> WTSTickData["WTSTickData/WTSTickStruct"]
        TickData --> WTSTickSlice["WTSTickSlice"]
        
        BarData --> WTSBarStruct["WTSBarStruct"]
        BarData --> WTSKlineSlice["WTSKlineSlice"]
        
        OrdQueData --> WTSOrdQueData["WTSOrdQueData/WTSOrdQueStruct"]
        OrdQueData --> WTSOrdQueSlice["WTSOrdQueSlice"]
        
        OrdDtlData --> WTSOrdDtlData["WTSOrdDtlData/WTSOrdDtlStruct"]
        OrdDtlData --> WTSOrdDtlSlice["WTSOrdDtlSlice"]
        
        TransData --> WTSTransData["WTSTransData/WTSTransStruct"]
        TransData --> WTSTransSlice["WTSTransSlice"]
    end
```

Sources: [src/Includes/WTSDataDef.hpp](), [src/Includes/WTSStruct.h]()

### Slice Objects

WonderTrader uses "Slice" objects to represent sets of market data. Each slice type holds data structures of its corresponding market data type and provides methods to access them:

| Slice Type | Description | Contents |
|------------|-------------|----------|
| `WTSTickSlice` | Collection of tick data | `WTSTickStruct` objects |
| `WTSKlineSlice` | Collection of bar/kline data | `WTSBarStruct` objects |
| `WTSOrdQueSlice` | Collection of order queue data | `WTSOrdQueStruct` objects |
| `WTSOrdDtlSlice` | Collection of order detail data | `WTSOrdDtlStruct` objects |
| `WTSTransSlice` | Collection of transaction data | `WTSTransStruct` objects |

Sources: [src/Includes/WTSDataDef.hpp:195-434]()

## Core Components

### WtDtServo

`WtDtServo` acts as the primary API layer, exposing the data access functionality to client applications. It provides functions for retrieving market data and for subscribing to real-time updates.

Key methods:
- `get_bars_by_range`, `get_ticks_by_range`: Query data by time range
- `get_bars_by_date`, `get_ticks_by_date`: Query data by specific date
- `get_bars_by_count`, `get_ticks_by_count`: Query recent data by count
- `subscribe_tick`, `subscribe_bar`: Subscribe to real-time updates

Sources: [src/WtDtServo/WtDtServo.cpp:74-240](), [src/WtDtServo/WtDtServo.h:19-41]()

### WtDtRunner

`WtDtRunner` manages the data service lifecycle and coordinates data operations. It initializes the system components, provides methods for data queries, and manages subscriptions.

Key methods:
- `initialize`: Sets up the data service system
- `get_bars_by_range`, `get_ticks_by_range`: Access data by time range 
- `get_bars_by_date`, `get_ticks_by_date`: Access data by date
- `get_bars_by_count`, `get_ticks_by_count`: Access recent data by count
- `sub_tick`, `sub_bar`: Handle subscriptions to market data

Sources: [src/WtDtServo/WtDtRunner.cpp:46-653](), [src/WtDtServo/WtDtRunner.h:33-62]()

### WtDataManager

`WtDataManager` acts as a central coordinator for data operations. It handles data queries, manages caching, and coordinates between different data readers.

Key methods:
- `get_tick_slices_by_range`, `get_kline_slice_by_range`: Get data slices by time range
- `get_tick_slice_by_date`, `get_kline_slice_by_date`: Get data slices by date
- `get_tick_slice_by_count`, `get_kline_slice_by_count`: Get recent data slices by count
- `update_bars`: Update bar data with new ticks

Sources: [src/WtDtServo/WtDataManager.cpp:28-596](), [src/WtDtServo/WtDataManager.h:35-119]()

### Data Reader Components

WonderTrader implements two primary data reader components:

#### WtRdmDtReader

`WtRdmDtReader` (Random Data Reader) provides flexible access to both real-time and historical data with random access capabilities. It supports tick, bar, order queue, order detail, and transaction data.

Key methods:
- `readTickSliceByDate`: Read tick data for a specific date
- `readTickSliceByRange`: Read tick data within a time range
- `readOrdQueSliceByRange`: Read order queue data within a time range
- `readOrdDtlSliceByRange`: Read order detail data within a time range
- `readTransSliceByRange`: Read transaction data within a time range

Sources: [src/WtDataStorage/WtRdmDtReader.cpp:54-603](), [src/WtDataStorage/WtRdmDtReader.h:28-224]()

#### WtDataReader

`WtDataReader` provides methods for reading historical market data. It has specialized functions for retrieving different types of market data with various filtering options.

Key methods:
- `readTickSlice`: Read a slice of tick data
- `readOrdQueSlice`: Read a slice of order queue data
- `readOrdDtlSlice`: Read a slice of order detail data
- `readTransSlice`: Read a slice of transaction data

Sources: [src/WtDataStorage/WtDataReader.cpp:139-1170](), [src/WtDataStorage/WtDataReader.h:16-271]()

## Data Access Operations

### Reading Market Data

The Data Access Services provide multiple ways to retrieve market data:

#### By Time Range

Time range queries allow retrieving data between two specific timestamps:

```cpp
// Get bar data within a time range (YYYYMMDDHHMMSS format)
WTSKlineSlice* bars = wtDtRunner.get_bars_by_range("SHFE.au.HOT", "m1", 20210101090000, 20210101150000);

// Get tick data within a time range
WTSTickSlice* ticks = wtDtRunner.get_ticks_by_range("SHFE.au.HOT", 20210101090000, 20210101150000);
```

Sources: [src/WtDtServo/WtDtRunner.cpp:204-302](), [src/WtDtServo/WtDtServo.cpp:75-137]()

#### By Date

Date-specific queries retrieve all data for a particular trading day:

```cpp
// Get bar data for a specific date (YYYYMMDD format)
WTSKlineSlice* bars = wtDtRunner.get_bars_by_date("SHFE.au.HOT", "m1", 20210101);

// Get tick data for a specific date
WTSTickSlice* ticks = wtDtRunner.get_ticks_by_date("SHFE.au.HOT", 20210101);

// Get second-level bars for a specific date
WTSKlineSlice* sbars = wtDtRunner.get_sbars_by_date("SHFE.au.HOT", 30, 20210101); // 30-second bars
```

Sources: [src/WtDtServo/WtDtRunner.cpp:244-311](), [src/WtDtServo/WtDtServo.cpp:95-225]()

#### By Count

Count-based queries retrieve a specific number of the most recent data points:

```cpp
// Get the most recent 100 bars
WTSKlineSlice* bars = wtDtRunner.get_bars_by_count("SHFE.au.HOT", "m1", 100, 0);

// Get the most recent 1000 ticks
WTSTickSlice* ticks = wtDtRunner.get_ticks_by_count("SHFE.au.HOT", 1000, 0);
```

Sources: [src/WtDtServo/WtDtRunner.cpp:313-366](), [src/WtDtServo/WtDtServo.cpp:139-180]()

### Working with Data Slices

After retrieving data slices, you can access individual data points and process them:

```cpp
if (barSlice) {
    // Process bar data
    for (int32_t i = 0; i < barSlice->size(); i++) {
        const WTSBarStruct* bar = barSlice->at(i);
        // Access bar properties: bar->open, bar->high, bar->low, bar->close, etc.
    }
    
    // Extract specific data fields into arrays
    WTSValueArray* closeArray = barSlice->extractData(KFT_CLOSE);
    
    // Find min/max values in range
    double maxPrice = barSlice->maxprice(0, 10);
    double minPrice = barSlice->minprice(0, 10);
    
    // Remember to release the slice when done
    barSlice->release();
}
```

Sources: [src/Includes/WTSDataDef.hpp:202-432]()

### Data Subscriptions

For real-time applications, WonderTrader provides subscription capabilities:

```cpp
// Subscribe to tick data
wtDtRunner.sub_tick("SHFE.au.HOT", true);

// Subscribe to bar data
wtDtRunner.sub_bar("SHFE.au.HOT", "m1");
```

When subscribed, you can receive real-time updates through callback functions:

```cpp
// Callback for tick data
void on_tick(const char* stdCode, WTSTickStruct* tick) {
    // Process real-time tick data
}

// Callback for bar data
void on_bar(const char* stdCode, const char* period, WTSBarStruct* bar) {
    // Process real-time bar data
}

// Initialize with callbacks
initialize(cfgFile, true, logCfg, on_tick, on_bar);
```

Sources: [src/WtDtServo/WtDtRunner.cpp:567-645](), [src/WtDtServo/WtDtServo.cpp:227-240]()

## Data Flow Diagram

The following diagram illustrates how data flows through the different components of the Data Access Services:

```mermaid
sequenceDiagram
    participant Client as Client Application
    participant API as WtDtServo API
    participant Runner as WtDtRunner
    participant Manager as WtDataManager
    participant Reader as WtRdmDtReader
    participant Storage as Data Storage

    Client->>API: get_bars_by_range()
    API->>Runner: get_bars_by_range()
    Runner->>Manager: get_kline_slice_by_range()
    
    alt Cache Hit
        Manager->>Manager: Retrieve from cache
    else Cache Miss
        Manager->>Reader: readKlineSliceByRange()
        Reader->>Storage: Read data files
        Storage-->>Reader: Raw data
        Reader-->>Manager: Format and return slice
        Manager->>Manager: Cache slice
    end
    
    Manager-->>Runner: Return kline slice
    Runner-->>API: Return kline slice
    API-->>Client: Return bar data
```

Sources: [src/WtDtServo/WtDtServo.cpp:75-94](), [src/WtDtServo/WtDtRunner.cpp:204-241](), [src/WtDtServo/WtDataManager.cpp:199-286](), [src/WtDataStorage/WtRdmDtReader.cpp:363-603]()

## Error Handling

The Data Access Services include robust error handling:

1. All data retrieval methods return `NULL` if data is not available 
2. Methods check for invalid inputs and handle them gracefully
3. Range checks are applied when accessing data within slices
4. Resources are properly managed with memory cleanup

```cpp
// Example of proper error handling
WTSKlineSlice* barSlice = wtDtRunner.get_bars_by_range("SHFE.au.HOT", "m1", startTime, endTime);
if (barSlice) {
    // Process data
    // ...
    
    // Clean up
    barSlice->release();
} else {
    // Handle error - data not available
}
```

Sources: [src/WtDataStorage/WtDataReader.cpp:292-417](), [src/WtDtServo/WtDtRunner.cpp:204-241]()

## Summary

The Data Access Services in WonderTrader provide a comprehensive framework for accessing and managing market data. The layered architecture, with specialized components for different types of data access, ensures efficient and flexible data retrieval. The system supports various market data types, different query methods, and real-time data subscriptions, making it suitable for a wide range of trading applications.

Key features:
- Support for multiple market data types (ticks, bars, order queues, order details, transactions)
- Flexible query methods (by range, date, count)
- Real-time data subscription capabilities
- Efficient caching mechanisms
- Comprehensive error handling

Sources: [src/WtDtServo/WtDtRunner.h](), [src/WtDtServo/WtDataManager.h](), [src/WtDataStorage/WtRdmDtReader.h](), [src/WtDataStorage/WtDataReader.h](), [src/Includes/WTSDataDef.hpp]()

---

# Page: Contract and Base Data

# Contract and Base Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CTPLoader/CTPLoader.cpp](src/CTPLoader/CTPLoader.cpp)
- [src/CTPLoader/TraderSpi.cpp](src/CTPLoader/TraderSpi.cpp)
- [src/CTPOptLoader/CTPOptLoader.cpp](src/CTPOptLoader/CTPOptLoader.cpp)
- [src/CTPOptLoader/TraderSpi.cpp](src/CTPOptLoader/TraderSpi.cpp)
- [src/Includes/IBaseDataMgr.h](src/Includes/IBaseDataMgr.h)
- [src/Includes/WTSCollection.hpp](src/Includes/WTSCollection.hpp)
- [src/Includes/WTSContractInfo.hpp](src/Includes/WTSContractInfo.hpp)
- [src/Includes/WTSError.hpp](src/Includes/WTSError.hpp)
- [src/Includes/WTSTypes.h](src/Includes/WTSTypes.h)
- [src/Includes/WTSVariant.hpp](src/Includes/WTSVariant.hpp)
- [src/LoaderRunner/CMakeLists.txt](src/LoaderRunner/CMakeLists.txt)
- [src/LoaderRunner/LoaderRunner.cpp](src/LoaderRunner/LoaderRunner.cpp)
- [src/LoaderRunner/LoaderRunner.vcxproj](src/LoaderRunner/LoaderRunner.vcxproj)
- [src/LoaderRunner/LoaderRunner.vcxproj.filters](src/LoaderRunner/LoaderRunner.vcxproj.filters)
- [src/Share/CodeHelper.hpp](src/Share/CodeHelper.hpp)
- [src/Share/IniHelper.hpp](src/Share/IniHelper.hpp)
- [src/Share/StrUtil.hpp](src/Share/StrUtil.hpp)
- [src/Share/charconv.hpp](src/Share/charconv.hpp)
- [src/Share/cppcli.hpp](src/Share/cppcli.hpp)
- [src/TestUnits/test_codehelper.cpp](src/TestUnits/test_codehelper.cpp)
- [src/WTSTools/CsvHelper.cpp](src/WTSTools/CsvHelper.cpp)
- [src/WTSTools/CsvHelper.h](src/WTSTools/CsvHelper.h)
- [src/WTSTools/WTSBaseDataMgr.cpp](src/WTSTools/WTSBaseDataMgr.cpp)
- [src/WTSTools/WTSBaseDataMgr.h](src/WTSTools/WTSBaseDataMgr.h)

</details>



This page documents WonderTrader's contract and base data management system, which is responsible for handling trading contract specifications, commodity definitions, trading sessions, and related information. This foundational component provides the core reference data needed by the trading engine, backtesting systems, and other components.

For information about historical market data storage and access, see [Data Storage](#4.1) and [Data Access Services](#4.3).

## Overview

The contract and base data management system in WonderTrader provides a centralized repository for all static reference data needed for trading operations. This includes:

1. **Contract specifications** - Details about individual tradable instruments like futures, options, and stocks
2. **Commodity definitions** - Product-level information shared by similar contracts
3. **Trading sessions** - Trading time templates applied to instruments
4. **Trading calendars** - Holiday and trading day information 

This data serves as the foundation for the entire trading platform, providing essential information for order management, risk calculation, and position handling.

```mermaid
graph TD
    subgraph "Base Data Management"
        BaseDataMgr["WTSBaseDataMgr"]
        CodeHelper["CodeHelper"]
        ConfigFiles["Configuration Files"]
    end
    
    subgraph "Base Data Classes"
        Contract["WTSContractInfo"]
        Commodity["WTSCommodityInfo"]
        Session["WTSSessionInfo"]
    end
    
    subgraph "Data Loading"
        CTPLoader["CTPLoader/CTPOptLoader"]
        CsvReader["CsvHelper"]
    end
    
    CTPLoader --> ConfigFiles
    CsvReader --> ConfigFiles
    ConfigFiles --> BaseDataMgr
    BaseDataMgr --> Contract
    BaseDataMgr --> Commodity
    BaseDataMgr --> Session
    Commodity --> Contract
    Session --> Commodity
    
    BaseDataMgr -.-> CodeHelper
    
    subgraph "System Components"
        TradingEngine["Trading Engine"]
        BacktestEngine["Backtesting Engine"]
        DataServices["Data Services"]
    end
    
    BaseDataMgr --> TradingEngine
    BaseDataMgr --> BacktestEngine
    BaseDataMgr --> DataServices
```

Sources: [src/WTSTools/WTSBaseDataMgr.h:28-79](), [src/WTSTools/WTSBaseDataMgr.cpp:10-874](), [src/Share/CodeHelper.hpp:33-658]()

## Data Model

WonderTrader defines a hierarchical structure for contract-related data:

1. **Sessions** define trading times and are referenced by commodities
2. **Commodities** define product-level properties and are referenced by contracts
3. **Contracts** represent individual tradable instruments

### WTSSessionInfo

`WTSSessionInfo` represents a trading session template that defines when trading can occur, including regular trading hours and auction periods. Multiple commodities can share the same session template.

### WTSCommodityInfo

`WTSCommodityInfo` represents a product category like "crude oil futures" or "equity stocks" and contains shared attributes for all contracts of the same type.

### WTSContractInfo

`WTSContractInfo` represents a specific tradable instrument (e.g., a specific futures contract with a delivery month) and contains contract-specific details.

```mermaid
classDiagram
    class WTSObject {
        +retain()
        +release()
    }
    
    class WTSSessionInfo {
        -string m_strID
        -string m_strName
        -int32_t m_nOffsetMins
        -vector~TradingSection~ m_vecSections
        -vector~TradingSection~ m_vecAuctions
        +addTradingSection(uint32_t from, uint32_t to)
        +addAuctionTime(uint32_t from, uint32_t to)
        +getOpenTime()
        +getCloseTime()
        +getTradingSections()
        +getAuctionSections()
    }
    
    class WTSCommodityInfo {
        -string m_strName
        -string m_strExchg
        -string m_strProduct
        -string m_strSession
        -string m_strTrdTpl
        -double m_dPriceTick
        -uint32_t m_uVolScale
        -CoverMode m_coverMode
        -PriceMode m_priceMode
        -ContractCategory m_ccCategory
        +getName()
        +getExchg()
        +getProduct()
        +getSession()
        +getPriceTick()
        +getVolScale()
        +getCoverMode()
        +getPriceMode()
        +getCategoty()
    }
    
    class WTSContractInfo {
        -string m_strCode
        -string m_strExchg
        -string m_strName
        -string m_strProduct
        -uint32_t m_maxMktQty
        -uint32_t m_maxLmtQty
        -uint32_t m_openDate
        -uint32_t m_expireDate
        -double m_lMarginRatio
        -double m_sMarginRatio
        -WTSCommodityInfo* m_commInfo
        +getCode()
        +getExchg()
        +getName()
        +getProduct()
        +getOpenDate()
        +getExpireDate()
        +getLongMarginRatio()
        +getShortMarginRatio()
        +getCommInfo()
    }
    
    WTSObject <|-- WTSSessionInfo
    WTSObject <|-- WTSCommodityInfo
    WTSObject <|-- WTSContractInfo
    WTSCommodityInfo --> WTSSessionInfo : references
    WTSContractInfo --> WTSCommodityInfo : references
```

Sources: [src/Includes/WTSContractInfo.hpp:20-350](), [src/Includes/WTSTypes.h:18-39]()

### Key Properties

#### Contract Categories

Contracts are categorized by type:

```
CC_Stock       - Stocks
CC_Future      - Futures
CC_FutOption   - Futures options
CC_SpotOption  - Spot options
CC_ETFOption   - ETF options
CC_DC_Spot     - Digital currency spot
CC_DC_Swap     - Digital currency swap
CC_DC_Future   - Digital currency futures
CC_DC_Margin   - Digital currency margin
CC_DC_Option   - Digital currency options
CC_UserIndex   - User-defined indices
```

Sources: [src/Includes/WTSTypes.h:20-38]()

#### Cover Modes

Cover modes define position closing behavior:

```
CM_OpenCover    - Simple open and close operations
CM_CoverToday   - Distinguishes between closing today's positions and older positions
CM_UNFINISHED   - Close unfinished positions
```

Sources: [src/Includes/WTSTypes.h:52-59]()

#### Price Modes

Price modes define allowable order types:

```
PM_Both       - Both market and limit orders allowed
PM_Limit      - Only limit orders allowed
PM_Market     - Only market orders allowed
```

Sources: [src/Includes/WTSTypes.h:75-81]()

## Base Data Management

`WTSBaseDataMgr` is the central class for managing contract and base data. It provides methods to access session information, commodity information, contract specifications, and trading calendar data.

### Configuration Files

The base data manager loads data from several JSON configuration files:

1. **sessions.json** - Defines trading time templates
2. **commodities.json** - Defines commodity/product specifications
3. **contracts.json** - Defines individual contract specifications
4. **holidays.json** - Defines trading holidays by calendar template

```mermaid
graph LR
    subgraph "Configuration Files"
        Sessions["sessions.json"]
        Commodities["commodities.json"]
        Contracts["contracts.json"]
        Holidays["holidays.json"]
    end
    
    subgraph "WTSBaseDataMgr"
        loadSessions["loadSessions()"]
        loadCommodities["loadCommodities()"]
        loadContracts["loadContracts()"]
        loadHolidays["loadHolidays()"]
        
        m_mapSessions["m_mapSessions"]
        m_mapCommodities["m_mapCommodities"]
        m_mapContracts["m_mapContracts"]
        m_mapExchgContract["m_mapExchgContract"]
        m_mapTradingDay["m_mapTradingDay"]
    end
    
    Sessions --> loadSessions
    Commodities --> loadCommodities
    Contracts --> loadContracts
    Holidays --> loadHolidays
    
    loadSessions --> m_mapSessions
    loadCommodities --> m_mapCommodities
    loadContracts --> m_mapContracts
    loadContracts --> m_mapExchgContract
    loadHolidays --> m_mapTradingDay
```

Sources: [src/WTSTools/WTSBaseDataMgr.cpp:283-589]()

### Data Retrieval Methods

`WTSBaseDataMgr` provides various methods to access contract and base data:

- `getCommodity` - Get commodity information by ID or exchange/product
- `getContract` - Get contract specification by code/exchange
- `getSession` - Get session template by ID
- `getSessionByCode` - Get session template associated with a contract
- `isHoliday` - Check if a date is a holiday for a given product
- `calcTradingDate` - Calculate trading date based on calendar time
- `getBoundaryTime` - Get session boundary times

Source: [src/WTSTools/WTSBaseDataMgr.cpp:63-240]()

### Sessions and Trading Calendar

WonderTrader supports complex trading session rules, including:

- Sessions with multiple trading periods during the day
- Sessions spanning across midnight
- Time zone offsets for sessions
- Holiday calendars for trading date calculations

```mermaid
graph TD
    subgraph "Trading Calendar Components"
        Sessions["Trading Sessions"]
        Holidays["Holiday Calendar"]
        DateCalculation["Trading Date Calculation"]
    end
    
    subgraph "Session Features"
        TradingSections["Trading Sections"]
        AuctionSections["Auction Sections"]
        Offsets["Time Zone Offsets"]
    end
    
    subgraph "Calendar Operations"
        CalcTradingDate["Calculate Trading Date"]
        GetBoundaryTime["Get Session Boundaries"]
        IsTradingDate["Check Trading Date"]
    end
    
    Sessions --> TradingSections
    Sessions --> AuctionSections
    Sessions --> Offsets
    
    Holidays --> DateCalculation
    Sessions --> DateCalculation
    
    DateCalculation --> CalcTradingDate
    DateCalculation --> GetBoundaryTime
    DateCalculation --> IsTradingDate
```

Sources: [src/WTSTools/WTSBaseDataMgr.cpp:591-840]()

## Contract Code Handling

WonderTrader uses a standardized code format for contracts across different markets. The `CodeHelper` class provides utilities for working with contract codes.

### Standard Code Format

WonderTrader uses a standard 3-part code format for contracts:

```
<EXCHANGE>.<PRODUCT>.<CODE>
```

Examples:
- `CFFEX.IF.2112` - China Financial Futures Exchange, IF index futures, December 2021 contract
- `SSE.STK.600000` - Shanghai Stock Exchange, Stock product, stock code 600000
- `SHFE.cu.2201` - Shanghai Futures Exchange, copper futures, January 2022 contract

For options, a 4-part code format is used:

```
<EXCHANGE>.<PRODUCT>.<OPTION_TYPE>.<STRIKE_PRICE>
```

Example:
- `CFFEX.IO2007.C.4000` - China Financial Futures Exchange, IO options, July 2020, Call option with strike price 4000

### CodeHelper Functionality

The `CodeHelper` class provides several key functions:

1. **Code Format Conversion** - Convert between exchange-specific raw codes and standardized codes
2. **Code Information Extraction** - Extract components from standardized codes
3. **Special Code Handling** - Handle special code types like HOT (main contract) and 2ND (second main contract)
4. **Adjusted Price Codes** - Process codes for forward/backward adjusted price series

```mermaid
graph TD
    subgraph "Code Transformation"
        RawToStd["Raw Code ➡️ Standard Code"]
        StdToRaw["Standard Code ➡️ Raw Code"]
        SpecialCodes["Special Code Generation"]
    end
    
    subgraph "Raw Code Types"
        RawFutCode["Raw Futures Code (ag2201)"]
        RawOptCode["Raw Option Code (IO2007-C-4000)"]
        RawStockCode["Raw Stock Code (600000)"]
    end
    
    subgraph "Standard Code Types"
        StdFutCode["Standard Futures Code (SHFE.ag.2201)"]
        StdOptCode["Standard Option Code (CFFEX.IO2007.C.4000)"]
        StdStockCode["Standard Stock Code (SSE.STK.600000)"]
        HotCode["Hot Contract Code (SHFE.ag.HOT)"]
        AdjCode["Adjusted Price Code (SSE.STK.600000-)"]
    end
    
    RawFutCode --> |rawMonthCodeToStdCode| RawToStd
    RawOptCode --> |rawFutOptCodeToStdCode| RawToStd
    RawStockCode --> |rawFlatCodeToStdCode| RawToStd
    
    RawToStd --> StdFutCode
    RawToStd --> StdOptCode
    RawToStd --> StdStockCode
    
    StdFutCode --> |stdCodeToStdHotCode| SpecialCodes
    StdFutCode --> |stdCodeToStd2ndCode| SpecialCodes
    StdStockCode --> |+ suffix| AdjCode
    
    SpecialCodes --> HotCode
    
    StdOptCode --> |stdFutOptCodeToRawCode| StdToRaw
    StdToRaw --> RawOptCode
```

Sources: [src/Share/CodeHelper.hpp:21-658](), [src/TestUnits/test_codehelper.cpp:4-150]()

## Data Loading Tools

WonderTrader provides tools for loading and updating contract data from external sources. Two main loaders are provided:

1. **CTPLoader** - Loads futures and options data from the CTP trading API
2. **CTPOptLoader** - Loads stock options data from the CTP options trading API

### LoaderRunner

`LoaderRunner` is a utility application that runs the data loaders to fetch and update contract data. It can be configured to use different loaders and configuration files.

### Data Loading Process

```mermaid
sequenceDiagram
    participant Runner as LoaderRunner
    participant Loader as CTPLoader
    participant API as CTP API
    participant Spi as TraderSpi
    participant JSON as JSON Files
    
    Runner->>Loader: run(configFile)
    Loader->>API: Initialize API
    Loader->>API: RegisterSpi(TraderSpi)
    Loader->>API: Connect to server
    API->>Spi: OnFrontConnected
    Spi->>API: ReqAuth
    API->>Spi: OnRspAuthenticate
    Spi->>API: ReqUserLogin
    API->>Spi: OnRspUserLogin
    Spi->>API: LoadFromJson
    Spi->>API: ReqQryInstrument
    API->>Spi: OnRspQryInstrument (multiple)
    Note over Spi: Process contract info
    Spi->>JSON: DumpToJson
    Note over JSON: Save commodities.json and contracts.json
```

Sources: [src/CTPLoader/CTPLoader.cpp:65-263](), [src/CTPLoader/TraderSpi.cpp:107-576]()

## Sample Configuration

### Sessions Configuration Example

```json
{
  "ALLDAY": {
    "name": "Full day session",
    "offset": 0,
    "sections": [
      {"from": 0, "to": 2359}
    ]
  },
  "SZSE": {
    "name": "Shenzhen Stock Exchange",
    "offset": 0,
    "sections": [
      {"from": 930, "to": 1130},
      {"from": 1300, "to": 1500}
    ],
    "auction": {
      "from": 915, "to": 925
    }
  }
}
```

### Commodities Configuration Example

```json
{
  "SHFE": {
    "au": {
      "name": "Gold",
      "session": "SHFE01",
      "holiday": "CHINA",
      "covermode": 1,
      "pricemode": 1,
      "category": 1,
      "precision": 2,
      "pricetick": 0.05,
      "volscale": 1000
    }
  },
  "SSE": {
    "STK": {
      "name": "Stock",
      "session": "SZSE",
      "holiday": "CHINA",
      "covermode": 0,
      "pricemode": 0,
      "category": 0,
      "precision": 2,
      "pricetick": 0.01,
      "volscale": 1
    }
  }
}
```

### Contracts Configuration Example

```json
{
  "SHFE": {
    "au2112": {
      "name": "Gold Dec 2021",
      "code": "au2112",
      "exchg": "SHFE",
      "product": "au",
      "maxlimitqty": 500,
      "maxmarketqty": 500,
      "minlimitqty": 1,
      "minmarketqty": 1,
      "opendate": 20210101,
      "expiredate": 20211215,
      "longmarginratio": 0.08,
      "shortmarginratio": 0.08
    }
  },
  "SSE": {
    "600000": {
      "name": "PuFa Bank",
      "code": "600000",
      "exchg": "SSE",
      "product": "STK",
      "maxlimitqty": 1000000,
      "maxmarketqty": 1000000,
      "minlimitqty": 100,
      "minmarketqty": 100
    }
  }
}
```

## Integration with Other WonderTrader Components

The contract and base data management system is a foundational component that interfaces with many other parts of WonderTrader:

1. **Trading Engine** - Uses contract data for order validation, risk control, and position management
2. **Backtesting System** - Uses contract data for historical simulations
3. **Data Services** - Uses contract data to organize and retrieve market data
4. **Data Storage** - Relates stored data with contract specifications
5. **Risk Management** - Uses contract data to calculate margin requirements and position limits
6. **Trading Adapters** - Maps between WonderTrader's standard contract representation and exchange-specific formats

Sources: [src/WTSTools/WTSBaseDataMgr.cpp:33-62](), [src/WTSTools/WTSBaseDataMgr.h:28-79]()

---

# Page: Execution System

# Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ExecuteDefs.h](src/Includes/ExecuteDefs.h)
- [src/Includes/ITraderApi.h](src/Includes/ITraderApi.h)
- [src/Includes/WTSTradeDef.hpp](src/Includes/WTSTradeDef.hpp)
- [src/TraderCTP/TraderCTP.cpp](src/TraderCTP/TraderCTP.cpp)
- [src/TraderCTP/TraderCTP.h](src/TraderCTP/TraderCTP.h)
- [src/TraderCTPMini/TraderCTPMini.cpp](src/TraderCTPMini/TraderCTPMini.cpp)
- [src/TraderCTPOpt/TraderCTPOpt.cpp](src/TraderCTPOpt/TraderCTPOpt.cpp)
- [src/TraderDumper/TraderAdapter.cpp](src/TraderDumper/TraderAdapter.cpp)
- [src/TraderDumper/TraderAdapter.h](src/TraderDumper/TraderAdapter.h)
- [src/TraderFemas/TraderFemas.cpp](src/TraderFemas/TraderFemas.cpp)
- [src/WtCore/TraderAdapter.cpp](src/WtCore/TraderAdapter.cpp)
- [src/WtCore/TraderAdapter.h](src/WtCore/TraderAdapter.h)
- [src/WtCore/WtDiffExecuter.cpp](src/WtCore/WtDiffExecuter.cpp)
- [src/WtCore/WtDiffExecuter.h](src/WtCore/WtDiffExecuter.h)
- [src/WtCore/WtExecuterFactory.cpp](src/WtCore/WtExecuterFactory.cpp)
- [src/WtCore/WtExecuterFactory.h](src/WtCore/WtExecuterFactory.h)
- [src/WtCore/WtLocalExecuter.cpp](src/WtCore/WtLocalExecuter.cpp)
- [src/WtCore/WtLocalExecuter.h](src/WtCore/WtLocalExecuter.h)
- [src/WtExeFact/WtDiffMinImpactExeUnit.cpp](src/WtExeFact/WtDiffMinImpactExeUnit.cpp)
- [src/WtExeFact/WtDiffMinImpactExeUnit.h](src/WtExeFact/WtDiffMinImpactExeUnit.h)
- [src/WtExeFact/WtMinImpactExeUnit.cpp](src/WtExeFact/WtMinImpactExeUnit.cpp)
- [src/WtExeFact/WtMinImpactExeUnit.h](src/WtExeFact/WtMinImpactExeUnit.h)
- [src/WtUftCore/TraderAdapter.cpp](src/WtUftCore/TraderAdapter.cpp)
- [src/WtUftCore/TraderAdapter.h](src/WtUftCore/TraderAdapter.h)

</details>



The Execution System in WonderTrader is responsible for translating strategy-generated position targets into actual orders that are sent to trading platforms. It manages the entire order execution process including risk control, handling of orders and trades, and monitoring of position changes. This page documents the architecture and components of the execution system, how orders flow through the system, and the various execution strategies available.

For information about trading strategy engines that generate position targets, see [Trading Engines](#2).

## Architecture Overview

The Execution System consists of three main layers:

1. **Trader Adapter Layer**: Interfaces with trading platforms
2. **Executer Layer**: Manages execution units and provides execution context
3. **Execution Unit Layer**: Implements specific execution strategies

```mermaid
graph TD
    subgraph "Strategy Layer (External)"
        Strategy["Trading Strategy"]
    end

    subgraph "Execution System"
        subgraph "Executer Layer"
            WtLocalExecuter["WtLocalExecuter"]
            WtDiffExecuter["WtDiffExecuter"]
        end

        subgraph "Execution Unit Layer"
            WtMinImpactExeUnit["WtMinImpactExeUnit"]
            WtDiffMinImpactExeUnit["WtDiffMinImpactExeUnit"]
        end

        subgraph "Trader Adapter Layer"
            TraderAdapter["TraderAdapter"]
            TraderCTP["TraderCTP"]
            TraderCTPMini["TraderCTPMini"]
            TraderCTPOpt["TraderCTPOpt"]
            TraderFemas["TraderFemas"]
        end
    end

    subgraph "Trading Platform Layer (External)"
        Platform["Trading Platform (CTP/FEMAS/etc.)"]
    end

    Strategy -- "Target Positions" --> WtLocalExecuter
    Strategy -- "Position Differences" --> WtDiffExecuter
    
    WtLocalExecuter --> WtMinImpactExeUnit
    WtDiffExecuter --> WtDiffMinImpactExeUnit
    
    WtMinImpactExeUnit -- "Orders" --> TraderAdapter
    WtDiffMinImpactExeUnit -- "Orders" --> TraderAdapter
    
    TraderAdapter -.- TraderCTP
    TraderAdapter -.- TraderCTPMini
    TraderAdapter -.- TraderCTPOpt
    TraderAdapter -.- TraderFemas
    
    TraderCTP -- "API Calls" --> Platform
    TraderCTPMini -- "API Calls" --> Platform
    TraderCTPOpt -- "API Calls" --> Platform
    TraderFemas -- "API Calls" --> Platform

    Platform -- "Order/Trade Feedback" -.-> TraderAdapter
    TraderAdapter -- "Notifications" -.-> WtMinImpactExeUnit
    TraderAdapter -- "Notifications" -.-> WtDiffMinImpactExeUnit
```

Sources: [src/WtCore/TraderAdapter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp), [src/WtCore/WtLocalExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtCore/WtDiffExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtDiffExecuter.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp)

## Order Execution Workflow

The following diagram illustrates the flow of a trade through the execution system:

```mermaid
sequenceDiagram
    participant Strategy as Strategy
    participant Executer as WtLocalExecuter
    participant ExeUnit as WtMinImpactExeUnit
    participant TrAdapter as TraderAdapter
    participant Platform as Trading Platform

    Strategy->>Executer: set_position(code, target)
    Executer->>Executer: Scale target position
    Executer->>ExeUnit: set_position(code, scaled_target)
    
    ExeUnit->>ExeUnit: Calculate difference from current position
    ExeUnit->>ExeUnit: Determine execution parameters
    Note over ExeUnit: Consider market impact, price mode, order size
    
    ExeUnit->>TrAdapter: buy/sell(code, price, qty)
    TrAdapter->>TrAdapter: Generate local order ID
    TrAdapter->>TrAdapter: Apply risk control checks
    TrAdapter->>TrAdapter: Prepare entrust object
    
    TrAdapter->>Platform: orderInsert(entrust)
    Platform-->>TrAdapter: Order feedback
    TrAdapter-->>ExeUnit: Order notification
    
    Platform-->>TrAdapter: Trade feedback
    TrAdapter-->>ExeUnit: Trade notification
    ExeUnit-->>ExeUnit: Update internal state
    ExeUnit-->>Executer: Position update notification
```

Sources: [src/WtCore/WtLocalExecuter.cpp:279-304](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp:267-477](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp), [src/WtCore/TraderAdapter.cpp:483-504](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp)

## Trader Adapter Layer

The Trader Adapter layer is the interface between WonderTrader and various trading platforms. It handles order submission, cancellation, and feedback processing.

### Component Structure

```mermaid
classDiagram
    class ITraderApi {
        <<interface>>
        +init(WTSVariant* params): bool
        +connect()
        +disconnect()
        +makeEntrustID(char* buffer, int length): bool
        +orderInsert(WTSEntrust* entrust): int
        +orderAction(WTSEntrustAction* action): int
        +queryAccount(): int
        +queryPositions(): int
        +queryOrders(): int
        +queryTrades(): int
    }

    class ITraderSpi {
        <<interface>>
        +handleEvent(WTSTraderEvent e, int32_t ec)
        +onLoginResult(bool bSucc, const char* msg, uint32_t tradingdate)
        +onRspEntrust(WTSEntrust* entrust, WTSError* err)
        +onRspAccount(WTSArray* ayAccounts)
        +onRspPosition(const WTSArray* ayPositions)
        +onRspOrders(const WTSArray* ayOrders)
        +onRspTrades(const WTSArray* ayTrades)
        +onPushOrder(WTSOrderInfo* orderInfo)
        +onPushTrade(WTSTradeInfo* tradeRecord)
    }

    class TraderAdapter {
        -WTSVariant* _cfg
        -ITraderApi* _trader_api
        -AdapterState _state
        -unordered_map<string, PosItem> _positions
        -OrderMap* _orders
        +init(const char* id, WTSVariant* params, IBaseDataMgr* bdMgr, ActionPolicyMgr* policyMgr): bool
        +run(): bool
        +buy(const char* stdCode, double price, double qty, int flag, bool bForceClose): OrderIDs
        +sell(const char* stdCode, double price, double qty, int flag, bool bForceClose): OrderIDs
        +cancel(uint32_t localid): bool
        +getPosition(const char* stdCode, bool bValidOnly, int32_t flag): double
    }
    
    ITraderApi <|.. TraderCTP
    ITraderApi <|.. TraderCTPMini
    ITraderApi <|.. TraderCTPOpt
    ITraderApi <|.. TraderFemas
    
    ITraderSpi <|.. TraderAdapter
    
    TraderAdapter --> ITraderApi : uses
```

Sources: [src/Includes/ITraderApi.h](https://github.com/wondertrader/wondertrader/blob/master/src/Includes/ITraderApi.h), [src/WtCore/TraderAdapter.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.h), [src/TraderCTP/TraderCTP.h](https://github.com/wondertrader/wondertrader/blob/master/src/TraderCTP/TraderCTP.h)

### TraderAdapter Implementations

WonderTrader provides several implementations of `TraderAdapter` for different trading platforms:

| Adapter | Description | Platform |
| ------- | ----------- | -------- |
| TraderCTP | Standard CTP trader adapter | China Financial Futures Exchange (CFFEX) standard |
| TraderCTPMini | Mini CTP trader adapter | Lightweight CTP implementation |
| TraderCTPOpt | Options CTP trader adapter | CTP for options trading |
| TraderFemas | Femas trader adapter | Femas trading platform |

The `TraderAdapter` class provides methods for buy, sell, and cancel operations, along with position and order management. It also implements risk control mechanisms to prevent excessive trading and self-matching.

Sources: [src/TraderCTP/TraderCTP.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/TraderCTP/TraderCTP.cpp), [src/TraderCTPMini/TraderCTPMini.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/TraderCTPMini/TraderCTPMini.cpp), [src/TraderCTPOpt/TraderCTPOpt.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/TraderCTPOpt/TraderCTPOpt.cpp), [src/TraderFemas/TraderFemas.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/TraderFemas/TraderFemas.cpp)

## Executer Layer

The Executer layer manages execution units and provides the execution context. It receives target positions from strategies and determines how to achieve them through the execution units.

### Main Executers

WonderTrader provides two main types of executers:

1. **WtLocalExecuter**: Manages execution based on absolute target positions
2. **WtDiffExecuter**: Manages execution based on position differences

```mermaid
classDiagram
    class IExecCommand {
        <<interface>>
        +name(): string
        +set_position(const char* stdCode, double targetPos)
        +set_position(const wt_hashmap<string, double>& targets)
        +clear_all_position(const char* stdCode)
    }
    
    class ExecuteContext {
        <<interface>>
        +getTicks(const char* code, uint32_t count): WTSTickSlice*
        +grabLastTick(const char* code): WTSTickData*
        +getPosition(const char* stdCode, bool validOnly): double
        +getUndoneQty(const char* stdCode): double
        +getOrders(const char* code): OrderMap*
        +buy(const char* code, double price, double qty): OrderIDs
        +sell(const char* code, double price, double qty): OrderIDs
        +cancel(uint32_t localid): bool
        +writeLog(const char* message)
    }
    
    class WtLocalExecuter {
        -TraderAdapter* _trader
        -double _scale
        -wt_hashmap<string, double> _target_pos
        -bool _channel_ready
        -wt_hashmap<string, ExecuteUnitPtr> _unit_map
        +init(WTSVariant* params): bool
        +set_position(const char* stdCode, double newVol)
        +set_position(const wt_hashmap<string, double>& targets)
        +on_position_changed(const char* stdCode, double diffPos)
    }
    
    class WtDiffExecuter {
        -TraderAdapter* _trader
        -double _scale
        -wt_hashmap<string, ExecuteUnitPtr> _unit_map
        -bool _channel_ready
        -wt_hashmap<string, double> _target_pos
        +init(WTSVariant* params): bool
        +set_position_directly(const char* stdCode, double newVol)
        +set_position(const wt_hashmap<string, double>& targets)
        +clear_all_position(const char* stdCode)
    }
    
    ExecuteContext <|.. WtLocalExecuter
    ExecuteContext <|.. WtDiffExecuter
    IExecCommand <|.. WtLocalExecuter
    IExecCommand <|.. WtDiffExecuter
```

Sources: [src/WtCore/WtLocalExecuter.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.h), [src/WtCore/WtLocalExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtCore/WtDiffExecuter.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtDiffExecuter.h), [src/WtCore/WtDiffExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtDiffExecuter.cpp)

### Position Management

The executers manage target positions and convert strategy signals into execution instructions:

1. **Target Position Management**:
   - WtLocalExecuter tracks absolute target positions for each instrument
   - WtDiffExecuter tracks position differences to be applied
   
2. **Scaling**:
   - Positions can be scaled by a configurable factor
   - Useful for applying partial execution or scaling up/down the position

3. **Position Groups**:
   - Instruments can be grouped for execution
   - Useful for spread trading or basket execution

Sources: [src/WtCore/WtLocalExecuter.cpp:279-318](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtCore/WtDiffExecuter.cpp:136-180](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtDiffExecuter.cpp)

## Execution Unit Layer

The Execution Unit layer implements specific execution strategies. These units determine how orders should be placed to achieve target positions while minimizing market impact.

### Execution Unit Types

WonderTrader provides several execution units:

1. **WtMinImpactExeUnit**: Minimizes market impact by intelligently placing orders
2. **WtDiffMinImpactExeUnit**: Similar to WtMinImpactExeUnit but operates on position differences

```mermaid
classDiagram
    class ExecuteUnit {
        <<interface>>
        +getFactName(): const char*
        +getName(): const char*
        +init(ExecuteContext* ctx, const char* stdCode, WTSVariant* cfg)
        +on_tick(WTSTickData* newTick)
        +on_order(uint32_t localid, const char* stdCode, bool isBuy, double leftover, double price, bool isCanceled)
        +on_trade(uint32_t localid, const char* stdCode, bool isBuy, double vol, double price)
        +on_entrust(uint32_t localid, const char* stdCode, bool bSuccess, const char* message)
        +on_channel_ready()
        +on_channel_lost()
        +set_position(const char* stdCode, double newVol)
        +clear_all_position(const char* stdCode)
    }
    
    class WtMinImpactExeUnit {
        -string _code
        -double _target_pos
        -WTSTickData* _last_tick
        -WTSCommodityInfo* _comm_info
        -WTSSessionInfo* _sess_info
        -int32_t _price_mode
        -int32_t _price_offset
        -uint32_t _expire_secs
        -uint32_t _cancel_cnt
        -uint32_t _cancel_times
        -uint64_t _last_place_time
        -uint64_t _last_tick_time
        -bool _in_calc
        -OrderMonitor _orders_mon
        +do_calc()
        +set_position(const char* stdCode, double newVol)
        +clear_all_position(const char* stdCode)
    }
    
    class WtDiffMinImpactExeUnit {
        -string _code
        -double _left_diff
        -WTSTickData* _last_tick
        -WTSCommodityInfo* _comm_info
        -WTSSessionInfo* _sess_info
        -int32_t _price_mode
        -int32_t _price_offset
        -uint32_t _expire_secs
        -uint32_t _cancel_cnt
        -uint32_t _cancel_times
        -uint64_t _last_place_time
        -uint64_t _last_tick_time
        -bool _in_calc
        -OrderMonitor _orders_mon
        +do_calc()
        +set_position(const char* stdCode, double newVol)
        +clear_all_position(const char* stdCode)
    }
    
    ExecuteUnit <|.. WtMinImpactExeUnit
    ExecuteUnit <|.. WtDiffMinImpactExeUnit
```

Sources: [src/WtExeFact/WtMinImpactExeUnit.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.h), [src/WtExeFact/WtMinImpactExeUnit.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp), [src/WtExeFact/WtDiffMinImpactExeUnit.h](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtDiffMinImpactExeUnit.h), [src/WtExeFact/WtDiffMinImpactExeUnit.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtDiffMinImpactExeUnit.cpp)

### Minimum Impact Execution Strategy

The `WtMinImpactExeUnit` implements a minimum market impact execution strategy with several configurable parameters:

| Parameter | Description |
| --------- | ----------- |
| `pricemode` | Price mode: 0=last price, -1=best price, 1=opposite price, 2=auto |
| `offset` | Price offset in ticks, can be positive or negative |
| `expire` | Order expiration time in seconds |
| `span` | Minimum time span between order placements in milliseconds |
| `byrate` | Whether to calculate order volume by rate or fixed lots |
| `lots` | Fixed order size if byrate=false |
| `rate` | Rate of visible opposite volume to use if byrate=true |
| `minopenlots` | Minimum lots for opening positions |

The execution algorithm works as follows:

1. Calculate the difference between current and target positions
2. Check if there are any undone orders that should be canceled
3. Determine the appropriate price level based on the price mode
4. Calculate the appropriate order size based on configuration
5. Apply risk controls and market conditions
6. Place the order through the trader adapter
7. Monitor order status and adjust as needed

Sources: [src/WtExeFact/WtMinImpactExeUnit.cpp:78-103](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp:267-477](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp)

## Risk Management

The execution system includes comprehensive risk management mechanisms to prevent excessive trading and control trading risks.

### Risk Control Parameters

Risk control is implemented at the trader adapter level with the following parameters:

| Parameter | Description |
| --------- | ----------- |
| `cancel_total_limits` | Maximum number of cancellations allowed |
| `cancel_times_boundary` | Maximum cancellations within a time window |
| `cancel_stat_timespan` | Time window for cancel rate control (seconds) |
| `order_total_limits` | Maximum number of orders allowed |
| `order_times_boundary` | Maximum orders within a time window |
| `order_stat_timespan` | Time window for order rate control (seconds) |

### Risk Control Flow

```mermaid
flowchart TD
    Start["Order Request"] --> CheckEnabled{"Risk Control\nEnabled?"}
    CheckEnabled -- "No" --> PlaceOrder["Place Order"]
    CheckEnabled -- "Yes" --> CheckExcluded{"Is Code in\nExcluded List?"}
    
    CheckExcluded -- "Yes" --> OrderRejected["Order Rejected"]
    CheckExcluded -- "No" --> GetRiskParams["Get Risk Parameters\nfor Code"]
    
    GetRiskParams --> CheckOrderLimits{"Check Order\nLimits"}
    CheckOrderLimits -- "Passed" --> CheckOrderFrequency{"Check Order\nFrequency"}
    CheckOrderLimits -- "Failed" --> AddToExclude["Add Code to\nExclude List"]
    
    CheckOrderFrequency -- "Passed" --> PlaceOrder
    CheckOrderFrequency -- "Failed" --> AddToExclude
    
    AddToExclude --> OrderRejected
    
    subgraph "Cancel Request Flow"
        CancelStart["Cancel Request"] --> CancelCheckEnabled{"Risk Control\nEnabled?"}
        CancelCheckEnabled -- "No" --> SendCancel["Send Cancel"]
        CancelCheckEnabled -- "Yes" --> CancelCheckExcluded{"Is Code in\nExcluded List?"}
        
        CancelCheckExcluded -- "Yes" --> CancelRejected["Cancel Rejected"]
        CancelCheckExcluded -- "No" --> CancelGetRiskParams["Get Risk Parameters\nfor Code"]
        
        CancelGetRiskParams --> CheckCancelLimits{"Check Cancel\nLimits"}
        CheckCancelLimits -- "Passed" --> CheckCancelFrequency{"Check Cancel\nFrequency"}
        CheckCancelLimits -- "Failed" --> CancelAddToExclude["Add Code to\nExclude List"]
        
        CheckCancelFrequency -- "Passed" --> SendCancel
        CheckCancelFrequency -- "Failed" --> CancelAddToExclude
        
        CancelAddToExclude --> CancelRejected
    end
```

Sources: [src/WtCore/TraderAdapter.cpp:389-452](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp), [src/WtCore/TraderAdapter.cpp:534-588](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp)

## Order and Position Management

The execution system maintains internal state of orders and positions, and provides interfaces to query this information.

### Order States

Orders in the WonderTrader execution system can have the following states:

| State | Description |
| ----- | ----------- |
| `WOS_Submitting` | Order is being submitted |
| `WOS_Accepted` | Order has been accepted by exchange |
| `WOS_Queuing` | Order is queuing at the exchange |
| `WOS_Parttraded` | Order is partially filled |
| `WOS_Alltraded` | Order is fully filled |
| `WOS_Canceled` | Order has been canceled |
| `WOS_Rejected` | Order has been rejected |
| `WOS_Unknown` | Order status is unknown |

### Position Structure

Positions are tracked in a `PosItem` struct with the following fields:

| Field | Description |
| ----- | ----------- |
| `l_newvol` | Long position volume from today |
| `l_newavail` | Available long position volume from today |
| `l_prevol` | Long position volume from previous days |
| `l_preavail` | Available long position volume from previous days |
| `s_newvol` | Short position volume from today |
| `s_newavail` | Available short position volume from today |
| `s_prevol` | Short position volume from previous days |
| `s_preavail` | Available short position volume from previous days |

Sources: [src/WtCore/TraderAdapter.h:47-84](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.h), [src/Includes/WTSTradeDef.hpp:1171-1213](https://github.com/wondertrader/wondertrader/blob/master/src/Includes/WTSTradeDef.hpp)

## Configuration

The execution system is highly configurable through JSON configuration files. Here's an example configuration for a minimum impact execution unit:

```json
{
  "executers": {
    "exec1": {
      "active": true,
      "scale": 1.0,
      "policy": {
        "default": {
          "name": "WtMinImpactExeUnit",
          "offset": 0,
          "expire": 10,
          "pricemode": 2,
          "span": 500,
          "byrate": true,
          "rate": 0.6,
          "minopenlots": 1
        },
        "SHFE.au": {
          "name": "WtMinImpactExeUnit",
          "offset": 1,
          "expire": 20,
          "pricemode": 1,
          "span": 1000,
          "byrate": false,
          "lots": 1
        }
      },
      "clear": {
        "active": true,
        "includes": ["CFFEX.IF", "CFFEX.IC"],
        "excludes": []
      },
      "strict_sync": false,
      "channel": "ctp"
    }
  }
}
```

This configuration sets up an executer named "exec1" with a default execution policy using `WtMinImpactExeUnit` and a specific policy for the SHFE.au contract.

Sources: [src/WtCore/WtLocalExecuter.cpp:51-128](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp:78-103](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp)

## Integration with Trading Strategies

The execution system integrates with trading strategies through the executer interface. Strategies can:

1. Set target positions for specific instruments
2. Set target positions for multiple instruments at once
3. Clear all positions for specific instruments

The execution system handles the translation of these high-level commands into actual orders, taking into account market conditions, risk constraints, and execution strategy parameters.

```mermaid
sequenceDiagram
    participant Strategy as Trading Strategy
    participant Engine as WtEngine
    participant Executer as WtLocalExecuter
    participant TraderMgr as TraderAdapterMgr
    
    Strategy->>Engine: on_schedule(curDate, curTime)
    Strategy->>Engine: set_position(stdCode, newVol)
    Engine->>Engine: Process signal
    Engine->>Executer: set_position(stdCode, newVol)
    Executer->>Executer: Scale position
    Executer->>TraderMgr: get_adapter(channel)
    Executer->>Executer: Get execution unit
    Executer->>ExeUnit: set_position(stdCode, scaledVol)
```

Sources: [src/WtCore/WtLocalExecuter.cpp:304-508](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp)

## Error Handling and Logging

The execution system includes comprehensive error handling and logging:

1. **Error Handling**:
   - Order placement failures
   - Cancellation failures
   - Connection issues with trading platforms
   - Risk control violations

2. **Logging**:
   - Execution actions
   - Order status changes
   - Position updates
   - Error conditions
   - Risk control events

Logs are written to the configured log directories and can be used for debugging and analysis.

Sources: [src/WtCore/TraderAdapter.cpp:734-788](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp), [src/WtCore/WtLocalExecuter.cpp:249-256](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp)

## Summary

The Execution System in WonderTrader provides a flexible and robust framework for executing trading strategies:

1. **Modular Design**: Separate layers for trading platform connectivity, execution management, and execution strategy
2. **Flexible Execution Strategies**: Different execution strategies to minimize market impact
3. **Risk Management**: Comprehensive risk controls to prevent excessive trading
4. **Position Management**: Detailed tracking of positions and orders
5. **Configurability**: Highly configurable through JSON configuration files

This architecture allows for implementing sophisticated trading strategies while maintaining control over execution quality and risk.

Sources: [src/WtCore/TraderAdapter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/TraderAdapter.cpp), [src/WtCore/WtLocalExecuter.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtCore/WtLocalExecuter.cpp), [src/WtExeFact/WtMinImpactExeUnit.cpp](https://github.com/wondertrader/wondertrader/blob/master/src/WtExeFact/WtMinImpactExeUnit.cpp)

---

# Page: Trader Adapters

# Trader Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CTPLoader/CTPLoader.cpp](src/CTPLoader/CTPLoader.cpp)
- [src/CTPLoader/TraderSpi.cpp](src/CTPLoader/TraderSpi.cpp)
- [src/CTPOptLoader/CTPOptLoader.cpp](src/CTPOptLoader/CTPOptLoader.cpp)
- [src/CTPOptLoader/TraderSpi.cpp](src/CTPOptLoader/TraderSpi.cpp)
- [src/Includes/ITraderApi.h](src/Includes/ITraderApi.h)
- [src/Includes/WTSTradeDef.hpp](src/Includes/WTSTradeDef.hpp)
- [src/LoaderRunner/CMakeLists.txt](src/LoaderRunner/CMakeLists.txt)
- [src/LoaderRunner/LoaderRunner.cpp](src/LoaderRunner/LoaderRunner.cpp)
- [src/LoaderRunner/LoaderRunner.vcxproj](src/LoaderRunner/LoaderRunner.vcxproj)
- [src/LoaderRunner/LoaderRunner.vcxproj.filters](src/LoaderRunner/LoaderRunner.vcxproj.filters)
- [src/Share/cppcli.hpp](src/Share/cppcli.hpp)
- [src/TraderCTP/TraderCTP.cpp](src/TraderCTP/TraderCTP.cpp)
- [src/TraderCTP/TraderCTP.h](src/TraderCTP/TraderCTP.h)
- [src/TraderCTPMini/TraderCTPMini.cpp](src/TraderCTPMini/TraderCTPMini.cpp)
- [src/TraderCTPOpt/TraderCTPOpt.cpp](src/TraderCTPOpt/TraderCTPOpt.cpp)
- [src/TraderDumper/TraderAdapter.cpp](src/TraderDumper/TraderAdapter.cpp)
- [src/TraderDumper/TraderAdapter.h](src/TraderDumper/TraderAdapter.h)
- [src/TraderFemas/TraderFemas.cpp](src/TraderFemas/TraderFemas.cpp)
- [src/WtCore/TraderAdapter.cpp](src/WtCore/TraderAdapter.cpp)
- [src/WtCore/TraderAdapter.h](src/WtCore/TraderAdapter.h)
- [src/WtUftCore/TraderAdapter.cpp](src/WtUftCore/TraderAdapter.cpp)
- [src/WtUftCore/TraderAdapter.h](src/WtUftCore/TraderAdapter.h)

</details>



## Overview

Trader Adapters in WonderTrader provide a standardized interface for connecting to various trading platforms and exchanges. They serve as an abstraction layer between the core trading engine and external trading APIs, allowing the system to interact with different trading platforms using a consistent interface. This document covers the architecture, implementation, and usage of Trader Adapters in WonderTrader.

For information about execution units, see [Execution Units](#5.2), and for risk management, see [Risk Management](#5.3).

## Architecture

Trader Adapters follow an adapter pattern, implementing a common interface (`ITraderApi`) while providing specific implementations for different trading platforms.

```mermaid
classDiagram
    class ITraderApi {
        +init(params: WTSVariant*): bool
        +release(): void
        +makeEntrustID(buffer: char*, length: int): bool
        +connect(): void
        +disconnect(): void
        +isConnected(): bool
        +orderInsert(entrust: WTSEntrust*): int
        +orderAction(action: WTSEntrustAction*): int
        +queryAccount(): int
        +queryPositions(): int
        +queryOrders(): int
        +queryTrades(): int
    }
    
    class ITraderSpi {
        +handleEvent(e: WTSTraderEvent, ec: int32_t): void
        +onLoginResult(bSucc: bool, msg: const char*, tradingdate: uint32_t): void
        +onLogout(): void
        +onRspEntrust(entrust: WTSEntrust*, err: WTSError*): void
        +onRspAccount(ayAccounts: WTSArray*): void
        +onRspPosition(ayPositions: WTSArray*): void
        +onRspOrders(ayOrders: WTSArray*): void
        +onRspTrades(ayTrades: WTSArray*): void
        +onPushOrder(orderInfo: WTSOrderInfo*): void
        +onPushTrade(tradeRecord: WTSTradeInfo*): void
        +onTraderError(err: WTSError*, pData: void*): void
    }
    
    class TraderAdapter {
        -_id: string
        -_trader_api: ITraderApi*
        -_positions: Map~string, PosItem~
        -_orders: OrderMap*
        -_risk_mon_enabled: bool
        
        +init(id: const char*, params: WTSVariant*, bdMgr: IBaseDataMgr*, policyMgr: ActionPolicyMgr*): bool
        +run(): bool
        +getPosition(stdCode: const char*, bValidOnly: bool): double
        +buy(stdCode: const char*, price: double, qty: double, flag: int): OrderIDs
        +sell(stdCode: const char*, price: double, qty: double, flag: int): OrderIDs
        +cancel(localid: uint32_t): bool
    }
    
    class TraderCTP {
        +init(params: WTSVariant*): bool
        +connect(): void
        +orderInsert(entrust: WTSEntrust*): int
        +orderAction(action: WTSEntrustAction*): int
    }
    
    class TraderCTPMini {
        +init(params: WTSVariant*): bool
        +connect(): void
        +orderInsert(entrust: WTSEntrust*): int
        +orderAction(action: WTSEntrustAction*): int
    }
    
    class TraderCTPOpt {
        +init(params: WTSVariant*): bool
        +connect(): void
        +orderInsert(entrust: WTSEntrust*): int
        +orderInsertOpt(entrust: WTSEntrust*): int
        +orderAction(action: WTSEntrustAction*): int
    }
    
    ITraderApi <|.. TraderCTP
    ITraderApi <|.. TraderCTPMini
    ITraderApi <|.. TraderCTPOpt
    ITraderSpi <|.. TraderAdapter
    ITraderApi --o TraderAdapter
```

Sources: [src/Includes/ITraderApi.h](), [src/WtCore/TraderAdapter.h](), [src/TraderCTP/TraderCTP.h](), [src/TraderCTPMini/TraderCTPMini.cpp](), [src/TraderCTPOpt/TraderCTPOpt.cpp]()

## Trader Adapter Implementation

The central class `TraderAdapter` serves as a bridge between WonderTrader's core components and various trading APIs. It implements the `ITraderSpi` interface to receive notifications from trading platforms and provides methods for executing trades, querying positions, and managing orders.

```mermaid
sequenceDiagram
    participant TE as "Trading Engine"
    participant TA as "TraderAdapter"
    participant TApi as "ITraderApi Implementation"
    participant TP as "Trading Platform"
    
    TE->>TA: buy(stdCode, price, qty, flag)
    TA->>TA: checkOrderLimits(stdCode)
    TA->>TA: updateUndone(stdCode, qty)
    TA->>TA: openLong/closeShort(stdCode, price, qty, flag)
    TA->>TApi: orderInsert(entrust)
    TApi->>TP: Send Order
    TP-->>TApi: Order Response
    TApi-->>TA: onPushOrder(orderInfo)
    TA-->>TE: Order Status Update
    TP-->>TApi: Trade Execution
    TApi-->>TA: onPushTrade(tradeRecord)
    TA-->>TE: Trade Notification
```

Sources: [src/WtCore/TraderAdapter.cpp:654-946](), [src/WtCore/TraderAdapter.cpp:947-1234](), [src/WtCore/TraderAdapter.cpp:484-512]()

## Supported Trading Platforms

WonderTrader supports multiple trading platforms through specific adapter implementations:

| Adapter | Description | Platform |
|---------|-------------|----------|
| TraderCTP | Standard CTP trading adapter | China Financial Futures Exchange (CFFEX) |
| TraderCTPMini | Lightweight CTP trading adapter | China Financial Futures Exchange (CFFEX) |
| TraderCTPOpt | CTP options trading adapter | China Financial Futures Exchange Options (CFFEX) |
| TraderFemas | FEMAS trading adapter | Front-End Monitoring and Administration System |
| TraderXTP | XTP trading adapter | XTP trading platform |

Each adapter implements the `ITraderApi` interface to provide platform-specific functionality while maintaining a consistent interface for the trading engine.

Sources: [src/TraderCTP/TraderCTP.cpp](), [src/TraderCTPMini/TraderCTPMini.cpp](), [src/TraderCTPOpt/TraderCTPOpt.cpp](), [src/TraderFemas/TraderFemas.cpp]()

## Adapter Initialization and Connection

### Initialization Process

```mermaid
flowchart TD
    A["TraderAdapter::init()"] --> B["Load Configuration"]
    B --> C["Initialize Risk Parameters"]
    C --> D["Load Trading Module\n(DLL/SO)"]
    D --> E["Create Trading API Instance"]
    E --> F["Initialize API with Parameters"]
    F --> G["Return Success/Failure"]
```

The initialization process involves loading configuration parameters, initializing risk management settings, loading the appropriate trading API module, and creating an instance of the trading API.

Sources: [src/WtCore/TraderAdapter.cpp:96-204](), [src/TraderCTP/TraderCTP.cpp:93-143]()

### Connection and Login Workflow

```mermaid
flowchart TD
    A["TraderAdapter::run()"] --> B["Register as SPI"]
    B --> C["Call Trading API connect()"]
    C --> D{"Connection\nSuccessful?"}
    D -->|"Yes"| E["OnFrontConnected\nCallback"]
    E --> F["Authentication"]
    F --> G["Login"]
    G --> H["Query Settlement\nInfo"]
    H --> I["Settlement\nConfirmation"]
    I --> J["Ready for Trading"]
    D -->|"No"| K["Connection Failed"]
```

Sources: [src/WtCore/TraderAdapter.cpp:401-414](), [src/TraderCTP/TraderCTP.cpp:170-197](), [src/TraderCTP/TraderCTP.cpp:574-654]()

## Order Processing

The `TraderAdapter` class provides high-level order processing functions that handle various trading scenarios, including opening and closing positions, order splitting for large quantities, and risk checks.

### Buy and Sell Operations

The `buy()` and `sell()` methods implement complex trading logic:

1. Check risk control limits
2. Update undone quantity tracking
3. Apply trading rules based on action types:
   - Opening positions (`AT_Open`)
   - Closing today's positions (`AT_CloseToday`)
   - Closing previous day's positions (`AT_CloseYestoday`)
   - General closing (`AT_Close`)
4. Split orders according to exchange limits
5. Submit orders to the trading API

Sources: [src/WtCore/TraderAdapter.cpp:654-946](), [src/WtCore/TraderAdapter.cpp:947-1234]()

### Order Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Submitting: orderInsert()
    Submitting --> Rejected: onRspOrderInsert()
    Submitting --> Accepted: onRtnOrder(Accepted)
    Accepted --> PartialFilled: onRtnOrder(PartialFilled)
    Accepted --> AllFilled: onRtnOrder(AllFilled)
    Accepted --> Canceled: onRtnOrder(Canceled)
    PartialFilled --> AllFilled: onRtnOrder(AllFilled)
    PartialFilled --> PartialCanceled: onRtnOrder(PartialCanceled)
    AllFilled --> [*]
    Canceled --> [*]
    PartialCanceled --> [*]
    Rejected --> [*]
```

Sources: [src/TraderCTP/TraderCTP.cpp:728-747](), [src/TraderCTP/TraderCTP.cpp:1031-1043](), [src/TraderCTP/TraderCTP.cpp:1045-1055]()

## Position Management

Trader adapters track both long and short positions, differentiating between today's newly opened positions and previously held positions.

### Position Structure

The `PosItem` structure maintains position information:

```
struct _PosItem
{
    // Long positions
    double l_newvol;     // Today's long position volume
    double l_newavail;   // Today's available long position
    double l_prevol;     // Previous day's long position volume
    double l_preavail;   // Previous day's available long position

    // Short positions
    double s_newvol;     // Today's short position volume
    double s_newavail;   // Today's available short position
    double s_prevol;     // Previous day's short position volume
    double s_preavail;   // Previous day's available short position
}
```

The adapter tracks positions by instrument code in a hash map:

```cpp
wt_hashmap<std::string, PosItem> _positions;
```

Sources: [src/WtCore/TraderAdapter.h:49-84](), [src/WtCore/TraderAdapter.cpp:425-449]()

## Risk Management

Trader adapters include risk management features to control trading behavior:

### Risk Parameters

```cpp
struct _RiskParams
{
    uint32_t _order_times_boundary;   // Order frequency limit
    uint32_t _order_stat_timespan;    // Timespan for order frequency statistics
    uint32_t _order_total_limits;     // Maximum orders allowed
    
    uint32_t _cancel_times_boundary;  // Cancel frequency limit
    uint32_t _cancel_stat_timespan;   // Timespan for cancel frequency statistics
    uint32_t _cancel_total_limits;    // Maximum cancellations allowed
}
```

### Risk Checks

The adapter performs risk checks before executing trades:

1. **Order Frequency Control**: Limits the number of orders within a specified timespan
2. **Cancel Frequency Control**: Limits the number of cancellations within a specified timespan
3. **Self-Match Prevention**: Prevents trading against one's own orders
4. **Order Quantity Limits**: Enforces maximum order size limitations

Sources: [src/WtCore/TraderAdapter.cpp:601-653](), [src/WtCore/TraderAdapter.cpp:535-600]()

## Configuration

Trader adapters are configured through a `WTSVariant` object containing parameters for connecting to trading platforms and configuring risk management settings.

### Basic Configuration

```json
{
    "front": "tcp://trading.server.address:port",
    "broker": "BROKER_ID",
    "user": "USER_ID",
    "pass": "PASSWORD",
    "appid": "APPLICATION_ID",
    "authcode": "AUTHENTICATION_CODE",
    "flowdir": "CTPTDFlow",
    "module": "thosttraderapi_se",
    "quick": false
}
```

### Risk Management Configuration

```json
{
    "riskmon": {
        "active": true,
        "policy": {
            "default": {
                "cancel_total_limits": 500,
                "cancel_times_boundary": 20,
                "cancel_stat_timespan": 10,
                "order_total_limits": 1000,
                "order_times_boundary": 20,
                "order_stat_timespan": 10
            },
            "PRODUCT_ID": {
                "cancel_total_limits": 200,
                "cancel_times_boundary": 10,
                "cancel_stat_timespan": 5,
                "order_total_limits": 400,
                "order_times_boundary": 10,
                "order_stat_timespan": 5
            }
        }
    }
}
```

Sources: [src/WtCore/TraderAdapter.cpp:96-158](), [src/TraderCTP/TraderCTP.cpp:93-133]()

## Available Trader Adapter Implementations

### CTP Trader Adapter

The CTP (China Financial Futures Exchange) adapter connects to the CTP trading platform, which is widely used for futures trading in China.

```cpp
// Creating a CTP adapter instance
TraderCTP *instance = new TraderCTP();
```

Sources: [src/TraderCTP/TraderCTP.cpp:56-70]()

### CTP Mini Trader Adapter

A lightweight version of the CTP adapter for simpler trading scenarios.

```cpp
// Creating a CTP Mini adapter instance
TraderCTPMini *instance = new TraderCTPMini();
```

Sources: [src/TraderCTPMini/TraderCTPMini.cpp:59-73]()

### CTP Options Trader Adapter

An adapter for options trading on the CTP platform.

```cpp
// Creating a CTP Options adapter instance
TraderCTPOpt *instance = new TraderCTPOpt();
```

Sources: [src/TraderCTPOpt/TraderCTPOpt.cpp:59-73]()

### FEMAS Trader Adapter

Connects to the FEMAS (Front-End Monitoring and Administration System) trading platform.

```cpp
// Creating a FEMAS adapter instance
TraderFemas *instance = new TraderFemas();
```

Sources: [src/TraderFemas/TraderFemas.cpp:37-51]()

## Integration with Trading Engine

The `TraderAdapter` class integrates with WonderTrader's trading engine, providing a unified interface for executing trades across different platforms.

```mermaid
flowchart TD
    subgraph "Core Components"
        WtCore["WtCore - Trading Core"]
        WtExecMon["WtExecMon - Execution Monitor"]
        WtExeFact["WtExeFact - Execution Factory"]
    end
    
    subgraph "Trading Interface"
        TraderAdapter["TraderAdapter - Trading Platform Connectors"]
        TraderCTP["TraderCTP - CTP Implementation"]
        TraderFemas["TraderFemas - FEMAS Implementation"]
        TraderOthers["Other Implementations"]
    end
    
    subgraph "External Systems"
        CTPPlatform["CTP Trading Platform"]
        FEMASPlatform["FEMAS Trading Platform"]
        OtherPlatforms["Other Trading Platforms"]
    end
    
    WtCore -->|"Sends trading\ncommands"| TraderAdapter
    TraderAdapter -->|"Manages"| TraderCTP
    TraderAdapter -->|"Manages"| TraderFemas
    TraderAdapter -->|"Manages"| TraderOthers
    
    TraderCTP -->|"Connects to"| CTPPlatform
    TraderFemas -->|"Connects to"| FEMASPlatform
    TraderOthers -->|"Connects to"| OtherPlatforms
    
    CTPPlatform -->|"Order/Trade\nfeedback"| TraderCTP
    FEMASPlatform -->|"Order/Trade\nfeedback"| TraderFemas
    OtherPlatforms -->|"Order/Trade\nfeedback"| TraderOthers
    
    TraderCTP -->|"Updates"| TraderAdapter
    TraderFemas -->|"Updates"| TraderAdapter
    TraderOthers -->|"Updates"| TraderAdapter
    
    TraderAdapter -->|"Notifies"| WtCore
```

Sources: [src/WtCore/TraderAdapter.cpp:574-588](), [src/WtCore/TraderAdapter.cpp:184-214]()

## Conclusion

The Trader Adapter system in WonderTrader provides a flexible and extensible architecture for connecting to various trading platforms. By implementing a consistent interface while hiding the complexities of different trading APIs, it allows WonderTrader to support multiple trading venues seamlessly.

The risk management features built into the adapter layer provide an additional layer of protection, controlling order flow and preventing potentially harmful trading behavior.

---

# Page: Execution Units

# Execution Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ExecuteDefs.h](src/Includes/ExecuteDefs.h)
- [src/WtCore/WtDiffExecuter.cpp](src/WtCore/WtDiffExecuter.cpp)
- [src/WtCore/WtDiffExecuter.h](src/WtCore/WtDiffExecuter.h)
- [src/WtCore/WtExecuterFactory.cpp](src/WtCore/WtExecuterFactory.cpp)
- [src/WtCore/WtExecuterFactory.h](src/WtCore/WtExecuterFactory.h)
- [src/WtCore/WtLocalExecuter.cpp](src/WtCore/WtLocalExecuter.cpp)
- [src/WtCore/WtLocalExecuter.h](src/WtCore/WtLocalExecuter.h)
- [src/WtExeFact/WtDiffMinImpactExeUnit.cpp](src/WtExeFact/WtDiffMinImpactExeUnit.cpp)
- [src/WtExeFact/WtDiffMinImpactExeUnit.h](src/WtExeFact/WtDiffMinImpactExeUnit.h)
- [src/WtExeFact/WtMinImpactExeUnit.cpp](src/WtExeFact/WtMinImpactExeUnit.cpp)
- [src/WtExeFact/WtMinImpactExeUnit.h](src/WtExeFact/WtMinImpactExeUnit.h)

</details>



The Execution Units are a key component in the WonderTrader framework that bridge the gap between trading strategies and actual order execution. They implement sophisticated algorithms that determine how to execute trading orders based on market conditions, with the goal of achieving target positions while minimizing market impact. For information about how execution units connect with trading platforms, see [Trader Adapters](#5.1).

## Architecture Overview

Execution Units operate within a layered architecture that separates signal generation from order execution, allowing for different execution algorithms to be used with the same trading strategies.

```mermaid
graph TD
    subgraph "Execution Layer"
        ExecuteUnit["ExecuteUnit (Interface)"]
        WtExeFact["WtExecuterFactory"]
        WtMinImpact["WtMinImpactExeUnit"]
        WtDiffMinImpact["WtDiffMinImpactExeUnit"]
        ExecuteContext["ExecuteContext (Interface)"]
        WtLocalExe["WtLocalExecuter"]
        WtDiffExe["WtDiffExecuter"]
    end
    
    subgraph "Trading Engine"
        WtEngine["Trading Engine"]
    end
    
    subgraph "Trading Interface"
        TraderAdapter["TraderAdapter"]
    end
    
    subgraph "Market Data"
        TickData["Market Data Feed"]
    end
    
    WtEngine -->|"set_position()"| WtLocalExe
    WtLocalExe -->|"creates"| WtExeFact
    WtExeFact -->|"creates"| WtMinImpact
    WtExeFact -->|"creates"| WtDiffMinImpact
    
    ExecuteUnit <|-- WtMinImpact
    ExecuteUnit <|-- WtDiffMinImpact
    
    ExecuteContext <|-- WtLocalExe
    ExecuteContext <|-- WtDiffExe
    
    WtMinImpact -.->|"uses"| ExecuteContext
    WtDiffMinImpact -.->|"uses"| ExecuteContext
    
    TickData -->|"on_tick()"| WtLocalExe
    WtLocalExe -->|"on_tick()"| WtMinImpact
    
    WtMinImpact -->|"buy()/sell()"| WtLocalExe
    WtLocalExe -->|"buy()/sell()"| TraderAdapter
    
    TraderAdapter -->|"on_order()/on_trade()"| WtLocalExe
    WtLocalExe -->|"on_order()/on_trade()"| WtMinImpact
```

Sources: [src/Includes/ExecuteDefs.h:26-145](). [src/WtCore/WtLocalExecuter.h:24-27](). [src/WtCore/WtExecuterFactory.h:14-37]().

## Key Components

### Execution Context

The `ExecuteContext` interface provides execution units with access to market data, position information, and order placement capabilities:

```mermaid
classDiagram
    class ExecuteContext {
        +getTicks(char* stdCode, uint32_t count, uint64_t etime) WTSTickSlice*
        +grabLastTick(char* stdCode) WTSTickData*
        +getPosition(char* stdCode, bool validOnly, int32_t flag) double
        +getOrders(char* stdCode) OrderMap*
        +getUndoneQty(char* stdCode) double
        +buy(char* stdCode, double price, double qty, bool bForceClose) OrderIDs
        +sell(char* stdCode, double price, double qty, bool bForceClose) OrderIDs
        +cancel(uint32_t localid) bool
        +cancel(char* stdCode, bool isBuy, double qty) OrderIDs
        +writeLog(char* message) void
        +getCommodityInfo(char* stdCode) WTSCommodityInfo*
        +getSessionInfo(char* stdCode) WTSSessionInfo*
        +getCurTime() uint64_t
    }
```

Sources: [src/Includes/ExecuteDefs.h:26-144](). [src/WtCore/WtLocalExecuter.cpp:178-272]().

### Execute Unit Base Class

The `ExecuteUnit` abstract base class defines the interface that all execution units must implement:

```mermaid
classDiagram
    class ExecuteUnit {
        #ExecuteContext* _ctx
        #std::string _code
        +getName() const char*
        +getFactName() const char*
        +init(ExecuteContext* ctx, const char* stdCode, WTSVariant* cfg) void
        +set_position(const char* stdCode, double newVol) void
        +clear_all_position(const char* stdCode) void
        +on_tick(WTSTickData* newTick) void
        +on_trade(uint32_t localid, const char* stdCode, bool isBuy, double vol, double price) void
        +on_order(uint32_t localid, const char* stdCode, bool isBuy, double leftover, double price, bool isCanceled) void
        +on_entrust(uint32_t localid, const char* stdCode, bool bSuccess, const char* message) void
        +on_channel_ready() void
        +on_channel_lost() void
    }
```

Sources: [src/Includes/ExecuteDefs.h:148-235]().

### Executors

The framework provides two types of executors that manage execution units:

1. **WtLocalExecuter**: Manages absolute position targets
2. **WtDiffExecuter**: Manages differential position changes

Sources: [src/WtCore/WtLocalExecuter.h:25-154](). [src/WtCore/WtDiffExecuter.h:27-143]().

### Execution Unit Types

Two main types of execution units are implemented:

1. **WtMinImpactExeUnit**: Focuses on minimizing market impact when executing orders to reach a target position
2. **WtDiffMinImpactExeUnit**: Similar to WtMinImpactExeUnit but operates on position differences rather than absolute targets

Sources: [src/WtExeFact/WtMinImpactExeUnit.h:15-149](). [src/WtExeFact/WtDiffMinImpactExeUnit.h:15-141]().

## Execution Flow

The following diagram illustrates the typical flow of an order through the execution system:

```mermaid
sequenceDiagram
    participant Strategy as "Trading Strategy"
    participant Executer as "WtLocalExecuter"
    participant ExeUnit as "WtMinImpactExeUnit"
    participant OrdMon as "Order Monitor (WtOrdMon)"
    participant Trader as "TraderAdapter"
    
    Strategy->>Executer: set_position(stdCode, targetPos)
    Note over Executer: Apply position scaling
    Executer->>ExeUnit: set_position(stdCode, scaledPos)
    
    ExeUnit->>ExeUnit: do_calc()
    Note over ExeUnit: Calculate order parameters
    
    alt Buy Order
        ExeUnit->>Executer: buy(stdCode, price, qty)
        Executer->>Trader: buy(stdCode, price, qty)
        Trader-->>Executer: OrderIDs
    else Sell Order
        ExeUnit->>Executer: sell(stdCode, price, qty)
        Executer->>Trader: sell(stdCode, price, qty)
        Trader-->>Executer: OrderIDs
    end
    
    ExeUnit->>OrdMon: push_order(orderIds, time)
    
    Trader->>Executer: on_order(localid, stdCode, isBuy, leftover, price, isCanceled)
    Executer->>ExeUnit: on_order(localid, stdCode, isBuy, leftover, price, isCanceled)
    
    alt Order Expires
        Note over ExeUnit: Check order expiration in on_tick()
        ExeUnit->>Executer: cancel(localid)
        Executer->>Trader: cancel(localid)
        Note over ExeUnit: Increment cancel_cnt
    end
    
    Trader->>Executer: on_trade(localid, stdCode, isBuy, vol, price)
    Executer->>ExeUnit: on_trade(localid, stdCode, isBuy, vol, price)
    
    alt Order Completed or Canceled
        ExeUnit->>OrdMon: erase_order(localid)
        ExeUnit->>ExeUnit: do_calc() to handle remaining quantity
    end
```

Sources: [src/WtExeFact/WtMinImpactExeUnit.cpp:268-478](). [src/WtCore/WtLocalExecuter.cpp:278-304]().

## Execution Parameters

The behavior of execution units is controlled by several key parameters:

| Parameter | Description |
|-----------|-------------|
| `_price_mode` | Determines how order prices are calculated (-1: best price, 0: last price, 1: opposite price, 2: auto) |
| `_price_offset` | Number of price ticks to offset from the base price |
| `_expire_secs` | Time in seconds after which unfilled orders are canceled |
| `_entrust_span` | Minimum time interval (milliseconds) between consecutive orders |
| `_by_rate` | Whether to size orders based on market depth (true) or fixed lots (false) |
| `_order_lots` | Fixed order size when `_by_rate` is false |
| `_qty_rate` | Percentage of market depth to use when `_by_rate` is true |
| `_min_open_lots` | Minimum number of lots to open a new position |
| `_scale` | Position scaling factor applied by the executor |

Sources: [src/WtExeFact/WtMinImpactExeUnit.cpp:90-102](). [src/WtCore/WtLocalExecuter.cpp:59-60]().

## Price Determination Logic

The `WtMinImpactExeUnit` implements sophisticated price determination logic based on market conditions. The price mode determines the base price:

| Mode Value | Name | Description |
|------------|------|-------------|
| -1 | Best Price | Uses the best bid for buys and best ask for sells |
| 0 | Last Price | Uses the last traded price for both buys and sells |
| 1 | Market Price | Uses the opposite side price (ask for buys, bid for sells) |
| 2 | Auto | Automatically determines price based on order book imbalance |

When using the Auto price mode, the unit calculates a market pressure indicator:

```
mp = (bidQty - askQty) / (bidQty + askQty)
```

If market pressure is positive (indicating buying pressure), prices are adjusted accordingly.

Sources: [src/WtExeFact/WtMinImpactExeUnit.cpp:20-26](). [src/WtExeFact/WtMinImpactExeUnit.cpp:389-447]().

## Order Quantity Determination

Order quantities are determined either as:

1. Fixed size (`_order_lots`) when `_by_rate` is false
2. Percentage of available market depth (`_qty_rate`) when `_by_rate` is true

The quantity is then constrained by:
- The remaining difference to the target position
- Available opposite position for closing trades
- Minimum open lots for new positions

Sources: [src/WtExeFact/WtMinImpactExeUnit.cpp:354-386]().

## Position Management

### Absolute Position Management

The `WtLocalExecuter` manages absolute target positions:

1. Receives target positions from the trading engine through `set_position()` or `on_position_changed()`
2. Scales the target positions by the scaling factor
3. Assigns the scaled positions to the appropriate execution units
4. Handles position synchronization between the trading system and trading channels

Sources: [src/WtCore/WtLocalExecuter.cpp:280-411]().

### Differential Position Management

The `WtDiffExecuter` operates on position differences rather than absolute targets:

1. Maintains both target positions and remaining differences
2. Updates difference amounts as trades are executed
3. Persists differences to disk to facilitate recovery after restarts
4. Manages incremental position adjustments

Sources: [src/WtCore/WtDiffExecuter.cpp:345-476](). [src/WtCore/WtDiffExecuter.cpp:80-193]().

## Execution Unit Factory

The `WtExecuterFactory` creates execution units using a plugin architecture:

1. Loads execution unit factory plugins from DLLs/shared libraries
2. Provides methods to create different types of execution units (standard, differential, arbitrage)
3. Wraps execution units in a memory management wrapper (`ExeUnitWrapper`)

Sources: [src/WtCore/WtExecuterFactory.cpp:14-182](). [src/WtCore/WtExecuterFactory.h:14-37]().

## Order Monitoring System

The `WtOrdMon` class (embedded in execution units) provides order monitoring capabilities:

1. Tracks active orders by ID
2. Monitors order timeouts and triggers cancellations
3. Maintains order state information

This system ensures that orders are properly tracked and don't remain active indefinitely if they fail to execute.

Sources: [src/WtExeFact/WtMinImpactExeUnit.cpp:224-234]().

## Considerations for Minimizing Market Impact

The `WtMinImpactExeUnit` employs several strategies to minimize market impact:

1. **Order Sizing**: Breaking large orders into smaller chunks
2. **Dynamic Pricing**: Adjusting prices based on market conditions
3. **Time Distribution**: Spacing orders over time using the `_entrust_span` parameter
4. **Price Limit Handling**: Special handling for limit up/down conditions
5. **Automatic Cancellation**: Canceling and adjusting orders that fail to execute

Sources: [src/WtExeFact/WtMinImpactExeUnit.cpp:448-475]().

## Integration with Trading Engine

Execution units integrate with the broader WonderTrader system by:

1. Receiving position targets from strategy engines
2. Processing market data through `on_tick()` callbacks
3. Handling order and trade events via callback methods
4. Interfacing with trader adapters for actual order placement

This design separates strategy logic from execution details, allowing each to be optimized independently.

Sources: [src/WtCore/WtLocalExecuter.cpp:444-462](). [src/WtCore/WtLocalExecuter.cpp:465-524]().

---

# Page: Risk Management

# Risk Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ITraderApi.h](src/Includes/ITraderApi.h)
- [src/Includes/WTSTradeDef.hpp](src/Includes/WTSTradeDef.hpp)
- [src/TraderCTP/TraderCTP.cpp](src/TraderCTP/TraderCTP.cpp)
- [src/TraderCTP/TraderCTP.h](src/TraderCTP/TraderCTP.h)
- [src/TraderCTPMini/TraderCTPMini.cpp](src/TraderCTPMini/TraderCTPMini.cpp)
- [src/TraderCTPOpt/TraderCTPOpt.cpp](src/TraderCTPOpt/TraderCTPOpt.cpp)
- [src/TraderDumper/TraderAdapter.cpp](src/TraderDumper/TraderAdapter.cpp)
- [src/TraderDumper/TraderAdapter.h](src/TraderDumper/TraderAdapter.h)
- [src/TraderFemas/TraderFemas.cpp](src/TraderFemas/TraderFemas.cpp)
- [src/WtCore/TraderAdapter.cpp](src/WtCore/TraderAdapter.cpp)
- [src/WtCore/TraderAdapter.h](src/WtCore/TraderAdapter.h)
- [src/WtCore/WtCtaEngine.cpp](src/WtCore/WtCtaEngine.cpp)
- [src/WtCore/WtCtaEngine.h](src/WtCore/WtCtaEngine.h)
- [src/WtCore/WtEngine.cpp](src/WtCore/WtEngine.cpp)
- [src/WtCore/WtEngine.h](src/WtCore/WtEngine.h)
- [src/WtCore/WtHftEngine.cpp](src/WtCore/WtHftEngine.cpp)
- [src/WtCore/WtHftEngine.h](src/WtCore/WtHftEngine.h)
- [src/WtCore/WtSelEngine.cpp](src/WtCore/WtSelEngine.cpp)
- [src/WtCore/WtSelEngine.h](src/WtCore/WtSelEngine.h)
- [src/WtUftCore/TraderAdapter.cpp](src/WtUftCore/TraderAdapter.cpp)
- [src/WtUftCore/TraderAdapter.h](src/WtUftCore/TraderAdapter.h)

</details>



This page describes the risk management subsystems within WonderTrader, including the configuration, implementation, and integration of risk controls that help protect trading strategies from excessive losses, order spam, and other potentially harmful scenarios. For information about portfolio management and position tracking, see [Execution System](#5).

## 1. Risk Management Architecture

WonderTrader implements a comprehensive risk management system that operates at multiple levels:

1. **Order Flow Control** - Limits order and cancellation rates to prevent overloading exchanges
2. **Position Risk Control** - Manages position sizes and exposures based on risk parameters
3. **Self-Matching Prevention** - Prevents strategies from executing trades against themselves
4. **Risk Scale Adjustment** - Provides dynamic adjustment of trading volumes based on risk factors

The risk management system is primarily implemented in the `TraderAdapter` and base `WtEngine` classes, with risk parameters defined in configuration files.

```mermaid
flowchart TD
    subgraph "Trading Strategy"
        Strategy["Trading Strategy"]
    end

    subgraph "Risk Management System"
        direction TB
        RiskMon["RiskMonitor"]
        RiskParams["Risk Parameters"]
        FlowControl["Order Flow Control"]
        PosControl["Position Control"]
        SelfMatchPrev["Self-Match Prevention"]
    end

    subgraph "Execution System"
        TraderAdapter["TraderAdapter"]
        Exchange["Exchange"]
    end

    Strategy -->|"Trading Signal"| RiskMon
    RiskMon -->|"Filtered Signal"| TraderAdapter
    RiskParams -->|"Configure"| RiskMon
    RiskMon -->|"Controls"| FlowControl
    RiskMon -->|"Controls"| PosControl
    RiskMon -->|"Controls"| SelfMatchPrev
    TraderAdapter -->|"Validated Orders"| Exchange
    Exchange -->|"Execution Feedback"| TraderAdapter
    TraderAdapter -->|"Update Positions"| Strategy
```

**Risk Control Flow**

Sources: [src/WtCore/TraderAdapter.cpp:118-162](). [src/WtCore/WtEngine.cpp:299-304]().

## 2. Risk Parameters Configuration

Risk parameters are configured through a JSON configuration file with a `riskmon` section. The configuration is loaded during the initialization of `TraderAdapter` and `WtEngine`.

```mermaid
classDiagram
    class RiskParams {
        +uint32_t _order_times_boundary
        +uint32_t _order_stat_timespan
        +uint32_t _order_total_limits
        +uint32_t _cancel_times_boundary
        +uint32_t _cancel_stat_timespan
        +uint32_t _cancel_total_limits
    }

    class TraderAdapter {
        -bool _risk_mon_enabled
        -map<string, RiskParams> _risk_params_map
        -set<string> _exclude_codes
        +bool checkOrderLimits(string)
        +bool checkCancelLimits(string)
        +bool isTradeEnabled(string)
    }

    class WtEngine {
        -double _risk_volscale
        -uint32_t _risk_date
        +void setVolScale(double)
        +void writeRiskLog(string)
    }

    RiskParams --o TraderAdapter: Contains
    TraderAdapter --> WtEngine: Uses risk scale
```

### Example Configuration

Here's a sample risk management configuration:

```json
"riskmon": {
    "active": true,
    "policy": {
        "default": {
            "cancel_total_limits": 200,
            "cancel_times_boundary": 20,
            "cancel_stat_timespan": 10,
            "order_total_limits": 1000,
            "order_times_boundary": 50,
            "order_stat_timespan": 10
        },
        "SHFE.au": {
            "cancel_total_limits": 100,
            "cancel_times_boundary": 10,
            "cancel_stat_timespan": 5,
            "order_total_limits": 500,
            "order_times_boundary": 25,
            "order_stat_timespan": 5
        }
    }
}
```

The configuration parameters are:

| Parameter | Description |
|-----------|-------------|
| `cancel_total_limits` | Maximum number of cancellation operations allowed per contract |
| `cancel_times_boundary` | Maximum number of cancellations allowed within time span |
| `cancel_stat_timespan` | Time window (in seconds) for monitoring cancellation frequency |
| `order_total_limits` | Maximum number of orders allowed per contract |
| `order_times_boundary` | Maximum number of orders allowed within time span |
| `order_stat_timespan` | Time window (in seconds) for monitoring order frequency |

Sources: [src/WtCore/TraderAdapter.cpp:118-158](). [src/WtCore/TraderAdapter.h:86-100]().

## 3. Order Flow Control

WonderTrader implements order flow control to prevent excessive order submission and cancellations that could overload the exchange or lead to penalties. This is implemented in the `TraderAdapter` class.

### Order Rate Limiting

The order rate limiting mechanism tracks the number of orders placed within a configurable time window. If a contract exceeds the configured thresholds, it is added to an exclusion list and further orders for that contract are rejected.

```mermaid
flowchart TD
    Start[New Order Request] --> OrderCheck{Order limit check}
    OrderCheck -->|Allowed| UpdateStats[Update order statistics]
    UpdateStats --> PlaceOrder[Place order]
    OrderCheck -->|Rejected| LogError[Log error]
    LogError --> AddExclude[Add to exclude list]
    AddExclude --> End[Reject order]
    
    subgraph "Order Stats Tracking"
        Order[Order Time Cache]
        Boundary[Order Boundary]
        Timespan[Order Timespan]
    end
    
    Order --> OrderCheck
    Boundary --> OrderCheck
    Timespan --> OrderCheck
```

The key methods for order rate limiting are:

- `checkOrderLimits(const char* stdCode)` - Checks if an order for a given contract should be allowed based on configured limits
- `isTradeEnabled(const char* stdCode)` - Quickly checks if a contract is in the exclusion list

Sources: [src/WtCore/TraderAdapter.cpp:601-653](). [src/WtCore/TraderAdapter.cpp:444-449]().

### Cancellation Rate Limiting

Similar to order rate limiting, the system also controls the frequency of order cancellations to prevent overloading the exchange.

```mermaid
flowchart TD
    Start[Cancel Request] --> CancelCheck{Cancel limit check}
    CancelCheck -->|Allowed| UpdateStats[Update cancel statistics]
    UpdateStats --> SendCancel[Send cancel request]
    CancelCheck -->|Rejected| LogError[Log error]
    LogError --> AddExclude[Add to exclude list]
    AddExclude --> End[Reject cancel]
    
    subgraph "Cancel Stats Tracking"
        Cancel[Cancel Time Cache]
        Boundary[Cancel Boundary]
        Timespan[Cancel Timespan]
    end
    
    Cancel --> CancelCheck
    Boundary --> CancelCheck
    Timespan --> CancelCheck
```

The key method for cancellation rate limiting is:
- `checkCancelLimits(const char* stdCode)` - Checks if a cancellation for a given contract should be allowed based on configured limits

Sources: [src/WtCore/TraderAdapter.cpp:536-588](). [src/WtCore/TraderAdapter.cpp:1236-1252]().

## 4. Position Risk Control

WonderTrader implements position risk control to manage the size of positions taken by trading strategies. This is primarily implemented in the `WtEngine` class.

### Risk Scale Adjustment

The risk scale adjustment mechanism allows for dynamic scaling of position sizes based on risk factors. This is implemented through a risk scale factor `_risk_volscale` that is applied to target positions.

```mermaid
flowchart TD
    Strategy[Strategy Signal] --> Scale{Risk Scale}
    Scale -->|Apply Scale| AdjustedPos[Adjusted Position]
    AdjustedPos --> Execution[Execution]
    
    RiskMonitor[Risk Monitor] -->|Set Scale| Scale
    Config[Configuration] -->|Initial Scale| Scale
```

The risk scale adjustment is applied in these strategies:

- **CTA Strategies**: In `WtCtaEngine::on_schedule`, positions are scaled before being sent to the execution system
- **Selection Strategies**: In `WtSelEngine::handle_pos_change`, positions are scaled before being sent to the execution system

Sources: [src/WtCore/WtEngine.cpp:263-270](). [src/WtCore/WtCtaEngine.cpp:351-368](). [src/WtCore/WtSelEngine.cpp:444-458]().

### Action Rules and Position Limits

WonderTrader also implements action rules that control how positions can be opened or closed. These rules can limit the total positions that can be opened in a trading day.

```mermaid
flowchart TD
    subgraph "Position Limits"
        LimitTotal["Total Position Limit"]
        LimitLong["Long Position Limit"]
        LimitShort["Short Position Limit"]
    end
    
    subgraph "Action Rules"
        OpenRule["Open Position Rule"]
        CloseRule["Close Position Rule"]
        CloseToday["Close Today Rule"]
        CloseYesterday["Close Yesterday Rule"]
    end
    
    Signal[Trading Signal] --> CheckLimits{Check Position Limits}
    CheckLimits -->|Within Limits| ApplyRules{Apply Action Rules}
    CheckLimits -->|Exceeded| RejectSignal[Reject Signal]
    
    ApplyRules -->|Allowed| ExecuteOrder[Execute Order]
    ApplyRules -->|Rejected| LogWarning[Log Warning]
    
    LimitTotal --> CheckLimits
    LimitLong --> CheckLimits
    LimitShort --> CheckLimits
    
    OpenRule --> ApplyRules
    CloseRule --> ApplyRules
    CloseToday --> ApplyRules
    CloseYesterday --> ApplyRules
```

Sources: [src/WtCore/TraderAdapter.cpp:655-946](). [src/WtCore/TraderAdapter.cpp:947-1234]().

## 5. Self-Matching Prevention

WonderTrader includes mechanisms to prevent self-matching, where an algorithm could inadvertently trade against its own orders. This is implemented in the `TraderAdapter` class.

```mermaid
flowchart TD
    Tick[Market Tick] --> TradeCheck{Check for self-matching}
    TradeCheck -->|Self-matched| AddToList[Add contract to self-match list]
    AddToList --> BlockTrades[Block future trades]
    TradeCheck -->|Not self-matched| ContinueTrading[Continue trading]
    
    NewOrder[New Order] --> MatchCheck{Is contract self-matched?}
    MatchCheck -->|Yes| RejectOrder[Reject Order]
    MatchCheck -->|No| PlaceOrder[Place Order]
```

The key components of self-matching prevention are:
- `_self_matches` - A set of contracts that have experienced self-matching
- `_ignore_sefmatch` - A configuration flag to disable self-matching prevention
- `checkSelfMatch` - A method to detect if a trade represents a self-match
- `isSelfMatched` - A method to check if a contract is in the self-match list

Sources: [src/WtCore/TraderAdapter.cpp:655-664](). [src/WtCore/TraderAdapter.h:173-182]().

## 6. Risk Monitoring

WonderTrader implements a risk monitoring system that tracks trading activities and can take corrective actions when risk thresholds are exceeded.

### Risk Monitor Initialization

The risk monitoring system is initialized during the startup of trading engines:

```mermaid
sequenceDiagram
    participant C as "Configuration"
    participant E as "WtEngine"
    participant RM as "RiskMonitor"
    participant TA as "TraderAdapter"
    
    C->>E: Load configuration
    E->>RM: init_riskmon()
    RM->>RM: Initialize monitors
    RM->>TA: Set risk parameters
    RM->>RM: Start monitoring thread
```

Sources: [src/WtCore/WtEngine.cpp:299-311](). [src/WtCore/WtEngine.h:50-71]().

### Risk Logging and Notification

The risk monitoring system logs risk events and can notify the trading system to take actions:

```mermaid
flowchart TD
    RiskEvent[Risk Event] --> LogEvent[Log Event]
    LogEvent --> Notification{Notify System?}
    Notification -->|Yes| SendNotification[Send Notification]
    Notification -->|No| Continue[Continue Monitoring]
    SendNotification --> Action[Take Action]
    
    subgraph "Actions"
        ScaleDown[Scale Down Positions]
        StopTrading[Stop Trading]
        RejectOrders[Reject New Orders]
    end
    
    Action --> ScaleDown
    Action --> StopTrading
    Action --> RejectOrders
```

Sources: [src/WtCore/WtEngine.cpp:235-241](). [src/WtCore/WtCtaEngine.cpp:183-188]().

## 7. Risk Management Integration

The risk management system is integrated throughout the WonderTrader architecture, with hooks in various components to enforce risk controls:

```mermaid
classDiagram
    class WtEngine {
        +double _risk_volscale
        +setVolScale(double)
        +writeRiskLog(string)
    }
    
    class TraderAdapter {
        -bool _risk_mon_enabled
        -map<string, RiskParams> _risk_params_map
        +checkOrderLimits(string)
        +checkCancelLimits(string)
    }
    
    class WtCtaEngine {
        +handle_pos_change(string, string, double)
        +on_schedule(uint32_t, uint32_t)
    }
    
    class WtSelEngine {
        +handle_pos_change(string, string, double)
    }
    
    class WtHftEngine {
        +handle_entrust(uint32_t, int32_t, bool)
    }
    
    class ActionPolicyMgr {
        +getActionRules(string)
    }
    
    class WtRiskMonitor {
        +run()
        +check_risk()
    }
    
    WtEngine <|-- WtCtaEngine
    WtEngine <|-- WtSelEngine
    WtEngine <|-- WtHftEngine
    
    WtEngine --> WtRiskMonitor: Uses
    TraderAdapter --> ActionPolicyMgr: Uses
    WtCtaEngine --> TraderAdapter: Uses
    WtSelEngine --> TraderAdapter: Uses
    WtHftEngine --> TraderAdapter: Uses
```

### Key Integration Points

1. **Order Entry Points**
   - `TraderAdapter::buy` and `TraderAdapter::sell` methods check risk limits before placing orders
   - Strategy engines apply risk scale to position sizes

2. **Position Updates**
   - `WtEngine::do_set_position` applies risk controls to position updates

3. **Order Cancellation**
   - `TraderAdapter::doCancel` checks cancellation limits before submitting cancellations

4. **Risk Scaling**
   - `WtEngine::setVolScale` provides a centralized way to adjust risk exposure

Sources: [src/WtCore/TraderAdapter.cpp:655-664](). [src/WtCore/WtEngine.cpp:235-271](). [src/WtCore/WtCtaEngine.cpp:410-473]().

## 8. Conclusion

WonderTrader's risk management system provides a comprehensive framework for controlling trading risks through multiple mechanisms:

1. **Order and Cancellation Rate Limiting** - Prevents excessive market interactions
2. **Position Size Control** - Limits exposure through position limits and risk scaling
3. **Self-Matching Prevention** - Avoids potentially costly self-trades
4. **Risk Monitoring** - Provides ongoing surveillance of trading activities

This multi-layered approach helps ensure strategies trade safely within defined risk parameters. The risk management system is highly configurable, allowing users to tailor the risk controls to their specific needs and risk tolerance.

Sources: [src/WtCore/TraderAdapter.cpp](). [src/WtCore/WtEngine.cpp](). [src/WtCore/WtCtaEngine.cpp](). [src/WtCore/WtSelEngine.cpp]().

---

# Page: Backtesting

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/HisDataReplayer.cpp](src/WtBtCore/HisDataReplayer.cpp)
- [src/WtBtCore/HisDataReplayer.h](src/WtBtCore/HisDataReplayer.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtBtPorter/PorterDefs.h](src/WtBtPorter/PorterDefs.h)
- [src/WtBtPorter/WtBtPorter.cpp](src/WtBtPorter/WtBtPorter.cpp)
- [src/WtBtPorter/WtBtPorter.h](src/WtBtPorter/WtBtPorter.h)
- [src/WtBtPorter/WtBtRunner.cpp](src/WtBtPorter/WtBtRunner.cpp)
- [src/WtBtPorter/WtBtRunner.h](src/WtBtPorter/WtBtRunner.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)
- [src/WtPorter/PorterDefs.h](src/WtPorter/PorterDefs.h)
- [src/WtPorter/WtPorter.cpp](src/WtPorter/WtPorter.cpp)
- [src/WtPorter/WtPorter.h](src/WtPorter/WtPorter.h)
- [src/WtPorter/WtRtRunner.cpp](src/WtPorter/WtRtRunner.cpp)
- [src/WtPorter/WtRtRunner.h](src/WtPorter/WtRtRunner.h)

</details>



The WonderTrader backtesting system provides a comprehensive framework for simulating trading strategies using historical data. It supports various types of strategies including CTA (Commodity Trading Advisor), HFT (High-Frequency Trading), SEL (Selection), and UFT (Ultra-Fast Trading) with different replay modes and execution simulation techniques. This document describes the architecture, components, and functionality of the backtesting system.

For information about running strategies in live trading, see the [Trading Engines](#2) document.

## Architecture Overview

The backtesting system is built around the `HisDataReplayer` class, which manages historical data and drives the simulation process. Strategy testing is performed through specialized "mockers" that implement the strategy interfaces but simulate execution instead of sending real orders.

```mermaid
flowchart TD
    subgraph "Configuration"
        Config["Configuration Files"]
        HistData["Historical Data"]
        Strategies["Strategy Parameters"]
    end
    
    subgraph "Backtesting Core"
        WtBtCore["WtBtCore"]
        HisDataReplayer["HisDataReplayer"]
        StrategyMockers["Strategy Mockers"]
    end
    
    subgraph "Strategy Mockers"
        CtaMocker["CtaMocker - CTA Strategy"]
        HftMocker["HftMocker - HFT Strategy"]
        SelMocker["SelMocker - SEL Strategy"]
        UftMocker["UftMocker - UFT Strategy"]
    end
    
    subgraph "Data Management"
        DataStorage["Data Storage"]
        DataCaching["Data Caching"]
        DataAdjustment["Data Adjustment"]
    end
    
    subgraph "Output Analysis"
        Results["Trading Results"]
        Metrics["Performance Metrics"]
        Visualization["Performance Visualization"]
    end
    
    Config --> WtBtCore
    HistData --> HisDataReplayer
    Strategies --> StrategyMockers
    
    WtBtCore --> HisDataReplayer
    HisDataReplayer --> StrategyMockers
    
    HisDataReplayer --> DataCaching
    DataStorage --> DataCaching
    DataCaching --> DataAdjustment
    
    StrategyMockers --> Results
    Results --> Metrics
    Metrics --> Visualization
    
    CtaMocker --> Results
    HftMocker --> Results
    SelMocker --> Results
    UftMocker --> Results
```

Sources: [src/WtBtCore/HisDataReplayer.cpp](src/WtBtCore/HisDataReplayer.cpp), [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp), [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp), [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp), [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)

## Backtesting Process Flow

The backtesting process follows a series of steps from initialization to analysis:

```mermaid
sequenceDiagram
    participant User as "User/Application"
    participant WtBtPorter as "WtBtPorter"
    participant WtBtRunner as "WtBtRunner"
    participant HisDataReplayer as "HisDataReplayer"
    participant CtaMocker as "CtaMocker"
    participant DataSource as "Data Sources"
    
    User->>WtBtPorter: init_backtest()
    WtBtPorter->>WtBtRunner: init()
    User->>WtBtPorter: config_backtest()
    WtBtPorter->>WtBtRunner: config()
    WtBtRunner->>HisDataReplayer: init()
    User->>WtBtPorter: init_cta_mocker()
    WtBtPorter->>WtBtRunner: initCtaMocker()
    WtBtRunner->>CtaMocker: new CtaMocker()
    
    User->>WtBtPorter: set_time_range()
    WtBtPorter->>WtBtRunner: set_time_range()
    WtBtRunner->>HisDataReplayer: set_time_range()
    
    User->>WtBtPorter: run_backtest()
    WtBtPorter->>WtBtRunner: run()
    WtBtRunner->>HisDataReplayer: prepare()
    HisDataReplayer->>CtaMocker: handle_init()
    
    HisDataReplayer->>DataSource: Load historical data
    DataSource-->>HisDataReplayer: Historical data
    
    HisDataReplayer->>HisDataReplayer: run()
    
    loop Simulation Loop
        HisDataReplayer->>CtaMocker: handle_session_begin()
        HisDataReplayer->>HisDataReplayer: replay data
        HisDataReplayer->>CtaMocker: handle_tick()/handle_bar()
        CtaMocker->>CtaMocker: on_tick()/on_bar()
        CtaMocker->>CtaMocker: process signals
        CtaMocker->>CtaMocker: simulate execution
        HisDataReplayer->>CtaMocker: handle_session_end()
    end
    
    HisDataReplayer->>CtaMocker: handle_replay_done()
    CtaMocker->>CtaMocker: dump_outputs()
    CtaMocker-->>User: Trading results
```

Sources: [src/WtBtPorter/WtBtPorter.cpp:114-118](src/WtBtPorter/WtBtPorter.cpp), [src/WtBtCore/HisDataReplayer.cpp:646-673](src/WtBtCore/HisDataReplayer.cpp), [src/WtBtCore/CtaMocker.cpp:622-691](src/WtBtCore/CtaMocker.cpp)

## Historical Data Management

The backtesting system can load historical data from various sources:

1. **Binary files** - Custom binary format for efficient storage and loading
2. **CSV files** - Standard text format for easy interoperability
3. **External loaders** - Custom data loaders implemented through callbacks

Data types supported include:
- Bar data (for different time periods: day, minute, etc.)
- Tick data (for more detailed simulations)
- Order details, queues, and transactions (for HFT simulations)

### Data Caching

To improve performance, the system caches loaded data in memory:

```mermaid
flowchart TD
    subgraph "Data Sources"
        BinFiles["Binary Files"]
        CSVFiles["CSV Files"]
        ExtLoaders["External Loaders"]
    end
    
    subgraph "Data Caching"
        BarCache["Bar Data Cache"]
        TickCache["Tick Data Cache"]
        OrdDtlCache["Order Detail Cache"]
        OrdQueCache["Order Queue Cache"]
        TransCache["Transaction Cache"]
    end
    
    subgraph "Data Processing"
        DataAdjustment["Data Adjustment\n(Stock Splits/Dividends)"]
        FuturesIntegration["Futures Integration\n(Continuous Contracts)"]
    end
    
    BinFiles -->|"cacheRawBarsFromBin()"| BarCache
    CSVFiles -->|"cacheRawBarsFromCSV()"| BarCache
    ExtLoaders -->|"cacheFinalBarsFromLoader()"| BarCache
    
    BinFiles -->|"cacheRawTicksFromBin()"| TickCache
    CSVFiles -->|"cacheRawTicksFromCSV()"| TickCache
    ExtLoaders -->|"cacheRawTicksFromLoader()"| TickCache
    
    BinFiles -->|"cacheRawOrdDtlFromBin()"| OrdDtlCache
    BinFiles -->|"cacheRawOrdQueFromBin()"| OrdQueCache
    BinFiles -->|"cacheRawTransFromBin()"| TransCache
    
    BarCache --> DataAdjustment
    BarCache --> FuturesIntegration
```

Sources: [src/WtBtCore/HisDataReplayer.cpp:260-314](src/WtBtCore/HisDataReplayer.cpp), [src/WtBtCore/HisDataReplayer.h:176-183](src/WtBtCore/HisDataReplayer.h)

## Replay Modes

The backtesting system supports three main replay modes:

| Mode | Method | Description |
|------|--------|-------------|
| Bar-by-bar | `run_by_bars()` | Replays historical bar data, triggering callbacks at each bar's completion |
| Tick-by-tick | `run_by_ticks()` | Replays tick data for more detailed simulation, especially useful for HFT strategies |
| Task-based | `run_by_tasks()` | Runs simulation based on scheduled tasks (daily, weekly, monthly, etc.) |

Each mode provides different levels of detail and performance characteristics:

```mermaid
flowchart LR
    subgraph "Replay Modes"
        direction TB
        BarMode["Bar Mode\n(run_by_bars)"]
        TickMode["Tick Mode\n(run_by_ticks)"]
        TaskMode["Task Mode\n(run_by_tasks)"]
    end
    
    subgraph "Use Cases"
        direction TB
        CTAStrat["CTA Strategies"]
        HFTStrat["HFT Strategies"]
        SELStrat["SEL Strategies"]
        UFTStrat["UFT Strategies"]
    end
    
    BarMode --> CTAStrat
    BarMode --> SELStrat
    TickMode --> HFTStrat
    TickMode --> UFTStrat
    TaskMode --> SELStrat
```

Sources: [src/WtBtCore/HisDataReplayer.cpp:739-768](src/WtBtCore/HisDataReplayer.cpp), [src/WtBtCore/HisDataReplayer.cpp:769-936](src/WtBtCore/HisDataReplayer.cpp), [src/WtBtCore/HisDataReplayer.cpp:937-1220](src/WtBtCore/HisDataReplayer.cpp)

## Strategy Mocker Implementation

Each strategy type has a dedicated mocker implementation that simulates the strategy execution:

### CTA Mocker

The `CtaMocker` class implements the CTA strategy interface and simulates the execution of CTA strategies:

```mermaid
classDiagram
    class ICtaStraCtx {
        <<interface>>
        +stra_enter_long()
        +stra_exit_long()
        +stra_enter_short()
        +stra_exit_short()
        +stra_get_bars()
        +stra_get_ticks()
        +stra_get_position()
    }
    
    class IDataSink {
        <<interface>>
        +handle_tick()
        +handle_bar_close()
        +handle_init()
        +handle_session_begin()
        +handle_session_end()
        +handle_replay_done()
    }
    
    class CtaMocker {
        -_name: string
        -_strategy: CtaStrategy*
        -_pos_map: PosMap
        -_sig_map: SigMap
        -_fund_info: FundInfo
        -_init_fund: double
        +dump_outputs()
        +dump_stradata()
        +dump_chartdata()
        +on_init()
        +on_tick()
        +on_bar()
    }
    
    ICtaStraCtx <|-- CtaMocker
    IDataSink <|-- CtaMocker
```

Sources: [src/WtBtCore/CtaMocker.h:66-93](src/WtBtCore/CtaMocker.h), [src/WtBtCore/CtaMocker.cpp:58-80](src/WtBtCore/CtaMocker.cpp)

### HFT Mocker

The `HftMocker` class implements the HFT strategy interface and simulates the execution of high-frequency trading strategies:

```mermaid
classDiagram
    class IHftStraCtx {
        <<interface>>
        +stra_buy()
        +stra_sell()
        +stra_cancel()
        +stra_cancel_all()
        +stra_get_position()
    }
    
    class IDataSink {
        <<interface>>
        +handle_tick()
        +handle_bar_close()
        +handle_init()
        +handle_session_begin()
        +handle_session_end()
        +handle_replay_done()
        +handle_order_queue()
        +handle_order_detail()
        +handle_transaction()
    }
    
    class HftMocker {
        -_name: string
        -_strategy: HftStrategy*
        -_orders: OrderMap
        -_trades: TradeSet
        -_positions: PositionMap
        +dump_outputs()
        +on_init()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
    }
    
    IHftStraCtx <|-- HftMocker
    IDataSink <|-- HftMocker
```

Sources: [src/WtBtCore/HftMocker.h:118-135](src/WtBtCore/HftMocker.h), [src/WtBtCore/HftMocker.cpp:118-148](src/WtBtCore/HftMocker.cpp)

## Execution Simulation

The backtesting system simulates order execution with the following features:

### Slippage Models

The system supports different slippage models:

1. **Fixed slippage** - A fixed number of ticks is added to/subtracted from the price
2. **Ratio slippage** - Slippage is calculated as a percentage of the price

### Transaction Costs

Transaction costs can be simulated through:

1. **Fixed fees** - A fixed amount per trade
2. **Percentage fees** - A percentage of the trade value
3. **Tiered fee structures** - Different fee levels based on trade size or other factors

### Order Matching

Order matching simulation varies by strategy type:

- **CTA strategies** - Simpler matching, assuming orders are executed at the next available price plus slippage
- **HFT strategies** - More detailed matching, processing order book events and simulating market impact

```mermaid
flowchart TD
    subgraph "Order Generation"
        Strategy["Strategy Signal"]
        TargetPos["Target Position"]
    end
    
    subgraph "Order Processing"
        OrderGen["Order Generator"]
        Slippage["Slippage Model"]
        TransCost["Transaction Costs"]
    end
    
    subgraph "Execution"
        Matching["Order Matching"]
        PosUpdate["Position Update"]
        PnLCalc["P&L Calculation"]
    end
    
    Strategy --> TargetPos
    TargetPos --> OrderGen
    OrderGen --> Slippage
    Slippage --> TransCost
    TransCost --> Matching
    Matching --> PosUpdate
    PosUpdate --> PnLCalc
    PnLCalc --> Strategy
```

Sources: [src/WtBtCore/CtaMocker.cpp:83-93](src/WtBtCore/CtaMocker.cpp), [src/WtBtCore/HftMocker.cpp:341-429](src/WtBtCore/HftMocker.cpp)

## Performance Analysis

After a backtest is completed, the system generates various outputs to analyze strategy performance:

### Output Files

The system generates several output files:

| File | Description |
|------|-------------|
| trades.csv | Record of all individual trades |
| closes.csv | Record of closed positions |
| funds.csv | Daily fund performance |
| signals.csv | Trading signals generated |
| positions.csv | Daily position snapshot |
| {strategy}.json | Strategy data in JSON format |
| btchart.json | Chart configuration for visualization |
| indice.csv | Technical indicators values |
| marks.csv | Chart markers for visualization |

### Performance Metrics

Performance metrics calculated include:

- Total profit/loss
- Maximum drawdown
- Profit factor
- Win rate
- Sharpe ratio
- Average winning/losing trade

```mermaid
flowchart TD
    subgraph "Trading Data"
        Trades["Trade Records"]
        Positions["Position Management"]
    end
    
    subgraph "Output Generation"
        TradeLog["trades.csv"]
        CloseLog["closes.csv"]
        FundLog["funds.csv"]
        PosLog["positions.csv"]
        SigLog["signals.csv"]
        JsonData["strategy.json"]
        ChartData["btchart.json"]
    end
    
    subgraph "Analysis"
        PerfMetrics["Performance Metrics"]
        Charts["Performance Charts"]
    end
    
    Trades --> TradeLog
    Trades --> CloseLog
    Positions --> PosLog
    Positions --> FundLog
    Trades --> SigLog
    
    TradeLog --> PerfMetrics
    CloseLog --> PerfMetrics
    FundLog --> PerfMetrics
    
    PerfMetrics --> Charts
    JsonData --> Charts
    ChartData --> Charts
```

Sources: [src/WtBtCore/CtaMocker.cpp:339-392](src/WtBtCore/CtaMocker.cpp), [src/WtBtCore/HftMocker.cpp:472-518](src/WtBtCore/HftMocker.cpp)

## API and Extension

### C API Interface

The `WtBtPorter` module provides a C API for integration with other programming languages:

```mermaid
flowchart LR
    subgraph "C API (WtBtPorter)"
        InitFuncs["Initialization Functions\n- init_backtest()\n- config_backtest()"]
        ConfigFuncs["Configuration Functions\n- set_time_range()\n- enable_tick()"]
        RunFuncs["Execution Functions\n- run_backtest()\n- stop_backtest()"]
        StratFuncs["Strategy Functions\n- init_cta_mocker()\n- init_hft_mocker()"]
        DataFuncs["Data Functions\n- register_ext_data_loader()\n- feed_raw_bars()"]
    end
    
    subgraph "Core Implementation"
        WtBtRunner["WtBtRunner"]
        HisDataReplayer["HisDataReplayer"]
        CtaMocker["CtaMocker"]
        HftMocker["HftMocker"]
        SelMocker["SelMocker"]
    end
    
    InitFuncs --> WtBtRunner
    ConfigFuncs --> WtBtRunner
    RunFuncs --> WtBtRunner
    StratFuncs --> WtBtRunner
    DataFuncs --> WtBtRunner
    
    WtBtRunner --> HisDataReplayer
    WtBtRunner --> CtaMocker
    WtBtRunner --> HftMocker
    WtBtRunner --> SelMocker
```

Sources: [src/WtBtPorter/WtBtPorter.cpp:79-126](src/WtBtPorter/WtBtPorter.cpp), [src/WtBtPorter/WtBtPorter.h:18-63](src/WtBtPorter/WtBtPorter.h)

### External Data Loaders

The system supports external data loaders through callback functions:

```cpp
// Register external data loaders
void register_ext_data_loader(
    FuncLoadFnlBars fnlBarLoader,    // Final bar data loader
    FuncLoadRawBars rawBarLoader,    // Raw bar data loader
    FuncLoadAdjFactors fctLoader,    // Adjustment factor loader
    FuncLoadRawTicks tickLoader,     // Raw tick data loader
    bool bAutoTrans                  // Auto transform to internal format
);
```

These callbacks allow integration with custom data sources or formats.

Sources: [src/WtBtPorter/WtBtPorter.cpp:64-67](src/WtBtPorter/WtBtPorter.cpp), [src/WtBtPorter/WtBtPorter.h:30](src/WtBtPorter/WtBtPorter.h)

## Configuration

The backtesting system is configured through JSON configuration files.

### Main Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| mode | Data mode (storage, bin, wtp) |
| path | Base directory for data |
| stime | Start time for backtesting |
| etime | End time for backtesting |
| tick | Enable tick-level simulation |
| adjust_flag | Adjustment flags for stock data |
| align_by_section | Align resampled bars by section |
| basefiles | Path to base data files (sessions, commodities, contracts) |
| fees | Path to fee configuration |
| adjfactor | Path to adjustment factor data |

### Example Configuration

```json
{
  "mode": "storage",
  "path": "./storage/",
  "stime": 20190101090000,
  "etime": 20191231150000,
  "tick": true,
  "adjust_flag": 1,
  "cache_clear_days": 0,
  "basefiles": {
    "session": "sessions.json",
    "commodity": "commodities.json",
    "contract": "contracts.json",
    "holiday": "holidays.json",
    "hot": "hots.json",
    "second": "seconds.json"
  },
  "fees": "fees.json",
  "adjfactor": "adjfactors.json"
}
```

Sources: [src/WtBtCore/HisDataReplayer.cpp:169-222](src/WtBtCore/HisDataReplayer.cpp)

## Conclusion

The WonderTrader backtesting system provides a flexible and comprehensive framework for testing trading strategies with historical data. It supports multiple strategy types, data sources, and simulation modes to accommodate various trading approaches. The system includes detailed performance analysis tools and an extensible API for integration with external systems.

For implementing actual trading strategies, please refer to the [Strategy Development](#3) guide. For details on data management, see the [Data Management](#4) document.

---

# Page: Backtesting Framework

# Backtesting Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/WtBtCore/HisDataReplayer.cpp](src/WtBtCore/HisDataReplayer.cpp)
- [src/WtBtCore/HisDataReplayer.h](src/WtBtCore/HisDataReplayer.h)
- [src/WtBtPorter/PorterDefs.h](src/WtBtPorter/PorterDefs.h)
- [src/WtBtPorter/WtBtPorter.cpp](src/WtBtPorter/WtBtPorter.cpp)
- [src/WtBtPorter/WtBtPorter.h](src/WtBtPorter/WtBtPorter.h)
- [src/WtBtPorter/WtBtRunner.cpp](src/WtBtPorter/WtBtRunner.cpp)
- [src/WtBtPorter/WtBtRunner.h](src/WtBtPorter/WtBtRunner.h)
- [src/WtPorter/PorterDefs.h](src/WtPorter/PorterDefs.h)
- [src/WtPorter/WtPorter.cpp](src/WtPorter/WtPorter.cpp)
- [src/WtPorter/WtPorter.h](src/WtPorter/WtPorter.h)
- [src/WtPorter/WtRtRunner.cpp](src/WtPorter/WtRtRunner.cpp)
- [src/WtPorter/WtRtRunner.h](src/WtPorter/WtRtRunner.h)

</details>



The WonderTrader Backtesting Framework provides a high-performance environment for simulating and evaluating trading strategies using historical data. It supports backtesting of various strategy types (CTA, HFT, and SEL) with multiple data granularities, from tick-level to bar-level data. This page explains the architecture, initialization process, and execution modes of the backtesting system.

For information about how to implement specific strategy types for backtesting, see [Strategy Mocking](#6.2). For backtesting result analysis, see [Performance Analysis](#6.3).

## 1. Architecture Overview

The backtesting framework is built around a central historical data replayer that feeds historical data to strategy mockers, which simulate the behavior of actual trading strategies.

```mermaid
graph TD
    subgraph "Core Components"
        HisReplayer["HisDataReplayer"]
        WtBtRunner["WtBtRunner"]
        WtBtPorter["WtBtPorter<br>(External API)"]
        
        subgraph "Strategy Mockers"
            CtaMocker["CtaMocker"]
            HftMocker["HftMocker"]
            SelMocker["SelMocker"]
        end
        
        subgraph "Data Sources"
            Storage["DataStorage"]
            ExtLoader["External<br>DataLoader"]
        end
    end
    
    subgraph "User Code"
        Strategy["Strategy<br>Implementation"]
        Config["Configuration"]
    end
    
    Config --> WtBtRunner
    WtBtPorter --> WtBtRunner
    WtBtRunner --> HisReplayer
    Strategy --> CtaMocker
    Strategy --> HftMocker
    Strategy --> SelMocker
    
    HisReplayer --> CtaMocker
    HisReplayer --> HftMocker
    HisReplayer --> SelMocker
    
    Storage --> HisReplayer
    ExtLoader --> HisReplayer
```

Sources: [src/WtBtCore/HisDataReplayer.h:153-573](), [src/WtBtPorter/WtBtRunner.h:37-196]()

### Key Components

1. **HisDataReplayer**: Core engine that loads and replays historical data chronologically to simulate market conditions
2. **WtBtRunner**: Manages the backtesting process and coordinates between different components
3. **Strategy Mockers**: Simulate different types of strategies (CTA, HFT, SEL) in the backtesting environment
4. **WtBtPorter**: Provides a C-style API for external applications to interact with the backtesting framework
5. **Data Sources**: Historical data can be loaded from built-in storage or through external data loaders

## 2. Initialization Process

The backtesting framework requires proper initialization before running backtests. This involves setting up the environment, configuring the data sources, and initializing the strategy mockers.

```mermaid
sequenceDiagram
    participant Client
    participant Porter as WtBtPorter
    participant Runner as WtBtRunner
    participant Replayer as HisDataReplayer
    participant Mocker as Strategy Mocker
    
    Client->>Porter: init_backtest(logProfile, isFile, outDir)
    Porter->>Runner: init(logProfile, isFile, outDir)
    
    Client->>Porter: config_backtest(cfgFile, isFile)
    Porter->>Runner: config(cfgFile, isFile)
    Runner->>Replayer: init(cfg)
    
    Client->>Porter: register_callbacks()
    Porter->>Runner: registerCallbacks()
    
    Client->>Porter: init_cta_mocker(name, slippage)
    Porter->>Runner: initCtaMocker(name, slippage)
    Runner->>Mocker: new CtaMocker()
    Runner->>Replayer: register_sink(mocker)
    
    Client->>Porter: set_time_range(stime, etime)
    Porter->>Runner: set_time_range(stime, etime)
    Runner->>Replayer: set_time_range(stime, etime)
    
    Client->>Porter: run_backtest(bNeedDump, bAsync)
    Porter->>Runner: run(bNeedDump, bAsync)
    Runner->>Replayer: prepare()
    Runner->>Replayer: run(bNeedDump)
```

Sources: [src/WtBtPorter/WtBtPorter.cpp:79-127](), [src/WtBtRunner/WtBtRunner.cpp:439-467](), [src/WtBtCore/HisDataReplayer.cpp:169-296]()

### Initialization Steps

1. **Environment Setup**: Initialize the logging system and output directories
   ```cpp
   void init_backtest(const char* logProfile, bool isFile, const char* outDir)
   ```

2. **Configuration**: Load and parse the configuration file
   ```cpp
   void config_backtest(const char* cfgfile, bool isFile)
   ```

3. **Register Callbacks**: Set up callback functions for strategy events
   ```cpp
   void register_cta_callbacks(FuncStraInitCallback cbInit, ...)
   ```

4. **Create Strategy Mockers**: Initialize strategy mockers for simulation
   ```cpp
   CtxHandler init_cta_mocker(const char* name, int slippage)
   ```

5. **Set Time Range**: Define the time period for backtesting
   ```cpp
   void set_time_range(WtUInt64 stime, WtUInt64 etime)
   ```

6. **Run Backtest**: Start the backtesting process
   ```cpp
   void run_backtest(bool bNeedDump, bool bAsync)
   ```

## 3. Data Management

The backtesting framework handles various types of historical data including bars (candles), ticks, order details, and transactions. Data can be loaded from built-in storage or through external data loaders.

```mermaid
graph TD
    subgraph "Data Sources"
        BuiltIn["Built-in Storage"]
        ExtLoader["External Data Loader"]
        CSVFiles["CSV Files"]
        BinFiles["Binary Files"]
    end
    
    subgraph "Data Types"
        Bars["Bar Data (Klines)"]
        Ticks["Tick Data"]
        OrdDtl["Order Details"]
        OrdQue["Order Queue"]
        Trans["Transactions"]
        AdjFcts["Adjustment Factors"]
    end
    
    subgraph "Cache"
        BarsCache["Bars Cache"]
        TicksCache["Ticks Cache"]
        OtherCache["Other Data Cache"]
    end
    
    subgraph "Data Access"
        GetBars["get_kline_slice()"]
        GetTicks["get_tick_slice()"]
        GetOrdDtl["get_order_detail_slice()"]
        GetOrdQue["get_order_queue_slice()"]
        GetTrans["get_transaction_slice()"]
    end
    
    BuiltIn --> Bars
    BuiltIn --> Ticks
    BuiltIn --> OrdDtl
    BuiltIn --> OrdQue
    BuiltIn --> Trans
    
    ExtLoader --> Bars
    ExtLoader --> Ticks
    ExtLoader --> AdjFcts
    
    CSVFiles --> Bars
    CSVFiles --> Ticks
    
    BinFiles --> Bars
    BinFiles --> Ticks
    BinFiles --> OrdDtl
    BinFiles --> OrdQue
    BinFiles --> Trans
    
    Bars --> BarsCache
    Ticks --> TicksCache
    OrdDtl --> OtherCache
    OrdQue --> OtherCache
    Trans --> OtherCache
    
    BarsCache --> GetBars
    TicksCache --> GetTicks
    OtherCache --> GetOrdDtl
    OtherCache --> GetOrdQue
    OtherCache --> GetTrans
```

Sources: [src/WtBtCore/HisDataReplayer.cpp:262-312](), [src/WtBtCore/HisDataReplayer.h:216-224](), [src/WtBtPorter/WtBtPorter.cpp:62-77]()

### External Data Loading

The framework supports plugging in external data loaders to provide historical data. This is useful when you have custom data sources or formats.

```cpp
void register_ext_data_loader(
    FuncLoadFnlBars fnlBarLoader,     // Final bar data loader
    FuncLoadRawBars rawBarLoader,     // Raw bar data loader
    FuncLoadAdjFactors fctLoader,     // Adjustment factors loader
    FuncLoadRawTicks tickLoader,      // Tick data loader
    bool bAutoTrans                   // Auto-translation flag
)
```

The external data loading process involves:

1. Registering loader callback functions
2. The replayer calling these functions when data is needed
3. The loader providing the data through callback functions

### Data Caching

The backtesting framework caches historical data in memory for faster access during backtesting:

```cpp
typedef wt_hashmap<std::string, HftDataList<WTSTickStruct>> TickCache;
typedef wt_hashmap<std::string, BarsListPtr> BarsCache;
```

Data is cached by instrument code and period, and accessed through various getter methods:

```cpp
WTSKlineSlice* get_kline_slice(const char* stdCode, const char* period, uint32_t count);
WTSTickSlice* get_tick_slice(const char* stdCode, uint32_t count, uint64_t etime = 0);
```

## 4. Strategy Simulation

The backtesting framework simulates trading strategies using specialized "mocker" classes that replicate the behavior of live trading engines.

```mermaid
graph TD
    subgraph "Strategy Mockers"
        CtaMocker["CtaMocker<br>(Standard Trading)"]
        HftMocker["HftMocker<br>(High-Frequency)"]
        SelMocker["SelMocker<br>(Stock Selection)"]
    end
    
    subgraph "Callback Functions"
        InitCallback["on_init()"]
        TickCallback["on_tick()"]
        BarCallback["on_bar()"]
        CalcCallback["on_calc()"]
        SessionCallback["on_session_event()"]
    end
    
    subgraph "Simulated Actions"
        OrderActions["Order Processing"]
        PositionMgmt["Position Management"]
        TradingRecord["Trading Records"]
        FundAccounting["Fund Accounting"]
    end
    
    HisReplayer["HisDataReplayer"] --> CtaMocker
    HisReplayer --> HftMocker
    HisReplayer --> SelMocker
    
    CtaMocker --> InitCallback
    CtaMocker --> TickCallback
    CtaMocker --> BarCallback
    CtaMocker --> CalcCallback
    CtaMocker --> SessionCallback
    
    HftMocker --> InitCallback
    HftMocker --> TickCallback
    HftMocker --> BarCallback
    HftMocker --> SessionCallback
    
    SelMocker --> InitCallback
    SelMocker --> TickCallback
    SelMocker --> BarCallback
    SelMocker --> CalcCallback
    SelMocker --> SessionCallback
    
    CtaMocker --> OrderActions
    CtaMocker --> PositionMgmt
    CtaMocker --> TradingRecord
    CtaMocker --> FundAccounting
    
    HftMocker --> OrderActions
    HftMocker --> PositionMgmt
    HftMocker --> TradingRecord
    
    SelMocker --> OrderActions
    SelMocker --> PositionMgmt
    SelMocker --> TradingRecord
    SelMocker --> FundAccounting
```

Sources: [src/WtBtPorter/WtBtRunner.cpp:269-315](), [src/WtBtPorter/WtBtPorter.cpp:167-180]()

### Strategy Types

The backtesting framework supports three types of strategies:

1. **CTA (Commodity Trading Advisor)**: Standard trading strategies with standard bar-based or tick-based signals
2. **HFT (High-Frequency Trading)**: Fast, low-latency trading strategies that operate on tick data
3. **SEL (Selection)**: Stock or instrument selection strategies, typically used for portfolio management

Each strategy type has its own mocker implementation and specific callback functions.

### Callback Functions

The strategy mockers communicate with strategy implementations through callback functions:

```cpp
// CTA callbacks
void register_cta_callbacks(
    FuncStraInitCallback cbInit,          // Strategy initialization
    FuncStraTickCallback cbTick,          // Tick data handler
    FuncStraCalcCallback cbCalc,          // Calculation period handler
    FuncStraBarCallback cbBar,            // Bar data handler
    FuncSessionEvtCallback cbSessEvt,     // Session event handler
    FuncStraCalcCallback cbCalcDone,      // Calculation completed handler
    FuncStraCondTriggerCallback cbCondTrigger // Condition trigger handler
)
```

## 5. Execution Modes

The backtesting framework supports multiple execution modes to simulate different trading scenarios.

```mermaid
graph TD
    subgraph "Execution Modes"
        BarMode["Bar Mode<br>run_by_bars()"]
        TickMode["Tick Mode<br>run_by_ticks()"]
        TaskMode["Task Mode<br>run_by_tasks()"]
    end
    
    subgraph "Time Control"
        TimeIterator["Time Iterator<br>Progress time step by step"]
    end
    
    subgraph "Data Flow"
        BarEvents["Bar Close Events"]
        TickEvents["Tick Events"]
        ScheduledEvents["Scheduled Events"]
    end
    
    subgraph "Strategy Execution"
        SignalGen["Signal Generation"]
        OrderExec["Order Execution"]
        PosUpdate["Position Update"]
    end
    
    BarMode --> TimeIterator
    TickMode --> TimeIterator
    TaskMode --> TimeIterator
    
    TimeIterator --> BarEvents
    TimeIterator --> TickEvents
    TimeIterator --> ScheduledEvents
    
    BarEvents --> SignalGen
    TickEvents --> SignalGen
    ScheduledEvents --> SignalGen
    
    SignalGen --> OrderExec
    OrderExec --> PosUpdate
```

Sources: [src/WtBtCore/HisDataReplayer.cpp:675-1220]()

### Bar Mode

In Bar Mode, the backtester iterates through historical bar data (candles) chronologically:

```cpp
void run_by_bars(bool bNeedDump = false)
```

This mode is typically used for strategies that make decisions based on completed price bars (candles). The system will:
1. Load the main bar series data
2. Progress through each bar chronologically
3. Optionally simulate tick data within each bar
4. Trigger strategy callbacks at each bar

### Tick Mode

In Tick Mode, the backtester replays historical tick data:

```cpp
void run_by_ticks(bool bNeedDump = false)
```

This mode provides the most detailed simulation, suitable for high-frequency trading strategies. The system will:
1. Load tick data for each trading day
2. Replay ticks in chronological order
3. Trigger strategy callbacks for each tick

### Task Mode

In Task Mode, the backtester executes according to scheduled tasks:

```cpp
void run_by_tasks(bool bNeedDump = false)
```

This mode is useful for strategies that run at specific times or intervals, such as:
- Daily rebalancing at market close
- Weekly portfolio adjustments
- Monthly strategy recalibration

## 6. Backtesting Workflow

The typical workflow for running a backtest involves several steps from initialization to result analysis.

```mermaid
sequenceDiagram
    actor User
    participant Config as Configuration
    participant Backtester as Backtesting Framework
    participant Strategy as Strategy Implementation
    participant DataSource as Data Source
    participant Results as Backtest Results
    
    User->>Config: Create configuration
    User->>Strategy: Implement strategy
    
    User->>Backtester: init_backtest()
    User->>Backtester: config_backtest()
    User->>Backtester: register_callbacks()
    
    User->>Backtester: init_cta_mocker()
    
    User->>Backtester: set_time_range()
    User->>Backtester: enable_tick()
    
    Backtester->>DataSource: Load historical data
    
    User->>Backtester: run_backtest()
    
    Backtester->>Strategy: handle_init()
    Backtester->>Strategy: handle_session_begin()
    
    loop For each time step
        Backtester->>DataSource: Get next data
        alt Bar Mode
            Backtester->>Strategy: handle_bar()
        else Tick Mode
            Backtester->>Strategy: handle_tick()
        else Task Mode
            Backtester->>Strategy: handle_schedule()
        end
        
        Strategy->>Backtester: Trading actions
        Backtester->>Results: Record trades and positions
    end
    
    Backtester->>Strategy: handle_session_end()
    Backtester->>Strategy: handle_replay_done()
    
    Backtester->>Results: Generate final performance metrics
    User->>Results: Analyze backtest results
```

Sources: [src/WtBtPorter/WtBtPorter.cpp:114-122](), [src/WtBtCore/HisDataReplayer.cpp:645-766]()

### Key Steps

1. **Initialization and Configuration**
   - Set up the environment, logging, and output directories
   - Load configuration from files or parameters
   - Register callback functions for strategy events

2. **Strategy Setup**
   - Create strategy mockers for simulation
   - Set time range and execution parameters
   - Enable/disable tick simulation

3. **Data Preparation**
   - Load historical data (bars, ticks, etc.)
   - Prepare data caches for quick access

4. **Backtest Execution**
   - Initialize strategy
   - Begin session
   - Replay data chronologically
   - Execute strategy logic through callbacks
   - Record trading actions and results
   - End session
   - Finalize backtest

5. **Result Analysis**
   - Generate performance metrics
   - Analyze trading statistics
   - Visualize results (see [Performance Analysis](#6.3))

## 7. Configuration Options

The backtesting framework offers numerous configuration options to customize the simulation environment.

| Option | Description | Default |
|--------|-------------|---------|
| `mode` | Data source mode (storage, bin, wtp) | N/A |
| `path` | Path to data storage | N/A |
| `stime` | Start time for backtesting (YYYYMMDDHHMMSS) | 0 |
| `etime` | End time for backtesting (YYYYMMDDHHMMSS) | 0 |
| `tick` | Enable tick simulation | true |
| `session` | Trading session template | "TRADING" |
| `trdtpl` | Trading day template | "CHINA" |
| `adjust_flag` | Price adjustment flags for stocks | 0 |
| `basefiles.session` | Path to session configuration | N/A |
| `basefiles.commodity` | Path to commodity configuration | N/A |
| `basefiles.contract` | Path to contract configuration | N/A |
| `basefiles.holiday` | Path to holiday configuration | N/A |
| `basefiles.hot` | Path to hot contract configuration | N/A |
| `cache_clear_days` | Days to keep unused cache data | 0 |
| `align_by_section` | Align resampled bars by section | false |
| `dont_simtick_if_notrade` | Don't simulate ticks if no trades | false |

Sources: [src/WtBtCore/HisDataReplayer.cpp:169-296]()

### Example Configuration

```json
{
  "replayer": {
    "mode": "storage",
    "path": "./storage/",
    "stime": 20200101090000,
    "etime": 20201231150000,
    "tick": true,
    "adjust_flag": 1,
    "cache_clear_days": 30,
    "basefiles": {
      "session": "./configs/sessions.json",
      "commodity": "./configs/commodities.json",
      "contract": "./configs/contracts.json",
      "holiday": "./configs/holidays.json",
      "hot": "./configs/hots.json"
    }
  }
}
```

## 8. Advanced Features

The backtesting framework includes several advanced features to enhance simulation accuracy and performance.

### Tick Simulation

When tick data is not available, the backtester can simulate ticks based on bar data:

```cpp
void simTicks(uint32_t uDate, uint32_t uTime, uint32_t endTDate = 0, int pxType = 0)
```

This creates synthetic tick data with open, high, low, and close prices within each bar period.

Sources: [src/WtBtCore/HisDataReplayer.cpp:1222-1366]()

### Price Adjustment

For stock backtesting, the framework supports price adjustment for splits and dividends:

```cpp
bool loadStkAdjFactorsFromFile(const char* adjfile)
bool loadStkAdjFactorsFromLoader()
```

Adjustment factors can be applied in different ways (specified by `adjust_flag`):
- Volume adjustment
- Amount adjustment
- Position adjustment

Sources: [src/WtBtCore/HisDataReplayer.cpp:300-403]()

### Custom Data Loading

External data loaders can be registered to provide historical data from custom sources:

```cpp
void register_ext_data_loader(FuncLoadFnlBars fnlBarLoader, FuncLoadRawBars rawBarLoader, 
                              FuncLoadAdjFactors fctLoader, FuncLoadRawTicks tickLoader, 
                              bool bAutoTrans)
```

This allows integration with proprietary or third-party data sources.

Sources: [src/WtBtPorter/WtBtPorter.cpp:64-72](), [src/WtBtRunner/WtBtRunner.cpp:98-182]()

## Summary

The WonderTrader Backtesting Framework provides a comprehensive environment for strategy simulation and performance evaluation. With support for multiple strategy types, data granularities, and execution modes, it offers a flexible platform for developing and testing trading strategies before deployment in live markets.

Key features include:
- Multiple execution modes (bar, tick, and task)
- Support for various strategy types (CTA, HFT, SEL)
- Flexible data loading from built-in storage or external sources
- Tick simulation for more accurate backtesting
- Price adjustment for stock backtesting
- Comprehensive performance analysis

By following the workflow and configuration options outlined in this document, traders and developers can effectively backtest their strategies using the WonderTrader framework.

---

# Page: Strategy Mocking

# Strategy Mocking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)

</details>



Strategy Mocking is a core component of WonderTrader's backtesting system that simulates how trading strategies perform against historical market data. Unlike traditional paper trading or live trading contexts, mockers simulate the entire lifecycle of strategies, order execution, and performance tracking to enable high-quality backtesting. For information about the broader backtesting framework, see [Backtesting Framework](#6.1).

## Overview of Strategy Mocking

The Strategy Mocking subsystem creates a simulated environment for trading strategies by implementing the same interfaces that live trading contexts use. This allows strategies to be developed once and used in both backtesting and live trading without modifications.

```mermaid
graph TD
    subgraph "Strategy Mocking System"
        HisDataReplayer["HisDataReplayer"] --> |"Market Data"| Mockers
        
        subgraph "Mockers"
            CtaMocker["CtaMocker"]
            HftMocker["HftMocker"]
            SelMocker["SelMocker"]
            UftMocker["UftMocker"]
        end
        
        Mockers --> |"Strategy Events"| Strategies
        
        subgraph "Strategies"
            CTAStrategy["CTA Strategy"]
            HFTStrategy["HFT Strategy"]
            SELStrategy["SEL Strategy"]
            UFTStrategy["UFT Strategy"]
        end
        
        Strategies --> |"Trading Signals"| Mockers
        Mockers --> |"Simulation Results"| OutputFiles
        
        subgraph "OutputFiles"
            TradesLog["trades.csv"]
            PositionLog["positions.csv"]
            FundLog["funds.csv"]
            SignalsLog["signals.csv"]
            ClosesLog["closes.csv"]
        end
    end
```

Sources: [src/WtBtCore/CtaMocker.cpp:607-680](). [src/WtBtCore/CtaMocker.cpp:338-392]().

## Strategy Mocker Types

WonderTrader provides four distinct strategy mockers, each tailored to a specific trading style:

| Mocker Type | Purpose | Main Data Types | Key Features |
|-------------|---------|----------------|--------------|
| CtaMocker | Simulates Commodity Trading Advisor strategies | Bars, Ticks | Position management, conditional orders |
| HftMocker | Simulates High-Frequency Trading strategies | Ticks, OrderDetails, OrderQueues, Transactions | Fast order execution, immediate feedback |
| SelMocker | Simulates Selection (portfolio) strategies | Bars, Ticks | Multi-instrument management, position allocation |
| UftMocker | Simulates Ultra-Fast Trading strategies | All market data types | Extremely low-latency simulation |

Each mocker implements its corresponding strategy context interface and the `IDataSink` interface to receive data from the historical data replayer.

```mermaid
classDiagram
    class IDataSink {
        +handle_tick()
        +handle_bar_close()
        +handle_schedule()
        +handle_init()
        +handle_session_begin()
        +handle_session_end()
        +handle_replay_done()
    }
    
    class ICtaStraCtx {
        +id()
        +on_init()
        +on_tick()
        +on_bar()
        +on_schedule()
        +on_calculate()
        +stra_enter_long()
        +stra_enter_short()
        +stra_exit_long()
        +stra_exit_short()
        +stra_get_position()
        +stra_set_position()
    }
    
    class IHftStraCtx {
        +id()
        +on_init()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +stra_buy()
        +stra_sell()
        +stra_cancel()
    }
    
    class ISelStraCtx {
        +id()
        +on_init()
        +on_tick()
        +on_bar()
        +on_schedule()
        +on_strategy_schedule()
        +stra_enter_long()
        +stra_exit_long()
        +stra_set_position()
        +stra_get_position()
    }
    
    class IUftStraCtx {
        +id()
        +on_init()
        +on_tick()
        +on_order_queue()
        +on_order_detail()
        +on_transaction()
        +stra_enter_long()
        +stra_exit_long()
        +stra_enter_short()
        +stra_exit_short()
    }
    
    IDataSink <|-- CtaMocker
    IDataSink <|-- HftMocker
    IDataSink <|-- SelMocker
    IDataSink <|-- UftMocker
    
    ICtaStraCtx <|-- CtaMocker
    IHftStraCtx <|-- HftMocker
    ISelStraCtx <|-- SelMocker
    IUftStraCtx <|-- UftMocker
```

Sources: [src/WtBtCore/CtaMocker.h:66-67](). [src/WtBtCore/HftMocker.h:26-27](). [src/WtBtCore/SelMocker.h:27-28](). [src/WtBtCore/UftMocker.h:26-27]().

## Common Mocker Features

Despite the differences in trading styles, all strategy mockers share several key features:

### Strategy Factory Initialization

Each mocker loads its corresponding strategy module using a factory pattern:

```mermaid
sequenceDiagram
    participant MC as Mocker
    participant DL as DLLHelper
    participant SF as StrategyFactory
    participant S as Strategy

    MC->>DL: load_library(module)
    DL-->>MC: module_handle
    MC->>DL: get_symbol(handle, "createStrategyFact")
    DL-->>MC: creator_function
    MC->>SF: creator_function()
    SF-->>MC: factory_instance
    MC->>SF: createStrategy(name, id)
    SF-->>MC: strategy_instance
    MC->>S: init(params)
```

Sources: [src/WtBtCore/CtaMocker.cpp:413-450](). [src/WtBtCore/HftMocker.cpp:213-251](). [src/WtBtCore/SelMocker.cpp:230-267](). [src/WtBtCore/UftMocker.cpp:128-165]().

### Data Handling and Event Propagation

Mockers receive market data from the `HisDataReplayer` and forward it to strategies:

```mermaid
sequenceDiagram
    participant HDR as HisDataReplayer
    participant Mocker
    participant Strategy

    HDR->>Mocker: handle_tick(stdCode, tick)
    Mocker->>Mocker: process pending orders
    Mocker->>Strategy: on_tick(stdCode, tick)
    
    HDR->>Mocker: handle_bar_close(stdCode, period, bar)
    Mocker->>Strategy: on_bar(stdCode, period, bar)
    
    HDR->>Mocker: handle_schedule(date, time)
    Mocker->>Strategy: on_schedule(date, time)
    
    HDR->>Mocker: handle_session_begin(tdate)
    Mocker->>Strategy: on_session_begin(tdate)
    
    HDR->>Mocker: handle_session_end(tdate)
    Mocker->>Strategy: on_session_end(tdate)
    
    HDR->>Mocker: handle_replay_done()
    Mocker->>Mocker: dump_outputs()
    Mocker->>Strategy: on_bactest_end()
```

Sources: [src/WtBtCore/CtaMocker.cpp:622-691](). [src/WtBtCore/HftMocker.cpp:253-304](). [src/WtBtCore/SelMocker.cpp:270-376](). [src/WtBtCore/UftMocker.cpp:167-218]().

### Trade Simulation and Position Tracking

All mockers simulate order execution and track positions:

```mermaid
graph TD
    Order["Order Creation"] --> CheckError{"Random Error?<br/>(based on error_rate)"}
    CheckError -- "Yes" --> Cancel["Simulate Cancellation"]
    CheckError -- "No" --> Process["Process Order"]
    
    Process --> PriceCheck{"Check Price<br/>Conditions"}
    PriceCheck -- "Not Met" --> Wait["Wait for Next Tick"]
    PriceCheck -- "Met" --> CalcQty["Calculate Fill Quantity"]
    
    CalcQty --> Split["Split into Multiple Fills<br/>(for large orders)"]
    Split --> ApplySlippage["Apply Slippage"]
    ApplySlippage --> Execute["Execute Order"]
    
    Execute --> UpdatePos["Update Positions"]
    UpdatePos --> CalcPnL["Calculate PnL"]
    CalcPnL --> LogTrade["Log Trade"]
    
    Cancel --> LogCancel["Log Cancellation"]
```

Sources: [src/WtBtCore/CtaMocker.cpp:693-892](). [src/WtBtCore/HftMocker.cpp:699-783](). [src/WtBtCore/SelMocker.cpp:1045-1121](). [src/WtBtCore/UftMocker.cpp:752-860]().

### Output Generation

All mockers produce structured output files for backtesting analysis:

```mermaid
graph TD
    Mocker["Strategy Mocker"] --> |"Generate"| Outputs
    
    subgraph "Outputs"
        Trades["trades.csv<br/>Order execution records"]
        Closes["closes.csv<br/>Closed position details"]
        Funds["funds.csv<br/>Daily equity curve"]
        Signals["signals.csv<br/>Signal generation records"]
        Positions["positions.csv<br/>Daily position snapshots"]
        JSON["strategy_name.json<br/>Strategy state"]
    end
    
    Outputs --> |"Used by"| Analysis["Backtesting Analysis<br/>and Visualization"]
```

Sources: [src/WtBtCore/CtaMocker.cpp:338-392](). [src/WtBtCore/HftMocker.cpp:157-209](). [src/WtBtCore/SelMocker.cpp:158-209](). [src/WtBtCore/UftMocker.cpp:188-234]().

## Specific Mocker Implementations

### CtaMocker

The CtaMocker specializes in simulating CTA (Commodity Trading Advisor) strategies, which typically involve trend-following or mean-reversion across medium timeframes:

- Handles both bar and tick data
- Supports complex conditional orders
- Provides detailed position tracking with profit/loss metrics
- Implements hooks for step-by-step debugging
- Offers chart data visualization capabilities

Key implementation aspects:

```mermaid
graph TD
    subgraph "CtaMocker Key Components"
        Positions["Position Management<br/>_pos_map"]
        Signals["Signal Tracking<br/>_sig_map"]
        Conditions["Conditional Orders<br/>_conditions"]
        Charts["Chart Data<br/>_chart_indice"]
        Hooks["Debugging Hooks<br/>_has_hook, _hook_valid"]
    end
```

Sources: [src/WtBtCore/CtaMocker.h:267-437](). [src/WtBtCore/CtaMocker.cpp:58-79]().

### HftMocker

The HftMocker simulates high-frequency trading strategies:

- Processes detailed market data (ticks, order queue, order details, transactions)
- Simulates order execution with high precision
- Implements asynchronous order processing with a task queue
- Supports order cancellation and modification
- Allows configuration of execution parameters like error rates and tick matching

Key implementation aspects:

```mermaid
graph TD
    subgraph "HftMocker Key Components"
        OrderMap["Order Management<br/>_orders"]
        TaskQueue["Task Queue<br/>_tasks"]
        PriceMap["Price Tracking<br/>_price_map"]
        TickCache["Tick Cache<br/>_ticks"]
        ExecParams["Execution Parameters<br/>_use_newpx, _error_rate, _match_this_tick"]
    end
```

Sources: [src/WtBtCore/HftMocker.h:207-390](). [src/WtBtCore/HftMocker.cpp:118-157]().

### SelMocker

The SelMocker simulates selection (portfolio) strategies that manage positions across multiple instruments:

- Focuses on portfolio selection and allocation
- Similar to CtaMocker but with portfolio-level metrics
- Handles scheduled portfolio adjustments
- Tracks multi-instrument performance

Key implementation aspects:

```mermaid
graph TD
    subgraph "SelMocker Key Components"
        Positions["Portfolio Positions<br/>_pos_map"]
        Signals["Portfolio Signals<br/>_sig_map"]
        Schedule["Schedule Tracking<br/>_schedule_date, _schedule_time"]
        FundInfo["Fund Information<br/>_fund_info"]
    end
```

Sources: [src/WtBtCore/SelMocker.h:105-358](). [src/WtBtCore/SelMocker.cpp:36-49]().

### UftMocker

The UftMocker simulates ultra-fast trading strategies with extremely low latency requirements:

- Optimized for ultra-low-latency trading simulation
- Enhanced market data processing for ultra-high-frequency strategies
- Similar to HftMocker but with more specialized execution simulation

Key implementation aspects:

```mermaid
graph TD
    subgraph "UftMocker Key Components"
        OrderMap["Ultra-Fast Order Management<br/>_orders"]
        TaskQueue["Task Queue<br/>_tasks"]
        PriceMap["Price Tracking<br/>_price_map"]
        ExecParams["Execution Parameters<br/>_use_newpx, _error_rate, _match_this_tick"]
    end
```

Sources: [src/WtBtCore/UftMocker.h:234-398](). [src/WtBtCore/UftMocker.cpp:45-54]().

## Configuration Options

Strategy mockers can be configured in multiple ways to simulate different trading conditions:

| Parameter | Description | Applicable Mockers |
|-----------|-------------|-------------------|
| `slippage` | Order execution slippage (absolute or ratio) | All |
| `ratio_slippage` | Whether slippage is applied as a ratio | All |
| `use_newpx` | Whether to use the new price for execution | HFT, UFT |
| `error_rate` | Rate of simulated order errors/cancellations | HFT, UFT |
| `match_this_tick` | Whether orders can be matched in the same tick | HFT, UFT |
| `persist_data` | Whether to save backtest data to disk | CTA |

Sources: [src/WtBtCore/CtaMocker.cpp:58-76](). [src/WtBtCore/HftMocker.cpp:118-127](). [src/WtBtCore/HftMocker.cpp:220-222](). [src/WtBtCore/UftMocker.cpp:135-137]().

## Advanced Features

### Conditional Orders in CtaMocker

The CtaMocker supports sophisticated conditional orders that execute when specific price conditions are met:

```mermaid
graph TD
    ConditionDef["Define Condition<br/>{field, algorithm, target value, quantity, action}"]
    --> AddToMap["Add to _conditions map<br/>indexed by instrument code"]
    --> WaitForTick["Wait for tick update"]
    
    WaitForTick --> EvalCond{"Evaluate<br/>condition"}
    EvalCond -- "Not Met" --> WaitForTick
    EvalCond -- "Met" --> LogTrigger["Log condition triggered"]
    
    LogTrigger --> ExecuteAction["Execute action<br/>(OL/CL/OS/CS/SP)"]
    ExecuteAction --> CreateSignal["Create signal with sigtype=2"]
    CreateSignal --> RemoveCond["Remove triggered condition"]
```

Sources: [src/WtBtCore/CtaMocker.cpp:719-892](). [src/WtBtCore/CtaMocker.h:33-62]().

### Debugging Hooks in CtaMocker

CtaMocker provides hooks for step-by-step debugging of strategy execution during backtesting:

```mermaid
sequenceDiagram
    participant Client as Control Client
    participant Mocker as CtaMocker
    participant Strategy as Trading Strategy
    
    Note over Mocker: install_hook() enables hook mechanism
    Note over Mocker: enable_hook() activates/deactivates hooks
    
    Client->>Mocker: step_calc()
    Mocker->>Client: Notify calc thread
    
    Note over Mocker: _wait_calc = true
    
    Client->>Mocker: Resume calculation
    Mocker->>Strategy: on_calculate(date, time)
    
    Mocker->>Client: Notify calculation done
    Client->>Mocker: Resume to next step
    
    Mocker->>Mocker: on_calculate_done(date, time)
    Mocker->>Client: Notify final step done
```

Sources: [src/WtBtCore/CtaMocker.cpp:1041-1092](). [src/WtBtCore/CtaMocker.cpp:91-96]().

### Incremental Backtesting

CtaMocker supports incremental backtesting, allowing a backtest to continue from a previous state:

```mermaid
graph TD
    LoadPrevious["load_incremental_data(previous_name)"]
    --> LoadTrades["Load previous trades.csv"]
    --> LoadCloses["Load previous closes.csv"]
    --> LoadFunds["Load previous funds.csv"]
    --> LoadPositions["Load previous positions.csv"]
    --> LoadSignals["Load previous signals.csv"]
    
    LoadSignals --> LoadStateJSON["Load previous state JSON"]
    LoadStateJSON --> RestorePositions["Restore position information"]
    RestorePositions --> RestoreFunds["Restore fund information"]
    RestoreFunds --> RestoreSignals["Restore pending signals"]
    RestoreSignals --> RestoreConditions["Restore conditional orders"]
    
    RestoreConditions --> ContinueBacktest["Continue backtest from previous state"]
```

Sources: [src/WtBtCore/CtaMocker.cpp:452-620]().

## Conclusion

The Strategy Mocking subsystem is a critical component of WonderTrader's backtesting capabilities. By providing specialized mockers for different trading styles, it enables accurate simulation of strategy performance across various market conditions. The common framework shared by all mockers ensures consistent behavior, while the specific features of each mocker type address the unique requirements of different trading approaches.

For more information about analyzing the results produced by strategy mockers, see [Performance Analysis](#6.3).

---

# Page: Performance Analysis

# Performance Analysis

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
- [src/Includes/ICtaStraCtx.h](src/Includes/ICtaStraCtx.h)
- [src/Includes/IHftStraCtx.h](src/Includes/IHftStraCtx.h)
- [src/Includes/ISelStraCtx.h](src/Includes/ISelStraCtx.h)
- [src/Includes/WTSVersion.h](src/Includes/WTSVersion.h)
- [src/README.md](src/README.md)
- [src/WtBtCore/CtaMocker.cpp](src/WtBtCore/CtaMocker.cpp)
- [src/WtBtCore/CtaMocker.h](src/WtBtCore/CtaMocker.h)
- [src/WtBtCore/HftMocker.cpp](src/WtBtCore/HftMocker.cpp)
- [src/WtBtCore/HftMocker.h](src/WtBtCore/HftMocker.h)
- [src/WtBtCore/HisDataReplayer.cpp](src/WtBtCore/HisDataReplayer.cpp)
- [src/WtBtCore/HisDataReplayer.h](src/WtBtCore/HisDataReplayer.h)
- [src/WtBtCore/SelMocker.cpp](src/WtBtCore/SelMocker.cpp)
- [src/WtBtCore/SelMocker.h](src/WtBtCore/SelMocker.h)
- [src/WtBtCore/UftMocker.cpp](src/WtBtCore/UftMocker.cpp)
- [src/WtBtCore/UftMocker.h](src/WtBtCore/UftMocker.h)
- [src/WtBtPorter/PorterDefs.h](src/WtBtPorter/PorterDefs.h)
- [src/WtBtPorter/WtBtPorter.cpp](src/WtBtPorter/WtBtPorter.cpp)
- [src/WtBtPorter/WtBtPorter.h](src/WtBtPorter/WtBtPorter.h)
- [src/WtBtPorter/WtBtRunner.cpp](src/WtBtPorter/WtBtRunner.cpp)
- [src/WtBtPorter/WtBtRunner.h](src/WtBtPorter/WtBtRunner.h)
- [src/WtCore/CtaStraBaseCtx.cpp](src/WtCore/CtaStraBaseCtx.cpp)
- [src/WtCore/CtaStraBaseCtx.h](src/WtCore/CtaStraBaseCtx.h)
- [src/WtCore/HftStraBaseCtx.cpp](src/WtCore/HftStraBaseCtx.cpp)
- [src/WtCore/HftStraBaseCtx.h](src/WtCore/HftStraBaseCtx.h)
- [src/WtCore/SelStraBaseCtx.cpp](src/WtCore/SelStraBaseCtx.cpp)
- [src/WtCore/SelStraBaseCtx.h](src/WtCore/SelStraBaseCtx.h)
- [src/WtPorter/PorterDefs.h](src/WtPorter/PorterDefs.h)
- [src/WtPorter/WtPorter.cpp](src/WtPorter/WtPorter.cpp)
- [src/WtPorter/WtPorter.h](src/WtPorter/WtPorter.h)
- [src/WtPorter/WtRtRunner.cpp](src/WtPorter/WtRtRunner.cpp)
- [src/WtPorter/WtRtRunner.h](src/WtPorter/WtRtRunner.h)
- [updatelog.md](updatelog.md)

</details>



This page describes the performance analysis system in WonderTrader, which provides comprehensive tools for evaluating trading strategies after backtesting. The system generates various output files with detailed metrics, supports visualization of results, and offers analysis capabilities to help traders assess strategy effectiveness. For information about the actual backtesting process, see [Backtesting Framework](#6.1) and [Strategy Mocking](#6.2).

## Overview

The performance analysis component of WonderTrader serves as the final stage in the backtesting workflow. After a strategy has been tested against historical data, this system collects, processes, and presents various performance metrics that allow traders to evaluate the effectiveness of their strategies.

WonderTrader provides performance analysis for all supported strategy types:
- CTA (Commodity Trading Advisor) strategies
- HFT (High-Frequency Trading) strategies 
- SEL (Selection) strategies

```mermaid
flowchart TD
    subgraph "Backtesting Process"
        direction LR
        A["Historical Data\nReplay"] --> B["Strategy Execution"]
        B --> C["Performance Analysis"]
    end
    
    subgraph "Performance Analysis Components"
        direction TB
        C --> D["Data Collection"]
        D --> E["Metrics Calculation"]
        E --> F["Output Generation"]
        F --> G["Visualization"]
    end
```

Sources: [src/WtBtCore/HisDataReplayer.cpp:516-553](), [src/WtBtCore/CtaMocker.cpp:226-336]()

## Data Collection and Output Files

During backtesting, WonderTrader collects detailed information about trading activities, positions, and performance metrics. This data is organized into several output files:

| File | Description |
|------|-------------|
| trades.csv | Records of all trades executed, including entry/exit prices, quantities, and timestamps |
| closes.csv | Details about closed positions, including profit/loss, holding period, and entry/exit prices |
| funds.csv | Daily account performance including closed profit, position profit, and dynamic balance |
| signals.csv | Trading signals generated by the strategy |
| positions.csv | Daily position records for each instrument |
| indice.csv | Technical indicators and metrics tracked during backtesting |
| marks.csv | Special marks/annotations made during strategy execution |

Additionally, WonderTrader generates several JSON files that store state information and configuration data:
- Strategy data file (e.g., `[strategy_name].json`) - Contains positions, funds, signals, and conditions
- Chart configuration file (`btchart.json`) - Settings for chart visualization

Sources: [src/WtBtCore/CtaMocker.cpp:338-392](), [src/WtBtCore/HisDataReplayer.cpp:227-324]()

## Performance Metrics

WonderTrader calculates a comprehensive set of performance metrics to help traders evaluate their strategies:

### Account-Level Metrics
- **Total Profit/Loss**: Cumulative profit and loss across all trades
- **Dynamic Profit/Loss**: Unrealized profit and loss based on current market prices
- **Transaction Fees**: Total fees paid for all transactions
- **Drawdowns**: Maximum portfolio value reduction from a previous peak

### Trade-Level Metrics
- **Profit per Trade**: Profit or loss for each individual trade
- **Maximum Profit/Loss**: Maximum unrealized profit or loss for each position
- **Holding Periods**: Duration each position was held
- **Entry/Exit Timing**: Analysis of entry and exit points relative to market conditions

### Risk Metrics
- **Maximum Drawdown**: Largest percentage decline in portfolio value
- **Win Rate**: Percentage of trades that were profitable
- **Profit/Loss Ratio**: Average profit of winning trades divided by average loss of losing trades

```mermaid
graph TD
    subgraph "Performance Metrics Calculation"
        direction LR
        A["Raw Trade Data"] --> B["Position Tracking"]
        B --> C["Daily P&L Calculation"]
        C --> D["Cumulative Metrics"]
    end
    
    subgraph "Output Metrics"
        D --> E["Account-Level Metrics"]
        D --> F["Trade-Level Metrics"]
        D --> G["Risk Metrics"]
    end
```

Sources: [src/WtBtCore/CtaMocker.cpp:86-147](), [src/WtBtCore/HftMocker.cpp:338-402]()

## Implementation Details

### Data Storage and Calculation

The performance analysis system uses several key data structures to track and calculate metrics:

1. **Position Information (`PosInfo`)**: 
   - Tracks volume, closed profit, dynamic profit, and entry/exit times
   - Maintains details about individual position components

2. **Fund Information (`FundInfo`)**: 
   - Tracks total profit, dynamic profit, and transaction fees
   - Used to calculate daily performance metrics

3. **Signal Information (`SigInfo`)**: 
   - Records trading signals, including target positions, signal prices, and generation times
   - Used for signal analysis and verification

Performance metrics are calculated in real-time during backtesting, with updates occurring as trades are executed and positions change.

```mermaid
classDiagram
    class CtaMocker {
        +_pos_map: map<string, PosInfo>
        +_fund_info: FundInfo
        +dump_outputs()
        +dump_stradata()
        +dump_chartdata()
        +log_trade()
        +log_close()
        +log_signal()
    }
    
    class PosInfo {
        +_volume: double
        +_closeprofit: double
        +_dynprofit: double
        +_last_entertime: uint64_t
        +_last_exittime: uint64_t
        +_details: vector<DetailInfo>
    }
    
    class FundInfo {
        +_total_profit: double
        +_total_dynprofit: double
        +_total_fees: double
    }
    
    class DetailInfo {
        +_long: bool
        +_price: double
        +_volume: double
        +_opentime: uint64_t
        +_profit: double
        +_max_profit: double
        +_max_loss: double
    }
    
    CtaMocker --> PosInfo: contains
    CtaMocker --> FundInfo: contains
    PosInfo --> DetailInfo: contains
```

Sources: [src/WtBtCore/CtaMocker.h:65-395](), [src/WtBtCore/CtaMocker.cpp:338-368]()

### Real-Time Updates and Notifications

WonderTrader provides real-time updates during backtesting through several mechanisms:

1. **State Notifications**: The `notify_state` method in `HisDataReplayer` sends progress updates to subscribed components.

2. **Event Notifications**: The `EventNotifier` system can send events related to strategy performance, allowing for real-time monitoring.

3. **Dump State**: The `dump_btstate` method periodically saves the current state of the backtest, including performance metrics.

Sources: [src/WtBtCore/HisDataReplayer.cpp:554-589]()

## Visualization Support

WonderTrader provides visualization support through chart data generation. The backtesting framework outputs configuration and data files that can be used for chart visualization:

1. **K-line Configuration**: Defines the primary instrument and period for chart visualization.

2. **Technical Indicators**: Custom indicators calculated during backtesting that can be plotted on charts.

3. **Trading Signals**: Entry and exit points displayed on charts for visual analysis.

4. **Chart Marks**: Special annotations or marks on charts to highlight significant events.

The visualization data is stored in a structured format that can be consumed by charting tools or integrated into custom analysis systems.

```mermaid
graph TD
    subgraph "Chart Data Generation"
        A["Strategy Execution"] --> B["Calculate Indicators"]
        B --> C["Record Trade Signals"]
        C --> D["Generate Chart Data"]
    end
    
    subgraph "Chart Configuration"
        D --> E["K-line Settings"]
        D --> F["Indicator Configuration"]
        D --> G["Visual Elements"]
    end
    
    subgraph "Output Files"
        E --> H["btchart.json"]
        F --> I["indice.csv"]
        G --> J["marks.csv"]
    end
```

Sources: [src/WtBtCore/CtaMocker.cpp:226-336](), [src/WtBtCore/HisDataReplayer.cpp:516-553]()

## Using Performance Analysis Results

The performance analysis results can be used in several ways:

1. **Strategy Evaluation**: Assess the effectiveness of a trading strategy based on key performance metrics.

2. **Strategy Comparison**: Compare the performance of different strategies under the same market conditions.

3. **Parameter Optimization**: Use performance metrics to optimize strategy parameters.

4. **Risk Analysis**: Assess the risk profile of a strategy by analyzing drawdowns and loss statistics.

WonderTrader provides a clean, structured output that can be imported into external tools for further analysis, such as Excel, Python (pandas), or specialized trading analytics platforms.

## Integration with External Tools

The output files generated by WonderTrader's performance analysis system are designed to be easily consumed by external tools:

1. **CSV Format**: Most data is stored in CSV format, which can be easily imported into spreadsheet applications or data analysis tools.

2. **JSON Configuration**: Configuration data is stored in JSON format, which is widely supported by programming languages and tools.

3. **API Access**: Performance data can be accessed programmatically through the WonderTrader API.

This flexibility allows traders to build custom analysis workflows or integrate WonderTrader with existing analysis tools.

Sources: [src/WtBtPorter/WtBtPorter.cpp:68-92](), [src/WtBtPorter/WtBtRunner.cpp:183-207]()

## Conclusion

WonderTrader's performance analysis system provides a comprehensive suite of tools for evaluating trading strategies. By collecting detailed trade data, calculating key performance metrics, and providing visualization support, it enables traders to make informed decisions about their strategies.

The modular design of the system allows for flexibility in how performance data is collected, processed, and visualized, making it adaptable to different trading styles and analysis needs.

---

# Page: Data Ingestion

# Data Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CTPLoader/CTPLoader.cpp](src/CTPLoader/CTPLoader.cpp)
- [src/CTPLoader/TraderSpi.cpp](src/CTPLoader/TraderSpi.cpp)
- [src/CTPOptLoader/CTPOptLoader.cpp](src/CTPOptLoader/CTPOptLoader.cpp)
- [src/CTPOptLoader/TraderSpi.cpp](src/CTPOptLoader/TraderSpi.cpp)
- [src/Includes/IDataWriter.h](src/Includes/IDataWriter.h)
- [src/Includes/IParserApi.h](src/Includes/IParserApi.h)
- [src/LoaderRunner/CMakeLists.txt](src/LoaderRunner/CMakeLists.txt)
- [src/LoaderRunner/LoaderRunner.cpp](src/LoaderRunner/LoaderRunner.cpp)
- [src/LoaderRunner/LoaderRunner.vcxproj](src/LoaderRunner/LoaderRunner.vcxproj)
- [src/LoaderRunner/LoaderRunner.vcxproj.filters](src/LoaderRunner/LoaderRunner.vcxproj.filters)
- [src/QuoteFactory/main.cpp](src/QuoteFactory/main.cpp)
- [src/Share/cppcli.hpp](src/Share/cppcli.hpp)
- [src/WTSUtils/SignalHook.hpp](src/WTSUtils/SignalHook.hpp)
- [src/WTSUtils/StackTracer/StackTracer.h](src/WTSUtils/StackTracer/StackTracer.h)
- [src/WtBtRunner/WtBtRunner.cpp](src/WtBtRunner/WtBtRunner.cpp)
- [src/WtDtPorter/PorterDefs.h](src/WtDtPorter/PorterDefs.h)
- [src/WtDtPorter/WtDtPorter.cpp](src/WtDtPorter/WtDtPorter.cpp)
- [src/WtDtPorter/WtDtPorter.h](src/WtDtPorter/WtDtPorter.h)
- [src/WtDtPorter/WtDtRunner.cpp](src/WtDtPorter/WtDtRunner.cpp)
- [src/WtDtPorter/WtDtRunner.h](src/WtDtPorter/WtDtRunner.h)
- [src/WtExecMon/WtExecRunner.cpp](src/WtExecMon/WtExecRunner.cpp)
- [src/WtRunner/WtRunner.cpp](src/WtRunner/WtRunner.cpp)

</details>



## Purpose and Scope

This document describes the data ingestion system of WonderTrader, which is responsible for collecting, processing, and distributing market data. It serves as the foundation for various trading strategies by providing reliable and timely market information. For information on how to use the collected data in strategies, see [Trading Engines](#2) and [Strategy Development](#3).

## Architecture Overview

The data ingestion system in WonderTrader follows a modular architecture with several key components working together to collect and process market data.

```mermaid
graph TB
    subgraph "Data Sources"
        DS["Market Data Sources"]
    end

    subgraph "Data Collection"
        QF["QuoteFactory"]
        PA["ParserAdapter"]
        IF["IndexFactory"]
    end

    subgraph "Data Management"
        DM["DataManager"]
        BD["WTSBaseDataMgr"]
        HM["WTSHotMgr"]
        SM["StateMonitor"]
    end

    subgraph "Data Broadcasting"
        UC["UDPCaster"]
        SC["ShmCaster"]
    end

    DS --> PA
    PA --> DM
    DM --> UC
    DM --> SC
    BD --> PA
    BD --> DM
    HM --> PA
    SM --> DM
    IF --> DM
    QF -->|"coordinates"| PA
    QF -->|"coordinates"| DM
    QF -->|"coordinates"| SM
    QF -->|"coordinates"| IF
```

Sources: [src/QuoteFactory/main.cpp:21-29](), [src/WtDtPorter/WtDtRunner.h:81-90]()

## Core Components

### QuoteFactory

QuoteFactory is the main application that orchestrates the data ingestion process. It initializes all necessary components, loads configuration data, and manages the market data flow.

Key responsibilities:
- Initialize all data ingestion components
- Load market data configurations (sessions, commodities, contracts, holidays)
- Start parser adapters to collect market data
- Manage market state monitoring

```mermaid
flowchart TB
    config["Configuration Files\n(dtcfg.yaml)"]
    qf["QuoteFactory::initialize()"]
    bffiles["Base Files\n(Sessions, Commodities,\nContracts, Holidays)"]
    pa["ParserAdapterMgr"]
    sm["StateMonitor"]
    dm["DataManager"]
    
    config -->|"Load"| qf
    bffiles -->|"Load"| qf
    qf -->|"Initialize"| pa
    qf -->|"Initialize"| sm
    qf -->|"Initialize"| dm
    qf -->|"Run"| pa
    qf -->|"Run"| sm
```

Sources: [src/QuoteFactory/main.cpp:64-258](), [src/QuoteFactory/main.cpp:96-258]()

### Parser Adapters

Parser adapters connect to market data sources, subscribe to market data feeds, and forward the processed data to the DataManager. WonderTrader supports multiple parsers through a plugin architecture.

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant PAM as "ParserAdapterMgr"
    participant PA as "ParserAdapter"
    participant IPA as "IParserApi"
    participant DM as "DataManager"
    
    Config->>PAM: initParsers()
    PAM->>PA: new ParserAdapter()
    PAM->>PA: addAdapter()
    PA->>IPA: init()
    IPA->>PA: handleQuote()
    PA->>DM: handle_push_quote()
```

Sources: [src/QuoteFactory/main.cpp:70-94](), [src/WtDtPorter/WtDtRunner.cpp:257-282]()

### Data Manager

The DataManager receives data from parser adapters, organizes it, processes it according to market state, and makes it available to other system components. It also handles data persistence through data writers.

```mermaid
graph TB
    PA["ParserAdapter"]
    DM["DataManager"]
    SM["StateMonitor"]
    DW["IDataWriter"]
    BC["Casters\n(UDP/Shm)"]
    
    PA -->|"handle_push_quote()"| DM
    SM -->|"updateState()"| DM
    DM -->|"writeTick()"| DW
    DM -->|"broadcast()"| BC
```

Sources: [src/WtDtPorter/WtDtRunner.cpp:252-254](), [src/WtDtPorter/WtDtRunner.h:88]()

### State Monitor

The StateMonitor tracks the state of different markets, including trading hours, holidays, and other time-based states. This information is used by the DataManager to process market data appropriately.

```mermaid
graph TB
    SM["StateMonitor"]
    BDM["WTSBaseDataMgr"]
    DM["DataManager"]
    
    BDM -->|"session info"| SM
    SM -->|"updateState()"| DM
    SM -->|"isInTrading()"| DM
```

Sources: [src/QuoteFactory/main.cpp:193-192](), [src/WtDtPorter/WtDtRunner.cpp:189-195]()

## Data Flow

The following diagram illustrates the data flow through the ingestion system:

```mermaid
sequenceDiagram
    participant DS as "Market Data Sources"
    participant PA as "ParserAdapter"
    participant DM as "DataManager"
    participant DW as "IDataWriter"
    participant SM as "StateMonitor"
    participant UC as "UDPCaster"
    participant SC as "ShmCaster"
    participant Consumers as "Data Consumers"

    DS->>+PA: Raw Market Data
    PA->>-DM: handle_push_quote()
    SM->>DM: updateState()
    DM->>DW: writeTick()
    DM->>UC: broadcast()
    DM->>SC: broadcast()
    UC->>Consumers: Network Distribution
    SC->>Consumers: Shared Memory
```

Sources: [src/QuoteFactory/main.cpp:251-254](), [src/WtDtPorter/WtDtRunner.cpp:41-84]()

## Configuration Structure

The data ingestion system is configured through YAML configuration files, with the primary file being `dtcfg.yaml`.

### Main Configuration

```yaml
basefiles:
  session: ./config/sessions.json     # Trading session definitions
  commodity: ./config/commodities.json # Commodity specifications
  contract: ./config/contracts.json   # Contract details
  holiday: ./config/holidays.json     # Holiday calendar
  hot: ./config/hots.json            # Hot contract rules
  second: ./config/seconds.json      # Second contract rules
  rules:                            # Custom contract rules
    rule1: ./config/rule1.json

statemonitor: ./config/statemonitor.json  # Market state monitoring config
allday: false                           # Run in all-day mode (no state monitoring)

writer:                                # Data storage configuration
  path: ./storage/
  mode: 1                              # 0-Tick only, 1-Candle, 2-Both

shmcaster:                             # Shared memory broadcaster
  active: true
  module: WtShmServer
  
broadcaster:                           # UDP broadcaster
  active: true
  bport: 3997
  broadcast: 255.255.255.255
  
index: ./config/index.json             # Index calculation configuration
  
parsers: ./config/parsers.json         # Parser configuration
```

Sources: [src/QuoteFactory/main.cpp:96-249]()

### Parser Configuration

Parsers can be configured either in the main configuration file or in a separate file. Each parser has its own configuration section:

```yaml
parsers:
  - id: "ctp"            # Parser identifier
    active: true         # Whether this parser is active
    module: "ParserCTP"  # Parser module name
    front: "tcp://..." # Connection URL
    broker: "9999"       # Broker ID
    user: "user1"        # Username
    pass: "password1"    # Password
    # Additional parser-specific parameters
```

Sources: [src/QuoteFactory/main.cpp:218-246](), [src/WtDtPorter/WtDtRunner.cpp:216-247]()

## Running Modes

WonderTrader supports two main running modes for data ingestion:

### Standard Mode

In standard mode, the StateMonitor tracks market states and the system processes data according to trading sessions.

### All-day Mode

In all-day mode, the StateMonitor is disabled, and the system continuously processes data regardless of market hours. This is useful for markets that operate 24/7 like cryptocurrency exchanges.

```mermaid
graph TB
    QF["QuoteFactory::initialize()"]
    SM["StateMonitor"]
    DM["DataManager"]
    
    QF -->|"allday: false"| SM
    SM --> DM
    QF -->|"allday: true"| DM
```

Sources: [src/QuoteFactory/main.cpp:188-199](), [src/WtDtPorter/WtDtRunner.cpp:185-198]()

## Data Collection Process

The data ingestion process follows these steps:

1. **Initialization**: QuoteFactory loads configuration and initializes all components
2. **Base Data Loading**: Load sessions, commodities, contracts, holidays, hot rules
3. **Parser Setup**: Initialize and start parser adapters
4. **State Monitor**: Start market state monitoring (unless in all-day mode)
5. **Data Collection**: Parsers receive and process market data
6. **Data Processing**: Data Manager processes data according to market state
7. **Data Storage**: Data is persisted to storage
8. **Broadcasting**: Data is distributed to consumers via UDP and shared memory

Sources: [src/QuoteFactory/main.cpp:96-258]()

## Data Loading Tools

WonderTrader includes tools to fetch and load market data:

### CTPLoader / CTPOptLoader

These utilities connect to Chinese futures/options trading platforms and extract contract information.

Key features:
- Fetch contract information from CTP/CTP Option sources
- Generate standardized contract and commodity files
- Map between exchange-specific codes and WonderTrader standardized codes

```mermaid
graph TB
    LR["LoaderRunner"]
    CL["CTPLoader"]
    TS["TraderSpi"]
    CTP["CTP API"]
    JSON["JSON Files\n(commodities.json,\ncontracts.json)"]
    
    LR -->|"run()"| CL
    CL -->|"initialize"| TS
    TS -->|"connect"| CTP
    CTP -->|"contract data"| TS
    TS -->|"DumpToJson()"| JSON
```

Sources: [src/CTPLoader/CTPLoader.cpp:65-263](), [src/CTPLoader/TraderSpi.cpp:374-576](), [src/LoaderRunner/LoaderRunner.cpp:12-63]()

## Extending the System

### Custom Parsers

Custom parsers can be developed by implementing the `IParserApi` interface:

```cpp
class IParserApi {
public:
    virtual bool init(WTSVariant* config) = 0;
    virtual void release() = 0;
    virtual bool connect() = 0;
    virtual bool disconnect() = 0;
    virtual bool isConnected() = 0;
    virtual void subscribe(const CodeSet& setCodes) = 0;
    virtual void registerSpi(IParserSpi* spi) = 0;
};
```

The ParserAdapter class acts as a bridge between the IParserApi implementation and the DataManager:

```mermaid
graph TB
    IPA["IParserApi"]
    PA["ParserAdapter"]
    DM["DataManager"]
    
    IPA -->|"Implements"| PA
    PA -->|"handleQuote()"| DM
```

Sources: [src/Includes/IParserApi.h:83-135](), [src/WtDtPorter/WtDtRunner.cpp:257-282]()

### Custom Data Writers

Custom data persistence can be implemented through the `IDataWriter` interface:

```cpp
class IDataWriter {
public:
    virtual bool init(WTSVariant* params, IDataWriterSink* sink) = 0;
    virtual void release() = 0;
    virtual bool writeTick(WTSTickData* curTick, uint32_t procFlag) = 0;
    virtual WTSTickData* getCurTick(const char* code, const char* exchg = "") = 0;
    // Optional methods for additional data types
};
```

Sources: [src/Includes/IDataWriter.h:72-101]()

### Extended Dumpers

For specialized data storage needs, extended dumpers can be created:

```cpp
class IHisDataDumper {
public:
    virtual bool dumpHisBars(const char* stdCode, const char* period, WTSBarStruct* bars, uint32_t count) = 0;
    virtual bool dumpHisTicks(const char* stdCode, uint32_t uDate, WTSTickStruct* ticks, uint32_t count) = 0;
    // Optional methods for additional data types
};
```

Sources: [src/Includes/IDataWriter.h:56-65](), [src/WtDtPorter/WtDtPorter.cpp:115-128]()

## Example: Creating a Data Ingestion System

Below is a basic process to set up a data ingestion system:

1. Create base configuration files (sessions, commodities, contracts)
2. Configure the parsers for your data sources
3. Set up the state monitor configuration if using standard mode
4. Configure the data writer for your storage needs
5. Run QuoteFactory with your configuration

```mermaid
graph TD
    A["Prepare Base Files"]
    B["Configure Parsers"]
    C["Configure State Monitor"]
    D["Configure Data Writer"]
    E["Run QuoteFactory"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [src/QuoteFactory/main.cpp:261-327]()

## Integration with Other Components

The data ingestion system integrates with other WonderTrader components:

- **Trading Engines**: Consume data for strategy execution
- **Backtesting System**: Uses collected historical data
- **Data Access Services**: Provide interfaces for data retrieval

For details on these integrations, see [Trading Engines](#2) and [Data Management](#4).

Sources: [src/WtRunner/WtRunner.cpp:367-407](), [src/WtDtPorter/WtDtPorter.h:26-56]()

## Troubleshooting

The data ingestion system includes robust error handling and logging:

- Signal hooks for capturing and handling crashes
- Configurable logging levels (debug, info, warning, error)
- Structured exception handling

Common issues to check:
- Network connectivity to data sources
- Correct parser configuration
- Valid contract specifications
- Proper trading session definitions
- Sufficient disk space for data storage

Sources: [src/WTSUtils/SignalHook.hpp:1-158](), [src/QuoteFactory/main.cpp:295-307]()

---

# Page: QuoteFactory

# QuoteFactory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IDataWriter.h](src/Includes/IDataWriter.h)
- [src/Includes/IParserApi.h](src/Includes/IParserApi.h)
- [src/QuoteFactory/main.cpp](src/QuoteFactory/main.cpp)
- [src/WTSUtils/SignalHook.hpp](src/WTSUtils/SignalHook.hpp)
- [src/WTSUtils/StackTracer/StackTracer.h](src/WTSUtils/StackTracer/StackTracer.h)
- [src/WtBtRunner/WtBtRunner.cpp](src/WtBtRunner/WtBtRunner.cpp)
- [src/WtDtPorter/PorterDefs.h](src/WtDtPorter/PorterDefs.h)
- [src/WtDtPorter/WtDtPorter.cpp](src/WtDtPorter/WtDtPorter.cpp)
- [src/WtDtPorter/WtDtPorter.h](src/WtDtPorter/WtDtPorter.h)
- [src/WtDtPorter/WtDtRunner.cpp](src/WtDtPorter/WtDtRunner.cpp)
- [src/WtDtPorter/WtDtRunner.h](src/WtDtPorter/WtDtRunner.h)
- [src/WtExecMon/WtExecRunner.cpp](src/WtExecMon/WtExecRunner.cpp)
- [src/WtRunner/WtRunner.cpp](src/WtRunner/WtRunner.cpp)

</details>



QuoteFactory is a high-performance market data processing application within the WonderTrader framework. It serves as a centralized hub for collecting, processing, and distributing market data from various sources to other components of the trading system. QuoteFactory handles market data lifecycle management, including data reception, normalization, storage, and broadcasting.

For information about data access services, see [Data Access Services](#4.3). For information about the parser adapters that feed data into QuoteFactory, see [Data Parser Adapters](#7.2).

## 1. System Overview

QuoteFactory operates as a standalone application that connects to various market data sources through parser adapters. It processes incoming market data, applies transformations and indexing as needed, and makes the processed data available to other system components through shared memory or UDP broadcasting.

```mermaid
graph TD
    subgraph "External Data Sources"
        DataSources["Market Data Sources"]
    end
    
    subgraph "QuoteFactory Components"
        ParserAdapters["Parser Adapters"]
        DataManager["Data Manager"]
        BaseDataMgr["Base Data Manager"]
        HotMgr["Hot Contract Manager"]
        StateMon["State Monitor"]
        UDPCaster["UDP Broadcaster"]
        ShmCaster["Shared Memory Caster"]
        IdxFactory["Index Factory"]
    end
    
    subgraph "Consumers"
        OtherApps["Other WonderTrader Applications"]
        ExtSystems["External Systems"]
    end
    
    DataSources --> ParserAdapters
    ParserAdapters --> DataManager
    BaseDataMgr --> DataManager
    HotMgr --> DataManager
    DataManager --> StateMon
    DataManager --> UDPCaster
    DataManager --> ShmCaster
    DataManager --> IdxFactory
    UDPCaster --> ExtSystems
    ShmCaster --> OtherApps
```

Sources: [src/QuoteFactory/main.cpp:21-28](), [src/QuoteFactory/main.cpp:67-68]()

## 2. Key Components

### 2.1 Core Components

QuoteFactory consists of several core components that work together to process market data:

| Component | Description |
|-----------|-------------|
| **BaseDataMgr** | Manages base market data including sessions, commodities, contracts, and holidays |
| **HotMgr** | Manages hot contract information and rules |
| **StateMonitor** | Monitors and manages trading session states |
| **DataManager** | Central component for data reception, storage, and distribution |
| **ParserAdapterMgr** | Manages parser adapters that connect to market data sources |
| **UDPCaster** | Broadcasts data via UDP to external systems |
| **ShmCaster** | Shares data via shared memory with other WonderTrader components |
| **IndexFactory** | Creates and manages market indices based on individual instrument data |

Sources: [src/QuoteFactory/main.cpp:21-28]()

### 2.2 Component Interactions

The following diagram illustrates how these components interact within QuoteFactory:

```mermaid
sequenceDiagram
    participant Parser as "ParserAdapter"
    participant DataMgr as "DataManager"
    participant StateMon as "StateMonitor"
    participant IdxFactory as "IndexFactory"
    participant Casters as "UDPCaster/ShmCaster"
    
    Parser->>DataMgr: Push market data (handleQuote)
    DataMgr->>StateMon: Check trading session state
    DataMgr->>IdxFactory: Update index calculations
    DataMgr->>Casters: Broadcast processed data
    StateMon->>DataMgr: Notify session state changes
```

Sources: [src/QuoteFactory/main.cpp:177-185](), [src/QuoteFactory/main.cpp:193-199]()

## 3. Initialization and Configuration

QuoteFactory initializes by loading a configuration file that specifies data sources, processing parameters, and output destinations.

### 3.1 Command-Line Arguments

QuoteFactory accepts the following command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `-c`, `--config` | Path to configuration file | `./dtcfg.yaml` |
| `-l`, `--logcfg` | Path to logging configuration file | `./logcfgdt.yaml` |
| `-h`, `--help` | Display help information | - |

Sources: [src/QuoteFactory/main.cpp:263-279]()

### 3.2 Configuration File Structure

The configuration file (typically `dtcfg.yaml`) contains several sections:

```mermaid
graph TD
    subgraph "Configuration File"
        BaseFiles["basefiles - Base data files"]
        ShmCaster["shmcaster - Shared memory configuration"]
        Broadcaster["broadcaster - UDP broadcast configuration"]
        StateMonitor["statemonitor - Trading session state monitor"]
        Writer["writer - Data storage configuration"]
        Index["index - Index generation configuration"]
        Parsers["parsers - Market data parser configurations"]
    end
```

Sources: [src/QuoteFactory/main.cpp:96-247]()

### 3.3 Initialization Process

The initialization process follows these steps:

1. Load and configure logging
2. Read main configuration file
3. Load base data (sessions, commodities, contracts, holidays)
4. Load hot contract rules
5. Initialize shared memory and UDP casters
6. Initialize state monitor (if not in all-day mode)
7. Initialize data manager
8. Initialize index factory (if configured)
9. Initialize parser adapters

Sources: [src/QuoteFactory/main.cpp:96-251]()

## 4. Data Flow

### 4.1 Data Reception and Processing

Market data flows through QuoteFactory as illustrated in the following diagram:

```mermaid
graph LR
    subgraph "Data Sources"
        Sources["Market Data Sources"]
    end
    
    subgraph "Reception"
        Parsers["Parser Adapters"]
    end
    
    subgraph "Processing"
        DataMgr["Data Manager"]
        IdxFactory["Index Factory"]
    end
    
    subgraph "Distribution"
        ShmCaster["Shared Memory"]
        UDPCaster["UDP Broadcaster"]
    end
    
    subgraph "Consumers"
        WtApps["WonderTrader Applications"]
        ExtSys["External Systems"]
    end
    
    Sources --> Parsers
    Parsers --> DataMgr
    DataMgr --> IdxFactory
    DataMgr --> ShmCaster
    DataMgr --> UDPCaster
    ShmCaster --> WtApps
    UDPCaster --> ExtSys
```

Sources: [src/QuoteFactory/main.cpp:177-185](), [src/QuoteFactory/main.cpp:198-247]()

### 4.2 Parser Adapters

Parser adapters connect to market data sources and convert the incoming data to the WonderTrader internal format. Each parser is configured with a unique ID and parameters specific to the data source.

```mermaid
classDiagram
    class ParserAdapter {
        -IBaseDataMgr* _base_data_mgr
        -DataManager* _data_mgr
        -IndexFactory* _idx_factory
        +init(const char* id, WTSVariant* cfg)
        +handleQuote(WTSTickData* tick, uint32_t procFlag)
    }
    
    class ParserAdapterMgr {
        +addAdapter(const char* id, ParserAdapterPtr adapter)
        +getAdapter(const char* id)
        +run()
        +size()
    }
    
    ParserAdapterMgr --> ParserAdapter : manages
```

Sources: [src/QuoteFactory/main.cpp:70-94]()

### 4.3 Data Broadcasting

QuoteFactory broadcasts processed market data through two mechanisms:

1. **Shared Memory Caster (ShmCaster)**: For inter-process communication with other WonderTrader components.
2. **UDP Broadcaster (UDPCaster)**: For sending data to external systems or remote consumers.

Sources: [src/QuoteFactory/main.cpp:176-185]()

## 5. Execution Modes

QuoteFactory can operate in two modes:

### 5.1 Regular Mode

In regular mode, QuoteFactory follows the trading session schedule defined in the session configuration. The state monitor manages the transitions between different states (pre-open, trading, closed, etc.).

### 5.2 All-Day Mode

In all-day mode (`allday: true` in configuration), QuoteFactory runs continuously without following trading session schedules. This is useful for markets that operate 24/7, such as cryptocurrency exchanges.

```mermaid
graph TD
    Start["Start QuoteFactory"]
    ReadConfig["Read Configuration"]
    CheckMode{"All-day Mode?"}
    InitState["Initialize State Monitor"]
    RunParsers["Run Parser Adapters"]
    RunStateMon["Run State Monitor"]
    RunLoop["Main Processing Loop"]
    
    Start --> ReadConfig
    ReadConfig --> CheckMode
    CheckMode -->|Yes| RunParsers
    CheckMode -->|No| InitState
    InitState --> RunParsers
    RunParsers --> RunStateMon
    RunStateMon --> RunLoop
    RunParsers --> RunLoop
```

Sources: [src/QuoteFactory/main.cpp:188-258]()

## 6. Index Generation

QuoteFactory can optionally generate market indices based on the data of individual instruments. This is configured in the `index` section of the configuration file.

The IndexFactory component:
- Creates indices based on predefined formulas
- Updates index values in real-time as constituent instrument data changes
- Makes index data available through the same broadcasting mechanisms as regular market data

Sources: [src/QuoteFactory/main.cpp:201-216]()

## 7. Integration with WonderTrader

QuoteFactory integrates with the broader WonderTrader framework by providing market data to other components, including:

- WtRunner - The main trading engine runtime
- WtBtRunner - The backtesting engine
- WtExecMon - The execution monitoring system
- WtDtPorter - The data service API

```mermaid
graph TD
    subgraph "QuoteFactory"
        QF["QuoteFactory Application"]
        ShmC["Shared Memory Caster"]
    end
    
    subgraph "WonderTrader Components"
        WtRunner["WtRunner - Trading Engine"]
        WtBtRunner["WtBtRunner - Backtesting Engine"]
        WtExecMon["WtExecMon - Execution Monitor"]
        WtDtPorter["WtDtPorter - Data Service API"]
    end
    
    QF --> ShmC
    ShmC --> WtRunner
    ShmC --> WtBtRunner
    ShmC --> WtExecMon
    ShmC --> WtDtPorter
```

Sources: [src/QuoteFactory/main.cpp:177-185]()

## 8. Usage and Deployment

### 8.1 Starting QuoteFactory

QuoteFactory can be started from the command line with:

```
QuoteFactory.exe [options]
```

Where options include:
- `-c`, `--config` to specify the configuration file path
- `-l`, `--logcfg` to specify the logging configuration file path

### 8.2 Production Deployment Considerations

When deploying QuoteFactory in a production environment, consider the following:

1. **Data Reliability**: Deploy close to market data sources to minimize latency
2. **Resource Allocation**: Ensure sufficient CPU and memory resources
3. **Monitoring**: Implement monitoring of QuoteFactory's logs and performance
4. **Redundancy**: Consider deploying backup instances to handle failover

## 9. Error Handling and Logging

QuoteFactory uses the WTSLogger component for logging, which is configured through the logging configuration file (default: `logcfgdt.yaml`).

The system also implements signal handlers to catch and log system exceptions and errors, ensuring proper cleanup before exit.

Sources: [src/QuoteFactory/main.cpp:280](), [src/QuoteFactory/main.cpp:296-306]()

## 10. Conclusion

QuoteFactory serves as the market data hub for the WonderTrader framework, providing essential services for receiving, processing, and distributing market data. It supports flexible configuration, various data sources, and efficient data distribution mechanisms, making it a versatile component for both traditional and 24/7 markets.

---

# Page: Data Parser Adapters

# Data Parser Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CTPLoader/CTPLoader.cpp](src/CTPLoader/CTPLoader.cpp)
- [src/CTPLoader/TraderSpi.cpp](src/CTPLoader/TraderSpi.cpp)
- [src/CTPOptLoader/CTPOptLoader.cpp](src/CTPOptLoader/CTPOptLoader.cpp)
- [src/CTPOptLoader/TraderSpi.cpp](src/CTPOptLoader/TraderSpi.cpp)
- [src/Includes/IDataWriter.h](src/Includes/IDataWriter.h)
- [src/Includes/IParserApi.h](src/Includes/IParserApi.h)
- [src/LoaderRunner/CMakeLists.txt](src/LoaderRunner/CMakeLists.txt)
- [src/LoaderRunner/LoaderRunner.cpp](src/LoaderRunner/LoaderRunner.cpp)
- [src/LoaderRunner/LoaderRunner.vcxproj](src/LoaderRunner/LoaderRunner.vcxproj)
- [src/LoaderRunner/LoaderRunner.vcxproj.filters](src/LoaderRunner/LoaderRunner.vcxproj.filters)
- [src/QuoteFactory/main.cpp](src/QuoteFactory/main.cpp)
- [src/Share/cppcli.hpp](src/Share/cppcli.hpp)
- [src/WTSUtils/SignalHook.hpp](src/WTSUtils/SignalHook.hpp)
- [src/WTSUtils/StackTracer/StackTracer.h](src/WTSUtils/StackTracer/StackTracer.h)
- [src/WtBtRunner/WtBtRunner.cpp](src/WtBtRunner/WtBtRunner.cpp)
- [src/WtDtPorter/PorterDefs.h](src/WtDtPorter/PorterDefs.h)
- [src/WtDtPorter/WtDtPorter.cpp](src/WtDtPorter/WtDtPorter.cpp)
- [src/WtDtPorter/WtDtPorter.h](src/WtDtPorter/WtDtPorter.h)
- [src/WtDtPorter/WtDtRunner.cpp](src/WtDtPorter/WtDtRunner.cpp)
- [src/WtDtPorter/WtDtRunner.h](src/WtDtPorter/WtDtRunner.h)
- [src/WtExecMon/WtExecRunner.cpp](src/WtExecMon/WtExecRunner.cpp)
- [src/WtRunner/WtRunner.cpp](src/WtRunner/WtRunner.cpp)

</details>



Data Parser Adapters are a key component in the WonderTrader framework that provide a unified interface between various market data sources and the internal data processing pipeline. They handle the parsing of market data from different sources into standardized formats that can be used throughout the system, enabling the framework to support multiple data providers while keeping the rest of the system independent from the specifics of each data source.

For information about data storage and management, see [Data Management](#4). For details on how to build your own market data factory, see [QuoteFactory](#7.1).

## Architecture Overview

Data Parser Adapters sit between external market data sources and the internal data processing components of WonderTrader. They act as a bridge that transforms provider-specific data formats into the standardized WonderTrader data structures.

```mermaid
graph TD
    subgraph "External Data Sources"
        CTP["CTP Source"]
        XTP["XTP Source"]
        Custom["Custom Sources"]
        OtherAPIs["Other Market APIs"]
    end

    subgraph "WonderTrader"
        subgraph "Parser Layer"
            ParserAdapter["ParserAdapter"]
            ParserAdapterMgr["ParserAdapterMgr"]
            IParserApi["IParserApi"]
            IParserSpi["IParserSpi"]
        end

        subgraph "Core Components"
            DataManager["DataManager"]
            StateMonitor["StateMonitor"]
            IndexFactory["IndexFactory"]
        end

        subgraph "Data Storage"
            DataWriter["IDataWriter"]
            BarStorage["Bar Storage"]
            TickStorage["Tick Storage"]
        end
    end

    CTP -->|"Market Data"| ParserAdapter
    XTP -->|"Market Data"| ParserAdapter
    Custom -->|"Market Data"| ParserAdapter
    OtherAPIs -->|"Market Data"| ParserAdapter

    ParserAdapter -->|"Implements"| IParserApi
    ParserAdapter -->|"Callbacks"| IParserSpi
    ParserAdapterMgr -->|"Manages"| ParserAdapter

    ParserAdapter -->|"Normalized Data"| DataManager
    DataManager -->|"Processing"| DataWriter
    DataWriter -->|"Store Bars"| BarStorage
    DataWriter -->|"Store Ticks"| TickStorage
    StateMonitor -.->|"Session Control"| DataManager
    DataManager -.->|"Index Creation"| IndexFactory
```

Sources: [src/QuoteFactory/main.cpp:26-28](), [src/WtDtPorter/WtDtRunner.cpp:80-90](), [src/WtRunner/WtRunner.cpp:453-456]()

## Parser Adapter Interfaces

The Parser Adapter system is built around two key interfaces:

### IParserApi Interface

The `IParserApi` interface defines methods that a concrete parser must implement to connect to and receive data from a specific market data source.

```mermaid
classDiagram
    class IParserApi {
        +init(WTSVariant* config): bool
        +release(): void
        +connect(): bool
        +disconnect(): bool
        +isConnected(): bool
        +subscribe(const CodeSet& setCodes): void
        +unsubscribe(const CodeSet& setCodes): void
        +registerSpi(IParserSpi* spi): void
    }
    
    class IParserSpi {
        +handleEvent(WTSParserEvent e, int32_t ec): void
        +handleSymbolList(const WTSArray* aySymbols): void
        +handleQuote(WTSTickData* quote, uint32_t procFlag): void
        +handleOrderQueue(WTSOrdQueData* ordQueData): void
        +handleOrderDetail(WTSOrdDtlData* ordDetailData): void
        +handleTransaction(WTSTransData* transData): void
        +handleParserLog(WTSLogLevel ll, const char* message): void
        +getBaseDataMgr(): IBaseDataMgr*
    }
    
    class ParserAdapter {
        -IParserApi* _parser
        -IParserSpi* _spi
        -WTSVariant* _config
        +init(const char* id, WTSVariant* cfg): bool
        +connect(): bool
        +disconnect(): bool
        +run(): void
        +release(): void
        +subscribe(const CodeSet& setCodes): bool
        +unsubscribe(const CodeSet& setCodes): bool
        +handleQuote(WTSTickData* quote, uint32_t procFlag): void
    }
    
    IParserApi <|-- ParserAdapter : adapts
    ParserAdapter --> IParserSpi : uses
```

The `IParserApi` interface includes methods for:
- Initializing the parser with configuration parameters
- Connecting to and disconnecting from data sources
- Checking connection status
- Subscribing to and unsubscribing from specific market instruments
- Registering callbacks for parser events

Sources: [src/Includes/IParserApi.h:83-134]()

### IParserSpi Interface

The `IParserSpi` interface defines callback methods that are invoked by the parser when specific events occur or data is received.

Key callback methods include:
- `handleEvent` - Handles connection, disconnection, login, and logout events
- `handleSymbolList` - Processes the list of available trading instruments
- `handleQuote` - Processes real-time quote data (most critical method)
- `handleOrderQueue`, `handleOrderDetail`, `handleTransaction` - Process Level 2 market data
- `handleParserLog` - Handles log messages from the parser

Sources: [src/Includes/IParserApi.h:28-77]()

## Adapter Implementation

The `ParserAdapter` class implements the adapter pattern, wrapping different market data parser implementations and providing a uniform interface to the rest of the system.

```mermaid
graph TD
    subgraph "WonderTrader Applications"
        QuoteFactory["QuoteFactory"]
        WtRunner["WtRunner"]
        WtDtRunner["WtDtRunner"]
        WtExecRunner["WtExecRunner"]
    end

    subgraph "Parser Adapter System"
        ParserAdapter["ParserAdapter"]
        ParserAdapterMgr["ParserAdapterMgr"]
        subgraph "Parser Implementations"
            CTPParser["CTP Parser"]
            XTPParser["XTP Parser"]
            CustomParser["Custom Parser"]
        end
    end

    QuoteFactory -->|"creates and uses"| ParserAdapterMgr
    WtRunner -->|"creates and uses"| ParserAdapterMgr
    WtDtRunner -->|"creates and uses"| ParserAdapterMgr
    WtExecRunner -->|"creates and uses"| ParserAdapterMgr

    ParserAdapterMgr -->|"manages"| ParserAdapter
    ParserAdapter -->|"wraps"| CTPParser
    ParserAdapter -->|"wraps"| XTPParser
    ParserAdapter -->|"wraps"| CustomParser
```

The adapter implementation:
1. Loads the appropriate parser module based on configuration
2. Initializes the parser with required parameters
3. Registers itself as a callback handler for parser events
4. Translates parser-specific data formats into WonderTrader's standardized formats
5. Forwards the processed data to the data management components

Sources: [src/QuoteFactory/main.cpp:87-90](), [src/WtRunner/WtRunner.cpp:453-456](), [src/WtDtPorter/WtDtRunner.cpp:276-278]()

## Configuration

Parser Adapters are typically configured through configuration files (YAML or JSON). The configuration is loaded by the application and passed to the ParserAdapter during initialization.

A sample parser configuration section might look like:

```
parsers:
  - id: parser1
    active: true
    module: ParserCTP
    front: tcp://xxx.xxx.xxx.xxx:xxxx
    broker: xxxx
    user: username
    pass: password
    auth: authcode
  - id: parser2
    active: true
    module: ParserXTP
    host: xxx.xxx.xxx.xxx
    port: xxxx
    user: username
    pass: password
```

Key configuration parameters include:
- `id` - Unique identifier for the parser
- `active` - Whether the parser is active
- `module` - The parser module to load
- Other parameters specific to the parser implementation (connection details, credentials, etc.)

Sources: [src/QuoteFactory/main.cpp:218-246](), [src/WtRunner/WtRunner.cpp:166-196]()

## Data Flow

The following sequence diagram illustrates how market data flows through the system using Parser Adapters:

```mermaid
sequenceDiagram
    participant DataSource as "Market Data Source"
    participant ParserModule as "Parser Module"
    participant ParserAdapter as "ParserAdapter"
    participant ParserAdapterMgr as "ParserAdapterMgr"
    participant DataManager as "DataManager"
    participant DataWriter as "DataWriter"
    participant Storage as "Data Storage"

    DataSource->>ParserModule: Raw Market Data
    ParserModule->>ParserAdapter: handleQuote(tick)
    
    activate ParserAdapter
    ParserAdapter->>DataManager: handleQuote(standardized tick, procFlag)
    deactivate ParserAdapter
    
    activate DataManager
    DataManager->>DataManager: Process Tick Data
    DataManager->>DataWriter: writeTick(processedTick)
    deactivate DataManager
    
    activate DataWriter
    DataWriter->>Storage: Store Tick Data
    DataWriter-->>DataManager: Success/Failure
    deactivate DataWriter
    
    DataManager-->>ParserAdapter: Return
    ParserAdapter-->>ParserModule: Return
```

The data flow process:
1. External market data source sends raw data to the parser module
2. Parser module processes the data and calls `handleQuote` on the ParserAdapter
3. ParserAdapter standardizes the data and forwards it to the DataManager
4. DataManager processes the data and sends it to the appropriate DataWriter
5. DataWriter stores the data and/or broadcasts it to other components

Sources: [src/WtDtPorter/WtDtRunner.cpp:328-342](), [src/QuoteFactory/main.cpp:176-184]()

## Extended Parser Support

WonderTrader allows extending the system with custom parsers. There are two ways to add new parsers:

### 1. Implementing a Native Parser

Create a new parser by implementing the `IParserApi` interface:

1. Create a class that inherits from `IParserApi`
2. Implement all required methods
3. Package as a dynamically loadable library
4. Configure WonderTrader to load your parser

### 2. Using the Extended Parser Interface

WonderTrader provides a mechanism to integrate external parsers through an extension API:

```mermaid
graph TD
    subgraph "External Application"
        ExternalParser["External Parser"]
    end
    
    subgraph "WonderTrader"
        ExpParser["ExpParser"]
        ParserAdapter["ParserAdapter"]
        DataManager["DataManager"]
    end
    
    ExternalParser -->|"parser_push_quote()"| ExpParser
    ExpParser -->|"handleQuote()"| ParserAdapter
    ParserAdapter -->|"normalized data"| DataManager
```

This approach uses callback functions:
- `register_parser_callbacks` - Registers callbacks for parser events
- `parser_push_quote` - Pushes quotes from external sources into WonderTrader

Sources: [src/WtDtPorter/WtDtRunner.h:44-54](), [src/WtDtPorter/WtDtPorter.h:26-48]()

## Implementation in Different Modules

Parser Adapters are used across multiple modules in WonderTrader:

| Module | Purpose | Parser Adapter Usage |
|--------|---------|----------------------|
| QuoteFactory | Market data collection and distribution | Primary component for data ingestion |
| WtRunner | Trading strategy execution | Receives market data for strategy execution |
| WtDtRunner | Data toolkit runner | Handles market data for data processing and storage |
| WtExecRunner | Execution monitoring | Receives market data for execution analysis |

Each module initializes Parser Adapters in a similar way:
1. Load configuration (from file or memory)
2. Create ParserAdapter instances
3. Initialize adapters with configuration
4. Add adapters to a ParserAdapterMgr
5. Run the adapters to start receiving data

Sources: [src/QuoteFactory/main.cpp:71-94](), [src/WtRunner/WtRunner.cpp:431-462](), [src/WtDtPorter/WtDtRunner.cpp:258-281](), [src/WtExecMon/WtExecRunner.cpp:199-231]()

## Example Implementation Flow

The typical implementation flow for utilizing Parser Adapters is:

```mermaid
graph TD
    A["1. Load Configuration File"] --> B["2. Create ParserAdapterMgr"]
    B --> C["3. Parse Configuration"]
    C --> D["4. For each parser config:"]
    D --> E["5. Create ParserAdapter"]
    E --> F["6. Initialize ParserAdapter"]
    F --> G["7. Add to ParserAdapterMgr"]
    G --> H["8. Run ParserAdapterMgr"]
    H --> I["9. ParserAdapters connect to sources"]
    I --> J["10. Data flows through system"]
```

This pattern is consistently followed across different WonderTrader modules, providing a uniform way to handle market data from various sources.

Sources: [src/QuoteFactory/main.cpp:218-251]()

## Conclusion

Data Parser Adapters are a critical component in WonderTrader's architecture, enabling the system to connect to multiple market data sources through a standardized interface. The adapter pattern implemented by ParserAdapter allows easy integration of new data sources while keeping the rest of the system insulated from the specifics of each source.

The flexible configuration system and extensive callback mechanisms make it possible to tailor the behavior of Parser Adapters to different market data sources and application requirements, while the extended parser interface allows integration with external systems.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Share/CodeHelper.hpp](src/Share/CodeHelper.hpp)
- [src/Share/IniHelper.hpp](src/Share/IniHelper.hpp)
- [src/Share/StrUtil.hpp](src/Share/StrUtil.hpp)
- [src/Share/charconv.hpp](src/Share/charconv.hpp)
- [src/TestUnits/test_codehelper.cpp](src/TestUnits/test_codehelper.cpp)
- [src/WTSTools/CsvHelper.cpp](src/WTSTools/CsvHelper.cpp)
- [src/WTSTools/CsvHelper.h](src/WTSTools/CsvHelper.h)
- [src/WtShareHelper/ShareBlocks.cpp](src/WtShareHelper/ShareBlocks.cpp)
- [src/WtShareHelper/ShareBlocks.h](src/WtShareHelper/ShareBlocks.h)
- [src/WtShareHelper/WtShareHelper.cpp](src/WtShareHelper/WtShareHelper.cpp)
- [src/WtShareHelper/WtShareHelper.h](src/WtShareHelper/WtShareHelper.h)
- [src/WtUftCore/ShareManager.cpp](src/WtUftCore/ShareManager.cpp)
- [src/WtUftCore/ShareManager.h](src/WtUftCore/ShareManager.h)

</details>



This page describes the sophisticated features that extend WonderTrader's core functionality, focusing on components that enable high-performance and specialized operations in trading applications. For information about basic system architecture, see [System Architecture](#1.1), and for details about strategy development, see [Strategy Development](#3).

## Shared Memory System

The Shared Memory System is a critical infrastructure component that enables fast, efficient inter-process communication (IPC) between different components of WonderTrader. This feature is particularly important for the Ultra-Fast Trading engine where minimizing latency is essential.

### Architecture and Data Structure

```mermaid
classDiagram
    class ShareBlocks {
        -ShmBlockMap _shm_blocks
        -CmdBlockMap _cmd_blocks
        +init_master(name, path)
        +init_slave(name, path)
        +update_slave(name, bForce)
        +allocate_string(domain, section, key, initVal)
        +allocate_int32(domain, section, key, initVal)
        +set_string(domain, section, key, val)
        +get_string(domain, section, key, defVal)
    }

    class ShmBlock {
        +char _flag[8]
        +char _name[32]
        +SecInfo _sections[MAX_SEC_CNT]
        +uint64_t _updatetime
        +uint32_t _count
    }

    class SecInfo {
        +char _name[32]
        +KeyInfo _keys[MAX_KEY_CNT]
        +uint16_t _count
        +uint16_t _state
        +uint32_t _offset
        +uint64_t _updatetime
        +char _data[1024]
    }

    class KeyInfo {
        +char _key[32]
        +ValueType _type
        +uint32_t _offset
        +uint64_t _updatetime
    }

    ShareBlocks "1" -- "many" ShmBlock: contains
    ShmBlock "1" -- "many" SecInfo: contains
    SecInfo "1" -- "many" KeyInfo: contains
```

The shared memory system is organized hierarchically:
- `ShareBlocks` is the top-level manager class that handles memory allocation and access
- Each `ShmBlock` represents a named domain of shared memory
- Domains contain multiple `SecInfo` sections
- Sections contain multiple `KeyInfo` key-value pairs
- The actual data is stored in the `_data` buffer of each section

Sources: [src/WtShareHelper/ShareBlocks.h:102-192](), [src/WtShareHelper/ShareBlocks.cpp:8-79]()

### Master-Slave Model

The shared memory system implements a master-slave architecture:

```mermaid
graph TB
    subgraph "Master Process"
        MP["Master Process"]
        MS["init_master()"]
        MA["Memory Allocation"]
        MW["Write Access"]
    end
    
    subgraph "Shared Memory"
        MB["Memory Block"]
        SD["Sections & Data"]
    end
    
    subgraph "Slave Process"
        SP["Slave Process"]
        SS["init_slave()"]
        SU["update_slave()"]
        SR["Read Access"]
    end
    
    MP --> MS
    MS --> MB
    MA --> SD
    MB --- SD
    SD --- SP
    SP --> SS
    SP --> SU
    SR --> SD
    MW --> SD
```

1. **Master Process**:
   - Calls `init_master()` to create and initialize the shared memory
   - Has full read-write access to the memory block
   - Can create new sections and keys
   - Manages data that needs to be shared

2. **Slave Process**:
   - Calls `init_slave()` to connect to existing shared memory
   - Periodically calls `update_slave()` to get updates
   - Typically has read-only access to the shared data

Sources: [src/WtShareHelper/ShareBlocks.cpp:8-121](), [src/WtShareHelper/WtShareHelper.cpp:6-25]()

### Command Channel

Beyond key-value data sharing, the system includes a command channel for inter-process command transmission:

```mermaid
sequenceDiagram
    participant Commander as "Commander Process"
    participant Memory as "Shared Memory"
    participant Worker as "Worker Process"
    
    Commander->>Memory: init_cmder("channel", true)
    Worker->>Memory: init_cmder("channel", false)
    
    Commander->>Memory: add_cmd("channel", "START_TRADING")
    Memory-->>Worker: get_cmd("channel", lastIdx) returns "START_TRADING"
    
    Commander->>Memory: add_cmd("channel", "STOP_TRADING")
    Memory-->>Worker: get_cmd("channel", lastIdx) returns "STOP_TRADING"
```

The command channel provides a lightweight mechanism for processes to send commands to each other without requiring complex networking or additional IPC mechanisms.

Sources: [src/WtShareHelper/ShareBlocks.h:86-97](), [src/WtShareHelper/ShareBlocks.cpp:624-739](), [src/WtShareHelper/WtShareHelper.cpp:150-163]()

## Code Helper System

The Code Helper provides standardization and information extraction functions for trading instrument codes across different exchanges and markets, ensuring consistent handling of various code formats.

### Code Standardization

```mermaid
graph LR
    subgraph "Raw Exchange Codes"
        RFC1["Future: IF2112"]
        RFC2["Option: IO2301-P-4000"]
        RFC3["Stock: 600000"]
    end
    
    subgraph "CodeHelper"
        CH["CodeHelper.standardize()"]
    end
    
    subgraph "Standardized WonderTrader Codes"
        SC1["CFFEX.IF.2112"]
        SC2["CFFEX.IO2301.P.4000"]
        SC3["SSE.STK.600000"]
    end
    
    RFC1 --> CH
    RFC2 --> CH
    RFC3 --> CH
    
    CH --> SC1
    CH --> SC2
    CH --> SC3
```

The Code Helper converts exchange-specific instrument codes into a standardized WonderTrader format, providing consistency across different markets and exchange systems.

### Code Information Extraction

The `CodeInfo` structure stores extracted information from standardized codes:

```mermaid
classDiagram
    class CodeInfo {
        +char _code[MAX_INSTRUMENT_LENGTH]
        +char _exchg[MAX_INSTRUMENT_LENGTH]
        +char _product[MAX_INSTRUMENT_LENGTH]
        +char _ruletag[MAX_INSTRUMENT_LENGTH]
        +char _fullpid[MAX_INSTRUMENT_LENGTH]
        +uint8_t _exright
        +isExright()
        +isForwardAdj()
        +isBackwardAdj()
        +stdCommID()
    }
    
    class CodeHelper {
        +extractStdCode(stdCode, hotMgr)
        +rawMonthCodeToStdCode(code, exchg)
        +rawFlatCodeToStdCode(code, exchg, pid)
        +rawFutOptCodeToStdCode(code, exchg)
        +isStdChnFutOptCode(code)
        +isMonthlyCode(code)
        +stdCodeToStdCommID2(stdCode)
    }
    
    CodeHelper -- CodeInfo: creates
```

The extracted information includes:
- Exchange code (`_exchg`)
- Product code (`_product`)
- Instrument code (`_code`)
- Adjustment flags for stocks (`_exright`)

Sources: [src/Share/CodeHelper.hpp:33-95](), [src/Share/CodeHelper.hpp:586-657]()

### Supported Code Types

The Code Helper supports various trading code formats:

| Code Type | Example | Description |
|-----------|---------|-------------|
| Futures | `CFFEX.IF.2112` | Regular futures contract |
| Hot Contracts | `DCE.m.HOT` | Most active futures contract |
| Secondary Contracts | `DCE.m.2ND` | Second most active contract |
| Options | `CFFEX.IO2007.C.4000` | Call option with strike price 4000 |
| Stocks | `SSE.STK.600000` | Regular stock |
| Forward Adjusted | `SSE.STK.600000-` | Price adjusted for dividends (forward) |
| Backward Adjusted | `SSE.STK.600000+` | Price adjusted for dividends (backward) |

Sources: [src/Share/CodeHelper.hpp:126-222](), [src/TestUnits/test_codehelper.cpp:4-29]()

## Ultra-Fast Trading Integration

The Ultra-Fast Trading (UFT) engine leverages the shared memory system to achieve low-latency communication between its components. The `ShareManager` class bridges the UFT engine and the shared memory system.

```mermaid
graph TD
    subgraph "UFT Engine Components"
        UE["WtUftEngine"]
        SM["ShareManager"]
        SC["Strategy Context"]
    end
    
    subgraph "Shared Memory System"
        SB["ShareBlocks"]
        ED["Exchange Domain"]
        SD["Sync Domain"]
    end
    
    UE --> SM
    SM --> SB
    SB --> ED
    SB --> SD
    SC --> SM
```

### Parameter Synchronization

The UFT engine relies on shared memory for real-time parameter synchronization, crucial for high-frequency trading strategies where parameters may need updating without system restarts.

```mermaid
sequenceDiagram
    participant Config as "Configuration Tool"
    participant Memory as "Shared Memory"
    participant UFT as "UFT Engine"
    participant Strategy as "Trading Strategy"
    
    Config->>Memory: set_value("section", "key", value)
    Config->>Memory: commit_section("section")
    
    loop Watch loop
        UFT->>Memory: Check for updates
        Memory-->>UFT: Section update detected
        UFT->>Strategy: notify_params_update("section")
    end
    
    Strategy->>Memory: get_value("section", "key")
    Memory-->>Strategy: Returns updated value
    
    Strategy->>Strategy: Apply new parameters
```

The `ShareManager` continuously monitors the shared memory for parameter updates using a background thread. When changes are detected, it notifies the UFT engine, which then informs the affected strategy components.

Sources: [src/WtUftCore/ShareManager.h:36-136](), [src/WtUftCore/ShareManager.cpp:53-86]()

## Utility Components

WonderTrader includes several utility components that enhance its functionality:

### CSV Processing

The `CsvReader` class provides functionality for reading and parsing CSV files:

```mermaid
graph TD
    subgraph "CSV Reader Operations"
        L["load_from_file()"]
        N["next_row()"]
        G["get_int32/uint32/double/string()"]
    end
    
    subgraph "CSV File Structure"
        H["Headers"]
        R["Rows"]
        C["Cells"]
    end
    
    L --> H
    N --> R
    G --> C
    H --- R
    R --- C
```

Key features:
- Reading CSV files with custom field delimiters
- Automatic header field parsing and mapping
- Accessing data by column index or field name
- Type conversion functions for various data types

Sources: [src/WTSTools/CsvHelper.h:10-70](), [src/WTSTools/CsvHelper.cpp:8-178]()

### String Utilities and Character Encoding

The `StrUtil` class provides comprehensive string manipulation functions, while the character encoding utilities enable working with different text encodings:

| Component | Key Functions | Purpose |
|-----------|--------------|---------|
| StrUtil | trim(), split(), toLowerCase(), startsWith(), endsWith() | String manipulation for parsing and formatting |
| UTF8toChar | Convert UTF-8 to local encoding | Properly display international characters |
| ChartoUTF8 | Convert local encoding to UTF-8 | Ensure proper encoding for storage and transmission |
| URLEncode/Decode | URL-safe encoding of strings | Network communication and parameter passing |

These utilities ensure that WonderTrader can properly handle text data across different systems and locales.

Sources: [src/Share/StrUtil.hpp:23-557](), [src/Share/charconv.hpp:10-296]()

## Summary

WonderTrader's advanced features provide essential capabilities for building sophisticated, high-performance trading systems:

1. **Shared Memory System** enables efficient inter-process communication with minimal latency
2. **Code Helper** provides standardization and information extraction for various trading instrument codes
3. **UFT Integration** leverages shared memory for ultra-low-latency parameter synchronization
4. **Utility Components** offer additional functionality for data processing, string manipulation, and character encoding

These components form the foundation for implementing complex trading strategies with WonderTrader, particularly beneficial for high-frequency and algorithmic trading applications.

---

# Page: Shared Memory

# Shared Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/WtShareHelper/ShareBlocks.cpp](src/WtShareHelper/ShareBlocks.cpp)
- [src/WtShareHelper/ShareBlocks.h](src/WtShareHelper/ShareBlocks.h)
- [src/WtShareHelper/WtShareHelper.cpp](src/WtShareHelper/WtShareHelper.cpp)
- [src/WtShareHelper/WtShareHelper.h](src/WtShareHelper/WtShareHelper.h)
- [src/WtUftCore/ShareManager.cpp](src/WtUftCore/ShareManager.cpp)
- [src/WtUftCore/ShareManager.h](src/WtUftCore/ShareManager.h)

</details>



The Shared Memory system in WonderTrader provides a mechanism for inter-process communication (IPC) between different components of the trading framework. It enables multiple processes to share data efficiently through memory-mapped files, facilitating coordination between trading strategies, execution engines, and other system components.

## Overview

The Shared Memory system is implemented as a hierarchical key-value store with a master-slave architecture. It allows processes to read and write various data types, monitor changes, and react to updates in real-time. This is particularly important for the Ultra-Fast Trading (UFT) engine, which requires minimal latency for parameter updates and coordination.

```mermaid
flowchart TD
    subgraph "Shared Memory System"
        SHM["ShareBlocks"]
        Helper["WtShareHelper"]
        SMgr["ShareManager"]
    end
    
    subgraph "Processes"
        Master["Master Process"]
        Slave1["Slave Process 1"]
        Slave2["Slave Process 2"]
    end
    
    subgraph "Components"
        UFT["Ultra-Fast Trading Engine"]
        Other["Other WonderTrader Components"]
    end
    
    Master --> |"init_master()"| SHM
    Slave1 --> |"init_slave()"| SHM
    Slave2 --> |"init_slave()"| SHM
    
    SHM <--> |"Memory-Mapped File"| Helper
    Helper <--> SMgr
    
    SMgr --> UFT
    Helper --> Other
```

Sources: [src/WtShareHelper/ShareBlocks.h:104-136](), [src/WtShareHelper/WtShareHelper.h:1-76](), [src/WtUftCore/ShareManager.h:36-136]()

## Memory Organization

Shared memory is organized hierarchically into domains, sections, and key-value pairs:

```mermaid
classDiagram
    class ShmBlock {
        +char _flag[8]
        +char _name[32]
        +SecInfo _sections[MAX_SEC_CNT]
        +uint64_t _updatetime
        +uint32_t _count
    }
    
    class SecInfo {
        +char _name[32]
        +KeyInfo _keys[MAX_KEY_CNT]
        +uint16_t _count
        +uint16_t _state
        +uint32_t _offset
        +uint64_t _updatetime
        +char _data[1024]
    }
    
    class KeyInfo {
        +char _key[32]
        +ValueType _type
        +uint32_t _offset
        +uint64_t _updatetime
    }
    
    class ValueType {
        <<enumeration>>
        SMVT_INT32
        SMVT_UINT32
        SMVT_INT64
        SMVT_UINT64
        SMVT_DOUBLE
        SMVT_STRING
    }
    
    ShmBlock "1" *-- "0..64" SecInfo
    SecInfo "1" *-- "0..64" KeyInfo
    KeyInfo --> ValueType
```

Sources: [src/WtShareHelper/ShareBlocks.h:21-77]()

### Value Types

The Shared Memory system supports various data types for key-value pairs:

| Type ID | Type Name | Size (bytes) | Description |
|---------|-----------|--------------|-------------|
| 1 | SMVT_INT32 | 4 | 32-bit signed integer |
| 2 | SMVT_UINT32 | 4 | 32-bit unsigned integer |
| 3 | SMVT_INT64 | 8 | 64-bit signed integer |
| 4 | SMVT_UINT64 | 8 | 64-bit unsigned integer |
| 5 | SMVT_DOUBLE | 8 | Double-precision floating point |
| 6 | SMVT_STRING | 64 | Fixed-length string |

Sources: [src/WtShareHelper/ShareBlocks.h:21-29]()

## Master-Slave Architecture

The Shared Memory system uses a master-slave architecture where one process (usually the main trading engine) acts as the master with full read-write access, while other processes connect as slaves with read-only or limited write access.

```mermaid
sequenceDiagram
    participant Master as Master Process
    participant SHM as Shared Memory
    participant Slave as Slave Process
    
    Master->>SHM: init_master(domain, path)
    Note over Master,SHM: Creates memory-mapped file if it doesn't exist
    Master->>SHM: set_value(section, key, value)
    Master->>SHM: commit_section(section)
    
    Slave->>SHM: init_slave(domain, path)
    Note over Slave,SHM: Maps existing memory file
    Slave->>SHM: get_value(section, key)
    
    loop Monitoring
        Slave->>SHM: update_slave(domain)
        SHM-->>Slave: Returns updated values
    end
```

Sources: [src/WtShareHelper/ShareBlocks.cpp:8-121](), [src/WtUftCore/ShareManager.cpp:53-90]()

## Core Components

### ShareBlocks

The `ShareBlocks` class is the core implementation of the Shared Memory system. It handles memory mapping, data organization, and access to values. It's implemented as a singleton through the `ShareBlocks::one()` method.

Key methods include:
- `init_master()` / `init_slave()`: Initialize a shared memory domain
- `allocate_*()`: Allocate memory for a specific data type
- `set_*()` / `get_*()`: Set or get values of different types
- `commit_section()`: Commit changes to a section
- `update_slave()`: Update a slave's view of the shared memory

Sources: [src/WtShareHelper/ShareBlocks.h:104-136](), [src/WtShareHelper/ShareBlocks.cpp:8-121]()

### WtShareHelper

The `WtShareHelper` module provides a C-style API for using the Shared Memory system, which makes it accessible from different languages and modules. It directly forwards calls to the `ShareBlocks` singleton.

Sources: [src/WtShareHelper/WtShareHelper.h:14-76](), [src/WtShareHelper/WtShareHelper.cpp:1-163]()

### ShareManager

The `ShareManager` class provides higher-level functionality for the Ultra-Fast Trading engine. It initializes the shared memory system, manages parameter updates, and notifies the engine of changes.

```mermaid
flowchart TD
    subgraph "ShareManager"
        Init["initialize()"]
        Init --> InitDomain["init_domain()"]
        InitDomain --> Watch["start_watching()"]
        
        Watch --> |"Monitor thread"| CheckUpdates["Check for updates"]
        CheckUpdates --> |"If updated"| Notify["notify_params_update()"]
        Notify --> Engine
    end
    
    subgraph "ShareBlocks"
        Master["init_master()"]
        GetTime["get_section_updatetime()"]
    end
    
    subgraph "WtUftEngine"
        Engine["notify_params_update()"]
    end
    
    InitDomain --> Master
    CheckUpdates --> GetTime
```

Sources: [src/WtUftCore/ShareManager.h:36-136](), [src/WtUftCore/ShareManager.cpp:10-260]()

## Command System

In addition to the key-value store, the Shared Memory system also includes a command system for sending commands between processes.

```mermaid
classDiagram
    class CmdBlock {
        +uint32_t _capacity
        +volatile uint32_t _readable
        +volatile uint32_t _writable
        +uint32_t _cmdpid
        +CmdInfo _commands[]
    }
    
    class CmdInfo {
        +uint32_t _state
        +char _command[MAX_CMD_SIZE]
    }
    
    CmdBlock "1" *-- "*" CmdInfo
```

The command system operates like a circular buffer, with commands added by one process (the commander) and read by others. This is particularly useful for administrative commands or system-wide signals.

Sources: [src/WtShareHelper/ShareBlocks.h:79-100](), [src/WtShareHelper/ShareBlocks.cpp:624-740]()

## Usage Examples

### Initializing Shared Memory

To use the Shared Memory system, a process must first initialize it either as a master or slave:

```cpp
// Master initialization
init_master("domain_name", "path/to/file");

// Slave initialization
init_slave("domain_name", "path/to/file");
```

Sources: [src/WtShareHelper/WtShareHelper.h:15-17](), [src/WtUftCore/ShareManager.cpp:92-106]()

### Reading and Writing Values

The system supports reading and writing values of different types:

```cpp
// Writing values
set_double("section", "key", 1.23);
set_int32("section", "key", 100);
set_string("section", "key", "value");

// Reading values
double dVal = get_double("section", "key", 0.0);
int32_t iVal = get_int32("section", "key", 0);
const char* sVal = get_string("section", "key", "");
```

Sources: [src/WtShareHelper/WtShareHelper.h:45-67](), [src/WtUftCore/ShareManager.cpp:118-212]()

### Monitoring Changes

The `ShareManager` provides functionality to monitor changes to specific sections:

```cpp
// Start monitoring thread
ShareManager::self().start_watching(1000); // Check every 1000 microseconds

// Commit changes (as master)
ShareManager::self().commit_param_watcher("section_name");
```

Sources: [src/WtUftCore/ShareManager.cpp:53-116]()

## Implementation Details

### Memory Mapping

The Shared Memory system uses memory-mapped files for the actual shared memory implementation through the `BoostMappingFile` class. This provides an efficient way to share memory between processes by mapping a file into the address space of multiple processes.

Sources: [src/WtShareHelper/ShareBlocks.cpp:8-30]()

### Section and Key Management

The system manages sections and keys through a hierarchical structure:

1. Domains contain multiple sections
2. Sections contain multiple key-value pairs
3. Key-value pairs have a type and value

When a section is updated, its update time is recorded, allowing slave processes to detect changes.

Sources: [src/WtShareHelper/ShareBlocks.cpp:178-209](), [src/WtShareHelper/ShareBlocks.cpp:335-382]()

### Memory Allocation

Memory for values is allocated within each section's data area. The system keeps track of the offset for each key and ensures that there is enough space available.

Sources: [src/WtShareHelper/ShareBlocks.cpp:229-297](), [src/WtShareHelper/ShareBlocks.cpp:384-484]()

## Integration with WonderTrader

The Shared Memory system is primarily used by the Ultra-Fast Trading (UFT) engine for parameter sharing and updates. When parameters change, the UFT engine is notified and can adjust its strategies accordingly. This is essential for high-frequency trading strategies that need to adapt to changing market conditions quickly.

Sources: [src/WtUftCore/ShareManager.cpp:53-90]()

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Includes/IBaseDataMgr.h](src/Includes/IBaseDataMgr.h)
- [src/Includes/WTSCollection.hpp](src/Includes/WTSCollection.hpp)
- [src/Includes/WTSContractInfo.hpp](src/Includes/WTSContractInfo.hpp)
- [src/Includes/WTSError.hpp](src/Includes/WTSError.hpp)
- [src/Includes/WTSTypes.h](src/Includes/WTSTypes.h)
- [src/Includes/WTSVariant.hpp](src/Includes/WTSVariant.hpp)
- [src/Share/CodeHelper.hpp](src/Share/CodeHelper.hpp)
- [src/Share/IniHelper.hpp](src/Share/IniHelper.hpp)
- [src/Share/StrUtil.hpp](src/Share/StrUtil.hpp)
- [src/Share/charconv.hpp](src/Share/charconv.hpp)
- [src/TestUnits/test_codehelper.cpp](src/TestUnits/test_codehelper.cpp)
- [src/WTSTools/CsvHelper.cpp](src/WTSTools/CsvHelper.cpp)
- [src/WTSTools/CsvHelper.h](src/WTSTools/CsvHelper.h)
- [src/WTSTools/WTSBaseDataMgr.cpp](src/WTSTools/WTSBaseDataMgr.cpp)
- [src/WTSTools/WTSBaseDataMgr.h](src/WTSTools/WTSBaseDataMgr.h)

</details>



This document provides a comprehensive overview of the utility components in WonderTrader. These components serve as the foundation for many system operations, providing essential functionality for data manipulation, string handling, file parsing, collection management, and more. These utilities are used extensively throughout the codebase to facilitate common operations and promote code reuse.

## Core Utility Components Overview

WonderTrader contains several key utility components that provide essential functionality across the system. These include collection classes, data manipulation helpers, string utilities, and file handling components.

```mermaid
graph TD
    subgraph "Collection Utilities"
        WTSObject["WTSObject (Base Class)"]
        WTSCollection["Collection Classes"]
        WTSArray["WTSArray - Vector-based container"]
        WTSMap["WTSMap - Map-based container"]
        WTSHashMap["WTSHashMap - Hashmap container"]
        WTSQueue["WTSQueue - Queue container"]

        WTSObject --> WTSCollection
        WTSCollection --> WTSArray
        WTSCollection --> WTSMap
        WTSCollection --> WTSHashMap
        WTSCollection --> WTSQueue
    end

    subgraph "Data Management"
        BaseDataMgr["WTSBaseDataMgr"]
        ContractInfo["WTSContractInfo"]
        CommodityInfo["WTSCommodityInfo"]
        SessionInfo["WTSSessionInfo"]
    end

    subgraph "File and String Processing"
        CsvHelper["CsvHelper - CSV file processing"]
        IniHelper["IniHelper - INI file processing"]
        StrUtil["StrUtil - String manipulation"]
        CodeHelper["CodeHelper - Contract code handling"]
    end

    subgraph "Data Containers"
        WTSVariant["WTSVariant - JSON-like container"]
        WTSTypes["WTSTypes - Type definitions"]
    end

    subgraph "Error Handling"
        WTSError["WTSError - Error representation"]
    end

    BaseDataMgr --> ContractInfo
    BaseDataMgr --> CommodityInfo
    BaseDataMgr --> SessionInfo
    
    CodeHelper --> StrUtil
    WTSVariant --> WTSObject
    WTSError --> WTSObject
```

Sources: [src/Includes/WTSCollection.hpp](). [src/WTSTools/WTSBaseDataMgr.cpp](). [src/Share/CodeHelper.hpp](). [src/WTSTools/CsvHelper.cpp](). [src/Share/StrUtil.hpp](). [src/Share/IniHelper.hpp](). [src/Includes/WTSVariant.hpp](). [src/Includes/WTSError.hpp]().

## Collection Classes

The collection classes in WonderTrader extend C++ standard containers with reference counting capabilities. All collections inherit from the `WTSObject` base class, which provides reference counting functionality.

### WTSArray

`WTSArray` is a vector-based container for `WTSObject` pointers with built-in reference counting management.

```mermaid
classDiagram
    class WTSObject {
        +uint32_t m_uRefs
        +retain()
        +release()
    }
    
    class WTSArray {
        -std::vector<WTSObject*> _vec
        -bool _holding
        +create(): WTSArray*
        +size(): uint32_t
        +at(idx): WTSObject*
        +grab(idx): WTSObject*
        +append(obj, autoRetain)
        +set(idx, obj, autoRetain)
        +clear()
        +release()
        +sort(func)
    }
    
    WTSObject <|-- WTSArray
```

Sources: [src/Includes/WTSCollection.hpp:32-303]()

Key features:
- Methods to access and manipulate elements: `at()`, `grab()`, `append()`, `set()`
- Automatic reference counting management
- Iterator support for standard algorithm integration

### WTSMap and WTSHashMap

`WTSMap` and `WTSHashMap` are associative containers that map keys to `WTSObject` pointers with built-in reference counting management.

```mermaid
classDiagram
    class WTSObject {
        +uint32_t m_uRefs
        +retain()
        +release()
    }
    
    class WTSMap~T~ {
        -std::map<T, WTSObject*> _map
        +create(): WTSMap<T>*
        +size(): uint32_t
        +get(key): WTSObject*
        +grab(key): WTSObject*
        +add(key, obj, autoRetain)
        +remove(key)
        +clear()
        +release()
    }
    
    class WTSHashMap~T,Hash~ {
        -wt_hashmap<T, WTSObject*, Hash> _map
        +create(): WTSHashMap<T,Hash>*
        +size(): uint32_t
        +get(key): WTSObject*
        +grab(key): WTSObject*
        +add(key, obj, autoRetain)
        +remove(key)
        +clear()
        +release()
    }
    
    WTSObject <|-- WTSMap
    WTSObject <|-- WTSHashMap
```

Sources: [src/Includes/WTSCollection.hpp:313-584](), [src/Includes/WTSCollection.hpp:592-750]()

Key features:
- Template-based design for flexible key types
- Methods for key-based access and manipulation: `get()`, `grab()`, `add()`, `remove()`
- `WTSHashMap` provides more efficient lookups for larger datasets using hash tables

### WTSQueue

`WTSQueue` implements a double-ended queue with reference counting for `WTSObject` pointers.

```mermaid
classDiagram
    class WTSObject {
        +uint32_t m_uRefs
        +retain()
        +release()
    }
    
    class WTSQueue {
        -std::deque<WTSObject*> _queue
        +create(): WTSQueue*
        +push(obj, autoRetain)
        +pop()
        +front(retain): WTSObject*
        +back(retain): WTSObject*
        +size(): uint32_t
        +empty(): bool
        +clear()
        +release()
    }
    
    WTSObject <|-- WTSQueue
```

Sources: [src/Includes/WTSCollection.hpp:753-873]()

Key features:
- Standard queue operations: `push()`, `pop()`, `front()`, `back()`
- Automatic reference counting management
- Iteration support

## Data Management Utilities

### WTSBaseDataMgr

`WTSBaseDataMgr` is a central component for managing trading-related base data such as contracts, commodities, trading sessions, and holiday schedules.

```mermaid
classDiagram
    class IBaseDataMgr {
        <<interface>>
        +getCommodity(stdPID): WTSCommodityInfo*
        +getCommodity(exchg, pid): WTSCommodityInfo*
        +getContract(code, exchg, uDate): WTSContractInfo*
        +getContracts(exchg, uDate): WTSArray*
        +getSession(sid): WTSSessionInfo*
        +getSessionByCode(code, exchg): WTSSessionInfo*
        +getAllSessions(): WTSArray*
        +isHoliday(stdPID, uDate, isTpl): bool
        +calcTradingDate(stdPID, uDate, uTime, isSession): uint32_t
        +getBoundaryTime(stdPID, tDate, isSession, isStart): uint64_t
    }
    
    class WTSBaseDataMgr {
        -WTSExchgContract* m_mapExchgContract
        -WTSSessionMap* m_mapSessions
        -WTSCommodityMap* m_mapCommodities
        -WTSContractMap* m_mapContracts
        -TradingDayTplMap m_mapTradingDay
        -SessionCodeMap m_mapSessionCode
        +loadSessions(filename): bool
        +loadCommodities(filename): bool
        +loadContracts(filename): bool
        +loadHolidays(filename): bool
        +getTradingDate(stdPID, uOffDate, uOffMinute, isTpl): uint32_t
        +getNextTDate(stdPID, uDate, days, isTpl): uint32_t
        +getPrevTDate(stdPID, uDate, days, isTpl): uint32_t
        +isTradingDate(stdPID, uDate, isTpl): bool
        +setTradingDate(stdPID, uDate, isTpl): void
        +getSessionComms(sid): CodeSet*
    }
    
    IBaseDataMgr <|-- WTSBaseDataMgr
```

Sources: [src/WTSTools/WTSBaseDataMgr.h:28-80](), [src/WTSTools/WTSBaseDataMgr.cpp:23-874]()

Key features:
- Contract and commodity information management
- Trading session management
- Holiday calendar management
- Trading date calculations
- Configuration loading from files

### Data Flow in WTSBaseDataMgr

```mermaid
flowchart TD
    subgraph "Configuration Files"
        Sessions["Sessions Config"]
        Commodities["Commodities Config"]
        Contracts["Contracts Config"]
        Holidays["Holidays Config"]
    end
    
    subgraph "Data Loading Process"
        loadSessions["loadSessions()"]
        loadCommodities["loadCommodities()"]
        loadContracts["loadContracts()"]
        loadHolidays["loadHolidays()"]
    end
    
    subgraph "Data Storage"
        SessionMap["m_mapSessions\n(WTSSessionMap)"]
        CommodityMap["m_mapCommodities\n(WTSCommodityMap)"]
        ContractMap["m_mapContracts\n(WTSContractMap)"]
        ExchgContractMap["m_mapExchgContract\n(WTSExchgContract)"]
        TradingDayMap["m_mapTradingDay\n(TradingDayTplMap)"]
        SessionCodeMap["m_mapSessionCode\n(SessionCodeMap)"]
    end
    
    subgraph "Access Methods"
        GetContract["getContract()"]
        GetCommodity["getCommodity()"]
        GetSession["getSession()"]
        CalcTradingDate["calcTradingDate()"]
        GetBoundaryTime["getBoundaryTime()"]
        IsHoliday["isHoliday()"]
    end
    
    Sessions --> loadSessions
    Commodities --> loadCommodities
    Contracts --> loadContracts
    Holidays --> loadHolidays
    
    loadSessions --> SessionMap
    loadCommodities --> CommodityMap
    loadCommodities --> SessionCodeMap
    loadContracts --> ContractMap
    loadContracts --> ExchgContractMap
    loadHolidays --> TradingDayMap
    
    SessionMap --> GetSession
    CommodityMap --> GetCommodity
    ContractMap --> GetContract
    ExchgContractMap --> GetContract
    TradingDayMap --> IsHoliday
    TradingDayMap --> CalcTradingDate
    TradingDayMap --> GetBoundaryTime
    SessionMap --> CalcTradingDate
    SessionMap --> GetBoundaryTime
```

Sources: [src/WTSTools/WTSBaseDataMgr.cpp:283-337](), [src/WTSTools/WTSBaseDataMgr.cpp:368-420](), [src/WTSTools/WTSBaseDataMgr.cpp:422-555](), [src/WTSTools/WTSBaseDataMgr.cpp:557-589]()

## Contract Code Utilities

### CodeHelper

`CodeHelper` provides functions for manipulating contract codes and extracting information from them. It handles various trading instrument code formats across different exchanges.

```mermaid
classDiagram
    class CodeHelper {
        +struct _CodeInfo CodeInfo
        +isStdChnFutOptCode(code): bool
        +isStdMonthlyFutCode(code): bool
        +stdCodeToStdCommID2(stdCode): string
        +rawMonthCodeToRawCommID(code): string
        +rawMonthCodeToStdCode(code, exchg, isComm): string
        +rawFlatCodeToStdCode(code, exchg, pid): string
        +isMonthlyCode(code): bool
        +rawFutOptCodeToStdCode(code, exchg): string
        +stdCodeToStdHotCode(stdCode): string
        +stdCodeToStd2ndCode(stdCode): string
        +stdFutOptCodeToRawCode(stdCode): string
        +extractStdChnFutOptCode(stdCode): CodeInfo
        +extractStdCode(stdCode, hotMgr): CodeInfo
    }
    
    class CodeInfo {
        +char _code[MAX_INSTRUMENT_LENGTH]
        +char _exchg[MAX_INSTRUMENT_LENGTH]
        +char _product[MAX_INSTRUMENT_LENGTH]
        +char _ruletag[MAX_INSTRUMENT_LENGTH]
        +char _fullpid[MAX_INSTRUMENT_LENGTH]
        +uint8_t _exright
        +isExright(): bool
        +isForwardAdj(): bool
        +isBackwardAdj(): bool
        +stdCommID(): const char*
        +clear()
        +hasRule(): bool
    }
    
    CodeHelper *-- CodeInfo
```

Sources: [src/Share/CodeHelper.hpp:33-659]()

Key features:
- Contract code format identification
- Code conversion between different formats
- Extraction of contract information from codes
- Support for various market-specific contract code formats

### Example Code Transformations

```mermaid
graph LR
    subgraph "Raw Contract Codes"
        RawFuture["Raw Future Code\nag1912"]
        RawOption["Raw Option Code\nIO2301-P-4000"]
        RawStock["Raw Stock Code\n600000"]
    end
    
    subgraph "Standard Contract Codes"
        StdFuture["Standard Future Code\nSHFE.ag.1912"]
        StdOption["Standard Option Code\nCFFEX.IO2301.P.4000"]
        StdStock["Standard Stock Code\nSSE.STK.600000"]
    end
    
    StdFuture --> |"extractStdCode()"| ExtractedFuture["CodeInfo\nexchg=SHFE\ncode=ag1912\nproduct=ag"]
    StdOption --> |"extractStdCode()"| ExtractedOption["CodeInfo\nexchg=CFFEX\ncode=IO2301-P-4000\nproduct=IO"]
    StdStock --> |"extractStdCode()"| ExtractedStock["CodeInfo\nexchg=SSE\ncode=600000\nproduct=STK"]
    
    RawFuture --> |"rawMonthCodeToStdCode()"| StdFuture
    RawOption --> |"rawFutOptCodeToStdCode()"| StdOption
    RawStock --> |"rawFlatCodeToStdCode()"| StdStock
```

Sources: [src/Share/CodeHelper.hpp:130-330](), [src/Share/CodeHelper.hpp:437-520](), [src/Share/CodeHelper.hpp:582-658](), [src/TestUnits/test_codehelper.cpp:4-150]()

## String and File Utilities

### StrUtil

`StrUtil` provides a comprehensive set of string manipulation functions that are used throughout the WonderTrader framework.

```mermaid
classDiagram
    class StrUtil {
        +trim(str, delims, left, right): void
        +trim(str, delims, left, right): string
        +trimAllSpace(str): void
        +findFirst(str, ch): size_t
        +findLast(str, ch): size_t
        +split(str, delims, maxSplits): StringVector
        +split(str, ret, delims, maxSplits): void
        +toLowerCase(str): void
        +toUpperCase(str): void
        +makeLowerCase(str): string
        +makeUpperCase(str): string
        +startsWith(str, pattern, ignoreCase): bool
        +endsWith(str, pattern, ignoreCase): bool
        +standardisePath(init, bIsDir): string
        +splitFilename(qualifiedName, outBasename, outPath): void
        +match(str, pattern, caseSensitive): bool
        +BLANK(): const string
        +printf(pszFormat, ...): string
        +printf2(pszFormat, ...): string
        +extend(str, length): string
        +right(src, nCount): string
        +left(src, nCount): string
        +charCount(src, ch): size_t
        +replace(str, src, des): void
    }
```

Sources: [src/Share/StrUtil.hpp:23-557]()

Key features:
- String trimming and formatting
- String splitting and case conversion
- Pattern matching and comparison
- Path manipulation and standardization
- String extension and replacement

### CsvHelper

`CsvHelper` provides functionality for reading and parsing CSV files.

```mermaid
classDiagram
    class CsvReader {
        -std::ifstream _ifs
        -char _buffer[1024]
        -std::string _item_splitter
        -std::unordered_map<std::string, int32_t> _fields_map
        -std::vector<std::string> _current_cells
        +CsvReader(item_splitter)
        +load_from_file(filename): bool
        +next_row(): bool
        +col_count(): uint32_t
        +get_int32(col): int32_t
        +get_uint32(col): uint32_t
        +get_int64(col): int64_t
        +get_uint64(col): uint64_t
        +get_double(col): double
        +get_string(col): const char*
        +get_int32(field): int32_t
        +get_uint32(field): uint32_t
        +get_int64(field): int64_t
        +get_uint64(field): uint64_t
        +get_double(field): double
        +get_string(field): const char*
        +fields(): const char*
        -check_cell(col): bool
        -get_col_by_filed(field): int32_t
    }
```

Sources: [src/WTSTools/CsvHelper.h:10-70](), [src/WTSTools/CsvHelper.cpp:8-178]()

Key features:
- CSV file loading and parsing
- Column identification by name or index
- Type-safe data extraction methods
- Row-by-row iteration

### IniHelper

`IniHelper` provides functionality for reading and writing INI configuration files.

```mermaid
classDiagram
    class IniHelper {
        -boost::property_tree::ptree _root
        -std::string _fname
        -bool _loaded
        +load(szFile): void
        +save(filename): void
        +isLoaded(): bool
        +removeValue(szSec, szKey): void
        +removeSection(szSec): void
        +readValue<T>(szPath, defVal): T
        +readString(szSec, szKey, defVal): string
        +readInt(szSec, szKey, defVal): int
        +readUInt(szSec, szKey, defVal): uint32_t
        +readBool(szSec, szKey, defVal): bool
        +readDouble(szSec, szKey, defVal): double
        +readSections(aySection): int
        +readSecKeyArray(szSec, ayKey): int
        +readSecKeyValArray(szSec, ayKey, ayVal): int
        +writeValue<T>(szPath, val): void
        +writeString(szSec, szKey, val): void
        +writeInt(szSec, szKey, val): void
        +writeUInt(szSec, szKey, val): void
        +writeBool(szSec, szKey, val): void
        +writeDouble(szSec, szKey, val): void
    }
```

Sources: [src/Share/IniHelper.hpp:22-221]()

Key features:
- INI file loading and saving
- Section and key-value pair management
- Type-safe value reading and writing
- Section enumeration and traversal

## Data Container Utilities

### WTSVariant

`WTSVariant` is a versatile data container similar to JSON, designed to store different types of data with reference counting support.

```mermaid
classDiagram
    class WTSObject {
        +uint32_t m_uRefs
        +retain(): void
        +release(): void
    }
    
    class WTSVariant {
        -ValueType _type
        -union _value
        +enum ValueType
        +createObject(): WTSVariant*
        +createArray(): WTSVariant*
        +has(key): bool
        +asInt32(): int32_t
        +asUInt32(): uint32_t
        +asInt64(): int64_t
        +asUInt64(): uint64_t
        +asDouble(): double
        +asString(): string
        +asCString(): const char*
        +asBoolean(): bool
        +getInt32(name): int32_t
        +getUInt32(name): uint32_t
        +getInt64(name): int64_t
        +getUInt64(name): uint64_t
        +getDouble(name): double
        +getString(name): string
        +getCString(name): const char*
        +getBoolean(name): bool
        +get(name): WTSVariant*
        +get(idx): WTSVariant*
        +append(...)
        +size(): uint32_t
        +isArray(): bool
        +isObject(): bool
        +memberNames(): MemberNames
    }
    
    WTSObject <|-- WTSVariant
```

Sources: [src/Includes/WTSVariant.hpp:37-751]()

Key features:
- Support for various data types: integers, strings, booleans, arrays, objects
- JSON-like hierarchy support with objects and arrays
- Type conversion methods for accessing values
- Methods for building and modifying data structures
- Reference counting for memory management

## Character Encoding Utilities

### Character Conversion

The `charconv.hpp` file provides utilities for character encoding conversion, primarily between UTF-8 and local encodings.

```mermaid
classDiagram
    class UTF8toChar {
        -char* t_string
        -bool needFree
        +UTF8toChar(utf8_string)
        +UTF8toChar(utf8_string)
        +init(utf8_string): void
        +operator const char*()
        +c_str(): const char*
        -isPureAscii(s): bool
    }
    
    class ChartoUTF8 {
        -char* utf8_string
        -bool needFree
        +ChartoUTF8(str)
        +ChartoUTF8(t_string)
        +init(t_string): void
        +operator const char*()
        +c_str(): const char*
        -isPureAscii(s): bool
    }
    
    class URLEncode {
        -std::string encoded_string
        +URLEncode(src)
        +operator const char*()
        -isPureAscii(s): bool
    }
    
    class URLDecode {
        -std::string decoded_string
        +URLDecode(src)
        +operator const char*()
    }
    
    class EncodingHelper {
        +isGBK(data, len): bool
        +preNUm(byte): int
        +isUtf8(data, len): bool
    }
```

Sources: [src/Share/charconv.hpp:10-375]()

Key features:
- UTF-8 to local encoding conversion (UTF8toChar)
- Local encoding to UTF-8 conversion (ChartoUTF8)
- URL encoding and decoding (URLEncode, URLDecode)
- Encoding detection helpers (EncodingHelper)

## Error Handling Utilities

### WTSError

`WTSError` provides a standardized way to represent and handle errors throughout the WonderTrader system.

```mermaid
classDiagram
    class WTSObject {
        +uint32_t m_uRefs
        +retain(): void
        +release(): void
    }
    
    class WTSError {
        -WTSErroCode m_errCode
        -std::string m_strMsg
        +create(ec, errmsg): WTSError*
        +getMessage(): const char*
        +getErrorCode(): WTSErroCode
    }
    
    WTSObject <|-- WTSError
```

Sources: [src/Includes/WTSError.hpp:16-39]()

Key features:
- Error code and message encapsulation
- Reference counting through WTSObject inheritance
- Factory method for creating error instances

## Common Data Types

The `WTSTypes.h` file defines common data types and enumerations used throughout the WonderTrader system.

### Key Enumerations

| Enumeration | Description | Example Values |
|-------------|-------------|----------------|
| ContractCategory | Types of trading contracts | CC_Stock, CC_Future, CC_FutOption, CC_ETFOption |
| OptionType | Types of options | OT_Call, OT_Put |
| CoverMode | Order cover modes | CM_OpenCover, CM_CoverToday |
| TradingMode | Trading modes | TM_Both, TM_Long, TM_LongT1 |
| PriceMode | Price handling modes | PM_Both, PM_Limit, PM_Market |
| WTSKlinePeriod | Candlestick periods | KP_Tick, KP_Minute1, KP_DAY |
| WTSLogLevel | Log severity levels | LL_DEBUG, LL_INFO, LL_ERROR |
| WTSPriceType | Order price types | WPT_ANYPRICE, WPT_LIMITPRICE |
| WTSTimeCondition | Order time conditions | WTC_IOC, WTC_GFD |
| WTSOrderState | Order states | WOS_AllTraded, WOS_Canceled |

Sources: [src/Includes/WTSTypes.h:16-374]()

## Integration of Utility Components

The utility components are used extensively throughout the WonderTrader system. Here's how they interact with each other and the rest of the system:

```mermaid
flowchart TD
    subgraph "Application Layer"
        Strategies["Trading Strategies"]
        Engines["Trading Engines"]
        DataServices["Data Services"]
    end
    
    subgraph "Utility Components"
        CodeHelper["CodeHelper"]
        BaseDataMgr["WTSBaseDataMgr"]
        Collections["Collection Classes"]
        StringUtils["String Utilities"]
        FileUtils["File Utilities"]
        DataContainers["Data Containers"]
        ErrorHandling["Error Handling"]
    end
    
    subgraph "Configuration Files"
        Config["Config Files"]
        BaseData["Base Data Files"]
    end
    
    subgraph "External Systems"
        DataFeeds["Market Data Feeds"]
        TradingPlatforms["Trading Platforms"]
    end
    
    FileUtils -->|"Loads"| Config
    FileUtils -->|"Loads"| BaseData
    
    BaseData -->|"Populates"| BaseDataMgr
    Config -->|"Configures"| Engines
    Config -->|"Configures"| Strategies
    
    BaseDataMgr -->|"Provides data to"| Engines
    BaseDataMgr -->|"Provides data to"| Strategies
    BaseDataMgr -->|"Provides data to"| DataServices
    
    CodeHelper -->|"Used by"| Engines
    CodeHelper -->|"Used by"| Strategies
    CodeHelper -->|"Used by"| DataServices
    
    Collections -->|"Used by"| BaseDataMgr
    Collections -->|"Used by"| Engines
    Collections -->|"Used by"| Strategies
    
    StringUtils -->|"Used by"| CodeHelper
    StringUtils -->|"Used by"| FileUtils
    
    DataContainers -->|"Used by"| BaseDataMgr
    DataContainers -->|"Used by"| Engines
    DataContainers -->|"Used by"| Strategies
    
    ErrorHandling -->|"Used by"| Engines
    ErrorHandling -->|"Used by"| Strategies
    ErrorHandling -->|"Used by"| DataServices
    
    DataFeeds -->|"Data processed with"| FileUtils
    DataFeeds -->|"Data processed with"| CodeHelper
    
    Engines -->|"Interfaces with"| TradingPlatforms
```

Sources: [src/Share/CodeHelper.hpp](). [src/WTSTools/WTSBaseDataMgr.cpp](). [src/Includes/WTSCollection.hpp](). [src/Share/StrUtil.hpp](). [src/WTSTools/CsvHelper.cpp](). [src/Share/IniHelper.hpp](). [src/Includes/WTSVariant.hpp](). [src/Includes/WTSError.hpp]().

## Conclusion

The utility components in WonderTrader provide essential functionality that is used throughout the system. These components handle common tasks such as data manipulation, string handling, file parsing, collection management, and error handling, allowing the higher-level components to focus on their specific responsibilities. The utilities are designed with efficiency, reusability, and type safety in mind, contributing to the overall robustness of the WonderTrader framework.