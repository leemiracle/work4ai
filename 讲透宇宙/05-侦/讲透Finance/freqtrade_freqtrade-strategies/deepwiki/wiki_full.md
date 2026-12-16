# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [user_data/hyperopts/GodStraHo.py](user_data/hyperopts/GodStraHo.py)

</details>



This document provides an introduction to the freqtrade-strategies repository, which is a collection of trading strategies designed for the Freqtrade cryptocurrency trading bot. The repository contains various strategy implementations along with hyperoptimization files for parameter tuning.

For detailed information about the strategy framework and common architecture, see [Strategy Framework](#2). For specific strategy implementations, see [Trading Strategies](#3).

## Purpose and Scope

The freqtrade-strategies repository serves as:

1. A resource for ready-to-use trading strategies for the Freqtrade bot
2. Educational examples of different trading approaches
3. A starting point for strategy customization and development
4. A collection of hyperoptimization techniques for strategy parameter tuning

All strategies in this repository are designed to work with Freqtrade version 2022.4 or newer and follow a consistent interface for integration with the bot.

Sources: [README.md:1-5]()

## Repository Structure

The repository is organized around trading strategies and their supporting components:

```mermaid
graph TD
    A["freqtrade-strategies Repository"] --> B["Trading Strategies"]
    A --> C["Hyperoptimization Files"]
    A --> D["Documentation"]
    
    B --> B1["Standard Strategies"]
    B --> B2["Futures Strategies"]
    B --> B3["BerlinguyInca Strategies"]
    
    B1 --> S1["Technical Indicator Strategies"]
    B1 --> S2["Moving Average Strategies"]
    B1 --> S3["Volatility-Based Strategies"]
    
    B2 --> F1["Volatility Systems"]
    B2 --> F2["Trend Following Strategies"]
    
    B3 --> BS1["Scalping Strategies"]
    B3 --> BS2["Average-Based Strategies"]
    
    C --> H1["Strategy-Specific Hyperopt"]
    C --> H2["General Hyperopt"]
    
    D --> D1["README and Usage Guides"]
    D --> D2["PR Templates"]
```

**Trading Strategies Directory**: Located in `user_data/strategies`, contains Python files implementing various trading approaches.

**Hyperoptimization Files**: Located in `user_data/hyperopts`, contains scripts for finding optimal strategy parameters.

Sources: [README.md:85-87]()

## Strategy Types

The repository includes a diverse set of strategies designed for different market conditions and trading styles:

| Strategy Type | Description | Key Examples | Trading Style |
|--------------|-------------|--------------|---------------|
| Technical Indicator Strategies | Use various technical indicators for signal generation | GodStra, Heracles, Diamond | Medium to long-term trading |
| Moving Average Strategies | Primarily use moving averages for entry/exit | MultiMa, AverageStrategy | Trend following |
| Time-Based Strategies | Incorporate time patterns into trading logic | HourBasedStrategy, SwingHighToSky | Market cycle trading |
| Trend Following Strategies | Focus on identifying and following market trends | Supertrend, Bandtastic | Medium to long-term trading |
| Scalping Strategies | Designed for small, frequent profits | Scalp, SmoothScalp | High-frequency trading |
| Futures Strategies | Support leveraged trading and short positions | VolatilitySystem, TrendFollowingStrategy | Futures market trading |

The repository also contains numbered strategies (Strategy001-Strategy005) which serve as basic examples and starting points.

Sources: [README.md:33-51]()

## Strategy Architecture

All strategies in the repository implement the IStrategy interface, providing a consistent structure:

```mermaid
classDiagram
    class "IStrategy" {
        <<interface>>
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
        +minimal_roi dict
        +stoploss float
        +timeframe str
    }
    
    "IStrategy" <|-- "TechnicalStrategies"
    "IStrategy" <|-- "TimeBasedStrategies"
    "IStrategy" <|-- "ScalpingStrategies"
    "IStrategy" <|-- "FuturesStrategies"
    
    class "TechnicalStrategies" {
        Technical indicator-based logic
    }
    
    class "TimeBasedStrategies" {
        Hour-based logic
    }
    
    class "ScalpingStrategies" {
        High-frequency trading logic
        Small profit targets
    }
    
    class "FuturesStrategies" {
        Leverage support
        Short position support
    }
    
    "TechnicalStrategies" <|-- "GodStra"
    "TechnicalStrategies" <|-- "Diamond"
    "TimeBasedStrategies" <|-- "SwingHighToSky"
    "ScalpingStrategies" <|-- "Scalp"
    "FuturesStrategies" <|-- "VolatilitySystem"
```

Each strategy typically includes:

- Minimal ROI configuration (minimal return on investment for position exits)
- Stoploss settings (to limit potential losses)
- Buy/entry signals (logic for entering trades)
- Sell/exit signals (logic for exiting trades)
- Technical indicators (used for signal generation)

Sources: [README.md:70-77]()

## Data Flow in Strategy Execution

Each strategy processes market data through a consistent flow:

```mermaid
flowchart TD
    A["Market Data"] --> B["populate_indicators()"]
    B --> C["DataFrame with Indicators"]
    C --> D["populate_entry_trend()"]
    C --> E["populate_exit_trend()"]
    D --> F["Entry Signals"]
    E --> G["Exit Signals"]
    F --> H["Trade Execution"]
    G --> H
    H --> I["Position Management"]
    I --> J["ROI-based Exit"]
    I --> K["Stoploss-based Exit"]
    I --> L["Signal-based Exit"]
```

1. **Market Data Processing**: Raw price and volume data is processed by `populate_indicators()`
2. **Indicator Calculation**: Technical indicators are computed and added to the DataFrame
3. **Signal Generation**: Entry and exit signals are generated based on indicator values
4. **Trade Execution**: The bot executes trades based on the signals
5. **Position Management**: Open positions are managed through ROI, stoploss, and exit signals

Sources: [README.md:70-77]()

## Hyperoptimization

The repository includes hyperoptimization files for fine-tuning strategy parameters. These files define parameter spaces and optimization goals:

```mermaid
graph TB
    A["Strategy Implementation"] --> B{"Hyperoptable Parameters"}
    B --> C["Buy Parameters"]
    B --> D["Sell Parameters"]
    B --> E["Timeframe Parameters"]
    B --> F["Indicator Parameters"]
    
    C --> G["Parameter Space Definition"]
    D --> G
    E --> G
    F --> G
    
    G --> H["Hyperopt Process"]
    
    H --> I["Backtesting"]
    I --> J["Performance Metrics"]
    J --> H
    
    H --> K["Optimized Parameters"]
    K --> L["Optimized Strategy"]
    
    subgraph "Key Hyperopt Files"
        H1["GodStraHo.py"]
    end
    
    H1 --> H
```

GodStraHo is a particularly interesting example that implements a genetic algorithm approach to finding optimal strategy parameters. It defines "DNA" for strategies by selecting from various technical indicators and operations.

Sources: [user_data/hyperopts/GodStraHo.py:1-7](), [user_data/hyperopts/GodStraHo.py:25-28]()

## Getting Started

To use strategies from this repository:

1. Install and set up Freqtrade (see [Freqtrade documentation](https://www.freqtrade.io/))
2. Clone the freqtrade-strategies repository
3. Copy the strategy file you want to use to your `user_data/strategies` folder
4. Run the bot with the specific strategy using the command:
   ```
   freqtrade trade --strategy <STRATEGY CLASS NAME>
   ```

### Testing Strategies

You can test strategies using Freqtrade's backtesting functionality:

```bash
freqtrade backtesting --strategy <STRATEGY CLASS NAME>
```

For best results, download historical data first:

```bash
freqtrade download-data --days 100
```

Sources: [README.md:80-107]()

## Disclaimer

The strategies in this repository are provided for educational purposes only. Users should not risk money they cannot afford to lose. Always:

1. Test strategies with backtesting before use
2. Run the bot in dry-run mode before committing real funds
3. Understand that past performance is not indicative of future results
4. Have coding and Python knowledge to understand how the strategies work

Trading cryptocurrency carries significant risk, and these strategies come with no guarantees of profit.

Sources: [README.md:7-20]()

---

# Page: Strategy Framework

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

# Page: Trading Strategies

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

# Page: GodStra & Diamond Strategies

# GodStra & Diamond Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/BreakEven.py](user_data/strategies/BreakEven.py)
- [user_data/strategies/Diamond.py](user_data/strategies/Diamond.py)
- [user_data/strategies/GodStra.py](user_data/strategies/GodStra.py)
- [user_data/strategies/Heracles.py](user_data/strategies/Heracles.py)

</details>



## Purpose and Scope

This document provides a detailed technical overview of GodStra and Diamond strategies, two highly customizable technical indicator-based trading strategies in the FreqTrade-strategies repository. Both strategies were created by the same author (@Mablue) and share similar design philosophies while differing in their implementation approaches. This page covers their architecture, implementation details, configuration parameters, and usage guidelines.

For information about other indicator-based strategies like Heracles (which is derived from GodStra), see [Strategy Framework](#2). For hyperoptimization of these strategies, see [GodStraHo Hyperoptimization](#4.1).

## Strategy Overview

GodStra and Diamond represent two different approaches to building adaptive technical trading strategies:

- **GodStra**: A comprehensive strategy that leverages a wide array of technical indicators with a flexible parameter structure for complex condition building.
- **Diamond**: A "pure" strategy designed to work with raw OHLCV data by default, offering high customizability through simple crossing conditions.

## GodStra Strategy

### Design Philosophy

GodStra is designed as a highly adaptable strategy that dynamically builds trading conditions based on multiple technical indicators. It employs a unique "DNA" approach where buy and sell conditions are constructed from parameter sets that define indicator relationships.

```mermaid
flowchart TD
    A["Market Data"] --> B["populate_indicators()"]
    B --> C["All TA Features Added\n(via add_all_ta_features)"]
    C --> D["Dynamic Condition Builder"]
    D --> E["Buy Conditions"] & F["Sell Conditions"]
    E --> G["Entry Signals"]
    F --> H["Exit Signals"]
    G --> I["Trade Execution"]
    H --> J["Position Exit"]
    K["Parameter DNA\n(Operator, Indicator, Cross,\nInteger, Real value)"] --> D
    L["Risk Management\n(ROI, Stoploss, Trailing)"] --> J
```

Sources: [user_data/strategies/GodStra.py:31-178]()

### Key Components

#### 1. Technical Indicator Population

GodStra adds a comprehensive set of technical indicators to the dataframe using the `ta` library's `add_all_ta_features` function:

```mermaid
classDiagram
    class "GodStra" {
        +populate_indicators(dataframe, metadata)
        +populate_entry_trend(dataframe, metadata)
        +populate_exit_trend(dataframe, metadata)
        +dna_size(dct)
    }
    
    class "Indicator Categories" {
        +Momentum Indicators
        +Volume Indicators
        +Volatility Indicators
        +Trend Indicators
        +Others
    }
    
    "GodStra" --> "Indicator Categories" : uses
```

Sources: [user_data/strategies/GodStra.py:88-95]()

#### 2. DNA Parameter Structure

GodStra uses a unique parameter structure that acts as a "DNA" for building trading conditions:

| Parameter Type | Purpose | Example Values |
|----------------|---------|---------------|
| `*-oper-*` | Operator for condition | `>`, `<`, `=`, `CA` (crossed above), `CB` (crossed below), `>I`, `<I`, `=I`, `>R`, `<R`, `=R` |
| `*-indicator-*` | Main indicator to check | `trend_ichimoku_base`, `trend_kst_diff` |
| `*-cross-*` | Comparison indicator | `volatility_kcc`, `volume_mfi` |
| `*-int-*` | Integer value for comparison | `42`, `98` |
| `*-real-*` | Decimal value for comparison | `0.06295`, `0.8779` |

Sources: [user_data/strategies/GodStra.py:42-58](), [user_data/strategies/GodStra.py:97-136]()

#### 3. Dynamic Condition Building

The strategy dynamically builds conditions based on parameter combinations:

```mermaid
flowchart TD
    A["Parameter Set"] --> B["Extract Components\n(Operator, Indicators, Values)"]
    B --> C["Build Condition Logic"]
    C --> D{Operator Type}
    D -->|"Direct Comparison\n(>, <, =)"| E["Compare Indicators"]
    D -->|"Crossing\n(CA, CB)"| F["Check Indicator Crossing"]
    D -->|"Integer Comparison\n(>I, <I, =I)"| G["Compare with Integer"]
    D -->|"Real Comparison\n(>R, <R, =R)"| H["Compare with Decimal"]
    E & F & G & H --> I["Combine All Conditions"]
    I --> J["Generate Trading Signal"]
```

Sources: [user_data/strategies/GodStra.py:97-136](), [user_data/strategies/GodStra.py:140-178]()

### Configuration Requirements

- Timeframe: 12h
- AgeFilter with min_days_listed: 30 days
- Requires ta library (`pip install ta`)
- Best with small `max_open_trades` value

Sources: [user_data/strategies/GodStra.py:77-78]()

## Diamond Strategy

### Design Philosophy

Diamond is designed as a "pure" strategy that primarily uses raw price and volume data without additional indicators by default. It offers a simpler parameter structure but still maintains high customizability.

```mermaid
flowchart TD
    A["Market Data (OHLCV)"] --> B["Optional Indicator Population"]
    B --> C["Signal Generation"]
    C --> D["Buy Signal"] & E["Sell Signal"]
    F["Configurable Parameters\n(Keys, Push Values)"] --> C
    D --> G["Trade Entry"]
    E --> H["Trade Exit"]
    I["Risk Management\n(ROI, Stoploss, Trailing)"] --> H
```

Sources: [user_data/strategies/Diamond.py:53-155]()

### Key Components

#### 1. Customizable OHLCV Keys

Diamond uses a flexible parameter structure where users can select which OHLCV components to use for signal generation:

```mermaid
classDiagram
    class "Diamond" {
        +populate_indicators(dataframe, metadata)
        +populate_entry_trend(dataframe, metadata)
        +populate_exit_trend(dataframe, metadata)
    }
    
    class "CategoricalParameters" {
        +buy_fast_key
        +buy_slow_key
        +sell_fast_key
        +sell_slow_key
    }
    
    class "NumericParameters" {
        +buy_vertical_push
        +buy_horizontal_push
        +sell_vertical_push
        +sell_horizontal_push
    }
    
    "Diamond" --> "CategoricalParameters" : uses
    "Diamond" --> "NumericParameters" : uses
```

Sources: [user_data/strategies/Diamond.py:96-115]()

#### 2. Signal Generation via Crossing Conditions

Diamond generates signals based on comparing shifted and scaled values:

| Parameter | Purpose | Default Range |
|-----------|---------|--------------|
| `*_fast_key` | Primary data series | `open`, `high`, `low`, `close`, `volume` |
| `*_slow_key` | Secondary data series | `open`, `high`, `low`, `close`, `volume` |
| `*_horizontal_push` | Shift amount (periods) | 0-10 |
| `*_vertical_push` | Scaling factor | 0.5-1.5 |

Sources: [user_data/strategies/Diamond.py:96-115](), [user_data/strategies/Diamond.py:125-155]()

#### 3. Extensibility

Diamond can be extended with custom indicators:

```mermaid
flowchart LR
    A["Default OHLCV Data"] --> B["Base Diamond Strategy"]
    C["Custom Indicators\n(e.g., Moving Averages)"] --> B
    B --> D["Extended Diamond\nwith Custom Indicators"]
```

Sources: [user_data/strategies/Diamond.py:117-123]()

### Configuration

- Timeframe: 5m
- Uses trailing stop with positive offset
- Designed for hyperoptimization to find optimal parameters

Sources: [user_data/strategies/Diamond.py:76-93]()

## Comparative Analysis

### Similarities and Differences

| Feature | GodStra | Diamond |
|---------|---------|---------|
| **Indicator Use** | Comprehensive TA indicator set | Minimal (OHLCV by default) |
| **Parameterization** | Complex DNA structure with multiple condition types | Simpler structure with crossing conditions |
| **Signal Logic** | Multiple comparison operators and conditions | Based on qtpylib.crossed_above/below |
| **Timeframe** | 12h | 5m |
| **Extensibility** | Via parameter selection | Via adding custom indicators |
| **Risk Management** | ROI + Stoploss + Trailing | ROI + Stoploss + Trailing |

Sources: [user_data/strategies/GodStra.py:31-178](), [user_data/strategies/Diamond.py:53-155]()

### Strategy Family Relationship

```mermaid
flowchart TD
    A["IStrategy Interface"] --> B["GodStra"]
    A --> C["Diamond"]
    B --> D["Heracles\n('Strongest Son of GodStra')"]
    
    subgraph "Strategy Characteristics"
        B --- E["Comprehensive TA\nIndicator-based"]
        C --- F["Minimal Indicator\nCrossing-based"]
        D --- G["Simplified GodStra\nwith 'one genome'"]
    end
```

Sources: [user_data/strategies/GodStra.py:31-32](), [user_data/strategies/Diamond.py:53-54](), [user_data/strategies/Heracles.py:1-2]()

## Usage Guidelines

### When to Use GodStra

- For longer-term trading (12h timeframe)
- When you want to utilize a comprehensive set of technical indicators
- When trading established assets (30+ days listed)
- When you prefer a strategy that can construct complex trading rules

Sources: [user_data/strategies/GodStra.py:42-78]()

### When to Use Diamond

- For shorter-term trading (5m timeframe)
- When you prefer a simpler strategy based on price/volume relationships
- When you want a strategy that's easier to understand and modify
- When you want to build a custom strategy on top of a minimal base

Sources: [user_data/strategies/Diamond.py:14-19](), [user_data/strategies/Diamond.py:76-93]()

## Parameter Optimization

Both strategies are designed to be optimized through FreqTrade's hyperopt functionality:

```mermaid
flowchart TD
    A["Strategy Base Parameters"] --> B["Hyperoptimization Process"]
    B --> C["Optimal Parameter Set"]
    C --> D["Optimized Strategy Performance"]
    
    subgraph "Optimization Metrics"
        E["Profit Metrics\n(OnlyProfitHyperOptLoss)"]
        F["Risk-Adjusted Metrics\n(SharpeHyperOptLoss, SortinoHyperOptLoss)"]
        G["Trade Duration Metrics\n(ShortTradeDurHyperOptLoss)"]
    end
    
    E & F & G --> B
```

Sources: [user_data/strategies/Diamond.py:25-40](), [user_data/strategies/GodStra.py:33-40]()

### Example Hyperopt Commands

- For GodStra: See [GodStraHo Hyperoptimization](#4.1)
- For Diamond:
  ```
  freqtrade hyperopt --hyperopt-loss SharpeHyperOptLoss --spaces buy sell roi trailing stoploss --strategy Diamond -j 2 -e 10
  ```

Sources: [user_data/strategies/Diamond.py:25-40]()

## Best Practices

1. **Indicator Selection**: For GodStra, select indicators that complement each other for more robust signals
2. **Parameter Ranges**: For Diamond, experiment with different vertical and horizontal push values
3. **Timeframe Alignment**: Respect the designed timeframe for each strategy (12h for GodStra, 5m for Diamond)
4. **Pair Selection**: Use AgeFilter with GodStra as recommended
5. **Hyperoptimization**: Run multiple hyperopt sessions with different loss functions to find robust parameters

Sources: [user_data/strategies/GodStra.py:4-9](), [user_data/strategies/Diamond.py:25-40]()

## Conclusion

GodStra and Diamond represent two different approaches to strategy design in the FreqTrade ecosystem. GodStra offers a comprehensive, indicator-rich approach with complex condition building, while Diamond provides a simpler, more customizable foundation that can be extended as needed. Both strategies are designed to be optimized through hyperparameter tuning, and both employ a variety of risk management techniques.

Sources: [user_data/strategies/GodStra.py:31-178](), [user_data/strategies/Diamond.py:53-155]()

---

# Page: Moving Average Strategies

# Moving Average Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [user_data/strategies/MultiMa.py](user_data/strategies/MultiMa.py)
- [user_data/strategies/berlinguyinca/AverageStrategy.py](user_data/strategies/berlinguyinca/AverageStrategy.py)

</details>



## Purpose and Scope

This page documents the moving average-based trading strategies in the FreqTrade-Strategies repository. Moving average strategies use various types of moving averages to identify trends and generate trading signals. This document specifically covers the `MultiMa` and `AverageStrategy` implementations, which both rely primarily on moving averages but use different approaches to signal generation. For information about other technical indicator strategies, see [GodStra & Diamond Strategies](#3.1) or [Trend Following Strategies](#3.4).

## Introduction to Moving Average Strategies

Moving average-based strategies are among the most popular and widely used technical approaches in trading. They reduce market noise and help identify trends by averaging price data over specific periods. Within the FreqTrade ecosystem, moving average strategies implement the standard `IStrategy` interface while focusing on MA indicators for signal generation.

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
    
    IStrategy <|-- MultiMa
    IStrategy <|-- AverageStrategy
    
    class MultiMa {
        +buy_ma_count IntParameter
        +buy_ma_gap IntParameter
        +sell_ma_count IntParameter
        +sell_ma_gap IntParameter
        +populate_indicators()
        +populate_entry_trend()
        +populate_exit_trend()
    }
    
    class AverageStrategy {
        +buy_range_short IntParameter
        +buy_range_long IntParameter
        +populate_indicators()
        +populate_entry_trend()
        +populate_exit_trend()
    }
```

Sources: [user_data/strategies/MultiMa.py:5-21](). [user_data/strategies/berlinguyinca/AverageStrategy.py:1-13]()

## Strategy Overview

### Common Characteristics

Both strategies in this category:
- Operate on a 4-hour timeframe by default
- Implement optimizable parameters via IntParameter
- Use moving average crossover or relationship patterns for signal generation
- Follow the standard FreqTrade strategy flow: indicators → entry signals → exit signals

### Key Differences

| Feature | MultiMa | AverageStrategy |
|---------|---------|-----------------|
| MA Type | Triple Exponential Moving Average (TEMA) | Exponential Moving Average (EMA) |
| Signal Logic | Multiple MAs in sequential relationships | Simple MA crossovers |
| Complexity | Higher (multiple indicator comparisons) | Lower (single crossover check) |
| Optimization Space | 4 parameters with wide ranges | 2 parameters with narrower ranges |
| Default Stoploss | -0.345 | -0.2 |

Sources: [user_data/strategies/MultiMa.py:20-54](). [user_data/strategies/berlinguyinca/AverageStrategy.py:20-37]()

## MultiMa Strategy

### Overview

MultiMa is a more complex moving average strategy that uses multiple Triple Exponential Moving Averages (TEMA) with varying timeperiods. It was developed by @Mablue (Masoud Azizi) and employs a sophisticated approach to comparing multiple moving averages.

### Signal Generation Logic

The key innovation in MultiMa is how it dynamically generates and compares multiple TEMA indicators:

```mermaid
flowchart TD
    subgraph "Signal Generation Process"
        A["Calculate multiple TIMAs with <br>different timeperiods"] --> B["Buy Signal: Multiple TIMAs in <br>descending order (shorter below longer)"]
        A --> C["Sell Signal: Multiple TIMAs in <br>ascending order (shorter above longer)"]
    end
    
    subgraph "Parameters that control signal generation"
        D["buy_ma_count: How many MAs to compare"]
        E["buy_ma_gap: Gap between MA timeperiods"]
        F["sell_ma_count: How many MAs to compare"]
        G["sell_ma_gap: Gap between MA timeperiods"]
    end
    
    D --> B
    E --> B
    F --> C
    G --> C
```

Sources: [user_data/strategies/MultiMa.py:60-99]()

### Implementation Details

1. **Indicator Calculation**:
   - Dynamically calculates TEMA indicators for a range of timeperiods
   - These timeperiods are generated by multiplying count and gap values
   - Creates a matrix of indicators to be used for signal generation

2. **Buy Signal Logic**:
   - For a range of `buy_ma_count` consecutive values
   - Compares TEMA(n*gap) < TEMA((n-1)*gap)
   - Buy signal is generated when ALL conditions are met (using logical AND)

3. **Sell Signal Logic**:
   - For a range of `sell_ma_count` consecutive values
   - Compares TEMA(n*gap) > TEMA((n-1)*gap)
   - Sell signal is generated when ANY condition is met (using logical OR)

4. **Key Parameters**:
   - `buy_ma_count`: Default 4, range 1-20
   - `buy_ma_gap`: Default 15, range 1-100
   - `sell_ma_count`: Default 12, range 1-20
   - `sell_ma_gap`: Default 68, range 1-100

### Code Structure

The strategy implementation follows the standard FreqTrade pattern but with an emphasis on dynamic indicator creation:

```mermaid
sequenceDiagram
    participant D as Dataframe
    participant PI as populate_indicators
    participant PET as populate_entry_trend
    participant PXT as populate_exit_trend
    
    D->>PI: Raw price data
    PI->>PI: Generate TEMA indicators<br>for all possible count*gap values
    PI->>D: Dataframe with TIMAs
    D->>PET: Check buy conditions
    PET->>PET: Apply all conditions with AND
    PET->>D: Set enter_long=1 where conditions met
    D->>PXT: Check sell conditions
    PXT->>PXT: Apply all conditions with OR
    PXT->>D: Set exit_long=1 where conditions met
```

Sources: [user_data/strategies/MultiMa.py:62-99]()

## AverageStrategy

### Overview

AverageStrategy is a simpler moving average-based approach developed by Gert Wohlgemuth. It relies on the classic EMA crossover signal pattern, which is one of the most common technical indicators in trading.

### Signal Generation Logic

The strategy uses a straightforward crossover approach:

```mermaid
flowchart TD
    A["Calculate two EMAs:<br>Short period (default 8)<br>Long period (default 21)"] --> B["Buy when: Short EMA crosses ABOVE Long EMA"]
    A --> C["Sell when: Short EMA crosses BELOW Long EMA"]
    
    subgraph "Parameters"
        D["buy_range_short: Shorter EMA period (5-20)"]
        E["buy_range_long: Longer EMA period (20-120)"]
    end
    
    D --> B
    E --> B
    D --> C
    E --> C
```

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:46-79]()

### Implementation Details

1. **Indicator Calculation**:
   - Calculates two EMAs with different timeperiods:
     - Short-term EMA (default: 8 periods)
     - Long-term EMA (default: 21 periods)

2. **Buy Signal Logic**:
   - Buy when the shorter EMA crosses above the longer EMA
   - Uses qtpylib.crossed_above() to detect crossovers

3. **Sell Signal Logic**:
   - Sell when the shorter EMA crosses below the longer EMA
   - Also uses qtpylib.crossed_above() but with parameters reversed

4. **Key Parameters**:
   - `buy_range_short`: Default 8, range 5-20
   - `buy_range_long`: Default 21, range 20-120

### Code Structure

The strategy follows a standard implementation pattern but with a streamlined approach:

```mermaid
sequenceDiagram
    participant D as Dataframe
    participant PI as populate_indicators
    participant PET as populate_entry_trend
    participant PXT as populate_exit_trend
    
    D->>PI: Raw price data
    PI->>PI: Generate all EMAs in parameter ranges
    PI->>D: Dataframe with EMAs
    D->>PET: Check for EMA crossover (short above long)
    PET->>D: Set enter_long=1 where crossover detected
    D->>PXT: Check for EMA crossover (long above short)
    PXT->>D: Set exit_long=1 where crossover detected
```

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:38-79]()

## Performance Considerations

### MultiMa

- More complex with multiple parameters to optimize
- Can generate more precise signals by comparing multiple moving averages
- Potentially slower due to calculating many indicators
- Author comments suggest reasonable performance:
  *"18 trades. 12/4/2 Wins/Draws/Losses. Avg profit 9.72%. Total profit 733.01234143 USDT (73.30%)"*

### AverageStrategy

- Simpler with fewer parameters to optimize
- Uses classic EMA crossover which is widely recognized
- Author comments indicate it's mainly a "proof of concept" that "doesn't really perform that well"
- Faster execution due to fewer calculations

## When to Use Each Strategy

| Strategy | Best Suited For | Less Suitable For |
|----------|-----------------|-------------------|
| **MultiMa** | Trending markets with clear directional movements | Volatile, sideways markets with many false signals |
| **AverageStrategy** | Learning and understanding MA crossovers, backtesting baseline | Production trading, choppy market conditions |

## Customization and Optimization

Both strategies feature parameters that can be optimized using FreqTrade's hyperoptimization functionality. For more information on hyperoptimization, see [Hyperoptimization](#4).

### MultiMa Optimization Tips

- Increase `buy_ma_count` for more conservative entry signals
- Decrease `sell_ma_count` for more aggressive exit signals
- Adjust `buy_ma_gap` and `sell_ma_gap` to change the "spacing" between the moving averages
- For highly trending markets, larger gaps may work better
- For more volatile markets, smaller gaps and fewer MAs might reduce false signals

### AverageStrategy Optimization Tips

- The classic starting point for EMA crossovers is (8, 21)
- For faster signals, reduce both parameters but maintain their ratio
- For slower, less frequent signals, increase both parameters
- Consider whether the default stoploss of -0.2 is appropriate for your market conditions

## Conclusion

Moving average strategies in FreqTrade range from simple crossover systems to complex multi-indicator approaches. Both the MultiMa and AverageStrategy implementations demonstrate different ways to leverage moving averages for trading signal generation while maintaining the standard FreqTrade strategy interface structure.

Sources: [user_data/strategies/MultiMa.py](). [user_data/strategies/berlinguyinca/AverageStrategy.py]()

---

# Page: Time-Based Strategies

# Time-Based Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/HourBasedStrategy.py](user_data/strategies/HourBasedStrategy.py)

</details>



## Purpose and Scope

This page documents time-based trading strategies in the Freqtrade strategies repository. Time-based strategies leverage temporal patterns in market behavior, such as hourly, daily, or seasonal cycles, to generate entry and exit signals. Unlike technical indicator-based strategies that rely primarily on price and volume patterns (see [Technical Indicator Strategies](#3.1) and [Moving Average Strategies](#3.2)), time-based strategies use chronological patterns as their primary decision-making factor.

## Core Concepts of Time-Based Strategies

Time-based strategies operate on the premise that markets exhibit cyclical patterns tied to specific time periods. These patterns may emerge due to:

- Trading session overlaps across global markets
- Standard market hours (opening/closing effects)
- Regular institutional trading patterns
- Circadian cycles of trader activity
- Weekend effects and overnight trading behavior

Rather than analyzing complex technical indicators, these strategies apply a straightforward approach: they identify time periods that historically show favorable conditions for entries or exits and execute trades accordingly.

```mermaid
flowchart TD
    A["Market Data With Timestamp"] --> B["Extract Time Components"]
    B --> C{"Is Current Time\nin Buy Window?"}
    B --> D{"Is Current Time\nin Sell Window?"}
    C -->|Yes| E["Generate Buy Signal"]
    C -->|No| F["No Buy Signal"]
    D -->|Yes| G["Generate Sell Signal"]
    D -->|No| H["No Sell Signal"]
```

**Time Component Analysis Process**

Sources: [user_data/strategies/HourBasedStrategy.py:85-87]()

## Implementations in the Repository

### HourBasedStrategy

The HourBasedStrategy is the primary time-based implementation in the repository. It operates on a simple premise: certain hours of the day consistently provide better entry or exit opportunities.

#### Core Parameters

| Parameter | Description | Default Range |
|-----------|-------------|---------------|
| `buy_hour_min` | Start of buy window | 0-24 (default: 1) |
| `buy_hour_max` | End of buy window | 0-24 (default: 0) |
| `sell_hour_min` | Start of sell window | 0-24 (default: 1) |
| `sell_hour_max` | End of sell window | 0-24 (default: 0) |
| `timeframe` | Trading timeframe | 1h (fixed) |
| `stoploss` | Stop loss level | -0.10 |

Sources: [user_data/strategies/HourBasedStrategy.py:53-77](), [user_data/strategies/HourBasedStrategy.py:79-83]()

#### Implementation Details

The strategy implementation follows a straightforward pattern:

1. In `populate_indicators()`, it extracts the hour component from the candle timestamp
2. In `populate_entry_trend()`, it generates buy signals when the current hour falls within the configured buy window
3. In `populate_exit_trend()`, it generates sell signals when the current hour falls within the configured sell window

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
    
    class HourBasedStrategy {
        +INTERFACE_VERSION int
        +minimal_roi dict
        +stoploss float
        +timeframe str
        +buy_hour_min IntParameter
        +buy_hour_max IntParameter
        +sell_hour_min IntParameter
        +sell_hour_max IntParameter
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
    }
    
    IStrategy <|-- HourBasedStrategy
```

**HourBasedStrategy Class Structure**

Sources: [user_data/strategies/HourBasedStrategy.py:20-104]()

#### Signal Generation Logic

The signal generation logic is remarkably simple compared to other strategies:

```mermaid
flowchart TD
    A["Input: OHLCV Dataframe"] --> B["Extract Hour from Timestamp"]
    B --> C{"Hour between\nbuy_hour_min and\nbuy_hour_max?"}
    C -->|Yes| D["Set enter_long = 1"]
    C -->|No| E["No Buy Signal"]
    B --> F{"Hour between\nsell_hour_min and\nsell_hour_max?"}
    F -->|Yes| G["Set exit_long = 1"]
    F -->|No| H["No Sell Signal"]
```

**Signal Generation Process**

Sources: [user_data/strategies/HourBasedStrategy.py:85-104]()

#### Example Configuration Results

The strategy file includes several example configurations with performance metrics from hyperoptimization:

| Trading Pair | Performance | Buy Window | Sell Window |
|--------------|-------------|------------|-------------|
| SHIB/USDT | 486.75% profit, 51 trades | 7-18h | 21-9h |
| SHIB/USDT (alt) | 512.61% profit, 113 trades | 6-21h | 4-6h |
| SAND/USDT | 427.47% profit, 158 trades | 4-23h | 3-23h |
| KDA/USDT | 4112.00% profit, 65 trades | 9-22h | 7-1h |
| Multiple pairs | 1159.65% profit, 63 trades | 4-24h | 22-21h |

Sources: [user_data/strategies/HourBasedStrategy.py:21-62]()

### SwingHighToSky Strategy

While detailed implementation is not provided in the available files, from its naming and context in the repository structure, SwingHighToSky likely combines time-based elements with swing trading concepts. This hybrid approach may use time windows to enhance swing trading setups, identifying optimal times for entering swing trades.

## Optimizing Time-Based Strategies

Time-based strategies require careful optimization of their time windows to be effective. The HourBasedStrategy file emphasizes the importance of hyperoptimization before deployment:

```
Requires hyperopt before running.
freqtrade hyperopt --hyperopt-loss SharpeHyperOptLoss --strategy HourBasedStrategy -e 200
```

Sources: [user_data/strategies/HourBasedStrategy.py:6-7]()

### Hyperoptimization Process

```mermaid
flowchart LR
    A["Define Hour\nSearch Space"] --> B["Run Hyperopt\nwith Sharpe Loss"]
    B --> C["Evaluate Performance\non Different Pairs"]
    C --> D["Select Optimal\nTime Windows"]
    D --> E["Implement Final\nParameter Set"]
```

**Time-Based Strategy Optimization Flow**

Sources: [user_data/strategies/HourBasedStrategy.py:6-7](), [user_data/strategies/HourBasedStrategy.py:21-62]()

## Advantages and Limitations

### Advantages

1. **Simplicity**: Time-based strategies are straightforward to understand and implement
2. **Reduced Noise**: By focusing only on time, they ignore market noise from price fluctuations
3. **Computational Efficiency**: Minimal calculations required compared to complex indicator-based strategies
4. **Complementary**: Can be combined with other strategy types to filter signals

### Limitations

1. **Market Evolution**: Time patterns can shift as market participants adapt
2. **Market-Specific**: Effective time windows often differ between trading pairs
3. **Limited Protection**: May lack protection against extreme market events without additional filters
4. **Timeframe Sensitivity**: Strictly designed for the specified timeframe (1h for HourBasedStrategy)

## Implementation Considerations

When implementing or modifying time-based strategies, consider these key factors:

1. **Strict Timeframe Adherence**: Time-based strategies are highly sensitive to the specified timeframe. HourBasedStrategy explicitly states it should only be used with 1h timeframe.

2. **Timezone Awareness**: Market hours and effects may vary depending on the exchange's timezone and the assets being traded.

3. **Parameter Tuning**: Hyperopt optimization is essential for finding effective time windows for specific markets.

4. **Complementary Indicators**: Consider combining time-based filters with technical indicators for more robust trading systems.

Sources: [user_data/strategies/HourBasedStrategy.py:1-3]()

## Conclusion

Time-based strategies offer a unique approach to trading by focusing exclusively on chronological patterns in market behavior. While conceptually simple, they can be remarkably effective when properly optimized for specific trading pairs. The HourBasedStrategy implementation in the Freqtrade strategies repository provides a solid foundation for traders looking to explore this approach, with impressive backtest results across various cryptocurrency pairs.

For more complex trading approaches, consider combining time-based filtering with technical indicators from other strategy types in the repository.

---

# Page: Trend Following Strategies

# Trend Following Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/Bandtastic.py](user_data/strategies/Bandtastic.py)
- [user_data/strategies/Supertrend.py](user_data/strategies/Supertrend.py)

</details>



This document covers the trend following strategies implemented in the FreqTrade strategies repository. Trend following is a trading approach that seeks to capture gains by riding the momentum of existing market trends. These strategies typically use technical indicators designed to identify the direction of market movements and generate trading signals accordingly.

## Introduction to Trend Following

Trend following strategies are based on the premise that markets tend to move in extended directional trends over time. The strategies in this section implement different technical approaches to identify and follow these trends.

```mermaid
flowchart TD
    A["Market Data"] --> B["Trend Identification Indicators"]
    B --> C["Signal Generation"]
    C --> D["Trade Execution"]
    
    B --> B1["SuperTrend Indicators"]
    B --> B2["Bollinger Bands"]
    
    C --> C1["Entry Signals<br>(Trend Start/Continuation)"]
    C --> C2["Exit Signals<br>(Trend Reversal/End)"]
```

Sources: [user_data/strategies/Supertrend.py](), [user_data/strategies/Bandtastic.py]()

## SuperTrend Strategy

The SuperTrend strategy implements a comprehensive approach using multiple SuperTrend indicators to generate both buy and sell signals. This strategy is designed to identify and follow strong trends while filtering out false signals.

### Key Components

- Uses 3 SuperTrend indicators for buy signals with configurable parameters
- Uses 3 SuperTrend indicators for sell signals with configurable parameters
- Buys when all 3 buy indicators show "up" trend
- Sells when all 3 sell indicators show "down" trend
- Includes optimized ROI, stoploss, and trailing stop parameters

### SuperTrend Indicator Implementation

The SuperTrend indicator combines the ATR (Average True Range) with price data to create adaptive bands that follow price movements.

```mermaid
flowchart TD
    A["Price Data<br>(high, low, close)"] --> B["Calculate TR<br>(True Range)"]
    B --> C["Calculate ATR<br>(Average True Range)"]
    C --> D["Compute Basic Bands<br>Upper Band = (H+L)/2 + multiplier * ATR<br>Lower Band = (H+L)/2 - multiplier * ATR"]
    D --> E["Calculate Final Bands<br>(Previous Value Logic)"]
    E --> F["Determine Trend Direction<br>(STX: 'up' or 'down')"]
    
    subgraph "SuperTrend Calculation"
    B
    C
    D
    E
    F
    end
```

Sources: [user_data/strategies/Supertrend.py:133-177]()

### Signal Generation Logic

The strategy uses multiple SuperTrend indicators with different parameter settings to create a robust signal generation system:

```mermaid
classDiagram
    class "Supertrend Strategy" {
        +buy_m1, buy_m2, buy_m3: multipliers
        +buy_p1, buy_p2, buy_p3: periods
        +sell_m1, sell_m2, sell_m3: multipliers
        +sell_p1, sell_p2, sell_p3: periods
        +populate_indicators()
        +populate_entry_trend()
        +populate_exit_trend()
        +supertrend()
    }
    
    class "Buy Signal" {
        supertrend_1_buy = 'up'
        supertrend_2_buy = 'up'
        supertrend_3_buy = 'up'
        volume > 0
    }
    
    class "Sell Signal" {
        supertrend_1_sell = 'down'
        supertrend_2_sell = 'down'
        supertrend_3_sell = 'down'
        volume > 0
    }
    
    "Supertrend Strategy" --> "Buy Signal" : generates
    "Supertrend Strategy" --> "Sell Signal" : generates
```

Sources: [user_data/strategies/Supertrend.py:109-131]()

### Implementation Details

The SuperTrend strategy is implemented with hyperoptimizable parameters:

- Buy parameters:
  - Multipliers (buy_m1, buy_m2, buy_m3): Integer values from 1-7
  - Periods (buy_p1, buy_p2, buy_p3): Integer values from 7-21
  
- Sell parameters:
  - Multipliers (sell_m1, sell_m2, sell_m3): Integer values from 1-7
  - Periods (sell_p1, sell_p2, sell_p3): Integer values from 7-21

- Risk management settings:
  - ROI table with time-based profit taking
  - Stoploss: -0.265
  - Trailing stop: Enabled with positive offset

Sources: [user_data/strategies/Supertrend.py:27-80]()

## Bandtastic Strategy

The Bandtastic strategy is a trend following implementation that uses multiple Bollinger Bands with different standard deviations to identify entry and exit points. It provides a flexible framework with additional indicators serving as guards for signal generation.

### Key Components

- Uses Bollinger Bands with 4 different standard deviations (1, 2, 3, and 4)
- Configurable buy triggers based on price crossing below lower Bollinger Bands
- Configurable sell triggers based on price crossing above upper Bollinger Bands
- Optional RSI, MFI, and EMA guards for additional signal confirmation
- Fully hyperoptimizable parameters

### Indicator Architecture

The Bandtastic strategy uses multiple technical indicators that work together to identify trends and generate signals:

```mermaid
flowchart TD
    A["Price & Volume Data"] --> B["Calculate Base Indicators"]
    
    B --> C["Bollinger Bands"]
    B --> D["Momentum Indicators"]
    B --> E["Moving Averages"]
    
    C --> C1["BB Std Dev 1"]
    C --> C2["BB Std Dev 2"]
    C --> C3["BB Std Dev 3"]
    C --> C4["BB Std Dev 4"]
    
    D --> D1["RSI"]
    D --> D2["MFI"]
    
    E --> E1["EMA (various periods)"]
    
    C1 --> F["Signal Generation"]
    C2 --> F
    C3 --> F
    C4 --> F
    D1 --> F
    D2 --> F
    E1 --> F
```

Sources: [user_data/strategies/Bandtastic.py:67-101]()

### Decision Flow Logic

The strategy uses a combination of guards (filters) and triggers to generate entry and exit signals:

```mermaid
flowchart TD
    A["Market Data"] --> B["Calculate Indicators"]
    
    B --> C["Entry Conditions"]
    B --> D["Exit Conditions"]
    
    C --> C1{"Guard Conditions"}
    C1 -->|"Optional Guards"| C2["RSI < buy_rsi"]
    C1 -->|"Optional Guards"| C3["MFI < buy_mfi"]
    C1 -->|"Optional Guards"| C4["Fast EMA > Slow EMA"]
    
    C1 --> C5{"Trigger Conditions"}
    C5 --> C6["Price < BB Lower (1-4 std)"]
    
    D --> D1{"Guard Conditions"}
    D1 -->|"Optional Guards"| D2["RSI > sell_rsi"]
    D1 -->|"Optional Guards"| D3["MFI > sell_mfi"]
    D1 -->|"Optional Guards"| D4["Fast EMA < Slow EMA"]
    
    D1 --> D5{"Trigger Conditions"}
    D5 --> D6["Price > BB Upper (1-4 std)"]
    
    C2 & C3 & C4 & C6 --> C7["Buy Signal"]
    D2 & D3 & D4 & D6 --> D7["Sell Signal"]
```

Sources: [user_data/strategies/Bandtastic.py:103-163]()

### Implementation Details

The Bandtastic strategy features extensive hyperparameter options:

- Buy parameters:
  - RSI threshold: 15-70
  - MFI threshold: 15-70
  - EMA periods: 1-250
  - Buy trigger options: bb_lower1, bb_lower2, bb_lower3, bb_lower4
  - Enabled/disabled flags for RSI, MFI, and EMA

- Sell parameters:
  - RSI threshold: 30-100
  - MFI threshold: 30-100
  - EMA periods: 1-365
  - Sell trigger options: sell-bb_upper1, sell-bb_upper2, sell-bb_upper3, sell-bb_upper4
  - Enabled/disabled flags for RSI, MFI, and EMA

- Risk management settings:
  - Optimized ROI table
  - Stoploss: -0.345
  - Trailing stop with positive offset

Sources: [user_data/strategies/Bandtastic.py:26-66]()

## Comparison of Trend Following Strategies

| Feature | SuperTrend Strategy | Bandtastic Strategy |
|---------|---------------------|---------------------|
| Core Indicator | SuperTrend (custom implementation) | Bollinger Bands (multiple std devs) |
| Signal Confirmation | Multiple SuperTrend indicators | RSI, MFI, EMA combinations |
| Entry Logic | All 3 SuperTrends show "up" | Price below Bollinger lower band + guards |
| Exit Logic | All 3 SuperTrends show "down" | Price above Bollinger upper band + guards |
| Timeframe | 1h | 15m |
| Customizability | Multipliers and periods | Multiple indicators, triggers, and guards |
| ROI | Time-based with 4 stages | Time-based with 4 stages |
| Stoploss | -0.265 | -0.345 |

Sources: [user_data/strategies/Supertrend.py](), [user_data/strategies/Bandtastic.py]()

## Best Practices for Trend Following Strategies

1. **Parameter Optimization**: Both strategies include extensive hyperoptimizable parameters. These should be tuned to specific market conditions and trading pairs.

2. **Timeframe Selection**: The SuperTrend strategy uses a 1-hour timeframe, while Bandtastic uses 15 minutes. Longer timeframes typically result in fewer but potentially more reliable signals.

3. **Risk Management**: Both strategies include carefully configured stoploss, trailing stop, and ROI settings. These are crucial for managing risk in trend following strategies.

4. **False Signal Filtering**: Both strategies implement multiple confirmation requirements to filter out false signals:
   - SuperTrend requires all three indicators to agree
   - Bandtastic allows configurable guard conditions

5. **Trend Strength Assessment**: Consider additional indicators to assess the strength of a trend before entering a position.

6. **Parameter Adaptation**: Market conditions change over time, so regular reoptimization of strategy parameters is recommended.

Sources: [user_data/strategies/Supertrend.py](), [user_data/strategies/Bandtastic.py]()

---

# Page: Scalping Strategies

# Scalping Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/berlinguyinca/CofiBitStrategy.py](user_data/strategies/berlinguyinca/CofiBitStrategy.py)
- [user_data/strategies/berlinguyinca/MultiRSI.py](user_data/strategies/berlinguyinca/MultiRSI.py)
- [user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py](user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py)
- [user_data/strategies/berlinguyinca/Scalp.py](user_data/strategies/berlinguyinca/Scalp.py)
- [user_data/strategies/berlinguyinca/SmoothScalp.py](user_data/strategies/berlinguyinca/SmoothScalp.py)

</details>



## Purpose and Scope

This document covers scalping strategies within the FreqTrade trading bot framework. Scalping strategies are designed for high-frequency trading with the goal of making numerous trades capturing small price movements, typically using very short timeframes. These strategies aim to generate many potential buy signals and make small profits on each trade, requiring careful risk management.

For information about trend following strategies which operate on longer timeframes, see [Trend Following Strategies](#3.4). For strategies specifically designed for futures trading with leverage, see [Futures Trading Strategies](#3.6).

## Scalping Fundamentals

Scalping strategies in FreqTrade share several core characteristics:

- **Very short timeframes**: Typically using 1-minute candles
- **Small profit targets**: Usually aiming for 1-2% profit per trade
- **High trade volume**: Designed to open many positions simultaneously
- **Quick entry and exit**: Based on short-term technical indicators
- **Risk management**: Implementing controlled stoploss values

```mermaid
flowchart TD
    subgraph "Scalping Strategy Core Components"
        A["Short Timeframes (1m)"] --> B["Technical Indicators"]
        B --> C["Entry Signal Generation"]
        B --> D["Exit Signal Generation"]
        C --> E["Trade Execution"]
        D --> E
        E --> F["Small Profit Target (1-2%)"]
        E --> G["Position Management"]
    end

    subgraph "Key Technical Indicators"
        H["Stochastic Fast (STOCHF)"]
        I["EMA (Price Bands)"]
        J["ADX (Trend Strength)"]
        K["CCI (Commodity Channel Index)"]
        L["MFI (Money Flow Index)"]
    end

    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
```

Sources: [user_data/strategies/berlinguyinca/Scalp.py:10-23](), [user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py:14-34]()

## Scalping Strategy Implementations

The repository contains several scalping strategy implementations with varying levels of complexity:

| Strategy | Timeframe | ROI | Stoploss | Key Indicators | Complexity |
|----------|-----------|-----|----------|---------------|------------|
| Scalp | 1m | 1% | -4% | STOCHF, EMA, ADX | Basic |
| SmoothScalp | 1m | 1% | -50% | STOCHF, EMA, ADX, CCI, RSI, MFI | Intermediate |
| ReinforcedSmoothScalp | 1m | 2% | -10% | STOCHF, EMA, ADX, CCI, MFI + resampled SMA | Advanced |

Sources: [user_data/strategies/berlinguyinca/Scalp.py:19-32](), [user_data/strategies/berlinguyinca/SmoothScalp.py:25-38](), [user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py:21-34]()

### Strategy Inheritance Structure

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
    
    IStrategy <|-- Scalp
    IStrategy <|-- SmoothScalp
    IStrategy <|-- ReinforcedSmoothScalp
    
    class Scalp {
        +timeframe="1m"
        +minimal_roi={"0": 0.01}
        +stoploss=-0.04
        -populate_indicators()
        -populate_entry_trend()
        -populate_exit_trend()
    }
    
    class SmoothScalp {
        +timeframe="1m"
        +minimal_roi={"0": 0.01}
        +stoploss=-0.5
        -populate_indicators()
        -populate_entry_trend()
        -populate_exit_trend()
    }
    
    class ReinforcedSmoothScalp {
        +timeframe="1m"
        +minimal_roi={"0": 0.02}
        +stoploss=-0.1
        +resample_factor=5
        +buy_parameters(IntParameter)
        +sell_parameters(IntParameter)
        -populate_indicators()
        -populate_entry_trend()
        -populate_exit_trend()
    }
```

Sources: [user_data/strategies/berlinguyinca/Scalp.py:10-32](), [user_data/strategies/berlinguyinca/SmoothScalp.py:18-38](), [user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py:14-38]()

## Basic Scalp Strategy

The basic `Scalp` strategy is the foundation of the scalping approach in this repository. It uses a minimal set of technical indicators to generate entry and exit signals.

### Indicators and Signal Generation

```mermaid
flowchart LR
    subgraph "populate_indicators"
        A["Price Data"] --> B["EMA Calculation"]
        A --> C["STOCHF Calculation"]
        A --> D["ADX Calculation"]
        A --> E["Bollinger Bands"]
        
        B --> B1["ema_high (5)"]
        B --> B2["ema_close (5)"]
        B --> B3["ema_low (5)"]
        
        C --> C1["fastk"]
        C --> C2["fastd"]
    end
    
    subgraph "Entry Conditions"
        E1["open < ema_low"] 
        E2["adx > 30"]
        E3["fastk < 30 AND fastd < 30"]
        E4["fastk crosses above fastd"]
        
        E1 & E2 & E3 & E4 --> F["enter_long = 1"]
    end
    
    subgraph "Exit Conditions"
        X1["open >= ema_high"]
        X2["fastk crosses above 70"]
        X3["fastd crosses above 70"]
        
        X1 --> Y["exit_long = 1"]
        X2 --> Y
        X3 --> Y
    end
```

Sources: [user_data/strategies/berlinguyinca/Scalp.py:34-75]()

The basic `Scalp` strategy logic:

1. **Entry conditions**:
   - Price is below the low EMA band (`open < ema_low`)
   - Strong trend exists (`adx > 30`)
   - Stochastic oscillator values are in oversold territory (`fastk < 30` and `fastd < 30`)
   - Stochastic `fastk` crosses above `fastd` (bullish momentum)

2. **Exit conditions**:
   - Price is at or above the high EMA band (`open >= ema_high`)
   - Or Stochastic values cross into overbought territory (above 70)

This strategy provides a straightforward implementation focused on detecting short-term reversals from oversold conditions during a trend.

Sources: [user_data/strategies/berlinguyinca/Scalp.py:51-75]()

## SmoothScalp Strategy

The `SmoothScalp` strategy builds upon the basic `Scalp` strategy by adding more technical indicators and refining the entry and exit conditions.

### Additional Indicators:

- **RSI** (Relative Strength Index)
- **CCI** (Commodity Channel Index)
- **MFI** (Money Flow Index)
- **MACD** (Moving Average Convergence Divergence)

### Enhanced Entry Conditions:

- Adds MFI oversold check (`mfi < 30`)
- Adds CCI oversold requirement (`cci < -150`)

### Enhanced Exit Conditions:

- Adds CCI overbought requirement (`cci > 150`)

The `SmoothScalp` strategy aims to provide more refined entry and exit points by incorporating additional technical indicators, potentially reducing false signals compared to the basic `Scalp` strategy.

Sources: [user_data/strategies/berlinguyinca/SmoothScalp.py:40-102]()

## ReinforcedSmoothScalp Strategy

The `ReinforcedSmoothScalp` strategy represents the most advanced scalping implementation, featuring:

1. **Customizable Parameters**: Uses `IntParameter` and `BooleanParameter` for hyperoptimization
2. **Multi-Timeframe Analysis**: Incorporates resampled data for trend confirmation
3. **Flexible Indicator Selection**: Enables/disables indicators through hyperoptimization

```mermaid
flowchart TD
    subgraph "ReinforcedSmoothScalp Components"
        A["Market Data (1m)"] --> B["Indicator Calculation"]
        A --> C["Resampling (5m)"]
        
        C --> D["SMA Calculation"]
        D --> D1["resample_sma"]
        
        B --> E["Technical Indicators"]
        E --> E1["EMA (high/close/low)"]
        E --> E2["STOCHF (fastk/fastd)"]
        E --> E3["ADX"]
        E --> E4["CCI"]
        E --> E5["RSI"]
        E --> E6["MFI"]
        E --> E7["Bollinger Bands"]
        
        subgraph "Hyperoptimizable Buy Parameters"
            P1["buy_adx (20-50)"]
            P2["buy_fastd (15-45)"]
            P3["buy_fastk (15-45)"]
            P4["buy_mfi (10-25)"]
            P5["buy_adx_enabled"]
            P6["buy_fastd_enabled"]
            P7["buy_fastk_enabled"]
            P8["buy_mfi_enabled"]
        end
        
        subgraph "Hyperoptimizable Sell Parameters"
            S1["sell_adx (50-100)"]
            S2["sell_cci (100-200)"]
            S3["sell_fastd (50-100)"]
            S4["sell_fastk (50-100)"]
            S5["sell_mfi (75-100)"]
            S6["sell_adx_enabled"]
            S7["sell_cci_enabled"]
            S8["sell_fastd_enabled"]
            S9["sell_fastk_enabled"]
            S10["sell_mfi_enabled"]
        end
    end
```

Sources: [user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py:38-57](), [user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py:60-83]()

### Signal Generation Logic

The `ReinforcedSmoothScalp` strategy employs a flexible approach to signal generation:

1. **Entry Signal**:
   - Combines enabled indicators based on hyperopt settings
   - Always requires `fastk` to cross above `fastd` (momentum trigger)
   - Always requires price to be above the resampled SMA (trend filter)

2. **Exit Signal**:
   - Always requires price to be above the high EMA band
   - Optionally adds conditions based on enabled indicators and their threshold values

This approach allows for significant customization through hyperoptimization to adapt to different market conditions.

Sources: [user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py:86-138]()

## Implementation Details

### Key Code Components

The implementation of scalping strategies follows a consistent pattern:

1. **Indicator Calculation** (`populate_indicators` method):
   - Computes technical indicators used for signal generation
   - In `ReinforcedSmoothScalp`, includes resampling logic

2. **Entry Signal Generation** (`populate_entry_trend` method):
   - Combines multiple conditions using logical operators
   - In `ReinforcedSmoothScalp`, employs the `reduce` function with dynamic condition arrays

3. **Exit Signal Generation** (`populate_exit_trend` method):
   - Similar structure to entry signal generation
   - Often includes price-based and oscillator-based exit conditions

### Data Flow in Scalping Strategies

```mermaid
sequenceDiagram
    participant F as FreqTrade Bot
    participant S as Scalping Strategy
    participant D as DataFrame
    
    F->>S: Call populate_indicators
    S->>D: Calculate technical indicators
    F->>S: Call populate_entry_trend
    S->>D: Generate entry signals
    F->>S: Call populate_exit_trend
    S->>D: Generate exit signals
    F->>S: Request trade decisions
    S->>F: Return DataFrame with signals
    F->>F: Execute trades based on signals
```

Sources: [user_data/strategies/berlinguyinca/Scalp.py:34-75](), [user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py:60-138]()

## Best Practices for Scalping Strategies

### Configuration Recommendations

1. **Multiple Concurrent Trades**:
   - The strategy comments recommend at least 60 concurrent trades to manage risk
   - Configure `max_open_trades` accordingly in your FreqTrade configuration

2. **Risk Management**:
   - Use relatively tight stoploss values (-4% to -10%)
   - Keep profit targets small (1-2%)
   - Consider using trailing stoploss for capturing more profit in strong moves

3. **Exchange Selection**:
   - Choose exchanges with low trading fees
   - Ensure the exchange has good API reliability for high-frequency trading
   - Verify that rate limits are sufficient for your trading frequency

4. **Performance Considerations**:
   - Scalping generates many trades, potentially leading to high CPU usage during backtesting
   - Consider using reasonable backtesting date ranges to manage resource usage

Sources: [user_data/strategies/berlinguyinca/Scalp.py:13-17](), [user_data/strategies/berlinguyinca/ReinforcedSmoothScalp.py:15-19]()

## Comparison with Other Strategy Types

Scalping strategies differ from other strategy types in the FreqTrade-strategies repository in several key ways:

| Feature | Scalping Strategies | Trend Following | Mean Reversion |
|---------|---------------------|-----------------|----------------|
| Timeframe | Very short (1m) | Longer (1h+) | Medium (15m-1h) |
| Profit Target | Small (1-2%) | Larger (5%+) | Medium (2-5%) |
| Trade Frequency | Very high | Low | Medium |
| Key Indicators | STOCHF, EMA, ADX | Moving Averages, ADX, Supertrend | RSI, Bollinger Bands |
| Position Size | Small | Larger | Medium |
| Recommended Trades | 60+ concurrent | 5-10 concurrent | 10-30 concurrent |

For specialized strategies like trend following, see [Trend Following Strategies](#3.4).

## Conclusion

Scalping strategies in the FreqTrade-strategies repository provide implementations for high-frequency trading with short timeframes. The progression from basic `Scalp` to advanced `ReinforcedSmoothScalp` demonstrates increasing sophistication in signal generation, parameter optimization, and multi-timeframe analysis.

These strategies require careful configuration and risk management due to their high trading frequency and are best suited for markets with sufficient liquidity and exchanges with low trading fees.

---

# Page: Futures Trading Strategies

# Futures Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/CustomStoplossWithPSAR.py](user_data/strategies/CustomStoplossWithPSAR.py)
- [user_data/strategies/FixedRiskRewardLoss.py](user_data/strategies/FixedRiskRewardLoss.py)
- [user_data/strategies/SwingHighToSky.py](user_data/strategies/SwingHighToSky.py)
- [user_data/strategies/futures/FOttStrategy.py](user_data/strategies/futures/FOttStrategy.py)
- [user_data/strategies/futures/FSampleStrategy.py](user_data/strategies/futures/FSampleStrategy.py)
- [user_data/strategies/futures/FSupertrendStrategy.py](user_data/strategies/futures/FSupertrendStrategy.py)
- [user_data/strategies/futures/TrendFollowingStrategy.py](user_data/strategies/futures/TrendFollowingStrategy.py)
- [user_data/strategies/futures/VolatilitySystem.py](user_data/strategies/futures/VolatilitySystem.py)

</details>



## Purpose and Scope

This document covers the strategies designed specifically for futures trading within the freqtrade-strategies repository. These strategies support leveraged trading, short positions, and position management features. For information about spot trading strategies, see [Trading Strategies](#3).

## Introduction to Futures Trading in FreqTrade

Futures trading strategies in FreqTrade extend the standard strategy framework with specialized features for derivatives markets. They offer additional capabilities including:

- Leveraged trading (trading with borrowed funds)
- Short selling (profiting from price decreases)
- Position adjustment (adding to existing positions)
- Custom risk management for futures markets

```mermaid
flowchart TD
    subgraph "Futures Trading Strategies"
        A["IStrategy Interface"] --> B["Futures-Specific Features"]
        
        B --> C["Leverage Support"]
        B --> D["Short Position Support"]
        B --> E["Position Adjustment"]
        B --> F["Risk Management"]
        
        C --> C1["leverage() method"]
        D --> D1["can_short = True"]
        E --> E1["position_adjustment_enable"]
        E --> E2["adjust_trade_position()"]
        F --> F1["custom_stake_amount()"]
        F --> F2["custom_stoploss()"]
    end
```

Sources: [user_data/strategies/futures/VolatilitySystem.py:28-158](), [user_data/strategies/futures/TrendFollowingStrategy.py:9-68]()

## Core Futures Strategy Architecture

Futures strategies in FreqTrade implement the `IStrategy` interface with additional futures-specific methods. The diagram below shows the key components:

```mermaid
classDiagram
    class IStrategy {
        <<interface>>
        populate_indicators(dataframe, metadata) DataFrame
        populate_entry_trend(dataframe, metadata) DataFrame
        populate_exit_trend(dataframe, metadata) DataFrame
        minimal_roi dict
        stoploss float
    }
    
    class FuturesStrategy {
        can_short bool
        position_adjustment_enable bool
        leverage(pair, current_time, current_rate, proposed_leverage, max_leverage, side) float
        custom_stake_amount(pair, current_time, current_rate, proposed_stake, min_stake, max_stake, leverage, entry_tag, side) float
        adjust_trade_position(trade, current_time, current_rate, current_profit, min_stake, max_stake, current_entry_rate, current_exit_rate, current_entry_profit, current_exit_profit) float
    }
    
    IStrategy <|-- FuturesStrategy
    FuturesStrategy <|-- VolatilitySystem
    FuturesStrategy <|-- TrendFollowingStrategy
    FuturesStrategy <|-- FSampleStrategy
    FuturesStrategy <|-- FOttStrategy
    FuturesStrategy <|-- FSupertrendStrategy
```

Sources: [user_data/strategies/futures/VolatilitySystem.py:21-158](), [user_data/strategies/futures/TrendFollowingStrategy.py:9-68](), [user_data/strategies/futures/FSampleStrategy.py:24-162]()

## Key Futures Trading Strategies

### VolatilitySystem Strategy

The VolatilitySystem strategy is a volatility-based trading approach that uses ATR (Average True Range) to determine entry and exit points. It trades based on significant price movements relative to market volatility.

Key features:
- Supports both long and short positions
- Uses ATR as the primary volatility indicator
- Triggers entries when price change exceeds ATR threshold
- Implements position adjustment to scale into favorable trades
- Sets a fixed leverage of 2.0

Implementation details:
- Timeframe: 1h
- Resamples to 3h for ATR calculations
- Uses 50% of available stake on initial entry
- Allows up to 2 successful entries per trade

```mermaid
flowchart TD
    A["Market Data"] --> B["Calculate ATR (2x multiplier)"]
    B --> C["Calculate Close Price Change"]
    C --> D["Compare Price Change with ATR"]
    D --> E{"Price Change > ATR?"}
    E -->|"Yes, Positive Change"| F["Enter Long Position"]
    E -->|"Yes, Negative Change"| G["Enter Short Position"]
    F --> H["Position Management"]
    G --> H
    H --> I["Additional Signal?"]
    I -->|"Yes"| J["Add to Position (50% stake)"]
    I -->|"No"| K["Hold Position"]
```

Sources: [user_data/strategies/futures/VolatilitySystem.py:21-157]()

### TrendFollowingStrategy

This strategy follows market trends using a combination of exponential moving averages and volume indicators.

Key features:
- Uses EWM (Exponentially Weighted Moving Average) to identify trends
- Incorporates OBV (On-Balance Volume) as a confirming indicator
- Uses ROI table and trailing stops for profit taking
- Implements both long and short trading

Implementation details:
- Timeframe: 5m
- Trend identification using 20-period EWM
- Entry on trend crossovers confirmed by OBV
- Exit on trend reversals

```mermaid
flowchart TD
    A["Price & Volume Data"] --> B["Calculate EWM Trend"]
    A --> C["Calculate OBV"]
    B --> D["Determine Current Trend Direction"]
    C --> E["Confirm with Volume Trend"]
    D --> F{"Price Crosses Above Trend?"}
    E --> F
    F -->|"Yes + Rising OBV"| G["Enter Long"]
    D --> H{"Price Crosses Below Trend?"}
    E --> H
    H -->|"Yes + Falling OBV"| I["Enter Short"]
    G --> J["Exit on Trend Reversal"]
    I --> J
```

Sources: [user_data/strategies/futures/TrendFollowingStrategy.py:9-68]()

### Other Futures Strategies

#### FOttStrategy

A strategy using the Optimized Trend Tracker (OTT) indicator, which is a modification of volatility bands to track trends.

Key features:
- Custom OTT indicator implementation
- Enters long when VAR crosses above OTT
- Enters short when VAR crosses below OTT
- Exits based on ADX strength
- Includes detailed implementation of the OTT indicator calculation

Sources: [user_data/strategies/futures/FOttStrategy.py:11-187]()

#### FSupertrendStrategy

Uses multiple Supertrend indicators with different parameters to identify trend direction and strength.

Key features:
- Configurable with three Supertrend indicators for buy signals
- Configurable with three Supertrend indicators for sell signals
- Enters long when all three buy Supertrend indicators are "up"
- Enters short when all three sell Supertrend indicators are "down"
- Hyperoptimizable parameters for multipliers and periods

Sources: [user_data/strategies/futures/FSupertrendStrategy.py:22-249]()

#### FSampleStrategy

A sample strategy demonstrating futures trading capabilities using multiple technical indicators.

Key features:
- Uses ADX, RSI, Stochastic, MACD, MFI, and Bollinger Bands
- Demonstrates conditional logic for entries and exits
- Includes short selling capabilities
- Serves as an educational template

Sources: [user_data/strategies/futures/FSampleStrategy.py:24-162]()

## Futures-Specific Implementation Details

### Leverage Management

Futures strategies can implement a custom `leverage()` method to define the leverage used for trading:

```python
def leverage(self, pair: str, current_time: datetime, current_rate: float,
             proposed_leverage: float, max_leverage: float, side: str,
             **kwargs) -> float:
    # Return a value between 1.0 and max_leverage
    return 2.0  # Fixed leverage of 2.0
```

The method allows for dynamic leverage based on market conditions, pair characteristics, or trade direction.

Sources: [user_data/strategies/futures/VolatilitySystem.py:142-157]()

### Position Adjustment

Futures strategies can implement position scaling by using the `adjust_trade_position()` method:

```mermaid
flowchart TD
    A["Active Trade"] --> B{"Position Adjustment Enabled?"}
    B -->|"No"| C["Fixed Position Size"]
    B -->|"Yes"| D["Check for Adjustment Conditions"]
    D --> E{"New Signal?"}
    E -->|"No"| F["Maintain Current Position"]
    E -->|"Yes"| G{"Successful Entries < Max?"}
    G -->|"No"| F
    G -->|"Yes"| H{"Minimum Time Passed?"}
    H -->|"No"| F
    H -->|"Yes"| I["Add to Position"]
```

The VolatilitySystem strategy demonstrates this by:
- Enabling position adjustments with `position_adjustment_enable = True`
- Allowing up to 2 successful entries per trade
- Adding the same stake amount as the initial entry
- Requiring a new signal and minimum time between entries

Sources: [user_data/strategies/futures/VolatilitySystem.py:118-140]()

### Custom Stake Amount

Futures strategies can control the initial position size using the `custom_stake_amount()` method:

```python
def custom_stake_amount(self, pair: str, current_time: datetime, current_rate: float,
                        proposed_stake: float, min_stake: Optional[float], max_stake: float,
                        leverage: float, entry_tag: Optional[str], side: str,
                        **kwargs) -> float:
    # 50% stake amount on initial entry
    return proposed_stake / 2
```

This allows for more conservative position sizing or dynamic adjustment based on market conditions.

Sources: [user_data/strategies/futures/VolatilitySystem.py:111-116]()

## Strategy Comparison

The following table compares the key characteristics of the available futures trading strategies:

| Strategy | Style | Timeframe | Key Indicators | Position Management | Best Market Condition |
|----------|-------|-----------|----------------|---------------------|----------------------|
| VolatilitySystem | Volatility breakout | 1h | ATR, Price change | Position scaling | Volatile markets with strong directional moves |
| TrendFollowingStrategy | Trend following | 5m | EWM, OBV | Fixed with trailing stop | Strong trending markets |
| FOttStrategy | Trend following | 1h | OTT, ADX | Fixed with trailing stop | Range-bound markets with clear trends |
| FSupertrendStrategy | Multiple timeframe trend | 1h | Multiple Supertrends | Fixed with trailing stop | Strong trending markets |
| FSampleStrategy | Technical indicator based | 1h | RSI, BB, TEMA | Fixed position | Mixed market conditions |

## Best Practices for Futures Trading

When using futures trading strategies, consider the following best practices:

1. **Risk Management**: Use lower leverage (1.5-3x) to reduce liquidation risk
2. **Position Sizing**: Consider using `custom_stake_amount()` to limit initial exposure
3. **Scaling**: Implement `adjust_trade_position()` to add to winning positions
4. **Stop Losses**: Always use stoploss values appropriate for leverage (tighter stops with higher leverage)
5. **Custom Stoploss**: Consider implementing dynamic stoploss methods based on market volatility

```mermaid
flowchart TD
    A["Futures Trading Best Practices"] --> B["Risk Management"]
    A --> C["Position Management"]
    A --> D["Strategy Selection"]
    
    B --> B1["Use Conservative Leverage"]
    B --> B2["Implement Appropriate Stoploss"]
    B --> B3["Set ROI Targets"]
    
    C --> C1["Start with Smaller Positions"]
    C --> C2["Scale into Winners"]
    C --> C3["Use Trailing Stops"]
    
    D --> D1["Match Strategy to Market Conditions"]
    D --> D2["Backtest with Realistic Fees"]
    D --> D3["Consider Funding Rates"]
```

Sources: [user_data/strategies/futures/VolatilitySystem.py:26-158](), [user_data/strategies/futures/TrendFollowingStrategy.py:12-23](), [user_data/strategies/CustomStoplossWithPSAR.py:18-94](), [user_data/strategies/FixedRiskRewardLoss.py:20-121]()

## Conclusion

Futures trading strategies in FreqTrade extend the standard strategy framework with specialized features for leveraged and short trading. The repository provides several implementations ranging from volatility-based systems to trend following approaches, each with different risk profiles and market condition preferences.

When implementing your own futures strategy, leverage the futures-specific methods like `leverage()`, `custom_stake_amount()`, and `adjust_trade_position()` to manage risk appropriately for the higher leverage environment of futures trading.

---

# Page: Other Strategy Implementations

# Other Strategy Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/PatternRecognition.py](user_data/strategies/PatternRecognition.py)
- [user_data/strategies/Strategy001.py](user_data/strategies/Strategy001.py)
- [user_data/strategies/Strategy002.py](user_data/strategies/Strategy002.py)
- [user_data/strategies/Strategy003.py](user_data/strategies/Strategy003.py)
- [user_data/strategies/Strategy004.py](user_data/strategies/Strategy004.py)
- [user_data/strategies/Strategy005.py](user_data/strategies/Strategy005.py)
- [user_data/strategies/berlinguyinca/ADXMomentum.py](user_data/strategies/berlinguyinca/ADXMomentum.py)
- [user_data/strategies/berlinguyinca/BinHV45.py](user_data/strategies/berlinguyinca/BinHV45.py)
- [user_data/strategies/berlinguyinca/MACDStrategy.py](user_data/strategies/berlinguyinca/MACDStrategy.py)

</details>



This page documents additional strategy implementations in the FreqTrade Strategies repository that don't fall into the major categories covered in previous sections. This includes the numbered strategy series (Strategy001-005) and specialized implementations from the "berlinguyinca" collection such as ADXMomentum, MACDStrategy, and BinHV45. For information about the major strategy categories like GodStra, Diamond, Moving Average Strategies, or Scalping strategies, please refer to their respective sections ([Trading Strategies](#3)).

## Classification of Additional Strategies

The strategies documented on this page can be grouped into three main categories:

### Strategy Implementation Categories

```mermaid
flowchart TD
    A["Other Strategy Implementations"] --> B["Numbered Strategy Series"]
    A --> C["Berlinguyinca Strategies"]
    A --> D["Pattern Recognition Strategies"]
    
    B --> B1["Strategy001: EMA Crossover"]
    B --> B2["Strategy002: RSI/Stochastic"]
    B --> B3["Strategy003: Multi-indicator"]
    B --> B4["Strategy004: ADX/CCI"]
    B --> B5["Strategy005: Custom Parameter"]
    
    C --> C1["ADXMomentum"]
    C --> C2["MACDStrategy"]
    C --> C3["BinHV45: Bollinger Bands"]
    
    D --> D1["PatternRecognition: Candlestick Patterns"]
```

Sources: [user_data/strategies/Strategy001.py](), [user_data/strategies/Strategy002.py](), [user_data/strategies/Strategy003.py](), [user_data/strategies/Strategy004.py](), [user_data/strategies/Strategy005.py](), [user_data/strategies/berlinguyinca/ADXMomentum.py](), [user_data/strategies/berlinguyinca/MACDStrategy.py](), [user_data/strategies/berlinguyinca/BinHV45.py](), [user_data/strategies/PatternRecognition.py]()

## Berlinguyinca Strategies

The "berlinguyinca" collection contains strategies developed by community members with unique approaches to market analysis.

### ADXMomentum Strategy

The ADXMomentum strategy is based on the ADX (Average Directional Index) indicator combined with momentum analysis. It identifies trending markets and determines entry and exit points based on trend strength and momentum direction.

Key components:
- Uses ADX to measure trend strength
- Combines Plus DI and Minus DI for direction
- Uses Momentum indicator (MOM) for confirmation
- Employs SAR (Parabolic Stop and Reverse) as additional reference

```mermaid
flowchart TD
    A["ADXMomentum Strategy"] --> B["populate_indicators"]
    B --> B1["ADX(14)"]
    B --> B2["PLUS_DI(25)"]
    B --> B3["MINUS_DI(25)"]
    B --> B4["SAR()"]
    B --> B5["MOM(14)"]
    
    A --> C["Entry Logic"]
    C --> C1["ADX > 25"]
    C --> C2["MOM > 0"]
    C --> C3["PLUS_DI > 25"]
    C --> C4["PLUS_DI > MINUS_DI"]
    
    A --> D["Exit Logic"]
    D --> D1["ADX > 25"]
    D --> D2["MOM < 0"]
    D --> D3["MINUS_DI > 25"]
    D --> D4["PLUS_DI < MINUS_DI"]
```

Sources: [user_data/strategies/berlinguyinca/ADXMomentum.py:10-69]()

### MACDStrategy

The MACDStrategy uses MACD (Moving Average Convergence Divergence) in combination with CCI (Commodity Channel Index) to identify potential trades. This strategy is designed to find entry points during uptrends when there's a temporary pullback, and exit points during downtrends.

Key features:
- Uses MACD and MACD signal crossovers to determine trend direction
- Uses CCI to identify oversold conditions for entries and overbought conditions for exits
- Includes hyperparameter optimization for CCI levels
- Defines uptrend and downtrend conditions explicitly

```mermaid
flowchart TB
    A["MACDStrategy"] --> B["populate_indicators"]
    B --> B1["MACD"]
    B --> B2["CCI"]
    
    A --> C["Buy Signal Logic"]
    C --> C1["MACD > MACD Signal<br>(Bullish)"]
    C --> C2["CCI < buy_cci<br>(Optimizable Parameter)"]
    
    A --> D["Sell Signal Logic"]
    D --> D1["MACD < MACD Signal<br>(Bearish)"]
    D --> D2["CCI > sell_cci<br>(Optimizable Parameter)"]
    
    B1 --> C1
    B2 --> C2
    B1 --> D1
    B2 --> D2
```

Sources: [user_data/strategies/berlinguyinca/MACDStrategy.py:11-103]()

### BinHV45 Strategy

The BinHV45 strategy is a Bollinger Bands-based strategy that looks for price touches at the lower band combined with specific price action patterns. It uses optimizable parameters for better fine-tuning.

Key components:
- Uses Bollinger Bands with a 40-period window and 2 standard deviations
- Calculates several delta values (bbdelta, pricedelta, closedelta, tail)
- Entry is based on price touching or crossing below the lower Bollinger Band
- Uses IntParameter for hyperopt optimization
- Has no explicit exit signal (relies on ROI or stoploss)

```mermaid
flowchart TD
    A["BinHV45 Strategy"] --> B["populate_indicators"]
    B --> B1["Bollinger Bands(40, 2)"]
    B --> B2["Calculate Deltas"]
    B2 --> B21["bbdelta"]
    B2 --> B22["pricedelta"]
    B2 --> B23["closedelta"]
    B2 --> B24["tail"]
    
    A --> C["Entry Logic"]
    C --> C1["Price below lower band"]
    C --> C2["bbdelta condition"]
    C --> C3["closedelta condition"]
    C --> C4["tail condition"]
    
    A --> D["Exit Logic"]
    D --> D1["No Exit Signal<br>(Uses ROI/Stoploss)"]
```

Sources: [user_data/strategies/berlinguyinca/BinHV45.py:20-71]()

## Numbered Strategy Series

The numbered strategy series (Strategy001-005) provides a progression of strategies with increasing complexity and different indicator combinations.

### Strategy Comparison Table

| Strategy | Primary Indicators | Timeframe | Key Features |
|----------|-------------------|-----------|-------------|
| Strategy001 | EMA, Heikin Ashi | 5m | Uses EMA crossovers with Heikin Ashi candles |
| Strategy002 | RSI, Stochastic, BB | 5m | Uses candlestick pattern (Hammer) |
| Strategy003 | MFI, Stochastic, RSI, Fisher RSI | 5m | Multiple indicator confirmation |
| Strategy004 | ADX, CCI, Stochastic | 5m | Trend and momentum confirmation |
| Strategy005 | RSI, MACD, Stochastic, Fisher RSI | 5m | Parametrized with hyperopt support |

Sources: [user_data/strategies/Strategy001.py](), [user_data/strategies/Strategy002.py](), [user_data/strategies/Strategy003.py](), [user_data/strategies/Strategy004.py](), [user_data/strategies/Strategy005.py]()

### Strategy001

Strategy001 is built around EMA (Exponential Moving Average) crossovers and Heikin Ashi candles, which are useful for identifying trend direction while filtering out market noise.

Key components:
- Uses EMAs with periods 20, 50, and 100
- Applies Heikin Ashi candle transformation
- Entry signal: EMA20 crosses above EMA50 with confirmation from Heikin Ashi
- Exit signal: EMA50 crosses above EMA100 with bearish Heikin Ashi candle

```mermaid
flowchart TB
    A["Strategy001"] --> B["populate_indicators"]
    B --> B1["EMA 20/50/100"]
    B --> B2["Heikin Ashi Transform"]
    
    A --> C["Entry Signal"]
    C --> C1["EMA20 crosses above EMA50"]
    C --> C2["HA Close > EMA20"]
    C --> C3["HA Candle is Green"]
    
    A --> D["Exit Signal"]
    D --> D1["EMA50 crosses above EMA100"]
    D --> D2["HA Close < EMA20"]
    D --> D3["HA Candle is Red"]
```

Sources: [user_data/strategies/Strategy001.py:13-122]()

### Strategy002

Strategy002 combines RSI (Relative Strength Index), Stochastic oscillator, Bollinger Bands, and candlestick pattern recognition to identify potential reversal points.

Key components:
- Uses RSI, Stochastic, Bollinger Bands, SAR, and candlestick pattern (Hammer)
- Applies Fisher transform to RSI
- Entry signal: RSI < 30, Stochastic < 20, price below lower Bollinger Band, Hammer pattern
- Exit signal: SAR above price and Fisher RSI > 0.3

Sources: [user_data/strategies/Strategy002.py:14-136]()

### Strategy003

Strategy003 is a multi-indicator strategy combining MFI (Money Flow Index), Stochastic, RSI, and Fisher RSI with moving averages for confirming signals.

Key components:
- Uses MFI, Stochastic, RSI, Fisher RSI, Bollinger Bands, EMAs, and SAR
- Entry signal: RSI < 28, Fisher RSI < -0.94, MFI < 16, with EMA confirmation
- Exit signal: SAR above price and Fisher RSI > 0.3

Sources: [user_data/strategies/Strategy003.py:14-153]()

### Strategy004

Strategy004 combines ADX (Average Directional Index), CCI (Commodity Channel Index), and Stochastic indicators to identify strong trends with temporary pullbacks.

Key components:
- Uses ADX, CCI, and both fast and slow Stochastic
- Entry signal: Strong trend (ADX > 50 or SlowADX > 26), oversold conditions (CCI < -100), Stochastic crossover
- Exit signal: Trend weakening (SlowADX < 25) and overbought conditions (Stochastic > 70)

Sources: [user_data/strategies/Strategy004.py:12-158]()

### Strategy005

Strategy005 is the most sophisticated of the numbered strategies with customizable parameters via hyperopt and multiple indicator combinations.

Key components:
- Uses RSI, MACD, Stochastic, Fisher RSI, and directional movement indicators
- Features hyperoptimizable parameters (buy_volumeAVG, buy_rsi, buy_fastd, buy_fishRsiNorma)
- Multiple exit triggers with conditional logic
- Configurable via categorical parameters

```mermaid
flowchart TD
    A["Strategy005"] --> B["populate_indicators"]
    B --> B1["MACD"]
    B --> B2["MINUS_DI"]
    B --> B3["RSI"]
    B --> B4["Fisher RSI Transform"]
    B --> B5["Stochastic Fast"]
    B --> B6["SAR"]
    B --> B7["SMA(40)"]
    
    A --> C["Entry Parameters"]
    C --> C1["buy_volumeAVG (IntParameter)"]
    C --> C2["buy_rsi (IntParameter)"]
    C --> C3["buy_fastd (IntParameter)"]
    C --> C4["buy_fishRsiNorma (IntParameter)"]
    
    A --> D["Exit Parameters"]
    D --> D1["sell_rsi (IntParameter)"]
    D --> D2["sell_minusDI (IntParameter)"]
    D --> D3["sell_fishRsiNorma (IntParameter)"]
    D --> D4["sell_trigger (CategoricalParameter)"]
    
    A --> E["Entry Logic"]
    E --> E1["Volume > Volume MA × 4"]
    E --> E2["Close < SMA"]
    E --> E3["fastd > fastk"]
    E --> E4["RSI > Parameter"]
    E --> E5["Fisher RSI < Parameter"]
    
    A --> F["Exit Logic"]
    F --> F1["Conditional Logic based on sell_trigger"]
    F1 --> F11["rsi-macd-minusdi Condition"]
    F1 --> F12["sar-fisherRsi Condition"]
```

Sources: [user_data/strategies/Strategy005.py:14-185]()

## Pattern Recognition Strategy

The Pattern Recognition Strategy is distinctive in its approach, focusing on technical analysis candlestick patterns recognized by the TA-Lib library.

Key components:
- Uses TA-Lib's pattern recognition functions
- Entry based on specific candlestick patterns
- Optimizable through CategoricalParameter for pattern selection
- Features trailing stop loss for dynamic risk management

```mermaid
flowchart TD
    A["PatternRecognition Strategy"] --> B["Pattern Selection"]
    B --> B1["All TA-Lib Pattern Recognition Functions"]
    B1 --> B11["CDLHIGHWAVE"]
    B1 --> B12["CDLHAMMER"]
    B1 --> B13["CDLENGULFING"]
    B1 --> B14["...Other Patterns"]
    
    A --> C["Strategy Parameters"]
    C --> C1["buy_pr1 (CategoricalParameter)"]
    C --> C2["buy_vol1 (CategoricalParameter)"]
    
    A --> D["Entry Logic"]
    D --> D1["Selected Pattern == Pattern Value"]
    
    A --> E["Exit Management"]
    E --> E1["Trailing Stop"]
    E --> E2["ROI Table"]
```

Sources: [user_data/strategies/PatternRecognition.py:21-88]()

## Implementation Techniques

Across these strategies, several common implementation patterns emerge that demonstrate best practices in FreqTrade strategy development.

### Strategy Implementation Patterns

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
    
    IStrategy <|-- NumberedStrategies
    IStrategy <|-- BerlinguyincaStrategies
    IStrategy <|-- PatternStrategies
    
    class NumberedStrategies {
        +process_only_new_candles: True
        +use_exit_signal: True
        +exit_profit_only: True
        +trailing_stop: False/True
    }
    
    class BerlinguyincaStrategies {
        +Various optimization approaches
        +Simpler implementations
        +Focused indicator usage
    }
    
    class PatternStrategies {
        +Leverages TA-Lib pattern recognition
        +Hyperoptimizable pattern selection
    }
```

Sources: [user_data/strategies/Strategy001.py:13-22](), [user_data/strategies/berlinguyinca/ADXMomentum.py:10-21](), [user_data/strategies/PatternRecognition.py:21-31]()

### Parameter Optimization Techniques

Many of these strategies implement parameter optimization capabilities using FreqTrade's hyperopt framework:

| Strategy | Parameter Type | Optimizable Parameters |
|----------|---------------|------------------------|
| Strategy005 | IntParameter | buy_volumeAVG, buy_rsi, buy_fastd, buy_fishRsiNorma |
| Strategy005 | CategoricalParameter | sell_trigger |
| BinHV45 | IntParameter | buy_bbdelta, buy_closedelta, buy_tail |
| MACDStrategy | IntParameter | buy_cci, sell_cci |
| PatternRecognition | CategoricalParameter | buy_pr1, buy_vol1 |

Sources: [user_data/strategies/Strategy005.py:63-72](), [user_data/strategies/berlinguyinca/BinHV45.py:30-32](), [user_data/strategies/berlinguyinca/MACDStrategy.py:50-51](), [user_data/strategies/PatternRecognition.py:59-60]()

## Summary and Usage

The additional strategies presented in this section demonstrate the flexibility of the FreqTrade framework and the diverse approaches to cryptocurrency trading. They range from simple moving average strategies to complex multi-indicator systems with hyperoptimizable parameters.

### Usage Recommendations

These strategies can be used in different market conditions:

- **Trend following**: Strategy001, ADXMomentum
- **Mean reversion**: Strategy002, BinHV45
- **Oscillator-based**: Strategy003, MACDStrategy
- **Pattern recognition**: PatternRecognition, Strategy002

### Implementation Comparison

| Strategy Category | Complexity | Hyperopt Support | Typical Use Case |
|-------------------|------------|------------------|------------------|
| Numbered Strategies | Low to Medium | Partial | General purpose, educational |
| Berlinguyinca | Low to Medium | Yes | Specialized trading concepts |
| Pattern Recognition | Medium | Yes | Technical pattern trading |

When using these strategies, it's recommended to:

1. Backtest thoroughly with historical data relevant to your target market
2. Optimize parameters using hyperopt where available
3. Start with paper trading before committing real funds
4. Monitor performance and make adjustments as market conditions change

For more information on strategy development principles and hyperoptimization, see the respective sections in this documentation ([Hyperoptimization](#4)).

---

# Page: Hyperoptimization

# Hyperoptimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [user_data/hyperopts/GodStraHo.py](user_data/hyperopts/GodStraHo.py)
- [user_data/strategies/berlinguyinca/AverageStrategy.py](user_data/strategies/berlinguyinca/AverageStrategy.py)

</details>



Hyperoptimization in the Freqtrade Strategies repository is a systematic process for finding optimal parameters for trading strategies. This document covers the hyperoptimization framework, its implementation, and how to use it to optimize strategy performance.

For information on specific hyperopt implementations like GodStraHo, see [GodStraHo Hyperoptimization](#4.1). For guidance on running backtests with optimized strategies, see [Backtesting and Optimization](#6.2).

## Introduction to Hyperoptimization

Hyperoptimization is a technique that automates the process of finding optimal strategy parameters through machine learning approaches. In Freqtrade, hyperoptimization uses genetic algorithms to search through a parameter space, evaluating different combinations by running backtests and measuring performance metrics.

Most strategies in the repository were designed using hyperopt calculations that systematically tested thousands of parameter combinations to find the most effective settings for various market conditions.

Sources: [README.md:46-47](), [user_data/hyperopts/GodStraHo.py:1-7]()

## Hyperoptimization Process

The hyperoptimization process involves defining parameter spaces, generating strategies with different parameter combinations, evaluating performance through backtesting, and selecting the best parameters.

### Hyperoptimization Workflow

```mermaid
flowchart TD
    A["Define Strategy with Hyperoptable Parameters"] --> B["Define Parameter Space"]
    B --> C["Generate Strategy Variants"]
    C --> D["Backtest Strategies"]
    D --> E["Evaluate Performance Metrics"]
    E --> F["Select Best Parameters"]
    F --> G["Apply to Final Strategy"]
    E -->|"Not Optimal"| C
    
    subgraph "Performance Metrics"
        PM1["Profit"]
        PM2["Sharpe Ratio"]
        PM3["Drawdown"]
        PM4["Win Rate"]
        PM5["Trade Count"]
    end
    
    E --- PM1
    E --- PM2
    E --- PM3
    E --- PM4
    E --- PM5
```

Sources: [user_data/hyperopts/GodStraHo.py:56-96](), [README.md:78-92]()

## Hyperoptable Parameters

Strategies in the repository implement hyperoptable parameters that can be optimized to improve performance. These parameters typically include:

1. **Technical Indicator Parameters** - Periods, thresholds, and values for technical indicators
2. **Entry Signal Parameters** - Conditions for entering trades
3. **Exit Signal Parameters** - Conditions for exiting trades
4. **Risk Management Parameters** - Stoploss, ROI table values
5. **Timeframe Parameters** - Optimal timeframes for the strategy

### Parameter Types

Freqtrade supports multiple parameter types for hyperoptimization:

| Parameter Type | Class | Description | Example |
|----------------|-------|-------------|---------|
| Categorical | `CategoricalParameter` | Selection from predefined values | Indicator selection |
| Integer | `IntParameter` | Integer within a range | MA periods |
| Decimal | `DecimalParameter` | Floating point within a range | Thresholds |
| Real | `Real` (in hyperopt space) | Floating point with higher precision | Signal thresholds |

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:35-36](), [user_data/hyperopts/GodStraHo.py:62-72]()

## Hyperopt Implementation

Hyperoptimization in Freqtrade is implemented through the `IHyperOpt` interface. Strategy-specific hyperopt classes inherit from this interface and define parameter spaces and strategy generators.

### Core Components of a Hyperopt Implementation

```mermaid
classDiagram
    class "IHyperOpt" {
        +indicator_space() List[Dimension]
        +sell_indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_strategy_generator(params) Callable
    }
    
    class "GodStraHo" {
        +indicator_space() List[Dimension]
        +sell_indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_strategy_generator(params) Callable
    }
    
    class "Strategy" {
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
    }
    
    class "Dimension" {
        +Categorical
        +Integer
        +Real
    }
    
    "IHyperOpt" <|-- "GodStraHo"
    "IHyperOpt" --> "Dimension"
    "IHyperOpt" --> "Strategy"
```

Sources: [user_data/hyperopts/GodStraHo.py:54-199]()

### Parameter Space Definition

The parameter space defines the range of values hyperoptimization can explore. Each hyperoptable parameter is defined with:

1. A type (Categorical, Integer, Real)
2. A range of possible values
3. A name for identification

For example, in GodStraHo:

```mermaid
flowchart TD
    subgraph "Parameter Space Definition"
        A["DNA_SIZE = 1"]
        B["indicator_space()"]
        C["sell_indicator_space()"]
        
        B --> B1["Buy Indicator (Categorical)"]
        B --> B2["Buy Cross (Categorical)"]
        B --> B3["Buy Integer (Integer -1 to 101)"]
        B --> B4["Buy Real (Real -1.1 to 1.1)"]
        B --> B5["Buy Operation (Categorical)"]
        
        C --> C1["Sell Indicator (Categorical)"]
        C --> C2["Sell Cross (Categorical)"]
        C --> C3["Sell Integer (Integer -1 to 101)"]
        C --> C4["Sell Real (Real -0.01 to 1.01)"]
        C --> C5["Sell Operation (Categorical)"]
    end
```

Sources: [user_data/hyperopts/GodStraHo.py:56-145]()

### Strategy Generation

Hyperopt implementations provide strategy generators that create dynamic strategies based on parameter combinations. These generators create the `populate_entry_trend` and `populate_exit_trend` functions that incorporate the optimized parameters.

In GodStraHo, the strategy generators create complex conditions based on indicators, operations, and thresholds:

```mermaid
flowchart TD
    A["buy_strategy_generator(params)"] --> B["Create populate_entry_trend"]
    B --> C["For each DNA element"]
    C --> D["Extract parameters (OPR, IND, CRS, INT, REAL)"]
    D --> E["Create condition based on operation type"]
    E --> F["Combine conditions with logical AND"]
    F --> G["Set entry signal where conditions are met"]
    
    subgraph "Operation Types"
        OP1[">: Greater than"]
        OP2["<: Less than"]
        OP3["=: Equal to"]
        OP4["CA: Crossed Above"]
        OP5["CB: Crossed Below"]
        OP6[">I: Greater than Integer"]
        OP7["<I: Less than Integer"]
        OP8[">R: Greater than Real"]
    end
```

Sources: [user_data/hyperopts/GodStraHo.py:76-126](), [user_data/hyperopts/GodStraHo.py:148-199]()

## Using Hyperoptimization

To use hyperoptimization with Freqtrade strategies, you need to:

1. Create a hyperopt class that implements `IHyperOpt`
2. Define parameter spaces for entry and exit conditions
3. Define strategy generators for entry and exit logic
4. Run hyperopt with the appropriate command and parameters

### Running Hyperoptimization

Hyperoptimization is run using the Freqtrade CLI with the `hyperopt` command. For example:

```
freqtrade hyperopt --hyperopt GodStraHo --hyperopt-loss SharpeHyperOptLossDaily --spaces all --strategy GodStra --config config.json -e 100
```

This command runs the GodStraHo hyperopt with:
- SharpeHyperOptLossDaily as the optimization metric
- All parameter spaces included in the optimization
- The GodStra strategy as the base strategy
- 100 epochs of optimization

The result of hyperoptimization is a set of optimized parameters that can be applied to the strategy for improved performance.

Sources: [user_data/hyperopts/GodStraHo.py:6](), [README.md:46-47]()

## Advanced Hyperoptimization Concepts

### Parameter Space Segmentation

For efficient optimization, parameter spaces can be segmented and optimized separately:

```mermaid
flowchart TD
    A["Complete Parameter Space"] --> B["Buy Parameters"]
    A --> C["Sell Parameters"]
    A --> D["ROI Parameters"]
    A --> E["Stoploss Parameters"]
    A --> F["Trailing Parameters"]
    
    B --> B1["Run Hyperopt on Buy Space"]
    C --> C1["Run Hyperopt on Sell Space"]
    D --> D1["Run Hyperopt on ROI Space"]
    E --> E1["Run Hyperopt on Stoploss Space"]
    F --> F1["Run Hyperopt on Trailing Space"]
    
    B1 --> G["Combine Optimized Parameters"]
    C1 --> G
    D1 --> G
    E1 --> G
    F1 --> G
```

Sources: [user_data/hyperopts/GodStraHo.py:6]()

### Loss Functions

Hyperoptimization uses loss functions to evaluate strategy performance. Different loss functions prioritize different aspects of performance:

| Loss Function | Description | Optimization Priority |
|---------------|-------------|------------------------|
| SharpeHyperOptLossDaily | Maximizes Sharpe ratio | Risk-adjusted returns |
| SortinoHyperOptLossDaily | Maximizes Sortino ratio | Downside risk-adjusted returns |
| MaxDrawDownHyperOptLoss | Minimizes maximum drawdown | Capital preservation |
| ProfitDrawDownHyperOptLoss | Balances profit and drawdown | Balance between returns and risk |
| OnlyProfitHyperOptLoss | Maximizes total profit | Absolute returns |

Sources: [user_data/hyperopts/GodStraHo.py:6]()

## Implementation Examples

The repository includes several hyperopt implementations:

1. **GodStraHo** - A genetic approach to optimizing the GodStra strategy with a flexible "DNA" concept
2. **HeraclesHo** - Hyperopt for the Heracles strategy
3. **AverageHyperopt** - Optimizes the AverageStrategy parameters
4. **HO-SwingHighToSky** - Hyperopt for the SwingHighToSky strategy

Each implementation customizes the parameter space and strategy generation to suit the specific needs of the associated strategy.

Sources: [user_data/hyperopts/GodStraHo.py:1-199](), [README.md:46-47]()

---

# Page: GodStraHo Hyperoptimization

# GodStraHo Hyperoptimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [user_data/hyperopts/GodStraHo.py](user_data/hyperopts/GodStraHo.py)

</details>



This document describes the GodStraHo hyperoptimization system, which is designed to automatically find optimal trading parameters for the GodStra strategy in the FreqTrade framework. GodStraHo uses an innovative genetic-like approach to explore a vast space of technical indicators and trading conditions to develop highly optimized trading rules.

For information about other hyperoptimization implementations in the repository, see [Other Hyperopt Implementations](#4.2).

## 1. Overview and Purpose

GodStraHo is a specialized hyperopt class that implements FreqTrade's `IHyperOpt` interface. It's designed specifically to optimize the GodStra strategy by finding effective combinations of technical indicators and their relationships to generate profitable trading signals.

The system approaches strategy optimization as a genetic problem, where different combinations of indicators, comparisons, and threshold values form a "DNA" that can be evolved to find optimal trading rules. This approach allows for automated discovery of complex trading patterns that might be difficult to identify manually.

Sources: [user_data/hyperopts/GodStraHo.py:1-7]()

## 2. System Architecture

GodStraHo integrates with FreqTrade's hyperoptimization framework to systematically search through parameter spaces and evaluate strategy performance.

```mermaid
classDiagram
    class IHyperOpt {
        <<interface>>
        +indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_indicator_space() List[Dimension]
        +sell_strategy_generator(params) Callable
    }
    
    class GodStraHo {
        +DNA_SIZE: int
        +GodGenes: List[str]
        +indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_indicator_space() List[Dimension]
        +sell_strategy_generator(params) Callable
    }
    
    IHyperOpt <|-- GodStraHo
    
    class FreqtradeHyperoptFramework {
        +optimize()
        +evaluate_parameters()
        +select_best_parameters()
    }
    
    class GodStraStrategy {
        +populate_indicators()
        +populate_entry_trend()
        +populate_exit_trend()
    }
    
    FreqtradeHyperoptFramework --> GodStraHo: uses
    GodStraHo --> GodStraStrategy: optimizes
```

Sources: [user_data/hyperopts/GodStraHo.py:9-18](), [user_data/hyperopts/GodStraHo.py:54-56]()

## 3. Core Components

### 3.1 DNA Size and GodGenes

GodStraHo uses two key concepts:

1. **DNA_SIZE**: Controls the complexity of the generated strategy by setting how many condition "genes" to include in the optimization
2. **GodGenes**: An extensive list of technical indicators and price data points that form the building blocks of the trading strategy

```mermaid
graph TD
    subgraph "GodGenes Categories"
        A["Price Data"] --> |includes| A1["open, high, low, close, volume"]
        B["Volume Indicators"] --> |includes| B1["volume_adi, volume_obv, volume_cmf, etc."]
        C["Volatility Indicators"] --> |includes| C1["volatility_atr, volatility_bbm, volatility_bbh, etc."]
        D["Trend Indicators"] --> |includes| D1["trend_macd, trend_sma_fast, trend_adx, etc."]
        E["Momentum Indicators"] --> |includes| E1["momentum_rsi, momentum_stoch, momentum_ao, etc."]
        F["Other Indicators"] --> |includes| F1["others_dr, others_dlr, others_cr"]
    end
    
    subgraph "DNA Structure"
        G["DNA"] --> |contains| G1["Gene 1"]
        G --> |contains| G2["Gene 2"]
        G --> |contains| G3["Gene N (based on DNA_SIZE)"]
        
        G1 --> |components| H1["Indicator"]
        G1 --> |components| H2["Cross Value"]
        G1 --> |components| H3["Integer Value"]
        G1 --> |components| H4["Real Value"]
        G1 --> |components| H5["Operation"]
    end
```

The GodGenes list includes 87 different indicators from various categories including price data, volume indicators, volatility indicators, trend indicators, momentum indicators, and others.

Sources: [user_data/hyperopts/GodStraHo.py:25-51]()

### 3.2 Parameter Space Definition

GodStraHo defines two search spaces:

1. **Buy parameter space**: Defined by the `indicator_space()` method
2. **Sell parameter space**: Defined by the `sell_indicator_space()` method

Each space consists of several components per gene:
- An indicator from GodGenes
- A cross value (another indicator to compare against)
- An integer threshold value
- A real (floating point) threshold value
- An operation (comparison type)

Available operations include:
- Direct comparisons: `>`, `<`, `=`
- Crossed conditions: `CA` (crossed above), `CB` (crossed below)
- Integer comparisons: `>I`, `<I`, `=I`
- Real value comparisons: `>R`, `<R`, `=R`
- Disabled: `D`

Sources: [user_data/hyperopts/GodStraHo.py:56-74](), [user_data/hyperopts/GodStraHo.py:128-145]()

## 4. Strategy Generation Process

### 4.1 Buy Strategy Generation

The `buy_strategy_generator()` method creates a function that takes a dataframe of market data and applies the optimized buy conditions to identify entry points.

```mermaid
flowchart TD
    A["Input: Hyperopt Parameters"] --> B["Create populate_entry_trend function"]
    B --> C["Process each gene in DNA"]
    C --> D{"For each gene i = 0 to DNA_SIZE-1"}
    D --> E["Extract parameters:\nOperator, Indicator, Cross,\nInteger value, Real value"]
    E --> F["Create condition based on operator type"]
    F --> G["Add condition to list"]
    G --> D
    D -- "All genes processed" --> H["Combine all conditions with AND"]
    H --> I["Mark entry points in dataframe"]
    I --> J["Return populated dataframe"]
```

The generated function builds complex conditions based on the optimized parameters, combining them with logical AND operations to determine precise entry points.

Sources: [user_data/hyperopts/GodStraHo.py:75-126]()

### 4.2 Sell Strategy Generation

Similarly, the `sell_strategy_generator()` method creates a function that identifies optimal exit points based on the hyperoptimized parameters.

The process follows the same pattern as the buy strategy generator, but applies different parameters and marks exit points in the dataframe.

Sources: [user_data/hyperopts/GodStraHo.py:147-199]()

## 5. Practical Usage

GodStraHo is designed to be used with FreqTrade's hyperoptimization command-line interface. A typical command to run hyperoptimization with GodStraHo would be:

```
freqtrade hyperopt --hyperopt GodStraHo --hyperopt-loss SharpeHyperOptLossDaily --spaces all --strategy GodStra --config config.json -e 100
```

This command:
- Uses GodStraHo as the hyperopt class
- Optimizes for Sharpe ratio (risk-adjusted return)
- Searches all parameter spaces
- Runs 100 evaluations
- Uses the GodStra strategy as the base strategy to optimize

Sources: [user_data/hyperopts/GodStraHo.py:6]()

## 6. The Genetic Algorithm Approach

GodStraHo's approach to strategy optimization can be conceptualized as a form of genetic algorithm, where:

1. Each "gene" represents a trading condition
2. The collection of genes forms a "DNA" that represents a complete trading strategy
3. The hyperoptimization process "evolves" these genes by:
   - Trying different combinations of indicators and operations
   - Evaluating the performance of each combination
   - Selecting the best performers for further optimization

```mermaid
flowchart TD
    A["Initialize Parameter Space"] --> B["Generate Random Strategy Combinations"]
    B --> C["Evaluate Strategy Performance"]
    C --> D["Select Best Performers"]
    D --> E["Generate New Combinations"]
    E --> C
    
    C -- "After specified evaluations" --> F["Select Best Strategy"]
    F --> G["Generate Final Strategy Code"]
```

This genetic approach allows GodStraHo to efficiently search through an enormous space of possible trading strategies to find those that perform best on historical data.

Sources: [user_data/hyperopts/GodStraHo.py:57-145]()

## 7. Integration with Technical Indicators

GodStraHo relies on the `ta` library to provide a comprehensive set of technical indicators. These indicators are added to the market data dataframe and form the basis of the trading signals.

The system imports and uses:
- The `add_all_ta_features` function from `ta` to add indicators to the dataframe
- `qtpylib` indicators from FreqTrade for additional technical analysis functions

A key strength of GodStraHo is its ability to work with this wide range of indicators and discover non-obvious relationships between them that can lead to profitable trading strategies.

Sources: [user_data/hyperopts/GodStraHo.py:21-24]()

## Summary

GodStraHo provides a powerful framework for optimizing the GodStra trading strategy through a genetic-algorithm-like approach. By defining a large space of possible indicator combinations and systematically searching through it, it can discover complex trading rules that would be difficult to develop manually.

The use of a DNA-based approach with a configurable DNA size allows for controlling the complexity of the resulting strategy, while the comprehensive set of GodGenes provides a rich vocabulary of technical indicators to build strategies from.

GodStraHo represents an advanced approach to strategy development that leverages computational power to discover effective trading rules based on historical data analysis.

---

# Page: Other Hyperopt Implementations

# Other Hyperopt Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [user_data/strategies/BreakEven.py](user_data/strategies/BreakEven.py)
- [user_data/strategies/Diamond.py](user_data/strategies/Diamond.py)
- [user_data/strategies/GodStra.py](user_data/strategies/GodStra.py)
- [user_data/strategies/Heracles.py](user_data/strategies/Heracles.py)
- [user_data/strategies/HourBasedStrategy.py](user_data/strategies/HourBasedStrategy.py)
- [user_data/strategies/berlinguyinca/AverageStrategy.py](user_data/strategies/berlinguyinca/AverageStrategy.py)
- [user_data/strategies/mabStra.py](user_data/strategies/mabStra.py)

</details>



This page documents the various hyperopt implementations available in the freqtrade-strategies repository beyond the GodStraHo hyperopt (covered in [GodStraHo Hyperoptimization](#4.1)). Hyperoptimization is the process of finding optimal parameter values for trading strategies through automated machine learning techniques, specifically genetic algorithms in FreqTrade's case.

## Overview of Hyperopt Mechanisms

Hyperoptimization in FreqTrade allows traders to explore large parameter spaces to find the most profitable configuration for their strategies. Unlike manual optimization, hyperopt can test thousands of parameter combinations efficiently.

```mermaid
flowchart TD
    A["Strategy with Hyperoptable Parameters"] --> B["Parameter Space Definition"]
    B --> C["Hyperopt Process"]
    C --> D["Backtesting Engine"]
    D --> E["Performance Metrics"]
    E --> C
    C --> F["Optimized Parameters"]
    F --> G["Optimized Strategy"]
    
    subgraph "Common Hyperopt Loss Functions"
        H1["SharpeHyperOptLoss"]
        H2["OnlyProfitHyperOptLoss"]
        H3["SortinoHyperOptLoss"]
        H4["ShortTradeDurHyperOptLoss"]
    end
    
    H1 --> C
    H2 --> C
    H3 --> C
    H4 --> C
```

Sources: [user_data/strategies/Heracles.py:1-122](), [user_data/strategies/Diamond.py:1-156]()

## Heracles Hyperopt

The Heracles strategy is described as the "Strongest Son of GodStra" with just "1 Genome". It's a simplified version of the GodStra strategy that focuses on volatility indicators.

### Hyperoptable Parameters

Heracles defines several hyperoptable parameters:

```mermaid
classDiagram
    class HeraclesParameters {
        +buy_div_min: DecimalParameter(0, 1)
        +buy_div_max: DecimalParameter(0, 1)
        +buy_indicator_shift: IntParameter(0, 20)
        +buy_crossed_indicator_shift: IntParameter(0, 20)
    }
    
    HeraclesParameters -- VolatilityIndicators
    
    class VolatilityIndicators {
        +volatility_kcw
        +volatility_dcp
    }
```

Sources: [user_data/strategies/Heracles.py:61-65]()

The key hyperoptable parameters in Heracles are:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| buy_div_min | DecimalParameter | 0-1 | 0.16 | Minimum division value for buy signal |
| buy_div_max | DecimalParameter | 0-1 | 0.75 | Maximum division value for buy signal |
| buy_indicator_shift | IntParameter | 0-20 | 16 | Time shift for the indicator |
| buy_crossed_indicator_shift | IntParameter | 0-20 | 9 | Time shift for the crossed indicator |

Sources: [user_data/strategies/Heracles.py:34-39](), [user_data/strategies/Heracles.py:61-65]()

### Heracles Hyperopt Usage

Heracles is designed to be hyperoptimized with the following command:

```
freqtrade hyperopt --hyperopt-loss SharpeHyperOptLoss --spaces roi buy --strategy Heracles
```

The strategy optimizes the "buy" and "roi" spaces using the SharpeHyperOptLoss function, which optimizes for risk-adjusted returns.

Sources: [user_data/strategies/Heracles.py:12-12]()

## AverageStrategy Hyperopt

The AverageStrategy is a moving average crossover strategy that buys when a shorter period EMA crosses above a longer period EMA, and sells when the opposite occurs.

### Hyperoptable Parameters

```mermaid
classDiagram
    class AverageStrategyParameters {
        +buy_range_short: IntParameter(5, 20)
        +buy_range_long: IntParameter(20, 120)
    }
    
    AverageStrategyParameters -- MovingAverageIndicators
    
    class MovingAverageIndicators {
        +EMA calculation
        +Crossover detection
    }
```

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:35-36]()

The key hyperoptable parameters in AverageStrategy are:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| buy_range_short | IntParameter | 5-20 | 8 | Period of the short EMA |
| buy_range_long | IntParameter | 20-120 | 21 | Period of the long EMA |

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:35-36]()

### Implementation Details

AverageStrategy populates EMAs for all possible periods in the parameter ranges to avoid duplicate calculations:

```python
for val in list(set(list(self.buy_range_short.range) + list(self.buy_range_long.range))):
    dataframe[f'ema{val}'] = ta.EMA(dataframe, timeperiod=val)
```

It then uses the hyperoptimized parameters to select the appropriate EMAs for signal generation.

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:41-42]()

## mabStra Hyperopt

mabStra is another moving average based strategy that uses three different moving averages: mojo, fast, and slow.

### Hyperoptable Parameters

```mermaid
classDiagram
    class mabStraParameters {
        +buy_mojo_ma_timeframe: IntParameter(2, 100)
        +buy_fast_ma_timeframe: IntParameter(2, 100)
        +buy_slow_ma_timeframe: IntParameter(2, 100)
        +buy_div_max: DecimalParameter(0, 2)
        +buy_div_min: DecimalParameter(0, 2)
        +sell_mojo_ma_timeframe: IntParameter(2, 100)
        +sell_fast_ma_timeframe: IntParameter(2, 100)
        +sell_slow_ma_timeframe: IntParameter(2, 100)
        +sell_div_max: DecimalParameter(0, 2)
        +sell_div_min: DecimalParameter(0, 2)
    }
    
    mabStraParameters -- MARelationships
    
    class MARelationships {
        +MA ratio calculations
        +Threshold comparison
    }
```

Sources: [user_data/strategies/mabStra.py:34-49]()

The parameters in mabStra are more complex than other strategies, optimizing for both buy and sell conditions based on ratios between different moving averages:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| buy_mojo_ma_timeframe | IntParameter | 2-100 | 7 | Period for mojo MA (buy) |
| buy_fast_ma_timeframe | IntParameter | 2-100 | 14 | Period for fast MA (buy) |
| buy_slow_ma_timeframe | IntParameter | 2-100 | 28 | Period for slow MA (buy) |
| buy_div_min | DecimalParameter | 0-2 | 0.29497 | Min ratio between MAs (buy) |
| buy_div_max | DecimalParameter | 0-2 | 2.25446 | Max ratio between MAs (buy) |
| sell_* | Various | Similar to buy | Various | Similar parameters for sell conditions |

Sources: [user_data/strategies/mabStra.py:34-49]()

### mabStra Hyperopt Usage

mabStra is designed to be hyperoptimized with the following command:

```
freqtrade hyperopt --hyperopt-loss SharpeHyperOptLoss --spaces all --strategy mabStra --config config.json -e 100
```

This strategy optimizes all available parameter spaces using the SharpeHyperOptLoss function over 100 epochs.

Sources: [user_data/strategies/mabStra.py:4-4]()

## Hour-Based Strategy Hyperopt

HourBasedStrategy is unique because it tries to find the best hours to buy and sell in a day, using the hourly timeframe.

### Hyperoptable Parameters

```mermaid
classDiagram
    class HourBasedParameters {
        +buy_hour_min: IntParameter(0, 24)
        +buy_hour_max: IntParameter(0, 24)
        +sell_hour_min: IntParameter(0, 24)
        +sell_hour_max: IntParameter(0, 24)
    }
    
    HourBasedParameters -- TimeBasedDecisions
    
    class TimeBasedDecisions {
        +Hour extraction
        +Range comparison
    }
```

Sources: [user_data/strategies/HourBasedStrategy.py:79-83]()

The hyperoptable parameters in HourBasedStrategy are:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| buy_hour_min | IntParameter | 0-24 | 1 | Minimum hour to buy |
| buy_hour_max | IntParameter | 0-24 | 0 | Maximum hour to buy |
| sell_hour_min | IntParameter | 0-24 | 1 | Minimum hour to sell |
| sell_hour_max | IntParameter | 0-24 | 0 | Maximum hour to sell |

Sources: [user_data/strategies/HourBasedStrategy.py:79-83]()

### Optimization Results

The strategy provides multiple hyperoptimization results for different pairs:

| Pair | Trade Count | Win/Draw/Loss | Avg Profit | Total Profit | Objective |
|------|-------------|---------------|------------|--------------|-----------|
| SHIB/USDT | 51 | 29/19/3 | 4.02% | 486.75% | -4.17276 |
| SHIB/USDT | 113 | 55/14/44 | 2.06% | 512.61% | -4.57837 |
| SAND/USDT | 158 | 67/13/78 | 1.37% | 427.47% | -4.87331 |
| KDA/USDT | 65 | 40/23/2 | 6.42% | 4112.00% | -8.46089 |
| Multiple | 63 | 41/19/3 | 4.60% | 1159.65% | -5.76694 |

Sources: [user_data/strategies/HourBasedStrategy.py:21-50]()

## Diamond Strategy Hyperopt

Diamond strategy is designed to be "pure" in that it primarily uses the raw price data (OHLCV) rather than derived indicators.

### Hyperoptable Parameters

```mermaid
classDiagram
    class DiamondParameters {
        +buy_vertical_push: DecimalParameter(0.5, 1.5)
        +buy_horizontal_push: IntParameter(0, 10)
        +buy_fast_key: CategoricalParameter(['open', 'high', 'low', 'close', 'volume'])
        +buy_slow_key: CategoricalParameter(['open', 'high', 'low', 'close', 'volume'])
        +sell_vertical_push: DecimalParameter(0.5, 1.5)
        +sell_horizontal_push: IntParameter(0, 10)
        +sell_fast_key: CategoricalParameter(['open', 'high', 'low', 'close', 'volume'])
        +sell_slow_key: CategoricalParameter(['open', 'high', 'low', 'close', 'volume'])
    }
    
    DiamondParameters -- SignalGeneration
    
    class SignalGeneration {
        +qtpylib.crossed_above
        +qtpylib.crossed_below
    }
```

Sources: [user_data/strategies/Diamond.py:96-115]()

Diamond strategy includes several types of hyperoptable parameters:

| Parameter Type | Description | Examples |
|----------------|-------------|----------|
| Vertical Push | Multiplier for indicator comparison | buy_vertical_push, sell_vertical_push |
| Horizontal Push | Timeshift for indicators | buy_horizontal_push, sell_horizontal_push |
| Data Key Selection | Which OHLCV data to use | buy_fast_key, buy_slow_key, sell_fast_key, sell_slow_key |

Sources: [user_data/strategies/Diamond.py:96-115]()

### Multiple Hyperopt Loss Functions

Diamond strategy provides examples of using multiple different hyperopt loss functions:

```
freqtrade hyperopt --hyperopt-loss ShortTradeDurHyperOptLoss --spaces buy sell roi trailing stoploss --strategy Diamond
freqtrade hyperopt --hyperopt-loss OnlyProfitHyperOptLoss --spaces buy sell roi trailing stoploss --strategy Diamond
freqtrade hyperopt --hyperopt-loss SharpeHyperOptLoss --spaces buy sell roi trailing stoploss --strategy Diamond
freqtrade hyperopt --hyperopt-loss SharpeHyperOptLossDaily --spaces buy sell roi trailing stoploss --strategy Diamond
freqtrade hyperopt --hyperopt-loss SortinoHyperOptLoss --spaces buy sell roi trailing stoploss --strategy Diamond
freqtrade hyperopt --hyperopt-loss SortinoHyperOptLossDaily --spaces buy sell roi trailing stoploss --strategy Diamond
```

Sources: [user_data/strategies/Diamond.py:25-40]()

## Loss Function Comparison

The various hyperopt implementations use different loss functions, each optimizing for different aspects of trading performance:

| Loss Function | Optimizes For | Best Used When |
|---------------|---------------|----------------|
| SharpeHyperOptLoss | Risk-adjusted returns | Seeking balance of profit and risk |
| OnlyProfitHyperOptLoss | Total profit | Maximizing raw returns |
| SortinoHyperOptLoss | Downside risk-adjusted returns | Avoiding drawdowns is important |
| ShortTradeDurHyperOptLoss | Short trade duration with profits | Seeking quick profits |
| SharpeHyperOptLossDaily | Daily risk-adjusted returns | Focusing on daily performance |
| SortinoHyperOptLossDaily | Daily downside risk-adjusted returns | Focusing on daily downside protection |

Sources: [user_data/strategies/Diamond.py:25-40]()

## Parameter Spaces

FreqTrade hyperopt can optimize different parameter spaces:

```mermaid
flowchart TD
    A["Hyperopt Parameter Spaces"] --> B["buy"]
    A --> C["sell"]
    A --> D["roi"]
    A --> E["stoploss"]
    A --> F["trailing"]
    
    B --> G["Buy Signal Parameters"]
    C --> H["Sell Signal Parameters"]
    D --> I["ROI Table Values"]
    E --> J["Stoploss Level"]
    F --> K["Trailing Stop Settings"]
    
    L["--spaces all"] --> B
    L --> C
    L --> D
    L --> E
    L --> F
    
    M["--spaces roi buy"] --> B
    M --> D
```

Sources: [user_data/strategies/Heracles.py:12-12](), [user_data/strategies/mabStra.py:4-4](), [user_data/strategies/Diamond.py:25-40]()

## Summary and Best Practices

When implementing your own hyperopt for a strategy, consider these best practices:

1. **Define appropriate parameter ranges**: Too narrow and you might miss optimal values; too wide and hyperopt will take too long.

2. **Choose the right loss function**: Different loss functions optimize for different goals (profit, risk-adjusted returns, trade duration, etc.).

3. **Use sensible parameter spaces**: For a new strategy, start with all spaces, then focus on the most important ones.

4. **Review hyperopt results critically**: Extremely good results may indicate overfitting.

5. **Document hyperopt command**: Include the complete hyperopt command in your strategy comments for reproducibility.

6. **Maintain hyperopt results**: Keep a record of hyperopt runs and results to track improvement over time.

Sources: [user_data/strategies/Heracles.py:12-12](), [user_data/strategies/mabStra.py:4-4](), [user_data/strategies/Diamond.py:25-40](), [user_data/strategies/HourBasedStrategy.py:7-7]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/CustomStoplossWithPSAR.py](user_data/strategies/CustomStoplossWithPSAR.py)
- [user_data/strategies/FixedRiskRewardLoss.py](user_data/strategies/FixedRiskRewardLoss.py)
- [user_data/strategies/SwingHighToSky.py](user_data/strategies/SwingHighToSky.py)
- [user_data/strategies/futures/FOttStrategy.py](user_data/strategies/futures/FOttStrategy.py)
- [user_data/strategies/futures/FSampleStrategy.py](user_data/strategies/futures/FSampleStrategy.py)
- [user_data/strategies/futures/FSupertrendStrategy.py](user_data/strategies/futures/FSupertrendStrategy.py)

</details>



## Purpose and Scope

This document covers advanced strategy development concepts for Freqtrade strategies. These topics build upon basic knowledge of the strategy framework and provide deeper techniques to enhance trading performance and risk management. For an overview of the strategy framework itself, see [Strategy Framework](#2). For implementation of specific strategy types, refer to [Trading Strategies](#3).

The advanced topics covered in this document include:
- Custom stoploss implementations
- Working with informative pairs
- Avoiding lookahead bias in strategy development

## Custom Stoploss Strategies

Custom stoploss functionality allows strategies to implement dynamic stoploss behavior beyond the simple percentage-based stoploss provided by default. This provides flexibility for implementing advanced risk management approaches like trailing stops, adaptive stoploss levels, and risk/reward-based exits.

### Implementing Custom Stoploss

To implement a custom stoploss, you need to:

1. Set `use_custom_stoploss = True` in your strategy class
2. Implement the `custom_stoploss()` method that will return a float representing a percentage relative to the current price

```mermaid
flowchart TD
    A["Strategy with use_custom_stoploss = True"] --> B["custom_stoploss() method"]
    B --> C["Return value (float)"]
    C --> D{"Value < 0?"}
    D -->|"Yes"| E["Move stoploss to\nnew position"]
    D -->|"No"| F["Maintain current\nstoploss"]
    E --> G["Execute exit if\nprice hits stoploss"]
```

Sources: [user_data/strategies/CustomStoplossWithPSAR.py:30-31](), [user_data/strategies/FixedRiskRewardLoss.py:36-37]()

### Example: PSAR-based Trailing Stoploss

The `CustomStoplossWithPSAR` strategy demonstrates using Parabolic SAR indicator as a trailing stoploss:

```mermaid
sequenceDiagram
    participant S as "Strategy"
    participant DP as "DataProvider"
    participant T as "Trade"

    S->>S: Set use_custom_stoploss = True
    S->>S: Calculate PSAR in populate_indicators()
    S->>S: Store PSAR values in custom_info
    T->>S: Calls custom_stoploss() with current trade info
    S->>DP: Get latest analyzed dataframe
    DP->>S: Return dataframe with indicators
    S->>S: Get PSAR value from last candle
    S->>S: Calculate new stoploss relative to current rate
    S->>T: Return new stoploss value
```

Sources: [user_data/strategies/CustomStoplossWithPSAR.py:34-58]()

The key components in this implementation:

1. Store indicator values in `custom_info` dictionary during `populate_indicators()`
2. Access the latest indicator values in `custom_stoploss()` method
3. Calculate a new stoploss level based on indicators
4. Return a relative value that's used by Freqtrade

### Example: Fixed Risk/Reward Stoploss

The `FixedRiskRewardLoss` strategy implements a fixed risk/reward approach:

```mermaid
flowchart TD
    A["Trade opens"] --> B["Calculate initial risk\n(distance from entry to stoploss)"]
    B --> C["Calculate reward target\n(risk * risk_reward_ratio)"]
    C --> D{"Current profit >= take_profit?"}
    D -->|"Yes"| E["Set stoploss at take_profit level"]
    D -->|"No"| F{"Current profit >= break_even?"}
    F -->|"Yes"| G["Set stoploss at break_even level"]
    F -->|"No"| H["Keep initial stoploss"]
```

Sources: [user_data/strategies/FixedRiskRewardLoss.py:40-88]()

In this implementation:
1. Initial stoploss is calculated based on ATR indicator
2. Risk is calculated as the distance between entry price and initial stoploss
3. A take-profit level is set at a multiple of this risk (risk-reward ratio)
4. A break-even level is set at a percentage of this risk
5. Stoploss moves to break-even or take-profit level when price reaches those thresholds

## Informative Pairs

Informative pairs allow strategies to use data from additional symbol pairs beyond the one being traded. This is particularly useful for:
- Using BTC trends to inform altcoin trading decisions
- Trading based on correlations between assets
- Creating relative strength strategies

### Implementing Informative Pairs

To use informative pairs:

1. Implement the `informative_pairs()` method in your strategy
2. Process the informative dataframes in `populate_indicators()`
3. Merge the informative data with the main dataframe

```mermaid
flowchart TD
    A["informative_pairs() method"] --> B["Returns list of tuples\n(pair, timeframe)"]
    B --> C["Freqtrade fetches data\nfor informative pairs"]
    C --> D["populate_indicators() receives\nmultiple dataframes"]
    D --> E["Process informative dataframes"]
    E --> F["Merge with primary dataframe"]
    F --> G["Use merged data for\nsignal generation"]
```

Sources: [user_data/strategies/SwingHighToSky.py:71-72]()

### Informative Timeframes vs. Informative Pairs

There are two main ways to use additional data:

1. **Informative Timeframes**: Using the same pair but different timeframes (e.g., using 1h data in a 5m strategy)
2. **Informative Pairs**: Using different pairs (possibly with different timeframes)

The following example shows how data flows when using both:

```mermaid
flowchart TD
    A["Main Pair Dataframe\n(e.g., ETH/USDT 5m)"] --> F["Merged Dataframe"]
    
    B["Informative Timeframe\n(e.g., ETH/USDT 1h)"] --> C["Process Indicators\non 1h timeframe"]
    C --> D["Resample to 5m"]
    D --> F
    
    E["Informative Pair\n(e.g., BTC/USDT 5m)"] --> G["Process Indicators\non BTC data"]
    G --> H["Merge with main pair data"]
    H --> F
    
    F --> I["Signal Generation"]
```

## Avoiding Lookahead Bias

Lookahead bias occurs when a strategy uses future data that wouldn't be available at the time a trading decision is made. This creates unrealistic backtesting results that won't translate to live trading.

### Common Sources of Lookahead Bias

```mermaid
flowchart LR
    A["Common Sources of\nLookahead Bias"] --> B["Using future candles\nin calculations"]
    A --> C["Incorrect shift() usage"]
    A --> D["Incorrect indicator\nparameter handling"]
    A --> E["Using .iloc[-1] in\npopulate methods"]
    A --> F["Using current_candle\nfor unrealistic decisions"]
```

### Proper DataFrame Handling

Strategies should use vectorized operations on the entire dataframe rather than processing one candle at a time. Here's the proper pattern:

```mermaid
sequenceDiagram
    participant FT as "Freqtrade"
    participant S as "Strategy"
    
    FT->>S: Call populate_indicators(dataframe)
    S->>S: Calculate indicators on entire dataframe
    S->>FT: Return dataframe with indicators
    
    FT->>S: Call populate_entry_trend(dataframe)
    S->>S: Apply vectorized conditions on dataframe
    S->>S: Set entry signals based on indicator values
    S->>FT: Return dataframe with entry signals
    
    FT->>S: Call populate_exit_trend(dataframe)
    S->>S: Apply vectorized conditions on dataframe
    S->>S: Set exit signals based on indicator values
    S->>FT: Return dataframe with exit signals
```

Sources: [user_data/strategies/futures/FSampleStrategy.py:48-62](), [user_data/strategies/futures/FSampleStrategy.py:97-128](), [user_data/strategies/futures/FSampleStrategy.py:131-162]()

### Safe Practices to Avoid Lookahead Bias

1. **Use `.shift()` for accessing previous candle data**: When comparing current values to previous candles, use `.shift(1)`, `.shift(2)`, etc.

2. **Avoid `iloc[-1]` in populate methods**: The `.iloc[-1]` syntax accesses the last row of a dataframe, which can lead to lookahead bias in `populate_*` methods. Only use it in callback methods like `custom_stoploss()`.

3. **Use `qtpylib.crossed_above()` and similar functions**: These functions correctly handle the sequence of values without introducing lookahead bias.

4. **Be careful with indicator calculations**: Ensure indicators are calculated with the appropriate timeframe and don't inadvertently include future data. Check the window size of indicators to ensure they only use data that would be available at each point.

```mermaid
flowchart TD
    A["Proper Code Patterns"] --> B["dataframe['rsi'] = ta.RSI(dataframe)"]
    A --> C["previous = dataframe['close'].shift(1)"]
    A --> D["qtpylib.crossed_above(dataframe['fast'], dataframe['slow'])"]
    
    E["Improper Patterns"] --> F["if dataframe.iloc[-1]['close'] > dataframe.iloc[-2]['close']"]
    E --> G["dataframe.iloc[-1]['signal'] = 1"]
    E --> H["for i in range(len(dataframe)): # manual looping"]
```

Sources: [user_data/strategies/futures/FSampleStrategy.py:102-103](), [user_data/strategies/CustomStoplossWithPSAR.py:46-47](), [user_data/strategies/FixedRiskRewardLoss.py:52-53]()

## Advanced Futures Trading Techniques

Strategies for futures trading have additional capabilities beyond spot trading, including leveraged short positions and more complex position management.

### Supporting Short Positions

To enable short trading in a futures strategy:

1. Set `can_short = True` in your strategy class
2. Implement both long and short entry/exit logic
3. Use `enter_long`/`exit_long` for long positions and `enter_short`/`exit_short` for shorts

```mermaid
flowchart TD
    A["Futures Strategy"] --> B["Set can_short = True"]
    
    B --> C["populate_entry_trend()"]
    C --> D["enter_long conditions"]
    C --> E["enter_short conditions"]
    
    B --> F["populate_exit_trend()"]
    F --> G["exit_long conditions"]
    F --> H["exit_short conditions"]
```

Sources: [user_data/strategies/futures/FSampleStrategy.py:34](), [user_data/strategies/futures/FSampleStrategy.py:97-126](), [user_data/strategies/futures/FSampleStrategy.py:131-160]()

The following table compares spot trading and futures trading implementations:

| Feature | Spot Trading | Futures Trading |
|---------|-------------|----------------|
| Position types | Long only | Long and short |
| Position size | Limited by available capital | Can use leverage |
| Entry signals | `enter_long` | `enter_long` and `enter_short` |
| Exit signals | `exit_long` | `exit_long` and `exit_short` |
| Risk management | Standard stoploss | Standard stoploss for both directions |

Sources: [user_data/strategies/futures/FSampleStrategy.py](), [user_data/strategies/futures/FOttStrategy.py](), [user_data/strategies/futures/FSupertrendStrategy.py]()

---

# Page: Custom Stoploss Strategies

# Custom Stoploss Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/CustomStoplossWithPSAR.py](user_data/strategies/CustomStoplossWithPSAR.py)
- [user_data/strategies/FixedRiskRewardLoss.py](user_data/strategies/FixedRiskRewardLoss.py)
- [user_data/strategies/SwingHighToSky.py](user_data/strategies/SwingHighToSky.py)
- [user_data/strategies/futures/FOttStrategy.py](user_data/strategies/futures/FOttStrategy.py)
- [user_data/strategies/futures/FSampleStrategy.py](user_data/strategies/futures/FSampleStrategy.py)
- [user_data/strategies/futures/FSupertrendStrategy.py](user_data/strategies/futures/FSupertrendStrategy.py)

</details>



## Purpose and Scope

This document explains how to implement custom stoploss strategies in FreqTrade's trading strategies repository. While standard strategies use a static stoploss value, custom stoploss strategies provide dynamic and adaptive risk management based on indicators, trade performance, and market conditions. For information about strategy implementation basics, see [Strategy Framework](#2).

## Overview of Stoploss in FreqTrade

In FreqTrade, stoploss management can be implemented in several ways:

1. **Static stoploss**: A fixed value defined in the strategy (e.g., `stoploss = -0.10` for a 10% loss)
2. **Trailing stoploss**: Follows price upward when in profit
3. **Custom stoploss**: Dynamic stoploss calculated during runtime based on indicators or trade performance

```mermaid
flowchart TD
    A["Trade Entry"] --> B["Stoploss Management"]
    B --> C["Static Stoploss"]
    B --> D["Trailing Stoploss"]
    B --> E["Custom Stoploss"]
    E --> F["Indicator-Based<br>e.g., PSAR"]
    E --> G["Fixed Risk/Reward<br>Ratio"]
    E --> H["Break-Even<br>Strategies"]
    E --> I["Other Custom<br>Implementations"]
    J["Trade Execution"] --> K["Position Management"]
    K --> B
    K --> L["Exit Signals"]
    B --> M["Exit on<br>Stoploss Trigger"]
```

Sources: [user_data/strategies/CustomStoplossWithPSAR.py](), [user_data/strategies/FixedRiskRewardLoss.py]()

## Implementing Custom Stoploss

To implement a custom stoploss in your strategy:

1. Set `use_custom_stoploss = True` in your strategy class
2. Implement the `custom_stoploss()` method
3. Return the appropriate stoploss value as a negative percentage relative to current rate

### Method Signature

The `custom_stoploss` method has the following signature:

```python
def custom_stoploss(self, pair: str, trade: 'Trade', current_time: datetime, 
                    current_rate: float, current_profit: float, **kwargs) -> float:
```

| Parameter | Description |
|-----------|-------------|
| `pair` | Trading pair (e.g., 'BTC/USDT') |
| `trade` | Trade object with trade information |
| `current_time` | Current candle time in backtest, or actual time in live trading |
| `current_rate` | Current price of the trading pair |
| `current_profit` | Current profit/loss as a float (e.g., 0.01 for 1% profit) |
| `**kwargs` | Additional parameters |

### Return Value

The method must return a float value representing the stoploss as a percentage relative to the current rate. This is expressed as a negative offset from -1:

- Return `-1` to maintain the existing stoploss value
- Return value < `-1` to set a new stoploss (e.g., `-1.05` for 5% below current price)

```mermaid
flowchart LR
    A["Trading Strategy"] --> B["IStrategy Interface"]
    B --> C["Basic Methods<br>populate_indicators()<br>populate_entry_trend()<br>populate_exit_trend()"]
    B --> D["Risk Management<br>Methods"]
    D --> E["static stoploss"]
    D --> F["trailing_stop"]
    D --> G["custom_stoploss()"]
    G --> H["Return Value:<br>Relative Offset from -1"]
    H --> I["No Change: -1"]
    H --> J["New Stoploss: < -1<br>e.g., -1.05 = 5% below current"]
```

Sources: [user_data/strategies/CustomStoplossWithPSAR.py:34-58](), [user_data/strategies/FixedRiskRewardLoss.py:40-88]()

## Example Implementations

### PSAR-Based Custom Stoploss

The `CustomStoplossWithPSAR` strategy uses the Parabolic SAR indicator as a dynamic stoploss level:

```mermaid
flowchart TD
    A["Trade Active"] --> B["Calculate PSAR"]
    B --> C["Get Current Rate"]
    C --> D["Calculate Relative Stoploss<br>new_stoploss = (current_rate - PSAR) / current_rate"]
    D --> E["Return as Offset from -1<br>result = new_stoploss - 1"]
    E --> F["Stoploss Updated"]
```

Key implementation details:
- In `populate_indicators()`, the PSAR values are calculated and stored
- In `custom_stoploss()`, the PSAR value for the current candle is retrieved
- The stoploss is set at the PSAR level, which acts as dynamic support/resistance

Sources: [user_data/strategies/CustomStoplossWithPSAR.py:34-58](), [user_data/strategies/CustomStoplossWithPSAR.py:60-68]()

### Fixed Risk/Reward Custom Stoploss

The `FixedRiskRewardLoss` strategy implements a more sophisticated approach:

```mermaid
flowchart TD
    A["Trade Active"] --> B["Calculate Initial Risk<br>ATR-based stoploss"]
    B --> C["Calculate Fixed R/R Targets<br>- Break-even level<br>- Take profit level"]
    C --> D["Current Profit Check"]
    D -->|"Profit ≥ Take Profit Target"| E["Set Stoploss at<br>Take Profit Level"]
    D -->|"Profit ≥ Break-even Target<br>but < Take Profit"| F["Set Stoploss at<br>Break-even Level"]
    D -->|"Profit < Break-even Target"| G["Maintain Initial<br>Stoploss"]
    E --> H["Return Updated<br>Stoploss Value"]
    F --> H
    G --> H
```

Key implementation details:
- Initial stoploss is calculated using ATR indicator (Average True Range)
- Risk distance is calculated as `trade.open_rate - initial_stoploss_rate`
- Break-even threshold = `risk_distance * set_to_break_even_at_profit`
- Take profit threshold = `risk_distance * risk_reward_ratio`
- Stoploss is dynamically adjusted based on current profit

Sources: [user_data/strategies/FixedRiskRewardLoss.py:40-88](), [user_data/strategies/FixedRiskRewardLoss.py:90-94]()

## Implementation Considerations

### Accessing Indicator Data

In the `custom_stoploss()` method, you need a way to access indicator data for the current candle. There are two main approaches:

1. **Using DataProvider (recommended for live trading)**:
   ```python
   dataframe, _ = self.dp.get_analyzed_dataframe(pair=pair, timeframe=self.timeframe)
   last_candle = dataframe.iloc[-1].squeeze()
   indicator_value = last_candle['indicator_name']
   ```

2. **Using Custom Info Dictionary (works in backtesting)**:
   ```python
   # In populate_indicators():
   self.custom_info[metadata['pair']] = dataframe[['date', 'indicator_name']].copy().set_index('date')
   
   # In custom_stoploss():
   indicator_value = self.custom_info[pair].loc[current_time, 'indicator_name']
   ```

### Common Patterns

Several effective patterns for custom stoploss implementations include:

1. **Indicator-based stoploss**: Use technical indicators like PSAR, Moving Averages, or Bollinger Bands
2. **Fixed risk/reward ratio**: Lock in profits based on initial risk
3. **Break-even strategies**: Move stoploss to entry point once in profit
4. **Tiered stoploss**: Gradually adjust stoploss as profit increases

## Best Practices

1. **Performance Considerations**: `custom_stoploss()` is called frequently, so keep it computationally efficient
2. **Backtest Thoroughly**: Test custom stoploss implementations extensively
3. **Avoid Lookahead Bias**: Ensure you're not using future data in backtesting (see [Avoiding Lookahead Bias](#5.3))
4. **Verify Live Behavior**: Custom stoploss may behave differently in live trading than backtesting
5. **Use Realistic Slippage**: Consider price gaps and execution delays when setting tight stoploss values

## Example Code Structure

A typical custom stoploss implementation follows this structure:

1. Set the class attribute `use_custom_stoploss = True`
2. Calculate necessary indicators in `populate_indicators()`
3. Store indicator data for access in `custom_stoploss()`
4. Implement `custom_stoploss()` with your stoploss logic
5. Return the appropriate stoploss value as a negative offset from -1

Sources: [user_data/strategies/FixedRiskRewardLoss.py:20-88](), [user_data/strategies/CustomStoplossWithPSAR.py:18-58]()

---

# Page: Informative Pairs

# Informative Pairs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/InformativeSample.py](user_data/strategies/InformativeSample.py)

</details>



## Purpose and Overview

Informative Pairs in Freqtrade are an advanced feature that allows strategies to utilize data from non-tradeable pairs to enhance decision-making for tradeable pairs. This document explains how to implement and use informative pairs in your trading strategies, providing a way to incorporate correlated market data into your trading logic.

For information about other advanced strategy concepts, see [Custom Stoploss Strategies](#5.1) and [Avoiding Lookahead Bias](#5.3).

## What Are Informative Pairs?

Informative pairs are additional cryptocurrency pairs that a strategy can monitor to gather supplementary market information without directly trading them. This feature enables strategies to make more informed decisions by considering the behavior of related or reference markets.

```mermaid
flowchart TD
    A["Trading Pair (e.g., ETH/BTC)"] --> C["Strategy Decision Engine"]
    B["Informative Pair (e.g., BTC/USDT)"] --> C
    C --> D["Entry/Exit Signals"]
    
    style A stroke-width:2px
    style B stroke-width:2px,stroke-dasharray: 5 5
    style C stroke-width:2px
    style D stroke-width:2px
```

**Diagram: Basic Concept of Informative Pairs**

Sources: [user_data/strategies/InformativeSample.py:62-73]()

## How Informative Pairs Work

Informative pairs are implemented through a specific workflow in the Freqtrade strategy framework:

```mermaid
sequenceDiagram
    participant S as "Strategy Class"
    participant DP as "DataProvider"
    participant E as "Exchange"
    
    S->>S: "Define informative_pairs()"
    S->>DP: "Request informative pair data"
    DP->>E: "Fetch OHLCV data for informative pairs"
    E-->>DP: "Return informative pair data"
    DP-->>S: "Provide informative dataframe"
    S->>S: "Calculate indicators on informative dataframe"
    S->>S: "Merge with main pair dataframe using merge_informative_pair()"
    S->>S: "Use combined data in populate_entry/exit_trend()"
```

**Diagram: Informative Pairs Data Flow**

Sources: [user_data/strategies/InformativeSample.py:62-101]()

### Key Components

1. **`informative_pairs()` Method**: Defines which additional pair/interval combinations to cache from the exchange.
2. **`DataProvider.get_pair_dataframe()`**: Retrieves the OHLCV data for the specified informative pair.
3. **`merge_informative_pair()`**: Merges the informative dataframe with the main trading pair dataframe.

## Implementation Steps

### 1. Define Informative Pairs

First, implement the `informative_pairs()` method in your strategy class to specify which pairs and timeframes to use as informative pairs:

```python
def informative_pairs(self):
    """
    Define additional, informative pair/interval combinations to be cached from the exchange.
    These pair/interval combinations are non-tradeable, unless they are part
    of the whitelist as well.
    """
    return [(f"BTC/USDT", '15m')]
```

Sources: [user_data/strategies/InformativeSample.py:62-73]()

### 2. Retrieve and Process Informative Data

In the `populate_indicators()` method, retrieve the informative pair data and calculate the necessary indicators:

```python
def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
    # Calculate indicators for the main pair
    dataframe['ema20'] = ta.EMA(dataframe, timeperiod=20)
    dataframe['ema50'] = ta.EMA(dataframe, timeperiod=50)
    
    if self.dp:
        # Get data for the informative pair
        inf_tf = '15m'
        informative = self.dp.get_pair_dataframe(pair=f"BTC/USDT", timeframe=inf_tf)
        
        # Calculate indicators on the informative pair
        informative['sma20'] = informative['close'].rolling(20).mean()
        
        # Merge the informative pair data with the main pair dataframe
        dataframe = merge_informative_pair(dataframe, informative, self.timeframe, inf_tf, ffill=True)
        
    return dataframe
```

Sources: [user_data/strategies/InformativeSample.py:75-101]()

### 3. Use Informative Data in Trading Decisions

Finally, use the merged data in your entry and exit logic:

```python
def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
    dataframe.loc[
        (
            (dataframe['ema20'] > dataframe['ema50']) &
            # Using informative pair data (BTC/USDT) to inform decisions
            (dataframe['close_15m'] > dataframe['sma20_15m'])
        ),
        'enter_long'] = 1
    return dataframe
```

Sources: [user_data/strategies/InformativeSample.py:103-117]()

## Merged Data Structure

When you use `merge_informative_pair()`, it creates a combined dataframe with columns from both the main pair and the informative pair. The informative pair's columns have suffixes indicating their timeframe:

| Original Column | Merged Column Example | Description |
|-----------------|----------------------|-------------|
| close           | close                | Close price of main pair |
| open            | open                 | Open price of main pair |
| high            | high                 | High price of main pair |
| low             | low                  | Low price of main pair |
| close           | close_15m            | Close price of informative pair (15m timeframe) |
| sma20           | sma20_15m            | SMA20 indicator of informative pair (15m timeframe) |

Sources: [user_data/strategies/InformativeSample.py:97-99]()

## Common Use Cases for Informative Pairs

```mermaid
graph TB
    subgraph "Informative Pair Use Cases"
        A["Reference Market Analysis"]
        B["Multi-timeframe Analysis"]
        C["Correlation Analysis"]
        D["Market Strength Indicators"]
    end
    
    A --> A1["BTC/USDT as reference for altcoin trading"]
    A --> A2["ETH/USDT as reference for ERC-20 tokens"]
    
    B --> B1["Using higher timeframes to confirm trend"]
    B --> B2["Using lower timeframes for precise entries"]
    
    C --> C1["Trading pairs with strong correlation"]
    C --> C2["Identifying divergences between correlated pairs"]
    
    D --> D1["Index/ETF as market strength indicator"]
    D --> D2["Volume profile of major pairs"]
```

**Diagram: Common Use Cases for Informative Pairs**

Sources: [user_data/strategies/InformativeSample.py:13-22](), [user_data/strategies/InformativeSample.py:103-131]()

### 1. Reference Market Analysis

Using a major cryptocurrency (like BTC or ETH) against a stablecoin (like USDT) to inform trading decisions on alt-coin pairs. This is particularly useful for:

- Understanding general market direction
- Gauging market sentiment
- Avoiding trades during major market shifts

### 2. Multi-timeframe Analysis

Using the same pair but with different timeframes as informative pairs to:

- Confirm trends on higher timeframes
- Find precise entry/exit points on lower timeframes
- Implement timeframe confluence strategies

### 3. Correlation Analysis

Utilizing correlated pairs to:

- Identify potential divergences
- Confirm trends across related markets
- Build arbitrage strategies

## Best Practices

1. **Performance Considerations**: Each informative pair adds processing overhead. Be frugal with the number of informative pairs used.

2. **Data Alignment**: Ensure that data from different timeframes is properly aligned using appropriate fill methods (like `ffill=True` in the `merge_informative_pair()` function).

3. **Avoid Look-ahead Bias**: Make sure that the indicators calculated on informative pairs don't introduce look-ahead bias. See [Avoiding Lookahead Bias](#5.3) for more information.

4. **Error Handling**: Add proper error handling when accessing informative pair data, as it might not always be available.

5. **Testing**: Thoroughly backtest strategies using informative pairs to ensure they provide actual value to your trading decisions.

## Practical Example: Complete Implementation

The `InformativeSample` strategy in the repository demonstrates a complete implementation of informative pairs, using BTC/USDT as an informative pair to enhance trading decisions on other crypto pairs:

```mermaid
classDiagram
    class IStrategy {
        <<interface>>
        +informative_pairs() List
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
    }
    
    class InformativeSample {
        +INTERFACE_VERSION int
        +minimal_roi dict
        +stoploss float
        +timeframe str
        +informative_pairs() List
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
    }
    
    class DataProvider {
        +get_pair_dataframe(pair, timeframe) DataFrame
    }
    
    class MergeFunction {
        +merge_informative_pair(dataframe, informative, timeframe, informative_timeframe, ffill) DataFrame
    }
    
    IStrategy <|-- InformativeSample
    InformativeSample --> DataProvider: uses
    InformativeSample --> MergeFunction: uses
```

**Diagram: Class Relationships for Informative Pairs Implementation**

Sources: [user_data/strategies/InformativeSample.py:3-132]()

## Conclusion

Informative pairs are a powerful feature in Freqtrade strategies that enable more sophisticated trading logic based on broader market information. By properly implementing the `informative_pairs()` method and using the `merge_informative_pair()` function, you can incorporate valuable reference data into your trading decisions, potentially improving your strategy's performance.

---

# Page: Avoiding Lookahead Bias

# Avoiding Lookahead Bias

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [user_data/strategies/lookahead_bias/DevilStra.py](user_data/strategies/lookahead_bias/DevilStra.py)
- [user_data/strategies/lookahead_bias/GodStraNew.py](user_data/strategies/lookahead_bias/GodStraNew.py)
- [user_data/strategies/lookahead_bias/Zeus.py](user_data/strategies/lookahead_bias/Zeus.py)
- [user_data/strategies/lookahead_bias/readme.md](user_data/strategies/lookahead_bias/readme.md)
- [user_data/strategies/lookahead_bias/wtc.py](user_data/strategies/lookahead_bias/wtc.py)

</details>



## Introduction

Lookahead bias (also known as future leak) is a critical issue in trading strategy development that occurs when a strategy inadvertently uses information that would not have been available at the time of making a trading decision. This type of bias can lead to unrealistically optimistic backtesting results that cannot be reproduced in live trading.

This page explains common sources of lookahead bias in the FreqTrade strategy codebase, demonstrates how to identify it, and provides techniques to avoid it.

Sources: [user_data/strategies/lookahead_bias/readme.md:1-44]()

## What is Lookahead Bias?

Lookahead bias occurs when your code implicitly or explicitly accesses future data points that would not have been available at the time of a trading decision. This creates an unrealistic advantage in backtesting that disappears in real-world trading.

```mermaid
flowchart LR
    subgraph "Trading Decision Point"
        NOW["Current Candle"]
    end
    
    subgraph "Available Data"
        PAST["Historical Data"] --> NOW
    end
    
    subgraph "Unavailable Data"
        NOW --> FUTURE["Future Data"]
    end
    
    subgraph "Lookahead Bias"
        LB["Trading Logic"] --> |"Should only use"| PAST
        LB --> |"Should not use"| FUTURE
        LB -.-> |"Lookahead occurs when<br>this path is taken"| FUTURE
    end
```

Sources: [user_data/strategies/lookahead_bias/readme.md:1-10]()

## Common Sources of Lookahead Bias

### Data Normalization Issues

One of the most common sources of lookahead bias in the FreqTrade strategies codebase is improper data normalization. When you normalize data using the entire dataset's minimum and maximum values, you're using future information that wouldn't be available during live trading.

#### Example of Biased Normalization

```mermaid
flowchart TD
    A["Raw Indicator Data"] --> B["Min-Max Normalization<br>Using Full DataFrame"]
    B --> C["Normalized Indicator<br>with Lookahead Bias"]
    
    subgraph "Problem"
        D["df = (df-df.min())/(df.max()-df.min())"]
        E["Accesses min/max of entire dataframe<br>including future values"]
    end
    
    style B fill:#f9f,stroke:#333,stroke-width:1px
```

In the codebase, several strategies exhibit this issue:

* **GodStraNew Strategy**: Uses full dataframe min/max values for normalization

```
def normalize(df):
    df = (df-df.min())/(df.max()-df.min())
    return df
```

* **Zeus Strategy**: Applies similar normalization to trend indicators

```
tib = dataframe['trend_ichimoku_base']
dataframe['trend_ichimoku_base'] = (tib-tib.min())/(tib.max()-tib.min())
```

* **wtc Strategy**: Uses scikit-learn's MinMaxScaler which fits to the entire dataset

```
min_max_scaler = preprocessing.MinMaxScaler()
x_scaled = min_max_scaler.fit_transform(x)
```

Sources:
- [user_data/strategies/lookahead_bias/GodStraNew.py:254-257]()
- [user_data/strategies/lookahead_bias/Zeus.py:100-104]()
- [user_data/strategies/lookahead_bias/DevilStra.py:330-332]()
- [user_data/strategies/lookahead_bias/wtc.py:121-123]()
- [user_data/strategies/lookahead_bias/readme.md:11-41]()

## Correct Approaches to Avoid Lookahead Bias

### Rolling Normalization

Instead of using the entire dataframe's min and max values, you should use a rolling window approach where only historical data is used for normalization.

```mermaid
flowchart TD
    A["Raw Indicator Data"] --> B["Rolling Window<br>Min-Max Normalization"]
    B --> C["Correctly Normalized Indicator<br>Without Lookahead Bias"]
    
    subgraph "Solution"
        D["Calculate min/max using only<br>data available up to current point"]
        E["Apply normalization using<br>expanding or rolling window"]
    end
    
    style B fill:#9f9,stroke:#333,stroke-width:1px
```

### Implementation Example: Correct Normalization

Here's how normalization should be implemented to avoid lookahead bias:

1. **Using expanding windows**:
```python
# Create expanding window min and max
df['min'] = df['indicator'].expanding().min()
df['max'] = df['indicator'].expanding().max()

# Normalize using only past information
df['normalized'] = (df['indicator'] - df['min']) / (df['max'] - df['min'])
```

2. **Using rolling windows**:
```python
window_size = 100  # Choose appropriate window size
df['min'] = df['indicator'].rolling(window=window_size).min()
df['max'] = df['indicator'].rolling(window=window_size).max()

# Fill NaN values at the beginning with the first valid value
df['min'] = df['min'].fillna(method='bfill')
df['max'] = df['max'].fillna(method='bfill')

# Normalize
df['normalized'] = (df['indicator'] - df['min']) / (df['max'] - df['min'])
```

Sources: [user_data/strategies/lookahead_bias/readme.md:5-41]()

## Other Common Sources of Lookahead Bias

### Technical Indicators with Default Behavior

Some technical indicators might use future data by default if not properly configured:

1. **Centered Moving Averages**: By default, some moving averages are centered, using both past and future data points. Always ensure your moving averages only use past data.

2. **Indicators with Forecasting**: Some indicators might include forecasting components that predict future values based on past data. These should be used with caution.

```mermaid
flowchart LR
    subgraph "Safe Indicators"
        A["Regular Moving Averages<br>(SMA, EMA)"]
        B["RSI, MACD"]
        C["Bollinger Bands"]
    end
    
    subgraph "Potential Lookahead Risk"
        D["Centered Moving Averages"]
        E["Forward-looking Indicators"]
        F["Incorrectly Windowed Functions"]
    end
    
    G["Technical Analysis<br>Library"] --> A & B & C
    G --> D & E & F
    
    style D fill:#f9f,stroke:#333,stroke-width:1px
    style E fill:#f9f,stroke:#333,stroke-width:1px
    style F fill:#f9f,stroke:#333,stroke-width:1px
```

### Pandas Operations That May Introduce Bias

Several Pandas operations can introduce lookahead bias if used incorrectly:

1. **`shift(-n)`**: Shifts data forward, accessing future values
2. **`pct_change()`**: With negative periods accesses future data
3. **`diff(-n)`**: With negative values accesses future differences
4. **`rolling()`**: With `center=True` uses both past and future data

## Testing for Lookahead Bias

### Forward-Only Testing

One effective way to check for lookahead bias is to implement "forward-only" testing, where you simulate the strategy's execution one step at a time, ensuring it only ever has access to data that would have been available at that point in time.

```mermaid
flowchart TD
    A["Start with Initial Data<br>(e.g., first 100 candles)"] --> B["Run Strategy on Initial Data"]
    B --> C["Add One New Candle"]
    C --> D["Run Strategy on Updated Data"]
    D --> E["Compare Results"]
    E --> F{"Results Match?"}
    F -->|"Yes"| G["No Lookahead Bias Detected"]
    F -->|"No"| H["Lookahead Bias Present"]
    E --> C
```

### Code Inspection Checklist

When reviewing code for lookahead bias, check for:

| Operation | Risk of Lookahead Bias | Safe Alternative |
|-----------|------------------------|-----------------|
| `df.min()`, `df.max()` | High | `df.expanding().min()`, `df.rolling().min()` |
| `MinMaxScaler().fit_transform()` | High | Scale each point using only data available at that time |
| `shift(-n)` | Definite | Use only positive shifts: `shift(n)` |
| Rolling operations with `center=True` | High | Always use `center=False` (default) |
| Pandas `pct_change(-n)` | Definite | Use only with positive values |

## Best Practices

1. **Always think chronologically**: For each point in your dataframe, ask yourself "what data would have been available at this time?"

2. **Use expanding windows**: When you need to normalize or standardize data, use expanding windows that only include past data.

3. **Avoid global statistics**: Never use statistics calculated on the entire dataframe (like global mean, min, max).

4. **Test on unseen data**: Always validate your strategy on data it hasn't seen during development.

5. **Be cautious with libraries**: Some external libraries might introduce lookahead bias; understand how they work before using them.

```mermaid
flowchart LR
    subgraph "Strategy Development Workflow"
        A["Data Collection"] --> B["Feature Engineering"]
        B --> C["Strategy Development"]
        C --> D["Backtesting"]
        D --> E["Forward Testing"]
        E --> F["Live Trading"]
        
        subgraph "Lookahead Checks"
            G["Review normalization<br>methods"]
            H["Check for future data<br>access"]
            I["Validate on unseen data"]
        end
        
        B --> G
        C --> H
        D --> I
    end
```

Sources: [user_data/strategies/lookahead_bias/readme.md:1-44]()

## Summary

Lookahead bias is a serious issue that can make backtest results unreliable. In the FreqTrade-strategies repository, several examples of lookahead bias are present in the demonstration strategies within the `lookahead_bias` folder.

The most common issue is improper normalization using the entire dataset's statistics instead of only using data that would have been available at each point in time. To avoid this, always use expanding or rolling window approaches for normalization and ensure all operations are performed chronologically.

By following the best practices outlined in this document, you can create trading strategies that are free from lookahead bias and produce more realistic backtest results.

---

# Page: Getting Started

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [user_data/hyperopts/GodStraHo.py](user_data/hyperopts/GodStraHo.py)

</details>



This document provides step-by-step instructions for installing Freqtrade and setting up trading strategies from the freqtrade-strategies repository. For information about backtesting and optimizing strategies after installation, see [Backtesting and Optimization](#6.2).

## Prerequisites

Before using the strategies in this repository, you'll need:

- Python 3.8 or newer
- Git
- Basic knowledge of command line operations
- (Optional) Docker for containerized installation

## Installing Freqtrade

First, you need a working Freqtrade installation. All strategies in this repository should work with Freqtrade version 2022.4 or newer.

```bash
# Clone the Freqtrade repository
git clone https://github.com/freqtrade/freqtrade.git

# Navigate to the cloned directory
cd freqtrade

# Install dependencies and create a virtual environment
./setup.sh -i

# Activate the virtual environment
source .env/bin/activate
```

Sources: [README.md:5-5]()

## Installing Strategies

Once you have Freqtrade installed, follow these steps to use strategies from the freqtrade-strategies repository:

1. Select the strategy you want from the user_data/strategies directory
2. Copy the strategy file
3. Paste it into your `user_data/strategies` folder
4. Run the bot with the parameter `--strategy <STRATEGY CLASS NAME>`

For example:

```bash
# Run the bot with Strategy001
freqtrade trade --strategy Strategy001
```

Sources: [README.md:86-90]()

## Installation and Setup Workflow

This diagram illustrates the complete installation and setup process:

```mermaid
flowchart TD
    A["Install Freqtrade"] --> B["Create Configuration"]
    B --> C["Select Strategy from Repository"]
    C --> D["Copy Strategy File to user_data/strategies folder"]
    D --> E["Install Required Dependencies"]
    E --> F["Run Bot: freqtrade trade --strategy <STRATEGY CLASS NAME>"]
    F --> G["Monitor Trading Performance"]
```

Sources: [README.md:80-90]()

## Strategy and Freqtrade Integration

This diagram shows how strategy classes integrate with the Freqtrade framework:

```mermaid
classDiagram
    class IStrategy {
        <<interface>>
        +populate_indicators(dataframe, metadata)
        +populate_entry_trend(dataframe, metadata)
        +populate_exit_trend(dataframe, metadata)
        +minimal_roi
        +stoploss
        +timeframe
    }
    
    class Strategy001 {
        +populate_indicators(dataframe, metadata)
        +populate_entry_trend(dataframe, metadata)
        +populate_exit_trend(dataframe, metadata)
        +minimal_roi
        +stoploss
        +timeframe
    }
    
    class GodStra {
        +populate_indicators(dataframe, metadata)
        +populate_entry_trend(dataframe, metadata)
        +populate_exit_trend(dataframe, metadata)
        +minimal_roi
        +stoploss
        +timeframe
    }
    
    class IHyperOpt {
        <<interface>>
        +indicator_space()
        +buy_strategy_generator(params)
        +sell_indicator_space()
        +sell_strategy_generator(params)
    }
    
    class GodStraHo {
        +indicator_space()
        +buy_strategy_generator(params)
        +sell_indicator_space()
        +sell_strategy_generator(params)
    }
    
    IStrategy <|-- Strategy001
    IStrategy <|-- GodStra
    IHyperOpt <|-- GodStraHo
```

Sources: [user_data/hyperopts/GodStraHo.py:9-17](), [user_data/hyperopts/GodStraHo.py:54-60]()

## Required Dependencies

Some strategies require additional Python packages. For example, GodStra requires the 'ta' package:

```bash
# Install 'ta' package
pip install ta
```

Always check the comments at the top of each strategy file for specific dependency requirements.

Sources: [user_data/hyperopts/GodStraHo.py:4-6]()

## Strategy Feature Components

Each strategy in the repository includes the following components:

- Minimal ROI (Return on Investment) settings
- Stoploss settings
- Buy signals
- Sell signals
- Required indicators

These components are implemented through the IStrategy interface methods.

Sources: [README.md:70-77]()

## Data Flow in Strategy Execution

This diagram illustrates how data flows through the system when a strategy is running:

```mermaid
flowchart TD
    A["Market Data"] --> B["Freqtrade Bot"]
    B --> C["Strategy.populate_indicators()"]
    C --> D["DataFrame with Indicators"]
    D --> E["Strategy.populate_entry_trend()"]
    D --> F["Strategy.populate_exit_trend()"]
    E --> G["Entry Signals"]
    F --> H["Exit Signals"]
    G --> I["Trade Execution"]
    H --> I
    I --> J["Position Management"]
```

Sources: [README.md:69-77]()

## Available Strategies

The repository contains various trading strategies with different characteristics:

| Strategy Name | Type | Description | Special Requirements |
|--------------|------|-------------|-------------|
| Strategy001 | Basic | Simple strategy, minimal complexity | None |
| Strategy002 | Basic | Higher profit % with fewer trades | None |
| Strategy003 | Basic | Balanced approach | None |
| Strategy004 | Basic | More trades with moderate profit | None |
| Strategy005 | Basic | Highest trade count, good total profit | None |
| GodStra | Advanced | Uses comprehensive technical indicators | ta package |
| Diamond | Advanced | Optimized parameters for various markets | ta package |
| MultiMa | Moving Average | Multiple moving averages for signals | None |
| Supertrend | Trend Following | Based on the Supertrend indicator | None |
| Scalp | Scalping | High-frequency trading, small profits | None |

Sources: [README.md:38-44](), [README.md:49-52]()

## Testing a Strategy

Before using a strategy with real funds, always test it using backtesting:

```bash
# Simple backtesting
freqtrade backtesting --strategy Strategy001

# Refresh your test data first (recommended)
freqtrade download-data --days 100
```

For more detailed testing options, refer to [Backtesting and Optimization](#6.2).

Sources: [README.md:100-108]()

## Best Practices

1. **Always backtest first**: Thoroughly test strategies before using them with real funds.

2. **Start with dry run**: Use the `--dry-run` parameter to simulate trades without risking real money.
   ```bash
   freqtrade trade --strategy Strategy001 --dry-run
   ```

3. **Check strategy requirements**: Some strategies only work with specific timeframes or market conditions.

4. **Be cautious**: As stated in the repository disclaimer, use the software at your own risk and only trade with funds you can afford to lose.

Sources: [README.md:9-20]()

This guide provides the basic steps for installing Freqtrade and setting up strategies from the freqtrade-strategies repository. Remember to thoroughly test any strategy before deploying it with real funds.

---

# Page: Backtesting and Optimization

# Backtesting and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [user_data/hyperopts/GodStraHo.py](user_data/hyperopts/GodStraHo.py)

</details>



This document covers how to test and optimize the trading strategies in the freqtrade-strategies repository. It explains backtesting procedures to evaluate strategy performance and hyperoptimization techniques to find optimal parameters. For information about strategy creation, see [Strategy Framework](#2), and for installation details, see [Installation and Setup](#6.1).

## Backtesting Overview

Backtesting is the process of testing a trading strategy against historical market data to evaluate its performance before risking real money. The Freqtrade framework provides robust backtesting capabilities for all strategies in this repository.

```mermaid
flowchart TD
    A["Historical Data"] --> B["Freqtrade Backtesting Engine"]
    B --> C["Strategy Under Test"]
    C --> D["populate_indicators()"]
    D --> E["populate_entry_trend()"]
    D --> F["populate_exit_trend()"]
    E --> G["Entry Signals"]
    F --> H["Exit Signals"]
    G --> I["Simulated Trades"]
    H --> I
    I --> J["Performance Metrics"]
    J --> K["Backtesting Report"]
```

Sources: [README.md:94-112]()

## Basic Backtesting Commands

To test a strategy, use the following commands:

```bash
# Basic backtesting with default parameters
freqtrade backtesting --strategy StrategyName

# Backtesting with specific timeframe
freqtrade backtesting --strategy StrategyName --timeframe 5m

# Backtesting with specific time range
freqtrade backtesting --strategy StrategyName --timerange 20210101-20210201

# Detailed backtesting with export of trades
freqtrade backtesting --strategy StrategyName --export trades --export-filename=backtest_results.json
```

Sources: [README.md:99-102]()

## Data Preparation for Backtesting

Before backtesting, you need historical data. You can download or update your data with:

```bash
# Download 100 days of data for configured pairs
freqtrade download-data --days 100

# Download specific timeframes
freqtrade download-data --timeframe 1m 5m 15m 1h --days 30
```

For consistent comparisons between strategies or parameter sets, it's recommended to use the same static dataset.

Sources: [README.md:104-110]()

## Interpreting Backtesting Results

After backtesting, Freqtrade provides comprehensive metrics to evaluate your strategy:

| Metric | Description |
|--------|-------------|
| Total Trades | Number of completed trades |
| Win Rate | Percentage of profitable trades |
| Average Profit | Average profit per trade (%) |
| Total Profit | Total profit as percentage and in base currency |
| Drawdown | Maximum observed drawdown |
| Sharpe Ratio | Risk-adjusted return metric |
| Calmar Ratio | Return relative to maximum drawdown |
| Sortino Ratio | Downside risk-adjusted return |

These metrics help you assess whether a strategy is likely to be profitable when deployed in live trading.

## Strategy Optimization (Hyperopt)

Hyperoptimization is the process of finding optimal parameters for your trading strategies using machine learning techniques. Freqtrade implements genetic algorithm-based optimization.

```mermaid
flowchart TD
    A["Define Parameter Space"] --> B["Initialize Population"]
    B --> C["Evaluate Fitness (Backtest)"]
    C --> D["Select Best Performers"]
    D --> E["Generate New Parameters"]
    E --> F["Mutation & Crossover"]
    F --> C
    C -- "Iterations Complete" --> G["Optimal Parameters"]
    G --> H["Final Backtest Verification"]
    H --> I["Apply to Strategy"]
```

Sources: [user_data/hyperopts/GodStraHo.py:1-199]()

## Hyperopt Parameter Spaces

When optimizing a strategy, you can search through different parameter spaces:

| Space | Description |
|-------|-------------|
| buy | Parameters for buy signal generation |
| sell | Parameters for sell signal generation |
| roi | Return on Investment table values |
| stoploss | Stoploss settings |
| trailing | Trailing stoploss parameters |
| protection | Trade protection parameters |
| all | All of the above spaces |

Sources: [user_data/hyperopts/GodStraHo.py:57-73](), [user_data/hyperopts/GodStraHo.py:129-145]()

## Creating Hyperopt Files

Hyperopt files define the optimization process for a specific strategy. GodStraHo.py is an example of a hyperopt file for the GodStra strategy:

```mermaid
classDiagram
    class IHyperOpt {
        <<interface>>
        +indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_indicator_space() List[Dimension]
        +sell_strategy_generator(params) Callable
    }
    
    IHyperOpt <|-- GodStraHo
    
    class GodStraHo {
        +indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_indicator_space() List[Dimension]
        +sell_strategy_generator(params) Callable
        -DNA_SIZE
        -GodGenes
    }
```

A hyperopt file contains:

1. **Parameter Space Definitions** - Define the range of possible parameter values
2. **Strategy Generators** - Generate buy/sell strategies based on selected parameters
3. **Evaluation Methods** - Determine which parameter sets perform best

Sources: [user_data/hyperopts/GodStraHo.py:54-126](), [user_data/hyperopts/GodStraHo.py:128-199]()

## Running Hyperopt

To run hyperopt optimization on a strategy:

```bash
# Basic hyperopt run
freqtrade hyperopt --hyperopt GodStraHo --strategy GodStra --spaces all

# Hyperopt with specific loss function
freqtrade hyperopt --hyperopt GodStraHo --hyperopt-loss SharpeHyperOptLossDaily --spaces all --strategy GodStra

# Limit the number of evaluations
freqtrade hyperopt --hyperopt GodStraHo --strategy GodStra --epochs 100
```

The optimization process will generate and test multiple parameter combinations to find the best performing set according to the selected loss function.

Sources: [user_data/hyperopts/GodStraHo.py:6]()

## Hyperopt Loss Functions

Loss functions determine what "best" means in hyperopt. Common options include:

| Loss Function | Optimizes For |
|---------------|---------------|
| SharpeLossDaily | Sharpe ratio (risk-adjusted return) |
| SortinoLossDaily | Sortino ratio (downside risk-adjusted return) |
| CalmarLossDaily | Calmar ratio (return relative to drawdown) |
| OnlyProfitLoss | Total profit |
| ProfitDrawDownLoss | Profit while minimizing drawdown |

Choose a loss function that aligns with your trading goals.

## Applying Hyperopt Results

After hyperopt completes, it will display the best found parameters. You can:

1. Manually update your strategy file with these parameters
2. Use the export functionality to generate an updated strategy file
3. Test the optimized parameters with a final backtest to verify performance

```bash
# Export the best hyperopt parameters to a strategy file
freqtrade hyperopt --hyperopt GodStraHo --strategy GodStra --export-optimized
```

## Best Practices for Backtesting and Optimization

1. **Avoid Overfitting**
   - Test your strategy on different time periods than used for optimization
   - Verify performance across multiple pairs
   - Be cautious of strategies that perform extremely well on backtests but fail in live trading

2. **Data Quality**
   - Use sufficient historical data (typically 6+ months)
   - Ensure data doesn't have gaps or anomalies
   - Consider market regimes (bull/bear markets) when evaluating results

3. **Parameter Spaces**
   - Start with wide parameter ranges, then narrow down
   - Focus on the most impactful parameters
   - Avoid excessively complex parameter spaces that lead to overfitting

4. **Realistic Expectations**
   - No strategy works in all market conditions
   - Even the best strategies have drawdown periods
   - Consider strategy rotation based on market conditions

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Hyperopt takes too long | Reduce parameter space or number of epochs |
| Backtesting results don't match live trading | Check for lookahead bias (see [Avoiding Lookahead Bias](#5.3)) |
| Memory errors during backtest/hyperopt | Reduce the timerange or number of pairs tested |
| Strategy performs well in backtests but poorly live | Verify with walk-forward testing, check for overfitting |
| "No trades found" in backtest | Verify your data is correct, check strategy logic for errors |

## Conclusion

Backtesting and optimization are critical steps in developing profitable trading strategies. The freqtrade-strategies repository provides the tools and framework needed to thoroughly test strategies and optimize their parameters before risking real capital. By following the guidelines in this document, you can improve your strategy development process and increase your chances of creating successful trading algorithms.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [README.md](README.md)
- [user_data/hyperopts/GodStraHo.py](user_data/hyperopts/GodStraHo.py)
- [user_data/strategies/berlinguyinca/AverageStrategy.py](user_data/strategies/berlinguyinca/AverageStrategy.py)

</details>



This guide outlines the process and requirements for contributing new strategies, hyperoptimization configurations, and improvements to the Freqtrade Strategies repository. Whether you want to share your trading strategy, optimize an existing one, or fix bugs, this document will help you contribute effectively.

For information about installing and using strategies, see [Installation and Setup](#6.1) and [Backtesting and Optimization](#6.2).

## Table of Contents

- [Types of Contributions](#types-of-contributions)
- [Contribution Requirements](#contribution-requirements)
- [Contribution Process](#contribution-process)
- [Strategy Structure Guidelines](#strategy-structure-guidelines)
- [Hyperopt Structure Guidelines](#hyperopt-structure-guidelines)
- [Code Review Process](#code-review-process)

## Types of Contributions

The repository welcomes various types of contributions:

- New trading strategies
- Hyperoptimization configurations for existing strategies
- Improvements to existing strategies
- Documentation improvements
- Bug fixes

Sources: [README.md:56-59]()

## Contribution Requirements

Before submitting your contribution, ensure it meets these requirements:

| Requirement | Details |
|-------------|---------|
| **Compatibility** | Must work with Freqtrade version 2022.4 or newer |
| **Documentation** | Strategy must include clear comments and docstrings |
| **Standard Components** | Must include minimal ROI, stoploss, timeframe settings |
| **Tested** | Should include backtest results |
| **No Lookahead Bias** | Strategy must not use future data in calculations |
| **Educational Value** | Contribution should be useful for learning purposes |

Sources: [README.md:5](), [README.md:70-77]()

## Contribution Process

### Contribution Workflow

The diagram below outlines the process for contributing to the freqtrade-strategies repository:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Develop Strategy"]
    D --> E["Test Strategy"]
    
    subgraph "Testing Phase"
        E --> F["Backtest"]
        F --> G["Hyperopt (Optional)"]
        G --> H["Review Results"]
        H --> I{Results Good?}
        I -->|No| D
        I -->|Yes| J
    end
    
    J["Document Strategy & Results"] --> K["Create Pull Request"]
    K --> L["Address Review Feedback"]
    L --> M["Contribution Merged"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style M fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:56-59](), [.github/PULL_REQUEST_TEMPLATE.md:1-12]()

### Pull Request Guidelines

When creating a pull request:

1. Fill out the PR template completely
2. Include a summary of what your strategy does
3. Explain the strategy's approach and logic
4. Include backtest results and timeframes tested
5. Reference relevant issues if applicable

```
Thank you for sending your pull request.

## Summary

Explain in one sentence the goal of this PR / Strategy

Solve the issue: #___

## Quick strategy idea

- <change log 1>
- <change log 2>
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-12]()

## Strategy Structure Guidelines

All strategies in the repository must follow the standard Freqtrade strategy structure by implementing the IStrategy interface.

### Strategy Component Structure

```mermaid
classDiagram
    class IStrategy {
        <<interface>>
        +INTERFACE_VERSION: int
        +minimal_roi: dict
        +stoploss: float
        +timeframe: str
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
    }
    
    class ContributedStrategy {
        +INTERFACE_VERSION: int
        +minimal_roi: dict
        +stoploss: float
        +timeframe: str
        +populate_indicators(dataframe, metadata) DataFrame
        +populate_entry_trend(dataframe, metadata) DataFrame
        +populate_exit_trend(dataframe, metadata) DataFrame
        +Optional_custom_components()
    }
    
    IStrategy <|-- ContributedStrategy
```

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:1-79]()

### Required Strategy Components

Every strategy must include:

1. **Class Definition**: Implementing IStrategy interface with appropriate INTERFACE_VERSION
2. **Minimal ROI**: Dictionary defining ROI thresholds
3. **Stoploss**: Appropriate stoploss value
4. **Timeframe**: Recommended timeframe for the strategy
5. **Three Core Methods**:
   - `populate_indicators()`: Calculate technical indicators
   - `populate_entry_trend()`: Define buy/entry signals
   - `populate_exit_trend()`: Define sell/exit signals

Example structure:

```python
class YourStrategy(IStrategy):
    INTERFACE_VERSION = 3
    
    # Minimal ROI designed for the strategy
    minimal_roi = {
        "0": 0.5
    }
    
    # Stoploss
    stoploss = -0.2
    
    # Optimal timeframe
    timeframe = '4h'
    
    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Calculate indicators
        return dataframe
        
    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Define buy signals
        return dataframe
        
    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        # Define sell signals
        return dataframe
```

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:12-79]()

## Hyperopt Structure Guidelines

Hyperopt files help optimize strategy parameters. When contributing hyperopt configurations:

### Hyperopt Component Structure

```mermaid
classDiagram
    class IHyperOpt {
        <<interface>>
        +indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_indicator_space() List[Dimension]
        +sell_strategy_generator(params) Callable
    }
    
    class ContributedHyperopt {
        +indicator_space() List[Dimension]
        +buy_strategy_generator(params) Callable
        +sell_indicator_space() List[Dimension]
        +sell_strategy_generator(params) Callable
        +Optional_custom_methods()
    }
    
    IHyperOpt <|-- ContributedHyperopt
```

Sources: [user_data/hyperopts/GodStraHo.py:54-199]()

### Required Hyperopt Components

Every hyperopt implementation must include:

1. **Class Definition**: Implementing IHyperOpt interface
2. **Parameter Spaces**: Define spaces for strategy parameters
3. **Strategy Generators**: Methods that generate buy/sell strategies based on parameters

Example usage from GodStraHo.py:

```
freqtrade hyperopt --hyperopt GodStraHo --hyperopt-loss SharpeHyperOptLossDaily --spaces all --strategy GodStra --config config.json -e 100
```

Sources: [user_data/hyperopts/GodStraHo.py:1-7]()

## Code Review Process

After submitting your pull request, the review process includes:

1. **Automatic Checks**: Ensuring code format and basic functionality
2. **Community Review**: Community members may test and provide feedback
3. **Maintainer Review**: Repository maintainers will review for quality and standards
4. **Iteration**: You may need to make changes based on feedback
5. **Acceptance**: Your contribution will be merged when it meets all requirements

### Common Reasons for Rejection

- Not following strategy structure standards
- Missing documentation
- Strategy has lookahead bias
- Poor performance or problematic approach
- Incompatibility with current Freqtrade version

## Data Flow in Strategy Contributions

When developing your strategy, understand how data flows through the system:

```mermaid
flowchart TD
    A["Market Data"] --> B["populate_indicators()"]
    B --> C["DataFrame with Indicators"]
    C --> D["populate_entry_trend()"]
    C --> E["populate_exit_trend()"]
    D --> F["Entry Signals"]
    E --> G["Exit Signals"]
    F --> H["Freqtrade Core"]
    G --> H
    H --> I["Trade Execution"]
```

Sources: [user_data/strategies/berlinguyinca/AverageStrategy.py:38-79]()

## Final Contribution Checklist

Before submitting your pull request, check that:

- [ ] Your strategy follows the IStrategy interface
- [ ] Required components (minimal_roi, stoploss, timeframe) are defined
- [ ] Code is well-documented with comments
- [ ] Strategy has been tested with backtesting
- [ ] PR template is completely filled out
- [ ] No lookahead bias exists in the strategy

Thank you for contributing to the Freqtrade Strategies repository! Your contributions help build a valuable resource for the algorithmic trading community.

Sources: [README.md:56-59](), [.github/PULL_REQUEST_TEMPLATE.md:1-12]()