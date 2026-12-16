# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [build.bat](build.bat)
- [logo_qcode_noad.jpg](logo_qcode_noad.jpg)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



wtpy is the Python sub-framework of WonderTrader, providing a Python wrapper around the high-performance C++ trading system components. It allows traders and developers to implement, test, and deploy quantitative trading strategies in Python while leveraging the performance benefits of C++ for computationally intensive operations.

For information about the detailed system architecture, see [System Architecture](#2).

Sources: [setup.py:14-21](), [README.md:9-10]()

## Framework Purpose and Core Functionality

wtpy serves as a bridge between Python-based strategy development and WonderTrader's C++ execution engine. The framework supports three primary trading strategy paradigms:

1. **CTA (Commodity Trading Advisor)** strategies: For trend-following and pattern recognition trading
2. **HFT (High-Frequency Trading)** strategies: For high-frequency, low-latency trading
3. **SEL (Stock Selection)** strategies: For portfolio construction and stock selection

The framework provides comprehensive functionality for:
- Strategy development and execution
- Backtesting and performance analysis
- Data management and conversion
- Real-time trading and monitoring
- Strategy parameter optimization

Sources: [README.md:12-52](), [setup.py:14-21]()

## High-Level Architecture

The following diagram illustrates the high-level architecture of wtpy and its relationship with the WonderTrader C++ core components:

```mermaid
graph TB
    User["User Applications"] --> |"Uses"| wtpy["wtpy Framework"]
    
    subgraph "wtpy Core Components"
        StrategyLayer["Strategy Layer<br/>WtCoreDefs.py/StrategyDefs.py"] 
        ContextLayer["Context Layer<br/>CtaContext.py/HftContext.py/SelContext.py"]
        EngineLayer["Engine Layer<br/>WtEngine.py/WtBtEngine.py"]
        WrapperLayer["Wrapper Layer<br/>WtWrapper.py/WtBtWrapper.py"]
    end
    
    wtpy --> StrategyLayer
    StrategyLayer --> ContextLayer
    ContextLayer --> EngineLayer
    EngineLayer --> WrapperLayer
    
    WrapperLayer --> CPPCore["WonderTrader C++ Core Libraries<br/>Native DLLs/SOs"]
    
    CPPCore --> Trading["Trading Platform Interfaces"]
    CPPCore --> DataAccess["Market Data Access"]
    
    Trading --> Platforms["Trading Platforms<br/>CTP/XTP/FEMAS/etc."]
    DataAccess --> MarketData["Market Data Sources"]
```

wtpy implements a layered architecture that facilitates the separation of concerns:

1. **Strategy Layer**: Defines base classes for different strategy types (CTA, HFT, SEL) in `StrategyDefs.py`
2. **Context Layer**: Provides execution environments for strategies with market data access and order execution capabilities through `CtaContext.py`, `HftContext.py`, and `SelContext.py`
3. **Engine Layer**: Controls the trading and backtesting processes through `WtEngine.py` and `WtBtEngine.py`
4. **Wrapper Layer**: Bridges Python and C++ through wrapper classes in `WtWrapper.py` and `WtBtWrapper.py`
5. **C++ Core Layer**: Handles performance-critical operations through native libraries (DLLs on Windows, SOs on Linux)

Sources: [README.md:36-52](), [README.md:17-29]()

## Core Components

wtpy includes several core components that work together to provide a complete trading framework:

```mermaid
classDiagram
    class WtEngine {
        +init()
        +run()
        +config()
    }
    
    class WtBtEngine {
        +init()
        +run_backtest()
        +configBacktest()
    }
    
    class BaseCtaStrategy {
        +on_init()
        +on_calculate()
        +on_tick()
        +on_bar()
    }
    
    class BaseHftStrategy {
        +on_init()
        +on_tick()
        +on_bar()
        +on_order()
        +on_trade()
    }
    
    class BaseSelStrategy {
        +on_init()
        +on_calculate()
        +on_tick()
        +on_bar()
    }
    
    class CtaContext {
        +stra_enter_long()
        +stra_exit_long()
        +stra_get_bars()
        +stra_get_position()
    }
    
    class HftContext {
        +stra_buy()
        +stra_sell()
        +stra_get_ticks()
        +stra_get_orders()
    }
    
    class SelContext {
        +stra_get_bars()
        +stra_select_stocks()
    }
    
    class WtWrapper {
        +initialize_cta()
        +initialize_hft()
        +initialize_sel()
    }
    
    class WtBtWrapper {
        +initialize_cta()
        +initialize_hft()
        +initialize_sel()
        +run_backtest()
    }
    
    class WtDtServo {
        +get_bars()
        +get_ticks()
    }
    
    class WtCtaOptimizer {
        +set_strategy()
        +go()
        +analyze()
    }
    
    class WtMonSvr {
        +initialize()
        +start()
    }
    
    BaseCtaStrategy --> CtaContext : uses
    BaseHftStrategy --> HftContext : uses
    BaseSelStrategy --> SelContext : uses
    
    CtaContext --> WtEngine : interacts with
    HftContext --> WtEngine : interacts with
    SelContext --> WtEngine : interacts with
    
    CtaContext --> WtBtEngine : interacts with
    HftContext --> WtBtEngine : interacts with
    SelContext --> WtBtEngine : interacts with
    
    WtEngine --> WtWrapper : calls
    WtBtEngine --> WtBtWrapper : calls
    
    WtEngine --> WtDtServo : uses
    WtBtEngine --> WtDtServo : uses
    
    WtBtEngine <-- WtCtaOptimizer : optimizes
    
    WtEngine --> WtMonSvr : monitored by
```

These components serve specific roles:

### Engine Components
- `WtEngine`: Core real-time trading engine controlling the trading process
- `WtBtEngine`: Backtesting engine for strategy testing and historical performance analysis

### Strategy Components
- `BaseCtaStrategy`: Base class for CTA strategies defined in `StrategyDefs.py`
- `BaseHftStrategy`: Base class for HFT strategies defined in `StrategyDefs.py`
- `BaseSelStrategy`: Base class for SEL strategies defined in `StrategyDefs.py`

### Context Components
- `CtaContext`: Execution context for CTA strategies defined in `CtaContext.py`
- `HftContext`: Execution context for HFT strategies defined in `HftContext.py`
- `SelContext`: Execution context for SEL strategies defined in `SelContext.py`

### Wrapper Components
- `WtWrapper`: C++ wrapper for real-time trading defined in `wrapper/WtWrapper.py`
- `WtBtWrapper`: C++ wrapper for backtesting defined in `wrapper/WtBtWrapper.py`

### Data Components
- `WtDtServo`: Data service for accessing market data defined in `wrapper/WtDtServoApi.py`
- `WtDataHelper`: Data conversion and processing utilities defined in `wrapper/WtDtHelper.py`

### Monitoring Components
- `WtMonSvr`: Web-based monitoring server defined in `monitor/WtMonSvr.py`

### Optimization Components
- `WtCtaOptimizer`: Parameter optimization for CTA strategies defined in `apps/WtCtaOptimizer.py`
- `WtHftOptimizer`: Parameter optimization for HFT strategies

Sources: [README.md:36-52](), [README.md:39-47]()

## Strategy Implementation Flow

The following diagram illustrates the typical flow for implementing and executing a trading strategy in wtpy:

```mermaid
graph TD
    subgraph "Strategy Implementation"
        UserStrategy["User Strategy Implementation"]
        BaseStrategy["Base Strategy Classes<br/>BaseCtaStrategy/BaseHftStrategy/BaseSelStrategy"]
    end
    
    subgraph "Strategy Execution"
        Context["Strategy Contexts<br/>CtaContext/HftContext/SelContext"]
        Engine["Trading/Backtesting Engines<br/>WtEngine/WtBtEngine"]
        Wrapper["C++ Wrappers<br/>WtWrapper/WtBtWrapper"]
        CPP["C++ Core Libraries"]
    end
    
    UserStrategy --> |"Inherits from"| BaseStrategy
    UserStrategy --> |"Uses"| Context
    Context --> |"Interacts with"| Engine
    Engine --> |"Calls"| Wrapper
    Wrapper --> |"Interfaces with"| CPP
    
    CPP --> |"Accesses"| MarketData["Market Data"]
    CPP --> |"Executes"| Orders["Trading Orders"]
```

The strategy implementation flow follows these steps:

1. A user creates a trading strategy by inheriting from one of the base strategy classes (`BaseCtaStrategy`, `BaseHftStrategy`, or `BaseSelStrategy`).
2. The strategy interacts with the market through its respective context (`CtaContext`, `HftContext`, or `SelContext`), which provides methods for market data access and order execution.
3. The context communicates with the engine (`WtEngine` for real-time trading or `WtBtEngine` for backtesting).
4. The engine calls the appropriate wrapper (`WtWrapper` or `WtBtWrapper`), which interfaces with the C++ core libraries.
5. The C++ libraries handle market data access and order execution through platform-specific adapters.

Sources: [README.md:39-47](), [README.md:49-52]()

## Supported Trading Platforms and Data Sources

wtpy connects to various trading platforms and data sources through the WonderTrader C++ core libraries:

| Trading Platform | Description | Connector Module |
|------------------|-------------|------------------|
| CTP | China Financial Futures Exchange platform | CTP adapter |
| XTP | eXtended Trading Platform | XTP adapter |
| FEMAS | Front-End Management and Accessing System | FEMAS adapter |
| iTap | Interactive Trading Application Protocol | iTap adapter |
| CTPMini | Lightweight CTP implementation | CTPMini adapter |

| Data Source | Description | Parser Module |
|-------------|-------------|--------------|
| CTP | Market data from CTP | CTP parser |
| XTP | Market data from XTP | XTP parser |
| Custom | Custom data formats | ExtParser |
| Tushare | Chinese financial data | Tushare parser |
| TQSdk | TianQin data | TQSdk parser |

Sources: [README.md:237-327](), [README.md:26-28]()

## System Requirements and Installation

wtpy has the following system requirements:

- **Operating Systems**: 
  - Windows (32-bit and 64-bit)
  - Linux

- **Python Version**: Python 3.8 or higher

- **Dependencies** (as specified in `setup.py`):
  - numpy
  - pandas (version 1.3.5)
  - chardet
  - pyyaml
  - xlsxwriter
  - pyquery
  - psutil
  - fastapi
  - uvicorn
  - deap
  - websockets (version 10.4 or higher)

wtpy can be installed using pip:

```
pip install wtpy --upgrade
```

Sources: [setup.py:20-36](), [README.md:63-68]()

## Module Structure

wtpy is organized into several modules:

| Module | Description | Key Components |
|--------|-------------|----------------|
| apps | Application utilities | WtBtAnalyst, WtCtaOptimizer, WtHotPicker |
| wrapper | C++ interface wrappers | WtBtWrapper, WtWrapper, WtDtWrapper, WtDtHelper |
| monitor | Monitoring utilities | WtMonSvr, PushSvr, EventReceiver |
| Core modules | Strategy and engine implementations | WtCoreDefs, CtaContext, HftContext, SelContext, WtEngine, WtBtEngine |

Sources: [README.md:12-52]()

## Additional Resources

For more detailed information on specific components and usage, refer to the following wiki pages:

- [System Architecture](#2)
- [Core Components](#3)
- [Strategy Development](#4)
- [Backtesting](#5)
- [Monitoring System](#6)
- [Data Management](#7)
- [Optimization Tools](#8)
- [Platform Integration](#9)

Sources: [README.md:75-81]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [build.bat](build.bat)
- [logo_qcode_noad.jpg](logo_qcode_noad.jpg)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)
- [wtpy/wrapper/linux/libWtBtPorter.so](wtpy/wrapper/linux/libWtBtPorter.so)
- [wtpy/wrapper/linux/libWtDtPorter.so](wtpy/wrapper/linux/libWtDtPorter.so)
- [wtpy/wrapper/linux/libWtExecMon.so](wtpy/wrapper/linux/libWtExecMon.so)
- [wtpy/wrapper/linux/libWtPorter.so](wtpy/wrapper/linux/libWtPorter.so)
- [wtpy/wrapper/x64/WtBtPorter.dll](wtpy/wrapper/x64/WtBtPorter.dll)
- [wtpy/wrapper/x64/WtDtPorter.dll](wtpy/wrapper/x64/WtDtPorter.dll)
- [wtpy/wrapper/x64/WtExecMon.dll](wtpy/wrapper/x64/WtExecMon.dll)
- [wtpy/wrapper/x64/WtPorter.dll](wtpy/wrapper/x64/WtPorter.dll)
- [wtpy/wrapper/x86/WtBtPorter.dll](wtpy/wrapper/x86/WtBtPorter.dll)
- [wtpy/wrapper/x86/WtDtPorter.dll](wtpy/wrapper/x86/WtDtPorter.dll)
- [wtpy/wrapper/x86/WtExecMon.dll](wtpy/wrapper/x86/WtExecMon.dll)
- [wtpy/wrapper/x86/WtPorter.dll](wtpy/wrapper/x86/WtPorter.dll)

</details>



## Purpose and Scope

This document describes the architectural design of the WonderTrader Python Framework (wtpy). It covers the high-level system organization, key components, their interactions, and the overall data flow during both backtesting and live trading operations. The architecture provides a bridge between Python strategy implementation and the high-performance C++ trading core of WonderTrader.

For information about developing specific strategy types, see [Strategy Development](#4). For details on data management, see [Data Management](#7).

## Architecture Overview

The WonderTrader Python Framework (wtpy) is structured as a layered architecture that provides Python interfaces to a high-performance C++ trading engine. The framework supports various trading approaches including CTA (Commodity Trading Advisor), HFT (High-Frequency Trading), and SEL (Stock Selection) strategies.

```mermaid
graph TB
    subgraph "Python Strategy Layer"
        UserStrat["User Strategies"]
        BaseStrat["Base Strategy Classes<br/>(BaseCtaStrategy/BaseHftStrategy/BaseSelStrategy)"]
    end
    
    subgraph "Python Engine Layer"
        EngineClasses["Engine Classes<br/>(WtEngine/WtBtEngine)"]
        ContextClasses["Context Classes<br/>(CtaContext/HftContext/SelContext)"]
    end
    
    subgraph "Python-C++ Interface Layer"
        WrapperClasses["Wrapper Classes<br/>(WtWrapper/WtBtWrapper)"]
    end
    
    subgraph "C++ Core Layer"
        CoreLibs["WonderTrader C++ Core<br/>(DLLs/SOs)"]
    end
    
    subgraph "External Systems"
        DataFeeds["Market Data Feeds"]
        Trading["Trading Platforms"]
    end
    
    UserStrat --> BaseStrat
    BaseStrat --> ContextClasses
    ContextClasses --> EngineClasses
    EngineClasses --> WrapperClasses
    WrapperClasses --> CoreLibs
    CoreLibs --> DataFeeds
    CoreLibs --> Trading
```

Sources: [wtpy/wrapper/WtBtWrapper.py:14-739](wtpy/wrapper/WtBtWrapper.py:14-739), [wtpy/wrapper/WtWrapper.py:17-468](wtpy/wrapper/WtWrapper.py:17-468), [wtpy/WtBtEngine.py:22-51](wtpy/WtBtEngine.py:22-51), [wtpy/CtaContext.py:8-20](wtpy/CtaContext.py:8-20)

## Key Components

### Engine Layer

The Engine Layer serves as the central control point for all trading and backtesting operations. Two primary engine classes exist:

1. **WtBtEngine** - Manages backtesting operations, handling historical data replay and simulated order execution.
2. **WtEngine** - Controls real-time trading, interfacing with market data feeds and trading platforms.

Both engines initialize the appropriate C++ core libraries, manage strategy instances, and coordinate market data flow to strategies.

Sources: [wtpy/WtBtEngine.py:22-51](wtpy/WtBtEngine.py:22-51), [wtpy/WtEngine.py:1-20](wtpy/WtEngine.py:1-20)

### Wrapper Layer

The Wrapper Layer creates a bridge between Python and the C++ core libraries, using ctypes to interface with the compiled DLLs/SOs:

1. **WtBtWrapper** - Provides interfaces to the backtesting C++ core (`WtBtPorter.dll`/`libWtBtPorter.so`).
2. **WtWrapper** - Provides interfaces to the real-time trading C++ core (`WtPorter.dll`/`libWtPorter.so`).

These wrappers handle memory management, callback registration, and data conversion between Python and C++.

```mermaid
graph TB
    subgraph "Python Interface"
        PyAPI["Python API Methods"]
        Callbacks["Python Callbacks"]
    end
    
    subgraph "Wrapper Classes"
        WtWrapper["WtWrapper<br/>(Real-time)"]
        WtBtWrapper["WtBtWrapper<br/>(Backtesting)"]
    end
    
    subgraph "C++ Libraries"
        WtPorter["WtPorter.dll/so<br/>(Real-time Core)"]
        WtBtPorter["WtBtPorter.dll/so<br/>(Backtesting Core)"]
    end
    
    PyAPI --> WtWrapper
    PyAPI --> WtBtWrapper
    Callbacks --> WtWrapper
    Callbacks --> WtBtWrapper
    
    WtWrapper --> WtPorter
    WtBtWrapper --> WtBtPorter
```

Sources: [wtpy/wrapper/WtBtWrapper.py:14-26](wtpy/wrapper/WtBtWrapper.py:14-26), [wtpy/wrapper/WtWrapper.py:17-28](wtpy/wrapper/WtWrapper.py:17-28)

### Context Layer

The Context Layer provides the execution environment for strategies. Each strategy type has a dedicated context class:

1. **CtaContext** - For CTA (Commodity Trading Advisor) strategies, focused on trend-following and mean-reversion approaches.
2. **HftContext** - For HFT (High-Frequency Trading) strategies, optimized for high-speed trading with direct order management.
3. **SelContext** - For SEL (Stock Selection) strategies, designed for portfolio-based approaches.

Context objects provide access to market data, position information, and order management functions that strategies can use.

Sources: [wtpy/CtaContext.py:8-20](wtpy/CtaContext.py:8-20)

### Strategy Layer

The Strategy Layer is where users implement their trading logic by inheriting from base strategy classes:

1. **BaseCtaStrategy** - Base class for CTA strategies.
2. **BaseHftStrategy** - Base class for HFT strategies.
3. **BaseSelStrategy** - Base class for SEL strategies.

These base classes define the common interface (event handlers) that all strategies must implement.

## Data Flow Architecture

The data flow in the WonderTrader Python Framework follows a well-defined path from data sources to strategy execution:

```mermaid
sequenceDiagram
    participant DataSource as "Data Sources"
    participant CoreEngine as "C++ Core Engine"
    participant Wrapper as "Wrapper Classes"
    participant Engine as "Python Engine"
    participant Context as "Strategy Context"
    participant Strategy as "User Strategy"
    
    DataSource->>CoreEngine: Market Data (ticks/bars)
    CoreEngine->>Wrapper: Data callback events
    Wrapper->>Engine: Processed events
    Engine->>Context: Forward events
    Context->>Strategy: on_tick()/on_bar() callbacks
    Strategy->>Context: Trading actions
    Context->>Engine: Execute orders
    Engine->>Wrapper: Convert to C++ calls
    Wrapper->>CoreEngine: Execute in core
    CoreEngine-->>DataSource: Order execution (live trading)
```

This flow demonstrates how market data moves through the system and how trading decisions propagate back to the market. Key aspects of this data flow include:

1. **Market Data Processing**: External data flows into the C++ core where it's processed into standardized formats.
2. **Event Propagation**: Data events are passed through the layers via callbacks.
3. **Strategy Execution**: User strategy code reacts to events by making trading decisions.
4. **Order Management**: Trading signals flow back down through the layers to execution.

Sources: [wtpy/wrapper/WtBtWrapper.py:106-165](wtpy/wrapper/WtBtWrapper.py:106-165), [wtpy/CtaContext.py:130-168](wtpy/CtaContext.py:130-168)

## Module Organization

The framework is organized into several key modules:

| Module | Purpose | Key Classes |
|--------|---------|------------|
| `wtpy.wrapper` | C++ Interface | WtWrapper, WtBtWrapper |
| `wtpy.engine` | Trading/Backtesting Control | WtEngine, WtBtEngine |
| `wtpy.context` | Strategy Execution Environment | CtaContext, HftContext, SelContext |
| `wtpy.strategy` | Strategy Definition | BaseCtaStrategy, BaseHftStrategy, BaseSelStrategy |
| `wtpy.data` | Data Management | WtDtServo, WtDataHelper |
| `wtpy.apps` | Applications | WtBtAnalyst, WtCtaOptimizer, WtHotPicker |

## Strategy Execution Model

The strategy execution model in wtpy follows an event-driven approach:

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> WaitForData: on_init()
    
    state WaitForData {
        [*] --> Idle
        Idle --> ProcessTick: New Tick
        ProcessTick --> Idle: on_tick()
        Idle --> ProcessBar: Bar Closed
        ProcessBar --> Idle: on_bar()
        Idle --> Calculate: Calculation Triggered
        Calculate --> Idle: on_calculate()
    }
    
    WaitForData --> SessionEnd: Market Close
    SessionEnd --> SessionBegin: Next Day
    SessionBegin --> WaitForData
    
    SessionEnd: on_session_end()
    SessionBegin: on_session_begin()
```

Each strategy implements several key event handlers:
- `on_init()` - Called when the strategy is initialized
- `on_tick()` - Called on each new market tick
- `on_bar()` - Called when a new bar (candle) is completed
- `on_calculate()` - Called when strategy recalculation is triggered
- `on_session_begin()` - Called at the start of a trading session
- `on_session_end()` - Called at the end of a trading session

Sources: [wtpy/CtaContext.py:84-168](wtpy/CtaContext.py:84-168)

## Platform Deployment

The WonderTrader Python Framework can be deployed on different platforms, with platform-specific binary modules:

```mermaid
graph TB
    subgraph "Platform-Specific Components"
        subgraph "Windows"
            Win64["Windows x64"]
            Win32["Windows x32"]
            WinDLLs64["WtPorter.dll<br/>WtBtPorter.dll<br/>(x64)"]
            WinDLLs32["WtPorter.dll<br/>WtBtPorter.dll<br/>(x32)"]
        end
        
        subgraph "Linux"
            LinuxOS["Linux OS"]
            LinuxSO["libWtPorter.so<br/>libWtBtPorter.so"]
        end
    end
    
    subgraph "Python Framework (Cross-Platform)"
        PythonClasses["Python Classes"]
        ConfigFiles["Configuration Files<br/>(YAML/JSON)"]
        DataFiles["Data Files<br/>(CSV/WTF)"]
    end
    
    Win64 --> WinDLLs64
    Win32 --> WinDLLs32
    LinuxOS --> LinuxSO
    
    WinDLLs64 --> PythonClasses
    WinDLLs32 --> PythonClasses
    LinuxSO --> PythonClasses
    
    PythonClasses --> ConfigFiles
    PythonClasses --> DataFiles
```

The system supports both Windows (32-bit and 64-bit) and Linux environments, with appropriate DLL or SO files loaded based on the platform. The `PlatformHelper` class in the wrapper module handles the platform-specific loading of libraries.

Sources: [wtpy/wrapper/WtBtWrapper.py:30-34](wtpy/wrapper/WtBtWrapper.py:30-34), [setup.py:15-36](setup.py:15-36)

## Configuration Architecture

Configuration in wtpy uses a hierarchical approach with YAML or JSON files:

```mermaid
graph TB
    subgraph "Configuration Files"
        MainConfig["config.yaml/json<br/>(Main Configuration)"]
        Contracts["contracts.json<br/>(Instrument Definitions)"]
        Commodities["commodities.json<br/>(Product Definitions)"]
        Sessions["sessions.json<br/>(Trading Sessions)"]
        Holidays["holidays.json<br/>(Trading Holidays)"]
    end
    
    subgraph "Engine Configuration"
        EngineCfg["Engine Configuration"]
        StrategyCfg["Strategy Configuration"]
        DataCfg["Data Source Configuration"]
        ExecutionCfg["Execution Configuration"]
    end
    
    MainConfig --> EngineCfg
    MainConfig --> StrategyCfg
    MainConfig --> DataCfg
    MainConfig --> ExecutionCfg
    
    Contracts --> EngineCfg
    Commodities --> EngineCfg
    Sessions --> EngineCfg
    Holidays --> EngineCfg
```

The configuration system supports both file-based and programmatic configuration, allowing users to either load configuration from files or set configuration parameters directly through API calls.

Sources: [wtpy/WtBtEngine.py:101-175](wtpy/WtBtEngine.py:101-175), [wtpy/WtBtEngine.py:182-301](wtpy/WtBtEngine.py:182-301)

## Cross-Language Integration

A key architectural feature of wtpy is its integration between Python and C++:

```mermaid
graph TB
    subgraph "Python Side"
        PyStrat["Python Strategy"]
        PyContext["Context Objects"]
        PyWrapper["Wrapper Classes"]
        PyCallbacks["Callback Functions"]
    end
    
    subgraph "C++ Side"
        CoreEngine["Core Engine"]
        CtpParsers["Data Parsers"]
        ExecModules["Execution Modules"]
    end
    
    PyStrat <--> PyContext
    PyContext <--> PyWrapper
    PyWrapper <--> PyCallbacks
    
    PyCallbacks <--> CoreEngine
    CoreEngine <--> CtpParsers
    CoreEngine <--> ExecModules
    
    classDef python fill:#f9f,stroke:#333,stroke-width:1px;
    classDef cpp fill:#9cf,stroke:#333,stroke-width:1px;
    
    class PyStrat,PyContext,PyWrapper,PyCallbacks python;
    class CoreEngine,CtpParsers,ExecModules cpp;
```

The system uses Python callbacks registered with the C++ core to handle data events and strategy execution. This architecture allows the performance-critical components to run in C++ while enabling the flexibility of Python for strategy development.

Key integration points include:
- Callback registration for different event types
- Memory management and data structure conversion between languages
- Error handling across the language boundary

Sources: [wtpy/wrapper/WtBtWrapper.py:390-466](wtpy/wrapper/WtBtWrapper.py:390-466), [wtpy/wrapper/WtWrapper.py:436-508](wtpy/wrapper/WtWrapper.py:436-508)

## Conclusion

The WonderTrader Python Framework (wtpy) provides a robust architecture that combines the ease of use of Python with the performance of C++. Its layered design separates concerns between strategy development, execution environment, and core engine functionality, making it suitable for various trading approaches from high-frequency trading to longer-term strategies.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)
- [wtpy/wrapper/linux/libWtBtPorter.so](wtpy/wrapper/linux/libWtBtPorter.so)
- [wtpy/wrapper/linux/libWtDtPorter.so](wtpy/wrapper/linux/libWtDtPorter.so)
- [wtpy/wrapper/linux/libWtExecMon.so](wtpy/wrapper/linux/libWtExecMon.so)
- [wtpy/wrapper/linux/libWtPorter.so](wtpy/wrapper/linux/libWtPorter.so)
- [wtpy/wrapper/x64/WtBtPorter.dll](wtpy/wrapper/x64/WtBtPorter.dll)
- [wtpy/wrapper/x64/WtDtPorter.dll](wtpy/wrapper/x64/WtDtPorter.dll)
- [wtpy/wrapper/x64/WtExecMon.dll](wtpy/wrapper/x64/WtExecMon.dll)
- [wtpy/wrapper/x64/WtPorter.dll](wtpy/wrapper/x64/WtPorter.dll)
- [wtpy/wrapper/x86/WtBtPorter.dll](wtpy/wrapper/x86/WtBtPorter.dll)
- [wtpy/wrapper/x86/WtDtPorter.dll](wtpy/wrapper/x86/WtDtPorter.dll)
- [wtpy/wrapper/x86/WtExecMon.dll](wtpy/wrapper/x86/WtExecMon.dll)
- [wtpy/wrapper/x86/WtPorter.dll](wtpy/wrapper/x86/WtPorter.dll)

</details>



This page provides a detailed overview of the key components that form the foundation of the WonderTrader Python (wtpy) framework. The core components allow users to create, backtest, and deploy various trading strategies in a unified Python interface while leveraging the performance of underlying C++ libraries.

For information about how these components fit into the overall architecture, see [System Architecture](#2). For specifics on using individual components, see [Engine Layer](#3.1), [Wrapper Layer](#3.2), and [Strategy Contexts](#3.3).

## Component Overview

The wtpy framework is built on several key components that work together to provide a comprehensive trading system:

```mermaid
graph TB
    subgraph "Python Layer"
        Engine["Engine Layer<br/>(WtEngine/WtBtEngine)"]
        Wrapper["Wrapper Layer<br/>(WtWrapper/WtBtWrapper)"]
        Context["Strategy Contexts<br/>(CtaContext/HftContext/SelContext)"]
        Strategy["Strategy Classes<br/>(BaseCtaStrategy/BaseHftStrategy/BaseSelStrategy)"]
    end
    
    subgraph "C++ Layer"
        CPPLibs["C++ Libraries<br/>(WtPorter.dll/WtBtPorter.dll)"]
    end
    
    Strategy --> Context
    Context --> Engine
    Engine --> Wrapper
    Wrapper --> CPPLibs
```

Sources:
- [wtpy/WtBtEngine.py:1-56](wtpy/WtBtEngine.py:1-56)
- [wtpy/wrapper/WtBtWrapper.py:15-47](wtpy/wrapper/WtBtWrapper.py:15-47)
- [wtpy/wrapper/WtWrapper.py:17-47](wtpy/wrapper/WtWrapper.py:17-47)
- [wtpy/CtaContext.py:8-37](wtpy/CtaContext.py:8-37)

## Detailed Component Architecture

### Engine Layer

The Engine Layer is the core control center of the wtpy framework, responsible for coordinating strategy execution, data flow, and system events.

```mermaid
classDiagram
    class WtBtEngine {
        +__wrapper__ : WtBtWrapper
        +__context__ : dict
        +__config__ : dict
        +productMgr : ProductMgr
        +contractMgr : ContractMgr
        +sessionMgr : SessionMgr
        +init(folder, cfgfile)
        +configBacktest(stime, etime)
        +set_extended_data_loader(loader)
        +run_backtest()
    }
    
    class WtEngine {
        +__wrapper__ : WtWrapper
        +__context__ : dict
        +__config__ : dict
        +productMgr : ProductMgr
        +contractMgr : ContractMgr
        +sessionMgr : SessionMgr
        +init(folder, cfgfile)
        +run()
    }
```

Sources:
- [wtpy/WtBtEngine.py:22-55](wtpy/WtBtEngine.py:22-55)
- [wtpy/WtBtEngine.py:150-176](wtpy/WtBtEngine.py:150-176)
- [wtpy/WtBtEngine.py:264-277](wtpy/WtBtEngine.py:264-277)

### Wrapper Layer

The Wrapper Layer serves as the bridge between Python and C++, handling the low-level interaction with the compiled libraries.

```mermaid
classDiagram
    class WtBtWrapper {
        +api : CDLL
        +ver : string
        +_engine : WtBtEngine
        +initialize_cta(logCfg, isFile, outDir)
        +initialize_hft(logCfg, isFile, outDir)
        +initialize_sel(logCfg, isFile, outDir)
        +register_extended_data_loader(bAutoTrans)
        +config_backtest(cfgfile, isFile)
        +run_backtest(bNeedDump, bAsync)
        +on_engine_event(evtid, evtDate, evtTime)
        +on_stra_init(id)
        +on_tick(id, stdCode, newTick)
        +on_bar(id, stdCode, period, newBar)
    }
    
    class WtWrapper {
        +api : CDLL
        +ver : string
        +_engine : WtEngine
        +initialize_cta(logCfg, isFile, genDir)
        +initialize_hft(logCfg, isFile, genDir)
        +initialize_sel(logCfg, isFile, genDir)
        +register_extended_data_loader()
        +register_extended_module_callbacks()
        +config(cfgfile, isFile)
        +run(bAsync)
        +on_engine_event(evtid, evtDate, evtTime)
        +on_stra_init(id)
        +on_tick(id, stdCode, newTick)
        +on_bar(id, stdCode, period, newBar)
    }
```

Sources:
- [wtpy/wrapper/WtBtWrapper.py:15-47](wtpy/wrapper/WtBtWrapper.py:15-47)
- [wtpy/wrapper/WtBtWrapper.py:107-118](wtpy/wrapper/WtBtWrapper.py:107-118)
- [wtpy/wrapper/WtBtWrapper.py:390-411](wtpy/wrapper/WtBtWrapper.py:390-411)
- [wtpy/wrapper/WtWrapper.py:17-47](wtpy/wrapper/WtWrapper.py:17-47)
- [wtpy/wrapper/WtWrapper.py:107-117](wtpy/wrapper/WtWrapper.py:107-117)
- [wtpy/wrapper/WtWrapper.py:436-456](wtpy/wrapper/WtWrapper.py:436-456)

### Strategy Context Layer

The Context Layer provides strategies with access to data and trading functionality in a consistent way across different strategy types.

```mermaid
classDiagram
    class CtaContext {
        +__stra_info__ : BaseCtaStrategy
        +__wrapper__ : WtBtWrapper/WtWrapper
        +__id__ : int
        +__bar_cache__ : dict
        +__tick_cache__ : dict
        +on_init()
        +on_bar(stdCode, period, newBar)
        +on_tick(stdCode, newTick)
        +on_calculate()
        +stra_get_bars(stdCode, period, count)
        +stra_get_ticks(stdCode, count)
        +stra_enter_long(stdCode, qty, usertag)
        +stra_exit_long(stdCode, qty, usertag)
        +stra_enter_short(stdCode, qty, usertag)
        +stra_exit_short(stdCode, qty, usertag)
        +stra_set_position(stdCode, qty, usertag)
    }
    
    class HftContext {
        +Similar structure to CtaContext with HFT-specific methods
    }
    
    class SelContext {
        +Similar structure to CtaContext with SEL-specific methods
    }
```

Sources:
- [wtpy/CtaContext.py:8-37](wtpy/CtaContext.py:8-37)
- [wtpy/CtaContext.py:84-105](wtpy/CtaContext.py:84-105)
- [wtpy/CtaContext.py:130-162](wtpy/CtaContext.py:130-162)
- [wtpy/CtaContext.py:262-278](wtpy/CtaContext.py:262-278)
- [wtpy/CtaContext.py:343-353](wtpy/CtaContext.py:343-353)

## Data Flow Between Components

The following diagram illustrates how data and commands flow through the core components:

```mermaid
flowchart TD
    subgraph "User Code"
        Strategy["User Strategies"]
    end
    
    subgraph "Python Framework Layer"
        Context["Context Objects<br/>(CtaContext/HftContext/SelContext)"]
        Engine["Engine Objects<br/>(WtEngine/WtBtEngine)"]
        Wrapper["Wrapper Objects<br/>(WtWrapper/WtBtWrapper)"]
    end
    
    subgraph "C++ Layer"
        CPPLibs["Native Libraries<br/>(WtPorter.dll/WtBtPorter.dll)"]
        CPPCore["Core C++ Components"]
    end
    
    subgraph "External Systems"
        MarketData["Market Data Feeds"]
        TradingPlatforms["Trading Platforms<br/>(CTP/XTP/FEMAS)"]
    end
    
    %% Data Flow
    Strategy -- "1. Strategy calls<br/>context methods" --> Context
    Context -- "2. Context calls<br/>engine methods" --> Engine
    Engine -- "3. Engine calls<br/>wrapper methods" --> Wrapper
    Wrapper -- "4. Wrapper calls<br/>C++ functions" --> CPPLibs
    CPPLibs -- "5. Library calls<br/>core functions" --> CPPCore
    
    %% External Connections
    CPPCore -- "Data in/out" --> MarketData
    CPPCore -- "Orders/Executions" --> TradingPlatforms
    
    %% Callback Flow
    CPPCore -. "Callbacks" .-> CPPLibs
    CPPLibs -. "Events" .-> Wrapper
    Wrapper -. "Event handlers" .-> Engine
    Engine -. "Strategy callbacks" .-> Context
    Context -. "on_bar/on_tick etc." .-> Strategy
```

Sources:
- [wtpy/wrapper/WtBtWrapper.py:107-118](wtpy/wrapper/WtBtWrapper.py:107-118)
- [wtpy/wrapper/WtBtWrapper.py:130-165](wtpy/wrapper/WtBtWrapper.py:130-165)
- [wtpy/CtaContext.py:130-162](wtpy/CtaContext.py:130-162)
- [wtpy/WtBtEngine.py:22-55](wtpy/WtBtEngine.py:22-55)

## Initialization Process

The following diagram shows the initialization process of the framework components:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Engine as "WtBtEngine/WtEngine"
    participant Wrapper as "WtBtWrapper/WtWrapper"
    participant CPP as "C++ Libraries"
    
    User->>Engine: create engine instance
    Engine->>Wrapper: initialize wrapper
    Wrapper->>CPP: load dynamic library
    CPP-->>Wrapper: return library handle
    
    User->>Engine: init(folder, cfgfile)
    Engine->>Engine: parse config
    Engine->>Engine: load product/contract/session info
    
    User->>Engine: add_strategy(strategy)
    Engine->>Engine: register strategy
    
    User->>Engine: configBacktest/run
    Engine->>Wrapper: commitBTConfig/config
    Wrapper->>CPP: config_backtest/config_porter
    
    User->>Engine: run_backtest/run
    Engine->>Wrapper: run_backtest/run
    Wrapper->>CPP: run_backtest/run_porter
    
    CPP-->>Wrapper: on_engine_event(EVENT_ENGINE_INIT)
    Wrapper-->>Engine: on_init()
    Engine-->>User: strategy.on_init()
```

Sources:
- [wtpy/WtBtEngine.py:22-55](wtpy/WtBtEngine.py:22-55)
- [wtpy/WtBtEngine.py:150-176](wtpy/WtBtEngine.py:150-176)
- [wtpy/wrapper/WtBtWrapper.py:390-411](wtpy/wrapper/WtBtWrapper.py:390-411)
- [wtpy/wrapper/WtBtWrapper.py:107-118](wtpy/wrapper/WtBtWrapper.py:107-118)

## Core Component Interface Reference

### Engine Interface

The following table summarizes the key methods provided by the engine components:

| Method | Purpose | Available in WtEngine | Available in WtBtEngine |
|--------|---------|:---------------------:|:-----------------------:|
| `init(folder, cfgfile)` | Initialize with configuration | ✓ | ✓ |
| `add_strategy(strategy)` | Register a trading strategy | ✓ | ✓ |
| `get_context(id)` | Get strategy context by ID | ✓ | ✓ |
| `run()` | Start live trading | ✓ | ✗ |
| `configBacktest(stime, etime)` | Configure backtest time range | ✗ | ✓ |
| `set_extended_data_loader(loader)` | Register custom data loader | ✓ | ✓ |
| `run_backtest()` | Execute backtest | ✗ | ✓ |
| `on_init()` | Engine initialization event | ✓ | ✓ |
| `on_schedule(date, time)` | Scheduled event handler | ✓ | ✓ |
| `on_session_begin(curTDate)` | Trading session begin | ✓ | ✓ |
| `on_session_end(curTDate)` | Trading session end | ✓ | ✓ |

Sources:
- [wtpy/WtBtEngine.py:150-176](wtpy/WtBtEngine.py:150-176)
- [wtpy/WtBtEngine.py:183-190](wtpy/WtBtEngine.py:183-190)
- [wtpy/WtBtEngine.py:264-277](wtpy/WtBtEngine.py:264-277)

### Wrapper Interface

The wrapper layer provides the following key functionalities:

| Method | Purpose | Available in WtWrapper | Available in WtBtWrapper |
|--------|---------|:---------------------:|:-----------------------:|
| `initialize_cta(logCfg, isFile, outDir)` | Initialize CTA environment | ✓ | ✓ |
| `initialize_hft(logCfg, isFile, outDir)` | Initialize HFT environment | ✓ | ✓ |
| `initialize_sel(logCfg, isFile, outDir)` | Initialize SEL environment | ✓ | ✓ |
| `register_extended_data_loader()` | Register data loader | ✓ | ✓ |
| `config(cfgfile, isFile)` | Configure live trading | ✓ | ✗ |
| `config_backtest(cfgfile, isFile)` | Configure backtesting | ✗ | ✓ |
| `run(bAsync)` | Run live trading engine | ✓ | ✗ |
| `run_backtest(bNeedDump, bAsync)` | Run backtest engine | ✗ | ✓ |
| Event callback methods | Handle events from C++ | ✓ | ✓ |

Sources:
- [wtpy/wrapper/WtBtWrapper.py:390-411](wtpy/wrapper/WtBtWrapper.py:390-411)
- [wtpy/wrapper/WtBtWrapper.py:413-437](wtpy/wrapper/WtBtWrapper.py:413-437)
- [wtpy/wrapper/WtBtWrapper.py:467-476](wtpy/wrapper/WtBtWrapper.py:467-476)
- [wtpy/wrapper/WtWrapper.py:436-456](wtpy/wrapper/WtWrapper.py:436-456)
- [wtpy/wrapper/WtWrapper.py:458-485](wtpy/wrapper/WtWrapper.py:458-485)
- [wtpy/wrapper/WtWrapper.py:424-433](wtpy/wrapper/WtWrapper.py:424-433)

### Context Interface

The context layer provides the strategy with methods to interact with the trading system:

| Method | Purpose | Available in CtaContext | Available in HftContext | Available in SelContext |
|--------|---------|:----------------------:|:----------------------:|:---------------------:|
| `stra_get_bars(stdCode, period, count)` | Get historical bars | ✓ | ✓ | ✓ |
| `stra_get_ticks(stdCode, count)` | Get historical ticks | ✓ | ✓ | ✓ |
| `stra_get_position(stdCode)` | Get current position | ✓ | ✓ | ✓ |
| `stra_enter_long(stdCode, qty, usertag)` | Open long position | ✓ | ✗ | ✗ |
| `stra_exit_long(stdCode, qty, usertag)` | Close long position | ✓ | ✗ | ✗ |
| `stra_enter_short(stdCode, qty, usertag)` | Open short position | ✓ | ✗ | ✗ |
| `stra_exit_short(stdCode, qty, usertag)` | Close short position | ✓ | ✗ | ✗ |
| `stra_set_position(stdCode, qty, usertag)` | Set target position | ✓ | ✗ | ✓ |
| `hft_buy(stdCode, price, qty, userTag)` | Place buy order | ✗ | ✓ | ✗ |
| `hft_sell(stdCode, price, qty, userTag)` | Place sell order | ✗ | ✓ | ✗ |

Sources:
- [wtpy/CtaContext.py:262-278](wtpy/CtaContext.py:262-278)
- [wtpy/CtaContext.py:328-353](wtpy/CtaContext.py:328-353)
- [wtpy/CtaContext.py:470-501](wtpy/CtaContext.py:470-501)

## Strategy Types

The wtpy framework supports three main types of strategies:

1. **CTA (Commodity Trading Advisor)** - For trend-following and mean-reversion strategies, typically for futures trading with medium to long-term horizons.
2. **HFT (High-Frequency Trading)** - For high-frequency trading strategies requiring low latency and handling order-book data.
3. **SEL (Selection)** - For portfolio selection strategies, typically for stock portfolio management.

Each strategy type has a corresponding base class and context object:

```mermaid
classDiagram
    class BaseCtaStrategy {
        +name() : string
        +on_init(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_calculate(context)
    }
    
    class BaseHftStrategy {
        +name() : string
        +on_init(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_order(context, localid, stdCode, isBuy, totalQty, leftQty, price, isCanceled, userTag)
        +on_trade(context, localid, stdCode, isBuy, qty, price, userTag)
        +on_channel_ready(context)
        +on_channel_lost(context)
    }
    
    class BaseSelStrategy {
        +name() : string
        +on_init(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_calculate(context)
    }
    
    BaseCtaStrategy -- CtaContext : uses
    BaseHftStrategy -- HftContext : uses
    BaseSelStrategy -- SelContext : uses
```

Sources:
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py:1-5](wtpy/WtBtEngine.py:1-5)

## Integration Points

The wtpy core components provide several integration points for extensibility:

1. **Extended Data Loaders** - Custom data loaders can be registered to provide historical data from alternative sources.
2. **Custom Rules** - Custom continuous contract rolling rules can be defined.
3. **External C++ Strategies** - Strategies implemented in C++ can be integrated into the framework.
4. **Optimization Tools** - Parameter optimization tools can interact with the backtesting engine.

These integration points enable the framework to be customized and extended for specific trading requirements.

Sources:
- [wtpy/WtBtEngine.py:264-277](wtpy/WtBtEngine.py:264-277)
- [wtpy/WtBtEngine.py:212-222](wtpy/WtBtEngine.py:212-222)
- [wtpy/WtBtEngine.py:223-241](wtpy/WtBtEngine.py:223-241)

---

# Page: Engine Layer

# Engine Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)

</details>



The Engine Layer serves as the central control component within the wtpy framework, responsible for orchestrating the entire trading process, whether in live trading or backtesting scenarios. It manages strategy execution, market data flow, event dispatching, and interactions with the C++ core libraries.

For information about how strategies interact with the Engine Layer, see [Strategy Development](#4). For details on wrapper implementations that the Engine Layer uses, see [Wrapper Layer](#3.2).

## Overview of the Engine Layer

The Engine Layer consists of two primary engine classes:

1. **WtEngine**: Handles real-time market data processing and live trading operations
2. **WtBtEngine**: Manages historical data simulation and strategy backtesting

Both engines serve similar roles in their respective domains, but with implementations tailored to their specific requirements.

```mermaid
flowchart TB
    subgraph "Engine Layer"
        WtEng["WtEngine"]
        WtBtEng["WtBtEngine"]
    end

    subgraph "Strategy Contexts"
        CtaCtx["CtaContext"]
        HftCtx["HftContext"]
        SelCtx["SelContext"]
    end

    subgraph "Wrapper Layer"
        WtWrap["WtWrapper"]
        WtBtWrap["WtBtWrapper"]
    end

    subgraph "Strategy Layer"
        CtaStrat["BaseCtaStrategy"]
        HftStrat["BaseHftStrategy"]
        SelStrat["BaseSelStrategy"]
    end

    WtEng --> WtWrap
    WtBtEng --> WtBtWrap
    
    WtEng --> CtaCtx
    WtEng --> HftCtx
    WtEng --> SelCtx
    
    WtBtEng --> CtaCtx
    WtBtEng --> HftCtx
    WtBtEng --> SelCtx
    
    CtaCtx --> CtaStrat
    HftCtx --> HftStrat
    SelCtx --> SelStrat
    
    class WtEng,WtBtEng primaryNode
```

Sources: [wtpy/WtEngine.py:22-22](), [wtpy/WtBtEngine.py:23-23](), [wtpy/wrapper/WtWrapper.py:18-18](), [wtpy/wrapper/WtBtWrapper.py:16-16]()

## Engine Architecture and Initialization

Both engines follow a singleton pattern and are initialized with specific parameters to set up the environment. The engines maintain their respective wrapper instances to communicate with the C++ core libraries and manage strategy contexts.

```mermaid
classDiagram
    class WtEngine {
        -WtWrapper __wrapper__
        -dict __cta_ctxs__
        -dict __hft_ctxs__
        -dict __sel_ctxs__
        -dict __config__
        +init(folder, cfgfile)
        +commitConfig()
        +add_cta_strategy()
        +add_hft_strategy()
        +add_sel_strategy()
        +run()
    }
    
    class WtBtEngine {
        -WtBtWrapper __wrapper__
        -object __context__
        -dict __config__
        +init(folder, cfgfile)
        +commitBTConfig()
        +set_cta_strategy()
        +set_hft_strategy()
        +set_sel_strategy()
        +run_backtest()
    }
    
    class WtWrapper {
        +run()
        +config()
        +initialize_cta()
        +initialize_hft()
        +initialize_sel()
    }
    
    class WtBtWrapper {
        +run_backtest()
        +config_backtest()
        +initialize_cta()
        +initialize_hft()
        +initialize_sel()
    }
    
    WtEngine --> WtWrapper
    WtBtEngine --> WtBtWrapper
```

Sources: [wtpy/WtEngine.py:27-63](), [wtpy/WtBtEngine.py:25-55]()

### Engine Initialization Process

Both engines follow a similar initialization workflow:

1. Create a wrapper instance
2. Initialize the appropriate environment (CTA, HFT, or SEL)
3. Load configuration from YAML or JSON files
4. Load reference data (products, contracts, sessions)
5. Prepare for strategy execution

The primary difference is that `WtEngine` prepares for real-time execution, while `WtBtEngine` prepares for simulated backtesting.

Sources: [wtpy/WtEngine.py:142-204](), [wtpy/WtBtEngine.py:101-175]()

## Strategy Management

A key responsibility of the Engine Layer is to manage trading strategies and their execution contexts. While both engine types handle strategies, they differ in their approach:

### WtBtEngine Strategy Management

`WtBtEngine` is designed for backtesting and typically manages a single strategy instance at a time:

```python
# Example simplified from code
def set_cta_strategy(self, strategy:BaseCtaStrategy, slippage:int = 0):
    ctxid = self.__wrapper__.init_cta_mocker(strategy.name(), slippage)
    self.__context__ = CtaContext(ctxid, strategy, self.__wrapper__, self)
```

The backtesting engine creates a mocker (simulator) for the strategy and sets up a single context object.

Sources: [wtpy/WtBtEngine.py:371-382]()

### WtEngine Strategy Management

`WtEngine` can manage multiple strategies simultaneously, storing them in dictionaries by type:

```python
# Example simplified from code
def add_cta_strategy(self, strategy:BaseCtaStrategy, slippage:int = 0):
    id = self.__wrapper__.create_cta_context(strategy.name(), slippage)
    self.__cta_ctxs__[id] = CtaContext(id, strategy, self.__wrapper__, self)
```

The live trading engine maintains collections of strategy contexts by type (CTA, HFT, SEL).

Sources: [wtpy/WtEngine.py:388-394]()

## Event Handling System

The Engine Layer implements an extensive event handling system to coordinate the operation of various components. Both engines handle events like:

```mermaid
sequenceDiagram
    participant Core as "C++ Core"
    participant Wrapper as "Wrapper Layer"
    participant Engine as "Engine Layer"
    participant Context as "Strategy Context"
    participant Strategy as "User Strategy"
    
    Core->>Wrapper: Event notification
    Wrapper->>Engine: on_engine_event(evt)
    
    alt EVENT_ENGINE_INIT
        Engine->>Engine: on_init()
    else EVENT_SESSION_BEGIN
        Engine->>Engine: on_session_begin(date)
        Engine->>Context: on_session_begin(date)
        Context->>Strategy: on_session_begin(context, date)
    else EVENT_SESSION_END
        Engine->>Engine: on_session_end(date)
        Engine->>Context: on_session_end(date)
        Context->>Strategy: on_session_end(context, date)
    else EVENT_ENGINE_SCHDL
        Engine->>Engine: on_schedule(date, time)
    else EVENT_BACKTEST_END
        Engine->>Engine: on_backtest_end()
        Engine->>Context: on_backtest_end()
        Context->>Strategy: on_backtest_end(context)
    end
```

Sources: [wtpy/wrapper/WtWrapper.py:107-117](), [wtpy/wrapper/WtBtWrapper.py:107-118]()

## Data Access and Management

Both engines provide methods for accessing market data and reference information:

1. **Market Data**:
   - Historical bars (K-lines)
   - Real-time or historical ticks
   - Order book data (for HFT)

2. **Reference Data**:
   - Contract information
   - Product details
   - Trading session schedules

Example methods include:
- `getSessionByCode` - Get trading session information
- `getProductInfo` - Get product information
- `getContractInfo` - Get contract specifications
- `getAllCodes` - Get all available contract codes

Sources: [wtpy/WtEngine.py:329-386](), [wtpy/WtBtEngine.py:302-360]()

## Engine Execution Flow

The execution flow differs between the two engine types:

### Live Trading Execution

```mermaid
flowchart TD
    Init["Initialize Engine\nwith Configuration"]
    Config["Commit Configuration\nto C++ Core"]
    AddStrat["Add Strategies"]
    Run["Run Engine"]
    EventLoop["Event Loop Processing"]
    Stop["Stop Engine"]
    
    Init --> Config
    Config --> AddStrat
    AddStrat --> Run
    Run --> EventLoop
    EventLoop --> |"External Stop\nSignal"| Stop
    
    class Run,EventLoop primaryNode
```

Sources: [wtpy/WtEngine.py:394-395]()

### Backtesting Execution

```mermaid
flowchart TD
    Init["Initialize Engine\nwith Configuration"]
    Config["Commit BT Configuration\nto C++ Core"]
    SetStrat["Set Strategy"]
    RunBT["Run Backtest"]
    BtEnding["Backtest Completion\nEvent"]
    Stop["Release Backtest"]
    
    Init --> Config
    Config --> SetStrat
    SetStrat --> RunBT
    RunBT --> BtEnding
    BtEnding --> Stop
    
    class RunBT,BtEnding primaryNode
```

Sources: [wtpy/WtBtEngine.py:411-421](), [wtpy/WtBtEngine.py:461-466]()

## Engine Configuration Management

Both engines implement a configuration management system. Configuration can be loaded from JSON or YAML files and customized programmatically before being committed to the C++ core.

Important configuration elements include:
- Base files (contracts, products, sessions)
- Environment settings
- Strategy parameters
- Data storage settings

```python
# Example configuration flow:
engine.init("path/to/data", "config.yaml")  # Load base configuration
engine.configEngine("MyEngine", "product")  # Set engine properties
engine.addTrader("ctp_trader", {})          # Add components
engine.commitConfig()                       # Commit to C++ core
```

Sources: [wtpy/WtEngine.py:258-279](), [wtpy/WtBtEngine.py:279-300]()

## Differences Between WtEngine and WtBtEngine

While both engines serve similar roles, they have key differences:

| Feature | WtEngine | WtBtEngine |
|---------|----------|------------|
| Purpose | Live trading | Backtesting |
| Strategy Management | Multiple strategies | Single strategy focus |
| Data Handling | Real-time market data | Historical data simulation |
| Execution Control | Run/stop methods | Simulation control methods |
| Time Control | Real-time clock | Simulated time |
| Position Management | Real positions | Simulated positions |
| Strategy Types | CTA, HFT, SEL strategies | CTA, HFT, SEL strategies |

Sources: [wtpy/WtEngine.py:394-445](), [wtpy/WtBtEngine.py:371-406]()

## Integration with External Systems

The Engine Layer supports integration with external systems:

1. **External Data Loaders**
   - Custom historical data sources
   - Market data feeds

2. **External Parsers**
   - Custom market data parsers
   - Alternative data sources

3. **External Executors**
   - Custom order execution modules
   - Trade routing systems

Sources: [wtpy/WtEngine.py:84-89](), [wtpy/WtEngine.py:91-111](), [wtpy/WtBtEngine.py:264-277]()

## Error Handling and Logging

Both engines provide error handling and logging capabilities:
- Log messages at various levels (debug, info, warn, error)
- Error propagation from C++ core to Python layer
- Strategy-specific logging

```python
# Example logging through context
context.log_text("Strategy started", level=1)  # Info level
```

Sources: [wtpy/CtaContext.py:170-176](), [wtpy/HftContext.py:132-138](), [wtpy/SelContext.py:146-152]()

## Conclusion

The Engine Layer forms the backbone of the wtpy framework, providing a robust infrastructure for both backtesting and live trading. It abstracts the complexities of the underlying C++ implementation, presenting a clean Python interface for strategy development and execution. By separating the concerns of live trading and backtesting into different engine implementations, the framework achieves both code reuse and specialized functionality for each use case.

The careful design of the Engine Layer allows users to develop strategies that can seamlessly transition from backtesting to live trading with minimal changes, while still providing access to the high-performance capabilities of the native C++ core.

---

# Page: Wrapper Layer

# Wrapper Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)
- [wtpy/wrapper/linux/libWtBtPorter.so](wtpy/wrapper/linux/libWtBtPorter.so)
- [wtpy/wrapper/linux/libWtDtPorter.so](wtpy/wrapper/linux/libWtDtPorter.so)
- [wtpy/wrapper/linux/libWtExecMon.so](wtpy/wrapper/linux/libWtExecMon.so)
- [wtpy/wrapper/linux/libWtPorter.so](wtpy/wrapper/linux/libWtPorter.so)
- [wtpy/wrapper/x64/WtBtPorter.dll](wtpy/wrapper/x64/WtBtPorter.dll)
- [wtpy/wrapper/x64/WtDtPorter.dll](wtpy/wrapper/x64/WtDtPorter.dll)
- [wtpy/wrapper/x64/WtExecMon.dll](wtpy/wrapper/x64/WtExecMon.dll)
- [wtpy/wrapper/x64/WtPorter.dll](wtpy/wrapper/x64/WtPorter.dll)
- [wtpy/wrapper/x86/WtBtPorter.dll](wtpy/wrapper/x86/WtBtPorter.dll)
- [wtpy/wrapper/x86/WtDtPorter.dll](wtpy/wrapper/x86/WtDtPorter.dll)
- [wtpy/wrapper/x86/WtExecMon.dll](wtpy/wrapper/x86/WtExecMon.dll)
- [wtpy/wrapper/x86/WtPorter.dll](wtpy/wrapper/x86/WtPorter.dll)

</details>



## Purpose and Scope

The Wrapper Layer serves as the critical bridge between Python and the C++ libraries in the WonderTrader Python Framework (wtpy). This layer enables Python strategies to harness the high-performance capabilities of the native C++ code while providing a clean, Pythonic interface for developers.

The primary responsibilities of this layer include:
- Loading the appropriate native libraries (DLLs/SOs)
- Registering callback functions between Python and C++
- Handling data conversions between Python and C++ types
- Providing a unified interface for trading operations

For information about the Engine Layer which uses these wrappers, see [Engine Layer](#3.1). For information about Strategy implementation which interacts with the Engine through these wrappers, see [Strategy Development](#4).

## Architecture Overview

The Wrapper Layer consists of two primary classes: `WtWrapper` for live trading and `WtBtWrapper` for backtesting. Both classes are implemented as singletons to ensure only one instance exists per trading session.

### Wrapper Class Hierarchy

```mermaid
classDiagram
    class WtWrapper {
        +api: CDLL
        +ver: string
        +_engine: reference
        +initialize_cta()
        +initialize_hft()
        +initialize_sel()
        +on_engine_event()
        +on_stra_init()
        +on_stra_tick()
        +on_stra_bar()
        +register_callbacks()
        +cta_enter_long()
        +cta_exit_long()
        +cta_get_bars()
    }
    
    class WtBtWrapper {
        +api: CDLL
        +ver: string
        +_engine: reference
        +initialize_cta()
        +initialize_hft()
        +initialize_sel()
        +on_engine_event()
        +on_stra_init()
        +on_stra_tick()
        +on_stra_bar()
        +register_callbacks()
        +cta_enter_long()
        +cta_exit_long()
        +cta_get_bars()
        +run_backtest()
    }
```

Sources: [wtpy/wrapper/WtWrapper.py:17-27](), [wtpy/wrapper/WtBtWrapper.py:15-23]()

### Integration with System Components

```mermaid
graph TB
    subgraph "Python Layer"
        PS["StrategyClasses (BaseCtaStrategy, etc.)"]
        PE["EngineClasses (WtEngine/WtBtEngine)"]
        PW["WrapperClasses (WtWrapper/WtBtWrapper)"]
        PC["ContextClasses (CtaContext, etc.)"]
    end
    
    subgraph "C++ Layer"
        CPP["Native DLLs/SOs (WtPorter/WtBtPorter)"]
        CS["C++ Strategy Engine"]
        CD["C++ Data Engine"]
        CT["C++ Trading Engine"]
    end
    
    PS --> PC
    PC --> PE
    PE --> PW
    PW --> CPP
    CPP --> CS
    CPP --> CD
    CPP --> CT
```

Sources: [wtpy/wrapper/WtWrapper.py:28-35](), [wtpy/wrapper/WtBtWrapper.py:28-34](), [wtpy/WtEngine.py:22-37](), [wtpy/WtBtEngine.py:22-37]()

## Wrapper Components

### WtWrapper

The `WtWrapper` class interfaces with the native C++ libraries for live trading environments. It is a singleton class that loads the `WtPorter.dll/libWtPorter.so` library and provides methods for initializing the trading engine, registering callbacks, and executing trading operations.

Key responsibilities:
- Loading the appropriate native library for the platform
- Setting up function signatures (return types and argument types)
- Registering callbacks for various trading events
- Translating Python trading commands to native C++ calls
- Converting data between Python and C++ formats

```python
@singleton
class WtWrapper:
    '''
    Wt平台C接口底层对接模块
    '''
    # api可以作为公共变量
    api = None
    ver = "Unknown"
    
    # 构造函数, 传入动态库名
    def __init__(self, engine):
        self._engine = engine
        paths = os.path.split(__file__)
        dllname = ph.getModule("WtPorter")
        a = (paths[:-1] + (dllname,))
        _path = os.path.join(*a)
        self.api = cdll.LoadLibrary(_path)
```

Sources: [wtpy/wrapper/WtWrapper.py:17-35]()

### WtBtWrapper

The `WtBtWrapper` class is similar to `WtWrapper` but specializes in backtesting operations. It loads the `WtBtPorter.dll/libWtBtPorter.so` library and provides additional methods specific to backtesting, such as setting time ranges, configuring the backtesting environment, and running backtests.

```python
@singleton
class WtBtWrapper:
    '''
    Wt平台C接口底层对接模块
    '''

    # api可以作为公共变量
    api = None
    ver = "Unknown"

    _engine = None
    
    # 构造函数, 传入动态库名
    def __init__(self, engine):
        self._engine = engine
        paths = os.path.split(__file__)
        dllname = ph.getModule("WtBtPorter")
        a = (paths[:-1] + (dllname,))
        _path = os.path.join(*a)
        self.api = cdll.LoadLibrary(_path)
```

Sources: [wtpy/wrapper/WtBtWrapper.py:15-34]()

## Initialization Process

The initialization process is a critical part of the wrapper layer. Both wrapper classes follow a similar pattern:

1. Load the native library
2. Set up function signatures
3. Register callbacks for engine and strategy events
4. Initialize the engine with configuration parameters

The following diagram illustrates the initialization sequence:

```mermaid
sequenceDiagram
    participant Engine as WtEngine/WtBtEngine
    participant Wrapper as WtWrapper/WtBtWrapper
    participant Native as Native DLLs/SOs
    
    Engine->>Wrapper: Create wrapper
    Wrapper->>Native: Load library
    Wrapper->>Native: Set up function signatures
    
    Engine->>Wrapper: initialize_cta()/initialize_hft()/initialize_sel()
    Wrapper->>Wrapper: Create callback functions
    Wrapper->>Native: register_cta_callbacks()/register_hft_callbacks()/register_sel_callbacks()
    Wrapper->>Native: init_porter()/init_backtest()
    Native-->>Wrapper: Return success/failure
    Wrapper-->>Engine: Return success/failure
```

Sources: [wtpy/wrapper/WtWrapper.py:436-456](), [wtpy/wrapper/WtBtWrapper.py:390-411]()

### Strategy Type-Specific Initialization

The wrapper layer supports three types of strategies:
- CTA (Commodity Trading Advisor): For trend-following and other pattern-based strategies
- HFT (High-Frequency Trading): For ultra-low latency execution
- SEL (Stock Selection): For portfolio selection strategies

Each strategy type has its own initialization method with specialized callbacks:

```python
def initialize_cta(self, logCfg:str = "logcfg.yaml", isFile:bool = True, genDir:str = 'generated'):
    '''
    C接口初始化
    '''
    self.cb_stra_init = CB_STRATEGY_INIT(self.on_stra_init)
    self.cb_stra_tick = CB_STRATEGY_TICK(self.on_stra_tick)
    self.cb_stra_calc = CB_STRATEGY_CALC(self.on_stra_calc)
    self.cb_stra_bar = CB_STRATEGY_BAR(self.on_stra_bar)
    self.cb_session_event = CB_SESSION_EVENT(self.on_session_event)
    self.cb_stra_cond_trigger = CB_STRATEGY_COND_TRIGGER(self.on_stra_cond_triggerd)

    self.cb_engine_event = CB_ENGINE_EVENT(self.on_engine_event)
    try:
        self.api.register_evt_callback(self.cb_engine_event)
        self.api.register_cta_callbacks(self.cb_stra_init, self.cb_stra_tick, self.cb_stra_calc, 
            self.cb_stra_bar, self.cb_session_event, self.cb_stra_cond_trigger)
        self.api.init_porter(bytes(logCfg, encoding = "utf8"), isFile, bytes(genDir, encoding = "utf8"))
        self.register_extended_module_callbacks()
    except OSError as oe:
        print(oe)

    self.write_log(102, "WonderTrader CTA production framework initialzied, version: %s" % (self.ver))
```

Sources: [wtpy/wrapper/WtWrapper.py:436-456](), [wtpy/wrapper/WtBtWrapper.py:390-411]()

## Callback Mechanism

The wrapper layer relies heavily on callbacks to handle events from the C++ core. These callbacks are registered during initialization and are called when specific events occur in the C++ code.

### Callback Registration Flow

```mermaid
graph TD
    subgraph "Python Wrapper"
        CB1["Create callback functions<br/>CB_STRATEGY_INIT, CB_STRATEGY_TICK, etc."]
        CB2["Wrap Python methods<br/>on_stra_init, on_stra_tick, etc."]
    end
    
    subgraph "Native Library"
        REG["Register callbacks with C++ core<br/>register_cta_callbacks, etc."]
        STORE["Store function pointers for later use"]
    end
    
    CB1 --> CB2
    CB2 --> REG
    REG --> STORE
```

Sources: [wtpy/wrapper/WtWrapper.py:120-157](), [wtpy/wrapper/WtBtWrapper.py:121-166]()

### Callback Types

The wrapper layer defines several types of callbacks:

| Callback Type | Description | Related Python Method |
|---------------|-------------|----------------------|
| `CB_ENGINE_EVENT` | Engine events (init, schedule, session) | `on_engine_event` |
| `CB_STRATEGY_INIT` | Strategy initialization | `on_stra_init` |
| `CB_STRATEGY_TICK` | Tick data reception | `on_stra_tick` |
| `CB_STRATEGY_CALC` | Strategy calculation | `on_stra_calc` |
| `CB_STRATEGY_BAR` | Bar data reception | `on_stra_bar` |
| `CB_SESSION_EVENT` | Trading session events | `on_session_event` |
| `CB_STRATEGY_COND_TRIGGER` | Condition triggers | `on_stra_cond_triggerd` |
| `CB_HFTSTRA_ORD` | HFT order events | `on_hftstra_order` |
| `CB_HFTSTRA_TRD` | HFT trade events | `on_hftstra_trade` |
| `CB_HFTSTRA_ENTRUST` | HFT entrust events | `on_hftstra_entrust` |

Sources: [wtpy/WtCoreDefs.py:1-10](), [wtpy/wrapper/WtWrapper.py:2-11](), [wtpy/wrapper/WtBtWrapper.py:2-7]()

### Event Processing Flow

When an event occurs in the C++ code, it calls the registered callback, which then processes the event and passes it to the appropriate context or strategy:

```mermaid
sequenceDiagram
    participant CPP as C++ Core
    participant Wrapper as WtWrapper/WtBtWrapper
    participant Engine as WtEngine/WtBtEngine
    participant Context as Strategy Context
    participant Strategy as User Strategy
    
    CPP->>Wrapper: on_stra_tick(id, code, tick)
    Wrapper->>Engine: get_context(id)
    Engine-->>Wrapper: Return context
    Wrapper->>Context: on_tick(code, tick)
    Context->>Strategy: on_tick(context, code, tick)
```

Sources: [wtpy/wrapper/WtWrapper.py:144-150](), [wtpy/wrapper/WtBtWrapper.py:152-158](), [wtpy/CtaContext.py:130-134]()

## Data Conversion

The wrapper layer handles conversion between C++ and Python data types. This is essential because the C++ core uses native structures, while Python strategies expect Python objects.

### C++ to Python Conversion

When data comes from the C++ core, it needs to be converted to Python-friendly formats:

```python
def on_tick(self, stdCode:str, newTick:POINTER(WTSTickStruct)):
    '''
    tick回调事件响应
    '''
    self.__stra_info__.on_tick(self, stdCode, newTick.contents.to_dict)
```

Sources: [wtpy/CtaContext.py:130-134]()

### Python to C++ Conversion

When commands go from Python to C++, parameters need to be converted to C-compatible types:

```python
def cta_enter_long(self, id:int, stdCode:str, qty:float, usertag:str, limitprice:float = 0.0, stopprice:float = 0.0):
    '''
    开多
    @id         策略id
    @stdCode    合约代码
    @qty        手数, 大于等于0
    '''
    self.api.cta_enter_long(id, bytes(stdCode, encoding = "utf8"), qty, bytes(usertag, encoding = "utf8"), limitprice, stopprice)
```

Sources: [wtpy/wrapper/WtWrapper.py:510-517](), [wtpy/wrapper/WtBtWrapper.py:478-485]()

## Trading Operations

The wrapper layer provides methods for executing trading operations, such as entering and exiting positions, setting target positions, and retrieving market data.

### Key Trading Methods

| Method | Description |
|--------|-------------|
| `cta_enter_long` | Enter a long position |
| `cta_exit_long` | Exit a long position |
| `cta_enter_short` | Enter a short position |
| `cta_exit_short` | Exit a short position |
| `cta_set_position` | Set a target position |
| `cta_get_position` | Get current position |
| `cta_get_bars` | Get historical bars |
| `cta_get_ticks` | Get historical ticks |

Sources: [wtpy/wrapper/WtWrapper.py:510-594](), [wtpy/wrapper/WtBtWrapper.py:478-533]()

## Extension Mechanism

The wrapper layer provides extension points for customizing data loading, parsing, and execution:

### Extended Data Loaders

```python
def register_extended_data_loader(self, bAutoTrans:bool = True):
    '''
    注册扩展历史数据加载器
    @bAutoTrans 是否自动转储
    '''
    self.cb_load_fnlbars = FUNC_LOAD_HISBARS(self.on_load_fnl_his_bars)
    self.cb_load_rawbars = FUNC_LOAD_HISBARS(self.on_load_raw_his_bars)
    self.cb_load_histicks = FUNC_LOAD_HISTICKS(self.on_load_his_ticks)
    self.cb_load_adjfacts = FUNC_LOAD_ADJFACTS(self.on_load_adj_factors)
    self.api.register_ext_data_loader(self.cb_load_fnlbars, self.cb_load_rawbars, self.cb_load_adjfacts, self.cb_load_histicks, bAutoTrans)
```

Sources: [wtpy/wrapper/WtBtWrapper.py:467-476](), [wtpy/wrapper/WtWrapper.py:424-433]()

### Custom Parsers and Executors

```python
def create_extended_parser(self, id:str) -> bool:
    return self.api.create_ext_parser(bytes(id, encoding = "utf8"))

def create_extended_executer(self, id:str) -> bool:
    return self.api.create_ext_executer(bytes(id, encoding = "utf8"))
```

Sources: [wtpy/wrapper/WtWrapper.py:406-410]()

## Platform Compatibility

The wrapper layer handles platform differences by loading the appropriate dynamic library for the current operating system:

```python
def getModule(name:str) -> str:
    if os.name == "nt":
        if is_win_xp():
            return name + "_xp.dll"
        elif is_win32():
            return name + ".dll"
        else:
            return name + "_x64.dll"
    else:
        return "lib" + name + ".so"
```

This enables the framework to run on Windows (32-bit and 64-bit) and Linux platforms.

Sources: [wtpy/wrapper/PlatformHelper.py:1-10]()

## Summary

The Wrapper Layer is the critical bridge between Python strategies and the C++ core of WonderTrader. It handles library loading, callback registration, event processing, and data conversion. By providing a clean, Pythonic interface to the high-performance C++ code, it enables developers to write efficient trading strategies in Python while leveraging the speed and reliability of the native implementation.

The two main components, `WtWrapper` and `WtBtWrapper`, provide interfaces for live trading and backtesting, respectively, with a consistent API that simplifies strategy development and testing. The extension mechanisms allow for customizing data sources and execution methods, making the framework flexible and adaptable to different trading requirements.

---

# Page: Strategy Contexts

# Strategy Contexts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)

</details>



## Purpose and Overview

Strategy Contexts in wtpy serve as the execution environment for trading strategies, providing the interface between user-defined strategies and the underlying trading infrastructure. These contexts are central to strategy implementation as they expose methods for market data access, order management, position tracking, and event handling.

wtpy provides three specialized context types, each tailored to a specific trading approach:

1. **CtaContext** - For Commodity Trading Advisor (CTA) strategies, focusing on trend following and technical analysis
2. **HftContext** - For High-Frequency Trading (HFT) strategies, optimized for low-latency execution
3. **SelContext** - For Stock Selection (SEL) strategies, designed for portfolio-based approaches

This page details the architecture and functionality of these context classes. For information about strategy implementation, see [Strategy Development](#4).

## Architecture Overview

Strategy Contexts are positioned as an intermediary layer in the wtpy architecture, bridging strategy implementations and the lower-level wrapper and engine components.

### Position in Framework Architecture

```mermaid
flowchart TB
    subgraph "User Space"
        UserStrategy["User Strategy Classes"]
    end

    subgraph "Strategy Context Layer"
        CtaContext["CtaContext"]
        HftContext["HftContext"]
        SelContext["SelContext"]
    end

    subgraph "Wrapper Layer"
        WtWrapper["WtWrapper\n(production)"]
        WtBtWrapper["WtBtWrapper\n(backtest)"]
    end

    subgraph "Engine Layer"
        WtEngine["WtEngine"]
        WtBtEngine["WtBtEngine"]
    end

    subgraph "C++ Core"
        CPPCore["WonderTrader C++ Core"]
    end

    UserStrategy --> |"Uses"| CtaContext & HftContext & SelContext
    CtaContext & HftContext & SelContext --> |"Calls"| WtWrapper & WtBtWrapper
    WtWrapper & WtBtWrapper --> |"Communicates with"| WtEngine & WtBtEngine
    WtEngine & WtBtEngine --> |"Interfaces with"| CPPCore
```

Sources: [wtpy/CtaContext.py:1-17](). [wtpy/WtBtEngine.py:1-25](). [wtpy/WtEngine.py:1-25]().

### Context Creation and Management

Strategy contexts are created by the engine (WtEngine or WtBtEngine) when a strategy is added. The engine assigns a unique ID to each context and maintains a mapping of IDs to contexts.

```mermaid
sequenceDiagram
    participant User
    participant Engine as "WtEngine/WtBtEngine"
    participant Wrapper as "WtWrapper/WtBtWrapper"
    participant Context as "Strategy Context"
    participant Strategy as "User Strategy"
    
    User->>Engine: add_xxx_strategy(strategy)
    Engine->>Wrapper: create_xxx_context(strategy.name())
    Wrapper-->>Engine: context_id
    Engine->>Context: Create Context(id, strategy, wrapper, engine)
    Engine->>Engine: Store context in dictionary
    
    Note over Engine,Context: When events occur (ticks, bars, etc.)
    
    Wrapper->>Engine: on_tick/on_bar callback
    Engine->>Context: Lookup context by ID
    Engine->>Context: Forward event
    Context->>Strategy: Call strategy method
```

Sources: [wtpy/WtEngine.py:389-406](). [wtpy/WtBtEngine.py:372-406](). [wtpy/wrapper/WtWrapper.py:119-156](). [wtpy/wrapper/WtBtWrapper.py:121-165]().

## Common Context Features

All strategy contexts, regardless of type, share a common set of core functionalities:

### Context Structure

All context classes have a similar internal structure:

```mermaid
classDiagram
    class BaseContext {
        +__id__: int
        +__stra_info__: BaseStrategy
        +__wrapper__: WtWrapper/WtBtWrapper
        +__engine__: WtEngine/WtBtEngine
        +on_init()
        +on_tick()
        +on_bar()
        +on_session_begin()
        +on_session_end()
        +on_backtest_end()
    }
    
    class CtaContext {
        +__bar_cache__: dict
        +__tick_cache__: dict
        +__pos_cache__: dict
        +stra_log_text()
        +stra_get_ticks()
        +stra_get_bars()
        +stra_enter_long()
        +stra_exit_long()
        +stra_enter_short()
        +stra_exit_short()
        +stra_set_position()
        +stra_get_position()
    }
    
    class HftContext {
        +__bar_cache__: dict
        +__tick_cache__: dict
        +__ordque_cache__: dict
        +__orddtl_cache__: dict
        +__trans_cache__: dict
        +stra_log_text()
        +stra_get_ticks()
        +stra_get_bars()
        +stra_buy()
        +stra_sell()
        +stra_cancel()
        +stra_get_undone()
    }
    
    class SelContext {
        +__bar_cache__: dict
        +__tick_cache__: dict
        +__pos_cache__: dict
        +stra_log_text()
        +stra_get_ticks()
        +stra_get_bars()
        +stra_set_position()
        +stra_get_position()
    }
    
    BaseContext <|-- CtaContext
    BaseContext <|-- HftContext
    BaseContext <|-- SelContext
```

Note: While there isn't an actual BaseContext class in the code, the diagram illustrates the shared conceptual structure.

Sources: [wtpy/CtaContext.py:8-17](). [wtpy/HftContext.py:6-16](). [wtpy/SelContext.py:5-17]().

### Shared Methods

Each context type provides these common categories of methods:

1. **Event Handlers**
   - `on_init` - Called when the strategy is initialized
   - `on_tick` - Called when a new tick is received
   - `on_bar` - Called when a new bar is closed
   - `on_session_begin` - Called at the start of a trading session
   - `on_session_end` - Called at the end of a trading session
   - `on_backtest_end` - Called when backtesting is complete

2. **Market Data Access**
   - Methods to retrieve historical and real-time market data
   - Data caching mechanisms to optimize performance

3. **Position Management**
   - Methods to query current positions
   - Position tracking and risk management

4. **User Data Storage**
   - Methods to save and load strategy-specific data

5. **Logging**
   - Methods to output strategy logs

Sources: [wtpy/CtaContext.py:75-135](). [wtpy/HftContext.py:34-130](). [wtpy/SelContext.py:74-145]().

## CtaContext: Commodity Trading Advisor Context

The CtaContext is designed for traditional algorithmic trading strategies with a focus on technical analysis and trend following. It provides comprehensive methods for position management with both high-level (target position) and low-level (specific order) controls.

### Key Features of CtaContext

1. **High-Level Position Management**:
   - `stra_set_position` - Set a target position, letting the system handle the execution details
   - Positions can be positive (long) or negative (short)

2. **Direct Order Control**:
   - `stra_enter_long` - Open long positions
   - `stra_exit_long` - Close long positions
   - `stra_enter_short` - Open short positions
   - `stra_exit_short` - Close short positions

3. **Position Information**:
   - `stra_get_position` - Get current position
   - `stra_get_position_profit` - Get floating profit/loss
   - `stra_get_position_avgpx` - Get average position price

4. **Historical Data Access**:
   - `stra_prepare_bars` - Preload historical bars
   - `stra_get_bars` - Get historical K-line data
   - `stra_get_ticks` - Get historical tick data

5. **Real-Time Data Subscription**:
   - `stra_sub_ticks` - Subscribe to real-time ticks
   - `stra_sub_bar_events` - Subscribe to K-line events

Sources: [wtpy/CtaContext.py:309-391](). [wtpy/CtaContext.py:216-292]().

### CtaContext Events

CtaContext passes the following events from the engine to the user strategy:

| Event | Method | Description |
|-------|--------|-------------|
| Initialization | `on_init` | Called during system startup |
| Session Begin | `on_session_begin` | Called at the start of a trading day |
| Session End | `on_session_end` | Called at the end of a trading day |
| Tick | `on_tick` | Called when new tick data arrives |
| Bar | `on_bar` | Called when a K-line closes |
| Calculate | `on_calculate` | Called for primary K-line calculation |
| Calculate Done | `on_calculate_done` | Called after calculation is complete |
| Backtest End | `on_backtest_end` | Called when backtesting completes |
| Condition Triggered | `on_condition_triggered` | Called when a conditional order is triggered |

Sources: [wtpy/CtaContext.py:84-128](). [wtpy/wrapper/WtBtWrapper.py:121-165]().

### Example CtaContext Flow

```mermaid
sequenceDiagram
    participant Strategy as "User Strategy"
    participant CtaContext
    participant Wrapper
    participant Engine
    
    Engine->>CtaContext: on_init()
    CtaContext->>Strategy: on_init(context)
    Strategy->>CtaContext: stra_prepare_bars("SHFE.rb.HOT", "m5", 1000)
    CtaContext->>Wrapper: cta_get_bars(id, "SHFE.rb.HOT", "m5", 1000, isMain)
    
    Note over Engine,Wrapper: During trading/backtesting
    
    Engine->>CtaContext: on_tick(code, tickData)
    CtaContext->>Strategy: on_tick(context, code, tickData)
    
    Engine->>CtaContext: on_bar(code, period, barData)
    CtaContext->>Strategy: on_bar(context, code, period, barData)
    
    Engine->>CtaContext: on_calculate()
    CtaContext->>Strategy: on_calculate(context)
    Strategy->>CtaContext: stra_set_position("SHFE.rb.HOT", 1)
    CtaContext->>Wrapper: cta_set_position(id, "SHFE.rb.HOT", 1)
```

Sources: [wtpy/CtaContext.py:84-166](). [wtpy/wrapper/WtBtWrapper.py:121-215]().

## HftContext: High-Frequency Trading Context

HftContext is specialized for high-frequency trading strategies, focusing on low-latency order execution and direct market interaction. It provides detailed market data access and fine-grained order control.

### Key Features of HftContext

1. **Direct Order Control**:
   - `stra_buy` - Place buy orders with precise control over price and quantity
   - `stra_sell` - Place sell orders with precise control over price and quantity
   - `stra_cancel` - Cancel specific orders
   - `stra_cancel_all` - Cancel all orders for a specific contract

2. **Enhanced Market Data**:
   - `stra_get_order_queue` - Access order queue data
   - `stra_get_order_detail` - Access detailed order information
   - `stra_get_transaction` - Access transaction data

3. **Order Tracking**:
   - `stra_get_undone` - Get unfilled orders
   - Direct callbacks for order status updates

4. **Channel Status Monitoring**:
   - Events for channel connection/disconnection
   - Ready and lost events

Sources: [wtpy/HftContext.py:208-245](). [wtpy/HftContext.py:335-396]().

### HftContext Events

HftContext passes the following events from the engine to the user strategy:

| Event | Method | Description |
|-------|--------|-------------|
| Initialization | `on_init` | Called during system startup |
| Session Begin | `on_session_begin` | Called at the start of a trading day |
| Session End | `on_session_end` | Called at the end of a trading day |
| Channel Ready | `on_channel_ready` | Called when trading channel is connected |
| Channel Lost | `on_channel_lost` | Called when trading channel is disconnected |
| Tick | `on_tick` | Called when new tick data arrives |
| Bar | `on_bar` | Called when a K-line closes |
| Order Queue | `on_order_queue` | Called when order queue data arrives |
| Order Detail | `on_order_detail` | Called when order detail data arrives |
| Transaction | `on_transaction` | Called when transaction data arrives |
| Entrust | `on_entrust` | Called when an order is placed |
| Order | `on_order` | Called when order status changes |
| Trade | `on_trade` | Called when a trade occurs |
| Position | `on_position` | Called when position changes |

Sources: [wtpy/HftContext.py:34-110](). [wtpy/wrapper/WtBtWrapper.py:217-308]().

### Example HftContext Flow

```mermaid
sequenceDiagram
    participant Strategy as "User Strategy"
    participant HftContext
    participant Wrapper
    participant Engine
    
    Engine->>HftContext: on_channel_ready()
    HftContext->>Strategy: on_channel_ready(context)
    
    Engine->>HftContext: on_tick(code, tickData)
    HftContext->>Strategy: on_tick(context, code, tickData)
    
    Strategy->>HftContext: stra_buy("SHFE.rb.HOT", 4500.0, 1.0)
    HftContext->>Wrapper: hft_buy(id, "SHFE.rb.HOT", 4500.0, 1.0)
    Wrapper-->>HftContext: orderID
    
    Engine->>HftContext: on_entrust(localid, code, bSucc, msg, userTag)
    HftContext->>Strategy: on_entrust(context, localid, code, bSucc, msg, userTag)
    
    Engine->>HftContext: on_order(localid, code, isBuy, totalQty, leftQty, price, isCanceled, userTag)
    HftContext->>Strategy: on_order(context, localid, code, isBuy, totalQty, leftQty, price, isCanceled, userTag)
    
    Engine->>HftContext: on_trade(localid, code, isBuy, qty, price, userTag)
    HftContext->>Strategy: on_trade(context, localid, code, isBuy, qty, price, userTag)
```

Sources: [wtpy/HftContext.py:94-110](). [wtpy/wrapper/WtBtWrapper.py:218-250]().

## SelContext: Stock Selection Context

SelContext is designed for portfolio-based strategies focusing on stock selection and allocation. It provides methods for managing a portfolio of positions across multiple instruments.

### Key Features of SelContext

1. **Portfolio Management**:
   - `stra_set_position` - Set target position for a specific instrument
   - Designed for handling multiple positions simultaneously

2. **Market Data Access**:
   - Similar to CtaContext but optimized for equity markets
   - Methods to access stock-specific data

3. **Position Information**:
   - `stra_get_position` - Get current position
   - `stra_get_all_position` - Get all current positions
   - `stra_get_position_profit` - Get floating profit/loss

4. **Calculation Cycle**:
   - Regular schedule-based calculation cycles
   - Portfolio rebalancing on specific dates/times

Sources: [wtpy/SelContext.py:284-292](). [wtpy/SelContext.py:214-266]().

### SelContext Events

SelContext passes the following events from the engine to the user strategy:

| Event | Method | Description |
|-------|--------|-------------|
| Initialization | `on_init` | Called during system startup |
| Session Begin | `on_session_begin` | Called at the start of a trading day |
| Session End | `on_session_end` | Called at the end of a trading day |
| Tick | `on_tick` | Called when new tick data arrives |
| Bar | `on_bar` | Called when a K-line closes |
| Calculate | `on_calculate` | Called on scheduled calculation cycles |
| Calculate Done | `on_calculate_done` | Called after calculation is complete |
| Backtest End | `on_backtest_end` | Called when backtesting completes |

Sources: [wtpy/SelContext.py:74-144](). [wtpy/wrapper/WtBtWrapper.py:440-465]().

### Example SelContext Flow

```mermaid
sequenceDiagram
    participant Strategy as "User Strategy"
    participant SelContext
    participant Wrapper
    participant Engine
    
    Engine->>SelContext: on_init()
    SelContext->>Strategy: on_init(context)
    Strategy->>SelContext: stra_prepare_bars("SSE.600000", "d1", 250)
    SelContext->>Wrapper: sel_get_bars(id, "SSE.600000", "d1", 250)
    
    Note over Engine,Wrapper: During scheduled calculation
    
    Engine->>SelContext: on_calculate()
    SelContext->>Strategy: on_calculate(context)
    
    Strategy->>SelContext: stra_get_all_position()
    SelContext->>Wrapper: sel_get_all_position(id)
    
    Strategy->>SelContext: stra_set_position("SSE.600000", 100)
    SelContext->>Wrapper: sel_set_position(id, "SSE.600000", 100)
    
    Strategy->>SelContext: stra_set_position("SSE.600036", 200)
    SelContext->>Wrapper: sel_set_position(id, "SSE.600036", 200)
```

Sources: [wtpy/SelContext.py:140-292](). [wtpy/wrapper/WtBtWrapper.py:440-465]().

## Context Data Handling

All strategy contexts implement data caching mechanisms to efficiently manage market data:

### Cached Data Types

1. **Bar Data Cache**:
   - Stored in `__bar_cache__` dictionary
   - Indexed by `"{symbol}#{period}"` (e.g., "SHFE.rb.HOT#m5")
   - Stored as `WtNpKline` objects (NumPy-based container)

2. **Tick Data Cache**:
   - Stored in `__tick_cache__` dictionary
   - Indexed by symbol
   - Stored as `WtNpTicks` objects

3. **HFT-Specific Caches** (in HftContext):
   - Order Queue: `__ordque_cache__`
   - Order Detail: `__orddtl_cache__`
   - Transaction: `__trans_cache__`

### Data Access Flow

```mermaid
sequenceDiagram
    participant Strategy as "User Strategy"
    participant Context as "Strategy Context"
    participant Wrapper as "Wrapper"
    participant Core as "C++ Core"
    
    Strategy->>Context: stra_get_bars("SHFE.rb.HOT", "m5", 100)
    
    alt Data in cache
        Context->>Context: Check __bar_cache__ for "SHFE.rb.HOT#m5"
        Context-->>Strategy: Return cached data
    else Data not in cache
        Context->>Wrapper: xxx_get_bars(id, "SHFE.rb.HOT", "m5", 100)
        Wrapper->>Core: Request data from core
        Core-->>Wrapper: Return bar data
        Wrapper->>Context: on_getbars callback with data
        Context->>Context: Store in __bar_cache__
        Context-->>Strategy: Return requested data
    end
```

Sources: [wtpy/CtaContext.py:262-278](). [wtpy/HftContext.py:180-194](). [wtpy/SelContext.py:234-251](). [wtpy/WtDataDefs.py:36-137]().

## Context Creation Process

The strategy contexts are created by the engine when a strategy is added. Here's the detailed process:

1. User creates a strategy instance (inheriting from BaseCtaStrategy, BaseHftStrategy, or BaseSelStrategy)
2. User calls engine's `add_xxx_strategy` method with the strategy instance
3. Engine calls wrapper's `create_xxx_context` or `init_xxx_mocker` method
4. Wrapper creates a context ID and registers callbacks
5. Engine creates the appropriate context object with the ID, strategy, wrapper, and engine reference
6. Engine stores the context in its context dictionary

### Context Creation Code Flow

For CTA strategies in production:
```
WtEngine.add_cta_strategy(strategy) 
→ WtWrapper.create_cta_context(strategy.name()) 
→ WtEngine.__cta_ctxs__[id] = CtaContext(id, strategy, wrapper, engine)
```

For CTA strategies in backtesting:
```
WtBtEngine.set_cta_strategy(strategy) 
→ WtBtWrapper.init_cta_mocker(strategy.name()) 
→ WtBtEngine.__context__ = CtaContext(ctxid, strategy, wrapper, engine)
```

Sources: [wtpy/WtEngine.py:389-395](). [wtpy/WtBtEngine.py:372-383]().

## Best Practices for Using Strategy Contexts

1. **Data Access Efficiency**:
   - Use `stra_prepare_bars` during initialization to preload historical data
   - Cache frequently used calculations to avoid repeated data retrieval

2. **Position Management**:
   - Use high-level methods like `stra_set_position` for simpler strategies
   - Use directional methods (enter/exit) for more complex order flow control

3. **Event Handling**:
   - Implement appropriate event handlers based on strategy type
   - Most strategies should at minimum implement `on_init`, `on_calculate`, and either `on_bar` or `on_tick`

4. **Error Handling**:
   - Use `stra_log_text` to record important information and errors
   - Handle potential exceptions in event callbacks

5. **State Management**:
   - Use `user_save_data` and `user_load_data` to persist strategy state
   - Properly handle session boundaries in `on_session_begin` and `on_session_end`

Sources: [wtpy/CtaContext.py:133-174](). [wtpy/CtaContext.py:402-422]().

## Summary

Strategy Contexts in wtpy provide the execution environment for trading strategies, serving as the interface between user-defined strategies and the underlying trading infrastructure. The three context types (CtaContext, HftContext, and SelContext) are tailored to different trading approaches, each providing specialized methods for market data access, order management, and position tracking. Understanding how to effectively use these contexts is essential for implementing successful trading strategies in the wtpy framework.

---

# Page: Strategy Development

# Strategy Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/CodeHelper.py](wtpy/CodeHelper.py)
- [wtpy/ContractMgr.py](wtpy/ContractMgr.py)
- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/ExtToolDefs.py](wtpy/ExtToolDefs.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/ProductMgr.py](wtpy/ProductMgr.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/SessionMgr.py](wtpy/SessionMgr.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)

</details>



This page explains how to develop trading strategies using the WonderTrader Python Framework (wtpy). It covers the strategy classes, lifecycle methods, and the APIs available to interact with market data and execute trades. For information about backtesting strategies, see [Backtesting](#5).

## Strategy Types in wtpy

WonderTrader supports three main types of trading strategies, each designed for specific trading approaches:

| Strategy Type | Description | Base Class | Use Case |
|--------------|-------------|------------|----------|
| CTA | Commodity Trading Advisor | BaseCtaStrategy | Traditional technical analysis strategies with lower frequency trading |
| HFT | High-Frequency Trading | BaseHftStrategy | Ultra-low latency trading with direct market access |
| SEL | Stock Selection | BaseSelStrategy | Portfolio-based stock selection strategies |

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101), [wtpy/StrategyDefs.py:101-211](wtpy/StrategyDefs.py:101-211), [wtpy/StrategyDefs.py:363-431](wtpy/StrategyDefs.py:363-431)

## Strategy Architecture Overview

```mermaid
classDiagram
    class "BaseCtaStrategy" {
        +name()
        +on_init(context)
        +on_calculate(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_session_begin(context, curTDate)
        +on_session_end(context, curTDate)
    }
    
    class "BaseHftStrategy" {
        +name()
        +on_init(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_session_begin(context, curTDate)
        +on_session_end(context, curTDate)
        +on_channel_ready(context)
        +on_channel_lost(context)
        +on_entrust(context, localid, stdCode, bSucc, msg, userTag)
        +on_order(context, localid, stdCode, isBuy, totalQty, leftQty, price, isCanceled, userTag)
        +on_trade(context, localid, stdCode, isBuy, qty, price, userTag)
    }
    
    class "BaseSelStrategy" {
        +name()
        +on_init(context)
        +on_calculate(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_session_begin(context, curTDate)
        +on_session_end(context, curTDate)
    }
    
    class "CtaContext" {
        +enter_long(stdCode, qty, usertag, limitprice, stopprice)
        +exit_long(stdCode, qty, usertag, limitprice, stopprice)
        +enter_short(stdCode, qty, usertag, limitprice, stopprice)
        +exit_short(stdCode, qty, usertag, limitprice, stopprice)
        +set_position(stdCode, qty, usertag, limitprice, stopprice)
        +get_position(stdCode, bonlyvalid, usertag)
        +get_bars(stdCode, period, count, isMain)
        +get_ticks(stdCode, count)
        +log_text(message, level)
    }
    
    class "HftContext" {
        +buy(stdCode, price, qty, userTag, flag)
        +sell(stdCode, price, qty, userTag, flag)
        +cancel(localid)
        +cancel_all(stdCode, isBuy)
        +get_position(stdCode, bonlyvalid)
        +get_undone(stdCode)
        +get_bars(stdCode, period, count)
        +get_ticks(stdCode, count)
        +log_text(message, level)
    }
    
    class "SelContext" {
        +set_position(stdCode, qty, usertag)
        +get_position(stdCode, bonlyvalid, usertag)
        +get_bars(stdCode, period, count)
        +get_ticks(stdCode, count)
        +log_text(message, level)
    }
    
    "BaseCtaStrategy" --> "CtaContext" : uses
    "BaseHftStrategy" --> "HftContext" : uses
    "BaseSelStrategy" --> "SelContext" : uses
```

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101), [wtpy/CtaContext.py:8-567](wtpy/CtaContext.py:8-567), [wtpy/HftContext.py:6-396](wtpy/HftContext.py:6-396), [wtpy/SelContext.py:5-275](wtpy/SelContext.py:5-275)

## Strategy Development Process

The process of developing a trading strategy in wtpy follows these general steps:

1. **Choose a strategy type**: Determine whether you need a CTA, HFT, or SEL strategy based on your trading approach
2. **Create a strategy class**: Inherit from the appropriate base class (BaseCtaStrategy, BaseHftStrategy, or BaseSelStrategy)
3. **Implement required callback methods**: At minimum, implement `on_init` and the main calculation methods
4. **Initialize data and indicators**: Set up data subscriptions and prepare indicators in the `on_init` method
5. **Define trading logic**: Implement your trading logic in `on_calculate`, `on_bar`, or `on_tick` methods
6. **Register the strategy**: Add the strategy to the engine using appropriate methods

```mermaid
flowchart TD
    start["Start Strategy Development"] --> choose["Choose Strategy Type"]
    choose --> inherit["Inherit from Base Strategy Class"]
    inherit --> implement["Implement Required Methods"]
    implement --> onInit["Implement on_init():\n- Subscribe to data\n- Initialize indicators\n- Load historical data"]
    implement --> onCalc["Implement on_calculate():\n- Main strategy logic\n- Generate signals"]
    implement --> onBar["Implement on_bar():\n- Handle bar events\n- Update indicators"]
    implement --> onTick["Implement on_tick():\n- Handle tick data\n- Real-time decision making"]
    onInit --> register["Register Strategy with Engine"]
    onCalc --> register
    onBar --> register
    onTick --> register
    register --> test["Test in Backtest Engine"]
    test --> deploy["Deploy to Live Trading"]
```

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101), [wtpy/StrategyDefs.py:101-211](wtpy/StrategyDefs.py:101-211), [wtpy/StrategyDefs.py:363-431](wtpy/StrategyDefs.py:363-431)

## Strategy Base Classes

### BaseCtaStrategy

The `BaseCtaStrategy` class is the foundation for traditional technical analysis strategies. It provides the following key methods:

| Method | Description |
|--------|-------------|
| `__init__(name)` | Constructor that sets the strategy name |
| `name()` | Returns the strategy name |
| `on_init(context)` | Called when strategy is initialized, used for data preparation |
| `on_calculate(context)` | Called when K-line closes, the main calculation method |
| `on_tick(context, stdCode, newTick)` | Called for each new tick received |
| `on_bar(context, stdCode, period, newBar)` | Called when a new K-line is formed |
| `on_session_begin(context, curTDate)` | Called at the beginning of a trading session |
| `on_session_end(context, curTDate)` | Called at the end of a trading session |
| `on_backtest_end(context)` | Called when a backtest is complete (only in backtest mode) |

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101)

### BaseHftStrategy

The `BaseHftStrategy` class is designed for high-frequency trading with additional methods for handling detailed market data and order management:

| Method | Description |
|--------|-------------|
| `__init__(name)` | Constructor that sets the strategy name |
| `name()` | Returns the strategy name |
| `on_init(context)` | Called when strategy is initialized |
| `on_tick(context, stdCode, newTick)` | Called for each new tick received |
| `on_bar(context, stdCode, period, newBar)` | Called when a new K-line is formed |
| `on_order_queue(context, stdCode, newOrdQue)` | Called for order queue updates |
| `on_order_detail(context, stdCode, newOrdDtl)` | Called for detailed order information |
| `on_transaction(context, stdCode, newTrans)` | Called for each transaction |
| `on_channel_ready(context)` | Called when trading channel is ready |
| `on_channel_lost(context)` | Called when trading channel is lost |
| `on_entrust(context, localid, stdCode, bSucc, msg, userTag)` | Called when an order is submitted |
| `on_order(context, localid, stdCode, isBuy, totalQty, leftQty, price, isCanceled, userTag)` | Called when an order status changes |
| `on_trade(context, localid, stdCode, isBuy, qty, price, userTag)` | Called when a trade is executed |

Sources: [wtpy/StrategyDefs.py:101-211](wtpy/StrategyDefs.py:101-211)

### BaseSelStrategy

The `BaseSelStrategy` class is used for portfolio-based stock selection strategies:

| Method | Description |
|--------|-------------|
| `__init__(name)` | Constructor that sets the strategy name |
| `name()` | Returns the strategy name |
| `on_init(context)` | Called when strategy is initialized |
| `on_calculate(context)` | Called periodically for portfolio rebalancing |
| `on_tick(context, stdCode, newTick)` | Called for each new tick received |
| `on_bar(context, stdCode, period, newBar)` | Called when a new K-line is formed |
| `on_session_begin(context, curTDate)` | Called at the beginning of a trading session |
| `on_session_end(context, curTDate)` | Called at the end of a trading session |

Sources: [wtpy/StrategyDefs.py:363-431](wtpy/StrategyDefs.py:363-431)

## Strategy Context Objects

Strategy contexts are the bridge between strategies and the trading engine. They provide methods for accessing market data, placing orders, and managing positions.

```mermaid
flowchart LR
    subgraph "Strategy Layer"
        strategy["User Strategy"]
    end
    
    subgraph "Context Layer"
        ctaContext["CtaContext"]
        hftContext["HftContext"]
        selContext["SelContext"]
    end
    
    subgraph "Wrapper Layer"
        wrapper["WtWrapper/WtBtWrapper"]
    end
    
    subgraph "Engine Layer"
        engine["WtEngine/WtBtEngine"]
    end
    
    subgraph "C++ Core Layer"
        cppCore["C++ Core Libraries"]
    end
    
    strategy -->|"Uses"| ctaContext
    strategy -->|"Uses"| hftContext
    strategy -->|"Uses"| selContext
    
    ctaContext -->|"Calls"| wrapper
    hftContext -->|"Calls"| wrapper
    selContext -->|"Calls"| wrapper
    
    wrapper -->|"Interfaces with"| engine
    engine -->|"Uses"| cppCore
```

Sources: [wtpy/CtaContext.py:8-567](wtpy/CtaContext.py:8-567), [wtpy/HftContext.py:6-396](wtpy/HftContext.py:6-396), [wtpy/SelContext.py:5-275](wtpy/SelContext.py:5-275)

### CtaContext

The `CtaContext` provides the following key methods for CTA strategies:

#### Data Access Methods
- `get_bars(stdCode, period, count, isMain)`: Get historical K-line data
- `get_ticks(stdCode, count)`: Get tick data
- `get_price(stdCode)`: Get the latest price
- `get_all_position()`: Get all current positions
- `get_position(stdCode, bonlyvalid, usertag)`: Get position for a specific contract

#### Order Management Methods
- `set_position(stdCode, qty, usertag, limitprice, stopprice)`: Set target position
- `enter_long(stdCode, qty, usertag, limitprice, stopprice)`: Enter long position
- `exit_long(stdCode, qty, usertag, limitprice, stopprice)`: Exit long position
- `enter_short(stdCode, qty, usertag, limitprice, stopprice)`: Enter short position
- `exit_short(stdCode, qty, usertag, limitprice, stopprice)`: Exit short position

#### Other Utility Methods
- `log_text(message, level)`: Output log message
- `get_date()`: Get current date
- `get_time()`: Get current time
- `get_raw_code(stdCode)`: Get the actual contract code for a continuous contract
- `sub_ticks(stdCode)`: Subscribe to tick data

Sources: [wtpy/CtaContext.py:132-567](wtpy/CtaContext.py:132-567)

### HftContext

The `HftContext` provides methods specifically designed for high-frequency trading:

#### Data Access Methods
- `get_bars(stdCode, period, count)`: Get historical K-line data
- `get_ticks(stdCode, count)`: Get tick data
- `get_order_queue(stdCode, count)`: Get order queue data
- `get_order_detail(stdCode, count)`: Get detailed order data
- `get_transaction(stdCode, count)`: Get transaction data

#### Order Management Methods
- `buy(stdCode, price, qty, userTag, flag)`: Submit a buy order
- `sell(stdCode, price, qty, userTag, flag)`: Submit a sell order
- `cancel(localid)`: Cancel a specific order
- `cancel_all(stdCode, isBuy)`: Cancel all orders for a contract

Sources: [wtpy/HftContext.py:132-396](wtpy/HftContext.py:132-396)

### SelContext

The `SelContext` provides methods for portfolio management:

#### Data Access Methods
- `get_bars(stdCode, period, count)`: Get historical K-line data
- `get_ticks(stdCode, count)`: Get tick data
- `get_position(stdCode, bonlyvalid, usertag)`: Get position for a specific stock

#### Position Management Methods
- `set_position(stdCode, qty, usertag)`: Set target position for a stock

Sources: [wtpy/SelContext.py:143-275](wtpy/SelContext.py:143-275)

## Strategy Lifecycle

The lifecycle of a strategy in wtpy includes several key events:

```mermaid
sequenceDiagram
    participant Engine as "WtEngine/WtBtEngine"
    participant Wrapper as "WtWrapper/WtBtWrapper"
    participant Context as "CtaContext/HftContext/SelContext"
    participant Strategy as "User Strategy"
    
    Engine->>Wrapper: initialize engine
    Wrapper->>Context: create context
    Context->>Strategy: on_init()
    
    loop Trading Session
        Engine->>Context: on_session_begin(date)
        Context->>Strategy: on_session_begin(context, date)
        
        loop Trading Day
            alt Tick Data
                Engine->>Wrapper: on_tick(id, code, tick)
                Wrapper->>Context: on_tick(code, tick)
                Context->>Strategy: on_tick(context, code, tick)
            end
            
            alt Bar Data
                Engine->>Wrapper: on_bar(id, code, period, bar)
                Wrapper->>Context: on_bar(code, period, bar)
                Context->>Strategy: on_bar(context, code, period, bar)
            end
            
            alt CTA/SEL Strategy
                Engine->>Wrapper: on_calculate(id, date, time)
                Wrapper->>Context: on_calculate()
                Context->>Strategy: on_calculate(context)
            end
        end
        
        Engine->>Context: on_session_end(date)
        Context->>Strategy: on_session_end(context, date)
    end
    
    alt Backtest Mode
        Engine->>Context: on_backtest_end()
        Context->>Strategy: on_backtest_end(context)
    end
```

Sources: [wtpy/wrapper/WtBtWrapper.py:107-118](wtpy/wrapper/WtBtWrapper.py:107-118), [wtpy/wrapper/WtWrapper.py:107-117](wtpy/wrapper/WtWrapper.py:107-117), [wtpy/WtBtEngine.py:448-466](wtpy/WtBtEngine.py:448-466)

## Data Access in Strategies

wtpy provides several methods to access market data within strategies:

### Historical Data Access
For historical data preparation in `on_init()`:
- `prepare_bars(stdCode, period, count)`: Load historical K-line data
- `get_bars(stdCode, period, count)`: Get K-line data as numpy array
- `get_ticks(stdCode, count)`: Get tick data as numpy array

### Real-time Data Subscription
For real-time data processing:
- `sub_ticks(stdCode)`: Subscribe to tick data
- `sub_bar_events(stdCode, period)`: Subscribe to K-line closing events

### Data Structures
Data is returned in specialized numpy array wrappers:
- `WtNpKline`: Wrapper for K-line data with properties like `opens`, `highs`, `lows`, `closes`, `volumes`
- `WtNpTicks`: Wrapper for tick data

Sources: [wtpy/CtaContext.py:246-291](wtpy/CtaContext.py:246-291), [wtpy/HftContext.py:168-246](wtpy/HftContext.py:168-246), [wtpy/WtDataDefs.py:36-138](wtpy/WtDataDefs.py:36-138)

## Position and Order Management

### CTA Strategy Order Methods

CTA strategies can use the following methods for position management:

1. **Target Position Mode**:
   - `set_position(stdCode, qty, usertag, limitprice, stopprice)`: Set a target position for a contract

2. **Direct Order Mode**:
   - `enter_long(stdCode, qty, usertag, limitprice, stopprice)`: Enter a long position
   - `exit_long(stdCode, qty, usertag, limitprice, stopprice)`: Exit a long position
   - `enter_short(stdCode, qty, usertag, limitprice, stopprice)`: Enter a short position
   - `exit_short(stdCode, qty, usertag, limitprice, stopprice)`: Exit a short position

### HFT Strategy Order Methods

HFT strategies use more granular order methods:

1. **Direct Order Methods**:
   - `buy(stdCode, price, qty, userTag, flag)`: Place a buy order with detailed parameters
   - `sell(stdCode, price, qty, userTag, flag)`: Place a sell order with detailed parameters

2. **Order Management**:
   - `cancel(localid)`: Cancel a specific order by local ID
   - `cancel_all(stdCode, isBuy)`: Cancel all buy/sell orders for a specific contract

### Position Query Methods

All strategy types can query positions using:
- `get_position(stdCode, bonlyvalid, usertag)`: Get position for a specific contract
- `get_all_position()`: Get all current positions

Sources: [wtpy/CtaContext.py:319-367](wtpy/CtaContext.py:319-367), [wtpy/HftContext.py:335-396](wtpy/HftContext.py:335-396)

## Example Strategy Implementation

Here's a simplified example of a CTA strategy implementation:

```python
from wtpy import BaseCtaStrategy, CtaContext

class DemoStrategy(BaseCtaStrategy):
    
    def __init__(self, name):
        BaseCtaStrategy.__init__(self, name)
        
        # Strategy parameters
        self.period = "m5"       # 5-minute K-line
        self.bar_cnt = 60        # Number of bars to load
        self.sma_period = 20     # SMA period
        
    def on_init(self, context:CtaContext):
        """
        Called when strategy is initialized
        """
        context.stra_log_text("DemoStrategy initialing...")
        
        # Subscribe to bar closing events
        context.stra_sub_bar_events("CFFEX.IF.HOT", self.period)
        
        # Load historical bars for calculation
        context.stra_prepare_bars("CFFEX.IF.HOT", self.period, self.bar_cnt)
        
        context.stra_log_text("DemoStrategy initialized")
        
    def on_calculate(self, context:CtaContext):
        """
        Main calculation method, called when K-line closes
        """
        context.stra_log_text("on_calculate called")
        
        # Get historical bars
        bars = context.stra_get_bars("CFFEX.IF.HOT", self.period, self.bar_cnt)
        if bars is None:
            return
        
        # Calculate indicators
        closes = bars.closes
        sma = sum(closes[-self.sma_period:]) / self.sma_period
        
        # Get current position
        curr_pos = context.stra_get_position("CFFEX.IF.HOT")
        
        # Trading logic
        if closes[-1] > sma and curr_pos <= 0:
            # Bullish signal, go long
            context.stra_enter_long("CFFEX.IF.HOT", 1, "enter_long_signal")
            context.stra_log_text("Long signal triggered")
        elif closes[-1] < sma and curr_pos >= 0:
            # Bearish signal, go short
            context.stra_enter_short("CFFEX.IF.HOT", 1, "enter_short_signal")
            context.stra_log_text("Short signal triggered")
```

Sources: [wtpy/StrategyDefs.py:3-101](wtpy/StrategyDefs.py:3-101), [wtpy/CtaContext.py:8-567](wtpy/CtaContext.py:8-567)

## Registering Strategies with the Engine

After implementing a strategy, you need to register it with the appropriate engine for execution:

### For Backtesting
```python
from wtpy import WtBtEngine, EngineType
from strategies.demo_strategy import DemoStrategy

# Create backtest engine
engine = WtBtEngine(EngineType.ET_CTA)

# Initialize engine with data directory and config file
engine.init("./data/", "configbt.yaml")

# Set backtest period
engine.configBacktest(202101010930, 202112311500)

# Create and add strategy
strategy = DemoStrategy("demo")
engine.set_cta_strategy(strategy, slippage=1)

# Run backtest
engine.run_backtest()
```

### For Live Trading
```python
from wtpy import WtEngine, EngineType
from strategies.demo_strategy import DemoStrategy

# Create live trading engine
engine = WtEngine(EngineType.ET_CTA)

# Initialize engine with data directory and config file
engine.init("./data/", "config.yaml")

# Create and add strategy
strategy = DemoStrategy("demo")
engine.add_cta_strategy(strategy)

# Run the engine
engine.run()
```

Sources: [wtpy/WtBtEngine.py:371-382](wtpy/WtBtEngine.py:371-382), [wtpy/WtEngine.py:388-396](wtpy/WtEngine.py:388-396)

## Strategy Development Best Practices

1. **Separation of Signal Generation and Execution**: Keep your signal generation logic separate from execution logic for easier testing and maintenance.

2. **Risk Management**: Implement proper risk management within your strategies, such as position sizing and stop-loss mechanisms.

3. **Error Handling**: Add appropriate error handling to prevent strategy crashes during execution.

4. **Logging**: Use `context.log_text()` to log important events and debug information.

5. **Data Preprocessing**: Preprocess and validate data before making trading decisions.

6. **Parameter Optimization**: Test different parameter sets to find optimal values (see [Strategy Optimizers](#8.1)).

7. **Backtest First**: Always backtest strategies thoroughly before deploying to live trading.

8. **Performance Monitoring**: Monitor strategy performance regularly and adjust as needed.

Sources: [wtpy/CtaContext.py:170-176](wtpy/CtaContext.py:170-176), [wtpy/WtBtEngine.py:371-382](wtpy/WtBtEngine.py:371-382)

---

# Page: Strategy Types

# Strategy Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)

</details>



## Introduction

This document provides a detailed overview of the different strategy types supported by the wtpy framework. The WonderTrader Python (wtpy) framework supports three distinct strategy types, each designed for specific trading approaches. Understanding the differences between these types is crucial for implementing effective trading strategies.

For information about strategy implementation details and best practices, see [Strategy Implementation](#4.2).

Sources: [wtpy/StrategyDefs.py:1-346]()

## Strategy Types Overview

wtpy supports three core strategy types, each with its own base class, context, and specialized functionality:

```mermaid
graph TD
    subgraph "Strategy Base Classes"
        BaseCtaStrategy["BaseCtaStrategy\n(CTA Strategies)"]
        BaseHftStrategy["BaseHftStrategy\n(HFT Strategies)"]
        BaseSelStrategy["BaseSelStrategy\n(SEL Strategies)"]
    end
    
    subgraph "Strategy Contexts"
        CtaContext["CtaContext"]
        HftContext["HftContext"]
        SelContext["SelContext"]
    end
    
    subgraph "Trading Logic"
        CTA["Commodity Trading\nAdvisor Strategies"]
        HFT["High-Frequency\nTrading Strategies"]
        SEL["Stock Selection\nStrategies"]
    end
    
    BaseCtaStrategy --> CtaContext
    BaseHftStrategy --> HftContext
    BaseSelStrategy --> SelContext
    
    CtaContext --> CTA
    HftContext --> HFT
    SelContext --> SEL
```

Sources: [wtpy/StrategyDefs.py:3-346](), [wtpy/CtaContext.py:8-567](), [wtpy/HftContext.py:6-422](), [wtpy/SelContext.py:5-433]()

## Common Features Across Strategy Types

All strategy types share a common structure and lifecycle, including:

1. Base method signatures for initialization and event handling
2. Access to market data (bars, ticks)
3. Position management functionality
4. Session event handling

The primary differences lie in their intended use cases, trading frequency, and specialized methods.

Sources: [wtpy/StrategyDefs.py:3-346]()

### Strategy Lifecycle

```mermaid
sequenceDiagram
    participant Engine as "Trading Engine"
    participant Strategy as "Strategy Instance"
    participant Context as "Strategy Context"
    participant Market as "Market Data"
    participant Order as "Order Management"
    
    Engine->>Strategy: on_init(context)
    Note over Strategy: Initialize strategy,<br>prepare historical data
    
    loop Trading Session
        Engine->>Strategy: on_session_begin(context, date)
        
        loop During Trading Hours
            Market->>Strategy: on_tick(context, code, tick)
            Market->>Strategy: on_bar(context, code, period, bar)
            
            Strategy->>Context: calculate signals
            
            Engine->>Strategy: on_calculate(context)
            Note over Strategy: Core strategy logic
            
            Strategy->>Order: Execute trades<br>(via context methods)
        end
        
        Engine->>Strategy: on_session_end(context, date)
    end
    
    opt Backtest Only
        Engine->>Strategy: on_backtest_end(context)
    end
```

Sources: [wtpy/StrategyDefs.py:16-99](), [wtpy/StrategyDefs.py:114-265](), [wtpy/StrategyDefs.py:280-346]()

## 1. CTA (Commodity Trading Advisor) Strategies

CTA strategies are designed for medium to long-term trading, typically focusing on futures and derivatives markets. These strategies often employ technical analysis indicators and trend-following methodologies.

### Characteristics of CTA Strategies

- **Timeframe**: Medium to long-term (minutes to days)
- **Markets**: Primarily futures and derivatives
- **Approach**: Often based on technical indicators and trend analysis
- **Position Management**: Supports both directional (long/short) positions

### Core Methods in CTA Strategies

| Method | Purpose |
|--------|---------|
| `on_init` | Called when strategy is initialized |
| `on_calculate` | Core calculation logic, typically called on bar close |
| `on_tick` | Called when new tick data arrives |
| `on_bar` | Called when a bar (candle) closes |
| `on_session_begin` | Called at the start of a trading day |
| `on_session_end` | Called at the end of a trading day |

### Position Management Methods

CTA strategies offer explicit methods for managing directional positions:

```python
# Enter long position
context.stra_enter_long(stdCode, qty, usertag, limitprice, stopprice)

# Exit long position
context.stra_exit_long(stdCode, qty, usertag, limitprice, stopprice)

# Enter short position
context.stra_enter_short(stdCode, qty, usertag, limitprice, stopprice)

# Exit short position
context.stra_exit_short(stdCode, qty, usertag, limitprice, stopprice)

# Set target position
context.stra_set_position(stdCode, qty, usertag, limitprice, stopprice)
```

Sources: [wtpy/StrategyDefs.py:3-99](), [wtpy/CtaContext.py:329-367]()

## 2. HFT (High-Frequency Trading) Strategies

HFT strategies are designed for high-frequency trading with low latency requirements. These strategies typically focus on market microstructure and short-term price movements.

### Characteristics of HFT Strategies

- **Timeframe**: Very short-term (milliseconds to minutes)
- **Markets**: Any market with sufficient liquidity
- **Approach**: Market microstructure, statistical arbitrage, liquidity provision
- **Data Types**: Processes detailed market data including order book, transactions, and order details

### Advanced Market Data Handling

HFT strategies have access to more granular market data:

| Data Type | Context Method | Description |
|-----------|---------------|-------------|
| Order Queue | `stra_get_order_queue` | Access to order queue data |
| Order Details | `stra_get_order_detail` | Detailed order information |
| Transactions | `stra_get_transaction` | Individual transaction data |

### Order Management Methods

HFT strategies provide more direct control over order placement and cancellation:

```python
# Direct buy order
context.stra_buy(stdCode, price, qty, userTag, flag)

# Direct sell order
context.stra_sell(stdCode, price, qty, userTag, flag)

# Cancel specific order
context.stra_cancel(localid)

# Cancel all orders for a contract
context.stra_cancel_all(stdCode, isBuy)
```

Sources: [wtpy/StrategyDefs.py:101-265](), [wtpy/HftContext.py:208-396]()

## 3. SEL (Stock Selection) Strategies

SEL strategies are designed for stock selection and portfolio management. These strategies typically focus on fundamental analysis, factor models, and portfolio optimization.

### Characteristics of SEL Strategies

- **Timeframe**: Medium to long-term (days to months)
- **Markets**: Primarily equities
- **Approach**: Factor-based selection, fundamental analysis, portfolio optimization
- **Position Management**: Portfolio-wide position allocation

### Key Features of SEL Strategies

- **Portfolio-based**: Manages a portfolio of multiple securities
- **Scheduled Rebalancing**: Often executed at specific intervals (daily, weekly, monthly)
- **Factor Analysis**: Commonly uses factor models to evaluate securities

### Position Management Approach

SEL strategies mainly focus on setting target positions for portfolio construction:

```python
# Set target position for a security
context.stra_set_position(stdCode, qty, usertag)
```

Sources: [wtpy/StrategyDefs.py:267-346](), [wtpy/SelContext.py:284-291]()

## Strategy Implementation Hierarchy

The following diagram illustrates how strategies are implemented in the wtpy framework:

```mermaid
classDiagram
    class BaseCtaStrategy {
        +name() str
        +on_init(context)
        +on_calculate(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_session_begin(context, curTDate)
        +on_session_end(context, curTDate)
    }
    
    class BaseHftStrategy {
        +name() str
        +on_init(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_order_queue(context, stdCode, newOrdQue)
        +on_order_detail(context, stdCode, newOrdDtl)
        +on_transaction(context, stdCode, newTrans)
        +on_channel_ready(context)
        +on_channel_lost(context)
        +on_entrust(context, localid, stdCode, bSucc, msg, userTag)
        +on_order(context, localid, stdCode, isBuy, totalQty, leftQty, price, isCanceled, userTag)
        +on_trade(context, localid, stdCode, isBuy, qty, price, userTag)
    }
    
    class BaseSelStrategy {
        +name() str
        +on_init(context)
        +on_calculate(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
        +on_session_begin(context, curTDate)
        +on_session_end(context, curTDate)
    }
    
    class UserImplementedStrategy {
    }
    
    BaseCtaStrategy <|-- UserImplementedStrategy
    BaseHftStrategy <|-- UserImplementedStrategy
    BaseSelStrategy <|-- UserImplementedStrategy
```

Sources: [wtpy/StrategyDefs.py:3-346]()

## Engine and Wrapper Integration

Different strategy types are initialized through specific methods in the WtWrapper and WtBtWrapper classes:

```mermaid
graph TD
    subgraph "Engine Initialization"
        WtEngine["WtEngine"]
        WtBtEngine["WtBtEngine"]
    end
    
    subgraph "Wrapper Classes"
        WtWrapper["WtWrapper"]
        WtBtWrapper["WtBtWrapper"]
    end
    
    subgraph "Strategy Initialization"
        InitCta["initialize_cta()"]
        InitHft["initialize_hft()"]
        InitSel["initialize_sel()"]
    end
    
    subgraph "Strategy Registration"
        RegCta["register_cta_callbacks()"]
        RegHft["register_hft_callbacks()"]
        RegSel["register_sel_callbacks()"]
    end
    
    WtEngine --> WtWrapper
    WtBtEngine --> WtBtWrapper
    
    WtWrapper --> InitCta
    WtWrapper --> InitHft
    WtWrapper --> InitSel
    
    WtBtWrapper --> InitCta
    WtBtWrapper --> InitHft
    WtBtWrapper --> InitSel
    
    InitCta --> RegCta
    InitHft --> RegHft
    InitSel --> RegSel
```

Sources: [wtpy/wrapper/WtWrapper.py:436-508](), [wtpy/wrapper/WtBtWrapper.py:390-465]()

## Choosing the Right Strategy Type

The following table helps determine which strategy type is most appropriate for different trading approaches:

| Criterion | CTA | HFT | SEL |
|-----------|-----|-----|-----|
| **Timeframe** | Medium to long-term | Very short-term | Medium to long-term |
| **Trading Frequency** | Low to medium | Very high | Low |
| **Market Focus** | Futures, derivatives | Any liquid market | Primarily equities |
| **Position Duration** | Hours to days | Seconds to minutes | Days to months |
| **Data Requirements** | Bar data, basic ticks | Detailed market microstructure | Fundamental data, bar data |
| **Order Execution** | Simplified (enter/exit) | Detailed (direct buy/sell) | Portfolio-based (set position) |
| **Use Cases** | Trend following, swing trading | Market making, arbitrage | Factor investing, portfolio management |

Sources: [wtpy/StrategyDefs.py:3-346](), [wtpy/CtaContext.py:8-567](), [wtpy/HftContext.py:6-422](), [wtpy/SelContext.py:5-433]()

## Summary

Understanding the different strategy types in wtpy is essential for implementing effective trading strategies. By selecting the appropriate strategy type for your trading approach, you can leverage the specific features and methods designed for that trading style.

- **CTA Strategies**: Best for medium to long-term trading of futures and derivatives.
- **HFT Strategies**: Ideal for high-frequency trading requiring low latency and detailed market data.
- **SEL Strategies**: Designed for stock selection and portfolio management with periodic rebalancing.

Each strategy type provides specialized methods and interfaces tailored to its intended use case, allowing for efficient implementation of various trading approaches.

---

# Page: Strategy Implementation

# Strategy Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/CodeHelper.py](wtpy/CodeHelper.py)
- [wtpy/ContractMgr.py](wtpy/ContractMgr.py)
- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/ExtToolDefs.py](wtpy/ExtToolDefs.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/ProductMgr.py](wtpy/ProductMgr.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/SessionMgr.py](wtpy/SessionMgr.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)

</details>



This page documents how to implement trading strategies in the wtpy framework. It covers the different strategy types, their base classes, interfaces for market data and order execution, and the required callback methods. For information about the various strategy types themselves and when to use each, see [Strategy Types](#4.1).

## Strategy Implementation Framework Overview

The wtpy framework provides a structured approach to implementing trading strategies through a hierarchy of base classes and context interfaces. Strategies are implemented by inheriting from one of three base strategy classes and implementing specific callback methods. The strategy then interacts with the trading environment through a context object that provides access to market data and order execution functionality.

```mermaid
flowchart TB
    subgraph "Strategy Inheritance"
        BaseCtaStrategy["BaseCtaStrategy"]
        BaseHftStrategy["BaseHftStrategy"]
        BaseSelStrategy["BaseSelStrategy"]
        
        UserCtaStrategy["UserCtaStrategy"]
        UserHftStrategy["UserHftStrategy"]
        UserSelStrategy["UserSelStrategy"]
        
        BaseCtaStrategy --> UserCtaStrategy
        BaseHftStrategy --> UserHftStrategy
        BaseSelStrategy --> UserSelStrategy
    end
    
    subgraph "Context Objects"
        CtaContext["CtaContext"]
        HftContext["HftContext"]
        SelContext["SelContext"]
    end
    
    UserCtaStrategy <--> CtaContext
    UserHftStrategy <--> HftContext
    UserSelStrategy <--> SelContext
    
    subgraph "Engine Layer"
        WtEngine["WtEngine/WtBtEngine"]
    end
    
    CtaContext <--> WtEngine
    HftContext <--> WtEngine
    SelContext <--> WtEngine
```

Sources: [wtpy/StrategyDefs.py](), [wtpy/CtaContext.py](), [wtpy/HftContext.py](), [wtpy/SelContext.py](), [wtpy/WtEngine.py](), [wtpy/WtBtEngine.py]()

## Strategy Base Classes

Each strategy in wtpy must inherit from one of the following base classes, depending on the type of trading strategy you want to implement:

| Strategy Type | Base Class | Description |
|---------------|------------|-------------|
| CTA | `BaseCtaStrategy` | For commodity trading advisor strategies, typically for futures with relatively longer holding periods |
| HFT | `BaseHftStrategy` | For high-frequency trading strategies with very short holding periods, providing access to detailed order book data |
| SEL | `BaseSelStrategy` | For stock/instrument selection strategies, typically for portfolio management |

Each base class defines a set of callback methods that your strategy must implement to respond to market events.

```mermaid
classDiagram
    class BaseCtaStrategy {
        +__init__(name: str)
        +name() str
        +on_init(context: CtaContext)
        +on_calculate(context: CtaContext)
        +on_tick(context: CtaContext, stdCode: str, newTick: dict)
        +on_bar(context: CtaContext, stdCode: str, period: str, newBar: dict)
        +on_session_begin(context: CtaContext, curTDate: int)
        +on_session_end(context: CtaContext, curTDate: int)
        +on_backtest_end(context: CtaContext)
        +on_condition_triggered(context: CtaContext, stdCode: str, target: float, price: float, usertag: str)
    }
    
    class BaseHftStrategy {
        +__init__(name: str)
        +name() str
        +on_init(context: HftContext)
        +on_tick(context: HftContext, stdCode: str, newTick: dict)
        +on_bar(context: HftContext, stdCode: str, period: str, newBar: dict)
        +on_order_queue(context: HftContext, stdCode: str, newOrdQue: dict)
        +on_order_detail(context: HftContext, stdCode: str, newOrdDtl: dict)
        +on_transaction(context: HftContext, stdCode: str, newTrans: dict)
        +on_channel_ready(context: HftContext)
        +on_channel_lost(context: HftContext)
        +on_entrust(context: HftContext, localid: int, stdCode: str, bSucc: bool, msg: str, userTag: str)
        +on_order(context: HftContext, localid: int, stdCode: str, isBuy: bool, totalQty: float, leftQty: float, price: float, isCanceled: bool, userTag: str)
        +on_trade(context: HftContext, localid: int, stdCode: str, isBuy: bool, qty: float, price: float, userTag: str)
        +on_position(context: HftContext, stdCode: str, isLong: bool, prevol: float, preavail: float, newvol: float, newavail: float)
        +on_session_begin(context: HftContext, curTDate: int)
        +on_session_end(context: HftContext, curTDate: int)
        +on_backtest_end(context: HftContext)
    }
    
    class BaseSelStrategy {
        +__init__(name: str)
        +name() str
        +on_init(context: SelContext)
        +on_calculate(context: SelContext)
        +on_tick(context: SelContext, stdCode: str, newTick: dict)
        +on_bar(context: SelContext, stdCode: str, period: str, newBar: dict)
        +on_session_begin(context: SelContext, curTDate: int)
        +on_session_end(context: SelContext, curTDate: int)
        +on_backtest_end(context: SelContext)
    }
```

Sources: [wtpy/StrategyDefs.py:3-426]()

## Context Interfaces

Strategies interact with the trading system through context objects. Each strategy type has its own context class:

1. `CtaContext` - For CTA strategies
2. `HftContext` - For HFT strategies 
3. `SelContext` - For SEL strategies

These context objects provide methods for:
- Accessing market data (historical and real-time)
- Placing and managing orders
- Retrieving position information
- Managing strategy state

```mermaid
classDiagram
    class CtaContext {
        +stra_get_bars(stdCode: str, period: str, count: int, isMain: bool) WtNpKline
        +stra_get_ticks(stdCode: str, count: int) WtNpTicks
        +stra_get_position(stdCode: str, bonlyvalid: bool, usertag: str) float
        +stra_set_position(stdCode: str, qty: float, usertag: str, limitprice: float, stopprice: float)
        +stra_enter_long(stdCode: str, qty: float, usertag: str, limitprice: float, stopprice: float)
        +stra_exit_long(stdCode: str, qty: float, usertag: str, limitprice: float, stopprice: float)
        +stra_enter_short(stdCode: str, qty: float, usertag: str, limitprice: float, stopprice: float)
        +stra_exit_short(stdCode: str, qty: float, usertag: str, limitprice: float, stopprice: float)
        +stra_get_price(stdCode: str) float
        +stra_get_all_position() dict
        +stra_get_fund_data(flag: int) float
        +stra_log_text(message: str, level: int)
        +user_save_data(key: str, val)
        +user_load_data(key: str, defVal, vType)
    }
    
    class HftContext {
        +stra_get_bars(stdCode: str, period: str, count: int) WtNpKline
        +stra_get_ticks(stdCode: str, count: int) WtNpTicks
        +stra_get_position(stdCode: str, bonlyvalid: bool) float
        +stra_get_order_queue(stdCode: str, count: int) WtNpOrdQueues
        +stra_get_order_detail(stdCode: str, count: int) WtNpOrdDetails
        +stra_get_transaction(stdCode: str, count: int) WtNpTransactions
        +stra_buy(stdCode: str, price: float, qty: float, usertag: str, flag: int) str
        +stra_sell(stdCode: str, price: float, qty: float, usertag: str, flag: int) str
        +stra_cancel(localid: int) bool
        +stra_cancel_all(stdCode: str, isBuy: bool) bool
        +stra_get_undone(stdCode: str) float
        +stra_log_text(message: str, level: int)
        +user_save_data(key: str, val)
        +user_load_data(key: str, defVal, vType)
    }
    
    class SelContext {
        +stra_get_bars(stdCode: str, period: str, count: int) WtNpKline
        +stra_get_ticks(stdCode: str, count: int) WtNpTicks
        +stra_get_position(stdCode: str, bonlyvalid: bool, usertag: str) float
        +stra_set_position(stdCode: str, qty: float, usertag: str)
        +stra_get_price(stdCode: str) float
        +stra_get_all_position() dict
        +stra_get_fund_data(flag: int) float
        +stra_log_text(message: str, level: int)
        +user_save_data(key: str, val)
        +user_load_data(key: str, defVal, vType)
    }
```

Sources: [wtpy/CtaContext.py:8-566](), [wtpy/HftContext.py:6-391](), [wtpy/SelContext.py:5-566]()

## Required Callback Methods

Each strategy type requires implementing specific callback methods. Here are the most important ones:

### Common Callbacks for All Strategy Types

- `on_init(context)`: Called when the strategy is first initialized
- `on_session_begin(context, curTDate)`: Called at the beginning of a trading session
- `on_session_end(context, curTDate)`: Called at the end of a trading session
- `on_backtest_end(context)`: Called at the end of a backtest (only in backtest mode)

### CTA and SEL Strategy Specific Callbacks

- `on_calculate(context)`: Core method that executes trading logic, usually triggered by bar closures
- `on_bar(context, stdCode, period, newBar)`: Called when a new bar is formed
- `on_tick(context, stdCode, newTick)`: Called when a new tick arrives

### HFT Strategy Specific Callbacks

- `on_tick(context, stdCode, newTick)`: Called when a new tick arrives
- `on_order_queue(context, stdCode, newOrdQue)`: Called when order queue data arrives
- `on_order_detail(context, stdCode, newOrdDtl)`: Called when order detail data arrives
- `on_transaction(context, stdCode, newTrans)`: Called when transaction data arrives
- `on_channel_ready(context)`: Called when the trading channel is ready
- `on_channel_lost(context)`: Called when the trading channel is lost
- `on_entrust(context, localid, stdCode, bSucc, msg, userTag)`: Called after an order is placed
- `on_order(context, localid, stdCode, isBuy, totalQty, leftQty, price, isCanceled, userTag)`: Called when an order status changes
- `on_trade(context, localid, stdCode, isBuy, qty, price, userTag)`: Called when a trade is executed

Sources: [wtpy/StrategyDefs.py:16-426]()

## Data Access Methods

The context objects provide various methods to access market data:

### Bar Data

```python
# Prepare historical bars (typically called in on_init)
context.stra_prepare_bars(stdCode="SHFE.rb.HOT", period="m5", count=100)

# Get historical bars (returns a WtNpKline object)
bars = context.stra_get_bars(stdCode="SHFE.rb.HOT", period="m5", count=100)

# Access bar data components
opens = bars.opens    # Open prices as numpy array
highs = bars.highs    # High prices as numpy array
lows = bars.lows      # Low prices as numpy array
closes = bars.closes  # Close prices as numpy array
volumes = bars.volumes  # Volume as numpy array
```

### Tick Data

```python
# Subscribe to tick data (typically called in on_init)
context.stra_sub_ticks(stdCode="SHFE.rb.HOT")

# Get historical ticks (returns a WtNpTicks object)
ticks = context.stra_get_ticks(stdCode="SHFE.rb.HOT", count=50)
```

### HFT-Specific Data

```python
# Get order queue data
ord_queues = context.stra_get_order_queue(stdCode="SHFE.rb.HOT", count=10)

# Get order detail data
ord_details = context.stra_get_order_detail(stdCode="SHFE.rb.HOT", count=20)

# Get transaction data
transactions = context.stra_get_transaction(stdCode="SHFE.rb.HOT", count=30)
```

Sources: [wtpy/CtaContext.py:246-278](), [wtpy/HftContext.py:180-246](), [wtpy/SelContext.py:222-266]()

## Order Placement Methods

Different strategy types have different order placement methods:

### CTA Strategy Order Methods

```python
# Enter long position
context.stra_enter_long(stdCode="SHFE.rb.HOT", qty=1, usertag="open_long")

# Exit long position
context.stra_exit_long(stdCode="SHFE.rb.HOT", qty=1, usertag="close_long")

# Enter short position
context.stra_enter_short(stdCode="SHFE.rb.HOT", qty=1, usertag="open_short")

# Exit short position
context.stra_exit_short(stdCode="SHFE.rb.HOT", qty=1, usertag="close_short")

# Set position to a target quantity (positive for long, negative for short)
context.stra_set_position(stdCode="SHFE.rb.HOT", qty=1, usertag="set_position")
```

### HFT Strategy Order Methods

```python
# Place a buy order
ord_id = context.stra_buy(stdCode="SHFE.rb.HOT", price=4500.0, qty=1, usertag="buy", flag=0)

# Place a sell order
ord_id = context.stra_sell(stdCode="SHFE.rb.HOT", price=4505.0, qty=1, usertag="sell", flag=0)

# Cancel a specific order
context.stra_cancel(localid=ord_id)

# Cancel all buy or sell orders for a contract
context.stra_cancel_all(stdCode="SHFE.rb.HOT", isBuy=True)  # Cancel all buy orders
```

### SEL Strategy Order Methods

```python
# Set position for a stock
context.stra_set_position(stdCode="SSE.600000", qty=100, usertag="set_position")
```

Sources: [wtpy/CtaContext.py:319-366](), [wtpy/HftContext.py:335-366](), [wtpy/SelContext.py:320-330]()

## Strategy Registration and Execution Flow

The following diagram illustrates the flow of strategy registration and execution:

```mermaid
sequenceDiagram
    participant User
    participant Engine as "WtEngine/WtBtEngine"
    participant Strategy
    participant Context as "CtaContext/HftContext/SelContext"
    participant Wrapper as "WtWrapper/WtBtWrapper"
    
    User->>Engine: Create strategy instance
    User->>Engine: add_cta_strategy(strategy) / set_cta_strategy(strategy)
    User->>Engine: run() / run_backtest()
    Engine->>Strategy: on_init(context)
    Strategy->>Context: stra_prepare_bars(...)
    Strategy->>Context: stra_sub_bar_events(...)
    Context->>Wrapper: cta_get_bars(...) / cta_sub_bar_events(...)
    
    Note over User,Wrapper: Trading Session Begins
    Wrapper->>Context: on_session_begin(date)
    Context->>Strategy: on_session_begin(context, date)
    
    Note over User,Wrapper: Data Processing Loop
    
    loop For each market event
        alt New Tick
            Wrapper->>Context: on_tick(stdCode, tick)
            Context->>Strategy: on_tick(context, stdCode, tick)
        else New Bar
            Wrapper->>Context: on_bar(stdCode, period, bar)
            Context->>Strategy: on_bar(context, stdCode, period, bar)
        else Calculation Time
            Wrapper->>Context: on_calculate()
            Context->>Strategy: on_calculate(context)
            Strategy->>Context: stra_get_bars(...)
            Context->>Wrapper: cta_get_bars(...)
            alt Place Orders
                Strategy->>Context: stra_enter_long(...) / stra_set_position(...)
                Context->>Wrapper: cta_enter_long(...) / cta_set_position(...)
            end
        end
    end
    
    Note over User,Wrapper: Trading Session Ends
    Wrapper->>Context: on_session_end(date)
    Context->>Strategy: on_session_end(context, date)
    
    alt Backtesting
        Wrapper->>Context: on_backtest_end()
        Context->>Strategy: on_backtest_end(context)
    end
```

### Registering for Backtesting

```python
from wtpy import WtBtEngine
from MyStrategy import MyCtaStrategy

# Create backtest engine
engine = WtBtEngine()

# Initialize the engine with configuration
engine.init('./config/', 'configbt.yaml')

# Set the backtest period
engine.configBacktest(202101010930, 202112311500)

# Create and register the strategy
strategy = MyCtaStrategy(name='my_cta_strategy')
engine.set_cta_strategy(strategy, slippage=1)

# Run the backtest
engine.run_backtest()
```

### Registering for Live Trading

```python
from wtpy import WtEngine
from MyStrategy import MyCtaStrategy

# Create real-time engine
engine = WtEngine()

# Initialize the engine with configuration
engine.init('./config/', 'config.yaml')

# Create and register the strategy
strategy = MyCtaStrategy(name='my_cta_strategy')
engine.add_cta_strategy(strategy)

# Run the engine
engine.run()
```

Sources: [wtpy/WtBtEngine.py:371-407](), [wtpy/WtEngine.py:387-403]()

## Example Strategy Implementation

Below is an example of a simple CTA strategy implementation:

```python
from wtpy import BaseCtaStrategy, CtaContext

class SimpleMaStrategy(BaseCtaStrategy):
    def __init__(self, name):
        BaseCtaStrategy.__init__(self, name)
        self.ma_period = 20
        
    def on_init(self, context:CtaContext):
        """
        Called when the strategy is initialized
        """
        # Subscribe to bar events
        context.stra_sub_bar_events("SHFE.rb.HOT", "m5")
        
        # Prepare historical bar data
        context.stra_prepare_bars("SHFE.rb.HOT", "m5", self.ma_period + 1)
        
        context.stra_log_text("Strategy initialized")
        
    def on_calculate(self, context:CtaContext):
        """
        Called when it's time to calculate strategy signals
        """
        # Get historical bar data
        bars = context.stra_get_bars("SHFE.rb.HOT", "m5", self.ma_period + 1)
        if bars is None or len(bars) < self.ma_period + 1:
            context.stra_log_text("Not enough bars")
            return
            
        # Calculate simple moving average
        closes = bars.closes
        ma = closes[:-1].sum() / self.ma_period
        
        # Get current position
        pos = context.stra_get_position("SHFE.rb.HOT")
        
        # Trading logic
        if closes[-1] > ma and pos <= 0:
            # Price is above MA and no long position, go long
            context.stra_enter_long("SHFE.rb.HOT", 1, "enter_long")
            context.stra_log_text(f"Long entry at {closes[-1]}, MA: {ma}")
        elif closes[-1] < ma and pos >= 0:
            # Price is below MA and no short position, go short
            context.stra_enter_short("SHFE.rb.HOT", 1, "enter_short")
            context.stra_log_text(f"Short entry at {closes[-1]}, MA: {ma}")
```

Sources: [wtpy/StrategyDefs.py:3-99](), [wtpy/CtaContext.py:8-567]()

## Other Strategy Features

### User Data Persistence

The context objects provide methods to save and load strategy-specific data:

```python
# Save user data
context.user_save_data("my_param", 100)

# Load user data
value = context.user_load_data("my_param", 0, int)  # Default 0, convert to int
```

Sources: [wtpy/CtaContext.py:402-421](), [wtpy/HftContext.py:276-295](), [wtpy/SelContext.py:374-393]()

### Strategy Performance Monitoring

The context provides methods to log information and check performance metrics:

```python
# Log message
context.stra_log_text("Position opened", level=1)  # Level: 0-debug, 1-info, 2-warn, 3-error

# Get fund data
equity = context.stra_get_fund_data(0)  # 0-dynamic equity, 1-realized PnL, 2-unrealized PnL, 3-fees
```

Sources: [wtpy/CtaContext.py:170-214](), [wtpy/HftContext.py:132-166](), [wtpy/SelContext.py:146-190]()

---

# Page: Backtesting

# Backtesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/cta_fut_bt/runBT.py](demos/cta_fut_bt/runBT.py)
- [demos/test_btsnooper/testBtSnopper.py](demos/test_btsnooper/testBtSnopper.py)
- [demos/test_datahelper/testDtHelper.py](demos/test_datahelper/testDtHelper.py)
- [demos/test_hotpicker/testHots.py](demos/test_hotpicker/testHots.py)
- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)

</details>



This page provides a comprehensive guide to the backtesting capabilities of the wtpy (WonderTrader Python Framework). Backtesting is a critical component that allows users to test trading strategies against historical market data to evaluate their performance before deploying them in real trading environments. For information about live trading, see [Engine Layer](#3.1), and for strategy development, see [Strategy Development](#4).

## 1. Overview of Backtesting in wtpy

The wtpy backtesting system provides a robust framework for simulating trading strategies against historical market data. It supports multiple strategy types including CTA (Commodity Trading Advisor), HFT (High-Frequency Trading), and SEL (Stock Selection) strategies. The system offers high-performance backtesting through its C++ core while providing a user-friendly Python interface.

Key features of the wtpy backtesting system include:
- Support for multiple strategy types
- High-performance data handling
- Realistic transaction simulation with customizable slippage
- Comprehensive performance analysis
- Step-by-step execution mode for debugging
- Multi-timeframe data support
- Tick-level or bar-level backtesting

Sources: [wtpy/WtBtEngine.py:22-47](), [demos/cta_fut_bt/runBT.py:29-40]()

## 2. Backtesting Architecture

The backtesting system in wtpy follows a layered architecture that integrates Python interfaces with high-performance C++ components. This design enables efficient backtesting while maintaining ease of use.

```mermaid
graph TD
    User["User Application"] --> |"uses"| WtBtEngine["WtBtEngine"]
    WtBtEngine --> |"wraps"| WtBtWrapper["WtBtWrapper"]
    WtBtWrapper --> |"communicates with"| CPPCore["C++ Core (WtBtPorter)"]
    
    WtBtEngine --> |"creates"| Context["Strategy Context<br/>(CtaContext/HftContext/SelContext)"]
    Context --> |"executes"| Strategy["User Strategy<br/>(BaseCtaStrategy/BaseHftStrategy/BaseSelStrategy)"]
    
    WtBtEngine --> |"configures"| DataStorage["Data Storage<br/>(CSV/Binary)"]
    CPPCore --> |"reads from"| DataStorage
    
    WtBtEngine --> |"outputs to"| ResultsDir["Outputs Directory"]
    ResultsDir --> |"analyzed by"| Analyst["WtBtAnalyst"]
```

This architecture enables:
1. **Clear Separation of Concerns**: Python handles user interfaces and strategy logic, while C++ handles performance-critical operations
2. **High Performance**: Core backtesting operations run in optimized C++ code
3. **Flexibility**: Users can implement strategies in Python while benefiting from C++ performance

Sources: [wtpy/WtBtEngine.py:22-47](), [wtpy/wrapper/WtBtWrapper.py:14-30]()

## 3. Key Components

### 3.1 WtBtEngine

`WtBtEngine` is the central control class for backtesting in wtpy. It coordinates all aspects of the backtesting process:

- Initializing the backtesting environment
- Loading and managing configuration
- Managing data and strategies
- Controlling the backtesting process
- Providing access to product, contract, and session information

```mermaid
classDiagram
    class WtBtEngine {
        +init(folder, cfgfile)
        +configBacktest(stime, etime)
        +configBTStorage(mode, path)
        +set_cta_strategy(strategy)
        +set_hft_strategy(strategy)
        +set_sel_strategy(strategy)
        +run_backtest(bAsync, bNeedDump)
        +cta_step(remark)
        +stop_backtest()
        +release_backtest()
    }
    
    class BaseCtaStrategy {
        +on_init(context)
        +on_calculate(context)
        +on_tick(context, stdCode, newTick)
        +on_bar(context, stdCode, period, newBar)
    }
    
    class CtaContext {
        +stra_get_bars(stdCode, period, count)
        +stra_get_ticks(stdCode, count)
        +stra_enter_long(stdCode, qty)
        +stra_exit_long(stdCode, qty)
        +stra_set_position(stdCode, qty)
    }
    
    WtBtEngine --> CtaContext: creates
    BaseCtaStrategy --> CtaContext: uses
```

The `WtBtEngine` is a singleton class that manages the entire backtesting process. It initializes the C++ environment, loads configuration, and provides the interface for strategy execution.

Sources: [wtpy/WtBtEngine.py:22-472]()

### 3.2 WtBtWrapper

`WtBtWrapper` is the interface between the Python layer and the C++ core. It wraps the C++ functions and provides Python-friendly methods. Key functionalities include:

- Loading historical data
- Executing strategy calculations
- Processing order operations
- Managing callbacks between C++ and Python

The wrapper handles all the low-level communication with the C++ libraries, including memory management and data conversion.

Sources: [wtpy/wrapper/WtBtWrapper.py:14-991]()

### 3.3 Strategy Contexts

Strategy contexts provide the execution environment for strategies during backtesting. There are three types of contexts:

1. **CtaContext**: For CTA (Commodity Trading Advisor) strategies
2. **HftContext**: For HFT (High-Frequency Trading) strategies
3. **SelContext**: For SEL (Stock Selection) strategies

Each context type provides specialized methods for its strategy type. For example, CtaContext includes methods for position management and market data access tailored for CTA strategies.

```mermaid
graph TD
    subgraph "Strategy Contexts"
        CtaContext["CtaContext<br/>(CTA Strategies)"]
        HftContext["HftContext<br/>(HFT Strategies)"]
        SelContext["SelContext<br/>(SEL Strategies)"]
    end
    
    subgraph "Strategy Base Classes"
        BaseCtaStrategy["BaseCtaStrategy"]
        BaseHftStrategy["BaseHftStrategy"]
        BaseSelStrategy["BaseSelStrategy"]
    end
    
    subgraph "Engine & Wrapper"
        WtBtEngine["WtBtEngine"]
        WtBtWrapper["WtBtWrapper"]
    end
    
    BaseCtaStrategy --> CtaContext: "implements callbacks for"
    BaseHftStrategy --> HftContext: "implements callbacks for"
    BaseSelStrategy --> SelContext: "implements callbacks for"
    
    WtBtEngine --> CtaContext: "creates"
    WtBtEngine --> HftContext: "creates"
    WtBtEngine --> SelContext: "creates"
    
    CtaContext --> WtBtWrapper: "calls methods on"
    HftContext --> WtBtWrapper: "calls methods on"
    SelContext --> WtBtWrapper: "calls methods on"
```

Sources: [wtpy/CtaContext.py:8-567](), [wtpy/HftContext.py:6-380](), [wtpy/SelContext.py:5-339]()

### 3.4 Strategy Base Classes

The backtesting system supports three types of strategy base classes:

1. **BaseCtaStrategy**: Base class for CTA strategies
2. **BaseHftStrategy**: Base class for HFT strategies
3. **BaseSelStrategy**: Base class for SEL strategies

These base classes define the callback interfaces that strategies must implement, such as `on_init()`, `on_tick()`, `on_bar()`, and `on_calculate()`.

User strategies inherit from these base classes and implement the required methods to define their trading logic.

Sources: [wtpy/StrategyDefs.py:3-341]()

## 4. Backtesting Data Flow

The data flow in the backtesting system involves several steps from configuration to results analysis:

```mermaid
flowchart LR
    subgraph "Configuration"
        Config["Config Files"]
        DataSrc["Historical Data"]
    end
    
    subgraph "Backtesting Engine"
        BTEngine["WtBtEngine"]
        Wrapper["WtBtWrapper"]
        Core["C++ Core"]
        DataProc["Data Processing"]
    end
    
    subgraph "Strategy Execution"
        Context["Strategy Context"]
        Strategy["User Strategy"]
        Orders["Order Simulation"]
    end
    
    subgraph "Results"
        Output["Output Data"]
        Analysis["Performance Analysis"]
    end
    
    Config --> BTEngine
    DataSrc --> DataProc
    BTEngine --> Wrapper
    Wrapper --> Core
    Core --> DataProc
    DataProc --> Context
    Context --> Strategy
    Strategy --> Orders
    Orders --> Output
    Output --> Analysis
```

1. **Configuration**: The system loads configuration settings and historical data
2. **Data Processing**: Historical data is processed and fed to strategies
3. **Strategy Execution**: Strategies receive market data and generate trading signals
4. **Order Simulation**: The engine simulates order execution with configurable slippage
5. **Results**: Trading results are recorded and can be analyzed with built-in or external tools

Sources: [wtpy/WtBtEngine.py:155-202](), [wtpy/wrapper/WtBtWrapper.py:346-361]()

## 5. Setting Up a Backtest

### 5.1 Environment Configuration

To set up a backtest, you first need to create and configure a `WtBtEngine` instance:

```python
from wtpy import WtBtEngine, EngineType

# Create engine for CTA strategies
engine = WtBtEngine(EngineType.ET_CTA)

# Initialize with basic configuration
engine.init(folder='./common/', cfgfile="configbt.yaml")

# Configure backtest time range (format: YYYYMMDDHHNN)
engine.configBacktest(201909100930, 201912011500)

# Configure data storage
engine.configBTStorage(mode="csv", path="./storage/")

# Apply configuration
engine.commitBTConfig()
```

The initialization process loads several configuration files:
- Main configuration file (configbt.yaml/json)
- Contract definitions
- Session templates
- Holiday calendars
- Product information

Sources: [wtpy/WtBtEngine.py:149-202](), [demos/cta_fut_bt/runBT.py:29-40]()

### 5.2 Strategy Setup

After configuring the environment, you need to initialize and add your strategy:

```python
from MyStrategy import MyCtaStrategy

# Create strategy instance
strategy = MyCtaStrategy(name='my_strategy', code="CFFEX.IF.HOT", period="m5")

# Add strategy to engine with optional parameters
engine.set_cta_strategy(strategy, 
                       slippage=1,           # Slippage points
                       isRatioSlp=False,     # Whether slippage is ratio-based
                       hook=False,           # Whether to enable step control
                       persistData=True)     # Whether to persist backtest data
```

Different strategy types require different setup methods:
- `set_cta_strategy()` for CTA strategies
- `set_hft_strategy()` for HFT strategies
- `set_sel_strategy()` for SEL strategies

Sources: [wtpy/WtBtEngine.py:371-407](), [demos/cta_fut_bt/runBT.py:52-65]()

## 6. Running a Backtest

### 6.1 Standard Execution

The most straightforward way to run a backtest is:

```python
# Run backtest synchronously
engine.run_backtest(bAsync=False)

# After backtest completes, release resources
engine.release_backtest()
```

The `run_backtest()` method executes the backtest from the configured start time to the end time, processing all data and strategy callbacks in sequence.

Sources: [wtpy/WtBtEngine.py:410-421](), [demos/cta_fut_bt/runBT.py:67-68]()

### 6.2 Step Execution

For debugging purposes, you can run a backtest in step-by-step mode:

```python
# Start backtest in async mode
engine.run_backtest(bAsync=True)

# Execute one step at a time
while engine.cta_step("step explanation"):
    # Do something after each step if needed
    pass

# Stop and release
engine.stop_backtest()
engine.release_backtest()
```

Step execution allows you to control the backtest progress and examine the strategy state at each step.

Sources: [wtpy/WtBtEngine.py:422-429](), [wtpy/wrapper/WtBtWrapper.py:732-738]()

### 6.3 Backtest Events

During backtest execution, several events trigger corresponding callbacks in your strategy:

1. **Initialization**: `on_init()` is called when the backtest starts
2. **Session Events**: `on_session_begin()` and `on_session_end()` are called at the beginning and end of each trading day
3. **Market Data Events**: `on_tick()` and `on_bar()` are called when new market data arrives
4. **Calculation Events**: `on_calculate()` is called when the main bar period closes
5. **Backtest End**: `on_backtest_end()` is called when the backtest completes

These events allow your strategy to react to market data and manage trading decisions.

Sources: [wtpy/WtBtEngine.py:448-466](), [wtpy/wrapper/WtBtWrapper.py:107-150]()

## 7. Data Management in Backtesting

### 7.1 Data Storage Configuration

The backtesting system supports multiple data storage modes:

```python
# CSV storage mode
engine.configBTStorage(mode="csv", path="./storage/")

# WonderTrader binary storage mode
engine.configBTStorage(mode="wtp", path="./wtpdata/")

# Custom storage configuration
storage_cfg = {
    "path": "./data/",
    "type": "custom",
    "module": "MyDataModule"
}
engine.configBTStorage(mode="custom", storage=storage_cfg)
```

The most common storage modes are:
- `csv`: Simple CSV files, easier for beginners
- `wtp`: WonderTrader binary format, better performance for large datasets

Sources: [wtpy/WtBtEngine.py:192-205]()

### 7.2 Data Access in Strategies

Within a strategy, you can access historical data through the context object:

```python
def on_init(self, context):
    # Prepare and load historical bars
    context.stra_prepare_bars(stdCode="CFFEX.IF.HOT", period="m5", count=50)
    
    # Get bars for analysis
    bars = context.stra_get_bars(stdCode="CFFEX.IF.HOT", period="m5", count=20)
    
    # Access individual values
    closes = bars.closes    # Numpy array of close prices
    highs = bars.highs      # Numpy array of high prices
    volumes = bars.volumes  # Numpy array of volumes
```

The backtesting system provides efficient numpy-based data structures for market data:
- `WtNpKline`: For bar/candle data
- `WtNpTicks`: For tick data

Sources: [wtpy/CtaContext.py:246-292](), [wtpy/WtDataDefs.py:36-138]()

### 7.3 Extended Data Loaders

For custom data sources, you can implement an extended data loader:

```python
from wtpy.ExtModuleDefs import BaseExtDataLoader

class MyDataLoader(BaseExtDataLoader):
    def load_raw_his_bars(self, stdCode, period, callback):
        # Implement custom loading logic
        pass
        
    def load_final_his_bars(self, stdCode, period, callback):
        # Implement custom loading logic
        pass

# Register the loader with the engine
loader = MyDataLoader()
engine.set_extended_data_loader(loader)
```

Extended data loaders allow integration with custom data sources beyond the standard CSV and binary formats.

Sources: [wtpy/WtBtEngine.py:264-277](), [wtpy/wrapper/WtBtWrapper.py:467-476]()

## 8. Backtest Analysis

### 8.1 Built-in Analysis Tools

The wtpy framework includes a built-in backtest analysis tool called `WtBtAnalyst`:

```python
from wtpy.apps import WtBtAnalyst

# Create analyst instance
analyst = WtBtAnalyst()

# Add strategy to analyze
analyst.add_strategy("strategy_name", 
                    folder="./outputs_bt/", 
                    init_capital=500000, 
                    rf=0.02,  # Risk-free rate 
                    annual_trading_days=240)

# Run analysis
analyst.run_new()
```

The analyst generates performance metrics such as:
- Total returns and annualized returns
- Maximum drawdown
- Sharpe ratio
- Win rate and profit/loss ratio
- Monthly/yearly performance breakdown

Sources: [demos/cta_fut_bt/runBT.py:71-76]()

### 8.2 External Analysis Integration

You can also export backtest results for analysis with external tools like `pyfolio`:

```python
import pyfolio as pf
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt

# Read backtest results
df = pd.read_csv("./outputs_bt/strategy_name/funds.csv")
df['date'] = df['date'].apply(lambda x: datetime.strptime(str(x), '%Y%m%d'))
df = df.set_index(df["date"])

# Convert to returns
initial_capital = 500000
equity = df['dynbalance'] + initial_capital
returns = equity.pct_change().fillna(0).tz_localize('UTC')

# Analyze with pyfolio
pf.create_full_tear_sheet(returns)
plt.show()
```

This flexibility allows you to leverage specialized financial analysis libraries for advanced performance evaluation.

Sources: [demos/cta_fut_bt/runBT.py:8-27](), [demos/cta_fut_bt/runBT.py:78-79]()

## 9. Advanced Features

### 9.1 Web-based Backtesting Monitor

The `WtBtSnooper` provides a web-based monitoring tool for backtest analysis:

```python
from wtpy.monitor import WtBtSnooper
from wtpy import WtDtServo

# Set up data service
dtServo = WtDtServo()
dtServo.setBasefiles(folder="./common/")
dtServo.setStorage(path='./storage/')

# Create and run snooper
snooper = WtBtSnooper(dtServo)
snooper.run_as_server(port=8081, host="0.0.0.0")
```

After starting the server, you can access the web interface at `http://localhost:8081/backtest/backtest.html`.

Sources: [demos/test_btsnooper/testBtSnopper.py:1-19]()

### 9.2 Hot Contract Selection

For futures trading, wtpy includes tools for managing hot contracts (most actively traded contracts):

```python
from wtpy.apps import WtHotPicker, WtCacheMonExchg

# Set up exchange data cache
cacher = WtCacheMonExchg()  

# Create hot contract picker
picker = WtHotPicker(hotFile="hots.json", secFile="seconds.json")
picker.set_cacher(cacher)

# Rebuild hot contract rules
picker.execute_rebuild(start_date, end_date)
```

Hot contract rules help maintain continuous contracts for backtesting futures strategies.

Sources: [demos/test_hotpicker/testHots.py:17-35]()

## 10. Conclusion

The wtpy backtesting system provides a powerful environment for testing and analyzing trading strategies. Its hybrid Python/C++ architecture offers both performance and usability, making it suitable for various strategy types and complexities.

Key advantages of the wtpy backtesting system include:
- High performance through C++ core components
- Flexibility through Python strategy implementation
- Comprehensive configuration options
- Rich data access capabilities
- Detailed performance analysis
- Debugging tools like step execution

By following the setup and configuration guidelines outlined in this document, users can effectively implement, test, and optimize their trading strategies using the wtpy framework.

---

# Page: Backtesting Engine

# Backtesting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/cta_fut_bt/runBT.py](demos/cta_fut_bt/runBT.py)
- [demos/test_btsnooper/testBtSnopper.py](demos/test_btsnooper/testBtSnopper.py)
- [demos/test_datahelper/testDtHelper.py](demos/test_datahelper/testDtHelper.py)
- [demos/test_hotpicker/testHots.py](demos/test_hotpicker/testHots.py)
- [wtpy/CtaContext.py](wtpy/CtaContext.py)
- [wtpy/HftContext.py](wtpy/HftContext.py)
- [wtpy/SelContext.py](wtpy/SelContext.py)
- [wtpy/StrategyDefs.py](wtpy/StrategyDefs.py)
- [wtpy/WtBtEngine.py](wtpy/WtBtEngine.py)
- [wtpy/WtCoreDefs.py](wtpy/WtCoreDefs.py)
- [wtpy/WtDataDefs.py](wtpy/WtDataDefs.py)
- [wtpy/WtEngine.py](wtpy/WtEngine.py)
- [wtpy/wrapper/WtBtWrapper.py](wtpy/wrapper/WtBtWrapper.py)
- [wtpy/wrapper/WtWrapper.py](wtpy/wrapper/WtWrapper.py)
- [wtpy/wrapper/linux/libWtBtPorter.so](wtpy/wrapper/linux/libWtBtPorter.so)
- [wtpy/wrapper/linux/libWtDtPorter.so](wtpy/wrapper/linux/libWtDtPorter.so)
- [wtpy/wrapper/linux/libWtExecMon.so](wtpy/wrapper/linux/libWtExecMon.so)
- [wtpy/wrapper/linux/libWtPorter.so](wtpy/wrapper/linux/libWtPorter.so)
- [wtpy/wrapper/x64/WtBtPorter.dll](wtpy/wrapper/x64/WtBtPorter.dll)
- [wtpy/wrapper/x64/WtDtPorter.dll](wtpy/wrapper/x64/WtDtPorter.dll)
- [wtpy/wrapper/x64/WtExecMon.dll](wtpy/wrapper/x64/WtExecMon.dll)
- [wtpy/wrapper/x64/WtPorter.dll](wtpy/wrapper/x64/WtPorter.dll)
- [wtpy/wrapper/x86/WtBtPorter.dll](wtpy/wrapper/x86/WtBtPorter.dll)
- [wtpy/wrapper/x86/WtDtPorter.dll](wtpy/wrapper/x86/WtDtPorter.dll)
- [wtpy/wrapper/x86/WtExecMon.dll](wtpy/wrapper/x86/WtExecMon.dll)
- [wtpy/wrapper/x86/WtPorter.dll](wtpy/wrapper/x86/WtPorter.dll)

</details>



The Backtesting Engine is a core component of the WonderTrader Python framework (wtpy) that provides comprehensive functionality for simulating trading strategies using historical market data. It supports multiple strategy types including CTA (Commodity Trading Advisor), HFT (High-Frequency Trading), and SEL (Stock Selection) strategies.

This document details the architecture, configuration, and usage of the WtBtEngine, which serves as the main entry point for all backtesting operations. For information about live trading, see the Engine Layer [3.1].

## 1. Architecture Overview

The Backtesting Engine is designed with a layered architecture that separates user-defined strategies from the underlying simulation engine.

```mermaid
flowchart TB
    subgraph "User Code"
        UStrat["User Strategies<br>BaseCtaStrategy/BaseHftStrategy/BaseSelStrategy"]
    end
    
    subgraph "Backtesting Framework"
        WtBtEngine["WtBtEngine<br>Backtesting coordination"]
        Contexts["Strategy Contexts<br>CtaContext/HftContext/SelContext"]
        WtBtWrapper["WtBtWrapper<br>C++ Interface Layer"]
        
        UStrat --> Contexts
        Contexts --> WtBtEngine
        WtBtEngine --> WtBtWrapper
    end
    
    subgraph "C++ Core Libraries"
        WtBtPorter["WtBtPorter<br>C++ Backtesting Engine"]
        WtBtWrapper --> WtBtPorter
    end
    
    subgraph "Data Management"
        DataFiles["Historical Data Files<br>CSV or Binary format"]
        ContractInfo["Contract/Product Information"]
        SessionInfo["Trading Session Information"]
        
        WtBtEngine --> DataFiles
        WtBtEngine --> ContractInfo
        WtBtEngine --> SessionInfo
    end
```

Sources: [wtpy/WtBtEngine.py:22-63](), [wtpy/wrapper/WtBtWrapper.py:15-48]()

### 1.1 Key Components

The backtesting system consists of several key components that work together to provide a complete backtesting environment:

| Component | Description | File |
|-----------|-------------|------|
| WtBtEngine | Main backtesting engine class that coordinates the simulation | wtpy/WtBtEngine.py |
| WtBtWrapper | Python wrapper for the C++ backtesting library | wtpy/wrapper/WtBtWrapper.py |
| CtaContext/HftContext/SelContext | Strategy context classes providing API for strategies | wtpy/CtaContext.py |
| BaseCtaStrategy/BaseHftStrategy/BaseSelStrategy | Base classes for user strategies | wtpy/StrategyDefs.py |
| WtBtPorter | C++ dynamic library for backtesting (platform-specific) | wtpy/wrapper/x64/WtBtPorter.dll, etc. |

Sources: [wtpy/WtBtEngine.py:22-63](), [wtpy/CtaContext.py:8-22]()

## 2. Engine Initialization and Configuration

### 2.1 Engine Initialization

The Backtesting Engine is initialized by creating an instance of `WtBtEngine` with the appropriate strategy type:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Engine as "WtBtEngine"
    participant Wrapper as "WtBtWrapper"
    participant Core as "WtBtPorter Library"
    
    User->>Engine: "Create WtBtEngine(eType=EngineType.ET_CTA)"
    Engine->>Wrapper: "Create WtBtWrapper"
    Engine->>Wrapper: "initialize_cta(logCfg, isFile, outDir)"
    Wrapper->>Core: "Load dll/so based on platform"
    Wrapper->>Core: "Configure native callbacks"
    Wrapper->>Core: "init_backtest()"
    Wrapper-->>Engine: "Return initialized wrapper"
    Engine-->>User: "Return initialized engine"
```

Sources: [wtpy/WtBtEngine.py:25-55](), [wtpy/wrapper/WtBtWrapper.py:28-47]()

### 2.2 Configuration Methods

The `WtBtEngine` provides several methods for configuration:

| Method | Description |
|--------|-------------|
| init() | Initialize with configuration files |
| init_with_config() | Initialize with configuration dictionary |
| configBacktest() | Set backtest time range |
| configBTStorage() | Configure data storage |
| configMocker() | Set simulation mode |
| commitBTConfig() | Commit configuration to the engine |

Example configuration workflow:

```mermaid
flowchart LR
    subgraph "Configuration Steps"
        direction TB
        Init["Engine<br>Initialization"]
        BaseData["Load Base Data<br>Contracts, Sessions, etc."]
        Period["Set Backtest<br>Period"]
        Storage["Configure<br>Data Storage"]
        Commit["Commit<br>Configuration"]
        Run["Run<br>Backtest"]
        
        Init --> BaseData
        BaseData --> Period
        Period --> Storage
        Storage --> Commit
        Commit --> Run
    end
```

Sources: [wtpy/WtBtEngine.py:100-204](), [wtpy/WtBtEngine.py:279-301]()

## 3. Data Management

The backtesting engine requires several types of data to operate:

1. **Historical market data** (bars, ticks) for simulating market conditions
2. **Product/Contract definitions** for instrument specifications
3. **Trading session information** for time-based simulations

### 3.1 Data Sources and Formats

The engine supports multiple data source formats:

```mermaid
flowchart LR
    subgraph "Data Sources"
        CSV["CSV Files"] 
        DSB["Binary DSB Format"]
        Custom["Custom Data Loader"]
    end
    
    subgraph "Core Data Types"
        Bars["K-line Bars<br>(OHLCV data)"]
        Ticks["Tick Data<br>(Detailed price/volume)"]
        AdjFactors["Adjustment Factors<br>(For stocks)"]
    end
    
    CSV --> Bars
    CSV --> Ticks
    DSB --> Bars
    DSB --> Ticks
    Custom --> Bars
    Custom --> Ticks
    Custom --> AdjFactors
    
    Bars --> Engine["WtBtEngine"]
    Ticks --> Engine
    AdjFactors --> Engine
```

Sources: [wtpy/WtBtEngine.py:192-211](), [wtpy/WtBtEngine.py:264-277]()

### 3.2 Extended Data Loading

For more complex data requirements, the engine supports custom data loaders:

```python
# Register a custom data loader
loader = MyCustomDataLoader()
engine.set_extended_data_loader(loader)
```

The data loader must implement the `BaseExtDataLoader` interface and provide methods for loading different types of historical data.

Sources: [wtpy/WtBtEngine.py:264-277]()

## 4. Strategy Integration

### 4.1 Strategy Registration

Strategies are registered with the engine through dedicated methods based on the strategy type:

```mermaid
flowchart TB
    subgraph "Strategy Registration"
        CTA["CTA Strategies<br>add_cta_strategy()"]
        HFT["HFT Strategies<br>add_hft_strategy()"]
        SEL["SEL Strategies<br>add_sel_strategy()"]
    end
    
    subgraph "Engine"
        WtBtEngine["WtBtEngine"]
    end
    
    CTA --> WtBtEngine
    HFT --> WtBtEngine
    SEL --> WtBtEngine
    
    subgraph "Strategy Context"
        CtaCtx["CtaContext"]
        HftCtx["HftContext"]
        SelCtx["SelContext"]
    end
    
    WtBtEngine --> CtaCtx
    WtBtEngine --> HftCtx
    WtBtEngine --> SelCtx
```

Sources: [wtpy/WtBtEngine.py:430-464](), [wtpy/WtBtEngine.py:499-546]()

### 4.2 Strategy Context

Each strategy type has a dedicated context class that provides the interface between the strategy and the engine:

| Context Class | Strategy Type | Description |
|---------------|---------------|-------------|
| CtaContext | CTA strategies | For traditional algorithmic trading strategies |
| HftContext | HFT strategies | For high-frequency trading strategies |
| SelContext | SEL strategies | For stock selection strategies |

These context objects provide methods for:
- Data access (bars, ticks)
- Position management (get/set positions)
- Order placement (enter/exit positions)
- Market information (prices, time)

Sources: [wtpy/CtaContext.py:8-22](), [wtpy/CtaContext.py:84-169]()

## 5. Execution Flow

The backtesting execution follows a specific flow of events:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Engine as "WtBtEngine"
    participant Wrapper as "WtBtWrapper"
    participant Core as "WtBtPorter"
    participant Strategy as "User Strategy"
    
    User->>Engine: "run_backtest()"
    Engine->>Wrapper: "commitBTConfig()"
    Engine->>Wrapper: "run_backtest()"
    Wrapper->>Core: "run_backtest()"
    
    Note over Core: Backtest starts

    Core->>Wrapper: "on_engine_event(EVENT_ENGINE_INIT)"
    Wrapper->>Engine: "on_init()"
    Engine->>Strategy: "on_init()"
    
    Note over Core: Data Replay Loop

    Core->>Wrapper: "on_session_event()"
    Wrapper->>Strategy: "on_session_begin/end()"
    
    Core->>Wrapper: "on_tick()"
    Wrapper->>Strategy: "on_tick()"
    
    Core->>Wrapper: "on_bar()"
    Wrapper->>Strategy: "on_bar()"
    
    Core->>Wrapper: "on_calculate()"
    Wrapper->>Strategy: "on_calculate()"
    
    Note over Strategy: Strategy makes trading decisions
    
    Strategy->>Engine: "enter_long/short(), exit_long/short()"
    Engine->>Wrapper: "cta_enter_long/short(), cta_exit_long/short()"
    Wrapper->>Core: "Place simulated orders"
    
    Note over Core: Backtest ends
    
    Core->>Wrapper: "on_engine_event(EVENT_BACKTEST_END)"
    Wrapper->>Engine: "on_backtest_end()"
    Engine->>Strategy: "on_backtest_end()"
```

Sources: [wtpy/WtBtEngine.py:735-742](), [wtpy/wrapper/WtBtWrapper.py:107-118](), [wtpy/CtaContext.py:84-169]()

## 6. Backtest Control Methods

The WtBtEngine provides several methods to control the backtest execution:

| Method | Description |
|--------|-------------|
| run_backtest() | Run the backtest simulation |
| stop_backtest() | Stop an ongoing backtest |
| release_backtest() | Release resources after backtest |
| dump_bars() | Export bar data to CSV |
| dump_trades() | Export trade data |

Sources: [wtpy/WtBtEngine.py:735-742](), [wtpy/WtBtEngine.py:757-824]()

### 6.1 Output and Analysis

After a backtest is complete, the results can be analyzed using:

1. Trade records - Details of each simulated trade
2. Position history - Evolution of positions over time
3. Performance metrics - Various indicators of strategy performance
4. Fund curves - Equity/balance development over time

The engine provides methods to export this data for further analysis.

Sources: [wtpy/WtBtEngine.py:757-824]()

## 7. Common Usage Pattern

A typical usage pattern for the backtesting engine is as follows:

```mermaid
flowchart TB
    subgraph "Initialization Phase"
        Init["Create WtBtEngine"]
        Config["Configure Engine<br>Time period, data sources"]
        RegisterStrat["Register Strategies"]
    end
    
    subgraph "Execution Phase"
        RunBt["Run Backtest"]
        Wait["Wait for Completion"]
    end
    
    subgraph "Analysis Phase"
        ExportData["Export Result Data"]
        AnalyzePerf["Analyze Performance"]
    end
    
    Init --> Config
    Config --> RegisterStrat
    RegisterStrat --> RunBt
    RunBt --> Wait
    Wait --> ExportData
    ExportData --> AnalyzePerf
```

Sources: [wtpy/WtBtEngine.py:430-464](), [wtpy/WtBtEngine.py:735-742]()

## 8. Interaction with Data Services

The backtesting engine interacts with data services through a data loading mechanism:

```mermaid
flowchart TB
    subgraph "Data Loading"
        direction LR
        DataLoader["Extended Data Loader"]
        DataConverter["Data Converter"]
        Storage["Storage Module"]
    end
    
    subgraph "Engine Components"
        WtBtEngine["WtBtEngine"]
        WtBtWrapper["WtBtWrapper"]
    end
    
    DataLoader -- "Historical Data" --> WtBtEngine
    WtBtEngine -- "Register" --> DataLoader
    WtBtEngine -- "Interface" --> WtBtWrapper
    WtBtWrapper -- "Feed Data" --> DataConverter
    DataConverter -- "Store" --> Storage
```

Sources: [wtpy/WtBtEngine.py:264-277](), [wtpy/wrapper/WtBtWrapper.py:467-476]()

## 9. Conclusion

The Backtesting Engine in wtpy provides a comprehensive environment for strategy simulation and testing. It combines the performance of C++ with the ease of use of Python, offering a powerful tool for quantitative traders to develop and evaluate trading strategies.

Key features include:
- Support for multiple strategy types (CTA, HFT, SEL)
- Flexible data input options
- Realistic simulation of market conditions
- Detailed performance analysis
- Cross-platform support

By understanding the architecture and usage patterns of the WtBtEngine, traders can effectively develop, test, and refine their trading strategies before deploying them in live markets.

Sources: [wtpy/WtBtEngine.py:22-63](), [wtpy/wrapper/WtBtWrapper.py:15-48]()

---

# Page: Backtest Analysis

# Backtest Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/apps/WtBtAnalyst.py](wtpy/apps/WtBtAnalyst.py)
- [wtpy/monitor/DataMgr.py](wtpy/monitor/DataMgr.py)
- [wtpy/monitor/EventReceiver.py](wtpy/monitor/EventReceiver.py)
- [wtpy/monitor/PushSvr.py](wtpy/monitor/PushSvr.py)
- [wtpy/monitor/WatchDog.py](wtpy/monitor/WatchDog.py)
- [wtpy/monitor/WtBtMon.py](wtpy/monitor/WtBtMon.py)
- [wtpy/monitor/WtLogger.py](wtpy/monitor/WtLogger.py)
- [wtpy/monitor/WtMonSvr.py](wtpy/monitor/WtMonSvr.py)
- [wtpy/monitor/__init__.py](wtpy/monitor/__init__.py)

</details>



This document covers the backtest analysis component of the wtpy framework, which processes and analyzes strategy backtest results to evaluate performance. For information about running backtests, see [Backtesting Engine](#5.1).

## 1. Overview

The backtest analysis system evaluates trading strategy performance by calculating key metrics from backtest results. It processes data generated during backtests, such as trades, funds (account balances), signals, and completed trading rounds to generate comprehensive performance reports.

```mermaid
graph TD
    subgraph "Backtest System"
        BtEngine["WtBtEngine"]
        BtWrapper["WtBtWrapper"]
    end

    subgraph "Backtest Analysis"
        BtAnalyst["WtBtAnalyst"]
        Calculate["Calculate Class"]
        AnalysisFuncs["Analysis Functions"]
    end

    subgraph "Monitoring System"
        BtMon["WtBtMon"]
        MonSvr["WtMonSvr"]
        BtEventReceiver["BtEventReceiver"]
    end

    subgraph "Data Sources"
        FundsData["funds.csv"]
        TradesData["trades.csv"] 
        SignalsData["signals.csv"]
        RoundsData["closes.csv"]
    end

    BtEngine --> |"Generates backtest data"| FundsData
    BtEngine --> |"Generates backtest data"| TradesData
    BtEngine --> |"Generates backtest data"| SignalsData
    BtEngine --> |"Generates backtest data"| RoundsData
    
    FundsData --> BtAnalyst
    TradesData --> BtAnalyst
    SignalsData --> BtAnalyst
    RoundsData --> BtAnalyst
    
    BtMon --> |"Retrieves backtest data"| FundsData
    BtMon --> |"Retrieves backtest data"| TradesData
    BtMon --> |"Retrieves backtest data"| SignalsData
    BtMon --> |"Retrieves backtest data"| RoundsData
    
    BtEventReceiver --> |"Notifies about backtest events"| BtMon
    BtMon --> |"Provides data access"| MonSvr
    
    BtAnalyst --> Calculate
    BtAnalyst --> AnalysisFuncs
```

Sources: [wtpy/apps/WtBtAnalyst.py](). [wtpy/monitor/WtBtMon.py](). [wtpy/monitor/WtMonSvr.py]().

## 2. Analysis Components

### 2.1 Calculate Class

The `Calculate` class is the core component for computing performance metrics. It calculates various ratios and metrics based on backtest results.

```mermaid
classDiagram
    class Calculate {
        +ret: array
        +mar: float
        +rf: float
        +trade: int
        +period: int
        +daily_rf: float
        +capital: float
        +ret_day: array
        +trade_day: int
        +profit: array
        +calculate_upside_ratio()
        +sharp_ratio()
        +sortion_ratio()
        +maxDrawdown()
        +maxDrawdown_ratio()
        +maxDrawdown_time()
        +calmar_ratio()
        +sterling_a_ratio()
        +single_largest_maxdrawdown()
        +single_largest_maxdrawdown_value()
        +single_maxdrawdown_time()
        +get_annual_return()
        +monthly_return()
        +monthly_average_return()
        +decay_time()
    }
```

Sources: [wtpy/apps/WtBtAnalyst.py:13-159]()

### 2.2 Analysis Functions

The WtBtAnalyst module also provides standalone functions for specific analysis types:

| Function | Description |
|----------|-------------|
| `continue_trading_analysis` | Analyzes consecutive winning and losing trades |
| `extreme_trading` | Identifies outlier trades that exceed standard deviation thresholds |
| `average_profit` | Analyzes average returns of consecutive trade sequences |
| `time_analysis` | Analyzes time-related aspects of strategy execution |
| `ratio_calculate` | Calculates various performance ratios |
| `performance_summary` | Generates a comprehensive performance report |
| `stat_closes_by_day/month/year` | Provides time-based aggregation of trade results |

Sources: [wtpy/apps/WtBtAnalyst.py:166-896]()

## 3. Performance Metrics

The backtest analysis system calculates the following key performance metrics:

### 3.1 Return Metrics

| Metric | Description | Method |
|--------|-------------|--------|
| Annual Return | Annualized return rate | `get_annual_return()` |
| Monthly Return | Monthly return rate | `monthly_return()` |
| Monthly Average Return | Average monthly return | `monthly_average_return()` |
| Net Profit | Total profit after fees | Performance summary |
| Gross Profit | Sum of winning trades | Performance summary |
| Gross Loss | Sum of losing trades | Performance summary |

### 3.2 Risk Metrics

| Metric | Description | Method |
|--------|-------------|--------|
| Maximum Drawdown | Largest peak-to-trough decline | `maxDrawdown()`, `maxDrawdown_ratio()` |
| Single Largest Loss | Largest single losing trade | `single_largest_maxdrawdown()` |
| Profit Factor | Ratio of gross profits to gross losses | Performance summary |
| Win Rate | Percentage of winning trades | Trade analysis |
| Sharpe Ratio | Risk-adjusted return relative to overall volatility | `sharp_ratio()` |
| Sortino Ratio | Risk-adjusted return relative to downside volatility | `sortion_ratio()` |
| Calmar Ratio | Annual return relative to maximum drawdown | `calmar_ratio()` |
| Sterling Ratio | Annual return relative to average drawdown | `sterling_a_ratio()` |

Sources: [wtpy/apps/WtBtAnalyst.py:455-583]()

## 4. Data Processing Flow

The backtest analysis processes data through a series of steps to generate performance metrics:

```mermaid
flowchart TD
    A["Input Data Files"] --> B["Data Loading"]
    B --> C["Pre-processing"]
    C --> D["Metric Calculation"]
    D --> E1["Return Metrics"]
    D --> E2["Risk Metrics"]
    D --> E3["Trade Analysis"]
    D --> E4["Time Analysis"]
    E1 --> F["Performance Report"]
    E2 --> F
    E3 --> F
    E4 --> F
    
    subgraph "Input Data"
        A
    end
    
    subgraph "Processing"
        B
        C
        D
    end
    
    subgraph "Analysis Categories"
        E1
        E2
        E3
        E4
    end
    
    subgraph "Output"
        F
    end
```

Sources: [wtpy/apps/WtBtAnalyst.py:401-505]()

### 4.1 Data Sources

The analysis system processes the following data files generated during backtests:

| File | Description | Used For |
|------|-------------|----------|
| `funds.csv` | Daily account balance records | Equity curve, drawdown analysis |
| `trades.csv` | Individual trade records | Trade statistics, profit analysis |
| `signals.csv` | Trading signals generated | Signal analysis |
| `closes.csv` | Completed trading rounds | Round-trip analysis, holding period analysis |

Sources: [wtpy/monitor/WtBtMon.py:381-552]()

### 4.2 Temporal Analysis

The system provides time-based aggregation of backtest results:

- **Daily Analysis** (`stat_closes_by_day`): Aggregates trade results by day
- **Monthly Analysis** (`stat_closes_by_month`): Aggregates trade results by month
- **Yearly Analysis** (`stat_closes_by_year`): Aggregates trade results by year

Sources: [wtpy/apps/WtBtAnalyst.py:356-399]()

## 5. Integration with Monitoring System

The backtest analysis system integrates with the monitoring system to provide access to backtest results through a web interface.

```mermaid
sequenceDiagram
    participant User
    participant MonSvr as "WtMonSvr"
    participant BtMon as "WtBtMon"
    participant DataFiles as "Backtest Output Files"
    
    User->>MonSvr: Request backtest analysis
    MonSvr->>BtMon: Get backtest data
    BtMon->>DataFiles: Read backtest files
    DataFiles-->>BtMon: Return data
    BtMon-->>MonSvr: Return processed data
    MonSvr-->>User: Display analysis results
    
    Note over MonSvr,BtMon: API endpoints in WtMonSvr handle backtest data access
```

Sources: [wtpy/monitor/WtMonSvr.py:391-947](), [wtpy/monitor/WtBtMon.py:166-576]()

### 5.1 API Endpoints

The `WtMonSvr` class provides HTTP endpoints for accessing backtest results:

| Endpoint | Description | Path |
|----------|-------------|------|
| `/bt/qrystrabts` | Get list of backtests for a strategy | [wtpy/monitor/WtMonSvr.py:670-713]() |
| `/bt/qrybtfunds` | Get funds data for a backtest | [wtpy/monitor/WtMonSvr.py:855-897]() |
| `/bt/qrybttrds` | Get trades data for a backtest | [wtpy/monitor/WtMonSvr.py:807-851]() |
| `/bt/qrybtrnds` | Get rounds data for a backtest | [wtpy/monitor/WtMonSvr.py:902-946]() |
| `/bt/qrybtsigs` | Get signals data for a backtest | [wtpy/monitor/WtMonSvr.py:718-760]() |

Sources: [wtpy/monitor/WtMonSvr.py:391-946]()

### 5.2 WtBtMon Integration

The `WtBtMon` class manages backtest tasks and provides methods for accessing backtest data:

```mermaid
classDiagram
    class WtBtMon {
        +path: str
        +user_stras: dict
        +user_bts: dict
        +logger: WtLogger
        +dt_servo: WtDtServo
        +get_bt_funds(user, straid, btid)
        +get_bt_trades(user, straid, btid)
        +get_bt_rounds(user, straid, btid)
        +get_bt_signals(user, straid, btid)
        +run_backtest(user, straid, fromtime, endtime, capital, slippage)
    }
    
    class BtTaskSink {
        <<interface>>
        +on_start(user, straid, btid)
        +on_stop(user, straid, btid)
        +on_state(user, straid, btid, statInfo)
        +on_fund(user, straid, btid, fundInfo)
    }
    
    class WtBtTask {
        +user: str
        +straid: str
        +btid: str
        +folder: str
        +logger: WtLogger
        +sink: BtTaskSink
        +run()
        +is_running(pids)
        +on_begin()
        +on_finish()
        +on_state(statInfo)
        +on_fund(fundInfo)
    }
    
    WtBtMon ..|> BtTaskSink
    WtBtTask o-- BtTaskSink
```

Sources: [wtpy/monitor/WtBtMon.py:166-576]()

## 6. Computing Performance Metrics

The `do_trading_analyze` function serves as the main entry point for backtest analysis. It processes trade and fund data to calculate key performance metrics:

```mermaid
flowchart TD
    A["do_trading_analyze()"] --> B["Process trades data"]
    A --> C["Process funds data"]
    B --> D["Calculate basic trade statistics"]
    C --> E["Calculate return metrics"]
    D --> F["Calculate risk metrics"]
    E --> F
    F --> G["Generate performance report"]
    
    subgraph "Trade Statistics"
        H1["Win rate"]
        H2["Profit factor"]
        H3["Average profit per trade"]
        H4["Average win/loss size"]
    end
    
    subgraph "Risk Metrics"
        I1["Maximum drawdown"]
        I2["Sharpe ratio"]
        I3["Sortino ratio"] 
        I4["Calmar ratio"]
    end
    
    D --> H1
    D --> H2
    D --> H3
    D --> H4
    F --> I1
    F --> I2
    F --> I3
    F --> I4
```

Sources: [wtpy/apps/WtBtAnalyst.py:585-644]()

### 6.1 Trading Round Analysis

A trading round represents a complete entry and exit from a position. The system analyzes rounds to calculate metrics such as:

- Average holding period
- Profit per round
- Maximum profit and loss during a round
- Entry and exit efficiency

Sources: [wtpy/apps/WtBtAnalyst.py:683-896]()

## 7. Practical Usage

### 7.1 Accessing Analysis through Web Interface

Backtest analysis results can be accessed through the web console provided by `WtMonSvr`. The console allows users to:

1. View a list of backtests for a strategy
2. Examine performance metrics for a specific backtest
3. View trade, fund, and signal data
4. Analyze performance charts

Sources: [wtpy/monitor/WtMonSvr.py:947-1007]()

### 7.2 Programmatic Access

Analysis can also be performed programmatically by:

1. Loading backtest output files
2. Passing them to the appropriate analysis functions
3. Processing the returned metrics

Example workflow:
1. Load trades data from `trades.csv`
2. Load funds data from `funds.csv`
3. Call `do_trading_analyze(df_closes, df_funds)` to get basic statistics
4. Call specific analysis functions as needed

Sources: [wtpy/apps/WtBtAnalyst.py:585-644]()

## 8. Data Integration Flow

```mermaid
graph TD
    BtEngine["WtBtEngine"] -->|"Writes results to"| ResultFiles["Backtest Result Files"]
    ResultFiles -->|"Read by"| BtMon["WtBtMon"]
    BtMon -->|"Provides data to"| MonSvr["WtMonSvr"]
    MonSvr -->|"Serves data through API"| WebConsole["Web Console"]
    ResultFiles -->|"Analyzed by"| BtAnalyst["WtBtAnalyst"]
    BtAnalyst -->|"Generates"| PerformanceReport["Performance Report"]
    WebConsole -->|"Displays"| PerformanceReport
    
    subgraph "Backtest Result Files"
        Funds["funds.csv"]
        Trades["trades.csv"]
        Signals["signals.csv"]
        Closes["closes.csv"]
    end
```

Sources: [wtpy/monitor/WtBtMon.py:381-552](), [wtpy/apps/WtBtAnalyst.py:356-583]()

## 9. Conclusion

The backtest analysis system provides comprehensive tools for evaluating trading strategy performance. By calculating a wide range of metrics and providing different analytical perspectives, it helps traders make informed decisions about strategy effectiveness and potential improvements.

The integration with the monitoring system allows for convenient access to analysis results through a web interface, making it easy to review and compare different strategies and parameter sets.

---

# Page: Monitoring System

# Monitoring System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/monitor/DataMgr.py](wtpy/monitor/DataMgr.py)
- [wtpy/monitor/EventReceiver.py](wtpy/monitor/EventReceiver.py)
- [wtpy/monitor/PushSvr.py](wtpy/monitor/PushSvr.py)
- [wtpy/monitor/WatchDog.py](wtpy/monitor/WatchDog.py)
- [wtpy/monitor/WtBtMon.py](wtpy/monitor/WtBtMon.py)
- [wtpy/monitor/WtLogger.py](wtpy/monitor/WtLogger.py)
- [wtpy/monitor/WtMonSvr.py](wtpy/monitor/WtMonSvr.py)
- [wtpy/monitor/__init__.py](wtpy/monitor/__init__.py)

</details>



The Monitoring System in wtpy provides a comprehensive framework for monitoring, controlling, and visualizing trading strategies in real-time. It offers a web-based interface to track strategy performance, manage strategy execution, view logs and trading data, and control the lifecycle of trading applications.

For information about backtesting capabilities, see [Backtesting](#5). For details on data management, see [Data Management](#7).

## Overview

The wtpy Monitoring System consists of a web server, WebSocket communication layer, event processing system, and process management components. Together these elements provide:

- Real-time monitoring of running strategies
- Visualization of strategy performance metrics
- User management with role-based access control
- Process management with automatic scheduling
- WebSocket-based push notifications
- REST API for strategy management
- Backtesting monitoring and management

### System Architecture

```mermaid
graph TD
    subgraph "Client Layer"
        WebConsole["Web Console"]
        MobileApp["Mobile App"]
    end
    
    subgraph "WtMonSvr"
        FastAPI["FastAPI Server"]
        WsEndpoint["WebSocket Endpoint"]
        PushSvr["PushServer"]
        MonitorApis["Monitor APIs"]
        BtApis["Backtest APIs"]
        CommApis["Common APIs"]
    end
    
    subgraph "Core Components"
        WatchDog["WatchDog"]
        DataMgr["DataMgr"]
        EventReceiver["EventReceiver"]
        WtBtMon["WtBtMon"]
    end
    
    subgraph "Strategy Processes"
        AppInfo1["AppInfo (Strategy 1)"]
        AppInfo2["AppInfo (Strategy 2)"]
    end
    
    WebConsole -->|HTTP/WebSocket| FastAPI
    MobileApp -->|HTTP/WebSocket| FastAPI
    
    FastAPI --> MonitorApis
    FastAPI --> BtApis
    FastAPI --> CommApis
    FastAPI --> WsEndpoint
    
    WsEndpoint --> PushSvr
    
    MonitorApis --> WatchDog
    MonitorApis --> DataMgr
    BtApis --> WtBtMon
    
    WatchDog --> AppInfo1
    WatchDog --> AppInfo2
    
    AppInfo1 --> EventReceiver
    AppInfo2 --> EventReceiver
    
    EventReceiver --> PushSvr
    WatchDog --> PushSvr
```

Sources: [wtpy/monitor/WtMonSvr.py:304-357](). [wtpy/monitor/WatchDog.py:353-410]()

### Data Flow

```mermaid
sequenceDiagram
    participant Strategy as Trading Strategy
    participant EventRcv as EventReceiver
    participant WatchDog as WatchDog
    participant DataMgr as DataMgr
    participant PushSvr as PushServer
    participant Client as Web Client

    Strategy->>EventRcv: Send order/trade events
    Strategy->>EventRcv: Send log messages
    EventRcv->>WatchDog: Forward events via AppInfo
    WatchDog->>DataMgr: Store event data
    
    Client->>WtMonSvr: Connect WebSocket
    WtMonSvr->>PushSvr: Register client
    
    WatchDog->>PushSvr: Notify of strategy events
    PushSvr->>Client: Send real-time updates
    
    Client->>WtMonSvr: Request historical data
    WtMonSvr->>DataMgr: Query stored data
    WtMonSvr->>Client: Return historical data
```

Sources: [wtpy/monitor/EventReceiver.py:44-90](). [wtpy/monitor/PushSvr.py:9-152]()

## Core Components

### WtMonSvr

`WtMonSvr` is the central component of the monitoring system, providing a FastAPI-based web server with REST API endpoints and WebSocket support. It integrates all other components and serves as the entry point for client applications.

Key functionalities:
- User authentication and session management
- API endpoints for strategy management and monitoring
- Static file serving for web console and mobile interfaces
- Integration with WatchDog for process management
- Support for backtesting via WtBtMon

```python
# Example initialization
from wtpy.monitor import WtMonSvr

monitor = WtMonSvr(static_folder="static/", deploy_dir="/path/to/strategies")
monitor.enable_token(seckey="your_secret_key")  # Enable token-based auth
monitor.run_svr(port=8080)  # Start the server
```

Sources: [wtpy/monitor/WtMonSvr.py:305-359](), [wtpy/monitor/WtMonSvr.py:1011-1142]()

### WatchDog

`WatchDog` manages and monitors strategy processes. It can automatically start, stop, and restart strategies based on schedules or in response to failures.

Key functionalities:
- Process monitoring and status tracking
- Scheduled execution of strategies
- Manual control of strategy processes 
- Event collection from running strategies
- Memory usage monitoring

The `WatchDog` uses `AppInfo` instances to track individual strategy processes.

Sources: [wtpy/monitor/WatchDog.py:353-527](), [wtpy/monitor/WatchDog.py:69-351]()

### DataMgr

`DataMgr` handles data storage and retrieval for the monitoring system. It manages:
- User credentials and permissions
- Strategy group configurations
- Trading data (trades, funds, signals)
- Process monitoring data

It uses an SQLite database for persistent storage and provides caching mechanisms for performance optimization.

Sources: [wtpy/monitor/DataMgr.py:23-628]()

### PushServer

`PushServer` manages WebSocket connections for real-time data pushing to clients. It handles:
- Client connection management
- Message broadcasting
- Group-specific notifications
- Heartbeat management

Sources: [wtpy/monitor/PushSvr.py:9-152]()

### EventReceiver

`EventReceiver` receives events from trading strategies through a message queue. It processes:
- Order events
- Trade events
- Log messages
- General notifications
- Timeout events

The events are collected and forwarded to the appropriate handlers.

Sources: [wtpy/monitor/EventReceiver.py:44-90]()

### WtBtMon

`WtBtMon` provides monitoring and management for backtesting operations. It handles:
- Backtest execution and monitoring
- Backtest result analysis
- Strategy code management
- Performance metric calculation

Sources: [wtpy/monitor/WtBtMon.py:166-737]()

## API Structure

The Monitoring System provides three main categories of APIs:

### Management APIs

Management APIs handle user authentication, strategy group management, and configuration:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/mgr/login` | POST | User login |
| `/mgr/modpwd` | POST | Change user password |
| `/mgr/addgrp` | POST | Add a strategy group |
| `/mgr/delgrp` | POST | Delete a strategy group |
| `/mgr/modgrp` | POST | Modify a strategy group |
| `/mgr/getgrps` | POST | Get strategy groups |
| `/mgr/getsetting` | POST | Get strategy settings |
| `/mgr/setsetting` | POST | Set strategy settings |

Sources: [wtpy/monitor/WtMonSvr.py:1012-1412]()

### Command APIs

Command APIs handle strategy execution control:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/cmd/start` | POST | Start a strategy |
| `/cmd/stop` | POST | Stop a strategy |
| `/cmd/restart` | POST | Restart a strategy |

Sources: [wtpy/monitor/WtMonSvr.py:2095-2172]()

### Query APIs

Query APIs provide access to monitoring data:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/qry/trades` | POST | Query trades |
| `/qry/funds` | POST | Query funds |
| `/qry/signals` | POST | Query signals |
| `/qry/rounds` | POST | Query trading rounds |
| `/qry/positions` | POST | Query positions |

Sources: [wtpy/monitor/WtMonSvr.py:1781-2095]()

### Backtest APIs

Backtest APIs handle backtest operations and result analysis:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/bt/qrybars` | POST | Query bar data |
| `/bt/qrystras` | POST | Query strategies |
| `/bt/qrycode` | POST | Query strategy code |
| `/bt/setcode` | POST | Set strategy code |
| `/bt/addstra` | POST | Add strategy |
| `/bt/delstra` | POST | Delete strategy |
| `/bt/runstrabt` | POST | Run strategy backtest |

Sources: [wtpy/monitor/WtMonSvr.py:388-1009]()

## User Interface

The Monitoring System provides two user interfaces:

1. **Web Console**: A desktop web application accessible at `/console`
2. **Mobile App**: A mobile-optimized interface accessible at `/mobile`

Both interfaces connect to the same backend API and WebSocket endpoint, providing real-time monitoring and control capabilities.

```mermaid
graph LR
    subgraph "User Interfaces"
        WebConsole["Web Console<br>(/console)"]
        MobileApp["Mobile App<br>(/mobile)"]
    end
    
    subgraph "API Endpoints"
        RESTApi["REST API<br>(/mgr, /cmd, /qry, /bt)"]
        WSEndpoint["WebSocket Endpoint<br>(/)"]
    end
    
    WebConsole -->|HTTP Requests| RESTApi
    WebConsole -->|WebSocket| WSEndpoint
    
    MobileApp -->|HTTP Requests| RESTApi
    MobileApp -->|WebSocket| WSEndpoint
```

Sources: [wtpy/monitor/WtMonSvr.py:342-348]()

## Authentication and Authorization

The Monitoring System provides two authentication methods:

1. **Session-based authentication**: Uses cookies for session tracking
2. **Token-based authentication**: Uses AES-encrypted tokens for API access

The system supports multiple user roles:

- **superman**: Full access to all features
- **admin**: Administrative access to manage strategies
- **trader**: Access to trading features
- **researcher**: Access to research and backtesting features

```python
# Enable token-based authentication
monitor.enable_token(seckey="your_secret_key")
```

Sources: [wtpy/monitor/WtMonSvr.py:46-73](), [wtpy/monitor/WtMonSvr.py:94-132](), [wtpy/monitor/WtMonSvr.py:362-369]()

## Process Management

The Monitoring System provides automatic process management through the `WatchDog` component:

```mermaid
graph TD
    subgraph "WatchDog Process Management"
        WatchDog["WatchDog"]
        ConfigDB[("SQLite DB<br>schedules table")]
        APInfo1["AppInfo (Strategy 1)"]
        APInfo2["AppInfo (Strategy 2)"]
        APInfo3["AppInfo (Strategy 3)"]
    end
    
    subgraph "Controlled Processes"
        Proc1["Trading Process 1"]
        Proc2["Trading Process 2"]
        Proc3["Trading Process 3"]
    end
    
    WatchDog -->|Reads configuration| ConfigDB
    WatchDog -->|Manages| APInfo1
    WatchDog -->|Manages| APInfo2
    WatchDog -->|Manages| APInfo3
    
    APInfo1 -->|Controls| Proc1
    APInfo2 -->|Controls| Proc2
    APInfo3 -->|Controls| Proc3
    
    Proc1 -->|Sends events| APInfo1
    Proc2 -->|Sends events| APInfo2
    Proc3 -->|Sends events| APInfo3
```

Key features:
- **Automatic restart**: Restart crashed strategies
- **Scheduled execution**: Start/stop strategies at specific times
- **Manual control**: Start/stop/restart strategies on demand
- **Resource monitoring**: Track memory usage and process status

Each strategy is defined by:
- Path to executable
- Working directory
- Command-line parameters
- Execution schedule
- Monitoring configuration

Sources: [wtpy/monitor/WatchDog.py:353-527](), [wtpy/monitor/WatchDog.py:69-351]()

## Event System

The Monitoring System includes a comprehensive event system for collecting and distributing real-time information:

```mermaid
graph TD
    subgraph "Strategy Process"
        Strategy["Trading Strategy"]
        MsgQueue["Message Queue<br>(ZeroMQ)"]
    end
    
    subgraph "Monitoring System"
        EventRcv["EventReceiver"]
        AppInfo["AppInfo"]
        WatchDog["WatchDog"]
        PushSvr["PushServer"]
    end
    
    subgraph "Client"
        WebSocket["WebSocket Connection"]
        UI["User Interface"]
    end
    
    Strategy -->|"Sends events (orders, trades, logs)"| MsgQueue
    MsgQueue -->|"Delivers events"| EventRcv
    EventRcv -->|"Forwards events"| AppInfo
    AppInfo -->|"Updates status"| WatchDog
    WatchDog -->|"Notifies"| PushSvr
    PushSvr -->|"Pushes updates"| WebSocket
    WebSocket -->|"Updates display"| UI
```

Event types:
- **Order events**: Updates on order status
- **Trade events**: Information about executed trades
- **Log events**: Strategy log messages
- **Notification events**: General notifications
- **Timeout events**: Connection timeout notifications

For backtesting, additional event types are supported:
- **Backtest start/finish events**
- **Backtest state updates**
- **Fund updates**

Sources: [wtpy/monitor/EventReceiver.py:44-90](), [wtpy/monitor/EventReceiver.py:111-144](), [wtpy/monitor/PushSvr.py:9-152]()

## Integration with Backtesting

The Monitoring System integrates with backtesting capabilities through the `WtBtMon` component:

```mermaid
graph TD
    subgraph "Monitoring System"
        WtMonSvr["WtMonSvr"]
        WtBtMon["WtBtMon"]
        DataServo["WtDtServo"]
    end
    
    subgraph "Backtest Tasks"
        BtTask1["WtBtTask 1"]
        BtTask2["WtBtTask 2"]
    end
    
    subgraph "Backtest Results"
        Results[("Backtest Results<br>(Funds, Trades, Signals)")]
    end
    
    WtMonSvr -->|"Uses"| WtBtMon
    WtMonSvr -->|"Uses"| DataServo
    
    WtBtMon -->|"Manages"| BtTask1
    WtBtMon -->|"Manages"| BtTask2
    WtBtMon -->|"Accesses"| Results
    
    DataServo -->|"Provides data"| BtTask1
    DataServo -->|"Provides data"| BtTask2
    
    BtTask1 -->|"Stores results"| Results
    BtTask2 -->|"Stores results"| Results
```

Key backtesting features:
- Strategy code management
- Backtest execution control
- Result analysis and visualization
- Performance metrics calculation

Sources: [wtpy/monitor/WtBtMon.py:166-737](), [wtpy/monitor/WtMonSvr.py:371-386]()

## Conclusion

The wtpy Monitoring System provides a comprehensive framework for monitoring, controlling, and analyzing trading strategies. Its modular design allows for flexible deployment and integration with other components of the wtpy ecosystem. The web-based interface, real-time updates, and extensive API make it a powerful tool for trading strategy development and operation.

Sources: [wtpy/monitor/__init__.py:2-7]()

---

# Page: Monitoring Server

# Monitoring Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/monitor/DataMgr.py](wtpy/monitor/DataMgr.py)
- [wtpy/monitor/EventReceiver.py](wtpy/monitor/EventReceiver.py)
- [wtpy/monitor/PushSvr.py](wtpy/monitor/PushSvr.py)
- [wtpy/monitor/WatchDog.py](wtpy/monitor/WatchDog.py)
- [wtpy/monitor/WtBtMon.py](wtpy/monitor/WtBtMon.py)
- [wtpy/monitor/WtLogger.py](wtpy/monitor/WtLogger.py)
- [wtpy/monitor/WtMonSvr.py](wtpy/monitor/WtMonSvr.py)
- [wtpy/monitor/__init__.py](wtpy/monitor/__init__.py)

</details>



## Purpose and Scope

The Monitoring Server is a comprehensive web-based management interface for the WonderTrader Python framework (wtpy). It provides real-time monitoring, control, and management capabilities for trading strategies, backtests, and system configuration. This document details the architecture, components, and functionality of the monitoring server system.

For information about using the web console interface, see [Web Console](#6.2).

## Architecture Overview

The Monitoring Server is built as a modern web application using FastAPI for the backend API and WebSocket communication. It integrates with various components of the wtpy framework to provide a unified monitoring and management solution.

```mermaid
graph TD
    subgraph "Client Side"
        WebUI["Web Console"]
        MobileUI["Mobile Interface"]
    end

    subgraph "Monitoring Server"
        WtMonSvr["WtMonSvr"]
        PushServer["PushServer"]
        DataMgr["DataMgr"]
        WatchDog["WatchDog"]
    end

    subgraph "Optional Components"
        WtBtMon["WtBtMon\nBacktest Monitor"]
        WtDtServo["WtDtServo\nData Service"]
    end

    subgraph "Strategy Processes"
        StrategyApps["Trading Strategy Applications"]
    end

    WebUI --> |HTTP/WebSocket| WtMonSvr
    MobileUI --> |HTTP/WebSocket| WtMonSvr
    WtMonSvr --> |Uses| PushServer
    WtMonSvr --> |Uses| DataMgr
    WtMonSvr --> |Uses| WatchDog
    WtMonSvr --> |Optional| WtBtMon
    WtMonSvr --> |Optional| WtDtServo
    
    WatchDog --> |Monitors| StrategyApps
    StrategyApps --> |MQ Events| WatchDog
    
    DataMgr --> |Persists| Database[(SQLite DB)]
```

Sources: [wtpy/monitor/WtMonSvr.py:305-357](), [wtpy/monitor/WatchDog.py:353-366](), [wtpy/monitor/DataMgr.py:23-26]()

## Core Components

### WtMonSvr

The `WtMonSvr` class is the central component of the monitoring system. It initializes and coordinates all other components and serves as the entry point for HTTP and WebSocket requests.

Key responsibilities:
- Initializing the FastAPI application
- Setting up authentication mechanisms (session or token-based)
- Initializing data management and state tracking
- Registering API endpoints for various functions
- Coordinating communication between components

```mermaid
classDiagram
    class WtMonSvr {
        +__init__(static_folder, deploy_dir, sink, notifyTimeout)
        +enable_token(seckey)
        +set_bt_mon(btMon)
        +set_dt_servo(dtServo)
        +init_mgr_apis(app)
        +init_comm_apis(app)
        +init_bt_apis(app)
    }
    
    class WtMonSink {
        +notify(level, msg)
    }
    
    class WatcherSink {
        +on_start(appid)
        +on_stop(appid, isErr)
        +on_output(appid, tag, time, message)
        +on_order(appid, chnl, ordInfo)
        +on_trade(appid, chnl, trdInfo)
        +on_notify(appid, chnl, message)
        +on_timeout(appid)
    }
    
    WtMonSvr --|> WatcherSink : implements
    WtMonSink <-- WtMonSvr : notifies
```

Sources: [wtpy/monitor/WtMonSvr.py:295-379](), [wtpy/monitor/__init__.py:2]()

### DataMgr

The `DataMgr` class handles data persistence and caching for the monitoring system. It manages a SQLite database that stores:
- User accounts and authentication information
- Strategy group configurations
- Application scheduling settings
- Historical data for trades, funds, and signals

It also provides methods to:
- Retrieve, update, and cache strategy data
- Manage file-based configurations
- Track user actions and generate audit logs

Sources: [wtpy/monitor/DataMgr.py:23-627]()

### WatchDog

The `WatchDog` class is responsible for monitoring and controlling strategy applications. It:
- Starts, stops, and restarts strategy processes
- Monitors process health and performs automatic recovery
- Implements scheduled actions for strategies (e.g., daily start/stop)
- Dispatches events from strategy processes to appropriate handlers

```mermaid
classDiagram
    class WatchDog {
        +__init__(db, sink, logger)
        +run()
        +start(appid)
        +stop(appid)
        +restart(appid)
        +get_apps()
        +applyAppConf(appConf)
    }
    
    class AppInfo {
        +run()
        +stop()
        +restart()
        +tick(pids)
        +update_state(pids)
        +is_running(pids)
    }
    
    class EventReceiver {
        +on_mq_message(topic, message, dataLen)
        +run()
        +release()
    }
    
    WatchDog --> "many" AppInfo : manages
    AppInfo --> "1" EventReceiver : receives events
```

Sources: [wtpy/monitor/WatchDog.py:353-526](), [wtpy/monitor/WatchDog.py:69-351](), [wtpy/monitor/EventReceiver.py:44-89]()

### PushServer

The `PushServer` class manages WebSocket connections for real-time notifications. It:
- Maintains active WebSocket connections
- Broadcasts messages to connected clients
- Handles client-specific subscriptions to strategy groups
- Processes message queues for asynchronous broadcast

Sources: [wtpy/monitor/PushSvr.py:9-152]()

### Optional Components

#### WtBtMon (Backtest Monitor)

The `WtBtMon` class provides functionality for managing backtesting operations. It:
- Creates and manages backtest environments
- Runs backtest tasks and collects results
- Provides APIs for accessing backtest data and performance metrics

Sources: [wtpy/monitor/WtBtMon.py:166-738]()

#### WtDtServo (Data Service)

The `WtDtServo` class provides access to market data for the monitoring system. It is set via the `set_dt_servo` method of `WtMonSvr`.

Sources: [wtpy/monitor/WtMonSvr.py:380-386]()

## Communication Flow

The Monitoring Server uses a combination of HTTP REST API, WebSocket, and message queues for communication between components.

```mermaid
sequenceDiagram
    participant Client as Web Client
    participant MonSvr as WtMonSvr
    participant PushSvr as PushServer
    participant WD as WatchDog
    participant App as Strategy App
    participant EvtRcv as EventReceiver
    
    Client->>MonSvr: HTTP: Login request
    MonSvr->>Client: Authentication response
    
    Client->>PushSvr: WebSocket: Connect
    PushSvr->>Client: Accept connection
    
    Client->>MonSvr: HTTP: Start strategy
    MonSvr->>WD: Start strategy
    WD->>App: Launch process
    
    App->>EvtRcv: MQ: Send log message
    EvtRcv->>WD: Forward log to sink
    WD->>MonSvr: on_output callback
    MonSvr->>PushSvr: notifyGrpLog
    PushSvr->>Client: WebSocket: Push log message
    
    App->>EvtRcv: MQ: Send trade notification
    EvtRcv->>WD: Forward trade to sink
    WD->>MonSvr: on_trade callback
    MonSvr->>PushSvr: notifyGrpChnlEvt
    PushSvr->>Client: WebSocket: Push trade data
```

Sources: [wtpy/monitor/WtMonSvr.py:357-361](), [wtpy/monitor/PushSvr.py:18-129](), [wtpy/monitor/EventReceiver.py:44-89](), [wtpy/monitor/WatchDog.py:324-351]()

## Authentication System

The Monitoring Server provides two authentication mechanisms:

1. **Session-based Authentication**: Uses Starlette's `SessionMiddleware` to maintain user sessions.
2. **Token-based Authentication**: Optional mechanism that uses AES encryption to generate and validate tokens.

Token-based authentication is enabled via the `enable_token` method, which requires the `pycryptodome` package.

```python
# Example of enabling token-based authentication
monSvr = WtMonSvr()
monSvr.enable_token(seckey="YourSecretKey")
```

The authentication flow:
1. User submits credentials (username/password)
2. Server validates credentials against stored hashed passwords
3. If valid, a token or session is generated with expiration time
4. Subsequent requests include the token/session for authentication

Sources: [wtpy/monitor/WtMonSvr.py:362-370](), [wtpy/monitor/WtMonSvr.py:94-133](), [wtpy/monitor/WtMonSvr.py:1015-1080]()

## API Structure

The Monitoring Server API is organized into several functional groups:

| API Group | Description | File Reference |
|-----------|-------------|----------------|
| User Management | User login, password change, and session management | [WtMonSvr.py:1015-1130]() |
| Strategy Group Management | Managing strategy group configurations | [WtMonSvr.py:1133-1739]() |
| Strategy Control | Starting, stopping, and monitoring strategies | [WtMonSvr.py:1742-2204]() |
| File Management | Managing strategy code and configuration files | [WtMonSvr.py:2343-2527]() |
| Backtest Management | Running and analyzing backtests | [WtMonSvr.py:391-1009]() |
| Data Access | Retrieving market data and strategy performance | [WtMonSvr.py:2207-2342]() |

Sources: [wtpy/monitor/WtMonSvr.py:1011-2527]()

## Process Monitoring and Control

The WatchDog component provides robust monitoring and control of strategy processes:

```mermaid
graph TD
    subgraph "WatchDog Lifecycle Management"
        Start[Start Process]
        Monitor[Monitor Process]
        Check{Process Running?}
        Restart[Restart Process]
        Stop[Stop Process]
        
        Start --> Monitor
        Monitor --> Check
        Check -- No --> Restart
        Restart --> Monitor
        Check -- Yes --> Monitor
        
        Schedule{Schedule Active?}
        TimeCheck{Time to Execute?}
        ExecAction[Execute Scheduled Action]
        
        Monitor --> Schedule
        Schedule -- Yes --> TimeCheck
        TimeCheck -- Yes --> ExecAction
        ExecAction --> Monitor
    end
```

Key features:
- Automatic process recovery (guard mode)
- Scheduled actions (start/stop/restart)
- Day-of-week scheduling
- Process health monitoring
- Event notification from strategy processes

Sources: [wtpy/monitor/WatchDog.py:353-366](), [wtpy/monitor/WatchDog.py:69-351]()

## Real-time Event System

The Monitoring Server provides real-time event notifications through a WebSocket interface managed by the PushServer component.

Event types:
- Strategy logs
- Group events (start/stop)
- Channel events (trades, orders)
- System notifications

Events flow:
1. Strategy processes emit events via message queue
2. EventReceiver receives and processes events
3. WatchDog forwards events to WtMonSvr
4. WtMonSvr sends events to PushServer
5. PushServer broadcasts events to subscribed clients

Sources: [wtpy/monitor/PushSvr.py:9-152](), [wtpy/monitor/EventReceiver.py:8-13](), [wtpy/monitor/EventReceiver.py:44-89]()

## Backtest Integration

When configured with WtBtMon, the Monitoring Server provides a comprehensive backtesting interface:

- Create and manage strategy code
- Run backtests with configurable parameters
- View backtest results (trades, signals, performance metrics)
- Compare backtest performance

```mermaid
graph TD
    subgraph "Backtest Flow"
        CreateStrategy[Create Strategy]
        EditCode[Edit Strategy Code]
        ConfigBT[Configure Backtest]
        RunBT[Run Backtest]
        ViewResults[View Results]
        
        CreateStrategy --> EditCode
        EditCode --> ConfigBT
        ConfigBT --> RunBT
        RunBT --> ViewResults
    end
```

Sources: [wtpy/monitor/WtMonSvr.py:371-386](), [wtpy/monitor/WtMonSvr.py:391-1009](), [wtpy/monitor/WtBtMon.py:166-738]()

## Initialization and Configuration

To set up the Monitoring Server:

```python
from wtpy.monitor import WtMonSvr
from wtpy import WtDtServo

# Create data service
dtServo = WtDtServo()

# Initialize monitoring server
monSvr = WtMonSvr(
    static_folder="static/",     # Static files directory
    deploy_dir="C:/wtpy_deploy", # Deployment directory
    sink=None,                   # Optional notification sink
    notifyTimeout=True           # Whether to notify on timeout
)

# Enable token-based authentication (optional)
monSvr.enable_token(seckey="WtMonSvr@2021")

# Set data service (optional)
monSvr.set_dt_servo(dtServo)

# Set up backtest monitor (optional)
from wtpy.monitor import WtBtMon
btMon = WtBtMon("C:/backtest_dir", dtServo)
monSvr.set_bt_mon(btMon)

# Run the server with uvicorn
import uvicorn
uvicorn.run(monSvr.app, host="0.0.0.0", port=8080)
```

Sources: [wtpy/monitor/WtMonSvr.py:305-386]()

## Database Structure

The Monitoring Server uses SQLite for data persistence. Key tables include:

| Table | Description | Fields |
|-------|-------------|--------|
| users | User accounts | id, loginid, name, role, passwd, iplist, products, remark, etc. |
| groups | Strategy groups | id, groupid, name, path, info, gtype, datmod, env, mqurl, etc. |
| schedules | Process schedules | id, appid, path, folder, param, type, span, guard, redirect, schedule, etc. |
| actions | Audit log | id, loginid, actiontime, actionip, actiontype, remark |

Sources: [wtpy/monitor/DataMgr.py:74-156]()

## Security Considerations

The Monitoring Server implements several security features:

1. **Authentication**: Session-based or token-based authentication
2. **Password Hashing**: Passwords are stored using MD5 hashes (though a stronger algorithm is recommended)
3. **Token Encryption**: AES encryption for auth tokens
4. **Session Timeout**: Configurable session expiration (default 360 minutes)
5. **CORS Protection**: Configurable CORS policy

It's recommended to:
- Run the server behind a secure proxy
- Use HTTPS for all connections
- Implement IP-based access restrictions
- Regularly audit the action logs

Sources: [wtpy/monitor/WtMonSvr.py:46-73](), [wtpy/monitor/WtMonSvr.py:334-340](), [wtpy/monitor/WtMonSvr.py:1015-1080]()

## Conclusion

The Monitoring Server provides a comprehensive solution for managing and monitoring trading strategies in the WonderTrader Python framework. Its modular architecture allows for flexible deployment and customization, while its real-time capabilities enable effective strategy monitoring and control.

---

# Page: Web Console

# Web Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/monitor/DataMgr.py](wtpy/monitor/DataMgr.py)
- [wtpy/monitor/EventReceiver.py](wtpy/monitor/EventReceiver.py)
- [wtpy/monitor/PushSvr.py](wtpy/monitor/PushSvr.py)
- [wtpy/monitor/WatchDog.py](wtpy/monitor/WatchDog.py)
- [wtpy/monitor/WtBtMon.py](wtpy/monitor/WtBtMon.py)
- [wtpy/monitor/WtLogger.py](wtpy/monitor/WtLogger.py)
- [wtpy/monitor/WtMonSvr.py](wtpy/monitor/WtMonSvr.py)
- [wtpy/monitor/__init__.py](wtpy/monitor/__init__.py)
- [wtpy/monitor/static/console/backtest.html](wtpy/monitor/static/console/backtest.html)
- [wtpy/monitor/static/console/index.html](wtpy/monitor/static/console/index.html)
- [wtpy/monitor/static/console/static/css/app.1e35bbc7fa3d20b13f7ab241eec33b3b.css](wtpy/monitor/static/console/static/css/app.1e35bbc7fa3d20b13f7ab241eec33b3b.css)
- [wtpy/monitor/static/console/static/js/app.5fc723073e2fadbc897d.js](wtpy/monitor/static/console/static/js/app.5fc723073e2fadbc897d.js)
- [wtpy/monitor/static/console/static/js/vendor.52f437eab58f59eb892d.js](wtpy/monitor/static/console/static/js/vendor.52f437eab58f59eb892d.js)

</details>



The Web Console is a web-based monitoring and management interface for the WonderTrader Python framework. It provides a comprehensive user interface for monitoring trading strategies, managing backtests, and controlling the execution of trading applications. This document describes the architecture, features, and usage of the Web Console component within the wtpy framework.

For information about the monitoring server that powers the Web Console, see [Monitoring Server](#6.1).

## Architecture Overview

The Web Console consists of a server-side component built with FastAPI and a client-side web application built with Vue.js. It uses WebSockets for real-time updates and RESTful APIs for data manipulation.

```mermaid
flowchart TB
    subgraph "Web Console Architecture"
        Browser["Web Browser"] <--> |"HTTP/WebSocket"| WtMonSvr["WtMonSvr"]
        
        WtMonSvr --> |"Serves"| StaticFiles["Static Files\n(HTML/CSS/JS)"]
        WtMonSvr --> |"Manages"| DataMgr["DataMgr\n(Data Management)"]
        WtMonSvr --> |"Uses"| WatchDog["WatchDog\n(Process Monitor)"]
        WtMonSvr --> |"Uses"| PushSvr["PushServer\n(WebSocket Updates)"]
        WtMonSvr --> |"Uses"| WtBtMon["WtBtMon\n(Backtest Management)"]
        
        DataMgr <--> |"Reads/Writes"| Database["SQLite Database\n(data.db)"]
        WatchDog --> |"Monitors"| TradingApps["Trading Applications"]
        WtBtMon --> |"Manages"| BacktestTasks["Backtest Tasks"]
        
        EventRcv["EventReceiver"] --> |"Sends Events"| WatchDog
        BtEventRcv["BtEventReceiver"] --> |"Sends Events"| WtBtMon
    end
```

Sources: [wtpy/monitor/WtMonSvr.py:305-358](), [wtpy/monitor/DataMgr.py:23-73](), [wtpy/monitor/WatchDog.py:353-526](), [wtpy/monitor/PushSvr.py:9-152](), [wtpy/monitor/WtBtMon.py:166-837]()

## Key Components

### WtMonSvr (Monitor Server)

The `WtMonSvr` class is the central component that:
- Initializes the FastAPI application
- Serves static files for the web interface
- Provides API endpoints for user authentication, strategy management, and system control
- Manages communication between clients and the backend systems

```mermaid
classDiagram
    class WtMonSvr {
        +app: FastAPI
        +deploy_dir: String
        +data_mgr: DataMgr
        +push_svr: PushServer
        +watchdog: WatchDog
        +bt_mon: WtBtMon
        +enable_token(seckey)
        +set_bt_mon(btMon)
        +set_dt_servo(dtServo)
        +init_mgr_apis(app)
        +init_bt_apis(app)
        +init_comm_apis(app)
    }

    class WtMonSink {
        +notify(level, msg)
    }
    
    class WatchDog {
        +get_apps()
        +run()
        +start(appid)
        +stop(appid)
        +restart(appid)
    }
    
    class DataMgr {
        +get_groups()
        +get_user(loginid)
        +get_strategies(grpid)
        +get_trades(grpid, straid)
    }
    
    class PushServer {
        +notifyGrpLog(groupid, tag, time, message)
        +notifyGrpEvt(groupid, evttype)
        +broadcast(data, groupid)
    }
    
    WtMonSink <|-- WtMonSvr
    WtMonSvr --> DataMgr
    WtMonSvr --> PushServer
    WtMonSvr --> WatchDog
```

Sources: [wtpy/monitor/WtMonSvr.py:305-358](), [wtpy/monitor/WtMonSvr.py:362-369](), [wtpy/monitor/WtMonSvr.py:371-378](), [wtpy/monitor/WtMonSvr.py:380-387]()

### DataMgr (Data Manager)

The `DataMgr` class manages data related to strategies, users, and trading groups:
- Handles SQLite database interactions
- Manages user authentication data
- Provides access to strategy performance data, trades, signals, funds, etc.
- Caches data for improved performance

Sources: [wtpy/monitor/DataMgr.py:23-73](), [wtpy/monitor/DataMgr.py:226-237](), [wtpy/monitor/DataMgr.py:332-340](), [wtpy/monitor/DataMgr.py:393-407]()

### WatchDog

The `WatchDog` class monitors and controls trading applications:
- Tracks the running state of applications
- Allows starting, stopping, and restarting applications
- Provides scheduling capabilities for automated operations
- Manages notifications from applications via the EventReceiver

Sources: [wtpy/monitor/WatchDog.py:353-413](), [wtpy/monitor/WatchDog.py:416-447]()

### PushServer

The `PushServer` class manages WebSocket connections for real-time updates:
- Broadcasts notifications to connected clients
- Manages client connections
- Handles subscription to specific groups or channels

Sources: [wtpy/monitor/PushSvr.py:9-29](), [wtpy/monitor/PushSvr.py:87-112](), [wtpy/monitor/PushSvr.py:129-152]()

### WtBtMon (Backtest Monitor)

The `WtBtMon` class manages backtesting functionality:
- Creates and runs backtest processes
- Manages backtest results (trades, funds, signals, etc.)
- Provides APIs for analyzing backtest performance

Sources: [wtpy/monitor/WtBtMon.py:166-181](), [wtpy/monitor/WtBtMon.py:679-731]()

## Authentication and User Management

The Web Console supports multiple user roles:
- **superman**: Super administrator with all privileges
- **admin**: Administrator with management capabilities
- **researcher**: User with limited access for strategy research and backtesting

Authentication is managed through a combination of session-based and optional token-based mechanisms.

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant MonSvr as "WtMonSvr"
    participant DataMgr as "DataMgr"
    
    Browser->>MonSvr: POST /mgr/login (loginid, passwd)
    MonSvr->>DataMgr: get_user(loginid)
    DataMgr-->>MonSvr: userInfo
    
    alt Valid Credentials
        MonSvr->>MonSvr: Create session token
        MonSvr-->>Browser: Return userinfo and token
        MonSvr->>DataMgr: log_action(user, "login", details)
    else Invalid Credentials
        MonSvr-->>Browser: Error response
    end
    
    Browser->>MonSvr: Subsequent API calls with token
    MonSvr->>MonSvr: check_auth(request, token)
    
    alt Valid Token
        MonSvr->>MonSvr: Process request
        MonSvr-->>Browser: Response data
    else Invalid Token
        MonSvr-->>Browser: Authentication error
    end
```

Sources: [wtpy/monitor/WtMonSvr.py:1015-1081](), [wtpy/monitor/WtMonSvr.py:94-132](), [wtpy/monitor/DataMgr.py:392-407]()

## Web Interface

The Web Console provides a comprehensive interface accessible through a web browser:

1. **Login Screen**: Authentication interface
2. **Monitoring Center**: Real-time monitoring of strategies and applications
3. **Scheduling Center**: Management of automated operations
4. **Online Backtesting**: Interface for backtesting strategies
5. **User Management**: Administration of user accounts

The interface files are served from the static directory within the monitor module.

Sources: [wtpy/monitor/static/console/index.html:1-1](), [wtpy/monitor/WtMonSvr.py:342-348]()

## API Endpoints

The Web Console exposes several categories of API endpoints:

1. **User Management APIs**
   - Login/logout
   - Password management
   - User administration (for admin users)

2. **Strategy Management APIs**
   - View strategy status
   - View trades, positions, signals
   - Monitor performance

3. **Backtest Management APIs**
   - Create and run backtests
   - View backtest results
   - Analyze performance

4. **Scheduling APIs**
   - Manage application schedules
   - Start/stop/restart applications
   - Configure automated operations

Sources: [wtpy/monitor/WtMonSvr.py:1014-1081](), [wtpy/monitor/WtMonSvr.py:388-1009]()

## Real-time Updates

The Web Console uses WebSockets to provide real-time updates to the UI:

```mermaid
sequenceDiagram
    participant Browser as "Web Browser"
    participant WS as "WebSocket Connection"
    participant PushSvr as "PushServer"
    participant Apps as "Trading Applications"
    participant EventRcv as "EventReceiver"
    
    Browser->>WS: Connect to WebSocket
    PushSvr->>WS: Accept connection
    Browser->>PushSvr: Subscribe to group (groupid)
    
    Apps->>EventRcv: Generate event (trade, order, log)
    EventRcv->>WatchDog: Notify event
    WatchDog->>PushSvr: notifyGrpEvt/notifyGrpLog
    
    PushSvr->>PushSvr: Add to message queue
    PushSvr->>WS: Broadcast to subscribers
    WS->>Browser: Update UI in real-time
```

Sources: [wtpy/monitor/PushSvr.py:89-112](), [wtpy/monitor/EventReceiver.py:44-89](), [wtpy/monitor/WatchDog.py:336-350]()

## Database Schema

The Web Console uses an SQLite database (`data.db`) with the following tables:

| Table | Description |
|-------|-------------|
| `users` | Stores user accounts, credentials, and permissions |
| `groups` | Defines trading strategy groups |
| `actions` | Logs user actions for auditing |
| `schedules` | Stores scheduling configurations for applications |

Sources: [wtpy/monitor/DataMgr.py:74-155]()

## Integration with wtpy

The Web Console integrates with other components of the wtpy framework:

1. **Strategy Execution Engine**: Monitors and controls trading strategies
2. **Backtesting Engine**: Manages backtesting of strategies
3. **Data Servo**: Provides access to market data for charts and analysis

This integration allows for a seamless workflow from strategy development to backtesting to live trading.

```mermaid
flowchart TB
    subgraph "wtpy Framework"
        WebConsole["Web Console"] <--> WtMonSvr["WtMonSvr"]
        
        WtMonSvr <--> WatchDog["WatchDog"]
        WtMonSvr <--> WtBtMon["WtBtMon"]
        WtMonSvr <--> WtDtServo["WtDtServo"]
        
        WatchDog <--> WtEngine["WtEngine\n(Trading Engine)"]
        WtBtMon <--> WtBtEngine["WtBtEngine\n(Backtest Engine)"]
        
        WtEngine <--> Strategies["Trading Strategies"]
        WtBtEngine <--> Backtests["Backtest Strategies"]
    end
```

Sources: [wtpy/monitor/WtMonSvr.py:371-378](), [wtpy/monitor/WtMonSvr.py:380-387]()

## Running the Web Console

The Web Console is initialized and started by creating a `WtMonSvr` instance and configuring it appropriately. The server then serves the web interface and handles API requests.

Example usage:
```python
from wtpy.monitor import WtMonSvr, WtLogger

# Create logger
logger = WtLogger("Monitor", "monitor.log")

# Create monitor server
mon_svr = WtMonSvr(static_folder="static/", deploy_dir="/path/to/deploy", logger=logger)

# Optional: Enable token-based authentication
mon_svr.enable_token(seckey="SecretKey123")

# Set up backtest monitor if needed
from wtpy.monitor import WtBtMon
bt_mon = WtBtMon("/path/to/backtests", logger=logger)
mon_svr.set_bt_mon(bt_mon)

# Start the server
import uvicorn
uvicorn.run(mon_svr.app, host="0.0.0.0", port=8080)
```

Sources: [wtpy/monitor/WtMonSvr.py:307-359](), [wtpy/monitor/WtMonSvr.py:362-369](), [wtpy/monitor/WtMonSvr.py:371-378]()

## Security Considerations

The Web Console implements several security measures:

1. **Authentication**: User credentials are hashed using MD5
2. **Session Management**: Tokens expire after a configurable time
3. **Role-based Access Control**: Different user roles have different permissions
4. **Optional Token Encryption**: AES encryption for tokens when enabled

Sources: [wtpy/monitor/WtMonSvr.py:46-73](), [wtpy/monitor/WtMonSvr.py:1031-1063]()

## Conclusion

The Web Console provides a comprehensive interface for monitoring and managing trading strategies in the WonderTrader Python framework. With its real-time updates, strategy monitoring, backtesting capabilities, and user management features, it serves as the central control point for trading operations.

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/WtDtServo.py](wtpy/WtDtServo.py)
- [wtpy/wrapper/WtDtHelper.py](wtpy/wrapper/WtDtHelper.py)
- [wtpy/wrapper/WtDtServoApi.py](wtpy/wrapper/WtDtServoApi.py)
- [wtpy/wrapper/linux/libWtDataStorage.so](wtpy/wrapper/linux/libWtDataStorage.so)
- [wtpy/wrapper/x64/WtDataStorage.dll](wtpy/wrapper/x64/WtDataStorage.dll)
- [wtpy/wrapper/x86/WtDataStorage.dll](wtpy/wrapper/x86/WtDataStorage.dll)

</details>



The wtpy framework provides a robust data management system for storing, retrieving, and manipulating financial market data. This page documents the core components and functionality of the data management subsystem, which handles historical data, tick data, and other market information used by trading strategies.

For information about using this data in strategies, see [Strategy Development](#4).

## 1. Data Management Architecture

The data management system in wtpy consists of several key components that work together to provide efficient data storage and retrieval capabilities:

```mermaid
graph TD
    subgraph "Data Storage & Access Layer"
        WtDataStorage["WtDataStorage (C++ Libraries)"]
        WtDtHelper["WtDtHelper Class<br/>Data Conversion & Manipulation"]
        WtDtServo["WtDtServo Class<br/>High-level Data Access Service"]
    end
    
    subgraph "Data Sources"
        CSV["CSV Files"]
        ExternalFeeds["External Data Feeds"]
    end
    
    subgraph "Data Consumers"
        Engine["Trading/Backtesting Engines"]
        Strategies["Trading Strategies"]
        Analysis["Analysis Tools"]
    end
    
    CSV --> WtDtHelper
    ExternalFeeds --> WtDtHelper
    WtDtHelper --> WtDataStorage
    WtDataStorage --> WtDtServo
    WtDtServo --> Engine
    WtDtServo --> Strategies
    WtDtServo --> Analysis
    
    WtDtHelper --> WtDtServo
```

Sources: [wtpy/wrapper/WtDtHelper.py](wtpy/wrapper/WtDtHelper.py), [wtpy/WtDtServo.py](wtpy/WtDtServo.py)

### Key Components

1. **WtDataStorage** - C++ libraries that manage the physical storage of market data in binary formats
2. **WtDtHelper** - Python wrapper for data manipulation utilities that provides conversion between different data formats
3. **WtDtServo** - High-level data access service that provides a simplified interface for accessing stored data

## 2. Data Storage Formats

wtpy supports several data formats for efficient storage and retrieval of market data:

```mermaid
graph LR
    subgraph "External Formats"
        CSV["CSV Files<br/>(Human-readable)"]
    end
    
    subgraph "Internal Formats"
        DSB["DSB Format<br/>(Binary Storage)"]
        DMB["DMB Format<br/>(Binary Storage)"]
    end
    
    subgraph "Data Types"
        Bars["K-line Bars<br/>(OHLCV Data)"]
        Ticks["Tick Data<br/>(Price & Volume)"]
        OrderDetails["Order Details"]
        OrderQueues["Order Queues"]
        Transactions["Transactions"]
    end
    
    CSV <--> WtDtHelper["WtDtHelper<br/>(Format Conversion)"]
    WtDtHelper <--> DSB
    WtDtHelper <--> DMB
    
    DSB --- Bars
    DSB --- Ticks
    DSB --- OrderDetails
    DSB --- OrderQueues
    DSB --- Transactions
    
    DMB --- Bars
    DMB --- Ticks
```

Sources: [wtpy/wrapper/WtDtHelper.py:43-249](wtpy/wrapper/WtDtHelper.py:43-249)

### 2.1 Binary Storage Formats

wtpy uses two main binary formats for efficient data storage:

- **DSB (Data Storage Binary)** - Primary binary format for all data types
- **DMB (Data Memory Binary)** - Alternative binary format used for certain operations

These binary formats provide compact storage and fast retrieval compared to text-based formats like CSV.

### 2.2 Supported Data Types

The data management system handles several types of market data:

| Data Type | Description | Primary Usage |
|-----------|-------------|---------------|
| K-line Bars | OHLCV (Open, High, Low, Close, Volume) data at various timeframes | Technical analysis, strategy signals |
| Tick Data | Individual price ticks with price and volume information | Real-time trading, detailed market analysis |
| Order Details | Detailed information about orders | Market microstructure analysis |
| Order Queues | Information about order queues | Order flow analysis |
| Transactions | Records of completed transactions | Trade analysis |

## 3. WtDtHelper - Data Processing Utilities

The `WtDtHelper` class provides utilities for converting, reading, and writing market data in different formats:

```mermaid
classDiagram
    class WtDtHelper {
        +dump_bars(binFolder, csvFolder, strFilter)
        +dump_ticks(binFolder, csvFolder, strFilter)
        +trans_csv_bars(csvFolder, binFolder, period)
        +store_bars(barFile, firstBar, count, period)
        +store_ticks(tickFile, firstTick, count)
        +store_order_details(targetFile, firstItem, count)
        +store_order_queues(targetFile, firstItem, count)
        +store_transactions(targetFile, firstItem, count)
        +read_dsb_bars(barFile) WtNpKline
        +read_dmb_bars(barFile) WtNpKline
        +read_dsb_ticks(tickFile) WtNpTicks
        +read_dmb_ticks(tickFile) WtNpTicks
        +read_dsb_order_details(dataFile) WtNpOrdDetails
        +read_dsb_order_queues(dataFile) WtNpOrdQueues
        +read_dsb_transactions(dataFile) WtNpTransactions
        +resample_bars(barFile, period, times, fromTime, endTime, sessInfo)
    }
```

Sources: [wtpy/wrapper/WtDtHelper.py:18-270](wtpy/wrapper/WtDtHelper.py:18-270)

### 3.1 Data Conversion Functions

`WtDtHelper` provides functions for converting between CSV and binary formats:

- **dump_bars/dump_ticks** - Convert binary (DSB) data to CSV format
- **trans_csv_bars** - Convert CSV bars to DSB format
- **store_bars/store_ticks** - Store data directly in DSB format

### 3.2 Data Reading Functions

Functions to read data from binary storage:

- **read_dsb_bars/read_dmb_bars** - Read K-line bars from binary files
- **read_dsb_ticks/read_dmb_ticks** - Read tick data from binary files
- **read_dsb_order_details/read_dsb_order_queues/read_dsb_transactions** - Read specialized market data

### 3.3 Data Manipulation

Advanced data processing capabilities:

- **resample_bars** - Create new timeframes from existing K-line data (e.g., convert 1-minute bars to 5-minute bars)

## 4. WtDtServo - Data Access Service

`WtDtServo` provides a high-level service for accessing market data stored in the system:

```mermaid
classDiagram
    class WtDtServo {
        -__config__ dict
        -__cfg_commited__ bool
        -local_api WtDtServoApi
        -logCfg str
        +setBasefiles(folder, commfile, contractfile, sessionfile, holidayfile)
        +setStorage(path)
        +commitConfig()
        +get_bars(code, period, fromTime, endTime, session) WtNpKline
        +get_ticks(code, fromTime, endTime, count) WtNpTicks
        +get_contracts()
    }
```

Sources: [wtpy/WtDtServo.py:7-97](wtpy/WtDtServo.py:7-97)

### 4.1 Configuration

Before using `WtDtServo`, it must be configured with information about:

- **Base files** - Reference data about commodities, contracts, trading sessions, and holidays
- **Storage path** - Location where market data is stored

```python
from wtpy import WtDtServo

# Get the singleton instance
dtServo = WtDtServo()

# Set up base files
dtServo.setBasefiles(
    folder="./common/",
    commfile="commodities.json",
    contractfile="contracts.json",
    sessionfile="sessions.json",
    holidayfile="holidays.json"
)

# Set storage path
dtServo.setStorage("./storage/")

# Commit configuration
dtServo.commitConfig()
```

### 4.2 Data Retrieval

After configuration, `WtDtServo` provides methods to retrieve market data:

- **get_bars** - Retrieve historical K-line data for a given instrument and timeframe
- **get_ticks** - Retrieve historical tick data for a given instrument
- **get_contracts** - Get information about available contracts

## 5. Data Flow in wtpy

The following diagram illustrates how data flows through the wtpy system:

```mermaid
sequenceDiagram
    participant External as "External Data Source"
    participant Helper as "WtDtHelper"
    participant Storage as "WtDataStorage"
    participant Servo as "WtDtServo"
    participant Strategy as "Trading Strategy"
    
    External->>Helper: Raw market data
    Helper->>Helper: Format conversion
    Helper->>Storage: Store in binary format
    Strategy->>Servo: Request historical data
    Servo->>Storage: Retrieve data
    Storage->>Servo: Return binary data
    Servo->>Strategy: Return structured data (WtNpKline/WtNpTicks)
    
    note over Strategy: Process data for<br/>trading decisions
```

Sources: [wtpy/wrapper/WtDtHelper.py](wtpy/wrapper/WtDtHelper.py), [wtpy/WtDtServo.py](wtpy/WtDtServo.py)

## 6. Data Structures

wtpy uses specialized NumPy-based data structures to efficiently handle market data:

| Class | Description | Used For |
|-------|-------------|----------|
| `WtNpKline` | Contains OHLCV data in an optimized NumPy array | K-line bar data |
| `WtNpTicks` | Contains tick data in an optimized NumPy array | Tick data |
| `WtNpOrdDetails` | Contains order details | Order details data |
| `WtNpOrdQueues` | Contains order queue information | Order queue data |
| `WtNpTransactions` | Contains transaction records | Transaction data |

These structures provide both efficient storage and convenient access to data through NumPy's powerful array manipulation capabilities.

## 7. Common Use Cases

### 7.1 Converting Historical Data

To convert historical CSV data to wtpy's binary format:

```python
from wtpy.wrapper import WtDtHelper

# Create helper instance
helper = WtDtHelper()

# Convert CSV bars to binary format
helper.trans_csv_bars(
    csvFolder="./csv_data/",
    binFolder="./storage/",
    period="m1"  # m1 = 1-minute bars, can also be m5, d (daily), etc.
)
```

### 7.2 Retrieving Data for Backtesting

To retrieve historical bar data for backtesting or analysis:

```python
from wtpy import WtDtServo

# Get the singleton instance
dtServo = WtDtServo()

# Configure (as shown in earlier example)
# ...

# Get 1-minute bars for a specific period
bars = dtServo.get_bars(
    code="SHFE.au.2106",  # Contract code
    period="m1",         # 1-minute bars
    fromTime=202101010900,  # Format: YYYYMMDDHHMM
    endTime=202101011500,
    session="TRADING"    # Session type
)

# Access the data as a numpy array
numpy_data = bars.ndarray
```

## Summary

The data management system in wtpy provides a comprehensive solution for handling market data needed for trading strategies. It uses efficient binary storage formats, provides utilities for data conversion and manipulation, and offers a high-level service for easy data access. The integration between the data management components and the trading engine enables seamless use of historical and real-time data in trading strategies.

---

# Page: Data Access and Storage

# Data Access and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/WtDtEngine.py](wtpy/WtDtEngine.py)
- [wtpy/WtDtServo.py](wtpy/WtDtServo.py)
- [wtpy/wrapper/PlatformHelper.py](wtpy/wrapper/PlatformHelper.py)
- [wtpy/wrapper/WtDtHelper.py](wtpy/wrapper/WtDtHelper.py)
- [wtpy/wrapper/WtDtServoApi.py](wtpy/wrapper/WtDtServoApi.py)
- [wtpy/wrapper/WtDtWrapper.py](wtpy/wrapper/WtDtWrapper.py)
- [wtpy/wrapper/WtExecApi.py](wtpy/wrapper/WtExecApi.py)
- [wtpy/wrapper/WtMQWrapper.py](wtpy/wrapper/WtMQWrapper.py)
- [wtpy/wrapper/linux/libWtDataStorage.so](wtpy/wrapper/linux/libWtDataStorage.so)
- [wtpy/wrapper/x64/WtDataStorage.dll](wtpy/wrapper/x64/WtDataStorage.dll)
- [wtpy/wrapper/x86/WtDataStorage.dll](wtpy/wrapper/x86/WtDataStorage.dll)

</details>



This page documents the data access and storage systems in the WonderTrader Python framework (wtpy). It explains how market data is stored, retrieved, and managed within the framework. For information about data services and data delivery, see [Data Service](#7.2).

## Overview

The WonderTrader data access and storage system provides a comprehensive solution for storing, retrieving, and processing financial market data. It supports multiple data formats and offers high-performance access to historical and real-time market data through a combination of native storage engines and Python interfaces.

The system is designed to efficiently handle various types of financial data including:
- Bar/Kline data (candlestick data at different time intervals)
- Tick data (individual trade ticks)
- Order details
- Order queues
- Transaction data

Sources: [wtpy/wrapper/WtDtHelper.py:21-25](), [wtpy/WtDtServo.py:8-15]()

## Architecture

### Data Access and Storage Components

```mermaid
flowchart TB
    subgraph "Python API Layer"
        WtDtServo["WtDtServo\nHigh-level data access API"]
        WtDtHelper["WtDtHelper\nData conversion utilities"]
    end
    
    subgraph "Wrapper Layer"
        WtDtServoApi["WtDtServoApi\nC/C++ interface for data access"]
        WtDtWrapper["WtDtWrapper\nC/C++ interface for data engine"]
    end
    
    subgraph "Native Layer"
        WtDataStorage["WtDataStorage\nNative storage engine"]
        WtDtPorter["WtDtPorter\nData processing engine"]
    end

    User["Application Code"] --> WtDtServo
    User --> WtDtHelper
    
    WtDtServo --> WtDtServoApi
    WtDtHelper --> WtDataStorage
    
    WtDtServoApi --> WtDataStorage
    WtDtWrapper --> WtDtPorter
    
    subgraph "Storage"
        BinaryStorage["Binary Storage (.dsb/.dmb files)"]
    end
    
    WtDataStorage --> BinaryStorage
    WtDtPorter --> BinaryStorage
```

Sources: [wtpy/wrapper/WtDtHelper.py:18-35](), [wtpy/WtDtServo.py:8-15](), [wtpy/wrapper/WtDtServoApi.py:12-32]()

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant App as Application
    participant Servo as WtDtServo
    participant API as WtDtServoApi
    participant Storage as WtDataStorage
    participant Files as Binary Files

    Note over App,Files: Data Retrieval Flow
    App->>Servo: get_bars(stdCode, period, ...)
    Servo->>API: get_bars_by_range/count/date
    API->>Storage: Native data retrieval call
    Storage->>Files: Read binary data
    Files-->>Storage: Return raw data
    Storage-->>API: Process & return data
    API-->>Servo: WtNpKline data
    Servo-->>App: Numpy array data

    Note over App,Files: Data Storage Flow
    App->>Servo: store_bars(barFile, data)
    Servo->>WtDtHelper: store_bars()
    WtDtHelper->>Storage: Native storage call
    Storage->>Files: Write binary data
    Files-->>Storage: Confirm completion
    Storage-->>WtDtHelper: Return status
    WtDtHelper-->>App: Success/failure
```

Sources: [wtpy/wrapper/WtDtHelper.py:93-111](), [wtpy/WtDtServo.py:92-146](), [wtpy/wrapper/WtDtServoApi.py:49-82]()

## Data Storage Formats

The WonderTrader framework uses two main binary file formats for efficient storage of market data:

| Format | Description | File Extension | Data Types |
|--------|-------------|---------------|------------|
| DSB | Standard binary storage format | `.dsb` | Bars, Ticks, Order details, Order queues, Transactions |
| DMB | Alternative binary format | `.dmb` | Bars, Ticks |

The system also supports importing from and exporting to CSV format for interoperability with other systems.

Sources: [wtpy/wrapper/WtDtHelper.py:140-186]()

### Binary Storage Structure

```mermaid
flowchart LR
    StorageRoot["Storage Root Directory"] --> CommTypes["Commodity Types"]
    CommTypes --> Contracts["Contract Codes"]
    Contracts --> DataTypes["Data Types (bars/ticks)"]
    DataTypes --> PeriodFolders["Period Folders (for bars)"]
    PeriodFolders --> BinaryFiles["Binary Files (.dsb/.dmb)"]
    
    style StorageRoot fill:none,stroke:black
    style CommTypes fill:none,stroke:black
    style Contracts fill:none,stroke:black
    style DataTypes fill:none,stroke:black
    style PeriodFolders fill:none,stroke:black
    style BinaryFiles fill:none,stroke:black
```

Sources: [wtpy/WtDtServo.py:71-73]()

## Core Components

### WtDataStorage

WtDataStorage is the native storage engine that handles the low-level operations for reading and writing market data. It's implemented as a native library with platform-specific versions for Windows (x86/x64) and Linux.

Key responsibilities:
- Efficient storage and retrieval of market data
- Support for different data formats (DSB, DMB)
- Handling of different data types (bars, ticks, etc.)

Sources: [wtpy/wrapper/x64/WtDataStorage.dll](), [wtpy/wrapper/x86/WtDataStorage.dll](), [wtpy/wrapper/linux/libWtDataStorage.so]()

### WtDtHelper

WtDtHelper provides utilities for data conversion and manipulation. It includes functions for:

- Converting between CSV and binary formats
- Reading and writing binary data files
- Resampling data from one timeframe to another

Key methods:
- `dump_bars` / `dump_ticks`: Export binary data to CSV
- `trans_csv_bars`: Convert CSV to binary format
- `store_bars` / `store_ticks`: Write data to binary files
- `read_dsb_bars` / `read_dmb_bars`: Read bar data from binary files
- `resample_bars`: Convert bars from one timeframe to another

Sources: [wtpy/wrapper/WtDtHelper.py:43-272]()

### WtDtServo

WtDtServo provides a high-level API for data access and retrieval. It's designed to be the primary interface for applications to access market data.

Key features:
- Configuration of data storage paths and base files
- Retrieval of bars and ticks with various parameters
- Support for different data formats and timeframes

Key methods:
- `get_bars`: Retrieve bar data with various filtering options
- `get_ticks`: Retrieve tick data
- `get_order_details` / `get_order_queues` / `get_transactions`: Retrieve market microstructure data

Sources: [wtpy/WtDtServo.py:8-146]()

## Data Access API

### Retrieving Bar Data

The primary method for retrieving bar (K-line) data is through the `get_bars` method of the `WtDtServo` class:

```python
def get_bars(self, stdCode:str, period:str, fromTime:int = None, dataCount:int = None, endTime:int = 0) -> WtNpKline:
```

Parameters:
- `stdCode`: Standard code of the instrument
- `period`: Bar period (e.g., "m1" for 1-minute, "d" for daily)
- `fromTime`: Start time (format depends on period)
- `dataCount`: Number of bars to retrieve
- `endTime`: End time (0 for latest)

Return value:
- `WtNpKline`: A wrapper for NumPy array containing the bar data

Sources: [wtpy/WtDtServo.py:92-115]()

### Retrieving Tick Data

Tick data can be retrieved using the `get_ticks` method:

```python
def get_ticks(self, stdCode:str, fromTime:int = None, dataCount:int = None, endTime:int = 0) -> WtNpTicks:
```

Parameters are similar to `get_bars`.

Sources: [wtpy/WtDtServo.py:117-140]()

### Data Structure

The returned data from `get_bars` and `get_ticks` is wrapped in `WtNpKline` and `WtNpTicks` classes respectively, which provide access to the underlying NumPy arrays. These arrays contain the following data:

For bars (`WtNpKline`):
- Date/time
- Open, high, low, close prices
- Volume
- Turnover
- Open interest

For ticks (`WtNpTicks`):
- Date/time
- Last price
- Volume
- Turnover
- Bid/ask prices and volumes
- Open interest

Sources: [wtpy/wrapper/WtDtServoApi.py:49-82]()

## Storage Management

### Configuration

The storage path and other settings can be configured through the `WtDtServo` class:

```python
def setStorage(self, path:str = "./storage/", adjfactor:str = "adjfactors.json"):
    self.__config__["data"]["store"]["path"] = path
    self.__config__["data"]["store"]["adjfactor"] = adjfactor
```

Sources: [wtpy/WtDtServo.py:71-73]()

### Base Files

Base files containing instrument definitions, trading sessions, and holidays can be configured:

```python
def setBasefiles(self, folder:str="./common/", commfile:str="commodities.json", 
                contractfile:str="contracts.json", holidayfile:str="holidays.json", 
                sessionfile:str="sessions.json", hotfile:str="hots.json"):
```

Sources: [wtpy/WtDtServo.py:38-69]()

### Data Import and Export

Data can be imported from CSV files and exported to CSV format using the `WtDtHelper` class:

```python
# Export bars to CSV
WtDtHelper().dump_bars(binFolder, csvFolder)

# Import bars from CSV
WtDtHelper().trans_csv_bars(csvFolder, binFolder, period)
```

Sources: [wtpy/wrapper/WtDtHelper.py:43-68]()

## Integration with Data Engine

The data storage system integrates with the data engine (`WtDtEngine`) to support real-time data processing and storage.

```mermaid
flowchart TB
    subgraph "Data Sources"
        ExtParsers["Extended Parsers\n(Data Feeds)"]
    end
    
    subgraph "Data Engine"
        WtDtEngine["WtDtEngine\nData flow management"]
        WtDtWrapper["WtDtWrapper\nNative interface"]
    end
    
    subgraph "Storage"
        WtDataStorage["WtDataStorage\nNative storage engine"]
        BinaryFiles["Binary Files (.dsb/.dmb)"]
    end
    
    ExtParsers --> WtDtEngine
    WtDtEngine --> WtDtWrapper
    WtDtWrapper --> WtDataStorage
    WtDataStorage --> BinaryFiles
    
    subgraph "Data Access"
        WtDtServo["WtDtServo\nData access API"]
    end
    
    WtDtServo --> WtDataStorage
    Applications["Applications"] --> WtDtServo
```

Sources: [wtpy/WtDtEngine.py:7-83](), [wtpy/wrapper/WtDtWrapper.py:9-15]()

## Platform Compatibility

The data storage system is designed to be cross-platform, with support for:
- Windows (both 32-bit and 64-bit)
- Linux

The appropriate native libraries are automatically loaded based on the platform using the `PlatformHelper` class.

Sources: [wtpy/wrapper/PlatformHelper.py:4-45]()

## Summary

The WonderTrader data access and storage system provides a comprehensive solution for managing financial market data. With its efficient binary storage formats, high-level API, and cross-platform compatibility, it offers a powerful foundation for developing trading strategies and applications.

Key advantages:
- Efficient binary storage for high-performance data access
- Support for various data types and timeframes
- Cross-platform compatibility
- Integration with the broader WonderTrader framework
- NumPy-compatible data structures for easy integration with data analysis tools

---

# Page: Data Service

# Data Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/WtDtEngine.py](wtpy/WtDtEngine.py)
- [wtpy/wrapper/PlatformHelper.py](wtpy/wrapper/PlatformHelper.py)
- [wtpy/wrapper/WtDtWrapper.py](wtpy/wrapper/WtDtWrapper.py)
- [wtpy/wrapper/WtExecApi.py](wtpy/wrapper/WtExecApi.py)
- [wtpy/wrapper/WtMQWrapper.py](wtpy/wrapper/WtMQWrapper.py)
- [wtpy/wrapper/linux/libWtDtServo.so](wtpy/wrapper/linux/libWtDtServo.so)
- [wtpy/wrapper/x64/WtDtServo.dll](wtpy/wrapper/x64/WtDtServo.dll)
- [wtpy/wrapper/x86/WtDtServo.dll](wtpy/wrapper/x86/WtDtServo.dll)

</details>



The Data Service is a core component of the WonderTrader Python framework (wtpy) responsible for providing market data to trading and backtesting engines. It offers a standardized interface for accessing historical and real-time market data across different financial instruments and timeframes. This page covers the WtDtServo component and its Python wrappers, which together form the data delivery system of the framework.

For information about data access and storage mechanisms, see [Data Access and Storage](#7.1). For information about platform integration with data sources, see [Market Data Parsers](#9.2).

## Overview

The Data Service component (WtDtServo) acts as an intermediary between raw market data storage and the trading/backtesting engines. It processes data requests, retrieves the appropriate data, and delivers it in a standardized format regardless of the original data source.

Key features of the Data Service include:
- Providing tick and bar data for different instruments
- Supporting various time frames for bar data (1m, 5m, 15m, 30m, 1h, daily, etc.)
- Offering a consistent interface regardless of the underlying data source
- Enabling extensibility through custom data parsers and dumpers

Sources: [wtpy/wrapper/WtDtWrapper.py:10-17](), [wtpy/WtDtEngine.py:6-13]()

## Architecture

### Component Placement

Data Service sits between the data storage layer and the trading/backtesting engines, providing an abstraction over the data access mechanisms.

```mermaid
flowchart TB
    subgraph "Data Sources"
        ExtData["External Data Sources"]
        DataStorage["WtDataStorage"]
    end
    
    subgraph "Data Service Layer"
        WtDtServo["WtDtServo\n(Native Library)"]
        WtDtWrapper["WtDtWrapper\n(Python Wrapper)"]
        WtDtEngine["WtDtEngine\n(Python Engine)"]
    end
    
    subgraph "Trading Engine"
        WtEngine["WtEngine\n(Trading Engine)"]
        WtBtEngine["WtBtEngine\n(Backtesting Engine)"]
    end
    
    DataStorage --> WtDtServo
    WtDtServo --> WtDtWrapper
    WtDtWrapper --> WtDtEngine
    WtDtEngine --> WtEngine
    WtDtEngine --> WtBtEngine
```

Sources: [wtpy/wrapper/WtDtWrapper.py:9-17](), [wtpy/WtDtEngine.py:6-13]()

### Internal Structure

The Data Service consists of both native components (C/C++ libraries) and Python wrappers:

```mermaid
classDiagram
    class WtDtServo {
        Native C++ Component
        Provides actual data retrieval functionality
    }
    
    class WtDtWrapper {
        Singleton
        __wrapper__: WtDtWrapper
        api: CDLL
        ver: String
        initialize()
        run_datakit()
        write_log()
        create_extended_parser()
        create_extended_dumper()
    }
    
    class WtDtEngine {
        Singleton
        __wrapper__: WtDtWrapper
        __ext_parsers__: Dictionary
        __ext_dumpers__: Dictionary
        initialize()
        run()
        add_exetended_parser()
        add_extended_data_dumper()
        push_quote_from_extended_parser()
    }
    
    class BaseExtParser {
        <<interface>>
        id()
        init()
        connect()
        disconnect()
    }
    
    class BaseExtDataDumper {
        <<interface>>
        id()
        dump_his_bars()
        dump_his_ticks()
    }
    
    WtDtEngine --* WtDtWrapper : contains
    WtDtWrapper --* WtDtServo : wraps
    WtDtEngine --o BaseExtParser : manages
    WtDtEngine --o BaseExtDataDumper : manages
```

Sources: [wtpy/wrapper/WtDtWrapper.py:9-17](), [wtpy/WtDtEngine.py:6-13]()

## Data Flow

The Data Service processes both incoming and outgoing data flows:

```mermaid
sequenceDiagram
    participant Trading as "Trading/Backtesting Engine"
    participant Engine as "WtDtEngine"
    participant Wrapper as "WtDtWrapper"
    participant Native as "WtDtServo (Native)"
    participant Storage as "Data Storage"
    participant ExtParser as "Extended Parser"
    
    %% Data Request Flow
    Trading->>Engine: Request data (bars/ticks)
    Engine->>Wrapper: Forward request
    Wrapper->>Native: Call native function
    Native->>Storage: Retrieve data
    Storage-->>Native: Return data
    Native-->>Wrapper: Return data via callback
    Wrapper-->>Engine: Process data
    Engine-->>Trading: Deliver data
    
    %% Extended Parser Flow
    ExtParser->>Engine: Push new market data
    Engine->>Wrapper: push_quote_from_extended_parser()
    Wrapper->>Native: parser_push_quote()
    Native->>Storage: Store data
```

Sources: [wtpy/wrapper/WtDtWrapper.py:62-64](), [wtpy/WtDtEngine.py:55-63]()

## Using the Data Service

### Initialization

To use the Data Service, you need to first initialize the WtDtEngine:

```python
from wtpy.WtDtEngine import WtDtEngine

# Create a singleton instance
dtEngine = WtDtEngine()

# Initialize with configuration file
dtEngine.initialize(
    cfgfile="dtcfg.yaml",      # Data service configuration
    logprofile="logcfgdt.yaml" # Logging configuration
)

# Run the data engine
dtEngine.run(bAsync=False)     # Set to True for non-blocking execution
```

Sources: [wtpy/WtDtEngine.py:14-35]()

### Configuration

The Data Service is configured using a YAML file, typically named `dtcfg.yaml`. The configuration specifies:

- Data source paths and types
- Supported instruments
- Cache settings
- Data preprocessing rules

## Extending the Data Service

### Custom Data Parsers

You can extend the Data Service with custom parsers to handle new data sources:

```python
from wtpy.ExtModuleDefs import BaseExtParser

class MyCustomParser(BaseExtParser):
    def __init__(self, id):
        self.__id__ = id
        
    def id(self):
        return self.__id__
        
    def init(self, engine):
        # Initialize the parser
        pass
        
    def connect(self):
        # Connect to data source
        pass
    
    def disconnect(self):
        # Disconnect from data source
        pass
        
    def release(self):
        # Release resources
        pass

# Add the parser to the engine
dtEngine = WtDtEngine()
parser = MyCustomParser("MyParser")
dtEngine.add_exetended_parser(parser)
```

Sources: [wtpy/WtDtEngine.py:37-46](), [wtpy/wrapper/WtDtWrapper.py:81-95]()

### Custom Data Dumpers

You can also create custom data dumpers to export data to external systems:

```python
from wtpy.ExtModuleDefs import BaseExtDataDumper

class MyCustomDumper(BaseExtDataDumper):
    def __init__(self, id):
        self.__id__ = id
    
    def id(self):
        return self.__id__
    
    def dump_his_bars(self, barList):
        # Process and export bar data
        pass
    
    def dump_his_ticks(self, tickList):
        # Process and export tick data
        pass

# Add the dumper to the engine
dtEngine = WtDtEngine()
dumper = MyCustomDumper("MyDumper")
dtEngine.add_extended_data_dumper(dumper)
```

Sources: [wtpy/WtDtEngine.py:65-74](), [wtpy/wrapper/WtDtWrapper.py:75-79]()

## Technical Details

### Native Libraries

The Data Service relies on platform-specific native libraries:

| Platform | Library File |
|----------|-------------|
| Windows x86 | WtDtServo.dll |
| Windows x64 | WtDtServo.dll |
| Linux | libWtDtServo.so |

The appropriate library is loaded based on the platform and Python architecture:

```python
def getModule(moduleName:str, subdir:str="") -> str:
    if isWindows():  # Windows platform
        ext = ".dll"
        if isPythonX64():
            dllname = "x64/"
        else:
            dllname = "x86/"
    else:  # Linux platform
        dllname = "linux/"
        prefix = "lib"
        ext = ".so"
    
    dllname += prefix + moduleName + ext
    return dllname
```

Sources: [wtpy/wrapper/PlatformHelper.py:18-37]()

### Cross-Platform Compatibility

The Data Service handles platform differences through the PlatformHelper utility:

```python
def auto_encode(s:str) -> bytes:
    if isWindows():
        return bytes(s, encoding="utf-8").decode('utf-8').encode('gbk')
    else:
        return bytes(s, encoding="utf-8")
```

This ensures consistent behavior across Windows (which uses GBK encoding) and Linux (which uses UTF-8).

Sources: [wtpy/wrapper/PlatformHelper.py:39-44]()

## Integration with Other Components

The Data Service integrates with other WonderTrader components:

- **Trading Engine (WtEngine)**: Receives real-time market data for active trading
- **Backtesting Engine (WtBtEngine)**: Receives historical data for backtesting
- **Data Storage**: The backend storage system containing market data
- **Extended Parsers**: Custom modules that feed data into the system
- **Extended Dumpers**: Custom modules that export data out of the system

This architecture allows for a flexible and extensible data handling system that can adapt to various data sources and trading strategies.

Sources: [wtpy/WtDtEngine.py:1-82]()

---

# Page: Optimization Tools

# Optimization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/apps/WtCCLoader.py](wtpy/apps/WtCCLoader.py)
- [wtpy/apps/WtCtaGAOptimizer.py](wtpy/apps/WtCtaGAOptimizer.py)
- [wtpy/apps/WtCtaOptimizer.py](wtpy/apps/WtCtaOptimizer.py)
- [wtpy/apps/WtHftOptimizer.py](wtpy/apps/WtHftOptimizer.py)
- [wtpy/apps/WtHotPicker.py](wtpy/apps/WtHotPicker.py)
- [wtpy/apps/__init__.py](wtpy/apps/__init__.py)

</details>



The WonderTrader Python framework (wtpy) includes a suite of optimization tools designed to help traders find optimal trading parameters and manage trading contracts efficiently. These tools work in conjunction with the backtesting engine to improve strategy performance through systematic parameter tuning and contract selection.

## Overview

The optimization tools in wtpy consist of three parameter optimizers and a hot contract selection tool:

1. **Strategy Parameter Optimizers**:
   - `WtCtaOptimizer`: For CTA (Commodity Trading Advisor) strategies
   - `WtHftOptimizer`: For HFT (High-Frequency Trading) strategies 
   - `WtCtaGAOptimizer`: Genetic algorithm-based optimizer for CTA strategies

2. **Hot Contract Selection Tool**:
   - `WtHotPicker`: For identifying actively traded futures contracts

```mermaid
graph TB
    subgraph "Optimization Tools"
        WtCtaOptimizer["WtCtaOptimizer<br/>(CTA Strategy Optimizer)"]
        WtHftOptimizer["WtHftOptimizer<br/>(HFT Strategy Optimizer)"]
        WtCtaGAOptimizer["WtCtaGAOptimizer<br/>(Genetic Algorithm Optimizer)"]
        WtHotPicker["WtHotPicker<br/>(Hot Contract Selector)"]
    end
    
    subgraph "Backtesting System"
        WtBtEngine["WtBtEngine<br/>(Backtesting Engine)"]
        WtBtAnalyst["WtBtAnalyst<br/>(Backtest Analyzer)"]
    end
    
    subgraph "Data Sources"
        ExchangeData["Exchange Data<br/>(CFFEX/SHFE/DCE/CZCE/INE)"]
        LocalSnapshots["Local Snapshot Files"]
    end
    
    WtCtaOptimizer --> WtBtEngine
    WtHftOptimizer --> WtBtEngine
    WtCtaGAOptimizer --> WtBtEngine
    
    WtBtEngine --> WtBtAnalyst
    WtBtAnalyst --> WtCtaOptimizer
    WtBtAnalyst --> WtHftOptimizer
    WtBtAnalyst --> WtCtaGAOptimizer
    
    ExchangeData --> WtHotPicker
    LocalSnapshots --> WtHotPicker
```

Sources: [wtpy/apps/__init__.py:1-10]()

## Strategy Parameter Optimizers

### Common Functionality

All strategy optimizers share a similar interface and core functionality:

```mermaid
classDiagram
    class ParamInfo {
        +name: str
        +start_val: float
        +end_val: float
        +step_val: float
        +ndigits: int
        +val_list: list
        +gen_array()
    }
    
    class BaseOptimizer {
        +worker_num: int
        +mutable_params: dict
        +fixed_params: dict
        +env_params: dict
        +add_mutable_param()
        +add_listed_param()
        +add_fixed_param()
        +set_strategy()
        +config_backtest_env()
        +config_backtest_time()
        +go()
        +analyze()
    }
    
    BaseOptimizer --> ParamInfo: uses
    
    class WtCtaOptimizer {
        +set_cpp_strategy()
        +__gen_tasks__()
        +__ayalyze_result__()
    }
    
    class WtHftOptimizer {
        +set_cpp_strategy()
        +__gen_tasks__()
        +__ayalyze_result__()
    }
    
    class WtCtaGAOptimizer {
        +population_size: int
        +ngen_size: int
        +cx_prb: float
        +mut_prb: float
        +set_optimizing_target()
        +set_optimizing_func()
        +run_ga_optimizer()
    }
    
    BaseOptimizer <|-- WtCtaOptimizer
    BaseOptimizer <|-- WtHftOptimizer
    BaseOptimizer <|-- WtCtaGAOptimizer
```

Sources: [wtpy/apps/WtCtaOptimizer.py:17-23](), [wtpy/apps/WtHftOptimizer.py:28-56](), [wtpy/apps/WtCtaGAOptimizer.py:30-58]()

### Parameter Definition

The optimizers allow you to define three types of parameters:

1. **Mutable parameters**: Parameters that vary within a range (start value, end value, step size)
2. **Listed parameters**: Parameters with specific discrete values
3. **Fixed parameters**: Parameters that remain constant across all optimization runs

For example, to define a mutable parameter:

```python
optimizer.add_mutable_param("atrWindow", 10, 30, 2)  # name, start, end, step
```

Sources: [wtpy/apps/WtCtaOptimizer.py:259-269](), [wtpy/apps/WtHftOptimizer.py:77-87](), [wtpy/apps/WtCtaGAOptimizer.py:104-115]()

### CTA Strategy Optimizer (WtCtaOptimizer)

The `WtCtaOptimizer` is designed for optimizing Commodity Trading Advisor (CTA) strategy parameters. It generates all possible combinations of parameter values and runs backtests in parallel to find the optimal parameters.

Key features:

- **Parallel processing**: Uses multiple worker processes for faster optimization
- **Notification system**: Optional notification of optimization progress
- **Comprehensive analysis**: Generates detailed performance metrics for each parameter set
- **CSV export**: Outputs results to CSV for further analysis

Usage workflow:

```mermaid
sequenceDiagram
    participant User
    participant Optimizer as WtCtaOptimizer
    participant Engine as WtBtEngine
    participant Analyst as WtBtAnalyst
    
    User->>Optimizer: Create optimizer(worker_num)
    User->>Optimizer: add_mutable_param(name, start, end, step)
    User->>Optimizer: add_fixed_param(name, value)
    User->>Optimizer: set_strategy(StrategyClass, name_prefix)
    User->>Optimizer: config_backtest_env(deps_dir, cfg_file)
    User->>Optimizer: config_backtest_time(start_time, end_time)
    
    User->>Optimizer: go()
    activate Optimizer
    
    Optimizer->>Optimizer: __gen_tasks__(marker_file)
    
    loop For each parameter combination
        Optimizer->>Engine: Create engine
        Optimizer->>Engine: init(deps_dir, cfg_file)
        Optimizer->>Engine: configBacktest(start_time, end_time)
        Optimizer->>Engine: set_cta_strategy(strategy)
        Optimizer->>Engine: run_backtest()
        Engine->>Engine: Execute backtest
        Optimizer->>Analyst: Analyze results
    end
    
    Optimizer->>User: Return optimization summary
    deactivate Optimizer
```

Sources: [wtpy/apps/WtCtaOptimizer.py:236-544]()

### HFT Strategy Optimizer (WtHftOptimizer)

The `WtHftOptimizer` is specifically designed for High-Frequency Trading (HFT) strategies. It works similarly to the CTA optimizer but has specific metrics relevant to HFT strategies, such as holding periods measured in seconds rather than bars.

Key differences from the CTA optimizer:

- Analysis metrics tailored for HFT strategies
- Measures trade durations in seconds rather than bars
- Incorporates volatility and Sharpe/Calmar ratios in the analysis

Sources: [wtpy/apps/WtHftOptimizer.py:57-502]()

### Genetic Algorithm Optimizer (WtCtaGAOptimizer)

The `WtCtaGAOptimizer` uses genetic algorithms to efficiently search the parameter space instead of exhaustively testing all combinations. This can be much more efficient for strategies with many parameters or large parameter ranges.

Key features:

- **Evolutionary optimization**: Uses genetic algorithms from the DEAP library
- **Customizable fitness function**: Allows setting specific optimization targets
- **Population-based search**: Maintains a population of parameter sets that evolve over iterations
- **Selection, crossover, and mutation**: Uses these genetic operations to explore the parameter space

GA optimization process:

```mermaid
graph TD
    Start["Initialize Population<br/>(Random Parameter Sets)"] --> Evaluate["Evaluate Fitness<br/>(Run Backtests)"]
    Evaluate --> Selection["Selection<br/>(Choose Best Individuals)"]
    Selection --> Crossover["Crossover<br/>(Combine Parameters)"]
    Crossover --> Mutation["Mutation<br/>(Random Parameter Changes)"]
    Mutation --> NewGen["Create New Generation"]
    NewGen --> Converged{"Converged or<br/>Max Generations?"}
    Converged -->|No| Evaluate
    Converged -->|Yes| Result["Return Best Parameters"]
```

Sources: [wtpy/apps/WtCtaGAOptimizer.py:65-596]()

## Hot Contract Selection (WtHotPicker)

`WtHotPicker` is a tool for automatically selecting the most actively traded futures contracts (hot contracts) based on trading volume and open interest data. This is particularly useful for continuous backtesting and trading of futures contracts that expire periodically.

Features:

- **Multiple data sources**: Can fetch data from exchange websites or local snapshot files
- **Multiple exchanges**: Supports major Chinese futures exchanges (CFFEX, SHFE, CZCE, DCE, INE)
- **Automatic switching**: Determines when to switch between contracts based on volume/open interest
- **Email notification**: Can notify users when hot contracts change

Hot contract selection process:

```mermaid
graph TD
    subgraph "Data Collection"
        D1["Fetch Exchange Data<br/>(Volume & Open Interest)"] --> D2["Cache Data by Exchange"]
    end
    
    subgraph "Hot Contract Selection"
        H1["Sort Contracts by<br/>Volume/Open Interest"] --> H2["Identify Current Hot<br/>and Second Hot Contracts"]
        H2 --> H3["Determine Switch<br/>Conditions"]
        H3 --> H4["Generate Switch Rules"]
    end
    
    subgraph "Output & Notification"
        O1["Update Hot Contract Files"] --> O2["Update Mapping Files"]
        O2 --> O3["Send Email Notifications<br/>(Optional)"]
    end
    
    D2 --> H1
    H4 --> O1
```

Usage example:

```python
# Create hot picker with file paths
picker = WtHotPicker(markerFile="marker.json", hotFile="hots.json", secFile="seconds.json")

# Set cache monitor (data source)
cache_monitor = WtCacheMonExchg()  # or WtCacheMonSS for snapshot files
picker.set_cacher(cache_monitor)

# Execute hot contract selection
picker.execute_rebuild(beginDate=datetime(2020, 1, 1), endDate=datetime.now())
```

Sources: [wtpy/apps/WtHotPicker.py:617-912]()

## Detailed Workflow: Parameter Optimization

The parameter optimization process consists of these key steps:

1. **Parameter space definition**: Define mutable and fixed parameters
2. **Task generation**: Generate all parameter combinations to test
3. **Parallel execution**: Run backtests with different parameters in parallel
4. **Analysis**: Analyze backtest results for each parameter set
5. **Summary**: Generate a comprehensive summary of optimization results

```mermaid
flowchart TD
    subgraph "1. Parameter Definition"
        P1["Define Parameter Ranges"] --> P2["Set Strategy Type"]
        P2 --> P3["Configure Backtest Environment"]
    end
    
    subgraph "2. Task Generation"
        T1["Generate All Parameter Combinations"] --> T2["Create Named Strategy Instances"]
        T2 --> T3["Partition Tasks for Workers"]
    end
    
    subgraph "3. Parallel Execution"
        E1["Initialize Worker Processes"] --> E2["Execute Backtests"]
        E2 --> E3["Store Individual Results"]
    end
    
    subgraph "4. Result Analysis"
        A1["Collect All Results"] --> A2["Calculate Performance Metrics"]
        A2 --> A3["Rank Parameter Sets"]
    end
    
    P3 --> T1
    T3 --> E1
    E3 --> A1
    A3 --> Output["Export to CSV"]
```

Sources: [wtpy/apps/WtCtaOptimizer.py:430-508](), [wtpy/apps/WtHftOptimizer.py:419-465](), [wtpy/apps/WtCtaGAOptimizer.py:442-543]()

## Integration with Backtesting System

The optimization tools integrate tightly with the WonderTrader backtesting system, specifically:

1. They use `WtBtEngine` to execute backtests for each parameter set
2. They use `WtBtAnalyst` or custom analysis functions to evaluate backtest results
3. They share configuration with the backtesting system (directories, files, etc.)

```mermaid
graph TB
    subgraph "Optimization Tools"
        WtCtaOptimizer --> BacktestConfig
        WtHftOptimizer --> BacktestConfig
        WtCtaGAOptimizer --> BacktestConfig
    end
    
    subgraph "Backtesting System"
        BacktestConfig["Backtest Configuration"] --> WtBtEngine
        WtBtEngine --> BacktestResults["Backtest Results<br/>(CSV Files)"]
    end
    
    subgraph "Analysis"
        BacktestResults --> WtBtAnalyst
        WtBtAnalyst --> PerformanceMetrics["Performance Metrics"]
    end
    
    PerformanceMetrics --> OptimizationResult["Optimization Results<br/>(Parameter Rankings)"]
```

Sources: [wtpy/apps/WtCtaOptimizer.py:60-144](), [wtpy/apps/WtHftOptimizer.py:339-417](), [wtpy/apps/WtCtaGAOptimizer.py:224-439]()

## Performance Metrics

The optimization tools calculate and compare various performance metrics to rank parameter sets:

| Metric Category | CTA Metrics | HFT Metrics |
|-----------------|-------------|-------------|
| Return Metrics | Total Return, Annual Return | Total Return, Annual Return |
| Risk Metrics | Maximum Drawdown, Calmar Ratio, Sharpe Ratio | Maximum Drawdown, Volatility, Calmar Ratio, Sharpe Ratio |
| Trade Metrics | Win Rate, Win/Loss Ratio, Average Profit | Win Rate, Win/Loss Ratio, Average Profit |
| Holding Metrics | Average Winning Bars, Average Losing Bars | Average Winning Duration (s), Average Losing Duration (s) |
| Consistency Metrics | Max Consecutive Wins, Max Consecutive Losses | Max Consecutive Wins, Max Consecutive Losses |

Sources: [wtpy/apps/WtCtaOptimizer.py:110-143](), [wtpy/apps/WtHftOptimizer.py:224-317](), [wtpy/apps/WtCtaGAOptimizer.py:352-434]()

## Usage Examples

### Basic CTA Optimization Example

```python
from wtpy.apps import WtCtaOptimizer
from Strategies.DualThrust import StraDualThrust

# Create optimizer with 8 worker processes
optimizer = WtCtaOptimizer(worker_num=8)

# Define parameters
optimizer.add_mutable_param("k1", 0.1, 1.0, 0.1, ndigits=1)
optimizer.add_mutable_param("k2", 0.1, 1.0, 0.1, ndigits=1)
optimizer.add_fixed_param("days", 10)

# Set strategy
optimizer.set_strategy(StraDualThrust, "dt_")

# Configure backtest environment
optimizer.config_backtest_env(deps_dir="./common/", cfgfile="configbt.yaml")
optimizer.config_backtest_time(202101010930, 202112311500)

# Run optimization
optimizer.go()
```

### Hot Contract Selection Example

```python
from wtpy.apps import WtHotPicker, WtCacheMonExchg
import datetime

# Create hot picker
picker = WtHotPicker(markerFile="marker.json", hotFile="hots.json", secFile="seconds.json")

# Set cache monitor
cache_monitor = WtCacheMonExchg()
picker.set_cacher(cache_monitor)

# Execute rebuild for all exchanges
exchanges = ["CFFEX", "SHFE", "CZCE", "DCE", "INE"]
picker.execute_rebuild(
    beginDate=datetime.datetime(2020, 1, 1),
    endDate=datetime.datetime.now(),
    exchanges=exchanges
)
```

Sources: [wtpy/apps/WtCtaOptimizer.py:430-435](), [wtpy/apps/WtHotPicker.py:833-912]()

## Conclusion

The optimization tools in wtpy provide powerful capabilities for systematically improving trading strategies through parameter optimization and efficient contract selection. These tools integrate seamlessly with the backtesting engine to create a complete workflow from strategy development to optimization to deployment.

For detailed information on backtesting, see [Backtesting](#5).
For information on strategy development, see [Strategy Development](#4).

---

# Page: Strategy Optimizers

# Strategy Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/apps/WtCCLoader.py](wtpy/apps/WtCCLoader.py)
- [wtpy/apps/WtCtaGAOptimizer.py](wtpy/apps/WtCtaGAOptimizer.py)
- [wtpy/apps/WtCtaOptimizer.py](wtpy/apps/WtCtaOptimizer.py)
- [wtpy/apps/WtHftOptimizer.py](wtpy/apps/WtHftOptimizer.py)
- [wtpy/apps/WtHotPicker.py](wtpy/apps/WtHotPicker.py)
- [wtpy/apps/__init__.py](wtpy/apps/__init__.py)

</details>



This document details the Strategy Optimizer components in the wtpy framework, which allow traders to systematically search for optimal parameter combinations for their trading strategies. The optimizers support different strategy types and optimization techniques to fine-tune strategy performance.

For information about backtest analysis, see [Backtest Analysis](#5.2).

## 1. Overview

Strategy optimization is a critical part of trading system development. The wtpy framework provides specialized optimizers to help traders find the best parameters for their strategies by running multiple backtests with different parameter combinations and analyzing the results.

```mermaid
graph TD
    subgraph "Strategy Optimizers"
        WtCtaOptimizer["WtCtaOptimizer<br/>(CTA Strategy Optimizer)"]
        WtHftOptimizer["WtHftOptimizer<br/>(HFT Strategy Optimizer)"]
        WtCtaGAOptimizer["WtCtaGAOptimizer<br/>(Genetic Algorithm Optimizer)"]
    end
    
    subgraph "Backtest Engine"
        WtBtEngine["WtBtEngine"]
    end
    
    subgraph "Analysis Tools"
        WtBtAnalyst["WtBtAnalyst"]
    end
    
    WtCtaOptimizer --> WtBtEngine
    WtHftOptimizer --> WtBtEngine
    WtCtaGAOptimizer --> WtBtEngine
    
    WtBtEngine --> "Output Files"
    "Output Files" --> WtBtAnalyst
    WtCtaOptimizer --> WtBtAnalyst
    WtHftOptimizer --> WtBtAnalyst
    WtCtaGAOptimizer --> WtBtAnalyst
```

Sources: [wtpy/apps/__init__.py:1-10](), [wtpy/apps/WtCtaOptimizer.py:13-15]()

## 2. Common Optimizer Components

All strategy optimizers in wtpy share common components and concepts:

### 2.1 Parameter Information

The `ParamInfo` class is the fundamental building block for parameter definition:

```mermaid
classDiagram
    class ParamInfo {
        +name: str
        +start_val: float
        +end_val: float
        +step_val: float
        +ndigits: int
        +val_list: list
        +gen_array(): list
    }
    
    note for ParamInfo "Generates parameter values\nbased on range or list"
```

Sources: [wtpy/apps/WtCtaOptimizer.py:207-234](), [wtpy/apps/WtHftOptimizer.py:28-55](), [wtpy/apps/WtCtaGAOptimizer.py:30-58]()

### 2.2 Optimizer Base Structure

Each optimizer type shares similar methods and properties:

```mermaid
classDiagram
    class BaseOptimizer {
        +worker_num: int
        +mutable_params: dict
        +fixed_params: dict
        +env_params: dict
        +add_mutable_param()
        +add_listed_param()
        +add_fixed_param() 
        +set_strategy()
        +config_backtest_env()
        +config_backtest_time()
        +go()
        +analyze()
    }
    
    class WtCtaOptimizer
    class WtHftOptimizer
    class WtCtaGAOptimizer
    
    BaseOptimizer <|-- WtCtaOptimizer
    BaseOptimizer <|-- WtHftOptimizer
    BaseOptimizer <|-- WtCtaGAOptimizer
```

Sources: [wtpy/apps/WtCtaOptimizer.py:236-242](), [wtpy/apps/WtHftOptimizer.py:57-76](), [wtpy/apps/WtCtaGAOptimizer.py:65-103]()

## 3. Types of Optimizers

The wtpy framework provides three specialized optimizers:

### 3.1 WtCtaOptimizer

Designed for optimizing Commodity Trading Advisor (CTA) strategies, which typically focus on medium to long-term trading.

#### Key Features:
- Parallel processing with worker processes
- Grid-based parameter search
- Multi-period backtest support
- Notification system for optimization progress

Sources: [wtpy/apps/WtCtaOptimizer.py:236-367](), [wtpy/apps/WtCtaOptimizer.py:430-508]()

### 3.2 WtHftOptimizer

Specialized for High-Frequency Trading (HFT) strategies with focus on metrics relevant to short-term trading.

#### Key Features:
- Extended trade metrics analysis including hold period statistics
- Optimized for rapid backtest execution
- Specialized analysis of high-frequency performance metrics

Sources: [wtpy/apps/WtHftOptimizer.py:57-504]()

### 3.3 WtCtaGAOptimizer

Uses genetic algorithms to optimize CTA strategies, which can be more efficient for large parameter spaces.

#### Key Features:
- Population-based parameter search using evolutionary algorithms
- Customizable genetic algorithm parameters (population size, mutation rate, etc.)
- Fitness function customization
- More efficient search in large parameter spaces

Sources: [wtpy/apps/WtCtaGAOptimizer.py:65-597]()

## 4. Optimization Workflow

The optimization process follows a consistent workflow across all optimizer types:

```mermaid
sequenceDiagram
    participant User
    participant Optimizer as "Strategy Optimizer"
    participant BtEngine as "WtBtEngine"
    participant Analyzer as "Result Analyzer"
    
    User->>Optimizer: 1. Define parameters (add_mutable_param, add_fixed_param)
    User->>Optimizer: 2. Set strategy (set_strategy)
    User->>Optimizer: 3. Configure backtest environment (config_backtest_env)
    User->>Optimizer: 4. Configure backtest time ranges (config_backtest_time)
    User->>Optimizer: 5. Start optimization (go)
    
    Optimizer->>Optimizer: 6. Generate parameter combinations
    
    loop For each parameter set
        Optimizer->>BtEngine: 7. Initialize engine
        Optimizer->>BtEngine: 8. Configure backtest
        Optimizer->>BtEngine: 9. Set strategy with parameters
        Optimizer->>BtEngine: 10. Run backtest
        BtEngine-->>Optimizer: 11. Backtest completed
        Optimizer->>Analyzer: 12. Analyze individual result
    end
    
    Optimizer->>Optimizer: 13. Consolidate all results
    Optimizer->>User: 14. Return summary results
```

Sources: [wtpy/apps/WtCtaOptimizer.py:430-508](), [wtpy/apps/WtHftOptimizer.py:419-466](), [wtpy/apps/WtCtaGAOptimizer.py:442-543]()

## 5. Parameter Definition

All optimizers support two ways of defining parameters to optimize:

### 5.1 Range-Based Parameters

Define parameters with start value, end value, and step size:

```python
optimizer.add_mutable_param("atrPeriod", 10, 30, 5)  # Will test: 10, 15, 20, 25, 30
```

Sources: [wtpy/apps/WtCtaOptimizer.py:259-269](), [wtpy/apps/WtHftOptimizer.py:77-87](), [wtpy/apps/WtCtaGAOptimizer.py:104-115]()

### 5.2 List-Based Parameters

Define parameters with a specific list of values to test:

```python
optimizer.add_listed_param("rsiPeriod", [6, 12, 24])  # Will test only these specific values
```

Sources: [wtpy/apps/WtCtaOptimizer.py:271-278](), [wtpy/apps/WtHftOptimizer.py:89-96](), [wtpy/apps/WtCtaGAOptimizer.py:117-124]()

### 5.3 Fixed Parameters

Define parameters that remain constant across all backtests:

```python
optimizer.add_fixed_param("name", "RSI_Strategy")
```

Sources: [wtpy/apps/WtCtaOptimizer.py:280-288](), [wtpy/apps/WtHftOptimizer.py:98-106](), [wtpy/apps/WtCtaGAOptimizer.py:126-134]()

## 6. Result Analysis and Performance Metrics

Optimization results are analyzed across multiple performance dimensions:

| Category | Metrics |
|----------|---------|
| Return Metrics | Annual Return, Total Return, Daily Win Rate |
| Risk Metrics | Maximum Drawdown, Volatility |
| Ratio Metrics | Sharpe Ratio, Calmar Ratio |
| Trade Metrics | Win Rate, Win/Loss Ratio, Average Profit, Average Loss |
| Trade Patterns | Max Consecutive Wins, Max Consecutive Losses, Average Holding Period |

The analysis results are saved to:
1. Individual strategy summary files (`./outputs_bt/[strategy_name]/summary.json`)
2. Consolidated summary file (`total_summary.csv`)

Sources: [wtpy/apps/WtCtaOptimizer.py:60-143](), [wtpy/apps/WtHftOptimizer.py:224-317](), [wtpy/apps/WtCtaGAOptimizer.py:352-440]()

## 7. Implementation Example

Here's a basic example of using the WtCtaOptimizer:

```python
from wtpy import WtBtEngine
from wtpy.apps import WtCtaOptimizer
from strategies.DualThrust import StraDualThrust

# Create optimizer with 8 parallel processes
optimizer = WtCtaOptimizer(worker_num=8)

# Define parameters to optimize
optimizer.add_mutable_param("k1", 0.1, 1.0, 0.1, ndigits=1)  # From 0.1 to 1.0, step 0.1
optimizer.add_mutable_param("k2", 0.1, 1.0, 0.1, ndigits=1)  # From 0.1 to 1.0, step 0.1
optimizer.add_fixed_param("days", 10)  # Fixed parameter

# Set the strategy
optimizer.set_strategy(StraDualThrust, "DT_Optimizer")

# Configure backtest environment
optimizer.config_backtest_env(
    deps_dir="./common/",
    cfgfile="configbt.yaml",
    storage_type="csv",
    storage_path="./storage/"
)

# Configure backtest time
optimizer.config_backtest_time(201909010930, 202010011500)

# Run optimization
optimizer.go()
```

Sources: [wtpy/apps/WtCtaOptimizer.py:430-508]()

## 8. Advanced Features

### 8.1 Genetic Algorithm Optimization

The `WtCtaGAOptimizer` offers enhanced optimization using genetic algorithms:

```python
from wtpy.apps import WtCtaGAOptimizer
from strategies.DualThrust import StraDualThrust

# Create GA optimizer with customized GA parameters
optimizer = WtCtaGAOptimizer(
    worker_num=2,         # Number of worker processes
    MU=80,                # Number of individuals to select in each generation
    population_size=100,  # Population size
    ngen_size=20,         # Number of generations
    cx_prb=0.9,           # Crossover probability
    mut_prb=0.1           # Mutation probability
)

# Define optimization objective
optimizer.set_optimizing_target("Sharpe")  # Optimize for Sharpe ratio

# Define parameters and run optimization (similar to regular optimizer)
# ...
```

Sources: [wtpy/apps/WtCtaGAOptimizer.py:65-103](), [wtpy/apps/WtCtaGAOptimizer.py:442-543]()

### 8.2 Optimization Progress Notification

The `WtCtaOptimizer` supports progress monitoring through a notification system:

```python
from wtpy.apps import WtCtaOptimizer, OptimizeNotifier

# Create a notifier (e.g., for WebSocket notifications)
notifier = OptimizeNotifier("tcp://127.0.0.1:5555")
notifier.run()

# Create optimizer with notifier
optimizer = WtCtaOptimizer(worker_num=8, notifier=notifier)

# Configure optimizer as usual
# ...
```

Sources: [wtpy/apps/WtCtaOptimizer.py:24-58](), [wtpy/apps/WtCtaOptimizer.py:236-242]()

## 9. Best Practices

1. **Start with wide parameter ranges** and gradually narrow down to more precise values

2. **Use machine resources efficiently** by setting appropriate `worker_num` based on your CPU capabilities

3. **Optimize for robustness** rather than maximum performance to avoid overfitting

4. **Test optimized parameters** on out-of-sample data to validate performance

5. **Consider multiple metrics** when selecting optimal parameters (not just return)

6. **Use the GA optimizer** for large parameter spaces to reduce optimization time

Sources: [wtpy/apps/WtCtaOptimizer.py:430-537](), [wtpy/apps/WtCtaGAOptimizer.py:442-543]()

---

# Page: Hot Contract Selection

# Hot Contract Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demos/cta_fut_bt/runBT.py](demos/cta_fut_bt/runBT.py)
- [demos/test_btsnooper/testBtSnopper.py](demos/test_btsnooper/testBtSnopper.py)
- [demos/test_datahelper/testDtHelper.py](demos/test_datahelper/testDtHelper.py)
- [demos/test_hotpicker/testHots.py](demos/test_hotpicker/testHots.py)
- [wtpy/apps/WtCCLoader.py](wtpy/apps/WtCCLoader.py)
- [wtpy/apps/WtCtaGAOptimizer.py](wtpy/apps/WtCtaGAOptimizer.py)
- [wtpy/apps/WtCtaOptimizer.py](wtpy/apps/WtCtaOptimizer.py)
- [wtpy/apps/WtHftOptimizer.py](wtpy/apps/WtHftOptimizer.py)
- [wtpy/apps/WtHotPicker.py](wtpy/apps/WtHotPicker.py)
- [wtpy/apps/__init__.py](wtpy/apps/__init__.py)

</details>



## Purpose and Scope

The Hot Contract Selection system provides automated identification and tracking of the most actively traded futures contracts (known as "hot" contracts) across different exchanges. This is crucial for trading strategies that require continuous data series, as it helps manage the seamless transition between expiring contracts. The WtHotPicker module analyzes trading volume and open interest data to determine when contract rollovers should occur, and generates mapping files to enable continuous contract strategies.

For information about general strategy optimization, see [Strategy Optimizers](#8.1).

## Overview of Hot Contract Selection

Hot contract selection solves a fundamental challenge in futures trading: maintaining continuity in trading strategies when the underlying contract changes. The system automatically determines which contract is most actively traded and handles the transition between contracts when trading activity shifts from one expiry date to another.

```mermaid
flowchart TB
    subgraph "Hot Contract Selection System"
        WtHotPicker["WtHotPicker"]
        CacheMon["WtCacheMon (Base Class)"]
        ExchgCache["WtCacheMonExchg\n(Exchange Data)"]
        SSCache["WtCacheMonSS\n(Snapshot Data)"]
        Notifier["WtMailNotifier"]
        
        CacheMon --> ExchgCache
        CacheMon --> SSCache
        WtHotPicker --> CacheMon
        WtHotPicker --> Notifier
    end
    
    subgraph "Data Sources"
        Exchanges["Exchange Websites\n(CFFEX, SHFE, CZCE, DCE, INE)"]
        DataKit["DataKit Snapshots"]
    end
    
    subgraph "Outputs"
        HotRules["Hot Contract Rules\n(hots.json)"]
        SecRules["Secondary Contract Rules\n(seconds.json)"]
        HotMap["Current Hot Mappings\n(hotmap.json)"]
        SecMap["Current Secondary Mappings\n(secmap.json)"]
    end
    
    Exchanges --> ExchgCache
    DataKit --> SSCache
    WtHotPicker --> HotRules
    WtHotPicker --> SecRules
    WtHotPicker --> HotMap
    WtHotPicker --> SecMap
    Notifier --> Email[("Email\nNotifications")]
```

Sources: [wtpy/apps/WtHotPicker.py:617-685](), [wtpy/apps/WtHotPicker.py:121-433](), [wtpy/apps/WtHotPicker.py:111-119]()

## Key Components

### WtHotPicker

The core component that manages the hot contract selection process. It analyzes market data to determine which contracts are most actively traded and creates rules for switching between contracts.

Main functions:
- `execute_rebuild()`: Creates a complete set of hot contract rules from scratch
- `execute_increment()`: Updates existing hot contract rules with new data
- `pick_exchg_hots()`: Determines hot contracts for a specific exchange

Sources: [wtpy/apps/WtHotPicker.py:617-918]()

### Cache Monitors

Classes that handle data caching to improve performance:

1. **WtCacheMon**: Base cache monitor class that provides the interface for data retrieval
2. **WtCacheMonExchg**: Fetches market data directly from exchange websites
3. **WtCacheMonSS**: Reads market data from local snapshot files generated by DataKit

These cache monitors store daily market snapshots for analysis.

Sources: [wtpy/apps/WtHotPicker.py:111-119](), [wtpy/apps/WtHotPicker.py:121-433](), [wtpy/apps/WtHotPicker.py:435-507]()

### WtMailNotifier

Optional component that sends email notifications when hot contracts change, keeping traders informed about upcoming transitions.

Sources: [wtpy/apps/WtHotPicker.py:508-616]()

## Data Flow and Processing Logic

The hot contract selection process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Picker as "WtHotPicker"
    participant Cache as "WtCacheMon"
    participant Exchange as "Exchange/DataKit"
    participant Files as "Output Files"
    participant Notifier as "WtMailNotifier"
    
    User->>Picker: Initialize with configuration
    User->>Picker: set_cacher(cacher)
    User->>Picker: Optional: set_mail_notifier(notifier)
    User->>Picker: execute_rebuild() or execute_increment()
    
    loop For each date in range
        loop For each exchange
            Picker->>Cache: get_cache(exchg, curDT)
            Cache->>Exchange: Fetch market data
            Exchange-->>Cache: Return snapshot data
            Cache-->>Picker: Return cached data
            
            Picker->>Picker: Analyze contracts by volume/open interest
            Picker->>Picker: Determine hot and secondary contracts
            Picker->>Picker: Update hot_switches and sec_switches
        end
    end
    
    Picker->>Files: Write marker.json
    Picker->>Files: Write hots.json
    Picker->>Files: Write seconds.json
    Picker->>Files: Write hotmap.json
    Picker->>Files: Write secmap.json
    
    alt If mail notifier configured
        Picker->>Notifier: notify(hot_changes, sec_changes,...)
        Notifier->>User: Send email notification
    end
```

Sources: [wtpy/apps/WtHotPicker.py:833-895](), [wtpy/apps/WtHotPicker.py:916-980]()

## Contract Selection Algorithms

The system uses specific algorithms to determine which contract should be considered "hot" based on market data:

1. **Volume-based selection (default)**: Used for most exchanges (SHFE, CZCE, DCE, INE)
   - Contracts are sorted by trading volume
   - The contract with the highest volume becomes the hot contract

2. **Hybrid selection (CFFEX)**: Special algorithm for China Financial Futures Exchange
   - Considers both volume and open interest
   - Includes special handling for third Fridays of the month (typical settlement dates)

Sources: [wtpy/apps/WtHotPicker.py:644-806](), [wtpy/apps/WtHotPicker.py:45-55]()

## Output Files

The hot contract selection system generates several JSON files:

| File | Description |
|------|-------------|
| marker.json | Records the date of the last update |
| hots.json | Contains rules for hot contract switching |
| seconds.json | Contains rules for secondary contract switching |
| hotmap.json | Current hot contract mappings |
| secmap.json | Current secondary contract mappings |

These files are used by the trading system to determine which contract to trade at any given time.

Sources: [wtpy/apps/WtHotPicker.py:888-911]()

### Output File Format

The hot contract rules (hots.json) follow this structure:

```
{
    "EXCHANGE": {
        "PRODUCT_ID": [
            {
                "date": 20230101,
                "from": "OLD_CONTRACT_CODE",
                "to": "NEW_CONTRACT_CODE",
                "oldclose": 4562.0,
                "newclose": 4568.0
            },
            ... more switch records
        ],
        ... more products
    },
    ... more exchanges
}
```

The current mappings (hotmap.json) follow this structure:

```
{
    "EXCHANGE": {
        "PRODUCT_ID": "CURRENT_HOT_CONTRACT_CODE",
        ... more products
    },
    ... more exchanges
}
```

Sources: [wtpy/apps/WtHotPicker.py:735-803]()

## Usage Examples

### Rebuilding All Hot Contract Rules

This example shows how to completely rebuild hot contract rules from historical data:

```python
from wtpy.apps import WtHotPicker, WtCacheMonExchg
import datetime

# Create cache monitor (fetches data from exchange websites)
cacher = WtCacheMonExchg()

# Create hot picker with file paths
picker = WtHotPicker(hotFile="hots.json", secFile="seconds.json")
picker.set_cacher(cacher)

# Set date range
start_date = datetime.datetime.strptime("2020-01-01", '%Y-%m-%d')
end_date = datetime.datetime.strptime("2023-10-01", '%Y-%m-%d')

# Execute rebuild (wait=True means pause between requests to avoid being blocked)
hotRules, secRules = picker.execute_rebuild(start_date, end_date, wait=True)
```

### Incremental Update of Hot Contract Rules

This example shows how to incrementally update existing hot contract rules:

```python
from wtpy.apps import WtHotPicker, WtCacheMonSS, WtMailNotifier
import datetime

# Create cache monitor (reads from local snapshot files)
cacher = WtCacheMonSS("../storage/his/snapshot/")

# Create hot picker with file paths
picker = WtHotPicker(hotFile="hots.json", secFile="seconds.json")
picker.set_cacher(cacher)

# Optionally set up email notifications
notifier = WtMailNotifier(user="your_email@example.com", pwd="your_password")
notifier.add_receiver(name="Trader", addr="trader@example.com")
picker.set_mail_notifier(notifier)

# Execute increment (None for end_date means use current date)
picker.execute_increment(None)
```

Sources: [demos/test_hotpicker/testHots.py:17-56]()

## Integration with Backtesting

Hot contract rules are used during backtesting to provide continuous contract data:

```python
from wtpy import WtBtEngine, EngineType

# Create backtest engine
engine = WtBtEngine(EngineType.ET_CTA)
engine.init('../common/', "configbt.yaml")
engine.configBacktest(201909100930, 201912011500)
engine.configBTStorage(mode="csv", path="../storage/")

# Register custom hot contract rules
engine.registerCustomRule(ruleTag="0001", filename="../common/hots.json")
```

This allows backtesting on continuous contracts like "CFFEX.IF.HOT" or custom continuous contracts like "CFFEX.IF.0001".

Sources: [demos/cta_fut_bt/runBT.py:31-57]()

## Hot Contract Implementation Details

### Contract Identification

The system identifies contracts using a combination of:
- Exchange code (e.g., "CFFEX", "SHFE")
- Product ID (e.g., "IF" for CSI 300 index futures, "rb" for steel rebar)
- Contract month (e.g., "2309" for September 2023)

When determining which contract is "hot", the system compares the trading volume and open interest of all available contracts for a given product.

Sources: [wtpy/apps/WtHotPicker.py:15-27](), [wtpy/apps/WtHotPicker.py:28-35]()

### Switching Logic

```mermaid
flowchart TD
    Start["Analyze Market Data"] --> Compare["Compare Volume/Open Interest"]
    Compare --> Decision{"Is There a New Hot Contract?"}
    Decision -- "Yes" --> AddRule["Add Switching Rule"]
    Decision -- "No" --> End["No Change"]
    
    AddRule --> Record["Record date, old contract, new contract,\nold closing price, new closing price"]
    Record --> UpdateMap["Update Current Mapping"]
    UpdateMap --> End
    
    subgraph "Special Cases"
        ThirdFriday["For CFFEX: Check if Third Friday"]
        ThirdFriday --> ForceRoll["Force rollover to next month\nif current month is expiring"]
    end
    
    Compare --> ThirdFriday
    ForceRoll --> Decision
```

The system has specific handling for special cases like the China Financial Futures Exchange (CFFEX), where contracts typically expire on the third Friday of the contract month.

Sources: [wtpy/apps/WtHotPicker.py:644-806]()

## Best Practices

1. **Regular Updates**: Run incremental updates daily to ensure hot contract mappings remain current

2. **Data Verification**: Periodically verify the accuracy of hot contract selections, especially near contract expiration dates

3. **Backup Files**: Maintain backups of hot contract rules files, as they are critical for strategy continuity

4. **Custom Rules**: For specialized needs, consider implementing custom hot contract rules that match your specific trading requirements

5. **Email Notifications**: Configure email notifications to stay informed about contract switches, especially for automated trading systems

Sources: [wtpy/apps/WtHotPicker.py:916-980]()

## Conclusion

The Hot Contract Selection system is an essential component for trading strategies that operate on continuous futures data. By automatically identifying the most actively traded contracts and managing the transition between them, it enables the development of long-term strategies that can operate seamlessly across contract expirations. The WtHotPicker module provides a flexible and configurable solution that can be adapted to different exchanges and market conditions.

---

# Page: Platform Integration

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/wrapper/linux/libCTPLoader.so](wtpy/wrapper/linux/libCTPLoader.so)
- [wtpy/wrapper/linux/libCTPOptLoader.so](wtpy/wrapper/linux/libCTPOptLoader.so)
- [wtpy/wrapper/x64/CTPLoader.dll](wtpy/wrapper/x64/CTPLoader.dll)
- [wtpy/wrapper/x64/CTPOptLoader.dll](wtpy/wrapper/x64/CTPOptLoader.dll)
- [wtpy/wrapper/x64/traders/TraderCTP.dll](wtpy/wrapper/x64/traders/TraderCTP.dll)
- [wtpy/wrapper/x64/traders/TraderCTPMini.dll](wtpy/wrapper/x64/traders/TraderCTPMini.dll)
- [wtpy/wrapper/x86/CTPLoader.dll](wtpy/wrapper/x86/CTPLoader.dll)
- [wtpy/wrapper/x86/CTPOptLoader.dll](wtpy/wrapper/x86/CTPOptLoader.dll)
- [wtpy/wrapper/x86/traders/TraderCTP.dll](wtpy/wrapper/x86/traders/TraderCTP.dll)
- [wtpy/wrapper/x86/traders/TraderCTPMini.dll](wtpy/wrapper/x86/traders/TraderCTPMini.dll)

</details>



## Overview and Scope

This page documents how the WonderTrader Python Framework (wtpy) integrates with various trading platforms and market data sources. The platform integration layer is a critical component that enables wtpy to connect with external trading systems, execute orders, and receive market data.

For information about strategy development, see [Strategy Development](#4), and for data management details, see [Data Management](#7).

## Integration Architecture

The wtpy framework uses a layered architecture to connect with external trading platforms:

```mermaid
graph TB
    subgraph "User Code Layer"
        Strategies["User Trading Strategies"]
    end
    
    subgraph "wtpy Framework"
        API["wtpy API"]
        Wrapper["WtWrapper/WtBtWrapper"]
        Engine["WtEngine/WtBtEngine"]
    end
    
    subgraph "Native Layer"
        CoreLibs["WonderTrader C++ Libraries"]
        Connectors["Trading Platform Connectors"]
    end
    
    subgraph "External Systems"
        Platforms["Trading Platforms (CTP, XTP, etc.)"]
        DataFeeds["Market Data Feeds"]
    end
    
    Strategies --> API
    API --> Engine
    Engine --> Wrapper
    Wrapper --> CoreLibs
    CoreLibs --> Connectors
    Connectors --> Platforms
    CoreLibs --> DataFeeds
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll](), [wtpy/wrapper/x64/CTPLoader.dll]()

Key components in this architecture:

1. **User Trading Strategies**: Python code implementing trading logic
2. **wtpy API**: Python framework providing a unified interface
3. **WtEngine/WtBtEngine**: Core engine components for trading and backtesting
4. **WtWrapper/WtBtWrapper**: Bridge between Python and C++ components
5. **C++ Core Libraries**: Native components with core functionality
6. **Platform Connectors**: Modules connecting to specific trading platforms
7. **Trading Platforms**: External systems executing trades
8. **Market Data Feeds**: Sources of market data

## Trading Platform Connectors

The platform connectors serve as bridges between wtpy and external trading platforms:

```mermaid
graph TB
    subgraph "wtpy Framework"
        Wrapper["WtWrapper"]
    end
    
    subgraph "Connector Infrastructure"
        CTPLoader["CTPLoader"]
        CTPOptLoader["CTPOptLoader"]
    end
    
    subgraph "Platform Connectors"
        TraderCTP["TraderCTP"]
        TraderCTPMini["TraderCTPMini"]
        CTPOpt["CTP Options Trader"]
        XTPTrader["XTP Trader"]
        FEMASTrader["FEMAS Trader"]
    end
    
    subgraph "Trading Platforms"
        CTPServer["CTP Server"]
        XTPServer["XTP Server"]
        FEMASServer["FEMAS Server"]
    end
    
    Wrapper --> CTPLoader
    Wrapper --> CTPOptLoader
    
    CTPLoader --> TraderCTP
    CTPLoader --> TraderCTPMini
    CTPOptLoader --> CTPOpt
    
    Wrapper --> XTPTrader
    Wrapper --> FEMASTrader
    
    TraderCTP --> CTPServer
    TraderCTPMini --> CTPServer
    CTPOpt --> CTPServer
    XTPTrader --> XTPServer
    FEMASTrader --> FEMASServer
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll](), [wtpy/wrapper/x64/CTPLoader.dll](), [wtpy/wrapper/x86/CTPOptLoader.dll]()

### CTP Integration

CTP (Comprehensive Transaction Platform) is a widely used trading platform in China's financial futures markets. wtpy provides the following components for CTP integration:

| Component | Description | Available Platforms |
|-----------|-------------|---------------------|
| CTPLoader | Loads and initializes the CTP trading API | Windows x64/x86, Linux |
| TraderCTP | Main CTP futures trading connector | Windows x64/x86 |
| TraderCTPMini | Lightweight CTP futures trading connector | Windows x64/x86 |
| CTPOptLoader | Options trading connector for CTP | Windows x86 |

Sources: [wtpy/wrapper/x64/CTPLoader.dll](), [wtpy/wrapper/x86/CTPLoader.dll](), [wtpy/wrapper/linux/libCTPLoader.so](), [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x86/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll](), [wtpy/wrapper/x86/traders/TraderCTPMini.dll](), [wtpy/wrapper/x86/CTPOptLoader.dll]()

### Other Trading Platforms

wtpy also supports other trading platforms including XTP and FEMAS. While specific files for these platforms weren't provided in the analyzed code, the architecture is designed to accommodate multiple trading platforms through a similar connector-based approach.

## Cross-Platform Support

wtpy is designed to work across different operating systems and architectures:

```mermaid
graph TB
    subgraph "wtpy Framework"
        PyCore["wtpy Core"]
    end
    
    subgraph "Windows Environment"
        Win64["Windows 64-bit"] --- x64DLLs["x64 DLLs"]
        Win32["Windows 32-bit"] --- x86DLLs["x86 DLLs"]
    end
    
    subgraph "Linux Environment"
        Linux["Linux Systems"] --- SOLibs[".so Libraries"]
    end
    
    PyCore --> Win64
    PyCore --> Win32
    PyCore --> Linux
    
    subgraph "x64 DLLs"
        CTPLoader64["CTPLoader.dll"]
        TraderCTP64["TraderCTP.dll"]
        TraderCTPMini64["TraderCTPMini.dll"]
    end
    
    subgraph "x86 DLLs"
        CTPLoader32["CTPLoader.dll"]
        TraderCTP32["TraderCTP.dll"]
        TraderCTPMini32["TraderCTPMini.dll"]
        CTPOptLoader32["CTPOptLoader.dll"]
    end
    
    subgraph ".so Libraries"
        CTPLoaderSO["libCTPLoader.so"]
    end
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x86/traders/TraderCTP.dll](), [wtpy/wrapper/linux/libCTPLoader.so]()

The cross-platform support is implemented through:

1. **Platform-specific binaries**: Different versions of connectors for Windows x64, Windows x86, and Linux
2. **Unified Python API**: The same Python interface works across all platforms
3. **Dynamic library loading**: wtpy detects the platform and loads the appropriate libraries at runtime

## Data Flow Between Components

The data flow between wtpy and external systems follows this pattern:

```mermaid
graph LR
    subgraph "External Systems"
        MarketData["Market Data Sources"]
        TradingPlatforms["Trading Platforms"]
    end
    
    subgraph "wtpy Framework"
        DataParsers["Market Data Parsers"]
        DataService["WtDtServo"]
        Engine["WtEngine/WtBtEngine"]
        Strategies["Trading Strategies"]
        Connectors["Platform Connectors"]
    end
    
    MarketData --> DataParsers
    DataParsers --> DataService
    DataService --> Engine
    Engine <--> Strategies
    Engine --> Connectors
    Connectors <--> TradingPlatforms
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/CTPLoader.dll]()

## Order Processing Workflow

When a trading strategy places an order, it follows this workflow:

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant C as "Context (CtaContext/HftContext)"
    participant E as "Engine (WtEngine)"
    participant W as "Wrapper (WtWrapper)"
    participant T as "Trader (TraderCTP/etc.)"
    participant P as "Trading Platform"
    
    S->>C: Call stra_enter_long()
    C->>E: Process order request
    E->>W: Forward to wrapper
    W->>T: Call native trading function
    T->>P: Send order to platform
    P-->>T: Order confirmation
    T-->>W: Return confirmation
    W-->>E: Update order status
    E-->>C: Update context
    C-->>S: Notify strategy
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll]()

## Market Data Integration

wtpy connects to various market data sources through specialized parsers:

```mermaid
graph TB
    subgraph "Market Data Sources"
        CFFE["China Financial Futures Exchange"]
        SSE["Shanghai Stock Exchange"]
        SZSE["Shenzhen Stock Exchange"]
        Other["Other Data Sources"]
    end
    
    subgraph "wtpy Data Integration"
        Parsers["Market Data Parsers"]
        DataStorage["WtDataStorage"]
        DataService["WtDtServo"]
    end
    
    subgraph "Strategy Execution"
        Engine["WtEngine/WtBtEngine"]
        Strategies["Trading Strategies"]
    end
    
    CFFE --> Parsers
    SSE --> Parsers
    SZSE --> Parsers
    Other --> Parsers
    
    Parsers --> DataStorage
    DataStorage --> DataService
    DataService --> Engine
    Engine <--> Strategies
```

For more information about market data parsers, see [Market Data Parsers](#9.2).

## Messaging System

wtpy uses a messaging system for inter-process communication:

```mermaid
graph TB
    subgraph "Trading Components"
        Strategies["Trading Strategies"]
        Engine["WtEngine"]
        Connectors["Platform Connectors"]
    end
    
    subgraph "Data Components"
        DataSources["Market Data Sources"]
        DataParsers["Data Parsers"]
        DataService["Data Service"]
    end
    
    subgraph "Messaging Infrastructure"
        MsgQueue["Message Queue"]
    end
    
    Strategies --> Engine
    Engine --> MsgQueue
    MsgQueue --> Connectors
    Connectors --> TradingPlatforms["Trading Platforms"]
    
    DataSources --> DataParsers
    DataParsers --> MsgQueue
    MsgQueue --> DataService
    DataService --> Engine
```

This messaging architecture facilitates:

1. Asynchronous communication between components
2. Efficient handling of high-frequency data updates
3. Decoupling of different parts of the system

For more information about the messaging system, see [Messaging System](#9.3).

## Platform Configuration

To connect wtpy to a trading platform, users need to configure the appropriate connectors. This is typically done through configuration files or programmatically when initializing the engine.

Example configuration structure for CTP:

```
{
    "id": "simnow",          # Connection identifier
    "user": "username",      # Trading account username
    "pass": "password",      # Trading account password
    "broker": "broker_id",   # Broker identifier
    "front": [               # Server connection addresses
        "tcp://server1:port",
        "tcp://server2:port"
    ]
}
```

The actual integration is handled by the appropriate connector based on the configured platform.

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll]()

## Summary

The platform integration layer in wtpy provides a flexible and extensible way to connect with various trading platforms and market data sources. Through its connector-based architecture, wtpy enables users to develop strategies once and deploy them across different platforms without significant code changes.

Key benefits include:
- Support for multiple trading platforms (CTP, XTP, FEMAS, etc.)
- Cross-platform compatibility (Windows x64/x86, Linux)
- Unified API across different platforms
- Efficient data flow between components
- Asynchronous messaging for high-performance trading

---

# Page: Trading Platform Connectors

# Trading Platform Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/wrapper/linux/libCTPLoader.so](wtpy/wrapper/linux/libCTPLoader.so)
- [wtpy/wrapper/linux/libCTPOptLoader.so](wtpy/wrapper/linux/libCTPOptLoader.so)
- [wtpy/wrapper/x64/CTPLoader.dll](wtpy/wrapper/x64/CTPLoader.dll)
- [wtpy/wrapper/x64/CTPOptLoader.dll](wtpy/wrapper/x64/CTPOptLoader.dll)
- [wtpy/wrapper/x64/traders/TraderCTP.dll](wtpy/wrapper/x64/traders/TraderCTP.dll)
- [wtpy/wrapper/x64/traders/TraderCTPMini.dll](wtpy/wrapper/x64/traders/TraderCTPMini.dll)
- [wtpy/wrapper/x64/traders/TraderCTPOpt.dll](wtpy/wrapper/x64/traders/TraderCTPOpt.dll)
- [wtpy/wrapper/x64/traders/TraderXTP.dll](wtpy/wrapper/x64/traders/TraderXTP.dll)
- [wtpy/wrapper/x86/CTPLoader.dll](wtpy/wrapper/x86/CTPLoader.dll)
- [wtpy/wrapper/x86/CTPOptLoader.dll](wtpy/wrapper/x86/CTPOptLoader.dll)
- [wtpy/wrapper/x86/traders/TraderCTP.dll](wtpy/wrapper/x86/traders/TraderCTP.dll)
- [wtpy/wrapper/x86/traders/TraderCTPMini.dll](wtpy/wrapper/x86/traders/TraderCTPMini.dll)
- [wtpy/wrapper/x86/traders/TraderCTPOpt.dll](wtpy/wrapper/x86/traders/TraderCTPOpt.dll)
- [wtpy/wrapper/x86/traders/TraderXTP.dll](wtpy/wrapper/x86/traders/TraderXTP.dll)

</details>



Trading Platform Connectors in wtpy serve as the interface between the WonderTrader C++ core libraries and external trading platforms. They handle order submission, execution, cancellation, position querying, and account information retrieval. These connectors enable trading strategies developed in wtpy to interact with real market environments through standardized interfaces.

For information about processing market data feeds, see [Market Data Parsers](#9.2). For details on inter-process communication used by connectors, see [Messaging System](#9.3).

## Connector Architecture

The Trading Platform Connectors fit into the overall wtpy architecture as follows:

```mermaid
graph TD
    subgraph "Strategy Layer"
        Strategy["Trading Strategy"]
        Context["Strategy Context<br/>(CtaContext/HftContext/SelContext)"]
    end
    
    subgraph "Engine Layer"
        Engine["Trading Engine<br/>(WtEngine)"]
        Wrapper["C++ Wrapper<br/>(WtWrapper)"]
    end
    
    subgraph "C++ Core Layer"
        CoreLib["WonderTrader C++ Libraries"]
    end
    
    subgraph "Connector Layer"
        CTP["TraderCTP"]
        CTPMini["TraderCTPMini"]
        XTP["TraderXTP"]
        CTPOpt["TraderCTPOpt"]
    end
    
    subgraph "External Platforms"
        CTPPlatform["CTP Platform<br/>(China Financial Futures Exchange)"]
        XTPPlatform["XTP Platform<br/>(Extended Trading Platform)"]
    end
    
    Strategy --> Context
    Context --> Engine
    Engine --> Wrapper
    Wrapper --> CoreLib
    CoreLib --> CTP
    CoreLib --> CTPMini
    CoreLib --> XTP
    CoreLib --> CTPOpt
    CTP --> CTPPlatform
    CTPMini --> CTPPlatform
    CTPOpt --> CTPPlatform
    XTP --> XTPPlatform
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll](), [wtpy/wrapper/x64/traders/TraderXTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPOpt.dll]()

## Supported Trading Platforms

wtpy includes connectors for several popular trading platforms used in Chinese financial markets:

| Platform | Description | File (x64) | File (x86) |
|----------|-------------|------------|------------|
| CTP | Standard protocol for Chinese futures exchanges | TraderCTP.dll | TraderCTP.dll |
| CTPMini | Lightweight version of CTP with reduced resource requirements | TraderCTPMini.dll | TraderCTPMini.dll |
| XTP | Extended Trading Platform for high-frequency trading | TraderXTP.dll | TraderXTP.dll |
| CTPOpt | CTP variant optimized for options trading | TraderCTPOpt.dll | TraderCTPOpt.dll |

These connectors are provided as compiled binary files (DLLs on Windows, shared objects on Linux) for both 32-bit and 64-bit architectures.

Sources: [wtpy/wrapper/x64/traders/](), [wtpy/wrapper/x86/traders/]()

## Trading Flow

The following sequence diagram illustrates how orders flow through the system:

```mermaid
sequenceDiagram
    participant Strategy as "Trading Strategy"
    participant Context as "Strategy Context"
    participant Engine as "WtEngine"
    participant Wrapper as "WtWrapper"
    participant Connector as "Trading Platform Connector"
    participant Platform as "Trading Platform"
    
    Strategy->>Context: stra_enter_long(code, qty, price)
    Context->>Engine: placeOrder(code, direction, qty, price)
    Engine->>Wrapper: execOrder(ordInfo)
    Wrapper->>Connector: submitOrder(orderDetails)
    Connector->>Platform: Send Order Request
    
    Platform-->>Connector: Order Status Update
    Connector-->>Wrapper: onRtnOrder(orderStatus)
    Wrapper-->>Engine: on_rsp_order(orderData)
    Engine-->>Context: update_order_status(orderInfo)
    Context-->>Strategy: on_order(orderInfo)
    
    note over Strategy,Platform: Bidirectional flow allows strategies to receive real-time order updates
```

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderXTP.dll]()

## Connector Configuration

To use a trading platform connector, you must configure it in your wtpy application. The configuration is typically defined in a JSON format. Here's an example configuration for CTP:

```python
{
    "id": "ctp_trader",         # Unique identifier for this trader
    "module": "TraderCTP",      # Connector module name
    "front": "tcp://180.168.146.187:10101",  # Trading server address
    "broker": "9999",           # Broker ID
    "user": "your_username",    # Account username
    "pass": "your_password",    # Account password
    "appid": "simnow_client_test",  # Application ID
    "authcode": "0000000000000000",  # Authentication code
    "quick": false              # Quick connection mode
}
```

Different connectors require different configuration parameters:

### CTP Configuration Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| front | Trading server address | Yes |
| broker | Broker ID | Yes |
| user | Account username | Yes |
| pass | Account password | Yes |
| appid | Application ID | Yes |
| authcode | Authentication code | Yes |
| quick | Quick connection mode | No |

### XTP Configuration Parameters

| Parameter | Description | Required |
|-----------|-------------|----------|
| client | Client ID | Yes |
| user | Account username | Yes |
| pass | Account password | Yes |
| server | Server IP address | Yes |
| port | Server port | Yes |
| clientid | Client protocol ID | Yes |
| hbinterval | Heartbeat interval | No |

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderXTP.dll]()

## Core Functionality

All Trading Platform Connectors provide the following core functionality:

| Function | Description |
|----------|-------------|
| Login | Connect to the trading platform and authenticate |
| Submit Order | Send a new order to the market |
| Cancel Order | Cancel an existing order |
| Query Position | Retrieve current positions |
| Query Account | Get account balance and status |
| Query Orders | Retrieve order information |
| Query Trades | Get trade execution details |

Each connector implements these functions according to the specific protocols of its corresponding trading platform.

## Platform-Specific Features

### CTP (China Financial Futures Exchange)

The CTP connector (TraderCTP.dll) provides access to the China Financial Futures Exchange (CFFEX) and other Chinese futures markets. Features include:

- Standard futures trading functionality
- Support for all major Chinese futures exchanges
- Comprehensive account and position management
- Order status notifications

### CTPMini

CTPMini (TraderCTPMini.dll) is a lightweight implementation of the CTP protocol, optimized for:

- Reduced memory footprint
- Lower CPU usage
- Simplified functionality
- Faster startup and connection times

It's suitable for applications with limited resources or simpler trading requirements.

### XTP (Extended Trading Platform)

The XTP connector (TraderXTP.dll) is designed for high-frequency trading in Chinese markets, offering:

- Lower latency order routing
- Advanced order types
- Multi-market access
- Enhanced risk management features

### CTPOpt (Options Trading)

CTPOpt (TraderCTPOpt.dll) is specialized for options trading on the CTP platform, with additional functionality for:

- Options contract specifications
- Exercise and assignment processing
- Options-specific order types
- Enhanced risk calculations for options positions

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPMini.dll](), [wtpy/wrapper/x64/traders/TraderXTP.dll](), [wtpy/wrapper/x64/traders/TraderCTPOpt.dll]()

## CTP Loader

wtpy includes a utility called CTPLoader (CTPLoader.dll) that facilitates the loading and initialization of CTP-related connectors. This utility:

1. Dynamically loads the appropriate CTP connector
2. Initializes the CTP trading API
3. Handles session parameter management
4. Provides error handling and reconnection logic

This utility is automatically used by wtpy when a CTP-related connector is configured.

Sources: [wtpy/wrapper/x64/CTPLoader.dll](), [wtpy/wrapper/x86/CTPLoader.dll]()

## Initialization and Usage

When a trading engine is initialized in wtpy, the following process occurs:

```mermaid
graph TD
    A["Initialize WtEngine"] --> B["Load Trader Configuration"]
    B --> C["Identify Connector Module"]
    C --> D["Load Connector DLL/SO"]
    D --> E["Initialize Connector"]
    E --> F["Connect to Trading Platform"]
    F --> G["Subscribe to Order Updates"]
    G --> H["Ready for Order Submission"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Once the connector is initialized, trading strategies can submit orders through the strategy context, which routes them to the appropriate connector via the engine and wrapper layers.

Sources: [wtpy/wrapper/x64/traders/TraderCTP.dll](), [wtpy/wrapper/x64/traders/TraderXTP.dll]()

## Extending with Custom Connectors

wtpy can be extended to support additional trading platforms by implementing new connectors that adhere to the established interface. This typically involves:

1. Implementing the connector interface in C++
2. Compiling the connector as a DLL or shared object
3. Placing the compiled library in the appropriate directory (`wtpy/wrapper/x64/traders/` or `wtpy/wrapper/x86/traders/`)
4. Configuring the engine to use the new connector

Custom connectors must implement the same core functionality as the built-in connectors to ensure compatibility with the wtpy framework.

---

# Page: Market Data Parsers

# Market Data Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/wrapper/x64/parsers/ParserCTPMini.dll](wtpy/wrapper/x64/parsers/ParserCTPMini.dll)
- [wtpy/wrapper/x64/parsers/ParserCTPOpt.dll](wtpy/wrapper/x64/parsers/ParserCTPOpt.dll)
- [wtpy/wrapper/x64/parsers/ParserFemas.dll](wtpy/wrapper/x64/parsers/ParserFemas.dll)
- [wtpy/wrapper/x86/parsers/ParserCTP.dll](wtpy/wrapper/x86/parsers/ParserCTP.dll)
- [wtpy/wrapper/x86/parsers/ParserCTPMini.dll](wtpy/wrapper/x86/parsers/ParserCTPMini.dll)
- [wtpy/wrapper/x86/parsers/ParserCTPOpt.dll](wtpy/wrapper/x86/parsers/ParserCTPOpt.dll)
- [wtpy/wrapper/x86/parsers/ParserFemas.dll](wtpy/wrapper/x86/parsers/ParserFemas.dll)

</details>



Market Data Parsers in wtpy are specialized components that handle the integration with various trading platform market data feeds. They are responsible for receiving raw market data from different trading platforms, converting it to a standardized format, and providing it to the wtpy trading framework for further processing and strategy execution.

For information on how market data is stored and accessed within wtpy, see [Data Access and Storage](#7.1). For details on trading platform connections, see [Trading Platform Connectors](#9.1).

## Parser Architecture Overview

The Market Data Parser subsystem forms a bridge between external market data sources and the internal components of wtpy. These parsers handle the complexities of different data formats and protocols used by various trading platforms.

```mermaid
graph TD
    subgraph "External Sources"
        ExtData["External Market Data Feeds"]
    end
    
    subgraph "Market Data Parsers"
        ParserCTP["ParserCTP"]
        ParserFemas["ParserFemas"]
        ParserCTPMini["ParserCTPMini"]
        CustomParser["Custom Parsers"]
    end
    
    subgraph "wtpy Core Components"
        WtDtHelper["WtDtHelper"]
        DataStorage["Data Storage"]
        Engine["Trading/Backtesting Engine"]
    end
    
    ExtData -->|"Raw Data"| ParserCTP
    ExtData -->|"Raw Data"| ParserFemas
    ExtData -->|"Raw Data"| ParserCTPMini
    ExtData -->|"Raw Data"| CustomParser
    
    ParserCTP -->|"Standardized Data"| WtDtHelper
    ParserFemas -->|"Standardized Data"| WtDtHelper
    ParserCTPMini -->|"Standardized Data"| WtDtHelper
    CustomParser -->|"Standardized Data"| WtDtHelper
    
    WtDtHelper --> DataStorage
    DataStorage --> Engine
```

Sources: wtpy/wrapper/x86/parsers/ParserCTP.dll, wtpy/wrapper/x86/parsers/ParserFemas.dll, wtpy/wrapper/x86/parsers/ParserCTPMini.dll

## Available Parsers

The wtpy framework includes several built-in parsers for common trading platforms:

| Parser | Description | Binary Files |
|--------|-------------|--------------|
| ParserCTP | Parser for China Trading Protocol (CTP) | ParserCTP.dll |
| ParserFemas | Parser for Financial Exchange Market Access System (FEMAS) | ParserFemas.dll |
| ParserCTPMini | Lightweight parser for CTP | ParserCTPMini.dll |

Each parser implements platform-specific functionality to connect to its respective trading platform, subscribe to market data, and process incoming data events.

Sources: wtpy/wrapper/x86/parsers/ParserCTP.dll, wtpy/wrapper/x86/parsers/ParserFemas.dll, wtpy/wrapper/x86/parsers/ParserCTPMini.dll

## Parser Internal Structure

The market data parsers follow a common architectural pattern while implementing platform-specific details:

```mermaid
classDiagram
    class IMarketDataParser {
        <<interface>>
        +init(config)
        +connect()
        +disconnect()
        +subscribe(symbols)
        +onRtnTick(tick)
    }
    
    class ParserCTP {
        -m_pUserAPI
        -m_bInited
        -m_bStopped
        +init(config)
        +connect()
        +disconnect()
        +subscribe(symbols)
        +onFrontConnected()
        +onFrontDisconnected(reason)
        +onRspUserLogin(data, error, reqid, last)
        +onRspSubMarketData(data, error, reqid, last)
        +onRtnDepthMarketData(data)
    }
    
    class ParserFemas {
        -m_pUserAPI
        -m_bInited
        -m_bStopped
        +init(config)
        +connect()
        +disconnect()
        +subscribe(symbols)
        +onFrontConnected()
        +onFrontDisconnected(reason)
        +onRspUserLogin(data, error, reqid, last)
        +onRspSubMarketData(data, error, reqid, last)
        +onRtnDepthMarketData(data)
    }
    
    class ParserCTPMini {
        -m_pUserAPI
        -m_bInited
        -m_bStopped
        +init(config)
        +connect()
        +disconnect()
        +subscribe(symbols)
        +onFrontConnected()
        +onFrontDisconnected(reason)
        +onRspUserLogin(data, error, reqid, last)
        +onRspSubMarketData(data, error, reqid, last)
        +onRtnDepthMarketData(data)
    }
    
    IMarketDataParser <|.. ParserCTP
    IMarketDataParser <|.. ParserFemas
    IMarketDataParser <|.. ParserCTPMini
```

Each parser implements the following key functionalities:
- Connection management with the trading platform
- Authentication and session handling
- Market data subscription
- Processing of market data events
- Data format conversion

Sources: wtpy/wrapper/x86/parsers/ParserCTP.dll, wtpy/wrapper/x86/parsers/ParserFemas.dll, wtpy/wrapper/x86/parsers/ParserCTPMini.dll

## Data and Event Flow

The following sequence diagram illustrates the typical flow of data and events through a market data parser:

```mermaid
sequenceDiagram
    participant TP as Trading Platform
    participant Parser as Market Data Parser
    participant WtDtHelper as WtDtHelper
    participant Storage as Data Storage
    participant Engine as Trading Engine
    
    Engine->>Parser: init(config)
    Parser->>TP: connect()
    TP-->>Parser: onFrontConnected()
    Parser->>TP: reqUserLogin(credentials)
    TP-->>Parser: onRspUserLogin(result)
    
    alt Login Successful
        Parser->>TP: subscribeMarketData(instruments)
        TP-->>Parser: onRspSubMarketData(result)
        
        loop Market Data Processing
            TP-->>Parser: onRtnDepthMarketData(market_data)
            Parser->>Parser: Convert to standard format
            Parser->>WtDtHelper: onRtnTick(standardized_tick)
            WtDtHelper->>Storage: Store tick data
            Storage-->>Engine: Provide data for strategies
        end
    else Login Failed
        Parser-->>Engine: Report error
    end
    
    Engine->>Parser: disconnect()
    Parser->>TP: reqUserLogout()
    Parser->>TP: disconnect()
```

Sources: wtpy/wrapper/x86/parsers/ParserCTP.dll, wtpy/wrapper/x86/parsers/ParserFemas.dll, wtpy/wrapper/x86/parsers/ParserCTPMini.dll

## Parser Configuration

Market data parsers are typically configured through JSON files. Below is an example configuration for a CTP parser:

```json
{
    "front": "tcp://180.168.146.187:10010",
    "broker": "9999",
    "user": "username",
    "pass": "password",
    "code": "rb2101,IF2101,ag2101",
    "fiber": 1
}
```

Common configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `front` | Trading platform server address |
| `broker` | Broker ID |
| `user` | User account name |
| `pass` | User password |
| `code` | Comma-separated list of instruments to subscribe to |
| `fiber` | Threading mode (1 = separate thread) |

Sources: wtpy/wrapper/x86/parsers/ParserCTP.dll, wtpy/wrapper/x86/parsers/ParserFemas.dll, wtpy/wrapper/x86/parsers/ParserCTPMini.dll

## Cross-Platform Support

The market data parsers in wtpy are provided as platform-specific binary libraries:

```mermaid
graph TD
    subgraph "Windows 32-bit"
        A["x86 Parser DLLs"]
    end
    
    subgraph "Windows 64-bit"
        B["x64 Parser DLLs"]
    end
    
    subgraph "Linux"
        C["Parser SO Libraries"]
    end
    
    subgraph "wtpy Framework"
        D["Parser Loading Mechanism"]
        E["Market Data Processing"]
        F["Strategy Execution"]
    end
    
    A -->|"Windows 32-bit"| D
    B -->|"Windows 64-bit"| D
    C -->|"Linux"| D
    D --> E
    E --> F
```

The parsers are located in the following directories:
- Windows 32-bit: `wtpy/wrapper/x86/parsers/`
- Windows 64-bit: `wtpy/wrapper/x64/parsers/`
- Linux: Corresponding `.so` libraries in Linux directories

The appropriate binary is loaded based on the platform and architecture, ensuring consistent functionality across different environments.

Sources: wtpy/wrapper/x86/parsers/ParserCTP.dll, wtpy/wrapper/x64/parsers/ParserFemas.dll, wtpy/wrapper/x64/parsers/ParserCTPMini.dll

## Standardized Market Data Format

Market data parsers convert platform-specific data formats into a standardized format used by wtpy. This standardized format typically includes the following information:

| Field | Description |
|-------|-------------|
| `code` | Instrument code |
| `exchg` | Exchange code |
| `price` | Last price |
| `open` | Open price |
| `high` | High price |
| `low` | Low price |
| `volume` | Trading volume |
| `turnover` | Trading turnover |
| `openinterest` | Open interest |
| `bid_prices` | Array of bid prices |
| `bid_volumes` | Array of bid volumes |
| `ask_prices` | Array of ask prices |
| `ask_volumes` | Array of ask volumes |
| `time` | Timestamp of the tick data |

Sources: wtpy/wrapper/x86/parsers/ParserCTP.dll, wtpy/wrapper/x86/parsers/ParserFemas.dll, wtpy/wrapper/x86/parsers/ParserCTPMini.dll

## Creating Custom Parsers

To integrate wtpy with trading platforms not supported by the built-in parsers, you can create custom market data parsers. The process involves:

1. Implementing the standard parser interface in C++
2. Handling platform-specific connection and data processing
3. Converting platform-specific data formats to wtpy's standardized format
4. Compiling as a DLL (Windows) or SO (Linux) library
5. Placing the library in the appropriate parsers directory

A custom parser must implement the following core functions:
- `init`: Initialize the parser with configuration
- `connect`: Connect to the trading platform
- `disconnect`: Disconnect from the trading platform
- `subscribe`: Subscribe to specified instruments
- Event callbacks for handling platform-specific events

Sources: wtpy/wrapper/x86/parsers/ParserCTP.dll, wtpy/wrapper/x86/parsers/ParserFemas.dll, wtpy/wrapper/x86/parsers/ParserCTPMini.dll

## Best Practices and Troubleshooting

When working with market data parsers, consider the following best practices:

1. **Selective Subscription**: Only subscribe to instruments you actually need to reduce load
2. **Connection Management**: Implement proper error handling for connection failures
3. **Data Verification**: Validate incoming market data for correctness
4. **Monitoring**: Track parser performance to identify potential bottlenecks

Common issues and solutions:

| Issue | Possible Solution |
|-------|-------------------|
| Connection failure | Check network connectivity and server address |
| Authentication error | Verify credentials and account status |
| No data received | Check instrument subscription and market hours |
| Data delays | Optimize network connection and processing logic |

Sources: wtpy/wrapper/x86/parsers/ParserCTP.dll, wtpy/wrapper/x86/parsers/ParserFemas.dll, wtpy/wrapper/x86/parsers/ParserCTPMini.dll

---

# Page: Messaging System

# Messaging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wtpy/wrapper/x64/WtMsgQue.dll](wtpy/wrapper/x64/WtMsgQue.dll)
- [wtpy/wrapper/x86/WtMsgQue.dll](wtpy/wrapper/x86/WtMsgQue.dll)

</details>



## Introduction and Purpose

The Messaging System in WonderTrader's Python framework (wtpy) provides a critical infrastructure for inter-process and inter-component communication. This system enables smooth data exchange between different parts of the framework, facilitating the flow of trading signals, market data, orders, and system notifications throughout the platform architecture.

For information about specific trading platform connectors, see [Trading Platform Connectors](#9.1), and for details about market data feeds, see [Market Data Parsers](#9.2).

## Architecture Overview

The Messaging System serves as a communication backbone that connects various components of the WonderTrader framework, including the Python strategy layer, the engine layer, C++ core libraries, and external trading platforms.

```mermaid
graph TD
    subgraph "Python Layer"
        PS["Python Strategies"]
        PE["Engine Classes<br/>WtEngine/WtBtEngine"]
        PC["Strategy Contexts<br/>CtaContext/HftContext/SelContext"]
    end
    
    subgraph "Messaging Layer"
        PUB["Publishers"]
        SUB["Subscribers"]
        MQ["Message Queue"]
    end
    
    subgraph "C++ Core"
        WR["Wrapper Layer<br/>WtWrapper/WtBtWrapper"]
        CPP["C++ Libraries"]
    end
    
    subgraph "External Systems"
        TP["Trading Platforms<br/>CTP/XTP/FEMAS"]
        DF["Market Data Feeds"]
    end
    
    PS --> PC
    PC --> PE
    PE --> PUB
    PUB --> MQ
    MQ --> SUB
    SUB --> WR
    WR --> CPP
    CPP --> TP
    CPP --> DF
    
    %% Feedback path
    TP --> CPP
    CPP --> WR
    WR --> SUB
    SUB --> MQ
    MQ --> PUB
    PUB --> PE
    PE --> PC
    PC --> PS
```

Sources: Inferred from system architecture diagrams

## Message Types and Flow

The Messaging System handles several types of messages that facilitate different aspects of trading operations:

### Core Message Types

```mermaid
classDiagram
    class BaseMessage {
        +msgId: string
        +timestamp: int64
        +sender: string
        +receiver: string
        +serialize()
        +deserialize()
    }
    
    class OrderMessage {
        +orderId: string
        +code: string
        +action: int
        +price: double
        +volume: double
        +orderType: int
    }
    
    class MarketDataMessage {
        +dataType: int
        +code: string
        +data: object
    }
    
    class StatusMessage {
        +statusType: int
        +statusCode: int
        +message: string
    }
    
    BaseMessage <|-- OrderMessage
    BaseMessage <|-- MarketDataMessage
    BaseMessage <|-- StatusMessage
```

Sources: Inferred from system architecture

### Message Flow Patterns

The typical flow of messages through the WonderTrader system follows these patterns:

```mermaid
sequenceDiagram
    participant Strategy as "Trading Strategy"
    participant Context as "Strategy Context"
    participant Engine as "WtEngine"
    participant MsgSys as "Messaging System"
    participant Wrapper as "C++ Wrapper"
    participant CoreLib as "C++ Core Library"
    participant Platform as "Trading Platform"
    
    %% Order flow
    Strategy->>Context: Trading Signal
    Context->>Engine: Order Request
    Engine->>MsgSys: Format Order Message
    MsgSys->>Wrapper: Transmit Message
    Wrapper->>CoreLib: Process Order
    CoreLib->>Platform: Execute Order
    
    %% Feedback flow
    Platform->>CoreLib: Order Status
    CoreLib->>Wrapper: Process Status
    Wrapper->>MsgSys: Status Message
    MsgSys->>Engine: Route Status
    Engine->>Context: Update Status
    Context->>Strategy: Notification
    
    %% Market data flow
    Platform->>CoreLib: Market Data
    CoreLib->>Wrapper: Process Data
    Wrapper->>MsgSys: Data Message
    MsgSys->>Engine: Route Data
    Engine->>Context: Update Data
    Context->>Strategy: On_tick/On_bar
```

Sources: Inferred from system architecture and component relationships

## Publisher-Subscriber Pattern

The Messaging System in WonderTrader is built on a publisher-subscriber (pub/sub) architecture, which allows for flexible and decoupled communication between components.

```mermaid
graph TD
    subgraph "Publishers"
        P1["Engine Publisher"]
        P2["Data Publisher"]
        P3["System Publisher"]
    end
    
    subgraph "Message Queue"
        MQ["Internal Message Queue"]
    end
    
    subgraph "Subscribers"
        S1["Strategy Subscriber"]
        S2["Execution Subscriber"]
        S3["Monitoring Subscriber"]
    end
    
    P1 --> MQ
    P2 --> MQ
    P3 --> MQ
    
    MQ --> S1
    MQ --> S2
    MQ --> S3
```

Sources: Inferred from system architecture

## Integration with Strategy Contexts

The Strategy Context objects (CtaContext, HftContext, SelContext) serve as interfaces between trading strategies and the Messaging System, translating high-level strategy actions into appropriate messages.

| Context Method | Associated Message Type | Purpose |
|----------------|-------------------------|---------|
| `stra_enter_long` | OrderMessage | Create long position |
| `stra_exit_long` | OrderMessage | Close long position |
| `stra_enter_short` | OrderMessage | Create short position |
| `stra_exit_short` | OrderMessage | Close short position |
| `stra_get_bars` | MarketDataMessage | Request historical bars |
| `stra_get_ticks` | MarketDataMessage | Request tick data |
| `stra_log_text` | StatusMessage | Log strategy message |

Sources: Inferred from component relationships diagram

## Message Queue Implementation

The Message Queue component provides reliable message delivery with the following features:

1. **Asynchronous Processing**: Non-blocking message handling to prevent strategy execution delays
2. **Priority Queuing**: Critical messages (e.g., order cancellations) processed first
3. **Message Persistence**: Optional persistence for recovery after system failures
4. **Flow Control**: Mechanisms to handle high message volume situations

```mermaid
graph TD
    subgraph "Message Queue"
        IN["Input Handler"]
        PQ["Priority Queue"]
        NQ["Normal Queue"]
        OUT["Output Handler"]
        P["Persistence Layer"]
    end
    
    IN --> PQ
    IN --> NQ
    PQ --> OUT
    NQ --> OUT
    OUT --> P
```

Sources: Inferred from system architecture

## Configuration and Performance Considerations

The Messaging System can be configured for different performance characteristics:

| Configuration Parameter | Description | Impact |
|-------------------------|-------------|--------|
| Queue Size | Maximum number of messages in queue | Memory usage vs. overflow risk |
| Processing Threads | Number of threads for message handling | Throughput vs. resource usage |
| Persistence Level | How messages are stored | Reliability vs. performance |
| Batch Processing | Group message processing | Latency vs. throughput |
| Timeout Settings | Maximum message wait time | Resource cleanup vs. wait time |

Sources: Inferred from system architecture

## Error Handling and Recovery

The Messaging System implements several error handling mechanisms to ensure robustness:

1. **Message Delivery Confirmation**: Acknowledgments for critical messages
2. **Retry Logic**: Automatic retries for failed message delivery
3. **Dead Letter Queues**: Storage for undeliverable messages for later analysis
4. **Circuit Breakers**: Protection against message storms or feedback loops
5. **Graceful Degradation**: Prioritization of critical messages during system stress

Sources: Inferred from system architecture and trading system best practices

## Monitoring and Diagnostics

The Messaging System integrates with the [Monitoring System](#6) to provide visibility into message flow:

1. **Message Metrics**: Volume, latency, and error rates
2. **Queue Statistics**: Queue depth, processing time, backlog
3. **Message Tracing**: End-to-end tracking of individual messages
4. **Alert Thresholds**: Notifications for abnormal message patterns

Sources: Inferred from system architecture

## Conclusion

The Messaging System in WonderTrader's Python framework provides the communication infrastructure that ties together all components of the trading platform. It ensures reliable, efficient, and flexible data exchange between trading strategies, the execution engine, and external systems. This well-designed messaging architecture enables the development of complex trading strategies while maintaining the performance characteristics needed for real-time trading operations.