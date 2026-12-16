<!-- source: DeepWiki mcp.deepwiki.com · repo Haehnchen/crypto-trading-bot · page 6 Trading Strategies · fetched 2026-11-12 -->

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/exchange/coinbase_pro.test.js](test/exchange/coinbase_pro.test.js)
- [test/modules/listener/tick_listener.test.js](test/modules/listener/tick_listener.test.js)
- [test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js](test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js)
- [test/modules/strategy/strategies/cci.test.js](test/modules/strategy/strategies/cci.test.js)
- [test/utils/technical_analysis.test.js](test/utils/technical_analysis.test.js)

</details>



This page documents the trading strategy system in the crypto-trading-bot, explaining how strategies are structured, implemented, and used within the application. The trading strategies component is responsible for analyzing market data and generating trading signals that can be executed by the order management system. For information on technical indicators that strategies use, see [Technical Analysis System](#5).

## Strategy System Architecture

The trading strategy system is designed with a modular architecture that allows for easy implementation of new strategies while maintaining a consistent interface for integration with other components of the bot.

```mermaid
classDiagram
    class StrategyManager {
        +findStrategy(strategyName)
        +executeStrategy(strategyName, indicatorPeriod)
        +initializeIndicators(strategyName, indicatorPeriod)
    }
    
    class Strategy {
        <<interface>>
        +getName()
        +buildIndicator(indicatorBuilder)
        +period(indicatorPeriod)
    }
    
    class IndicatorBuilder {
        +add(key, indicator, options)
        +all()
    }
    
    class IndicatorPeriod {
        -strategyContext
        -indicators
        +getPrice()
        +getLastSignal()
        +getIndicator(key)
    }
    
    class SignalResult {
        -signal
        -debug
        +getSignal()
        +mergeDebug(debug)
    }
    
    class TechnicalAnalysis {
        +createIndicatorsLookback(lookbacks, indicators)
        +getPredefinedIndicators(lookbacks)
    }
    
    class CCIStrategy {
        +getName()
        +buildIndicator(indicatorBuilder)
        +period(indicatorPeriod)
    }
    
    class MACSStrategy {
        +getName()
        +buildIndicator(indicatorBuilder)
        +period(indicatorPeriod)
    }
    
    class AwesomeOscillatorStrategy {
        +getName()
        +buildIndicator(indicatorBuilder)
        +period(indicatorPeriod)
    }
    
    StrategyManager --> Strategy
    Strategy <|-- CCIStrategy
    Strategy <|-- MACSStrategy
    Strategy <|-- AwesomeOscillatorStrategy
    
    Strategy --> IndicatorBuilder
    Strategy --> IndicatorPeriod
    Strategy --> SignalResult
    
    IndicatorBuilder --> TechnicalAnalysis
    IndicatorPeriod --> SignalResult
```

Sources: [test/modules/strategy/strategies/cci.test.js](), [test/modules/listener/tick_listener.test.js]()

### Key Components

1. **Strategy Manager**: Central component that coordinates strategy execution and indicator initialization.

2. **Strategy Interface**: Common interface implemented by all trading strategies.

3. **Indicator Builder**: Utility for building collections of technical indicators used by strategies.

4. **Indicator Period**: Contains the data and context for a specific period being analyzed by a strategy.

5. **Signal Result**: Object returned by strategies containing trading signals (long, short, close) and debug information.

6. **Technical Analysis**: Module providing calculations for technical indicators.

## Strategy Signal Flow

```mermaid
flowchart LR
    subgraph "Market Data"
        Ticker["Ticker Data"]
        Candles["Candlestick Data"]
    end

    subgraph "Technical Analysis"
        TA["Technical Analysis Service"]
        Indicators["Indicator Calculations"]
    end

    subgraph "Strategy System"
        TickListener["Tick Listener"]
        StrategyManager["Strategy Manager"]
        Strategies["Trading Strategies"]
        SignalResult["Signal Result"]
    end

    subgraph "Signal Processing"
        SignalSystem["Signal System"]
        TradeStatePair["Trade/Pair State"]
        OrderExecution["Order Execution"]
    end

    Ticker --> TickListener
    Candles --> TA
    
    TA --> Indicators
    Indicators --> StrategyManager
    
    TickListener --> StrategyManager
    StrategyManager --> Strategies
    Strategies --> SignalResult
    SignalResult --> SignalSystem
    
    SignalSystem --> TradeStatePair
    TradeStatePair --> OrderExecution
```

Sources: [test/modules/listener/tick_listener.test.js]()

## Available Strategies

The bot comes with several built-in strategies that can be used for trading:

### CCI Strategy

The CCI (Commodity Channel Index) strategy generates signals based on overbought/oversold conditions detected by the CCI indicator.

#### CCI Logic
- **Long Signal**: Generated when CCI is below -200 and crosses upward
- **Short Signal**: Generated when CCI is above 200 and crosses downward
- **Close Signal**: Generated when the CCI crosses back from extreme values

```mermaid
flowchart TD
    Start["New Candle Data"] --> LoadIndicators["Load CCI, SMA200, EMA200"]
    LoadIndicators --> CheckCCIValue["Check CCI Value"]
    
    CheckCCIValue --> CheckExtremeValue["Is CCI Extreme?"]
    CheckExtremeValue -->|"CCI < -200"| LongSignal["Generate LONG Signal"]
    CheckExtremeValue -->|"CCI > 200"| ShortSignal["Generate SHORT Signal"]
    
    CheckExtremeValue -->|"Current Position"| CheckExitSignal["Check Exit Conditions"]
    CheckExitSignal -->|"Exit Criteria Met"| CloseSignal["Generate CLOSE Signal"]
    
    LongSignal --> Return["Return Signal"]
    ShortSignal --> Return
    CloseSignal --> Return
```

Sources: [test/modules/strategy/strategies/cci.test.js:20-75]()

### Awesome Oscillator Cross Zero Strategy

This strategy generates signals based on the Awesome Oscillator (AO) crossing the zero line.

#### Awesome Oscillator Logic
- **Long Signal**: Generated when AO crosses above zero
- **Short Signal**: Generated when AO crosses below zero
- **Close Signal**: Generated when the AO crosses back in the opposite direction

```mermaid
flowchart TD
    Start["New Candle Data"] --> LoadIndicators["Load AO, SMA200"]
    LoadIndicators --> CheckCrossover["Check AO Zero Crossover"]
    
    CheckCrossover -->|"Previous < 0, Current > 0"| LongSignal["Generate LONG Signal"]
    CheckCrossover -->|"Previous > 0, Current < 0"| ShortSignal["Generate SHORT Signal"]
    
    CheckCrossover -->|"Current Position"| CheckExitSignal["Check Exit Conditions"]
    CheckExitSignal -->|"Exit Criteria Met"| CloseSignal["Generate CLOSE Signal"]
    
    LongSignal --> Return["Return Signal"]
    ShortSignal --> Return
    CloseSignal --> Return
```

Sources: [test/modules/strategy/strategies/awesome_oscillator_cross_zero.test.js:17-137]()

### Other Built-in Strategies

Based on the test files and code structure, the bot also includes the following strategies:

1. **MACD Strategy**: Uses Moving Average Convergence Divergence crossovers for signals
2. **Bollinger Bands Strategy**: Uses price interactions with Bollinger Bands
3. **RSI Strategy**: Uses Relative Strength Index for overbought/oversold signals

## Strategy Configuration

Strategies are configured in the bot's configuration file. Each strategy can be customized with different parameters and applied to specific trading pairs.

### Example Strategy Configuration

```json
{
  "strategies": {
    "cci": {
      "intervals": ["15m"],
      "period": "15m",
      "options": {
        "trigger_length": 20,
        "close_threshold": 100
      }
    },
    "awesome_oscillator_cross_zero": {
      "intervals": ["15m", "1h"],
      "period": "15m"
    }
  }
}
```

## Indicator System

Strategies rely on technical indicators to make trading decisions. The bot's technical analysis system supports a wide range of indicators.

### Available Indicators

The following table lists some of the most commonly used indicators in strategies:

| Indicator Name | Description | Common Parameters |
|----------------|-------------|-------------------|
| SMA | Simple Moving Average | length |
| EMA | Exponential Moving Average | length |
| CCI | Commodity Channel Index | length |
| RSI | Relative Strength Index | length |
| MACD | Moving Average Convergence Divergence | fast_period, slow_period, signal_period |
| Bollinger Bands | Volatility bands | length, std_dev |
| Awesome Oscillator | Momentum oscillator | short_length, long_length |
| Stochastic | Overbought/oversold momentum | k_length, k_smoothing, d_smoothing |
| Pivot Points | Support/resistance levels | left, right (bars) |

Sources: [test/utils/technical_analysis.test.js:20-200]()

## Creating Custom Strategies

The bot allows for the creation of custom trading strategies by implementing the Strategy interface.

### Strategy Implementation Steps

1. Create a new file in the `src/modules/strategy/strategies` directory
2. Implement the required methods:
   - `getName()`: Return the unique name of your strategy
   - `buildIndicator(indicatorBuilder)`: Add required indicators
   - `period(indicatorPeriod)`: Analyze indicators and return a signal

### Example Custom Strategy Template

A custom strategy must:
1. Define which indicators it requires
2. Implement the logic to analyze those indicators
3. Return appropriate signals based on the analysis

### Strategy Integration Flow

```mermaid
flowchart TD
    CreateClass["1. Create Strategy Class"] --> ImplementInterface["2. Implement Strategy Interface"]
    ImplementInterface --> DefineIndicators["3. Define Required Indicators"]
    DefineIndicators --> ImplementLogic["4. Implement Signal Logic"]
    ImplementLogic --> RegisterStrategy["5. Register Strategy in System"]
    RegisterStrategy --> Configure["6. Configure Strategy in Config"]
```

## Strategy Execution Process

The execution of strategies is managed by the TickListener and StrategyManager components:

1. New market data (ticker or candle) is received
2. TickListener triggers strategy execution for configured pairs
3. StrategyManager loads the appropriate strategy and indicators
4. Strategy analyzes the indicators and generates a signal
5. Signal is passed to the signal system for potential order execution

Sources: [test/modules/listener/tick_listener.test.js:7-94]()

## Backtesting Strategies

For information on how to backtest trading strategies to evaluate their performance, see the [Backtesting](#9) page.

## Risk Management in Strategies

Some strategies include built-in risk management, but primary risk management is handled separately. For more information on risk management features, see [Risk Management](#7.1).

---

