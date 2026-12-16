<!-- source: DeepWiki mcp.deepwiki.com · repo CryptoSignal/Crypto-Signal · page 3 Technical Analysis System · fetched 2026-11-12 -->

# Technical Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/analysis.py](app/analysis.py)
- [app/behaviour.py](app/behaviour.py)

</details>



The Technical Analysis System is the core analytical engine of Crypto-Signal, responsible for processing cryptocurrency market data to identify potential trading opportunities through various technical indicators and analysis methods. This system processes historical price and volume data to generate trading signals that can trigger notifications when specific conditions are met.

For information about how the analysis is orchestrated, see [Behavior System](#4). For details on how historical data is retrieved, see [Exchange Integration](#5).

## Architecture Overview

The Technical Analysis System consists of three primary components:

1. **Strategy Analyzer** - The central coordinator that dispatches analysis tasks
2. **Analysis Components** - Three types of analysis tools:
   - **Indicators** - Tools that generate explicit trading signals (RSI, MACD, etc.)
   - **Informants** - Tools that provide market information without explicit signals (Moving Averages, etc.)
   - **Crossovers** - Tools that detect when indicators intersect
3. **Analysis Processing** - The workflow that executes analysis and generates results

### Technical Analysis System Components

```mermaid
graph TD
    SA["StrategyAnalyzer
    (analysis.py)"] --> ID["indicator_dispatcher()"]
    SA --> FD["informant_dispatcher()"]
    SA --> CD["crossover_dispatcher()"]
    
    ID --> I["Indicators
    (analyzers/indicators/)"]
    FD --> INF["Informants
    (analyzers/informants/)"]
    CD --> C["Crossovers
    (analyzers/crossover/)"]
    
    I --> I1["RSI.analyze()"]
    I --> I2["MACD.analyze()"]
    I --> I3["Momentum.analyze()"]
    I --> I4["StochasticRSI.analyze()"]
    I --> I5["MFI.analyze()"]
    I --> I6["OBV.analyze()"]
    I --> I7["Ichimoku.analyze()"]
    
    INF --> INF1["SMA.analyze()"]
    INF --> INF2["EMA.analyze()"]
    INF --> INF3["VWAP.analyze()"]
    INF --> INF4["Bollinger.analyze()"]
    INF --> INF5["OHLCV.analyze()"]
    
    C --> C1["CrossOver.analyze()"]
```

Sources: [app/analysis.py:15-73](), [README.md:12-21]()

## Strategy Analyzer

The `StrategyAnalyzer` class serves as the central coordination mechanism for all technical analysis operations. It provides three dispatcher methods that return dictionaries of analysis functions:

```mermaid
classDiagram
    class StrategyAnalyzer {
        +__init__()
        +indicator_dispatcher()
        +informant_dispatcher()
        +crossover_dispatcher()
    }
    
    class IndicatorDispatcher {
        +ichimoku: Ichimoku.analyze
        +macd: MACD.analyze
        +rsi: RSI.analyze
        +momentum: Momentum.analyze
        +mfi: MFI.analyze
        +stoch_rsi: StochasticRSI.analyze
        +obv: OBV.analyze
    }
    
    class InformantDispatcher {
        +sma: SMA.analyze
        +ema: EMA.analyze
        +vwap: VWAP.analyze
        +bollinger_bands: Bollinger.analyze
        +ohlcv: OHLCV.analyze
    }
    
    class CrossoverDispatcher {
        +std_crossover: CrossOver.analyze
    }
    
    StrategyAnalyzer -- IndicatorDispatcher: returns
    StrategyAnalyzer -- InformantDispatcher: returns
    StrategyAnalyzer -- CrossoverDispatcher: returns
```

Each dispatcher creates a mapping between a technical analysis method name and its corresponding implementation function. This design allows the system to dynamically select and execute various analysis methods based on configuration.

Sources: [app/analysis.py:24-73]()

## Analysis Components

### Indicators

Indicators are technical analysis tools that generate explicit trading signals based on mathematical calculations of price and/or volume data. CryptoSignal supports the following indicators:

| Indicator | Description | Signal Type |
|-----------|-------------|-------------|
| RSI (Relative Strength Index) | Measures the speed and change of price movements | Overbought/Oversold |
| MACD (Moving Average Convergence Divergence) | Shows the relationship between two moving averages of a security's price | Bullish/Bearish |
| Momentum | Measures the rate of change in price | Positive/Negative |
| Stochastic RSI | Combines Stochastic Oscillator and RSI | Overbought/Oversold |
| MFI (Money Flow Index) | Volume-weighted RSI | Overbought/Oversold |
| OBV (On-Balance Volume) | Relates volume to price change | Accumulation/Distribution |
| Ichimoku Cloud | Multiple components for identifying trend direction | Support/Resistance |

Each indicator analyzes historical market data and produces "hot" (buy) or "cold" (sell) signals based on configured thresholds.

Sources: [app/analysis.py:31-39](), [README.md:12-21]()

### Informants

Informants provide contextual market information without generating explicit trading signals. They include:

| Informant | Description | Primary Use |
|-----------|-------------|-------------|
| SMA (Simple Moving Average) | Average price over a period | Trend identification |
| EMA (Exponential Moving Average) | Weighted moving average giving more importance to recent prices | Trend identification |
| VWAP (Volume Weighted Average Price) | Average price weighted by volume | Price reference |
| Bollinger Bands | Price channels based on standard deviations | Volatility measure |
| OHLCV (Open, High, Low, Close, Volume) | Raw price and volume data | Market status |

Informants help traders understand market conditions and can be used in combination with indicators to make more informed trading decisions.

Sources: [app/analysis.py:51-57](), [README.md:12-21]()

### Crossovers

Crossovers detect when different indicators or informants intersect, which can signal potential changes in market trends. The primary crossover type in CryptoSignal is the standard crossover (`std_crossover`).

Sources: [app/analysis.py:69-72]()

## Analysis Workflow

The Technical Analysis System processes data through a sequence of steps coordinated by the `Behaviour` class:

```mermaid
flowchart TD
    HD["Historical Data
    (Behaviour._get_historical_data)"] -->|"Market Data"| IR["Indicator Results
    (Behaviour._get_indicator_results)"]
    
    HD -->|"Market Data"| FR["Informant Results
    (Behaviour._get_informant_results)"]
    
    IR -->|"Indicator Analysis"| ID["indicator_dispatcher"]
    ID -->|"Function Call"| IA["Indicator Analyzer
    (e.g., RSI.analyze())"]
    
    FR -->|"Informant Analysis"| FD["informant_dispatcher"]
    FD -->|"Function Call"| FA["Informant Analyzer
    (e.g., SMA.analyze())"]
    
    IA -->|"Results"| CR["Crossover Results
    (Behaviour._get_crossover_results)"]
    FA -->|"Results"| CR
    
    CR -->|"Crossover Analysis"| CD["crossover_dispatcher"]
    CD -->|"Function Call"| CA["Crossover Analyzer
    (CrossOver.analyze())"]
    
    CA -->|"Final Results"| TR["Trading Signals"]
```

This workflow shows how market data flows through the analysis system:

1. Historical data is retrieved for a specific market pair and time period
2. Data is passed to indicators and informants for initial analysis
3. Results from indicators and informants are combined for crossover analysis
4. Final results are used to generate trading signals based on configured thresholds

Sources: [app/behaviour.py:68-112](), [app/behaviour.py:115-225](), [app/behaviour.py:226-266]()

## Signal Generation Process

The system generates hot/cold signals through a multi-stage process:

1. **Data Collection**: Historical OHLCV (Open, High, Low, Close, Volume) data is retrieved via the Exchange Interface
2. **Indicator Analysis**: Technical indicators calculate values based on the historical data
3. **Threshold Comparison**: Results are compared against configured hot/cold thresholds
4. **Signal Generation**: When a threshold is crossed, a hot (buy) or cold (sell) signal is generated

A critical aspect of the signal generation is the configuration of thresholds in the `config.yml` file, which determines the sensitivity of the system's alerts.

```mermaid
flowchart LR
    MD["Market Data"] --> TA["Technical Analysis"]
    TA --> TV["Analysis Values"]
    TV --> TC{"Threshold Comparison"}
    
    CO["Configuration
    hot_thresh
    cold_thresh"] --> TC
    
    TC -->|"Value > hot_thresh"| HS["Hot Signal (Buy)"]
    TC -->|"Value < cold_thresh"| CS["Cold Signal (Sell)"]
    TC -->|"No threshold crossed"| NO["No Signal"]
    
    HS --> NT["Notification Trigger"]
    CS --> NT
```

Sources: [app/behaviour.py:115-166]()

## Integration with Other Systems

The Technical Analysis System integrates with several other components of the CryptoSignal application:

```mermaid
flowchart TD
    CS["Configuration System"] -->|"Indicator Settings"| TAS["Technical Analysis System"]
    
    TAS <-->|"Historical Data Request"| EI["Exchange Interface"]
    EI <-->|"Market Data"| EX["Cryptocurrency Exchanges"]
    
    TAS -->|"Analysis Results"| NS["Notification System"]
    NS -->|"Alerts"| NU["Notification Users
    (Email, Slack, etc.)"]
    
    TAS -->|"Analysis Results"| BS["Behaviour System"]
    BS -->|"Orchestration"| TAS
```

Key interactions include:

1. Receiving configuration settings from the Configuration System
2. Requesting historical market data from the Exchange Interface
3. Providing analysis results to the Notification System for alerting
4. Being orchestrated by the Behaviour System which controls the analysis workflow

This integration ensures that the Technical Analysis System functions as part of a cohesive trading assistant platform.

Sources: [app/behaviour.py:17-42](), [app/behaviour.py:44-66]()

## Supported Analysis Methods

CryptoSignal provides a comprehensive set of technical analysis methods. The full list of supported methods is defined in the dispatcher dictionaries in the `StrategyAnalyzer` class:

| Category | Methods |
|----------|---------|
| Indicators | ichimoku, macd, rsi, momentum, mfi, stoch_rsi, obv |
| Informants | sma, ema, vwap, bollinger_bands, ohlcv |
| Crossovers | std_crossover |

Each method is implemented as a separate class with an `analyze()` method that processes historical data and returns analysis results.

Sources: [app/analysis.py:31-39](), [app/analysis.py:51-57](), [app/analysis.py:69-72]()

## Extending the System

The Technical Analysis System is designed to be modular and extensible. New indicators, informants, or crossovers can be added by:

1. Creating a new class in the appropriate directory
2. Implementing the required `analyze()` method
3. Adding the new analysis method to the corresponding dispatcher dictionary

This modular design allows for ongoing enhancement of the system's analytical capabilities.

In conclusion, the Technical Analysis System provides a flexible and powerful framework for analyzing cryptocurrency markets and identifying potential trading opportunities through a variety of technical analysis methods.

---

