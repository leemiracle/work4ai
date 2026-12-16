<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade · page 5 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/freqai.md](docs/freqai.md)
- [freqtrade/freqai/data_drawer.py](freqtrade/freqai/data_drawer.py)
- [freqtrade/freqai/data_kitchen.py](freqtrade/freqai/data_kitchen.py)
- [freqtrade/freqai/freqai_interface.py](freqtrade/freqai/freqai_interface.py)
- [freqtrade/freqai/utils.py](freqtrade/freqai/utils.py)
- [freqtrade/freqtradebot.py](freqtrade/freqtradebot.py)
- [freqtrade/optimize/backtesting.py](freqtrade/optimize/backtesting.py)
- [freqtrade/strategy/interface.py](freqtrade/strategy/interface.py)
- [freqtrade/templates/FreqaiExampleStrategy.py](freqtrade/templates/FreqaiExampleStrategy.py)

</details>



This page documents Freqtrade's advanced trading capabilities that extend beyond basic strategy execution. These features enable sophisticated trading approaches including machine learning predictions, dynamic position sizing, custom order logic, and leveraged trading. For basic strategy development, see [Strategy Interface and Development](#2.3). For order execution fundamentals, see [Order Execution and Pricing](#2.6).

## Overview of Advanced Capabilities

Freqtrade provides four major categories of advanced features:

| Feature Category | Primary Use Case | Key Components |
|-----------------|------------------|----------------|
| **FreqAI Machine Learning** | Predictive modeling for market forecasting | `IFreqaiModel`, `FreqaiDataKitchen`, `FreqaiDataDrawer` |
| **Strategy Callbacks** | Custom trade logic and price optimization | `confirm_trade_entry`, `custom_stoploss`, `custom_exit` |
| **Position Adjustment** | Dollar-cost averaging and dynamic sizing | `adjust_trade_position`, `process_open_trade_positions` |
| **Futures Trading** | Leveraged trading with margin management | `update_funding_fees`, `update_all_liquidation_prices` |

Each feature integrates with the core `FreqtradeBot` orchestrator while maintaining clear separation of concerns through well-defined interfaces.

Sources: [freqtrade/freqtradebot.py:74-172](), [freqtrade/strategy/interface.py:52-137](), [freqtrade/freqai/freqai_interface.py:36-57]()

## FreqAI Machine Learning System

FreqAI is a sandbox for deploying robust machine learning libraries on real-time data. It automates training predictive models to generate market forecasts based on a set of input signals. For details, see [FreqAI Machine Learning System](#5.1).

### System Architecture

```mermaid
graph TB
    subgraph "Strategy Layer"
        Strategy["IStrategy<br/>FreqaiExampleStrategy"]
        FeatureEng["feature_engineering_*()<br/>populate_indicators()"]
    end
    
    subgraph "FreqAI Core"
        FreqAI["IFreqaiModel<br/>concrete implementation"]
        Start["start()<br/>Entry point per pair"]
        Train["train()<br/>Model training"]
        Predict["predict()<br/>Model inference"]
    end
    
    subgraph "Data Management"
        DataKitchen["FreqaiDataKitchen<br/>Non-persistent processing"]
        DataDrawer["FreqaiDataDrawer<br/>Persistent storage"]
        Pipeline["Pipeline<br/>datasieve transforms"]
    end
    
    subgraph "Persistence"
        ModelFiles["*.joblib / *.zip<br/>Trained models"]
        Metadata["global_metadata.json<br/>Model metadata"]
        HistPred["historic_predictions.pkl<br/>Prediction cache"]
        PairDict["pair_dictionary.json<br/>Model tracking"]
    end
    
    Strategy --> FeatureEng
    Strategy --> FreqAI
    
    FreqAI --> Start
    Start --> DataKitchen
    Start --> DataDrawer
    
    DataKitchen --> Pipeline
    Pipeline --> Train
    Train --> Predict
    
    DataDrawer --> ModelFiles
    DataDrawer --> Metadata
    DataDrawer --> HistPred
    DataDrawer --> PairDict
    
    Predict --> Strategy
```

**FreqAI Component Architecture**

The system follows a three-layer design:

1. **Strategy Layer**: Users define features via `feature_engineering_expand_all()`, `feature_engineering_expand_basic()`, and `feature_engineering_standard()` methods. Features are prepended with `%` to be recognized by FreqAI internals [freqtrade/templates/FreqaiExampleStrategy.py:59-59]().
2. **FreqAI Core**: The `IFreqaiModel` abstract class at [freqtrade/freqai/freqai_interface.py:36-36]() provides the training and prediction interface.
3. **Data Management**: `FreqaiDataKitchen` handles per-pair data processing (normalization, train/test splitting) [freqtrade/freqai/data_kitchen.py:32-32](). `FreqaiDataDrawer` manages persistent storage and remains persistent throughout live/dry runs [freqtrade/freqai/data_drawer.py:48-52]().

Sources: [freqtrade/freqai/freqai_interface.py:36-154](), [freqtrade/freqai/data_kitchen.py:32-178](), [freqtrade/freqai/data_drawer.py:48-108](), [freqtrade/templates/FreqaiExampleStrategy.py:14-168]()

## Strategy Callbacks and Customization

Advanced strategy customization is achieved through callbacks that allow the strategy to override default bot behavior for entry, exit, and pricing decisions. For details, see [Strategy Callbacks and Customization](#5.2).

### Lifecycle Callbacks

The `IStrategy` interface defines several optional methods that the `FreqtradeBot` calls during its loop:

- **Confirmation Callbacks**: `confirm_trade_entry()` [freqtrade/strategy/interface.py:353-387]() and `confirm_trade_exit()` [freqtrade/strategy/interface.py:389-425]() allow the strategy to veto a trade just before order placement.
- **Price Customization**: `custom_entry_price()` [freqtrade/strategy/interface.py:501-527]() and `custom_exit_price()` [freqtrade/strategy/interface.py:529-555]() enable strategies to set specific limit prices based on order book depth or other indicators.
- **Risk Management**: `custom_stoploss()` [freqtrade/strategy/interface.py:441-470]() allows for dynamic, non-linear stoploss values that can change over the life of a trade.

Sources: [freqtrade/strategy/interface.py:299-800](), [freqtrade/freqtradebot.py:653-711]()

## Position Adjustment and DCA

The position adjustment system allows strategies to increase or decrease the size of an open position, enabling Dollar-Cost Averaging (DCA) and partial profit-taking. For details, see [Position Adjustment and DCA](#5.3).

The `adjust_trade_position()` callback at [freqtrade/strategy/interface.py:649-690]() is the central hook for this feature. When `position_adjustment_enable` is set to `True` [freqtrade/strategy/interface.py:118-118](), the bot calls this method for every open trade in each loop iteration. The strategy returns a stake amount (positive to buy more, negative to sell some) or `None` to do nothing.

Sources: [freqtrade/freqtradebot.py:716-830](), [freqtrade/strategy/interface.py:649-690]()

## Futures and Margin Trading

Freqtrade supports futures-specific functionality including leverage, short selling, and funding fee tracking. For details, see [Futures and Margin Trading](#5.4).

### Futures Integration Diagram

```mermaid
graph LR
    subgraph "FreqtradeBot Core"
        FTB["FreqtradeBot"]
        Loop["Main Loop"]
        Sched["Scheduler"]
    end
    
    subgraph "Futures Maintenance"
        FF["update_funding_fees()"]
        LP["update_all_liquidation_prices()"]
        Wal["wallets.update()"]
    end
    
    subgraph "Exchange Layer"
        CCXT["Exchange (ccxt)"]
        LevTiers["leverage_tiers"]
    end
    
    FTB --> Sched
    Sched -->|30 min intervals| FF
    Sched -->|30 min intervals| LP
    Sched -->|30 min intervals| Wal
    
    FF --> CCXT
    LP --> CCXT
    FTB -->|load_leverage_tiers| LevTiers
```

When `trading_mode` is set to `FUTURES` [freqtrade/freqtradebot.py:114-114](), the bot initializes a `Scheduler` to periodically update funding fees and liquidation prices [freqtrade/freqtradebot.py:158-172](). Leverage is managed via the `leverage()` callback at [freqtrade/strategy/interface.py:766-800](), allowing the strategy to specify leverage per trade.

Sources: [freqtrade/freqtradebot.py:114-172](), [freqtrade/leverage/liquidation_price.py:46-53](), [freqtrade/strategy/interface.py:766-800]()

## Pair List Management

The `PairListManager` at [freqtrade/plugins/pairlistmanager.py]() provides a plugin-based system for dynamically selecting which pairs the bot should trade. For details, see [Pair List Management](#5.5).

Built-in handlers include:
- **StaticPairList**: A fixed list of pairs.
- **VolumePairList**: Selects top pairs by trading volume.
- **PrecisionFilter**: Removes pairs that don't meet exchange precision requirements.
- **PriceFilter**: Filters pairs based on absolute price or price change.

Sources: [freqtrade/freqtradebot.py:51-51](), [freqtrade/freqtradebot.py:126-128]()

## Protection Mechanisms

The `ProtectionManager` at [freqtrade/plugins/protectionmanager.py]() implements a guard system to stop the bot from trading under specific conditions, such as high drawdown or a series of losing trades. For details, see [Protection Mechanisms](#5.6).

Protections are defined in the strategy via the `protections` list [freqtrade/strategy/interface.py:131-131](). Common protections include `StoplossGuard`, `MaxDrawdownProtection`, and `CooldownPeriod`.

Sources: [freqtrade/freqtradebot.py:52-52](), [freqtrade/strategy/interface.py:131-131]()

## Plotting and Data Analysis

Freqtrade includes a comprehensive plotting system for strategy visualization and backtesting result analysis. For details, see [Plotting and Data Analysis](#5.7).

Strategies can define a `plot_config` [freqtrade/strategy/interface.py:145-145]() to specify which indicators and signals should be rendered on charts. The system supports generating interactive HTML charts that combine OHLCV data, technical indicators, and trade entry/exit points.

Sources: [freqtrade/strategy/interface.py:145-145](), [freqtrade/optimize/backtesting.py:56-63]()

---

