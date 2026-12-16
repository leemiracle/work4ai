<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade-strategies · page 6 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [user_data/hyperopts/GodStraHo.py](user_data/hyperopts/GodStraHo.py)

</details>



This page provides an overview of how to begin using and developing trading strategies with the freqtrade-strategies repository. It covers the basic workflow from selection to implementation of trading strategies in the Freqtrade trading bot. For detailed installation instructions, see [Installation and Setup](#6.1). For specific information on testing and optimizing strategies, see [Backtesting and Optimization](#6.2).

## What is freqtrade-strategies?

The freqtrade-strategies repository is a collection of free buy/sell strategies for the [Freqtrade](https://github.com/freqtrade/freqtrade) cryptocurrency trading bot. These strategies implement the `IStrategy` interface and provide signal generation logic for trade entries and exits.

Sources: [README.md:1-5]()

## Prerequisites

Before using the strategies in this repository, you need:

1. A working installation of Freqtrade (version 2022.4 or newer)
2. Basic understanding of Python and trading concepts
3. Knowledge of how Freqtrade operates

```mermaid
flowchart TD
    A["Prerequisites"] --> B["Freqtrade Installation"]
    A --> C["Python Knowledge"]
    A --> D["Trading Concepts"]
    B --> E["Working Freqtrade Instance"]
    E --> F["Ready to Use Strategies"]
    
    style A stroke-width:2px
    style F stroke-width:2px
```

**Diagram: Prerequisites for using freqtrade-strategies**

Sources: [README.md:5](), [README.md:18-20](), [README.md:82]()

## Strategy Workflow Overview

The typical workflow for using strategies from the freqtrade-strategies repository follows these steps:

```mermaid
flowchart LR
    A["Select Strategy"] --> B["Install Strategy"]
    B --> C["Configure Bot"]
    C --> D1["Backtest"]
    D1 --> D2["Optimize"]
    D2 --> D1
    D2 --> E["Run in Dry Mode"]
    E --> F["Deploy for Live Trading"]
    
    style A stroke-width:2px
    style F stroke-width:2px
```

**Diagram: Workflow for implementing freqtrade strategies**

Sources: [README.md:14-16](), [README.md:80-90](), [README.md:95-102]()

## Strategy Selection

The repository contains multiple strategies with different characteristics. When selecting a strategy, consider:

1. **Trading timeframe** - Strategies are designed for different timeframes (short: minutes, medium: hours, long: days)
2. **Trading approach** - Different methods like trend following, mean reversion, volatility breakout
3. **Market conditions** - Some strategies only work in specific market conditions
4. **Performance metrics** - Check backtesting results to understand typical behavior

The strategy table in the README provides a quick reference for comparing basic metrics of different strategies:

| Strategy | Buy count | AVG profit % | Total profit | AVG duration | Backtest period |
|----------|-----------|--------------|--------------|--------------|-----------------|
| Strategy001 | 55 | 0.05 | 0.00012102 | 476.1 | 2018-01-10 to 2018-01-30 |
| Strategy002 | 9 | 3.21 | 0.00114807 | 189.4 | 2018-01-10 to 2018-01-30 |
| ... | ... | ... | ... | ... | ... |

Sources: [README.md:33-52]()

## Installing a Strategy

To install a strategy from the repository:

1. Select a strategy from the [user_data/strategies](https://github.com/freqtrade/freqtrade-strategies/tree/main/user_data/strategies) directory
2. Copy the strategy file (.py)
3. Paste it into your Freqtrade installation's `user_data/strategies` folder
4. Run Freqtrade with the selected strategy

```mermaid
classDiagram
    class IStrategy {
        <<interface>>
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
        +minimal_roi dict
        +stoploss float
    }
    
    class UserSelectedStrategy {
        +populate_indicators() DataFrame
        +populate_entry_trend() DataFrame
        +populate_exit_trend() DataFrame
        +minimal_roi dict
        +stoploss float
        +timeframe str
    }
    
    class FreqtradeBot {
        +strategy: IStrategy
        +analyze_ticker()
        +create_trade()
        +process_stopped_trades()
    }
    
    IStrategy <|.. UserSelectedStrategy
    FreqtradeBot o-- IStrategy : uses
```

**Diagram: Relationship between strategy code and Freqtrade bot**

Sources: [README.md:80-90]()

## Testing a Strategy

Before using a strategy with real funds, always test thoroughly:

1. **Basic backtesting**:
   ```bash
   freqtrade backtesting --strategy StrategyName
   ```

2. **Data preparation**:
   ```bash
   freqtrade download-data --days 100
   ```

3. **Hyperoptimization** (parameter tuning):
   ```bash
   freqtrade hyperopt --hyperopt StrategyNameHo --hyperopt-loss SharpeHyperOptLossDaily --spaces all --strategy StrategyName
   ```

```mermaid
flowchart TD
    A["Download Historical Data"] --> B["Initial Backtesting"]
    B --> C{"Results\nSatisfactory?"}
    C -->|No| D["Parameter Optimization\n(Hyperopt)"]
    D --> B
    C -->|Yes| E["Dry Run Testing"]
    E --> F{"Performance\nConsistent?"}
    F -->|No| G["Strategy Refinement"]
    G --> B
    F -->|Yes| H["Live Trading"]
    
    style A stroke-width:2px
    style H stroke-width:2px
```

**Diagram: Strategy testing workflow**

Sources: [README.md:94-112](), [user_data/hyperopts/GodStraHo.py:6]()

## Strategy Components

Each strategy in the repository includes several key components:

1. **Minimal ROI** - Return on investment targets at different time intervals
2. **Stoploss** - Predefined stoploss level to manage risk
3. **Buy signals** - Logic to determine entry points
4. **Sell signals** - Logic to determine exit points
5. **Indicators** - Technical indicators used for trading decisions

```mermaid
classDiagram
    class StrategyComponents {
        +Technical Indicators
        +Entry Signals
        +Exit Signals
        +Risk Management
        +Optimization Settings
    }
    
    class TechnicalIndicators {
        +Moving Averages
        +Oscillators
        +Volatility
        +Trend Indicators
        +Volume Analysis
    }
    
    class EntrySignals {
        +populate_entry_trend()
        +buy_conditions
        +timeframe filters
    }
    
    class ExitSignals {
        +populate_exit_trend()
        +sell_conditions
        +dynamic exits
    }
    
    class RiskManagement {
        +minimal_roi
        +stoploss
        +trailing_stop
        +custom_stoploss()
    }
    
    StrategyComponents o-- TechnicalIndicators
    StrategyComponents o-- EntrySignals
    StrategyComponents o-- ExitSignals
    StrategyComponents o-- RiskManagement
```

**Diagram: Strategy components structure**

Sources: [README.md:70-77]()

## Important Considerations

1. **Risk Management**: 
   - Always start with backtesting and dry-run testing
   - Do not use real money until you understand the strategy's behavior
   - Consider the risk/reward ratio of each strategy

2. **Optimization**:
   - Strategies may need optimization for your specific exchange and pairs
   - Hyperoptimization can help find optimal parameters
   - Be careful of overfitting to historical data

3. **Market Conditions**:
   - Strategies perform differently depending on market conditions
   - Some strategies are designed for specific market types
   - Monitor strategy performance and adjust as needed

4. **Disclaimer**:
   - These strategies are for educational purposes only
   - Use at your own risk
   - Past performance does not guarantee future results

Sources: [README.md:7-16](), [README.md:49-52]()

## Next Steps

After understanding the basics, you can explore:

1. [Installation and Setup](#6.1) - Detailed instructions for setting up Freqtrade and strategies
2. [Backtesting and Optimization](#6.2) - In-depth guide on testing and tuning strategies
3. [Contributing Guidelines](#6.3) - How to contribute your own strategies to the repository

You can also customize existing strategies or develop your own by following the patterns established in the repository's strategies.

Sources: [README.md:56-59]()

---

