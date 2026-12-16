<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wtpy · page 3 Core Components · fetched 2026-11-12 -->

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

