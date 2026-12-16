<!-- source: DeepWiki mcp.deepwiki.com · repo freqtrade/freqtrade-strategies · page 1 Overview · fetched 2026-11-12 -->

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

