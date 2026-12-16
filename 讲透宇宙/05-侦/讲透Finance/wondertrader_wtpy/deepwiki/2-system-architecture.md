<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wtpy · page 2 System Architecture · fetched 2026-11-12 -->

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

