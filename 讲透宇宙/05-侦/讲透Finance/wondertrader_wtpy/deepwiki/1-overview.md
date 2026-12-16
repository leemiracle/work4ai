<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wtpy · page 1 Overview · fetched 2026-11-12 -->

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

