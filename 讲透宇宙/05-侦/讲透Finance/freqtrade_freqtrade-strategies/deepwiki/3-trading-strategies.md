<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade-strategies · page 3 Trading Strategies · fetched 2026-11-12 -->

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [user_data/hyperopts/GodStraHo.py](user_data/hyperopts/GodStraHo.py)
- [user_data/strategies/BreakEven.py](user_data/strategies/BreakEven.py)
- [user_data/strategies/Diamond.py](user_data/strategies/Diamond.py)
- [user_data/strategies/GodStra.py](user_data/strategies/GodStra.py)
- [user_data/strategies/Heracles.py](user_data/strategies/Heracles.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the trading strategies available in the freqtrade-strategies repository. It covers the different types of strategies, their implementation patterns, and their key characteristics. For information about hyperoptimization of strategy parameters, see [Hyperoptimization](#4), and for technical details about the strategy framework and interface, see [Strategy Framework](#2).

## Strategy Overview

Trading strategies in FreqTrade are Python classes that implement the `IStrategy` interface. Each strategy defines a specific approach to market analysis using various indicators and techniques to generate buy and sell signals.

```mermaid
flowchart TD
    A["Market Data"] --> B["Strategy Processing"]
    B --> C["Signal Generation"]
    
    subgraph "Strategy Processing"
        D["populate_indicators()"] --> E["DataFrame with Indicators"]
        E --> F["populate_entry_trend()"]
        E --> G["populate_exit_trend()"]
    end
    
    subgraph "Signal Generation"
        F --> H["Entry Signals"]
        G --> I["Exit Signals"]
    end
    
    C --> J["Trade Execution"]
    
    J --> K["Position Management"]
    K --> L["ROI-based Exit"]
    K --> M["Stoploss-based Exit"]
    K --> N["Trailing Stop-based Exit"]
    K --> O["Signal-based Exit"]
```

Sources: [user_data/strategies/GodStra.py:97-138](), [user_data/strategies/Diamond.py:125-141](), [user_data/strategies/Heracles.py:67-122]()

## Strategy Categorization

The freqtrade-strategies repository contains various types of strategies suited for different market conditions and trading styles:

```mermaid
classDiagram
    class IStrategy {
        <<interface>>
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
        +minimal_roi dict
        +stoploss float
        +timeframe str
    }
    
    IStrategy <|-- TechnicalIndicatorStrategies
    IStrategy <|-- MovingAverageStrategies
    IStrategy <|-- TimeBasedStrategies
    IStrategy <|-- TrendFollowingStrategies
    IStrategy <|-- ScalpingStrategies
    IStrategy <|-- FuturesStrategies
    
    class TechnicalIndicatorStrategies {
        Multiple technical indicators
        Complex signal generation
    }
    
    class MovingAverageStrategies {
        MA crossover signals
        Trend identification
    }
    
    class TimeBasedStrategies {
        Hour-based logic
        Time-dependent signals
    }
    
    class TrendFollowingStrategies {
        Trend strength indicators
        Direction identification
    }
    
    class ScalpingStrategies {
        Short timeframes
        Small profit targets
    }
    
    class FuturesStrategies {
        Leverage support
        Short position support
    }
    
    TechnicalIndicatorStrategies <|-- GodStra
    TechnicalIndicatorStrategies <|-- Diamond
    TechnicalIndicatorStrategies <|-- Heracles
    
    MovingAverageStrategies <|-- MultiMa
    MovingAverageStrategies <|-- Strategy001
    
    TimeBasedStrategies <|-- HourBasedStrategy
    TimeBasedStrategies <|-- SwingHighToSky
    
    TrendFollowingStrategies <|-- Supertrend
    TrendFollowingStrategies <|-- Bandtastic
    
    ScalpingStrategies <|-- Scalp
    ScalpingStrategies <|-- SmoothScalp
    
    FuturesStrategies <|-- VolatilitySystem
    FuturesStrategies <|-- TrendFollowingStrategy
```

Sources: [user_data/strategies/GodStra.py](), [user_data/strategies/Diamond.py](), [user_data/strategies/Heracles.py](), [README.md:38-44]()

## Technical Indicator Strategies

These strategies use a combination of technical indicators to generate trading signals based on complex conditions.

### GodStra Strategy

GodStra is a comprehensive strategy that leverages a wide range of technical indicators from the TA library. It uniquely defines buy and sell signal conditions using a DNA-like structure that compares indicators through various operators.

Key characteristics:
- Uses over 80 technical indicators from TA library
- DNA-based signal generation structure for flexible comparison operations
- Designed for mid to long timeframes (12h default)
- Requires a minimum of 30 days of market data (via AgeFilter)

```mermaid
flowchart LR
    A["Market Data"] --> B["TA Indicator Calculation"]
    B --> C["DNA-based Signal Comparison"]
    C --> D["Entry/Exit Signal Generation"]
    
    subgraph "DNA Structure"
        E["Indicator"] --"Operator"--> F["Comparison Target"]
        G["Example: trend_ichimoku_base <R 0.06295"]
    end
```

Sources: [user_data/strategies/GodStra.py:32-178](), [user_data/hyperopts/GodStraHo.py:30-51]()

### Diamond Strategy

Diamond is designed to be a "pure" strategy that primarily uses price and volume data rather than complex indicators. It generates signals based on crossover events between different data points.

Key characteristics:
- Focuses on raw OHLCV data
- Customizable through hyperoptimizable parameters
- Uses parametric crossover conditions for entry/exit signals
- Implements trailing stop for dynamic exit management

```mermaid
flowchart TD
    A["Dataframe OHLCV"] --> B["buy_fast_key vs buy_slow_key"]
    B --> C["Apply Vertical/Horizontal Push"]
    C --> D["Crossed Above Condition"]
    D --> E["Enter Long Signal"]
    
    F["Dataframe OHLCV"] --> G["sell_fast_key vs sell_slow_key"]
    G --> H["Apply Vertical/Horizontal Push"]
    H --> I["Crossed Below Condition"]
    I --> J["Exit Long Signal"]
```

Sources: [user_data/strategies/Diamond.py:53-155]()

### Heracles Strategy

Described as the "Strongest Son of GodStra", Heracles is a simplified version that uses fewer parameters. It focuses on volatility indicators to identify potential entry and exit points.

Key characteristics:
- Uses volatility indicators like Keltner Channels and Donchian Channels
- Requires a minimum of 100 days of market data
- Works on 4h timeframe by default
- Compares indicator relationships with divisional operations

Sources: [user_data/strategies/Heracles.py:28-121]()

## Strategy Components

All strategies implement several common components as required by the `IStrategy` interface:

| Component | Description | Example |
|-----------|-------------|---------|
| `minimal_roi` | Return on Investment targets at different time intervals | `{"0": 0.242, "13": 0.044, "51": 0.02, "170": 0}` |
| `stoploss` | Fixed stoploss level (negative value) | `-0.271` |
| `timeframe` | Candlestick timeframe for analysis | `'5m'`, `'1h'`, `'4h'`, `'12h'` |
| `populate_indicators` | Method to calculate technical indicators | Adds indicators to the dataframe |
| `populate_entry_trend` | Method to generate buy signals | Sets `enter_long` flag to 1 |
| `populate_exit_trend` | Method to generate sell signals | Sets `exit_long` flag to 1 |
| `trailing_stop` | Optional trailing stoploss settings | Controls dynamic stoploss adjustment |

Sources: [user_data/strategies/Diamond.py:61-91](), [user_data/strategies/GodStra.py:42-78](), [user_data/strategies/Heracles.py:32-57]()

## Strategy Implementation Structure

The typical implementation pattern for a FreqTrade strategy follows this structure:

```mermaid
flowchart TD
    A["Class Definition (inherits from IStrategy)"] --> B["Strategy Parameters"]
    B --> C["Hyperoptable Parameters (if applicable)"]
    C --> D["populate_indicators() Method"]
    D --> E["populate_entry_trend() Method"]
    E --> F["populate_exit_trend() Method"]
    
    subgraph "Required Components"
        G["minimal_roi"]
        H["stoploss"]
        I["timeframe"]
    end
    
    subgraph "Optional Components"
        J["trailing_stop settings"]
        K["custom_stoploss() Method"]
        L["informative_pairs() Method"]
    end
```

Sources: [user_data/strategies/Diamond.py:53-155](), [user_data/strategies/GodStra.py:32-178](), [user_data/strategies/Heracles.py:28-121]()

## Strategy Characteristics by Type

Different strategy types are designed for specific market conditions and trading styles:

| Strategy Type | Typical Timeframe | Trading Approach | Key Indicators | Example Strategies |
|---------------|-------------------|------------------|----------------|-------------------|
| Technical Indicator | 1h-12h | Multi-indicator analysis | Various technical indicators | GodStra, Diamond, Heracles |
| Moving Average | 15m-4h | Trend following | SMA, EMA, TEMA | MultiMa, Strategy001 |
| Time-Based | 5m-1h | Time pattern recognition | Hour-based conditions | HourBasedStrategy, SwingHighToSky |
| Trend Following | 1h-4h | Trend direction and strength | Supertrend, ADX | Supertrend, Bandtastic |
| Scalping | 1m-15m | Small, frequent profits | RSI, MFI, Stochastic | Scalp, SmoothScalp |
| Futures | 5m-4h | Leveraged trading | Volatility, Momentum | VolatilitySystem, FAdxSmaStrategy |

Sources: [README.md:38-54]()

## Special Purpose Strategies

Some strategies in the repository serve special purposes rather than being general trading strategies:

### BreakEven Strategy

A utility strategy designed to close positions at break-even or small profit. Useful when you want to stop trading but don't want to forcefully close positions at a loss.

Key characteristics:
- Empty buy/sell signal logic
- Configurable minimal_roi to determine acceptable exit points
- Intended for temporary use to exit positions gracefully

Sources: [user_data/strategies/BreakEven.py:8-69]()

## Strategy Optimization

Most strategies in the repository are designed to be optimized using Freqtrade's hyperopt functionality. This allows for fine-tuning strategy parameters to specific market conditions and trading pairs.

Common hyperoptable parameters include:
- Indicator selection (which indicators to use)
- Indicator thresholds (when to trigger signals)
- Comparison operators (greater than, less than, crossovers)
- Signal generation parameters (specific to each strategy)

For detailed information about hyperoptimization, see the [Hyperoptimization](#4) section.

Sources: [user_data/hyperopts/GodStraHo.py:54-199](), [user_data/strategies/Diamond.py:96-115](), [user_data/strategies/Heracles.py:62-65]()

## Performance Considerations

Strategy performance varies significantly depending on:
- Market conditions (trending, ranging, volatile)
- Trading pairs used
- Timeframe settings
- Hyperopt optimization
- Risk management settings

It's recommended to backtest strategies with your specific trading pairs and timeframes before using them in live trading.

Sources: [README.md:46-54]()

---

