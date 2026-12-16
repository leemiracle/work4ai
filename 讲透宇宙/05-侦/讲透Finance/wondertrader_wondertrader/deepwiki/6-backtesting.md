<!-- source: DeepWiki mcp.deepwiki.com · repo wondertrader/wondertrader · page 6 Backtesting · fetched 2026-11-12 -->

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

