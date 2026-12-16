<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade-strategies · page 2 Strategy Framework · fetched 2026-11-12 -->

# Strategy Framework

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

This document explains the foundational architecture that all trading strategies in the Freqtrade-strategies repository share. It covers the core `IStrategy` interface, required methods, standard parameters, and the data flow between different components. For information about specific strategy implementations, see [Trading Strategies](#3).

## The IStrategy Interface

All trading strategies in Freqtrade must implement the `IStrategy` interface, which defines the contract between the trading bot and strategy implementations. This interface ensures that strategies provide the necessary methods and parameters for the bot to execute trades consistently.

### Core Interface Definition

```mermaid
classDiagram
    class IStrategy {
        <<interface>>
        +INTERFACE_VERSION int
        +minimal_roi dict
        +stoploss float
        +timeframe str
        +trailing_stop bool
        +trailing_stop_positive float
        +trailing_stop_positive_offset float
        +trailing_only_offset_is_reached bool
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
    }

    IStrategy <|-- StrategyImplementation
    
    class StrategyImplementation {
        +buy_params dict
        +sell_params dict
        +custom_strategy_methods()
    }
```

Sources: [user_data/strategies/GodStra.py:32-66](), [user_data/strategies/Heracles.py:28-57](), [user_data/strategies/Diamond.py:53-93]()

## Required Methods

Every strategy must implement three essential methods that process market data and generate trading signals:

### 1. populate_indicators(dataframe, metadata)

This method adds technical indicators to the DataFrame containing OHLCV (Open, High, Low, Close, Volume) market data. It's always called first in the processing sequence.

```python
def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
    # Calculate and add indicators to dataframe
    # Example: add moving averages, RSI, MACD, etc.
    return dataframe
```

Sources: [user_data/strategies/Heracles.py:67-89](), [user_data/strategies/GodStra.py:88-95]()

### 2. populate_entry_trend(dataframe, metadata)

This method analyzes indicators and adds buy signals to the dataframe by setting the `enter_long` column to 1 where conditions are met.

```python
def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
    # Define buy conditions and set entry signals
    # dataframe.loc[conditions, 'enter_long'] = 1
    return dataframe
```

Sources: [user_data/strategies/GodStra.py:97-137](), [user_data/strategies/Diamond.py:125-140](), [user_data/strategies/Heracles.py:91-114]()

### 3. populate_exit_trend(dataframe, metadata)

This method defines sell conditions and adds exit signals to the dataframe by setting the `exit_long` column to 1 where conditions are met.

```python
def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
    # Define sell conditions and set exit signals
    # dataframe.loc[conditions, 'exit_long'] = 1
    return dataframe
```

Sources: [user_data/strategies/Diamond.py:142-155](), [user_data/strategies/GodStra.py:140-178]()

## Strategy Parameters

All strategies must define several key parameters to control risk management and timeframes:

### 1. Minimal ROI (Return on Investment)

A time-based profit target configuration specified as a dictionary. The keys represent minutes from trade entry, and values represent minimum profit percentages to close the trade.

```python
# Example ROI configuration
minimal_roi = {
    "0": 0.10,    # Take 10% profit immediately
    "30": 0.05,   # Take 5% profit after 30 minutes
    "60": 0.02,   # Take 2% profit after 60 minutes
    "120": 0      # Take any profit after 120 minutes
}
```

Sources: [user_data/strategies/Diamond.py:76-83](), [user_data/strategies/GodStra.py:60-65](), [user_data/strategies/Heracles.py:46-51]()

### 2. Stoploss

A fixed percentage from the entry price that defines when to exit a losing trade:

```python
stoploss = -0.25  # Exit if price drops 25% from entry
```

Sources: [user_data/strategies/Diamond.py:86](), [user_data/strategies/GodStra.py:69](), [user_data/strategies/Heracles.py:54]()

### 3. Timeframe

The candle interval used for analysis and trading:

```python
timeframe = '5m'  # Use 5-minute candles
```

Sources: [user_data/strategies/Diamond.py:93](), [user_data/strategies/GodStra.py:77](), [user_data/strategies/Heracles.py:57]()

### 4. Optional: Trailing Stop

Parameters for dynamic stop-loss adjustment that follows price as it moves in your favor:

```python
trailing_stop = True                      # Enable trailing stop
trailing_stop_positive = 0.01             # Move stop to 1% below current price
trailing_stop_positive_offset = 0.02      # Start trailing after 2% profit
trailing_only_offset_is_reached = True    # Only trail after reaching offset
```

Sources: [user_data/strategies/Diamond.py:88-91](), [user_data/strategies/GodStra.py:72-75]()

## Data Flow in Strategies

The following diagram illustrates how data flows through the strategy system:

```mermaid
flowchart TD
    A["Market OHLCV Data"] --> B["populate_indicators()"]
    B --> C["DataFrame with Indicators"]
    C --> D["populate_entry_trend()"]
    C --> E["populate_exit_trend()"]
    D --> F["Entry Signals (enter_long=1)"]
    E --> G["Exit Signals (exit_long=1)"]
    F --> H["FreqTrade Trading Engine"]
    G --> H
    H --> I["Trade Execution"]
    H --> J["Position Management"]
    J --> K["ROI-based Exit"]
    J --> L["Stoploss Exit"]
    J --> M["Trailing Stop Exit"]
    J --> N["Signal-based Exit"]
```

Sources: [user_data/strategies/GodStra.py:88-178](), [user_data/strategies/Heracles.py:67-121](), [user_data/strategies/Diamond.py:117-155]()

## Hyperoptable Parameters

Many strategies define hyperoptable parameters that can be optimized by Freqtrade's built-in hyperoptimization framework:

```python
# Parameter definition with optimization ranges
buy_vertical_push = DecimalParameter(0.5, 1.5, decimals=3, default=1, space='buy')
buy_horizontal_push = IntParameter(0, 10, default=0, space='buy')
buy_fast_key = CategoricalParameter(
    ['open', 'high', 'low', 'close', 'volume'], 
    default='ma_fast', 
    space='buy'
)
```

The parameter types include:
- `IntParameter`: For integer values
- `DecimalParameter`: For floating-point values
- `CategoricalParameter`: For selecting from predefined options

Sources: [user_data/strategies/Diamond.py:96-115](), [user_data/strategies/Heracles.py:62-65]()

## Strategy Inheritance Hierarchy

The Freqtrade-strategies repository contains various strategy implementations with different approaches and complexity levels:

```mermaid
classDiagram
    class IStrategy {
        <<interface>>
        +populate_indicators()
        +populate_entry_trend()
        +populate_exit_trend()
        +minimal_roi
        +stoploss
        +timeframe
    }
    
    IStrategy <|-- TechnicalStrategies
    IStrategy <|-- TimeBasedStrategies
    IStrategy <|-- ScalpingStrategies
    IStrategy <|-- UtilityStrategies
    
    class TechnicalStrategies {
        "Technical indicator-based"
    }
    
    class TimeBasedStrategies {
        "Hour and time-dependent"
    }
    
    class ScalpingStrategies {
        "High-frequency trading"
    }
    
    class UtilityStrategies {
        "Special purpose strategies"
    }
    
    TechnicalStrategies <|-- GodStra
    TechnicalStrategies <|-- Heracles
    TechnicalStrategies <|-- Diamond
    
    TimeBasedStrategies <|-- HourBasedStrategy
    TimeBasedStrategies <|-- SwingHighToSky
    
    ScalpingStrategies <|-- Scalp
    ScalpingStrategies <|-- SmoothScalp
    
    UtilityStrategies <|-- BreakEven
```

Sources: [user_data/strategies/GodStra.py:32](), [user_data/strategies/Heracles.py:28](), [user_data/strategies/Diamond.py:53](), [user_data/strategies/BreakEven.py:8]()

## Hyperoptimization Integration

Strategies can be optimized using Freqtrade's hyperopt functionality, which employs genetic algorithms to find optimal parameter combinations.

```mermaid
flowchart TD
    A["Strategy Implementation"] --> B["Hyperopt Class\n(e.g., GodStraHo)"]
    B --> C["Parameter Space Definition"]
    C --> D["Buy Parameters"]
    C --> E["Sell Parameters"]
    D --> F["Genetic Algorithm"]
    E --> F
    F --> G["Parameter Testing"]
    G --> H["Backtesting"]
    H --> I["Performance Metrics"]
    I --> F
    F --> J["Optimal Parameters"]
    J --> K["Optimized Strategy"]
```

Sources: [user_data/hyperopts/GodStraHo.py:1-199]()

## Common Strategy Components

### Technical Indicators

Most strategies rely on technical indicators calculated in the `populate_indicators` method:

| Common Indicator Types | Examples | Purpose |
|------------------------|----------|---------|
| Moving Averages | SMA, EMA, TEMA | Trend identification |
| Oscillators | RSI, Stochastic, CCI | Overbought/oversold conditions |
| Volatility | Bollinger Bands, ATR | Market volatility measurement |
| Volume | OBV, MFI | Volume confirmation |
| Trend | MACD, ADX, Ichimoku | Trend strength and direction |

Sources: [user_data/strategies/GodStra.py:88-95](), [user_data/strategies/Heracles.py:67-89]()

### Signal Generation Logic

Buy and sell signals typically follow these patterns:

1. **Crossover signals**: When one indicator crosses another
   ```python
   qtpylib.crossed_above(dataframe['fast_ma'], dataframe['slow_ma'])
   ```

2. **Threshold signals**: When an indicator crosses a specific value
   ```python
   dataframe['rsi'] < 30  # Oversold condition
   ```

3. **Combination signals**: Multiple conditions combined with logical operators
   ```python
   reduce(lambda x, y: x & y, conditions)  # All conditions must be true
   ```

Sources: [user_data/strategies/Diamond.py:125-140](), [user_data/strategies/GodStra.py:97-137]()

## Strategy Development Process

The typical workflow for developing a strategy:

1. **Implementation**: Create a class inheriting from IStrategy
2. **Backtesting**: Test against historical data
3. **Hyperoptimization**: Find optimal parameters 
4. **Validation**: Test on different market conditions
5. **Production**: Deploy with real-time data

For more information on developing your own strategies, see [Getting Started](#6).

Sources: [README.md:14-16](), [README.md:75-79]()

---

