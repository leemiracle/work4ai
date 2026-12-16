<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 6 Backtesting and Simulation · fetched 2026-11-12 -->

# Backtesting and Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKG-INFO](PKG-INFO)
- [README.md](README.md)
- [doc/conf.py](doc/conf.py)
- [doc/version.rst](doc/version.rst)
- [setup.py](setup.py)
- [tqsdk/__version__.py](tqsdk/__version__.py)
- [tqsdk/algorithm/time_table_generater.py](tqsdk/algorithm/time_table_generater.py)
- [tqsdk/api.py](tqsdk/api.py)
- [tqsdk/backtest.py](tqsdk/backtest.py)
- [tqsdk/backtest/backtest.py](tqsdk/backtest/backtest.py)
- [tqsdk/connect.py](tqsdk/connect.py)
- [tqsdk/data_series.py](tqsdk/data_series.py)
- [tqsdk/lib/target_pos_scheduler.py](tqsdk/lib/target_pos_scheduler.py)
- [tqsdk/lib/target_pos_task.py](tqsdk/lib/target_pos_task.py)
- [tqsdk/lib/time_table.py](tqsdk/lib/time_table.py)
- [tqsdk/log.py](tqsdk/log.py)
- [tqsdk/objs_not_entity.py](tqsdk/objs_not_entity.py)
- [tqsdk/tools/downloader.py](tqsdk/tools/downloader.py)
- [tqsdk/tqwebhelper.py](tqsdk/tqwebhelper.py)
- [tqsdk/tradeable/sim/tqsim.py](tqsdk/tradeable/sim/tqsim.py)

</details>



The backtesting and simulation framework provides comprehensive testing capabilities for trading strategies, allowing users to evaluate performance against historical data and simulate live trading conditions without real capital risk. This system supports historical backtesting with `TqBacktest`, step-by-step replay with `TqReplay`, and real-time simulation with `TqSim`.

For live trading functionality, see [Account System](#3). For strategy implementation patterns, see [Trading Strategies](#4). For data analysis tools, see [Technical Analysis](#5).

## Architecture Overview

The backtesting and simulation system operates through several interconnected components that handle data management, order matching, and performance tracking. The `TqApi` serves as the central entry point, where the `backtest` parameter accepts either `TqBacktest` or `TqReplay` objects [tqsdk/api.py:101-102]().

**Backtesting and Simulation Architecture**
```mermaid
graph TB
    subgraph "User_Interface"
        Strategy["Strategy_Code"]
        WebUI["TqWebHelper<br/>(Web_Dashboard)"]
    end
    
    subgraph "Backtesting_Core"
        TqBacktest["TqBacktest<br/>(Historical_Testing)"]
        TqReplay["TqReplay<br/>(Step-by-step_Replay)"]
    end
    
    subgraph "Simulation_Engine"
        TqSim["TqSim<br/>(Order_Matching)"]
        BaseSim["BaseSim<br/>(Base_Simulation)"]
    end
    
    subgraph "Data_Management"
        DataDownloader["DataDownloader<br/>(Historical_Data)"]
        DataSeries["DataSeries<br/>(Caching_&_Processing)"]
        BtQuote["BtQuote<br/>(Quote_Generation)"]
    end
    
    Strategy --> TqBacktest
    Strategy --> TqReplay
    Strategy --> TqSim
    
    TqBacktest --> TqSim
    TqReplay --> TqSim
    
    TqSim --> BaseSim
    
    TqBacktest --> DataSeries
    TqBacktest --> BtQuote
    DataDownloader --> DataSeries
    
    WebUI --> TqBacktest
    WebUI --> TqReplay
    WebUI --> TqSim
```

Sources: [tqsdk/api.py:101-102](), [tqsdk/backtest.py:34-68](), [tqsdk/tradeable/sim/tqsim.py:16-47](), [tqsdk/tqwebhelper.py:25-73]()

## TqBacktest - Historical Backtesting

`TqBacktest` is the primary class for running strategies against historical market data. When passed to `TqApi`, the strategy enters backtest mode, where `wait_update` advances time based on historical data availability [tqsdk/backtest.py:34-64]().

**TqBacktest Data Flow**
```mermaid
graph LR
    subgraph "Initialization"
        StartDT["start_dt"]
        EndDT["end_dt"]
        Config["TqBacktest(start_dt, end_dt)"]
    end
    
    subgraph "Data_Pipeline"
        ContTable["continuous_table<br/>(Main_Contract_History)"]
        SerialGen["_gen_serial<br/>(K-line/Tick_Generator)"]
        QuoteGen["BtQuote<br/>(Quote_Generation)"]
    end
    
    subgraph "Time_Management"
        CurrentDT["_current_dt<br/>(Current_Time)"]
        Diffs["_diffs<br/>(Market_Data_Updates)"]
    end
    
    StartDT --> Config
    EndDT --> Config
    Config --> ContTable
    Config --> SerialGen
    
    SerialGen --> QuoteGen
    SerialGen --> CurrentDT
    QuoteGen --> Diffs
    CurrentDT --> Diffs
```

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `TqBacktest` | Main class for historical backtesting | [tqsdk/backtest.py:34-68]() |
| `BtQuote` | Prototype for backtest quote objects | [tqsdk/backtest.py:27-32]() |
| `_run` | Internal task managing the backtest loop | [tqsdk/backtest.py:96-150]() |
| `continuous_table` | Map of historical main/continuous contracts | [tqsdk/backtest.py:104-105]() |

For details, see [TqBacktest](#6.1).

Sources: [tqsdk/backtest.py:27-105](), [tqsdk/api.py:154-159]()

## TqReplay - Data Replay

`TqReplay` provides time-driven replay mode for detailed analysis. It allows users to "replay" a specific trading day or period, which is particularly useful for debugging strategies under realistic time constraints [tqsdk/api.py:101]().

In the `TqWebHelper` system, the action mode is explicitly set to "replay" when an instance of `TqReplay` is detected [tqsdk/tqwebhelper.py:100](). This mode supports stepping through market data to observe strategy behavior at specific timestamps [tqsdk/tqwebhelper.py:59-61]().

For details, see [TqReplay](#6.2).

Sources: [tqsdk/api.py:101-102](), [tqsdk/tqwebhelper.py:59-61](), [tqsdk/tqwebhelper.py:99-100]()

## Simulation Trading

Simulation trading is handled by `TqSim` (for futures) and `TqSimStock` (for stocks), which inherit from `BaseSim` [tqsdk/api.py:75](). These classes provide a local matching engine that simulates exchange behavior without requiring a real broker connection.

**Simulation Order Matching**
```mermaid
graph TB
    subgraph "Entity_Space"
        TqSimClass["tqsdk.tradeable.TqSim"]
        BaseSimClass["tqsdk.tradeable.sim.BaseSim"]
        TqApiClass["tqsdk.api.TqApi"]
    end

    subgraph "Logic_Flow"
        Match["Order_Matching_Logic"]
        QuoteUpdate["Quote_Update_Trigger"]
        Balance["Balance_Calculation"]
    end

    TqApiClass -- "manages" --> TqSimClass
    TqSimClass -- "inherits" --> BaseSimClass
    BaseSimClass -- "executes" --> Match
    QuoteUpdate -- "triggers" --> Match
    Match -- "updates" --> Balance
```

### Matching Rules
- **Price Matching**: Orders are matched against `ask_price1` and `bid_price1` from the market data stream [tqsdk/backtest.py:59-60]().
- **Configurable Rules**: Users can set custom margin rates and commission fees to simulate specific broker environments.
- **Account Types**: `TqSim` for futures and `TqSimStock` for stock simulation [tqsdk/api.py:118-120]().

For details, see [Simulation Trading](#6.3).

Sources: [tqsdk/api.py:75](), [tqsdk/api.py:118-120](), [tqsdk/backtest.py:59-60]()

## Performance Analysis

TqSdk includes tools to evaluate the effectiveness of strategies post-backtest. This includes generating trade logs and calculating key performance metrics.

**Performance Analysis Flow**
```mermaid
graph LR
    subgraph "Data_Sources"
        Orders["Order_History"]
        Trades["Trade_Records"]
        Daily["Daily_Settlement"]
    end

    subgraph "Analysis_Entities"
        TqWebHelper["TqWebHelper<br/>(Visualization)"]
        DataDownloader["DataDownloader<br/>(Export)"]
    end

    Orders --> TqWebHelper
    Trades --> TqWebHelper
    Daily --> TqWebHelper
    TqWebHelper -- "displays" --> Metrics["ROI_/_Drawdown_/_Sharpe"]
```

The `DataDownloader` tool is often used in conjunction with backtesting to export historical data to CSV for external analysis [tqsdk/tools/downloader.py:32-45](). It supports downloading ticks and K-lines for multiple symbols aligned by time [tqsdk/tools/downloader.py:52-54]().

For details, see [Performance Analysis](#6.4).

Sources: [tqsdk/tools/downloader.py:32-54](), [tqsdk/tqwebhelper.py:133-140]()

---

